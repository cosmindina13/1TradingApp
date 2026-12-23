"""S3-G3 — rulebook schema gate.

Asserts, over EVERY `### R-` record in `miniend/rules/rulebook-v1.md`, that the
schema the plan asks for is present:

  * `Trigger Conditions` exists (renamed from `Characteristics`)
  * `Characteristics` is NOT a field name anywhere in the file
  * the five governance fields exist: Status / Precedence / Origin / Lifecycle /
    redirect_to
  * every record parses (has Concept, Data Parameters, Analysis Integration,
    What to Do Differently, Tags, Cross-references)
  * `Visual (Heatmap/DOM)` stays OPTIONAL (no record is required to carry it)
  * SQL is DEMOTED: no ```sql fence, no executable Sql
  * no rule was deleted: exactly 31 records

The record file is read-only test input. No writes.

Run: E:/1TradingApp/.venv/Scripts/python.exe -m pytest tests/test_rulebook_schema.py -q
"""
from __future__ import annotations

import re
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[1]
RULEBOOK = V2_ROOT / "miniend" / "rules" / "rulebook-v1.md"

GOVERNANCE = ("Status", "Precedence", "Origin", "Lifecycle", "redirect_to")
CORE = (
    "Concept",
    "Trigger Conditions",
    "Data Parameters",
    "Analysis Integration",
    "What to Do Differently",
    "Tags",
    "Cross-references",
)


def _records() -> list[tuple[str, list[str]]]:
    """Split the rulebook into (rule_id, record_lines) on `### R-` headings."""
    lines = RULEBOOK.read_text(encoding="utf-8").splitlines()
    heads = [i for i, line in enumerate(lines) if line.startswith("### R-")]
    bounds = heads + [len(lines)]
    out = []
    for start, end in zip(bounds, bounds[1:]):
        rid = lines[start].split()[1]
        out.append((rid, lines[start:end]))
    return out


def _fields(record_lines: list[str]) -> list[str]:
    """Field names are `**Name:**` or `**Name (detail):**` at line start."""
    names = []
    for line in record_lines:
        m = re.match(r"^\*\*([^*]+?):?\*\*(.*)$", line)
        if m:
            names.append(m.group(1))
    return names


def test_rulebook_exists_and_has_31_records():
    assert RULEBOOK.is_file(), f"missing rulebook: {RULEBOOK}"
    recs = _records()
    assert len(recs) == 31, f"expected 31 `### R-` records, found {len(recs)}"


def test_no_record_uses_characteristics_as_a_field():
    # `Characteristics` must not appear as a field marker (a heading `**Characteristics:**`).
    for rid, block in _records():
        for line in block:
            assert not line.startswith("**Characteristics:**"), (
                f"{rid}: legacy `**Characteristics:**` field still present"
            )
    raw = RULEBOOK.read_text(encoding="utf-8")
    assert not re.search(r"^\*\*Characteristics:\*\*", raw, flags=re.M)


def test_every_record_has_trigger_conditions_and_governance_fields():
    for rid, block in _records():
        fields = _fields(block)
        assert "Trigger Conditions" in fields, f"{rid}: missing Trigger Conditions"
        for name in GOVERNANCE:
            assert name in fields, f"{rid}: missing {name}"


def test_every_record_parses_all_core_fields_once():
    for rid, block in _records():
        fields = _fields(block)
        for name in CORE:
            # Data Parameters carries a suffix in this file; match by prefix.
            n = sum(1 for f in fields if f == name or f.startswith(name))
            assert n == 1, f"{rid}: expected exactly one {name!r} field, found {n}"


def test_visual_is_optional():
    recs = _records()
    with_visual = [rid for rid, block in recs
                   if any(line.startswith("**Visual (Heatmap/DOM):**") for line in block)]
    assert len(with_visual) == 29, (
        f"Visual is optional: expected 29 records carrying it, found {len(with_visual)}"
    )
    # A record without Visual must still be valid — proven by the parse test above.
    without = [rid for rid, _ in recs if rid not in set(with_visual)]
    assert without == ["R-MGMT-08", "R-ENTRY-10"], without


def test_sql_is_demoted_to_reference():
    raw = RULEBOOK.read_text(encoding="utf-8")
    assert "```sql" not in raw, "a ```sql fence survived — SQL was not demoted"
    # The query text must still be present as a reference, not deleted.
    assert "```text" in raw
    assert "query_intent, not executable until verified" in raw


def test_governance_fields_are_never_invented():
    """Fields the plan gives no value for must be `-` or explicitly UNKNOWN."""
    for rid, block in _records():
        for line in block:
            if line.startswith("**Precedence:**"):
                assert line.strip() == "**Precedence:** -", f"{rid}: {line!r}"
            if line.startswith("**redirect_to:**"):
                assert line.strip() == "**redirect_to:** -", f"{rid}: {line!r}"
            if line.startswith("**Lifecycle:**"):
                assert "UNKNOWN" in line, f"{rid}: lifecycle not backfilled: {line!r}"
            if line.startswith("**Origin:**"):
                assert "UNKNOWN" in line, f"{rid}: origin has no UNKNOWN marker: {line!r}"
            if line.startswith("**Status:**"):
                assert line.strip() == "**Status:** ACTIVE", f"{rid}: {line!r}"
