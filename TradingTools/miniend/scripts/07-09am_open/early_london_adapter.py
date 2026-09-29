"""Normalize early-London source results to miniend.result/1.0."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
from typing import Any

SOURCE = Path(__file__).with_name("early_london_measurement.py")
SPEC = importlib.util.spec_from_file_location("early_london_measurement_runtime", SOURCE)
assert SPEC and SPEC.loader
core = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(core)
CONTRACT = "miniend.result/1.0"


def normalize(result: dict[str, Any]) -> dict[str, Any]:
    windows = result.get("windows", {})
    return {
        "contract": CONTRACT,
        "result_type": "event_measurement",
        "module": "early_london_measurement",
        "module_version": "0.1",
        "generated_at_utc": None,
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": result.get("date"),
        "resolution": result.get("resolution", "1min"),
        "aggregation_period": "1d",
        "coverage": windows.get("core", {}).get("coverage", {"status": result.get("status", "MISSING")}),
        "windows": windows,
        "events": [],
        "measurements": {
            name: {key: value for key, value in values.items() if key != "coverage"}
            for name, values in windows.items()
        },
        "features": result.get("features", {}),
        "labels": result.get("labels", {}),
        "comparisons": {},
        "warnings": result.get("warnings", []),
        "source": {"module": "early_london_measurement.py", "database": str(core.DB_PATH)},
        "legacy": {"source_schema": "early_london_measurement"},
    }


def normalize_aggregate(result: dict[str, Any]) -> dict[str, Any]:
    sessions = [normalize(item) for item in result.get("sessions", [])]
    return {
        "contract": CONTRACT,
        "result_type": "aggregate",
        "module": "early_london_measurement",
        "module_version": "0.1",
        "generated_at_utc": None,
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": None,
        "resolution": "1min",
        "aggregation_period": "all_available",
        "coverage": {"status": "NOT_APPLICABLE"},
        "windows": {},
        "events": [],
        "measurements": {},
        "features": {},
        "labels": {},
        "comparisons": {"sessions": sessions},
        "warnings": [],
        "source": {"module": "early_london_measurement.py", "database": str(core.DB_PATH)},
        "legacy": {"source_schema": "early_london_all"},
    }


def normalize_file(path: Path) -> dict[str, Any]:
    result = json.loads(path.read_text(encoding="utf-8"))
    return normalize_aggregate(result) if "sessions" in result else normalize(result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = normalize_file(args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
