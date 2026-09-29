"""Descriptive 08:00-09:00 UTC early-London measurement module."""
from __future__ import annotations

import argparse
import json
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any, Iterable

import duckdb

DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
INSTRUMENT = "NQ"
TICK = 0.25
WINDOWS = {
    "prior_context": (time(6,45), time(7,50), 65),
    "pre_boundary": (time(7,50), time(8,0), 10),
    "core": (time(8,0), time(9,0), 60),
    "context": (time(7,30), time(9,15), 105),
    "follow_through": (time(9,0), time(9,15), 15),
}
Row = tuple[datetime, float, float, float, float, int]


def combine(day: date, value: time) -> datetime:
    return datetime.combine(day, value)


def slice_rows(rows: Iterable[Row], day: date, start: time, end: time) -> list[Row]:
    lo, hi = combine(day, start), combine(day, end)
    return sorted((r for r in rows if lo <= r[0] < hi), key=lambda r: r[0])


def expected_timestamps(day: date, start: time, end: time) -> list[datetime]:
    out, cur = [], combine(day, start)
    while cur < combine(day, end):
        out.append(cur)
        cur += timedelta(minutes=1)
    return out


def coverage(rows: list[Row], day: date, name: str) -> dict[str, Any]:
    start, end, expected_bars = WINDOWS[name]
    stamps = [r[0] for r in rows]
    expected = expected_timestamps(day, start, end)
    missing = [x for x in expected if x not in set(stamps)]
    duplicates = max(0, len(stamps) - len(set(stamps)))
    return {"window": name, "status": "COMPLETE" if not missing and not duplicates and len(rows) == expected_bars else ("MISSING" if not rows else "PARTIAL"), "expected_bars": expected_bars, "observed_bars": len(rows), "missing_bars": len(missing), "duplicate_bars": duplicates, "missing_timestamps": [x.isoformat() for x in missing]}


def measure(rows: list[Row], day: date, name: str, baseline: float | None = None) -> dict[str, Any]:
    cov = coverage(rows, day, name)
    if not rows:
        return {"coverage": cov, "net_points": None, "range_points": None, "path_points": None, "efficiency": None, "direction": "UNKNOWN", "strength": "UNKNOWN", "volume_total": None, "volume_average": None, "baseline_volume_ratio": None}
    opens = [r[1] for r in rows]; highs = [r[2] for r in rows]; lows = [r[3] for r in rows]; closes = [r[4] for r in rows]; vols = [r[5] for r in rows]
    net = closes[-1] - opens[0]; high, low = max(highs), min(lows); rng = high-low; path = sum(r[2]-r[3] for r in rows)
    direction = "UP" if net > 0 else ("DOWN" if net < 0 else "FLAT")
    eff = abs(net) / rng if rng else 0.0
    strength = "FLAT" if direction == "FLAT" else ("STRONG" if eff >= .6 else ("MODERATE" if eff >= .4 else "WEAK"))
    total = sum(vols); avg = total / len(vols)
    return {"coverage": cov, "net_points": round(net, 2), "range_points": round(rng, 2), "path_points": round(path, 2), "up_excursion_points": round(high-opens[0], 2), "down_excursion_points": round(opens[0]-low, 2), "efficiency": round(eff, 4), "direction": direction, "strength": strength, "volume_total": total, "volume_average": round(avg, 2), "baseline_volume_ratio": round(total / (baseline * len(rows)), 4) if baseline else None}


def load_rows(conn: duckdb.DuckDBPyConnection, day: date) -> list[Row]:
    rows = conn.execute("SELECT bucket, open, high, low, close, volume FROM bars_1min WHERE instrument=? AND bucket>=? AND bucket<? ORDER BY bucket", [INSTRUMENT, combine(day,time(6,45)), combine(day,time(9,15))]).fetchall()
    return [(r[0],float(r[1]),float(r[2]),float(r[3]),float(r[4]),int(r[5])) for r in rows]


def analyze_day(day: date, db_path: Path = DB_PATH) -> dict[str, Any]:
    conn = duckdb.connect(str(db_path), read_only=True)
    try: rows = load_rows(conn, day)
    finally: conn.close()
    baseline_rows = slice_rows(rows, day, time(7), time(8))
    baseline = sum(r[5] for r in baseline_rows) / len(baseline_rows) if baseline_rows else None
    segments = {name: measure(slice_rows(rows, day, *WINDOWS[name][:2]), day, name, baseline) for name in WINDOWS}
    core = segments["core"]
    status = "COMPLETE" if core["coverage"]["status"] == "COMPLETE" else core["coverage"]["status"]
    return {"date": day.isoformat(), "status": status, "resolution": "1min", "windows": segments, "features": {"core_flat": core["direction"] == "FLAT", "core_volume_expanded": (core["baseline_volume_ratio"] or 0) >= 1.3, "insufficient_coverage": status != "COMPLETE"}, "labels": {"core_direction": core["direction"], "core_strength": core["strength"]}, "warnings": [] if status == "COMPLETE" else [{"code": status, "path": "windows.core", "message": "Core coverage is not complete."}]}


def main() -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--date", required=True); parser.add_argument("--db", type=Path, default=DB_PATH); args = parser.parse_args(); print(json.dumps(analyze_day(date.fromisoformat(args.date), args.db), indent=2)); return 0
if __name__ == "__main__": raise SystemExit(main())
