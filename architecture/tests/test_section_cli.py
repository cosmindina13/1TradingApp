"""`--section` must work for every section listed in architecture/config/contracts.toml.

The old implementation hardcoded `<scripts>/<section>_open/findings/*_event_data.json`,
so any section whose evidence lives elsewhere (12-1pm keeps it in `reports/` under
`event_1200_*.json`, with no `schema` key) failed even though it was map-able. These
tests pin the contract-file behaviour: every configured section resolves, every
unadopted section fails cleanly with exit 2, and the map never drifts from disk.

Run with:  .venv/Scripts/python.exe -m pytest architecture/tests/test_section_cli.py -q
"""
from __future__ import annotations

import json
import tomllib
import sys
from pathlib import Path

import pytest

from tools import validate_artifact as va

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = ROOT / "architecture" / "config" / "contracts.toml"


def run_cli(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture, *args: str) -> tuple[int, str]:
    """Run the validator CLI in-process and return (exit_code, stdout+stderr)."""
    monkeypatch.setattr(sys, "argv", ["validate_artifact.py", *args])
    try:
        code = va.main()
    except SystemExit as exc:  # argparse errors (ap.error) exit 2
        code = exc.code if isinstance(exc.code, int) else 2
    captured = capsys.readouterr()
    return code, captured.out + captured.err


def configured_sections() -> dict[str, dict]:
    return tomllib.loads(CONTRACTS.read_text(encoding="utf-8"))["sections"]


def test_section_1_230pm_validates_all_102_files(monkeypatch, capsys) -> None:
    """The one section the old hardcoded glob happened to fit now covers three locations.

    findings/*_event_data.json (17) + event_data/normalized/*/*.json (68) +
    event_data/normalized_15s/*.json (17) = 102 files, all valid.
    """
    code, out = run_cli(monkeypatch, capsys, "--section", "1-230pm")
    assert code == 0, out
    assert "102/102 valid" in out, out
    assert "INVALID" not in out, out


def test_section_12_1pm_validates_both_reports(monkeypatch, capsys) -> None:
    """The bug: 12-1pm evidence is `reports/event_1200_*.json` with no schema key.

    The explicit ids in contracts.json must be used, otherwise both artifacts fail as
    'no schema registered for identifier None'.
    """
    code, out = run_cli(monkeypatch, capsys, "--section", "12-1pm")
    assert code == 0, out
    assert "2/2 valid" in out, out
    assert "event_1200_events.json" in out
    assert "event_1200_major_moves.json" in out
    assert "INVALID" not in out, out


def test_unknown_section_exits_2_and_lists_configured_sections(monkeypatch, capsys) -> None:
    code, out = run_cli(monkeypatch, capsys, "--section", "nonsense")
    assert code == 2, out
    assert "nonsense" in out, out
    for name in configured_sections():
        assert name in out, f"configured section {name!r} missing from the error message: {out}"


def test_unadopted_section_exits_2_without_traceback(monkeypatch, capsys) -> None:
    """A real entry with evidence_dir null must say 'not adopted', not blow up."""
    unadopted = [
        name for name, spec in configured_sections().items() if not (spec or {}).get("evidence_dir")
    ]
    assert unadopted, (
        "contracts.json no longer marks any section as unadopted — this test needs a real "
        "entry with evidence_dir null to prove the clean-exit path"
    )
    code, out = run_cli(monkeypatch, capsys, "--section", unadopted[0])
    assert code == 2, out
    assert "not adopted" in out.lower(), out
    assert "Traceback" not in out, out


def test_contracts_map_parses_and_every_evidence_dir_exists() -> None:
    """The map is read-only truth: if it points at nothing, --section silently lies."""
    assert CONTRACTS.is_file(), f"missing section map: {CONTRACTS}"
    data = tomllib.loads(CONTRACTS.read_text(encoding="utf-8"))
    assert data.get("schema_version") == 1, data.get("schema_version")
    sections = data.get("sections")
    assert isinstance(sections, dict) and sections, "contracts.json has no sections map"

    checked = 0
    for name, spec in sections.items():
        assert isinstance(spec, dict), f"{name}: entry must be an object"
        assert set(spec) >= {"evidence_dir", "glob", "ids", "note"}, f"{name}: missing keys"
        assert isinstance(spec["ids"], dict), f"{name}: ids must be an object"
        assert spec["note"], f"{name}: needs a note explaining its adoption state"
        evidence_dir = spec["evidence_dir"]
        if not evidence_dir:  # None (JSON) or "" (TOML) both mean unadopted
            continue
        checked += 1
        assert (ROOT / evidence_dir).is_dir(), f"{name}: evidence_dir does not exist: {evidence_dir}"
        assert spec.get("glob"), f"{name}: adopted sections need a glob"
    assert checked >= 2, "expected at least the two adopted sections to be checked on disk"


def test_section_with_no_matching_files_exits_2(monkeypatch, capsys, tmp_path) -> None:
    """A real directory whose glob matches nothing is a config error, not 'all valid'."""
    fixture = tmp_path / "contracts.json"
    fixture.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "sections": {
                    "empty-glob": {
                        "evidence_dir": "architecture/contracts/schemas",
                        "glob": "no_such_artifact_*.json",
                        "ids": {},
                        "note": "test fixture",
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(va, "CONTRACTS", fixture)
    code, out = run_cli(monkeypatch, capsys, "--section", "empty-glob")
    assert code == 2, out
    assert "no files match" in out, out
    assert "valid" not in out, out
