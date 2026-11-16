"""10-11am per-session phase family: one shape, derived, and wired into the section."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = 17
SECTION_TOTAL = 51
FINDINGS = ROOT / "TradingTools/miniend/scripts/10-11am_open/findings"
SCHEMA_ID = "miniend.phase_1011/1"

sys.path.insert(0, str(ROOT / "architecture/tools"))
from validate_artifact import validate_file  # noqa: E402


def family() -> list[Path]:
    return sorted(FINDINGS.glob("2026-*_phase.json"))


def test_family_is_17_files_and_all_valid() -> None:
    files = family()
    assert len(files) == EXPECTED, f"expected {EXPECTED} phase files, found {len(files)}"
    broken = {p.name: validate_file(p, schema_id=SCHEMA_ID) for p in files}
    broken = {k: v for k, v in broken.items() if v}
    assert not broken, f"invalid artifacts: {broken}"


def test_required_is_the_intersection_of_the_real_files() -> None:
    keysets = {tuple(sorted(json.loads(p.read_text(encoding="utf-8")))) for p in family()}
    assert keysets == {("detected", "primary_fired", "summary")}, keysets


def test_reason_is_optional_not_required() -> None:
    """`reason` exists on 1 of 49 detected items: the schema must not require it."""
    items = [it for p in family() for it in json.loads(p.read_text(encoding="utf-8"))["detected"]]
    with_reason = sum(1 for it in items if "reason" in it)
    assert 0 < with_reason < len(items), f"reason on {with_reason}/{len(items)} — revisit the schema"


def test_missing_required_key_is_named(tmp_path: Path) -> None:
    payload = json.loads(family()[0].read_text(encoding="utf-8"))
    del payload["primary_fired"]
    target = tmp_path / "phase.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    errors = validate_file(target, schema_id=SCHEMA_ID)
    assert errors and any("primary_fired" in e for e in errors), errors


def test_section_cli_and_registry() -> None:
    python = str(ROOT / ".venv/Scripts/python.exe")
    tool = str(ROOT / "architecture/tools/validate_artifact.py")
    run = subprocess.run([python, tool, "--section", "10-11am"], cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    assert f"{SECTION_TOTAL}/{SECTION_TOTAL} valid" in run.stdout, run.stdout
    listed = subprocess.run([python, tool, "--list"], cwd=ROOT, capture_output=True, text=True)
    assert "miniend.phase_1011/" in listed.stdout, listed.stdout
    assert "miniend.start_of_hour_1011/" in listed.stdout, listed.stdout
