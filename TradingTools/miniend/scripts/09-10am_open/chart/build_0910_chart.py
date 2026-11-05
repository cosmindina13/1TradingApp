"""Writer for reports/09-10am_chart.html. The ONLY script that touches that artifact.

The entry page `reports/09-10am.html` is written by `chart/render_report_html.py`
(registered as the `report_html` renderer); this builder never overwrites it.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

SECTION = Path(__file__).resolve().parent            # .../09-10am_open/chart
# scripts/shared lives two levels up from chart/: .../scripts/shared
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(SECTION))

import duckdb  # noqa: E402

import build_section_chart  # noqa: E402
import report_parser  # noqa: E402
from shared import population, spike_recurrence  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
OUT = SECTION.parent / "reports" / "09-10am_chart.html"
PREV = SECTION / "_prev" / "09-10am_chart.html"

X0_MIN, X1_MIN = 495, 615   # 08:15-10:15 UTC, minutes of day


def load_bars(conn, dates):
    """Full-day bars per canonical session; the detector walks the whole list."""
    q = (
        "SELECT strftime(bucket, '%Y-%m-%d') AS session_date, bucket, "
        "CAST(hour(bucket) * 60 + minute(bucket) AS INTEGER) AS minute, "
        "open, high, low, close, coalesce(volume, 0) AS volume "
        "FROM bars_1min WHERE instrument = 'NQ' "
        f"AND strftime(bucket, '%Y-%m-%d') IN ({','.join(['?'] * len(dates))}) "
        "ORDER BY bucket"
    )
    return conn.execute(q, list(dates)).df()


def bars_by_session(df) -> dict:
    out = {}
    for date, g in df.groupby("session_date", sort=True):
        out[str(date)] = list(
            g[["bucket", "open", "high", "low", "close", "volume"]].itertuples(
                index=False, name=None
            )
        )
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    ap.add_argument("--spike-x", type=float, default=1.3)
    args = ap.parse_args(argv)

    conn = duckdb.connect(DB, read_only=True)
    dates, _provenance = population.usable_sessions(conn)
    dates = sorted(str(d) for d in dates)
    all_bars = load_bars(conn, dates)
    conn.close()

    focus = args.date if args.date else max(all_bars["session_date"].astype(str).unique())
    if focus not in set(dates):
        print(f"WARN: {focus} not a canonical session", file=sys.stderr)

    display = all_bars[all_bars["minute"].between(X0_MIN, X1_MIN)]

    # Pre-overwrite copy of the artifact before it is replaced.
    if OUT.exists():
        PREV.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT, PREV)

    focus_out, fig, checks = build_section_chart.build(display, focus, spike_x=args.spike_x)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(OUT), include_plotlyjs=True, full_html=True)

    rows, flags = report_parser.load()
    cfg = spike_recurrence.SpikeConfig(30, args.spike_x, 10, 3)
    recomputed = spike_recurrence.build(bars_by_session(all_bars), cfg)
    rsum = recomputed.get("summary") or recomputed   # flat dict today; tolerate a nested one

    print(f"focus: {focus_out}")
    print(f"sessions: {len(dates)}")
    print(f"parsed rows: {len(rows)}")
    print(f"parsed totals: {flags.get('totals', {})}")
    print(f"parsed warnings: {flags.get('warnings', [])}")
    print(f"checks: {checks}")
    print(
        "recomputed: "
        f"spikes_total={rsum['spikes_total']} "
        f"recurring_windows={rsum['recurring_windows']}"
    )
    print(f"wrote: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
