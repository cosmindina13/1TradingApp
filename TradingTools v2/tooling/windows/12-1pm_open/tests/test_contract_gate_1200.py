"""The 12-1pm schema gate must catch shape drift without touching real evidence.

These artifacts carry no `schema` key (adding one would break `_check_evidence`,
which asserts the payload's keys are exactly the session dates), so the section
supplies the contract id explicitly. Every mutation here happens on a tmp copy.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

def _load_runner(alias: str):
    """Load this section's run_section.py under a unique module name.

    Every section has a file called run_section.py, so a plain `import run_section`
    resolves to whichever section pytest imported first — the second section's tests
    then fail with AttributeError on their own helpers.
    """
    import importlib.util

    path = Path(__file__).resolve().parents[1] / "run_section.py"
    spec = importlib.util.spec_from_file_location(alias, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[alias] = module
    spec.loader.exec_module(module)
    return module

run_section = _load_runner("run_section_1200")


REPORTS = HERE.parent / "reports"
EVENTS = REPORTS / "event_1200_events.json"
MOVES = REPORTS / "event_1200_major_moves.json"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_live_artifacts_are_clean() -> None:
    if not EVENTS.exists() or not MOVES.exists():
        pytest.skip("12-1pm evidence not built")
    assert run_section.validate_contract_artifacts() == []


def test_missing_required_field_is_reported(tmp_path: Path) -> None:
    payload = _load(EVENTS)
    day = "2026-07-30"
    del payload[day]["census"]
    target = tmp_path / "event_1200_events.json"
    target.write_text(json.dumps(payload), encoding="utf-8")

    problems = run_section.validate_contract_artifacts({target.name: target})
    assert problems, "a record missing 'census' must be rejected"
    assert any("census" in problem for problem in problems)


def test_shapes_are_not_interchangeable(tmp_path: Path) -> None:
    """The events payload must fail under the moves id, and vice versa."""
    events_under_moves = run_section.validate_contract_artifacts(
        {"event_1200_major_moves.json": EVENTS}
    )
    assert events_under_moves, "events payload passed as a moves artifact must be INVALID"

    moves_under_events = run_section.validate_contract_artifacts(
        {"event_1200_events.json": MOVES}
    )
    assert moves_under_events, "moves payload passed as an events artifact must be INVALID"


def test_non_date_key_is_rejected(tmp_path: Path) -> None:
    payload = _load(EVENTS)
    payload["not_a_date"] = {"opening": 1}
    target = tmp_path / "event_1200_events.json"
    target.write_text(json.dumps(payload), encoding="utf-8")

    problems = run_section.validate_contract_artifacts({target.name: target})
    assert problems and any("not_a_date" in problem for problem in problems)


def test_unreadable_artifact_is_a_problem_not_a_crash(tmp_path: Path) -> None:
    problems = run_section.validate_contract_artifacts(
        {"event_1200_events.json": tmp_path / "gone.json"}
    )
    assert problems, "a missing file must surface as a problem string"
