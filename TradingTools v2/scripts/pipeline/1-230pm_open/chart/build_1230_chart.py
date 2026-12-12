"""Writer for the 1-230pm section chart. Part of the `chart/` layer.

Two artifacts, both owned by this file:

    chart/1230_chart_payload.json   compact data payload (size-gated, see below)
    reports/1-230pm_chart.html      standalone figure (pre-overwrite copy in chart/_prev/)

The entry page `reports/1-230pm.html` is written by `chart/render_report_html.py`
(registered as the `report_html` renderer); this builder never overwrites it.
`render_report_html.py` imports `load_bars` from here, so the bar query exists once.

PAYLOAD BUDGET (plan step 8): < 250 KB per report, hard fail at 400 KB.
The payload is reduced BY DESIGN, never truncated:
  * window minutes are stored once (top-level `minutes`), not per bar --
    every session in the window shares the same 90 clock minutes;
  * `open`/`high`/`low` are dropped: no panel draws them (price panel = close,
    volume panel = volume);
  * the 15-second overlay is NOT in the payload: all three panels are 1-minute,
    so 15s would add ~4x the rows and change nothing that is drawn. It stays a
    separate evidence stream (`event_data/normalized_15s/`).
What is kept: per session `close`, `volume`, and the spike minutes the
trailing-30 tie-in flags -- exactly what the figure draws.

Bars come from `TradingTools/data/replaydata.duckdb`, opened READ-ONLY.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # .../1-230pm_open/chart
SECTION = HERE.parent                                  # .../1-230pm_open
# scripts/shared lives two levels up from chart/: .../scripts/shared
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

import build_section_chart  # noqa: E402
from shared import population  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
OUT = SECTION / "reports" / "1-230pm_chart.html"
PREV = HERE / "_prev" / "1-230pm_chart.html"
PAYLOAD = HERE / "1230_chart_payload.json"

#: THE window, one pair for this file: [13:00, 14:30) UTC, minutes of day.
X0_MIN, X1_MIN = 780, 870

#: Trailing-volume spike multiple drawn by `build_section_chart` (its own
#: default), stated here so the payload records the number the figure used.
SPIKE_X = 1.3
SPIKE_BARS = 30

PAYLOAD_SCHEMA = "miniend.chart_payload/1"
PAYLOAD_WARN_KB = 250.0        # plan step 8: target
PAYLOAD_FAIL_KB = 400.0        # plan step 8: hard fail

#: Recorded in the payload so a reader never wonders what reduction happened.
DROPPED = [
    "open/high/low (no panel draws them)",
    "per-bar minute (stored once, top-level `minutes`)",
    "15s overlay (all panels are 1-minute; kept as event_data/normalized_15s/)",
]


def load_bars(conn, dates):
    """Full-day bars per canonical session; the spike tie-in walks the whole list.

    Shared with `render_report_html.py` -- the query lives here only.
    """
    q = (
        "SELECT strftime(bucket, '%Y-%m-%d') AS session_date, bucket, "
        "CAST(hour(bucket) * 60 + minute(bucket) AS INTEGER) AS minute, "
        "open, high, low, close, coalesce(volume, 0) AS volume "
        "FROM bars_1min WHERE instrument = 'NQ' "
        f"AND strftime(bucket, '%Y-%m-%d') IN ({','.join(['?'] * len(dates))}) "
        "ORDER BY bucket"
    )
    return conn.execute(q, list(dates)).df()


def _spike_mask(all_bars, spike_x: float = SPIKE_X):
    """Trailing-N-bar mean volume per session, then `volume >= spike_x * mean`."""
    work = all_bars.copy()
    work["session_date"] = work["session_date"].astype(str)
    work = work.sort_values(["session_date", "minute"])
    work["t30"] = work.groupby("session_date")["volume"].transform(
        lambda s: s.rolling(SPIKE_BARS, min_periods=1).mean()
    )
    work["is_spike"] = work["volume"] >= spike_x * work["t30"]
    return work


def build_payload(all_bars, focus: str, spike_x: float = SPIKE_X) -> dict:
    """Compact, size-gated representation of what the three panels draw."""
    work = _spike_mask(all_bars, spike_x)
    disp = work[work["minute"].between(X0_MIN, X1_MIN)]
    minutes = list(range(X0_MIN, X1_MIN + 1))

    sessions = []
    for date in sorted(disp["session_date"].unique()):
        g = disp[disp["session_date"] == date].set_index("minute")
        close = [None if v is None else round(float(v), 2)
                 for v in g["close"].reindex(minutes).tolist()]
        volume = [None if v != v else int(v)
                  for v in g["volume"].reindex(minutes).tolist()]
        spikes = [int(m) for m in g.index[g["is_spike"].fillna(False)]
                  if X0_MIN <= int(m) <= X1_MIN]
        sessions.append({
            "date": date,
            "bars": int(g["close"].notna().sum()),
            "close": close,
            "volume": volume,
            "spike_minutes": sorted(spikes),
        })

    return {
        "schema": PAYLOAD_SCHEMA,
        "section": "1-230pm_open",
        "instrument": "NQ",
        "window": {
            "minutes_of_day": [X0_MIN, X1_MIN],
            "utc": ["13:00", "14:30"],
            "half_open": True,
            "expected_bars": X1_MIN - X0_MIN,
        },
        "spike_rule": {
            "x": spike_x,
            "baseline": "trailing %d one-minute bars, inclusive of the current bar"
                        % SPIKE_BARS,
            "scope": "full session (pre-window bars feed the mean)",
        },
        "sessions": len(sessions),
        "focus": focus,
        "minutes": minutes,
        "dropped": DROPPED,
        "series": sessions,
    }


def payload_kb(payload) -> float:
    """Size on disk exactly as written (compact separators, UTF-8)."""
    blob = json.dumps(payload, separators=(",", ":"), allow_nan=False)
    return len(blob.encode("utf-8")) / 1024.0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    ap.add_argument("--spike-x", type=float, default=SPIKE_X)
    args = ap.parse_args(argv)

    conn = duckdb.connect(DB, read_only=True)
    try:
        dates, _provenance = population.usable_sessions(conn)
        dates = sorted(str(d) for d in dates)
        all_bars = load_bars(conn, dates)
    finally:
        conn.close()

    focus = args.date if args.date else max(all_bars["session_date"].astype(str).unique())
    if focus not in set(dates):
        print(f"WARN: {focus} not a canonical session", file=sys.stderr)

    payload = build_payload(all_bars, focus, spike_x=args.spike_x)
    kb = payload_kb(payload)
    if kb > PAYLOAD_FAIL_KB:
        print("FAIL: payload %.1f KB > hard cap %.0f KB" % (kb, PAYLOAD_FAIL_KB),
              file=sys.stderr)
        return 2
    if kb > PAYLOAD_WARN_KB:
        print("WARN: payload %.1f KB > target %.0f KB" % (kb, PAYLOAD_WARN_KB),
              file=sys.stderr)

    PAYLOAD.parent.mkdir(parents=True, exist_ok=True)
    PAYLOAD.write_text(
        json.dumps(payload, separators=(",", ":"), allow_nan=False), encoding="utf-8"
    )

    display = all_bars[all_bars["minute"].between(X0_MIN, X1_MIN)]
    if OUT.exists():
        PREV.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT, PREV)
    focus_out, fig, checks = build_section_chart.build(
        display, focus, spike_x=args.spike_x
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # CDN, not inline: include_plotlyjs=True embeds the full 4.7 MB plotly bundle
    # and produced exactly the 4.9 MB blob the plan forbids. The data payload is
    # 25 KB; the library should come from the CDN, not be copied into every report.
    fig.write_html(str(OUT), include_plotlyjs="cdn", full_html=True)

    print(f"focus: {focus_out}")
    print(f"sessions: {len(dates)}")
    print(f"checks: {checks}")
    print(f"payload: {kb:.1f} KB (target <{PAYLOAD_WARN_KB:.0f}, cap {PAYLOAD_FAIL_KB:.0f})")
    print(f"dropped: {'; '.join(DROPPED)}")
    print(f"wrote: {PAYLOAD}")
    print(f"wrote: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
