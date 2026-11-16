"""SCHEMA.md must be a projection of the schemas, never a hand-edited copy.

If this fails, run `python architecture/tools/schema_docs.py` — do NOT edit SCHEMA.md.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "contracts" / "SCHEMA.md"
TOOL = Path(__file__).resolve().parents[1] / "tools" / "schema_docs.py"


def _render() -> str:
    spec = importlib.util.spec_from_file_location("schema_docs", TOOL)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.render()


def test_schema_md_matches_schemas() -> None:
    assert DOCS.exists(), "architecture/contracts/SCHEMA.md is missing; run schema_docs.py"
    assert DOCS.read_text(encoding="utf-8") == _render(), (
        "SCHEMA.md is stale — regenerate with `python architecture/tools/schema_docs.py`"
    )


def test_every_schema_is_documented() -> None:
    text = DOCS.read_text(encoding="utf-8")
    for schema in sorted((DOCS.parent / "schemas").glob("*.schema.json")):
        assert schema.name in text, f"{schema.name} is not mentioned in SCHEMA.md"
