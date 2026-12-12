"""consumption_0910.py -- Did the 09:00-10:00 wide move get given back by 10:30?

ADDITIVE EVIDENCE TOOL, NOT A DETECTOR.
    This script does not define, tune, or publish any event. It asks the
    11-12am event #7 question in the 09-10am window: after a wide directional
    move somewhere in 09:00-09:45, was it consumed by 10:30?

IMPORTS THE SHARED CONSUMPTION MODULE UNCHANGED.
    `shared/consumption.py` is clock-free by design ("A later section can reuse
    it unchanged"). Its thresholds -- the 50% notability line, the 100% cap,
    direction symmetry, min_minutes=20, max_lookback=40 -- are SPEC LOCKED to a
    user decision and are NOT edited here. This file only supplies windows.

DECLARES ITS OWN CALLER-SUPPLIED WINDOWS (minute-of-day UTC).
        scan        540-630   09:00-10:30  full view
        search      540-585   09:00-09:45  where the wide event may live
        pre         510-540   08:30-09:00  the level BEFORE the move
        resolution  585-630   09:45-10:30  where give-back is measured
    That is the entire content of this file: four window pairs. It alters NO
    published rate -- the 11-12am section's numbers are untouched by it.

PRINT-ONLY. Writes NO files, ever, so `run_section.py --check` can never see
    this tool and no report artifact can drift because of it.

USAGE
    python tools/consumption_0910.py --all-dates
    python tools/consumption_0910.py --date 2026-08-12
    python tools/consumption_0910.py --all-dates --quiet
"""

import argparse
import json
import sys

import duckdb

# Population is owned by shared/population.py -- do NOT inline a date range
# here. One query, one population, every section.
import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "shared" / "population.py").exists())))
from shared.population import usable_sessions  # noqa: E402
from shared.consumption import detect_event7  # noqa: E402
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)

# --- the 09-10am windows, supplied by THIS caller ---------------------------
SCAN_LO, SCAN_HI = 540, 630       # 09:00-10:30
SEARCH_LO, SEARCH_HI = 540, 585   # 09:00-09:45
PRE_LO, PRE_HI = 510, 540         # 08:30-09:00
RES_LO, RES_HI = 585, 630         # 09:45-10:30

#: bar fetch window -- must cover every window above, nothing more
FETCH_LO, FETCH_HI = 510, 630     # 08:30-10:30


def _hhmm(minute):
    return f"{minute // 60:02d}:{minute % 60:02d}"


def fetch_bars(date_str):
    """1-min NQ bars 08:30-10:30 UTC as (time, open, high, low, close, volume).

    Row shape is exactly what shared.consumption expects: `time` is a
    datetime (the `bucket` column is TIMESTAMP_NS) and OHLCV follow.
    """
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        return conn.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket < ? "
            "ORDER BY bucket",
            [f"{date_str} {_hhmm(FETCH_LO)}:00", f"{date_str} {_hhmm(FETCH_HI)}:00"],
        ).fetchall()
    finally:
        conn.close()


def all_dates():
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _provenance = usable_sessions(conn, table="bars_1min")
        return days
    finally:
        conn.close()


def analyse(date_str):
    """Run the unmodified shared detector over this caller's windows."""
    bars = fetch_bars(date_str)
    if not bars:
        return {"date": date_str, "status": "NO_DATA", "graded": False}

    rec = detect_event7(
        bars,
        scan_lo=SCAN_LO, scan_hi=SCAN_HI,
        search_lo=SEARCH_LO, search_hi=SEARCH_HI,
        pre_lo=PRE_LO, pre_hi=PRE_HI,
        res_lo=RES_LO, res_hi=RES_HI,
    )
    rec["date"] = date_str
    rec["bars"] = len(bars)
    rec["first_bar"] = str(bars[0][0])
    rec["last_bar"] = str(bars[-1][0])
    return rec


