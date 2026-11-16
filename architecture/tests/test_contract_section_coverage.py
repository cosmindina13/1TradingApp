"""Every real section must be declared in the contract map.

`test_orchestration` keeps `run_all.SECTIONS` in sync; this keeps
`architecture/config/contracts.json` in sync. Without it, a new section silently
gets no contract coverage and `--section <name>` looks like a typo.
"""
from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "TradingTools" / "miniend" / "scripts"
CONTRACTS = ROOT / "architecture" / "config" / "contracts.toml"


def real_sections() -> set[str]:
    return {
        path.parent.name.removesuffix("_open")
        for path in SCRIPTS.glob("*/run_section.py")
    }


def test_every_section_is_declared() -> None:
    declared = set(tomllib.loads(CONTRACTS.read_text(encoding="utf-8"))["sections"])
    missing = sorted(real_sections() - declared)
    assert not missing, (
        f"sections with a run_section.py but no entry in architecture/config/contracts.json: {missing}"
    )


def test_no_phantom_sections() -> None:
    declared = set(tomllib.loads(CONTRACTS.read_text(encoding="utf-8"))["sections"])
    phantom = sorted(declared - real_sections())
    assert not phantom, f"contracts.json declares sections that do not exist on disk: {phantom}"
