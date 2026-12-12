import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "contract_validator.py"
SPEC = importlib.util.spec_from_file_location("contract_validator", SCRIPT)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def valid_result():
    return {
        "contract": "miniend.result/1.0",
        "result_type": "event_measurement",
        "module": "demo",
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": "2026-08-04",
        "resolution": "1min",
        "aggregation_period": "1d",
        "coverage": {"status": "COMPLETE", "expected_bars": 10, "observed_bars": 10, "missing_bars": 0, "duplicate_bars": 0},
        "measurements": {},
        "features": {},
        "labels": {},
        "comparisons": {},
        "warnings": [],
    }


def test_valid_envelope():
    assert module.validate_result(valid_result()) == []


def test_requires_utc():
    result = valid_result()
    result["time_basis"] = "local"
    assert any("UTC" in error for error in module.validate_result(result))


def test_rejects_complete_with_missing_bars():
    result = valid_result()
    result["coverage"]["missing_bars"] = 1
    assert any("COMPLETE" in error for error in module.validate_result(result))


def test_rejects_missing_required_metadata():
    result = valid_result()
    del result["module"]
    assert any("missing required fields" in error for error in module.validate_result(result))


def test_rejects_ambiguous_measurement_units():
    result = valid_result()
    result["measurements"]["range_points"] = "10 pts"
    assert any("range_points" in error and "numeric" in error for error in module.validate_result(result))


def test_rejects_complete_coverage_without_counts():
    result = valid_result()
    result["coverage"] = {"status": "COMPLETE"}
    assert any("coverage counts" in error for error in module.validate_result(result))


def test_rejects_unknown_coverage_status():
    result = valid_result()
    result["coverage"]["status"] = "MAYBE"
    assert any("coverage.status" in error for error in module.validate_result(result))


def test_two_module_shapes_share_the_envelope():
    late_hour = valid_result()
    late_hour.update(
        module="late_hour_movement",
        measurements={"range_points": 1.25, "net_points": 0.5},
        features={"contest_proxy": False},
        labels={"shape": "NONE"},
    )
    shape_scanner = valid_result()
    shape_scanner.update(
        module="shape_scanner",
        measurements={"range_points": 2.5, "recovery_ratio": 0.8},
        features={"volume_expansion": True},
        labels={"shape": "REVERSE_V"},
    )
    assert module.validate_result(late_hour) == []
    assert module.validate_result(shape_scanner) == []
