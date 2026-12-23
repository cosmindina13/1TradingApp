"""S3-G5 — edit-discipline gate over the rulebook.

Asserts that `miniend/rules/rulebook-v1.md` has:
  * **Owner** and **Vintage** on all 31 `### R-` records, honest (`UNKNOWN` where the
    source gives none — no name/date invented),
  * a changelog SCHEMA + LEDGER that exist before the next record edit (schema in
    `CHANGELOG-schema.md` with the 7-column line format, ledger `CHANGELOG-v1.md` with a
    first row for the G3 schema change),
  * `grep -cni 'needs example|TBD|TODO'` == 0.

The rulebook + changelog files are read-only test input. No writes.

Run: E:/1TradingApp/.venv/Scripts/python.exe -m pytest tests/test_rulebook_edit_discipline.py -q
"""
from __future__ import annotations

import re
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[1]
RULES = V2_ROOT / "miniend" / "rules"
RULEBOOK = RULES / "rulebook-v1.md"
SCHEMA = RULES / "CHANGELOG-schema.md"
LEDGER = RULES / "CHANGELOG-v1.md"

LINE_FORMAT = "| rule_id | field | old | new | reason | date_utc | author |"


def _records() -> list[tuple[str, list[str]]]:
    """Split the rulebook into (rule_id, record_lines) on `### R-` headings."""
    lines = RULEBOOK.read_text(encoding="utf-8").splitlines()
    heads = [i for i, line in enumerate(lines) if line.startswith("### R-")]
    bounds = heads + [len(lines)]
    out = []
    for start, end in zip(bounds, bounds[1:]):
        out.append((lines[start].split()[1], lines[start:end]))
    return out


def _records_with_field(name: str) -> list[str]:
    out = []
    for rid, block in _records():
        if any(line.startswith(f"**{name}:**") for line in block):
            out.append(rid)
    return out


def test_owner_on_all_31_records():
    assert RULEBOOK.is_file(), f"missing rulebook: {RULEBOOK}"
    assert len(_records()) == 31, f"expected 31 records, found {len(_records())}"
    have = _records_with_field("Owner")
    assert len(have) == 31, f"Owner present on {len(have)}/31: missing {sorted(set(r for r, _ in _records()) - set(have))}"


def test_vintage_on_all_31_records():
    have = _records_with_field("Vintage")
    assert len(have) == 31, f"Vintage present on {len(have)}/31: missing {sorted(set(r for r, _ in _records()) - set(have))}"


def _value(line: str) -> str:
    """The value part of a `**Field:** value` line (text after the closing `**`)."""
    return line.split(":**", 1)[1].strip()


def test_owner_and_vintage_are_honest_never_invented():
    """Source gives no per-rule owner/date: value must be UNKNOWN, never a guessed name/date.

    The parenthetical basis may quote the two file-level stamps (created 2026-07-28,
    last_audited 2026-09-02) — the check is on the VALUE, not the explanatory basis.
    """
    for rid, block in _records():
        for line in block:
            if line.startswith(("**Owner:**", "**Vintage:**")):
                value = _value(line)
                assert value.startswith("UNKNOWN"), f"{rid}: not backfilled UNKNOWN: {line!r}"
                # the explanatory parenthetical may quote the file-level stamps;
                # the VALUE itself must not be a date (check before the first '(')
                head = value.split("(", 1)[0]
                assert not re.search(r"\b(19|20)\d\d-\d\d-\d\d\b", head), (
                    f"{rid}: date in value: {line!r}"
                )


def test_changelog_schema_exists_before_further_edit():
    assert SCHEMA.is_file(), f"missing changelog schema: {SCHEMA}"
    text = SCHEMA.read_text(encoding="utf-8")
    assert LINE_FORMAT in text, "schema does not state the 7-column line format"
    assert "append-only" in text.lower(), "schema must state the ledger is append-only"


def test_changelog_ledger_has_g3_first_entry():
    assert LEDGER.is_file(), f"missing changelog ledger: {LEDGER}"
    rows = [l for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.startswith("| ")]
    assert len(rows) >= 2, "ledger must have a header row and at least one entry"
    assert rows[0].strip() == LINE_FORMAT, f"ledger header drift: {rows[0]!r}"
    body = rows[1:]
    assert any("G3" in r for r in body), "no row records the G3 schema change"
    for r in body:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        assert len(cells) == 7, f"ledger row is not 7 cells: {r!r}"


def test_zero_unresolved_markers():
    raw = RULEBOOK.read_text(encoding="utf-8")
    hits = re.findall(r"needs example|TBD|TODO", raw, flags=re.I)
    assert not hits, f"unresolved markers: {hits}"
