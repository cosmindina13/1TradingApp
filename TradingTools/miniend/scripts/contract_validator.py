"""Read-only validator for the miniend result contract.

This validates the normalized envelope only. It does not claim that legacy
scanner files already conform; adapters must create normalized results first.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

CONTRACT = "miniend.result/1.0"
REQUIRED = {"contract", "result_type", "module", "instrument", "time_basis", "session_date", "resolution", "aggregation_period", "coverage"}
COVERAGE_STATUSES = {"COMPLETE", "PARTIAL", "MISSING", "AMBIGUOUS", "NOT_APPLICABLE"}
COVERAGE_COUNT_FIELDS = ("expected_bars", "observed_bars", "missing_bars", "duplicate_bars")
NUMERIC_MEASUREMENT_KEYS = {
    "net_points",
    "range_points",
    "path_points",
    "up_excursion_points",
    "down_excursion_points",
    "efficiency",
    "volume_total",
    "volume_average",
    "local_volume_ratio",
    "baseline_volume_ratio",
    "duration_minutes",
    "bar_count",
    "recovery_ratio",
    "follow_through_points",
}


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_result(result: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(result, dict):
        return ["result must be an object"]
    missing = sorted(REQUIRED - result.keys())
    if missing:
        errors.append("missing required fields: " + ", ".join(missing))
    if result.get("contract") != CONTRACT:
        errors.append(f"contract must be {CONTRACT!r}")
    if result.get("time_basis") != "UTC":
        errors.append("time_basis must be UTC")
    coverage = result.get("coverage")
    if not isinstance(coverage, dict):
        errors.append("coverage must be an object")
    else:
        status = coverage.get("status")
        if status not in COVERAGE_STATUSES:
            errors.append(f"coverage.status must be one of {sorted(COVERAGE_STATUSES)}")
        if status != "NOT_APPLICABLE":
            absent_counts = [key for key in COVERAGE_COUNT_FIELDS if key not in coverage]
            if absent_counts:
                errors.append("coverage counts are required: " + ", ".join(absent_counts))
            else:
                for key in COVERAGE_COUNT_FIELDS:
                    value = coverage[key]
                    if not _is_number(value):
                        errors.append(f"coverage.{key} must be an integer")
                if not any("coverage." in error for error in errors):
                    expected = coverage["expected_bars"]
                    observed = coverage["observed_bars"]
                    missing_bars = coverage["missing_bars"]
                    duplicates = coverage["duplicate_bars"]
                    if expected < 0 or observed < 0 or missing_bars < 0 or duplicates < 0:
                        errors.append("coverage counts cannot be negative")
                    if status == "COMPLETE" and (expected != observed or missing_bars != 0 or duplicates != 0):
                        errors.append("COMPLETE coverage requires expected_bars == observed_bars and zero missing/duplicate bars")
                    if status == "MISSING" and (expected <= 0 or observed != 0 or missing_bars != expected):
                        errors.append("MISSING coverage requires a positive expected count, zero observed bars, and missing_bars == expected_bars")
        if "missing_timestamps" in coverage and not isinstance(coverage["missing_timestamps"], list):
            errors.append("coverage.missing_timestamps must be an array")
    measurements = result.get("measurements")
    if isinstance(measurements, dict):
        for key in NUMERIC_MEASUREMENT_KEYS & measurements.keys():
            if not _is_number(measurements[key]):
                errors.append(f"measurements.{key} must be numeric")
    for key in ("windows", "features", "labels", "comparisons", "source", "legacy"):
        if key in result and not isinstance(result[key], dict):
            errors.append(f"{key} must be an object")
    for key in ("events", "warnings"):
        if key in result and not isinstance(result[key], list):
            errors.append(f"{key} must be an array")
    warnings = result.get("warnings")
    if isinstance(warnings, list):
        for index, warning in enumerate(warnings):
            if not isinstance(warning, dict) or not isinstance(warning.get("code"), str) or not isinstance(warning.get("message"), str):
                errors.append(f"warnings[{index}] must be an object with string code and message")
    return errors


def validate_file(path: Path) -> list[str]:
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"cannot read JSON: {exc}"]
    return validate_result(result)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a normalized miniend result JSON file")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    errors = validate_file(args.path)
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print("VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
