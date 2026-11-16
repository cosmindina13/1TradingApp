"""Guard the content of already-verified evidence against accidental drift.

`generated_at_utc` and `provenance.derived_at_utc` change on every rebuild by design, so a
byte hash is useless as a stability check. This compares a *stable digest* (the payload with
those two keys removed) against architecture/contract_baseline.json.

Deliberate content changes regenerate the baseline:
    python -c "from architecture.tests.test_content_baseline import write_baseline; write_baseline()"
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "architecture" / "contract_baseline.json"
FINDINGS = ROOT / "TradingTools/miniend/scripts/1-230pm_open/findings"


def stable_digest(payload: dict) -> str:
    body = json.loads(json.dumps(payload))
    body.pop("generated_at_utc", None)
    if isinstance(body.get("provenance"), dict):
        body["provenance"].pop("derived_at_utc", None)
    blob = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def current_digests() -> dict[str, str]:
    return {
        path.name: stable_digest(json.loads(path.read_text(encoding="utf-8")))
        for path in sorted(FINDINGS.glob("*_event_data.json"))
    }


def write_baseline() -> Path:
    BASELINE.write_text(json.dumps({
        "section": "1-230pm_open",
        "rule": "sha256 of payload with generated_at_utc and provenance.derived_at_utc removed",
        "digests": current_digests(),
    }, indent=2) + "\n", encoding="utf-8")
    return BASELINE


def test_section_content_matches_baseline() -> None:
    if not BASELINE.exists() or not FINDINGS.is_dir():
        pytest.skip("no baseline / no findings")
    expected = json.loads(BASELINE.read_text(encoding="utf-8"))["digests"]
    actual = current_digests()
    changed = sorted(k for k in expected if k in actual and expected[k] != actual[k])
    added = sorted(set(actual) - set(expected))
    removed = sorted(set(expected) - set(actual))
    assert not (changed or added or removed), (
        f"evidence content drifted — changed={changed} added={added} removed={removed}. "
        "If the change was intended, regenerate architecture/contract_baseline.json."
    )
