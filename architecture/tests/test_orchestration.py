"""The cross-section orchestrator must know about every section that has a runner.

`orchestrator/run_all.py` is the one command that rebuilds/checks every section, and it
carries a hand-written `SECTIONS` list. That list is the decay point: a new section dir
with a `run_section.py` is invisible to `run_all.py` until someone remembers to edit it,
and a "full rebuild" then silently skips the new section. This test derives the list
from disk instead of trusting the constant.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "TradingTools" / "miniend" / "scripts"
RUN_ALL = SCRIPTS / "orchestrator" / "run_all.py"


def _load_run_all():
    assert RUN_ALL.is_file(), f"orchestrator entrypoint missing: {RUN_ALL}"
    spec = importlib.util.spec_from_file_location("miniend_orchestrator_run_all", RUN_ALL)
    assert spec and spec.loader, f"cannot build an import spec for {RUN_ALL}"
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _sections_with_runners() -> set[str]:
    return {
        child.name
        for child in SCRIPTS.iterdir()
        if child.is_dir() and (child / "run_section.py").is_file()
    }


def test_sections_covers_every_run_section_dir() -> None:
    module = _load_run_all()
    declared = list(module.SECTIONS)
    on_disk = _sections_with_runners()

    assert on_disk, f"no <section>/run_section.py found under {SCRIPTS}"
    assert declared == sorted(set(declared), key=declared.index), (
        "SECTIONS contains duplicates — run_all.py would run a section twice: "
        f"{declared}"
    )

    missing_from_constant = sorted(on_disk - set(declared))
    assert not missing_from_constant, (
        "these directories have a run_section.py but are missing from "
        "orchestrator/run_all.py:SECTIONS, so a full rebuild would skip them — "
        f"add them to SECTIONS: {missing_from_constant}"
    )

    stale_in_constant = sorted(set(declared) - on_disk)
    assert not stale_in_constant, (
        "orchestrator/run_all.py:SECTIONS names sections whose run_section.py does not "
        f"exist (run_all.py exits 2 on them): {stale_in_constant}"
    )

    assert set(declared) == on_disk
