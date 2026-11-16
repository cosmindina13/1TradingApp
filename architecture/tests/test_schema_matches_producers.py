"""Every produced evidence artifact must satisfy the contract it claims.

The schema and the detectors are edited by different work: a field renamed in a section's
build module is a silent schema violation until someone runs the gate. This test runs the
gate over the section's real `findings/` output, so producer drift is caught at test time.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from tools.validate_artifact import validate_file

ROOT = Path(__file__).resolve().parents[2]
FINDINGS = ROOT / "TradingTools" / "miniend" / "scripts" / "1-230pm_open" / "findings"


def _artifacts() -> list[Path]:
    if not FINDINGS.is_dir():
        return []
    return sorted(FINDINGS.glob("*_event_data.json"))


ARTIFACTS = _artifacts()
_NO_ARTIFACT = "__findings_dir_absent__"


@pytest.mark.parametrize(
    "artifact",
    ARTIFACTS or [None],
    ids=[p.name for p in ARTIFACTS] or [_NO_ARTIFACT],
)
def test_findings_artifact_matches_schema(artifact: Path | None) -> None:
    if artifact is None:
        pytest.skip(f"no findings directory to check: {FINDINGS}")

    errors = validate_file(artifact)
    assert errors == [], (
        f"{artifact.name} does not satisfy its artifact contract — fix the producer "
        f"(or the schema, if the schema is what moved): {errors}"
    )
