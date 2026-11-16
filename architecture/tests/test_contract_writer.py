"""Tests for the single artifact writer: byte compatibility and atomic validation.

The writer is the choke point every section adopts, so these tests pin the two
things that would hurt most if they drifted:

* the bytes on disk stay identical to what ``build_event_data.write_json``
  produces (a formatting change would rewrite every existing evidence file), and
* an invalid payload never replaces a good artifact.

Every test writes under ``tmp_path``; nothing here touches the repo's findings.
"""
from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path

import pytest
from tools.contract_writer import (
    REQUIRED_PROVENANCE,
    ArtifactInvalid,
    clean,
    write_artifact,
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


@pytest.fixture()
def real_payload() -> dict:
    """A payload that already satisfies the event_data schema."""
    return json.loads(REAL_ARTIFACT.read_text(encoding="utf-8"))


def _without_stamp(payload: dict) -> dict:
    out = dict(payload)
    out.pop("generated_at_utc", None)
    return out


def test_round_trip_preserves_payload(tmp_path: Path, real_payload: dict) -> None:
    payload = deepcopy(real_payload)

    written = write_artifact(tmp_path / "event_data.json", payload)

    assert isinstance(written, Path)
    assert written == tmp_path / "event_data.json"
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert _without_stamp(on_disk) == _without_stamp(real_payload)


def test_byte_format_matches_the_existing_producer(
    tmp_path: Path, real_payload: dict
) -> None:
    written = write_artifact(tmp_path / "event_data.json", deepcopy(real_payload))

    text = written.read_text(encoding="utf-8")  # universal newlines -> '\n'
    assert text.startswith('{\n  "')
    assert text.endswith("}\n")
    assert "\t" not in text

    # The historical producer's formula, reproduced verbatim (note: the default
    # ensure_ascii=True is part of it — existing artifacts store escaped UTF-8).
    reference = json.dumps(clean(real_payload), indent=2, allow_nan=False) + "\n"
    assert text == reference
    # ...and the real file on disk is that same text (CRLF is just Windows text mode).
    assert text == REAL_ARTIFACT.read_text(encoding="utf-8")
    assert written.read_bytes().replace(b"\r\n", b"\n") == text.encode("utf-8")

    # Non-ASCII must stay escaped; raw UTF-8 here would rewrite every artifact.
    assert "\\u2014" in text
    assert "—" not in text
    written.read_bytes().decode("ascii")


def test_missing_provenance_key_is_rejected(tmp_path: Path, real_payload: dict) -> None:
    provenance = {
        "source_tool": "test/contract_writer",
        "tool_version": "1.0",
        "config_hash": "deadbeef",
        "derived_at_utc": "2026-01-01T00:00:00Z",
    }
    missing = REQUIRED_PROVENANCE[-1]
    del provenance[missing]

    with pytest.raises(ValueError) as excinfo:
        write_artifact(
            tmp_path / "event_data.json",
            deepcopy(real_payload),
            provenance=provenance,
        )

    assert missing in str(excinfo.value)
    assert not (tmp_path / "event_data.json").exists()


def test_invalid_artifact_never_lands(tmp_path: Path, real_payload: dict) -> None:
    destination = tmp_path / "event_data.json"
    sentinel = b'{"sentinel": "do not touch"}\n'
    destination.write_bytes(sentinel)

    broken = deepcopy(real_payload)
    del broken["rates"]  # required by the event_data schema

    with pytest.raises(ArtifactInvalid) as excinfo:
        write_artifact(destination, broken)

    assert excinfo.value.errors
    assert destination.read_bytes() == sentinel
    assert list(tmp_path.glob("*.tmp")) == []


def test_schema_id_sets_absent_identifier_and_refuses_conflict(
    tmp_path: Path, real_payload: dict
) -> None:
    payload = deepcopy(real_payload)
    del payload["schema"]

    written = write_artifact(
        tmp_path / "event_data.json",
        payload,
        schema_id="miniend.event_data/1",
    )
    assert json.loads(written.read_text(encoding="utf-8"))["schema"] == "miniend.event_data/1"

    conflicting = deepcopy(real_payload)
    assert conflicting["schema"] == "miniend.event_data/1"
    with pytest.raises(ValueError) as excinfo:
        write_artifact(
            tmp_path / "other.json",
            conflicting,
            schema_id="miniend.event_data/2",
        )
    message = str(excinfo.value)
    assert "miniend.event_data/1" in message
    assert "miniend.event_data/2" in message
    assert not (tmp_path / "other.json").exists()


def test_generated_at_utc_is_injected(tmp_path: Path, real_payload: dict) -> None:
    payload = deepcopy(real_payload)
    del payload["generated_at_utc"]

    written = write_artifact(tmp_path / "event_data.json", payload)

    stamp = json.loads(written.read_text(encoding="utf-8"))["generated_at_utc"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", stamp)


def test_write_artifact_reproduces_existing_artifact_bytes(tmp_path):
    """The load-bearing guarantee: adopting this writer must not rewrite a byte.

    Compares through the real write path (text mode, so platform newline
    translation applies exactly as it does in the producer). This is what makes
    the swap in a section a refactor rather than a data migration.
    """
    import json as _json
    from pathlib import Path as _Path

    import pytest as _pytest

    from architecture.tools.contract_writer import write_artifact as _write

    root = _Path(__file__).resolve().parents[2]
    original = root / "TradingTools/miniend/scripts/1-230pm_open/findings/2026-09-15_event_data.json"
    if not original.exists():
        _pytest.skip("pilot artifact not present")
    payload = _json.loads(original.read_text(encoding="utf-8"))
    dest = tmp_path / original.name
    _write(dest, payload)
    assert dest.read_bytes() == original.read_bytes(), (
        "writer output differs from the on-disk artifact; adopting it would rewrite evidence"
    )
