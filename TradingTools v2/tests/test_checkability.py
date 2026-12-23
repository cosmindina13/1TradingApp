"""S3-G8 — CHECKABILITY gate test.

The gate (S3_FINAL.md:117)::

    G8 Checkability — 18 TESTABLE / 10 MIXED / 3 JUDGMENT;
    TESTABLE name concrete columns.

What this test asserts:
  * every one of the 31 `### R-` records has a class in {TESTABLE, MIXED, JUDGMENT}
  * every TESTABLE record names >= 1 column that EXISTS in the header of
    `trades` (perf.db) or `bars_1min` (replaydata.duckdb) — read live, not
    hardcoded
  * the JSON artifact `miniend/rules/checkability-v1.json` is the same data the
    classifier computes (tally + per-record class/columns), so the stored
    artifact cannot drift from the evidence
  * the tally is printed

The plan's 18/10/3 is recorded as `plan_tally` and NOT asserted: the brief says
report the real tally, do not force the plan's split.

Run: E:/1TradingApp/.venv/Scripts/python.exe -m pytest tests/test_checkability.py -q
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "core"))

import checkability  # noqa: E402

ARTIFACT = ROOT / "miniend" / "rules" / "checkability-v1.json"
RULEBOOK = ROOT / "miniend" / "rules" / "rulebook-v1.md"
CLASSES = {"TESTABLE", "MIXED", "JUDGMENT"}


def _result() -> dict:
    return checkability.classify()


def test_every_record_has_a_class():
    """All 31 `### R-` records carry one class in the allowed enum."""
    result = _result()
    records = checkability._split_records(RULEBOOK.read_text(encoding="utf-8"))
    assert len(records) == 31, f"expected 31 records, got {len(records)}"
    assert len(result["rules"]) == 31, len(result["rules"])
    for r in result["rules"]:
        assert r["class"] in CLASSES, (r["rule_id"], r["class"])
        assert "predicate_sketch" in r and r["predicate_sketch"], r["rule_id"]
        assert "evidence" in r and r["evidence"], r["rule_id"]


def test_every_testable_names_a_real_column():
    """TESTABLE names >= 1 column held in `trades` or `bars_1min` (live header)."""
    result = _result()
    headers = result["held_columns"]
    assert set(headers) == {"trades", "bars_1min"}, list(headers)
    held = set(headers["trades"]) | set(headers["bars_1min"])
    testable = [r for r in result["rules"] if r["class"] == "TESTABLE"]
    assert testable, "no TESTABLE records"
    for r in testable:
        assert r["columns"], f"{r['rule_id']}: TESTABLE with no columns"
        bad = [c for c in r["columns"] if c not in held]
        assert not bad, f"{r['rule_id']}: columns not in the DB header: {bad}"


def test_judgment_names_no_columns():
    """A JUDGMENT record has no row-level predicate, so names no columns."""
    result = _result()
    for r in result["rules"]:
        if r["class"] == "JUDGMENT":
            assert r["columns"] == [], (r["rule_id"], r["columns"])


def test_artifact_matches_the_classifier_and_prints_the_tally():
    """The stored JSON is the classifier's output; the tally is printed here."""
    result = _result()
    assert ARTIFACT.is_file(), f"missing artifact: {ARTIFACT}"
    stored = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    assert stored["schema"] == "checkability-v1"
    assert stored["gate"] == "S3-G8"
    assert stored["rules_count"] == 31
    assert stored["tally"] == result["tally"], (stored["tally"], result["tally"])
    by_id = {r["rule_id"]: r for r in stored["rules"]}
    for r in result["rules"]:
        assert r["rule_id"] in by_id, r["rule_id"]
        assert by_id[r["rule_id"]]["class"] == r["class"], r["rule_id"]
        assert by_id[r["rule_id"]]["columns"] == r["columns"], r["rule_id"]

    tally = result["tally"]
    print(f"\nS3-G8 checkability tally: {result['rules_count']} records — "
          f"TESTABLE={tally['TESTABLE']} MIXED={tally['MIXED']} "
          f"JUDGMENT={tally['JUDGMENT']}")
    print(f"plan says: TESTABLE={result['plan_tally']['TESTABLE']} "
          f"MIXED={result['plan_tally']['MIXED']} "
          f"JUDGMENT={result['plan_tally']['JUDGMENT']}")
