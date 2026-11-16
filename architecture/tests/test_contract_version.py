"""Tests for artifact version detection and in-memory migration."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from tools.contract_version import (
    CONTRACT_VERSION,
    LEGACY_VERSION_KEYS,
    MIGRATIONS,
    load_artifact,
    read_version,
)

ROOT = Path(__file__).resolve().parents[2]
REAL_ARTIFACT = (
    ROOT
    / "TradingTools"
    / "miniend"
    / "scripts"
    / "1-230pm_open"
    / "findings"
    / "2026-09-15_event_data.json"
)


def test_read_version_returns_none_without_a_version_key() -> None:
    payload = {"result_type": "session_evidence", "instrument": "NQ"}
    assert read_version(payload) is None
    assert all(key not in payload for key in LEGACY_VERSION_KEYS)


def test_read_version_normalises_integer_and_string_spellings() -> None:
    assert CONTRACT_VERSION == "1.0"
    assert read_version({"schema_version": 1}) == "1.0"
    assert read_version({"schema_version": "1"}) == "1.0"
    assert read_version({"version": "1.0"}) == "1.0"


def test_read_version_maps_namespaced_prefix_form() -> None:
    assert read_version({"schema": "miniend.event_data/1"}) == "1.0"
    assert read_version({"contract": "miniend.result/1.0"}) == "1.0"


def test_load_artifact_reads_real_file_without_rewriting_it() -> None:
    assert REAL_ARTIFACT.is_file(), f"missing real artifact: {REAL_ARTIFACT}"
    before = hashlib.md5(REAL_ARTIFACT.read_bytes()).hexdigest()

    payload = load_artifact(REAL_ARTIFACT)

    after = hashlib.md5(REAL_ARTIFACT.read_bytes()).hexdigest()
    assert isinstance(payload, dict)
    assert read_version(payload) == CONTRACT_VERSION
    assert payload["schema"] == "miniend.event_data/1"  # read-only, not "fixed"
    assert before == after, "load_artifact must never write the source file"


def test_load_artifact_rejects_a_version_it_cannot_migrate(tmp_path: Path) -> None:
    assert (("9.0", CONTRACT_VERSION) in MIGRATIONS) is False
    target = tmp_path / "future_event_data.json"
    payload = {"contract": "9.0", "result_type": "session_evidence"}
    target.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ValueError, match=r"9\.0"):
        load_artifact(target)
