"""The 09-10am envelope is a validated contract, not prose.

Pins four things, all against the real evidence on disk:

(a) the `09-10am` entry in `architecture/config/contracts.toml` resolves to >100 JSON
    files and every one of them validates with zero errors;
(b) an ET `time_basis` is INVALID (the UTC rule is enforced by the schema, not by habit);
(c) a `coverage.status` outside the enum is INVALID (an unknown status is never read as
    "not applicable");
(d) auto-detection resolves a real envelope file to `result_envelope.schema.json` from its
    `contract` key alone — the section pins no id, so this is the whole integration.

Run with:  .venv/Scripts/python.exe -m pytest architecture/tests/test_result_envelope.py -q
"""
from __future__ import annotations

import json
import tomllib
from pathlib import Path

import pytest

from tools import validate_artifact as va

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = ROOT / "architecture" / "config" / "contracts.toml"

SECTION = "09-10am"
ENVELOPE_SCHEMA = "result_envelope.schema.json"
OUTCOMES_SCHEMA = "outcomes_0910.schema.json"


def section_spec() -> dict:
    """The section's contracts.toml entry — the test follows the config, never a guess."""
    return tomllib.loads(CONTRACTS.read_text(encoding="utf-8"))["sections"][SECTION]


def evidence_files() -> list[Path]:
    spec = section_spec()
    base = ROOT / str(spec["evidence_dir"])
    return sorted(p for p in base.glob(str(spec["glob"])) if p.is_file())


def envelope_files() -> list[Path]:
    """Only the files that carry the miniend.result envelope contract."""
    out = []
    for path in FILES:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - an unreadable file is (a)'s problem, not this helper's
            continue
        if payload.get("contract") == "miniend.result/1.0":
            out.append(path)
    return out


FILES = evidence_files()
ENVELOPES = envelope_files()


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _mutated(tmp_path: Path, source: Path, mutate) -> Path:
    """Copy one real artifact to a temp dir and apply `mutate` to its parsed payload."""
    payload = json.loads(source.read_text(encoding="utf-8"))
    mutate(payload)
    target = tmp_path / source.name
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return target


def test_a_every_artifact_matched_by_the_glob_validates() -> None:
    """The measured claim: the configured glob covers real files, all of them valid."""
    spec = section_spec()
    assert spec.get("evidence_dir"), f"section {SECTION} is not adopted in contracts.toml"
    assert spec.get("glob") == "normalized/*/*.json", (
        "the section glob moved; re-measure the artifact census before trusting this test: "
        f"{spec.get('glob')!r}"
    )
    assert len(FILES) > 100, (
        f"only {len(FILES)} JSON files matched {spec['glob']!r} under {spec['evidence_dir']} — "
        "the evidence tree moved, or the glob stopped matching"
    )
    assert len(ENVELOPES) > 100, (
        f"only {len(ENVELOPES)} of {len(FILES)} files carry contract='miniend.result/1.0'"
    )

    failures = {_rel(path): va.validate_file(path) for path in FILES}
    failures = {path: errs for path, errs in failures.items() if errs}
    print(f"{len(FILES)} artifacts match {spec['glob']!r} ({len(ENVELOPES)} envelope, "
          f"{len(FILES) - len(ENVELOPES)} other shapes); {len(failures)} invalid")
    assert not failures, (
        f"{len(failures)} of {len(FILES)} artifacts fail their schema — fix the producer, "
        f"or the schema if the schema is what moved: {failures}"
    )


def test_b_non_utc_time_basis_is_invalid(tmp_path: Path) -> None:
    """A UTC-only envelope: an ET artifact must fail, not be quietly tolerated."""
    source = ENVELOPES[0]
    target = _mutated(tmp_path, source, lambda p: p.__setitem__("time_basis", "America/New_York"))

    errors = va.validate_file(target)
    assert errors, (
        f"{_rel(source)} with time_basis='America/New_York' validated clean — the UTC const "
        "is not being enforced"
    )
    assert any("time_basis" in err for err in errors), errors


def test_c_unknown_coverage_status_is_invalid(tmp_path: Path) -> None:
    """An unknown coverage.status is INVALID, never 'not applicable'."""
    source = ENVELOPES[0]
    target = _mutated(
        tmp_path, source, lambda p: p["coverage"].__setitem__("status", "PROBABLY_FINE")
    )

    errors = va.validate_file(target)
    assert errors, (
        f"{_rel(source)} with coverage.status='PROBABLY_FINE' validated clean — the enum is "
        "not being enforced"
    )
    assert any("coverage" in err and "status" in err for err in errors), errors


def test_d_auto_detection_resolves_the_envelope_from_the_contract_key() -> None:
    """No pinned id anywhere: the `contract` fallback in pick_schema is what selects it."""
    source = ENVELOPES[0]
    payload = json.loads(source.read_text(encoding="utf-8"))

    assert "schema" not in payload, (
        f"{_rel(source)} now carries a `schema` key, so this test no longer proves the "
        "`contract` fallback is what resolves it"
    )
    assert "schema_version" not in payload
    assert payload["contract"] == "miniend.result/1.0"

    chosen = va.pick_schema(payload)
    assert chosen is not None, "pick_schema returned None for a real envelope file"
    assert chosen.name == ENVELOPE_SCHEMA, f"auto-detect chose {chosen.name!r}"
    assert chosen.parent == va.SCHEMAS

    # and the same file validates through auto-detection only (no explicit id)
    assert va.validate_file(source) == []


def test_registry_maps_both_section_shapes_to_their_own_schema() -> None:
    """The two ids the section actually emits resolve to two distinct, existing schemas."""
    assert va.REGISTRY["miniend.result/"] == ENVELOPE_SCHEMA
    assert va.REGISTRY["miniend.outcomes_0910/"] == OUTCOMES_SCHEMA
    assert va.resolve_schema("miniend.result/1.0").name == ENVELOPE_SCHEMA
    assert va.resolve_schema("miniend.outcomes_0910/1").name == OUTCOMES_SCHEMA
    assert va.resolve_schema("miniend.result/1.0").is_file()
    assert va.resolve_schema("miniend.outcomes_0910/1").is_file()
    assert va.resolve_schema("miniend.result/1.0") != va.resolve_schema("miniend.outcomes_0910/1")


@pytest.mark.parametrize("key", ["schema", "schema_version"])
def test_explicit_keys_still_win_over_the_contract_fallback(key: str) -> None:
    """`contract` is a fallback only: an explicit id keeps selecting its own schema."""
    payload = {"contract": "miniend.result/1.0", key: "miniend.events/1"}
    assert va.pick_schema(payload).name == "events.schema.json"
