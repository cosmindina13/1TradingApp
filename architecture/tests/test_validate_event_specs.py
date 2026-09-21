"""Tests for the standalone event-specification validator."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "tools" / "validate_event_specs.py"

VALID_SPEC = {
    "id": "test-event",
    "window": {"start": "09:00:00", "end": "10:00:00"},
}


def write_event_fixture(spec_dir: Path) -> None:
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["id", "window"],
        "properties": {
            "id": {"type": "string"},
            "window": {
                "type": "object",
                "required": ["start", "end"],
                "properties": {
                    "start": {"type": "string"},
                    "end": {"type": "string"},
                },
            },
        },
    }
    spec_dir.mkdir(parents=True, exist_ok=True)
    (spec_dir / "schema.json").write_text(json.dumps(schema), encoding="utf-8")
    (spec_dir / "test-event.json").write_text(json.dumps(VALID_SPEC), encoding="utf-8")


def run_validator(spec_dir: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), str(spec_dir)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_valid_event_specs_are_accepted(tmp_path: Path) -> None:
    spec_dir = tmp_path / "events"
    write_event_fixture(spec_dir)
    result = run_validator(spec_dir)

    assert result.returncode == 0, result.stderr
    assert "Validated 1 event specification(s)" in result.stdout
    assert "test-event.json" in result.stdout


def test_validator_requires_an_explicit_directory(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(VALIDATOR)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "spec_dir" in result.stderr


def test_invalid_event_time_is_rejected(tmp_path: Path) -> None:
    spec_dir = tmp_path / "events"
    write_event_fixture(spec_dir)
    invalid_spec = dict(VALID_SPEC)
    invalid_spec["window"] = {"start": "25:00:00", "end": "10:00:00"}
    (spec_dir / "test-event.json").write_text(json.dumps(invalid_spec), encoding="utf-8")

    result = run_validator(spec_dir)

    assert result.returncode == 1
    assert "test-event.json" in result.stderr
    assert "valid HH:MM:SS times" in result.stderr
    assert "25:00:00" not in result.stderr


def test_invalid_event_time_format_is_rejected(tmp_path: Path) -> None:
    spec_dir = tmp_path / "events"
    write_event_fixture(spec_dir)
    invalid_spec = dict(VALID_SPEC)
    invalid_spec["window"] = {"start": "not-a-time", "end": "10:00:00"}
    (spec_dir / "test-event.json").write_text(json.dumps(invalid_spec), encoding="utf-8")

    result = run_validator(spec_dir)

    assert result.returncode == 1
    assert "valid HH:MM:SS times" in result.stderr
