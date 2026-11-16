"""10-11am per-date evidence: one shape, plus the producer/writer byte contract.

This section is the first where the producer had to be FIXED before it could adopt the
shared writer: its `json.dump(..., indent=2)` omitted the trailing newline, so every
artifact was 1 logical byte short of the contract writer's output. The fix is in
`tools/event_length_measurer.write_json`; test_e below is the regression guard.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = 17
SECTION_TOTAL = 51
FINDINGS = ROOT / "TradingTools/miniend/scripts/10-11am_open/findings"

sys.path.insert(0, str(ROOT / "architecture/tools"))
from contract_writer import dumps  # noqa: E402
from validate_artifact import validate_file  # noqa: E402

SCHEMA_ID = "miniend.event_data_1011/1"


def family() -> list[Path]:
    return sorted(FINDINGS.glob("2026-*_event_data.json"))


def _load_producer():
    path = ROOT / "TradingTools/miniend/scripts/10-11am_open/tools/event_length_measurer.py"
    spec = importlib.util.spec_from_file_location("event_length_measurer_1011", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_family_is_17_files_and_all_valid() -> None:
    files = family()
    assert len(files) == EXPECTED, f"expected {EXPECTED} event_data files, found {len(files)}"
    broken = {p.name: validate_file(p, schema_id=SCHEMA_ID) for p in files if validate_file(p, schema_id=SCHEMA_ID)}
    assert not broken, f"invalid artifacts: {broken}"


def test_optional_note_is_really_optional() -> None:
    """10 of 17 carry `note`; the schema must not require it."""
    with_note = sum(1 for p in family() if "note" in json.loads(p.read_text(encoding="utf-8")))
    assert 0 < with_note < EXPECTED, f"note present on {with_note}/{EXPECTED} — revisit the schema's required list"


def test_missing_required_key_is_named(tmp_path: Path) -> None:
    payload = json.loads(family()[0].read_text(encoding="utf-8"))
    del payload["window"]
    target = tmp_path / "event_data.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    errors = validate_file(target, schema_id=SCHEMA_ID)
    assert errors and any("window" in e for e in errors), errors


def test_section_cli_and_registry() -> None:
    python = str(ROOT / ".venv/Scripts/python.exe")
    tool = str(ROOT / "architecture/tools/validate_artifact.py")
    run = subprocess.run([python, tool, "--section", "10-11am"], cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    # The section now covers three families (17 event_data + 17 phase + 17 start_of_hour);
    # EXPECTED above is still the event_data family size.
    assert f"{SECTION_TOTAL}/{SECTION_TOTAL} valid" in run.stdout, run.stdout
    listed = subprocess.run([python, tool, "--list"], cwd=ROOT, capture_output=True, text=True)
    assert "miniend.event_data_1011/" in listed.stdout


def test_producer_writes_the_same_bytes_as_the_contract_writer(tmp_path: Path) -> None:
    """The one-byte fix, pinned: producer helper == contract_writer, byte for byte."""
    payload = json.loads(family()[0].read_text(encoding="utf-8"))
    producer = _load_producer()
    a = tmp_path / "producer.json"
    producer.write_json(a, payload)
    b = tmp_path / "writer.json"
    # dumps(), not write_artifact(): write_artifact injects generated_at_utc, and this
    # family deliberately carries no such key. Same serialisation, no extra field.
    b.write_text(dumps(payload), encoding="utf-8")
    assert a.read_bytes() == b.read_bytes(), (
        "producer and contract_writer disagree; the section can no longer adopt the shared writer"
    )
