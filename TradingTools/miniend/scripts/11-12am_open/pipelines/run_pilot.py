"""Pilot run: classify one session qualitatively, then print it as a timeline.

Usage:
    "E:/1TradingApp/.venv/Scripts/python.exe" run_pilot.py 2026-08-18
    "E:/1TradingApp/.venv/Scripts/python.exe" run_pilot.py 2026-08-18 --json

Writes reports/event_1100_ladder_<date>.json next to the section root.
Thresholds are PROVISIONAL (AtomConfig.status) - this run is a naming pass,
not a calibration, and the numbers it prints are not findings.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from detect_atoms import (SCAN_LO, SCAN_HI, AtomConfig, census)  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
OUT_DIR = Path(__file__).resolve().parent.parent / "reports"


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
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    date_str = args[0] if args else "2026-08-18"
    as_json = "--json" in sys.argv

    bars = fetch(date_str)
    if not bars:
        print(f"{date_str}: NO BARS in {SCAN_LO//60:02d}:{SCAN_LO%60:02d}"
              f"-{SCAN_HI//60:02d}:{SCAN_HI%60:02d} - data gap, not a no-fire result")
        return 1

    result = census(bars, AtomConfig())
    result["date"] = date_str
    result["n_bars"] = len(bars)
    result["source"] = DB

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"event_1100_ladder_{date_str}.json").write_text(
        json.dumps(result, indent=2, default=str), encoding="utf-8")

    if as_json:
        print(json.dumps(result, indent=2, default=str))
        return 0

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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
