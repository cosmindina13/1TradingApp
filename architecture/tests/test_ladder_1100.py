"""The 11-12am ladder family is one shape: 17 sessions, no `schema` key.

The section map pins the id (`schema_id` in contracts.toml) because these files do not
identify themselves — that is the one thing that makes this section different from
09-10am (self-describing via `contract`) and 12-1pm (per-file `ids`).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "architecture/contracts/schemas"
FINDINGS = ROOT / "TradingTools/miniend/scripts/11-12am_open/findings"
EXPECTED = 17

sys.path.insert(0, str(ROOT / "architecture/tools"))
from validate_artifact import validate_file  # noqa: E402


def ladder_files() -> list[Path]:
    return sorted(FINDINGS.glob("event_1100_ladder_2026-*.json"))


def test_ladder_family_is_17_files_and_all_valid() -> None:
    files = ladder_files()
    assert len(files) == EXPECTED, f"expected {EXPECTED} ladder files, found {len(files)}"
    sid = "miniend.ladder_1100/1"
    broken = {p.name: validate_file(p, schema_id=sid) for p in files if validate_file(p, schema_id=sid)}
    assert not broken, f"invalid ladder artifacts: {broken}"


def test_unknown_schema_key_would_fail_so_the_id_is_pinned() -> None:
    """Guard the reason for `schema_id` in contracts.toml: these files carry no id."""
    payload = json.loads(ladder_files()[0].read_text(encoding="utf-8"))
    assert not ({"schema", "schema_version", "contract"} & set(payload)), (
        "the ladder artifacts now identify themselves — the section-wide schema_id in "
        "contracts.toml can be removed"
    )


def test_non_iso_date_is_invalid(tmp_path: Path) -> None:
    payload = json.loads(ladder_files()[0].read_text(encoding="utf-8"))
    payload["date"] = "30/07/2026"
    target = tmp_path / "ladder.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    errors = validate_file(target, schema_id="miniend.ladder_1100/1")
    assert errors and any("date" in e for e in errors), errors


def test_missing_required_key_is_named(tmp_path: Path) -> None:
    payload = json.loads(ladder_files()[0].read_text(encoding="utf-8"))
    del payload["segments"]
    target = tmp_path / "ladder.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    errors = validate_file(target, schema_id="miniend.ladder_1100/1")
    assert errors and any("segments" in e for e in errors), errors


def test_section_cli_reports_17_and_list_shows_the_prefix() -> None:
    python = str(ROOT / ".venv/Scripts/python.exe")
    tool = str(ROOT / "architecture/tools/validate_artifact.py")
    run = subprocess.run([python, tool, "--section", "11-12am"], cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    assert f"{EXPECTED}/{EXPECTED} valid" in run.stdout, run.stdout
    listed = subprocess.run([python, tool, "--list"], cwd=ROOT, capture_output=True, text=True)
    assert "miniend.ladder_1100/" in listed.stdout
