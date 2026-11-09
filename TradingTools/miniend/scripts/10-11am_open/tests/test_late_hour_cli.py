from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "pipelines" / "late_hour_cli.py"
SPEC = importlib.util.spec_from_file_location("late_hour_cli", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
cli = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = cli
SPEC.loader.exec_module(cli)


def sample_session(day: str, shape: str, contested: bool) -> dict:
    return {
        "date": day,
        "status": "COMPLETE",
        "coverage": {"complete": True, "expected_bars": 60, "observed_bars": 60},
        "prior": {"direction": "DOWN", "strength": "WEAK"},
        "segments": {},
        "shape": {"shape": shape},
        "contest": {"contest_proxy": contested},
    }


def test_aggregate_payload_keeps_recurrence_and_likelihood_separate() -> None:
    payload = cli.build_aggregate_payload([
        sample_session("2026-08-04", "V", True),
        sample_session("2026-08-05", "NONE", False),
    ])

    assert payload["observed_recurrence"]["V"] == {
        "count": 1,
        "denominator": 2,
        "rate_pct": 50.0,
    }
    assert payload["observed_recurrence"]["CONTEST"]["count"] == 1
    assert payload["conditional_rate"] == {}
    assert payload["future_likelihood"] is None
    assert payload["future_likelihood_eligible"] is False


def test_markdown_report_is_compact_and_measurement_guarded(tmp_path: Path) -> None:
    result = {
        "mode": "single",
        "study_window_utc": "10:15-11:15",
        "database": "replaydata.duckdb",
        "generated_at_utc": "2026-09-24T00:00:00Z",
        "sessions": [sample_session("2026-08-04", "REVERSE_V", False)],
        "aggregate": cli.build_aggregate_payload([sample_session("2026-08-04", "REVERSE_V", False)]),
    }

    report = cli.markdown_report(result)
    output_dir = tmp_path / "findings"
    json_path, markdown_path = cli.write_outputs(result, output_dir, "2026-08-04")

    assert "# NQ 10:20-11:15 UTC Late-Hour Movement" in report
    assert "Observed Recurrence" in report
    assert "Future likelihood: not eligible" in report
    assert "not a prediction" in report.lower()
    assert json.loads(json_path.read_text(encoding="utf-8"))["sessions"][0]["date"] == "2026-08-04"
    assert markdown_path.read_text(encoding="utf-8") == report
