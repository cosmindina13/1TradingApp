"""Tests for the one-screen contract health report (``architecture/tools/contract_status.py``).

The report is only useful if it is honest about three things: it must never
crash on a repo where the contract layer is half-built, its labels must stay
greppable, and its numbers must match the artifacts and the database rather
than a remembered count. Each test below pins one of those.

Deliberately *not* asserted: a fixed exit code. Today the DB has no `row_hash`
column, so the honest exit is 1; the day the column lands it becomes 0. The
tests assert the report is coherent, not that the layer is finished.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from tools import contract_status as cs
from tools.contract_status import main

ROOT = Path(__file__).resolve().parents[2]

#: Every label the plain-text report must carry, exactly as an agent greps it.
REQUIRED_LABELS = (
    "registered ids",
    "schemas on disk",
    "schemas not in registry",
    "orphan schema files",
    "sections configured",
    "section_findings rows",
    "row_hash persisted",
    "TOTAL",
)

#: The two sections the contract layer has actually adopted (Phase 2 + Phase 3).
#: 1-230pm now covers three evidence locations: findings (17) + normalized (68) +
#: normalized_15s (17) = 102.
ADOPTED_COUNTS = {"1-230pm": 102, "12-1pm": 2}


def value_of(text: str, label: str) -> str:
    """Value of the line whose label (text before the first colon) matches."""
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip() == label:
            return value.strip()
    raise AssertionError(f"label {label!r} missing from report:\n{text}")


def counts_of(value: str) -> tuple[int, int, int]:
    """Parse ``N files, V valid, I invalid`` (a NOT ADOPTED suffix is ignored)."""
    match = re.match(r"(\d+) files, (\d+) valid, (\d+) invalid", value)
    assert match, f"unparseable counts: {value!r}"
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)))


def run(capsys, *argv: str) -> tuple[int, str]:
    code = main(list(argv))
    assert code in (0, 1), f"main() must exit 0 or 1, got {code}"
    return code, capsys.readouterr().out


def test_main_returns_status_and_prints_every_label(capsys) -> None:
    """(a) A full run never raises and carries every greppable label."""
    code, out = run(capsys)

    assert code in (0, 1)
    for label in REQUIRED_LABELS:
        assert label in out, f"missing label {label!r} in:\n{out}"
    # one value per label: no label appears twice at the start of a line
    leaders = [line.partition(":")[0].strip() for line in out.splitlines() if ":" in line]
    for label in REQUIRED_LABELS:
        assert leaders.count(label) == 1, f"label {label!r} is not unique"


def test_current_repo_has_no_unregistered_or_orphan_schemas(capsys) -> None:
    """(b) The two schema-dir invariants hold on the repo as it stands."""
    _, out = run(capsys)

    assert value_of(out, "schemas not in registry") == "0"
    assert value_of(out, "orphan schema files") == "0"
    # the registry and the directory agree one-to-one, so no orphan can hide
    assert cs.files_not_in_registry() == []
    assert cs.files_not_in_registry(recursive=True) == []
    assert cs.dangling_registry_entries() == []


def test_adopted_section_lines_carry_real_file_counts(capsys, tmp_path, monkeypatch) -> None:
    """(c) Both adopted sections are reported with their measured artifact counts.

    Uses the real ``contracts.json`` when it exists; otherwise (a checkout where
    the config has not landed yet) points the tool at an equivalent config in a
    temp dir, so the assertion never depends on which agent finished first.
    """
    if not cs.CONFIG.is_file():
        monkeypatch.setattr(cs, "CONFIG", _synthetic_config(tmp_path))

    _, out = run(capsys)

    for section, expected in ADOPTED_COUNTS.items():
        files, valid, invalid = counts_of(value_of(out, f"section {section}"))
        assert (files, valid, invalid) == (expected, expected, 0)
        assert "NOT ADOPTED" not in value_of(out, f"section {section}")


def test_total_line_sums_the_section_lines(capsys) -> None:
    """TOTAL is the sum of the per-section lines, not an independent number."""
    _, out = run(capsys)

    sections = [
        counts_of(value)
        for label, value in _pairs(out).items()
        if label.startswith("section ") and label != "section_findings rows"
    ]
    assert sections, "no section lines in report"
    assert counts_of(value_of(out, "TOTAL")) == tuple(sum(col) for col in zip(*sections))


def test_json_matches_text_report(capsys) -> None:
    """(d) --json parses, and its totals agree with the text report."""
    _, text = run(capsys)
    _, raw = run(capsys, "--json")

    report = json.loads(raw)  # must be pure JSON, nothing else on stdout
    for key in (
        "registered_ids",
        "schemas_on_disk",
        "schemas_not_in_registry",
        "orphan_schema_files",
        "sections_configured",
        "section_findings_rows",
        "row_hash_persisted",
        "total",
        "sections",
    ):
        assert key in report, f"--json is missing {key!r}"

    assert str(report["registered_ids"]) == value_of(text, "registered ids").split()[0]
    assert str(report["schemas_on_disk"]) == value_of(text, "schemas on disk")
    assert str(report["schemas_not_in_registry"]) == value_of(text, "schemas not in registry")
    assert str(report["orphan_schema_files"]) == value_of(text, "orphan schema files")
    assert str(report["sections_configured"]) == value_of(text, "sections configured")
    assert counts_of(value_of(text, "TOTAL")) == (
        report["total"]["files"],
        report["total"]["valid"],
        report["total"]["invalid"],
    )
    assert report["total"] == {
        "files": sum(s["files"] for s in report["sections"]),
        "valid": sum(s["valid"] for s in report["sections"]),
        "invalid": sum(s["invalid"] for s in report["sections"]),
    }
    assert report["sections_configured"] == len(report["sections"])


def test_absent_database_still_completes(capsys, tmp_path, monkeypatch) -> None:
    """(e) A missing DuckDB file degrades to n/a instead of crashing."""
    monkeypatch.setattr(cs, "DB_PATH", tmp_path / "does_not_exist.duckdb")

    code, out = run(capsys)

    assert code in (0, 1)
    assert "n/a" in value_of(out, "section_findings rows")
    assert value_of(out, "section_findings rows") == "n/a"
    assert value_of(out, "row_hash persisted") == "n/a"
    assert counts_of(value_of(out, "TOTAL"))[0] >= 0
    assert "does_not_exist.duckdb" not in out  # no path noise on the one screen


def test_missing_database_state_helper_is_two_nones(tmp_path) -> None:
    rows, row_hash, problems = cs.duckdb_state(tmp_path / "absent.duckdb")

    assert (rows, row_hash, problems) == (None, None, [])


def test_unadopted_section_is_marked(tmp_path, monkeypatch) -> None:
    """A section with no evidence_dir is listed and labelled NOT ADOPTED."""
    config = tmp_path / "contracts.json"
    config.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "sections": {
                    "made-up": {
                        "evidence_dir": None,
                        "glob": None,
                        "ids": {},
                        "note": "not wired yet",
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cs, "CONFIG", config)

    report = cs.collect()

    assert report["sections_configured"] == 1
    section = report["sections"][0]
    assert (section["files"], section["valid"], section["invalid"]) == (0, 0, 0)
    assert section["adopted"] is False
    assert "NOT ADOPTED" in cs.render(report)
    assert report["ok"] is not False or report["total"]["invalid"] == 0


def test_explicit_ids_map_artifacts_without_a_schema_key(tmp_path) -> None:
    """`ids` resolves an artifact that carries no `schema` key (12-1pm's shape)."""
    spec = {
        "evidence_dir": "TradingTools/miniend/scripts/12-1pm_open/reports",
        "glob": "event_1200_*.json",
        "ids": {
            "event_1200_events.json": "miniend.events/1",
            "event_1200_major_moves.json": "miniend.moves/1",
        },
    }
    base = ROOT / spec["evidence_dir"]

    assert cs.schema_id_for(spec, base / "event_1200_events.json") == "miniend.events/1"
    assert cs.schema_id_for(spec, base / "event_1200_major_moves.json") == "miniend.moves/1"
    # an unknown file falls through to auto-detection rather than guessing an id
    assert cs.schema_id_for(spec, base / "something_else.json") is None

    report = cs.audit_section("12-1pm", spec)
    assert report["files"] >= 1
    assert report["invalid"] == 0, report["invalid_artifacts"]


def test_report_is_read_only(capsys) -> None:
    """Running the tool twice back-to-back changes no artifact mtime."""
    watched = sorted(cs.SCHEMAS.glob("*.schema.json")) + cs.section_files(
        {"evidence_dir": "TradingTools/miniend/scripts/12-1pm_open/reports", "glob": "event_1200_*.json"}
    )
    assert watched, "nothing to watch — the contract dir looks empty"
    before = {path: path.stat().st_mtime_ns for path in watched}

    run(capsys)
    run(capsys, "--json")

    assert {path: path.stat().st_mtime_ns for path in watched} == before


def _pairs(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        if sep:
            out.setdefault(key.strip(), value.strip())
    return out


def _synthetic_config(tmp_path: Path) -> Path:
    """The documented contracts.json shape, pointing at the real evidence dirs."""
    path = tmp_path / "contracts.json"
    path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "sections": {
                    "1-230pm": {
                        "evidence_dir": "TradingTools/miniend/scripts/1-230pm_open/findings",
                        "glob": "*_event_data.json",
                        "ids": {},
                        "note": "carries its own schema key; auto-detected",
                    },
                    "12-1pm": {
                        "evidence_dir": "TradingTools/miniend/scripts/12-1pm_open/reports",
                        "glob": "event_1200_*.json",
                        "ids": {
                            "event_1200_events.json": "miniend.events/1",
                            "event_1200_major_moves.json": "miniend.moves/1",
                        },
                        "note": "date-keyed artifacts carry NO schema key; ids supplied here",
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    return path
