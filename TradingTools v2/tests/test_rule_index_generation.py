"""S3-G11 — the index is a generated function of the rule records.

Gate: generated index set == heading set (minus tombstones); no `||` rows; report
citations validated.  The Retired (tombstoned) table is deliberately NOT part of the
rule index set — the six retired ids keep a row there with disposition + redirect.
"""
import re
import subprocess
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "scripts" / "core" / "gen_rule_index.py"
INDEX = ROOT / "miniend" / "rules" / "rulebook-index-v1.md"
RULEBOOK = ROOT / "miniend" / "rules" / "rulebook-v1.md"
NAMESPACE = ROOT / "scripts" / "skills-canon" / "rule-namespace.json"


def _rule_rows():
    """The rule-index rows: everything before the `## Retired` section."""
    text = INDEX.read_text(encoding="utf-8")
    head = text.split("## Retired", 1)[0]
    return [l for l in head.splitlines() if l.startswith("| R-")]


def _headings():
    return [l for l in RULEBOOK.read_text(encoding="utf-8").splitlines()
            if l.startswith("### R-")]


def test_index_is_regenerated_and_current():
    """Re-run the generator; it must reproduce the on-disk index byte-for-byte."""
    before = INDEX.read_text(encoding="utf-8")
    out = subprocess.run([sys.executable, str(GEN)], cwd=str(ROOT),
                         capture_output=True, text=True, check=True)
    after = INDEX.read_text(encoding="utf-8")
    assert after == before, "index is stale: generator output differs from disk"
    assert "wrote" in out.stdout


def test_index_set_equals_heading_set_minus_tombstones():
    rows = _rule_rows()
    heads = _headings()
    assert len(rows) == 31, len(rows)
    assert len(heads) == 31, len(heads)
    row_ids = [r.split("|")[1].strip() for r in rows]
    head_ids = [h.removeprefix("### ").split()[0] for h in heads]
    assert row_ids == head_ids, "generated index set != heading set (order = heading order)"


def test_no_pipe_pipe_rows_and_citations_resolve():
    text = INDEX.read_text(encoding="utf-8")
    assert "||" not in text, "arbitrary '||' row present"
    # every R- id cited in the rule table resolves to a heading id or a tombstone id
    ns = NAMESPACE.read_text(encoding="utf-8") if NAMESPACE.exists() else "{}"
    tombstones = set(re.findall(r'"(R-[A-Z]+-\d+)"', ns))
    valid = {h.removeprefix("### ").split()[0] for h in _headings()} | tombstones
    for m in re.finditer(r"\b(R-[A-Z]+-\d+)\b", text):
        assert m.group(1) in valid, f"citation does not resolve: {m.group(1)}"
