"""Writer for the 12-1pm section chart payload. Part of the `chart/` layer.

Owns ONE artifact:

    chart/1200_chart_payload.json   compact data payload (size-gated, see below)

This is the second section of the analysis-chart prototype. It mirrors
`1-230pm_open/chart/build_1230_chart.py` key-for-key -- the two payloads must
be interchangeable, so the figure can draw either without a branch -- and
changes ONLY what the window changes: [12:00, 13:00) UTC instead of
[13:00, 14:30), 60 expected bars instead of 90.

ONE DELIBERATE DIVERGENCE: THE SPIKE MASK
-----------------------------------------
`build_1230_chart.py` masks spikes with a TRAILING 30-bar mean at x=1.3.
At a round hour that baseline is starved (few or no bars precede the first
minute of the window), and a trailing mean at a round hour manufactures
false positives -- the project already established this in
`shared/spike_builder.py`, which is why every section pipeline uses the
CROSS-DAY leave-one-out baseline instead. So this payload asks the shared
builder for its events:

    build_spike_events(sessions, lo=time(12,0), hi=time(13,0),
                       pre_roll=time(11,30))

`SPIKE_X` is imported from that module (never restated as a literal here);
`spike_rule` records the number that was actually used.

PAYLOAD BUDGET (plan step 8): < 250 KB per report, hard fail at 400 KB.
The payload is reduced BY DESIGN, never truncated:
  * window minutes are stored once (top-level `minutes`), not per bar;
  * `open`/`high`/`low` are dropped: no panel draws them (price panel =
    close, volume panel = volume);
  * the 15-second overlay is NOT in the payload: all three panels are
    1-minute, so 15s would add ~4x the rows and change nothing that is
    drawn. It stays a separate evidence stream (`event_data/normalized_15s/`).
What is kept: per session `close`, `volume`, and the spike minutes the
shared cross-day builder flags -- exactly what the figure draws.

Bars come from `TradingTools/data/replaydata.duckdb`, opened READ-ONLY.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import time
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # .../12-1pm_open/chart
SECTION = HERE.parent                                  # .../12-1pm_open
# scripts/shared lives two levels up from chart/: .../scripts/shared
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from shared import population  # noqa: E402
from shared.spike_builder import SPIKE_X, build_spike_events  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
PAYLOAD = HERE / "1200_chart_payload.json"

#: THE window, one pair for this file: [12:00, 13:00) UTC, minutes of day.
X0_MIN, X1_MIN = 720, 780

#: The shared builder's window. `pre_roll` is structure-break context: the
#: builder needs bars BEFORE 12:00 to judge a break at 12:00.
LO, HI, PRE_ROLL = time(12, 0), time(13, 0), time(11, 30)

PAYLOAD_SCHEMA = "miniend.chart_payload/1"
PAYLOAD_WARN_KB = 250.0        # plan step 8: target
PAYLOAD_FAIL_KB = 400.0        # plan step 8: hard fail

#: Recorded in the payload so a reader never wonders what reduction happened.
DROPPED = [
    "open/high/low (no panel draws them)",
    "per-bar minute (stored once, top-level `minutes`)",
    "15s overlay (all panels are 1-minute; kept as event_data/normalized_15s/)",
    "every non-spike event row from the cross-day builder (only `minute` of "
    "volume spikes is kept; classes/clusters stay in the section's own report)",
]


def load_bars(conn, dates):
    """Full-day bars per canonical session; the spike builder walks the day.

    Same SQL shape as `1-230pm_open/chart/build_1230_chart.py`, so the two
    sections can never disagree about what a bar row is.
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


def to_sessions(all_bars) -> dict[str, list[tuple]]:
    """DataFrame -> the shared builder's `{date: [(ts,o,h,l,c,v), ...]}` shape.

    The WHOLE day goes in, not just the window: `pre_roll` needs the bars
    before 12:00 for structure context.
    """
    sessions: dict[str, list[tuple]] = {}
    for row in all_bars.sort_values("bucket").itertuples(index=False):
        ts = row.bucket
        ts = ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts
        sessions.setdefault(str(row.session_date), []).append(
            (ts, float(row.open), float(row.high), float(row.low),
             float(row.close), float(row.volume or 0))
        )
    return sessions


def spike_minutes_by_date(built) -> dict[str, list[int]]:
    """Volume-spike minutes per session, from the shared builder's events.

    The events expose `minute` (minutes of day) and `spike` (bool). Only
    `spike is True` rows are volume spikes -- PRICE_ONLY rows are structure
    breaks with no spike and must not be drawn as spikes.
    """
    out: dict[str, list[int]] = {}
    for ev in built["events"]:
        if not ev.get("spike"):
            continue
        m = int(ev["minute"])
        if X0_MIN <= m < X1_MIN:
            out.setdefault(str(ev["date"]), []).append(m)
    return {d: sorted(set(v)) for d, v in out.items()}


