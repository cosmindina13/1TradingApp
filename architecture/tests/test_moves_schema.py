"""Contract tests for the third registered shape — `miniend.moves/*`.

The major-moves artifact (`event_1200_major_moves.json`) is the date-keyed sibling of
`event_1200_events.json`, but its records are a DIFFERENT shape: each date maps window
selectors to a graded-window record (`moves` / `conclusions`), not to
opening/reversal/close/census. Like the events artifact it carries NO `schema` key (the
owning section's check asserts its keys are exactly session dates), so it can only be
validated through the explicit selector — `validate_file(path, schema_id=...)` or
`--schema <id>`.

The cross-shape guard below is the point of this file: the two date-keyed artifacts must
not be interchangeable, or a section could start emitting one where the other is read and
nothing would notice.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tools.validate_artifact import REGISTRY, validate_file

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "TradingTools" / "miniend" / "scripts" / "12-1pm_open" / "reports"
MOVES = REPORTS / "event_1200_major_moves.json"
EVENTS = REPORTS / "event_1200_events.json"
VALIDATOR = ROOT / "architecture" / "tools" / "validate_artifact.py"
MOVES_ID = "miniend.moves/1"
EVENTS_ID = "miniend.events/1"


def _payload(path: Path = MOVES) -> dict:
    assert path.is_file(), f"real artifact is missing: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def _date_keys(payload: dict) -> list[str]:
    return [k for k in payload if k != "population"]


def _write(path: Path, payload: dict) -> Path:
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_real_moves_artifact_is_valid() -> None:
    """(a) the real 17-session major-moves artifact validates under the explicit id."""
    assert REGISTRY["miniend.moves/"] == "moves.schema.json"
    payload = _payload()
    assert len(_date_keys(payload)) == 17, "the real artifact should still hold 17 session dates"
    assert "population" in payload

    errors = validate_file(MOVES, schema_id=MOVES_ID)
    assert errors == [], f"{MOVES.name} must satisfy {MOVES_ID}: {errors}"


def test_missing_required_record_field_is_reported(tmp_path: Path) -> None:
    """(b) stripping one required field from a graded-window record names that field."""
    payload = _payload()
    victim = _date_keys(payload)[0]
    window_key = next(iter(payload[victim]))
    removed = "section_range_pts"
    assert removed in payload[victim][window_key]
    del payload[victim][window_key][removed]
    copy = _write(tmp_path / "missing_field.json", payload)

    errors = validate_file(copy, schema_id=MOVES_ID)
    assert errors, "a window record missing a required field must be INVALID"
    joined = " ".join(errors)
    assert removed in joined, f"error must name the stripped field {removed!r}: {errors}"
    assert "required" in joined


def test_non_date_key_is_rejected(tmp_path: Path) -> None:
    """(c) additionalProperties:false at the top level keeps foreign keys out."""
    payload = _payload()
    payload["not-a-session-date"] = {"note": "garbage key"}
    copy = _write(tmp_path / "garbage_key.json", payload)

    errors = validate_file(copy, schema_id=MOVES_ID)
    assert errors, "a non-date top-level key must be INVALID"
    joined = " ".join(errors)
    assert "not-a-session-date" in joined, f"error must name the offending key: {errors}"


def test_cross_shape_guard() -> None:
    """(d) the two date-keyed artifacts are not interchangeable shapes.

    Events records carry opening/reversal/close/census; moves records carry window
    selectors with moves/conclusions. Each must be INVALID under the other's id —
    otherwise a section could swap one artifact for the other undetected.
    """
    assert EVENTS.is_file(), f"real events artifact is missing: {EVENTS}"

    events_under_moves = validate_file(EVENTS, schema_id=MOVES_ID)
    assert events_under_moves, "the events artifact must NOT validate as miniend.moves/1"

    moves_under_events = validate_file(MOVES, schema_id=EVENTS_ID)
    assert moves_under_events, "the major-moves artifact must NOT validate as miniend.events/1"
    assert "opening" in " ".join(moves_under_events), (
        f"the events schema should still demand 'opening' from a moves record: {moves_under_events}"
    )


def test_cli_list_mentions_all_registered_shapes() -> None:
    """(e) `--list` must advertise every shape, or an agent cannot find the new one."""
    result = _run("--list")
    assert result.returncode == 0, result.stderr
    assert "miniend.event_data/" in result.stdout
    assert "miniend.events/" in result.stdout
    assert "miniend.moves/" in result.stdout
    assert "moves.schema.json" in result.stdout
