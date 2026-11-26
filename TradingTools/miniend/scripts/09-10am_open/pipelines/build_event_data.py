"""Normalize 09–10am legacy scanner results for the event_data repository.

This adapter does not change detector logic. It calls existing scanner
functions in memory, maps their outputs into the common envelope, and writes
one JSON record per module/session plus a manifest.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent))          # scripts/ — shared/ lives there
from shared.coverage import coverage_from_counts  # noqa: E402
from shared.measurements import normalize_surge  # noqa: E402
DEFAULT_DB = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
CONTRACT = "miniend.result/1.0"

SCANNERS = {
    # 0900_0910 shape moved to shared/opening_shape.py (all anchors).
    # Kept as a label so existing event_data records still resolve, but
    # no section-local module is loaded for it any more.
    "0915_1000": "event_0915_1000_patterns",
    "0919_drop": "event_0919_drop_scanner",
}

# Secondary analyzers that measure their own event/leg evidence. They are
# repository modules with distinct scopes, not more 09-10am pattern labels.
EVENT_MODULES = {
    # Both leg measurements now live in ONE owner. The two threshold sets stay
    # separate and are supplied BY THE CALLER (below), never by the module.
    "event_length": "legs",      # 15-tick sustained-leg set
    "phase": "legs",             # 20-tick phase-leg set
    "london_open": "event_london_opening",
}

#: The caller-owned threshold sets for `tools/legs.py`. Stated here, explicitly,
#: because changing any value changes every published `/17` rate.
SUSTAINED_LEG_SET = {"threshold_ticks": 15, "settle_ticks": 10, "min_bars": 3}
PHASE_LEG_SET = {"start_ticks": 20, "start_min_bars": 3, "end_opp_bars": 3}

# Reusable 15-second normalization. It is a caller-supplied methodology, not a
# fixed event, so it is stored as a separate evidence stream rather than as a
# per-event repository module. The primitive itself lives in scripts/shared/
# because more than one section tool consumes it.
NORMALIZER_MODULE = "shared.measurements"
NORMALIZER_SOURCE_FILE = "shared/measurements.py"
NORMALIZER_WINDOWS = {
    "london_surge": {
        "name": "london_surge",
        "start_utc": "08:58",
        "end_utc": "09:15",
        "baseline_utc": "08:58",
        "min_range_ticks": 14.0,
    },
}

EXPECTED_BARS = {
    "0900_0910": 10,
    "0915_1000": 45,
    "0919_drop": 7,
    "event_length": 61,
    "phase": 76,
    "london_open": 120,
}


def load_scanner(name: str):
    path = ROOT / "tools" / f"{name}.py"
    if not path.exists():
        path = ROOT / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def duckdb_connection():
    import duckdb
    return duckdb.connect(str(DEFAULT_DB), read_only=True)


def coverage(status: str, expected: int, observed: int) -> dict[str, Any]:
    """Call-site wrapper; the arithmetic lives in shared/coverage.py."""
    return coverage_from_counts(observed, expected, status)


def normalize_result(module_key: str, source: dict[str, Any], raw_bars: int, generated_at: str) -> dict[str, Any]:
    session_date = source.get("date")
    if not session_date:
        return {
            "contract": CONTRACT,
            "result_type": "event_measurement",
            "module": SCANNERS[module_key],
            "module_version": "legacy-source/1",
            "generated_at_utc": generated_at,
            "instrument": "NQ",
            "time_basis": "UTC",
            "session_date": None,
            "resolution": "1min",
            "aggregation_period": "1d",
            "coverage": coverage("MISSING", EXPECTED_BARS[module_key], 0),
            "windows": {}, "events": [], "measurements": {}, "features": {}, "labels": {},
            "comparisons": {}, "warnings": [{"code": "MISSING_RESULT", "path": "source", "message": "Scanner returned no result."}],
            "source": {"module": SCANNERS[module_key] + ".py", "source_schema": "legacy"},
            "legacy": {"source_result": source},
        }
    expected = EXPECTED_BARS[module_key]
    if module_key == "0915_1000":
        # The source fetches 09:00-10:00 for early-direction context, but
        # the event classifier owns the 09:15-10:00 core (45 bars).
        observed = min(raw_bars, EXPECTED_BARS[module_key]) if raw_bars >= EXPECTED_BARS[module_key] else raw_bars
    else:
        observed = raw_bars
    status = "COMPLETE" if observed == expected else "PARTIAL" if observed else "MISSING"
    measurements = {key: value for key, value in source.items() if key not in {"date", "windows", "pattern", "category", "range_type", "aftermath", "prediction", "resistance", "flow", "boxes"}}
    features = {}
    labels = {}
    if "pattern" in source:
        labels["pattern"] = source["pattern"]
    if "category" in source:
        labels["category"] = source["category"]
    if "range_type" in source:
        labels["range_type"] = source["range_type"]
    if "aftermath" in source:
        labels["aftermath"] = source["aftermath"]
    if "prediction" in source:
        features["legacy_prediction"] = source["prediction"]
    if source.get("resistance") is not None:
        features["resistance"] = source["resistance"]
    if source.get("flow") is not None:
        features["flow"] = source["flow"]
    if source.get("boxes") is not None:
        events = [{"type": "BOX_FLAG", **box} for box in source["boxes"]]
    else:
        events = []
    return {
        "contract": CONTRACT,
        "result_type": "event_measurement",
        "module": SCANNERS[module_key],
        "module_version": "legacy-source/1",
        "generated_at_utc": generated_at,
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": session_date,
        "resolution": "1min",
        "aggregation_period": "1d",
        "coverage": coverage(status, expected, observed),
        "windows": {}, "events": events, "measurements": measurements,
        "features": features, "labels": labels, "comparisons": {},
        "warnings": [] if status == "COMPLETE" else [{"code": status, "path": "coverage", "message": "Source scanner did not meet the declared bar count."}],
        "source": {"module": SCANNERS[module_key] + ".py", "database": str(DEFAULT_DB), "source_schema": "legacy"},
        "legacy": {"source_result": source},
    }


def run_event_module(module_key: str, module_name: str, day: date, generated_at: str) -> dict[str, Any]:
    """Run a secondary analyzer and normalize its own event evidence."""
    module = load_scanner(module_name)
    warnings: list[dict[str, str]] = []
    resolution = "1min"
    if module_key == "event_length":
        result = module.measure_session(day.isoformat(), **SUSTAINED_LEG_SET) or {}
        events = []
        for key in ("event1", "event2"):
            value = result.get(key)
            if value:
                events.append({"type": "SUSTAINED_LEG", "leg": key, **value})
        source = {k: v for k, v in result.items() if k not in {"event1", "event2"}}
        record_events, source, observed = events, source, int(result.get("total_bars") or 0)
        labels = {"phase": result.get("phase", "UNKNOWN")} if result.get("phase") else {}
    elif module_key == "phase":
        bars = module.fetch_bars(duckdb_connection(), day.isoformat())
        result = module.classify_session(bars, **PHASE_LEG_SET) or {}
        record_events = [{"type": "PHASE_LEG", **leg} for leg in result.get("detected", [])]
        # A session can hold several legs. Report counts per class, not a
        # joined string, so "two LATE_LEG legs" is not read as one phase.
        class_counts = Counter(
            leg.get("class", "UNKNOWN") for leg in record_events
            if not leg.get("_ignored_by_priority")
        )
        source = {
            "primary_fired": result.get("primary_fired"),
            "leg_class_counts": dict(class_counts),
            "leg_count": len(record_events),
        }
        observed = len(bars)
        labels = {
            "phase_leg_classes": dict(class_counts),
            "phase_leg_count": len(record_events),
            "primary_phase": result.get("summary", ["NONE"])[0] if result.get("summary") else "NONE",
        }
    else:
        resolution = "15sec"
        result = module.analyze_event_0900(day.isoformat(), "15sec") or {}
        status = result.get("status", "NO_PEAK" if result.get("error") else "COMPLETE")
        has_peak = status == "COMPLETE" and not result.get("error")
        # The engine's completed event is a peak PLUS a terminating sell scan.
        sell = result.get("sell") or {}
        sell_ended = bool(sell.get("event_ended"))
        record_events = [{"type": "LONDON_OPEN_PEAK", **result}] if has_peak else []
        source = {k: v for k, v in result.items() if k != "detected"}
        observed = 120 if has_peak else 0
        labels = {
            "london_open_peak_detected": has_peak,
            "analyzer_status": status,
            "sell_event_ended": sell_ended,
            "event_confirmed": bool(has_peak and sell_ended),
        }
    if not observed:
        warnings.append({"code": "MISSING_DATA", "path": "coverage", "message": "Source analyzer returned no bars."})
    elif observed < EXPECTED_BARS[module_key]:
        warnings.append({"code": "PARTIAL_COVERAGE", "path": "coverage", "message": "Source analyzer had fewer bars than the declared window."})
    return {
        "contract": CONTRACT,
        "result_type": "event_measurement",
        "module": module_name,
        "module_version": "legacy-source/1",
        "generated_at_utc": generated_at,
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": day.isoformat(),
        "resolution": resolution,
        "aggregation_period": "1d",
        "coverage": coverage("COMPLETE" if observed >= EXPECTED_BARS[module_key] else ("MISSING" if not observed else "PARTIAL"), EXPECTED_BARS[module_key], observed),
        "windows": {}, "events": record_events,
        "measurements": source, "features": {}, "labels": labels, "comparisons": {},
        "warnings": warnings,
        "source": {"module": module_name + ".py", "database": str(DEFAULT_DB), "source_schema": "legacy", "scope_note": "Secondary analyzer with its own declared window."},
        "legacy": {"source_result": source},
    }


def run_normalizer(day: date) -> dict[str, Any]:
    """Produce 15-second normalized-surge evidence for one session.

    Stored as a separate evidence stream because the methodology is reusable and
    its window is caller-supplied, unlike the fixed event modules.
    """
    connection = duckdb_connection()
    try:
        rows = connection.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_15sec "
            "WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
            "AND CAST(bucket AS TIME) >= TIME '08:58:00' AND CAST(bucket AS TIME) < TIME '09:15:00' "
            "ORDER BY bucket", [day]
        ).fetchall()
    finally:
        connection.close()
    windows = {}
    for key, config in NORMALIZER_WINDOWS.items():
        payload = normalize_surge(rows, **{
            field: config[field] for field in ("start_utc", "end_utc", "baseline_utc", "min_range_ticks", "name")
        })
        windows[key] = payload
    statuses = {key: payload.get("status") for key, payload in windows.items()}
    complete = sum(1 for status in statuses.values() if status == "COMPLETE")
    return {
        "contract": CONTRACT,
        "result_type": "normalized_measurement",
        "module": NORMALIZER_MODULE,
        "module_version": "reusable-normalizer/1",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": day.isoformat(),
        "resolution": "15sec",
        "aggregation_period": "1d",
        "coverage": coverage(
            "COMPLETE" if complete == len(windows) else ("MISSING" if not rows else "PARTIAL"),
            len(windows), complete,
        ),
        "windows": windows,
        "events": [],
        "measurements": {
            key: {field: payload.get(field) for field in
                  ("event_range_ticks", "minutes_to_peak", "drop_pct_of_event",
                   "last_drop_pct_of_event", "recovery_pct_of_drop", "broke_below_baseline")}
            for key, payload in windows.items()
        },
        "features": {key: payload.get("peak_ts") for key, payload in windows.items()},
        "labels": {f"{key}_status": payload.get("status") for key, payload in windows.items()},
        "comparisons": {},
        "warnings": [] if complete == len(windows) else [
            {"code": "INCOMPLETE_NORMALIZATION", "path": "windows",
             "message": "One or more normalized windows did not complete."}
        ],
        "source": {
            "module": NORMALIZER_MODULE + ".py",
            "database": str(DEFAULT_DB),
            "table": "bars_15sec",
            "source_schema": "reusable-normalizer",
        },
        "legacy": {},
    }


def run_day(day: date, db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    output = {"session_date": day.isoformat(), "generated_at_utc": generated_at, "records": {}}
    for module_key, name in SCANNERS.items():
        scanner = load_scanner(name)
        if module_key == "0900_0910":
            bars = scanner.fetch_bars(day.isoformat())
            source = scanner.classify_session(bars)
            output["records"][module_key] = normalize_result(module_key, source or {}, len(bars), generated_at)
        elif module_key == "0915_1000":
            bars = scanner.fetch_bars(day.isoformat())
            source = scanner.classify_session(bars)
            output["records"][module_key] = normalize_result(module_key, source or {}, len(bars), generated_at)
        elif module_key == "0919_drop":
            bars = scanner.fetch_bars(day.isoformat())
            source = scanner.classify_0919(day.isoformat(), bars)
            output["records"][module_key] = normalize_result(module_key, source or {}, len(bars), generated_at)
        else:
            bars = scanner.fetch_bars(day.isoformat())
            source = {"date": day.isoformat(), "boxes": scanner.find_boxes(bars)}
            output["records"][module_key] = normalize_result(module_key, source, len(bars), generated_at)
    for module_key, name in EVENT_MODULES.items():
        output["records"][module_key] = run_event_module(module_key, name, day, generated_at)
    output["normalized_15s"] = run_normalizer(day)
    return output


def markdown_for_record(record: dict[str, Any]) -> str:
    lines = [f"# {record['module']} — {record['session_date']}", "", f"Coverage: `{record['coverage']['status']}` ({record['coverage']['observed_bars']}/{record['coverage']['expected_bars']} bars)", ""]
    lines += ["## Labels", ""]
    lines += [f"- `{key}`: `{value}`" for key, value in record.get("labels", {}).items()] or ["- None"]
    lines += ["", "## Measurements", "", "| Field | Value |", "|---|---:|"]
    for key, value in record.get("measurements", {}).items():
        if isinstance(value, (dict, list)):
            value = json.dumps(value, sort_keys=True)
        lines.append(f"| `{key}` | {value} |")
    if record.get("features"):
        lines += ["", "## Features", "", "```json", json.dumps(record["features"], indent=2), "```"]
    if record.get("events"):
        lines += ["", "## Events", "", f"Count: `{len(record['events'])}`", "", "```json", json.dumps(record["events"], indent=2), "```"]
    if record.get("warnings"):
        lines += ["", "## Warnings", "", "```json", json.dumps(record["warnings"], indent=2), "```"]
    return "\n".join(lines) + "\n"


def write_day(result: dict[str, Any], repository: Path) -> list[Path]:
    normalized = repository / "normalized"
    reports = repository / "reports"
    normalized.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    written = []
    day = result["session_date"]
    for module_key, record in result["records"].items():
        # JSON is the authority. Per-day Markdown is NOT generated: 8 modules x
        # 20 sessions = 160 near-duplicate files that drift from the JSON and
        # from each other. Rolled-up reports are rendered from the JSON on
        # demand by compose_*_report.py instead.
        path = normalized / module_key / f"{day}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=2, default=str) + "\n", encoding="utf-8")
        written.append(path)
    normalized_15s = result.get("normalized_15s")
    if normalized_15s:
        res15 = repository / "normalized_15s"
        res15.mkdir(parents=True, exist_ok=True)
        path = res15 / f"{day}.json"
        path.write_text(json.dumps(normalized_15s, indent=2, default=str) + "\n", encoding="utf-8")
        written.append(path)
    manifest = repository / "manifest.json"
    manifest.write_text(json.dumps({"schema": "miniend.event_data/1", "sessions": [day], "generated_at_utc": result["generated_at_utc"], "modules": list(SCANNERS)}, indent=2) + "\n", encoding="utf-8")
    written.append(manifest)
    return written


def available_days(db_path: Path = DEFAULT_DB) -> list[date]:
    import duckdb
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        rows = connection.execute(
            "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min "
            "WHERE instrument = 'NQ' ORDER BY 1"
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        connection.close()


def run_all_days(db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    days = available_days(db_path)
    return {
        "sessions": [run_day(day, db_path) for day in days],
        "candidate_dates": [day.isoformat() for day in days],
    }


def write_all_days(result: dict[str, Any], repository: Path) -> list[Path]:
    written: list[Path] = []
    for session in result["sessions"]:
        written.extend(write_day(session, repository))
    manifest = repository / "manifest.json"
    manifest.write_text(json.dumps({
        "schema": "miniend.event_data/1",
        "sessions": result["candidate_dates"],
        "generated_at_utc": result["sessions"][-1]["generated_at_utc"] if result["sessions"] else None,
        "modules": list(SCANNERS),
    }, indent=2) + "\n", encoding="utf-8")
    written.append(manifest)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--date", type=date.fromisoformat)
    group.add_argument("--all-dates", action="store_true")
    parser.add_argument("--repository", type=Path, default=ROOT / "event_data")
    args = parser.parse_args()
    if args.all_dates:
        written = write_all_days(run_all_days(), args.repository)
    else:
        written = write_day(run_day(args.date), args.repository)
    print(json.dumps({"written": [str(path) for path in written]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