def build_payload(all_bars, focus: str, built) -> dict:
    """Compact, size-gated representation of what the three panels draw."""
    disp = all_bars[all_bars["minute"].between(X0_MIN, X1_MIN)]
    minutes = list(range(X0_MIN, X1_MIN + 1))
    spikes_by_date = spike_minutes_by_date(built)

    series = []
    for date in sorted(disp["session_date"].astype(str).unique()):
        g = disp[disp["session_date"].astype(str) == date].set_index("minute")
        close = [None if v is None else round(float(v), 2)
                 for v in g["close"].reindex(minutes).tolist()]
        volume = [None if v != v else int(v)
                  for v in g["volume"].reindex(minutes).tolist()]
        series.append({
            "date": date,
            "bars": int(sum(1 for v in close if v is not None)),
            "close": close,
            "volume": volume,
            "spike_minutes": spikes_by_date.get(date, []),
        })

    return {
        "schema": PAYLOAD_SCHEMA,
        "section": "12-1pm_open",
        "instrument": "NQ",
        "window": {
            "minutes_of_day": [X0_MIN, X1_MIN],
            "utc": ["12:00", "13:00"],
            "half_open": True,
            "expected_bars": X1_MIN - X0_MIN,
        },
        "spike_rule": {
            "x": float(SPIKE_X),
            "baseline": "hour_slot",
            "scope": "cross-day leave-one-out mean of the SAME clock minute "
                     "on other days",
        },
        "sessions": len(series),
        "focus": focus,
        "minutes": minutes,
        "dropped": DROPPED,
        "series": series,
    }


def payload_kb(payload) -> float:
    """Size on disk exactly as written (compact separators, UTF-8)."""
    blob = json.dumps(payload, separators=(",", ":"), allow_nan=False)
    return len(blob.encode("utf-8")) / 1024.0


def check_payload(payload) -> dict:
    """Cheap structural checks, printed so a bad run is visible in the log."""
    minutes = payload["minutes"]
    axis = set(minutes)
    n_bars = sum(s["bars"] for s in payload["series"])
    stray = [m for s in payload["series"] for m in s["spike_minutes"]
             if m not in axis]
    misaligned = [s["date"] for s in payload["series"]
                  if len(s["close"]) != len(minutes)
                  or len(s["volume"]) != len(minutes)]
    offgrid = sum(1 for s in payload["series"] for v in s["close"]
                  if v is not None and abs(v / 0.25 - round(v / 0.25)) > 1e-6)
    return {
        "minutes": len(minutes),
        "expected_bars": payload["window"]["expected_bars"],
        "axis_ok": len(minutes) == payload["window"]["expected_bars"] + 1,
        "series": len(payload["series"]),
        "sessions_match": payload["sessions"] == len(payload["series"]),
        "bars_total": n_bars,
        "spikes_total": sum(len(s["spike_minutes"]) for s in payload["series"]),
        "spikes_in_axis": not stray,
        "aligned": not misaligned,
        "offgrid_closes": offgrid,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Write the 12:00-13:00 UTC chart payload "
                    "(chart/1200_chart_payload.json).")
    ap.add_argument("--date", default=None,
                    help="focus session (default: the latest usable session)")
    ap.add_argument("--spike-x", type=float, default=None,
                    help=f"record a different volume multiple (default: the "
                         f"shared builder's SPIKE_X={SPIKE_X})")
    args = ap.parse_args(argv)

    conn = duckdb.connect(DB, read_only=True)
    try:
        dates, _provenance = population.usable_sessions(conn)
        dates = sorted(str(d) for d in dates)
        all_bars = load_bars(conn, dates)
    finally:
        conn.close()

    if all_bars.empty:
        print("FAIL: no bars for the usable population", file=sys.stderr)
        return 2

    focus = args.date if args.date else max(all_bars["session_date"].astype(str).unique())
    if focus not in set(dates):
        print(f"WARN: {focus} not a canonical session", file=sys.stderr)

    sessions = to_sessions(all_bars)
    built = build_spike_events(sessions, lo=LO, hi=HI, pre_roll=PRE_ROLL)

    payload = build_payload(all_bars, focus, built)
    # --spike-x is a RECORD of the multiple in use; the mask above is the
    # shared builder's, so a mismatch is surfaced rather than silently drawn.
    if args.spike_x is not None and float(args.spike_x) != float(SPIKE_X):
        print(f"WARN: --spike-x {args.spike_x} != shared builder SPIKE_X "
              f"{SPIKE_X}; the mask still uses {SPIKE_X}", file=sys.stderr)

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

    checks = check_payload(payload)
    print(f"focus: {focus}")
    print(f"sessions: {len(dates)}")
    print(f"checks: {checks}")
    print(f"events: {built['totals']}")
    print(f"payload: {kb:.1f} KB (target <{PAYLOAD_WARN_KB:.0f}, cap {PAYLOAD_FAIL_KB:.0f})")
    print(f"dropped: {'; '.join(DROPPED)}")
    print(f"wrote: {PAYLOAD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