def line_for(rec):
    """One line: date, status/grade, direction + pts, wipe_pct, section reached."""
    date = rec["date"]
    status = rec.get("status", "?")

    if not rec.get("wide_event"):
        return (f"{date}  {status:<14} "
                f"(no wide event in {_hhmm(SEARCH_LO)}-{_hhmm(SEARCH_HI)})")

    ev = rec["event"]
    wipe = rec["wipe"]
    sect = rec["section"]

    pct = wipe.get("wipe_pct")
    pct_s = "  n/a" if pct is None else f"{pct:5.1f}%"
    consumed = wipe.get("consumed_at_time")
    consumed_s = "not consumed" if consumed is None else f"consumed {consumed:%H:%M}"

    return (f"{date}  {status:<14} "
            f"{ev['direction']:<4} {ev['move_pts']:7.2f}pts "
            f"{ev['start_time']:%H:%M}->{ev['peak_time']:%H:%M} "
            f"({ev['minutes']:>3}min)  "
            f"wipe {pct_s} ({consumed_s})  "
            f"pre-{_hhmm(PRE_HI)} level reached: "
            f"{'YES' if sect['reached'] else 'no'}")


def main():
    ap = argparse.ArgumentParser(
        description="09-10am consumption check -- shared/consumption.py, "
                    "caller-supplied windows. Print-only, writes no files.")
    ap.add_argument("--date", help="one session, YYYY-MM-DD")
    ap.add_argument("--all-dates", action="store_true",
                    help="every session in shared.population.usable_sessions")
    ap.add_argument("--quiet", action="store_true",
                    help="suppress the JSON summary on stdout")
    args = ap.parse_args()

    if not args.date and not args.all_dates:
        ap.error("give --date YYYY-MM-DD or --all-dates")

    dates = [args.date] if args.date else all_dates()

    print(f"09-10am consumption -- windows: scan {_hhmm(SCAN_LO)}-{_hhmm(SCAN_HI)}, "
          f"search {_hhmm(SEARCH_LO)}-{_hhmm(SEARCH_HI)}, "
          f"pre {_hhmm(PRE_LO)}-{_hhmm(PRE_HI)}, "
          f"resolution {_hhmm(RES_LO)}-{_hhmm(RES_HI)} (UTC)")
    print()

    records = [analyse(d) for d in dates]
    for rec in records:
        print(line_for(rec))

    if not args.quiet:
        graded = [r for r in records if r.get("graded")]
        counts = {}
        for r in graded:
            counts[r["status"]] = counts.get(r["status"], 0) + 1
        summary = {
            "tool": "consumption_0910",
            "kind": "additive evidence, not a detector",
            "source_module": "shared/consumption.py (unmodified, spec-locked)",
            "writes_files": False,
            "windows_utc": {
                "scan": [_hhmm(SCAN_LO), _hhmm(SCAN_HI)],
                "search": [_hhmm(SEARCH_LO), _hhmm(SEARCH_HI)],
                "pre": [_hhmm(PRE_LO), _hhmm(PRE_HI)],
                "resolution": [_hhmm(RES_LO), _hhmm(RES_HI)],
            },
            "minute_windows": {
                "scan": [SCAN_LO, SCAN_HI],
                "search": [SEARCH_LO, SEARCH_HI],
                "pre": [PRE_LO, PRE_HI],
                "resolution": [RES_LO, RES_HI],
            },
            "n_sessions": len(records),
            "n_graded": len(graded),
            "status_counts": counts,
            "sessions": [
                {
                    "date": r["date"],
                    "status": r.get("status"),
                    "wide_event": bool(r.get("wide_event")),
                    "direction": (r.get("event") or {}).get("direction"),
                    "move_pts": (r.get("event") or {}).get("move_pts"),
                    "start_time": str((r.get("event") or {}).get("start_time") or ""),
                    "peak_time": str((r.get("event") or {}).get("peak_time") or ""),
                    "wipe_pct": (r.get("wipe") or {}).get("wipe_pct"),
                    "consumed_at_time": str(
                        (r.get("wipe") or {}).get("consumed_at_time") or ""),
                    "pre_level_reached": r.get("full_section_wipe"),
                    "bars": r.get("bars"),
                }
                for r in records
            ],
        }
        print()
        print(json.dumps(summary, indent=2, default=str))

    return 0


if __name__ == "__main__":
    sys.exit(main())
