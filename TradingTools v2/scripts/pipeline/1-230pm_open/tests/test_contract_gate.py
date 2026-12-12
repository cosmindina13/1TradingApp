"""Tests for the artifact-contract gate wired into `check_consistency()`.

`validate_evidence_dir()` is the live gate: every `findings/*_event_data.json`
must validate against its registered schema, and a broken or unknown artifact is
reported as a problem instead of crashing `--check`.

SAFETY: the real `findings/` directory is READ-ONLY here. Every mutation happens
on a `tmp_path` copy.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

SECTION = Path(__file__).resolve().parents[1]
FINDINGS = SECTION / "findings"

if str(SECTION) not in sys.path:
    sys.path.insert(0, str(SECTION))

def _load_runner(alias: str):
    """Load this section's run_section.py under a unique module name.

    Every section has a file called run_section.py, so a plain `import run_section`
    resolves to whichever section pytest imported first — the second section's tests
    then fail with AttributeError on their own helpers.
    """
    import importlib.util

    path = Path(__file__).resolve().parents[1] / "run_section.py"
    spec = importlib.util.spec_from_file_location(alias, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[alias] = module
    spec.loader.exec_module(module)
    return module

run_section = _load_runner("run_section_1230")
validate_evidence_dir = run_section.validate_evidence_dir


SAMPLE = FINDINGS / "2026-07-30_event_data.json"


def _copy_sample(tmp_path: Path) -> Path:
    """Copy one real artifact into tmp_path and return the copy."""
    target = tmp_path / SAMPLE.name
    shutil.copy2(SAMPLE, target)
    return target


def test_live_section_is_clean() -> None:
    """The published section validates: 17 artifacts, zero schema problems."""
    assert len(list(FINDINGS.glob("*_event_data.json"))) == 17
    assert validate_evidence_dir(FINDINGS) == []


def test_broken_artifact_is_reported(tmp_path: Path) -> None:
    """A rate without a denominator is not publishable."""
    copy = _copy_sample(tmp_path)
    payload = json.loads(copy.read_text(encoding="utf-8"))
    del payload["rates"]["volume_spike_cross_day"]["denominator"]
    copy.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    problems = validate_evidence_dir(tmp_path)

    assert problems, "a rate missing its denominator must be reported"
    assert any(copy.name in p for p in problems)
    assert any("denominator" in p for p in problems)


def test_unknown_schema_id_is_invalid(tmp_path: Path) -> None:
    """An unregistered `schema` id is INVALID, never 'not applicable'."""
    copy = _copy_sample(tmp_path)
    payload = json.loads(copy.read_text(encoding="utf-8"))
    payload["schema"] = "miniend.nonsense/9"
    copy.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    problems = validate_evidence_dir(tmp_path)

    assert problems
    assert any("no schema registered" in p for p in problems)


def test_missing_dir_does_not_crash(tmp_path: Path) -> None:
    """A missing findings dir is a readable problem, not an exception."""
    problems = validate_evidence_dir(tmp_path / "nope")

    assert isinstance(problems, list)
    assert problems
    assert any("nope" in p for p in problems)


def test_manifest_validates_and_has_its_own_id(tmp_path):
    """The manifest is its own shape; it must not share the event_data id."""
    import json as _json

    manifest = SECTION / "event_data" / "manifest.json"
    if not manifest.is_file():
        pytest.skip("manifest not built")
    payload = _json.loads(manifest.read_text(encoding="utf-8"))
    assert payload["schema"] == "miniend.manifest/1"
    assert run_section.validate_manifest(manifest) == []

    broken = _json.loads(_json.dumps(payload))
    broken.pop("modules")
    target = tmp_path / "manifest.json"
    target.write_text(_json.dumps(broken), encoding="utf-8")
    problems = run_section.validate_manifest(target)
    assert problems and any("modules" in p for p in problems)
