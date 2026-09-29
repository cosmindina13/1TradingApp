"""Build normalized 11-12am evidence from the shared structural detectors.

Runs every detector in memory over all available sessions and writes one JSON
record per module per session. JSON is the authority; Markdown is generated
from it by `compose_reports.py`.

This adapter owns no detection logic. Algorithms come from
`shared/structure.py`; parameters come from `section_config.py`.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

import section_config as cfg
from shared.structure import bucket_by_start, detect_boxes, detect_legs, detect_runs, filter_by_report_floor

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE / "event_data"
CONTRACT = "miniend.result/1.0"

MODULES = ("legs", "runs", "boxes")


def connection():
    return duckdb.connect(cfg.DB_PATH, read_only=True)


def available_days() -> list[date]:
    conn = connection()
    try:
        rows = conn.execute(
            "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min "
            "WHERE instrument = ? ORDER BY 1", [cfg.INSTRUMENT]
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        conn.close()


def fetch_bars(conn, day: date) -> list[tuple]:
    """Scan-context bars (10:50-12:05) with volume."""
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
        [cfg.INSTRUMENT, f"{day.isoformat()} {cfg.SCAN_START}", f"{day.isoformat()} {cfg.SCAN_END}"],
    ).fetchall()


def hour_bars(bars: list[tuple]) -> list[tuple]:
    """Restrict to the measured 11:00-12:00 hour."""
    out = []
    for bar in bars:
        minute = bar[0].hour * 60 + bar[0].minute
        if 660 <= minute < 720:
            out.append(bar)
    return out


def coverage(observed: int, expected: int = cfg.EXPECTED_BARS) -> dict[str, Any]:
    return {
        "status": "COMPLETE" if observed == expected else ("PARTIAL" if observed else "MISSING"),
        "expected_bars": expected,
        "observed_bars": observed,
        "missing_bars": max(0, expected - observed),
    }


def record(module: str, day: date, cov: dict[str, Any], measurements: dict[str, Any],
           events: list[dict[str, Any]], labels: dict[str, Any]) -> dict[str, Any]:
    return {
        "contract": CONTRACT,
        "result_type": "event_measurement",
        "module": module,
        "module_version": "shared-structure/1",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "instrument": cfg.INSTRUMENT,
        "time_basis": "UTC",
        "session_date": day.isoformat(),
        "resolution": "1min",
        "aggregation_period": "1d",
        "window_utc": f"{cfg.HOUR_START[:5]}-{cfg.HOUR_END[:5]}",
        "scan_window_utc": f"{cfg.SCAN_START[:5]}-{cfg.SCAN_END[:5]}",
        "coverage": cov,
        "events": events,
        "measurements": measurements,
        "labels": labels,
        "warnings": [] if cov["status"] == "COMPLETE" else [
            {"code": cov["status"], "path": "coverage",
             "message": "Session does not have a complete 11:00-12:00 bar set."}
        ],
        "source": {"module": "shared/structure.py", "parameters": "11-12am_open/section_config.py"},
        "thresholds": {
            "legs": {"start_ticks": cfg.LEG_CONFIG.start_ticks, "start_min_bars": cfg.LEG_CONFIG.start_min_bars,
                     "end_opp_bars": cfg.LEG_CONFIG.end_opp_bars, "status": "first estimate from 09-10am, unvalidated here"},
            "runs": {"tick_threshold": cfg.RUN_CONFIG.tick_threshold, "settle_ticks": cfg.RUN_CONFIG.settle_ticks,
                     "min_surge": cfg.RUN_CONFIG.min_surge, "status": "first estimate from 09-10am, unvalidated here"},
            "boxes": {"drop_ticks": cfg.BOX_CONFIG.drop_ticks, "box_band_pt": cfg.BOX_CONFIG.box_band_pt,
                      "chop_min_bars": cfg.BOX_CONFIG.chop_min_bars, "recover_ticks": cfg.BOX_CONFIG.recover_ticks,
                      "recover_window": cfg.BOX_CONFIG.recover_window, "status": "first estimate from 09-10am, unvalidated here"},
        },
    }


def run_day(day: date) -> dict[str, Any]:
    conn = connection()
    try:
        scan = fetch_bars(conn, day)
    finally:
        conn.close()
    hour = hour_bars(scan)
    cov = coverage(len(hour))

    # --- legs (scan context, so a leg starting at 10:52 is not truncated) ---
    legs = filter_by_report_floor(detect_legs(scan, cfg.LEG_CONFIG), cfg.LEG_CONFIG.min_report_pts)
    bucket_counts = bucket_by_start(legs, cfg.LEG_CONFIG.buckets)
    durations = [leg["duration_min"] for leg in legs]
    leg_record = record(
        "legs", day, cov,
        measurements={
            "leg_count": len(legs),
            "bucket_counts": bucket_counts,
            "direction_counts": dict(Counter(leg["direction"] for leg in legs)),
            "total_duration_min": sum(durations),
            "max_duration_min": max(durations) if durations else 0,
        },
        events=[{"type": "LEG", **leg} for leg in legs],
        labels={"legs_detected": bool(legs), "leg_count": len(legs)},
    )

    # --- runs (measured hour, baseline = first close of the hour) ---
    runs = detect_runs(hour, cfg.RUN_CONFIG)
    run_record = record(
        "runs", day, cov,
        measurements={
            "run_count": len(runs),
            "direction_counts": dict(Counter(r["direction"] for r in runs)),
            "total_duration_min": sum(r["duration_min"] for r in runs),
            "max_duration_min": max((r["duration_min"] for r in runs), default=0),
        },
        events=[{"type": "RUN", **run} for run in runs],
        labels={"runs_detected": bool(runs), "run_count": len(runs)},
    )

    # --- boxes (scan context so the drop before a box is visible) ---
    boxes = detect_boxes(scan, cfg.BOX_CONFIG)
    box_record = record(
        "boxes", day, cov,
        measurements={
            "box_count": len(boxes),
            "body_bars": [b["body_bars"] for b in boxes],
            "box_height_pt": [b["box_height_pt"] for b in boxes],
        },
        events=[{"type": "BOX_FLAG", **b} for b in boxes],
        labels={"boxes_detected": bool(boxes), "box_count": len(boxes)},
    )

    return {"session_date": day.isoformat(), "generated_at_utc": leg_record["generated_at_utc"],
            "records": {"legs": leg_record, "runs": run_record, "boxes": box_record}}


def write_all_days(days: list[date], repository: Path) -> list[Path]:
    normalized = repository / "normalized"
    written: list[Path] = []
    for day in days:
        result = run_day(day)
        for module, rec in result["records"].items():
            path = normalized / module / f"{day.isoformat()}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(rec, indent=2, default=str) + "\n", encoding="utf-8")
            written.append(path)
    manifest = {
        "schema": "miniend.event_data/1",
        "section": "11-12am_open",
        "window_utc": f"{cfg.HOUR_START[:5]}-{cfg.HOUR_END[:5]}",
        "sessions": [d.isoformat() for d in days],
        "modules": list(MODULES),
        "algorithms": "shared/structure.py",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }
    repository.mkdir(parents=True, exist_ok=True)
    (repository / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    written.append(repository / "manifest.json")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all-dates", action="store_true", default=True)
    group.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    args = parser.parse_args()
    days = [args.date] if args.date else available_days()
    written = write_all_days(days, args.repository)
    print(f"[build] {len(days)} sessions -> {len(written)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
