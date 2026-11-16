"""Contract tests for the second registered shape — `miniend.events/*`.

The daily events artifact (`event_1200_events.json`) is a dict keyed by session date
plus a `population` record, and it deliberately carries NO `schema` key: the owning
section's `_check_evidence()` asserts its keys are exactly session dates. So it can
only be validated through the explicit selector — `validate_file(path, schema_id=...)`
or `--schema <id>`. These tests keep both surfaces honest, plus the two ways the
schema itself can rot (a required field dropped from a record, a foreign key added).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tools.validate_artifact import REGISTRY, validate_file

ROOT = Path(__file__).resolve().parents[2]
EVENTS = (
    ROOT / "TradingTools" / "miniend" / "scripts" / "12-1pm_open" / "reports" / "event_1200_events.json"
)
VALIDATOR = ROOT / "architecture" / "tools" / "validate_artifact.py"
SCHEMA_ID = "miniend.events/1"


def _payload() -> dict:
    assert EVENTS.is_file(), f"real events artifact is missing: {EVENTS}"
    return json.loads(EVENTS.read_text(encoding="utf-8"))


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


def test_real_events_artifact_is_valid() -> None:
    """(a) the real 17-session artifact validates under the explicit id."""
    assert REGISTRY["miniend.events/"] == "events.schema.json"
    payload = _payload()
    assert len(_date_keys(payload)) == 17, "the real artifact should still hold 17 session dates"

    errors = validate_file(EVENTS, schema_id=SCHEMA_ID)
    assert errors == [], f"{EVENTS.name} must satisfy miniend.events/1: {errors}"


def test_auto_detection_is_still_the_default() -> None:
    """With no explicit id the payload's own (absent) `schema` key decides — unchanged."""
    errors = validate_file(EVENTS)
    assert errors, "an artifact with no `schema` key must not silently validate"
    assert "no schema registered" in errors[0]


def test_unknown_explicit_id_is_invalid() -> None:
    """(b) an unregistered id is a clear problem that names the id — never 'not applicable'."""
    errors = validate_file(EVENTS, schema_id="miniend.nope/9")
    assert errors, "unknown schema id must not validate"
    joined = " ".join(errors)
    assert "no schema registered" in joined
    assert "miniend.nope/9" in joined


def test_missing_required_field_is_reported(tmp_path: Path) -> None:
    """(c) stripping one required field from a date record names that field."""
    payload = _payload()
    victim = _date_keys(payload)[0]
    removed = "census"
    assert removed in payload[victim]
    del payload[victim][removed]
    copy = _write(tmp_path / "missing_field.json", payload)

    errors = validate_file(copy, schema_id=SCHEMA_ID)
    assert errors, "a date record missing a required field must be INVALID"
    joined = " ".join(errors)
    assert removed in joined, f"error must name the stripped field {removed!r}: {errors}"
    assert "required" in joined


def test_non_date_key_is_rejected(tmp_path: Path) -> None:
    """(d) additionalProperties:false at the top level keeps foreign keys out."""
    payload = _payload()
    payload["not-a-session-date"] = {"note": "garbage key"}
    copy = _write(tmp_path / "garbage_key.json", payload)

    errors = validate_file(copy, schema_id=SCHEMA_ID)
    assert errors, "a non-date top-level key must be INVALID"
    joined = " ".join(errors)
    assert "not-a-session-date" in joined, f"error must name the offending key: {errors}"


def test_cli_schema_flag_validates_the_artifact() -> None:
    """The `--schema <id>` flag applies one artifact id to every path given."""
    result = _run("--schema", SCHEMA_ID, str(EVENTS))
    assert result.returncode == 0, f"CLI rejected the real artifact:\n{result.stdout}\n{result.stderr}"
    assert "VALID" in result.stdout
    assert "1/1 valid" in result.stdout


def test_cli_list_mentions_both_registered_shapes() -> None:
    """(e) `--list` must advertise every shape, or an agent cannot find the new one."""
    result = _run("--list")
    assert result.returncode == 0, result.stderr
    assert "miniend.event_data/" in result.stdout
    assert "miniend.events/" in result.stdout
    assert "events.schema.json" in result.stdout
