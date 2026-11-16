"""10-11am start-of-hour ladder family: derived schema, nullable aftermath, aggregate excluded."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = 17
FINDINGS = ROOT / "TradingTools/miniend/scripts/10-11am_open/findings"
SCHEMA_ID = "miniend.start_of_hour_1011/1"

sys.path.insert(0, str(ROOT / "architecture/tools"))
from validate_artifact import validate_file  # noqa: E402


def family() -> list[Path]:
    return sorted(FINDINGS.glob("start_of_hour_2026-*.json"))


def test_family_is_17_files_and_all_valid() -> None:
    files = family()
    assert len(files) == EXPECTED, f"expected {EXPECTED} start_of_hour files, found {len(files)}"
    broken = {p.name: validate_file(p, schema_id=SCHEMA_ID) for p in files}
    broken = {k: v for k, v in broken.items() if v}
    assert not broken, f"invalid artifacts: {broken}"


def test_required_is_the_intersection_of_the_real_files() -> None:
    keysets = {tuple(sorted(json.loads(p.read_text(encoding="utf-8")))) for p in family()}
    assert keysets == {("anchor", "cfg", "date", "has_data", "ladder", "status")}, keysets
    rung = {tuple(sorted(rung["result"])) for p in family() for rung in json.loads(p.read_text(encoding="utf-8"))["ladder"]}
    assert rung == {("aftermath", "cfg", "coin_flip", "event", "padding", "status")}, rung


def test_null_consumed_at_time_is_admitted() -> None:
    """null means the detector measured no consumption (38 of 51 rungs), not a missing field."""
    values = [
        rung["result"]["aftermath"]["consumed_at_time"]
        for p in family()
        for rung in json.loads(p.read_text(encoding="utf-8"))["ladder"]
    ]
    assert None in values and any(v is not None for v in values), values[:5]
    assert all(validate_file(p, schema_id=SCHEMA_ID) == [] for p in family())


def test_wrongly_typed_null_field_is_caught(tmp_path: Path) -> None:
    payload = json.loads(family()[0].read_text(encoding="utf-8"))
    payload["ladder"][0]["result"]["aftermath"]["consumed_at_time"] = 12345
    target = tmp_path / "start_of_hour.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    errors = validate_file(target, schema_id=SCHEMA_ID)
    assert errors and any("consumed_at_time" in e for e in errors), errors


def test_missing_required_key_is_named(tmp_path: Path) -> None:
    payload = json.loads(family()[0].read_text(encoding="utf-8"))
    del payload["ladder"]
    target = tmp_path / "start_of_hour.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    errors = validate_file(target, schema_id=SCHEMA_ID)
    assert errors and any("ladder" in e for e in errors), errors


def test_aggregate_file_is_deliberately_uncovered() -> None:
    """start_of_hour_all.json is a different aggregate shape and must stay out of this family."""
    aggregate = FINDINGS / "start_of_hour_all.json"
    assert aggregate.is_file(), "aggregate disappeared — revisit the exclusion note"
    assert not list(FINDINGS.glob("start_of_hour_2026-*.json")) or aggregate.name not in {
        p.name for p in family()
    }
    assert validate_file(aggregate, schema_id=SCHEMA_ID), (
        "the aggregate now validates against the per-session schema — either the shapes converged "
        "or the schema got too loose"
    )
