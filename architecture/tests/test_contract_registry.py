"""Anti-decay tests for the artifact-contract layer.

Four invariants, each one a way the contract layer can silently rot:

1. Every contract-bearing file is listed in the master index (`architecture/INSTRUCTIONS.md`).
2. The validator registry and the schema directory agree, one-to-one.
3. Both auto-loaded agent surfaces carry the pointer block (Hermes reads `.hermes.md`
   only; opencode and DSH read `AGENTS.md` — a pointer in one is invisible to the other).
4. No schema is duplicated outside the canonical registry directory.

These tests are meant to fail on drift. Do not relax an assertion to make them green;
fix the index, the registry, or the stray file instead.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.validate_artifact import REGISTRY

ROOT = Path(__file__).resolve().parents[2]
ARCH = ROOT / "architecture"
INSTRUCTIONS = ARCH / "INSTRUCTIONS.md"
SCHEMAS = ARCH / "contracts" / "schemas"
POINTER_SURFACES = (ROOT / ".hermes.md", ROOT / "AGENTS.md")


def _rel(path: Path) -> str:
    """Repo-relative POSIX path — the form the index is written in."""
    return path.relative_to(ROOT).as_posix()


def _index_text() -> str:
    assert INSTRUCTIONS.is_file(), f"master index is missing: {_rel(INSTRUCTIONS)}"
    # The index uses backslashes for some deep paths; normalise so a listed file is
    # never reported missing purely because of the separator it was written with.
    return INSTRUCTIONS.read_text(encoding="utf-8").replace("\\", "/")


def _contract_files() -> list[Path]:
    """Every file that carries a contract, a schema, or the contract build state."""
    files: list[Path] = []
    files += sorted((ARCH / "contracts").rglob("*.md"))
    files += sorted(SCHEMAS.glob("*.json"))
    files += sorted((ARCH / "tools").glob("contract_*.py"))
    files.append(ARCH / "tools" / "validate_artifact.py")
    files += [ARCH / "PLAN.md", ARCH / "STATUS.md"]
    # De-duplicate while keeping a deterministic order; a missing file is still a
    # contract file for indexing purposes, so existence is checked separately below.
    seen: set[Path] = set()
    unique: list[Path] = []
    for path in files:
        if path not in seen:
            seen.add(path)
            unique.append(path)
    return unique


def test_instruction_index_lists_every_contract_file() -> None:
    index = _index_text()
    contracts = _contract_files()
    assert contracts, "contract file scan found nothing — the scan itself is broken"

    missing: list[str] = []
    absent_on_disk: list[str] = []
    for path in contracts:
        rel = _rel(path)
        if not path.exists():
            absent_on_disk.append(rel)
            continue
        if rel not in index:
            missing.append(rel)

    assert not absent_on_disk, (
        "contract files that the index is expected to describe do not exist on disk "
        f"(fix the index or restore the file): {absent_on_disk}"
    )
    assert not missing, (
        "these contract files exist but are absent from architecture/INSTRUCTIONS.md — "
        "add one row per file to its section-A table "
        f"(update the map whenever an instruction file is added): {missing}"
    )


def test_registry_matches_schema_files() -> None:
    schema_files = sorted(SCHEMAS.glob("*.schema.json"))
    assert schema_files, f"no *.schema.json found under {_rel(SCHEMAS)}"
    assert REGISTRY, "validate_artifact.REGISTRY is empty"

    by_filename: dict[str, list[str]] = {}
    for prefix, name in REGISTRY.items():
        by_filename.setdefault(name, []).append(prefix)

    # every schema file is reachable through exactly one artifact-id prefix
    unreachable = [p.name for p in schema_files if p.name not in by_filename]
    assert not unreachable, (
        "schema files exist with no REGISTRY prefix, so no artifact can ever select "
        f"them — add an entry to validate_artifact.REGISTRY: {unreachable}"
    )

    duplicated = {name: prefixes for name, prefixes in by_filename.items() if len(prefixes) > 1}
    assert not duplicated, (
        "multiple REGISTRY prefixes map to the same schema file (the one-to-one "
        f"mapping is the registry contract): {duplicated}"
    )

    extraneous = [name for name in by_filename if name not in {p.name for p in schema_files}]
    assert not extraneous, (
        "REGISTRY names schema files that do not exist in "
        f"{_rel(SCHEMAS)}: {extraneous}"
    )

    for path in schema_files:
        raw = path.read_text(encoding="utf-8")
        try:
            schema = json.loads(raw)
        except json.JSONDecodeError as exc:  # pragma: no cover - failure path
            pytest.fail(f"{_rel(path)} is not valid JSON: {exc}")
        assert isinstance(schema, dict), f"{_rel(path)} must be a JSON object"
        declared = str(schema.get("$schema", ""))
        assert "draft/2020-12" in declared, (
            f"{_rel(path)} must declare the JSON Schema 2020-12 dialect in $schema, "
            f"got {declared!r} (validate_artifact.py validates with Draft202012Validator)"
        )


@pytest.mark.parametrize("surface", POINTER_SURFACES, ids=lambda p: p.name)
def test_pointer_blocks_present(surface: Path) -> None:
    """A contract gate that no agent is told about is not a gate.

    `.hermes.md` is the only project context Hermes auto-loads; `AGENTS.md` is what
    opencode and DSH auto-load. Both must point at the validator and must state that
    an unknown schema id is invalid, or an agent will silently skip evidence it
    cannot classify.
    """
    assert surface.is_file(), f"auto-loaded surface missing: {surface}"
    text = surface.read_text(encoding="utf-8")
    lowered = text.lower()

    assert "validate_artifact.py" in text, (
        f"{surface.name} does not name architecture/tools/validate_artifact.py — "
        "an agent loading this file has no way to know the artifact gate exists"
    )
    assert "unknown" in lowered, (
        f"{surface.name} never says 'unknown' — the rule that an unknown `schema` id "
        "is INVALID (never 'not applicable') must be legible on this surface"
    )


def test_no_orphan_schema_in_repo() -> None:
    canonical_dir = SCHEMAS.resolve()
    orphans: list[str] = []
    for path in sorted((ROOT / "TradingTools").rglob("*.schema.json")):
        if canonical_dir in path.resolve().parents:
            continue
        posix = _rel(path).lower()
        if "archive" in posix or ".retired" in posix:
            continue
        orphans.append(_rel(path))

    assert not orphans, (
        "schema copies found outside architecture/contracts/schemas/ — a second copy of "
        "a contract is a second truth, and artifacts validated against a stale one drift "
        "silently. Delete it, move it under archive/ or .retired/, or register it in "
        f"REGISTRY: {orphans}"
    )
