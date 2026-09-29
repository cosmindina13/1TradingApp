import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "early_london_adapter.py"
VALIDATOR = Path(__file__).resolve().parents[2] / "contract_validator.py"
SPEC = importlib.util.spec_from_file_location("early_london_adapter", SCRIPT)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(module)
VALIDATOR_SPEC = importlib.util.spec_from_file_location("contract_validator_adapter_test", VALIDATOR)
assert VALIDATOR_SPEC and VALIDATOR_SPEC.loader
validator = importlib.util.module_from_spec(VALIDATOR_SPEC); VALIDATOR_SPEC.loader.exec_module(validator)

def test_normalizes_descriptive_result():
    result = module.normalize({"date":"2026-08-10","status":"COMPLETE","resolution":"1min","windows":{"core":{"coverage":{"status":"COMPLETE","expected_bars":60,"observed_bars":60,"missing_bars":0,"duplicate_bars":0},"net_points":4.0}},"features":{},"labels":{},"warnings":[]})
    assert result["contract"] == "miniend.result/1.0"
    assert result["session_date"] == "2026-08-10"
    assert result["measurements"]["core"]["net_points"] == 4.0
    assert result["coverage"]["status"] == "COMPLETE"
    assert validator.validate_result(result) == []


def test_normalizes_aggregate_and_preserves_sessions():
    source = {"sessions": [{"date": "2026-08-10", "status": "COMPLETE", "resolution": "1min", "windows": {}, "features": {}, "labels": {}, "warnings": []}]}
    result = module.normalize_aggregate(source)
    assert result["result_type"] == "aggregate"
    assert result["aggregation_period"] == "all_available"
    assert result["coverage"] == {"status": "NOT_APPLICABLE"}
    assert result["comparisons"]["sessions"][0]["session_date"] == "2026-08-10"
    assert validator.validate_result(result) == []


def test_real_normalized_aggregate_validates():
    path = Path(__file__).resolve().parents[1] / "findings" / "early_london_all_normalized.json"
    if not path.exists():
        return
    assert validator.validate_file(path) == []
