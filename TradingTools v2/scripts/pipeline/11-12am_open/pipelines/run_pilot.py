"""Pilot run: classify one session qualitatively, then print it as a timeline.

Usage:
    "E:/1TradingApp/.venv/Scripts/python.exe" run_pilot.py 2026-08-18
    "E:/1TradingApp/.venv/Scripts/python.exe" run_pilot.py 2026-08-18 --json

Writes reports/event_1100_ladder_<date>.json next to the section root.
Thresholds are PROVISIONAL (AtomConfig.status) - this run is a naming pass,
not a calibration, and the numbers it prints are not findings.

WINDOW: census scan 10:40-12:30 UTC; the 11:00-12:00 measured frame is applied
by the detector.
POPULATION: default = the 17 usable sessions of 20 candidate dates via
`shared/population.usable_sessions`; the three overnight-rollover days
(2026-07-31, 2026-08-05, 2026-08-11) are excluded, never "missing". The old
hardcoded default was the single literal 2026-08-18.
AUTHORITY: `python run_section.py --only ladder` (also runnable standalone).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from detect_atoms import AtomConfig, census  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.population import usable_sessions  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
OUT_DIR = Path(__file__).resolve().parent.parent / "findings"

#: the clock lives at the call site, not in the detector (V8).
SCAN_LO, SCAN_HI = 640, 750
MEASURED_LO, MEASURED_HI = 660, 720
ZONES = (("SCAN_PRE", 640, 660), ("EARLY_LEG", 660, 690),
         ("LATE_LEG", 690, 720), ("SCAN_POST", 720, 750))


def fetch(date_str: str) -> list[tuple]:
    """Scan window only (10:40-12:30). Half-open, per KNOWN_ISSUES #12."""
    hh, mm = divmod(SCAN_LO, 60)
    eh, em = divmod(SCAN_HI, 60)
    with duckdb.connect(DB, read_only=True) as con:
        return con.execute(
            "SELECT bucket, open, high, low, close FROM bars_1min "
            "WHERE instrument = 'NQ' AND CAST(bucket AS DATE) = ? "
            "AND bucket >= ? AND bucket < ? ORDER BY bucket",
            [date_str, f"{date_str} {hh:02d}:{mm:02d}:00", f"{date_str} {eh:02d}:{em:02d}:00"],
        ).fetchall()


def main() -> int:
    global SCAN_LO, SCAN_HI
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dates", nargs="*", help="explicit YYYY-MM-DD sessions (default: shared population)")
    ap.add_argument("--date", help="one session (same as positional)")
    ap.add_argument("--json", action="store_true", help="also print the JSON")
    ap.add_argument("--scan-lo", type=int, default=SCAN_LO)
    ap.add_argument("--scan-hi", type=int, default=SCAN_HI)
    ns = ap.parse_args()
    SCAN_LO, SCAN_HI = ns.scan_lo, ns.scan_hi
    date_list = list(ns.dates) + ([ns.date] if ns.date else [])
    if not date_list:
        con = duckdb.connect(DB, read_only=True)
        try:
            date_list, _pop = usable_sessions(con, "bars_1min")
        finally:
            con.close()

    as_json = ns.json
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written = 0

    for date_str in date_list:
        bars = fetch(date_str)
        if not bars:
            print(f"{date_str}: NO BARS in {SCAN_LO//60:02d}:{SCAN_LO%60:02d}"
                  f"-{SCAN_HI//60:02d}:{SCAN_HI%60:02d} - data gap, not a no-fire result")
            continue

        atom_cfg = AtomConfig(conflict_body_frac=0.30, flat_range_pts=2.0,
                              relative_flat_frac=0.60, max_pattern_bars=15,
                              min_run_bars=2, status="provisional")
        result = census(bars, atom_cfg, scan_lo=SCAN_LO, scan_hi=SCAN_HI,
                        measured_lo=MEASURED_LO, measured_hi=MEASURED_HI,
                        zones=ZONES)
        result["date"] = date_str
        result["n_bars"] = len(bars)
        result["source"] = DB

        (OUT_DIR / f"event_1100_ladder_{date_str}.json").write_text(
            json.dumps(result, indent=2, default=str), encoding="utf-8")
        written += 1

        if as_json:
            print(json.dumps(result, indent=2, default=str))
            continue

        cfg = result["config"]
        print(f"\n=== {date_str}  {result['n_bars']} bars  "
              f"10:40-12:30  (thresholds: {cfg['status']}) ===")
        cov = result["coverage"]
        print(f"partition_exact={cov['partition_exact']}  "
              f"unreachable={cov['labels_unreachable'] or 'none'}\n")

        print(f"{'#':>3} {'label':<11} {'start':<6} {'end':<6} {'min':>3} "
              f"{'extent':>7} {'zone':<10} frame")
        for i, s in enumerate(result["segments"], 1):
            print(f"{i:>3} {s['label']:<11} "
                  f"{str(s['start_time'])[11:16]:<6} {str(s['end_time'])[11:16]:<6} "
                  f"{s['bars']:>3} {s['extent_pts']:>7.2f} {s['zone']:<10} "
                  f"{'Y' if s['in_frame'] else '.'}")

        counts: dict[str, int] = {}
        for s in result["segments"]:
            counts[s["label"]] = counts.get(s["label"], 0) + 1
        total = len(result["segments"])
        print(f"\nsegments={total}  " + "  ".join(
            f"{k}={v}/{total} ({100*v/total:.0f}%)" for k, v in sorted(counts.items())))

        pats = result["patterns"]
        named = [p for p in pats if p["named"]]
        print(f"patterns={len(pats)}  named={len(named)}  unnamed={len(pats)-len(named)}")
        for p in pats:
            if p["named"]:
                print(f"  {p['pattern']:<12} {str(p['start'])[11:16]}-{str(p['end'])[11:16]} "
                      f"({p['bars']}min, {p['atoms']} atoms)")

    return 0 if written else 1


if __name__ == "__main__":
    raise SystemExit(main())
