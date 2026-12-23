"""S3-G7 — CITATION SHAPE gate.

S3_FINAL.md:116, verbatim:

    | 7 | **G7 Citation shape** | actions ≤200 c with ≥1 numeric trigger, or
      whitelist JUDGMENT | **M9** |

OWNER RULING 2026-12-19 (coordinator rec, accepted): the "actions ≤200 c" clause is
the RENDER SURFACE — the *card* action produced by `scripts/core/card_project.py`
(G6, measured max 199 c). The record's full `**What to Do Differently:**` body is
longer by design (202..443 c) and is reported, never capped — see
`card_action_chars` in the validator.

Over EVERY `### R-` record in `miniend/rules/rulebook-v1.md` this test asserts:

  * the RENDERED card action (`card_action_chars`, via the G6 projection) is ≤ 200 chars;
  * the record's `**Trigger Conditions:**` block carries ≥ 1 numeric trigger
    (a number / % / ticks / ATR / ×) OR the rule id is whitelisted JUDGMENT in
    `miniend/rules/citation-whitelist-v1.json` with evidence-based reasons;
  * the whitelist is honest: every entry quotes a Trigger Conditions line that
    actually appears verbatim in the record, and no whitelisted rule already
    carries a numeric trigger (that would be an override, not an exception).

The rulebook is read-only test input: never hand-edit it to make this pass —
a failing record is REPORTED by `scripts/core/citation_shape.py`, not repaired.

Run: E:/1TradingApp/.venv/Scripts/python.exe -m pytest tests/test_citation_shape.py -q
"""
from __future__ import annotations

import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V2_ROOT / "scripts" / "core"))

import citation_shape as cs  # noqa: E402

RULEBOOK = V2_ROOT / "miniend" / "rules" / "rulebook-v1.md"
WHITELIST = V2_ROOT / "miniend" / "rules" / "citation-whitelist-v1.json"


def _report() -> dict:
    text = RULEBOOK.read_text(encoding="utf-8")
    wl = cs.load_whitelist(WHITELIST)
    return cs.build(text, wl)


def test_rulebook_has_31_records():
    recs = cs.split_records(RULEBOOK.read_text(encoding="utf-8"))
    assert len(recs) == 31, f"expected 31 `### R-` records, found {len(recs)}"


def test_card_action_is_at_most_200_chars():
    """OWNER RULING 2026-12-19: the 200-c cap is the RENDER SURFACE (card).

    The record's full action body is longer by design — it is reported in
    ``action_chars`` and never capped. The card action (G6 projection) is the
    number a trader reads under time pressure, so that is what this asserts.
    """
    report = _report()
    over = {r["rule_id"]: r["card_action_chars"]
            for r in report["records"] if r["card_action_chars"] > cs.ACTION_MAX}
    assert not over, f"card actions over {cs.ACTION_MAX} c: {over}"
    # the capped surface must actually be derived from the card, not copied
    assert report["records"] and all(
        r["card_action_chars"] <= r["action_chars"] for r in report["records"]
    ), "card action exceeds the record body — the projection is not truncating"


def test_every_record_has_numeric_trigger_or_is_whitelisted_judgment():
    report = _report()
    uncovered = [r["rule_id"] for r in report["records"]
                 if not r["has_numeric_trigger"] and not r["whitelisted_judgment"]]
    assert not uncovered, (
        "no numeric trigger in Trigger Conditions and not whitelisted JUDGMENT: "
        f"{uncovered}"
    )


def test_whitelist_is_evidence_based():
    report = _report()
    wl = cs.load_whitelist(WHITELIST)
    for r in report["records"]:
        if not r["whitelisted_judgment"]:
            continue
        entry = wl[r["rule_id"]]
        assert entry.get("reason"), f"{r['rule_id']}: whitelist entry has no reason"
        ev = entry.get("evidence") or {}
        line = ev.get("line", "")
        assert line, f"{r['rule_id']}: whitelist entry has no evidence line"
        assert line in r["trigger_lines"], (
            f"{r['rule_id']}: evidence line is not verbatim in Trigger Conditions"
        )
        assert not r["has_numeric_trigger"], (
            f"{r['rule_id']}: whitelisted JUDGMENT but Trigger Conditions carries a "
            f"numeric trigger {r['numeric_tokens'][:3]} — whitelist entry is an override"
        )


def test_whitelist_ids_exist_in_the_rulebook():
    report = _report()
    ids = {r["rule_id"] for r in report["records"]}
    for rid in cs.load_whitelist(WHITELIST):
        assert rid in ids, f"whitelist names a rule id not in the rulebook: {rid}"


def test_validator_flags_a_bad_record_and_reports_its_id():
    """A synthetic record with a 250-c action and no numeric/direct whitelist must FAIL.

    G7 cites the card surface; a synthetic record that is NOT in the rulebook
    has no card projection, so the record body is the fallback surface — the
    verdict still fails on the numeric-trigger clause, and the message names the
    capped surface (card) either way.
    """
    bad = [
        "### R-ZZZ-01 synthetic",
        "**Trigger Conditions:**",
        "- price does something vague",
        "**What to Do Differently:** " + "x" * 250,
    ]
    verdict = cs.check_record("R-ZZZ-01", bad, {})
    assert verdict["fail"] is True
    assert verdict["label"] == "CITATION_SHAPE_FAIL"
    assert verdict["action_chars"] == 250
    # the card projection truncates the record body to the ≤200 c surface
    assert verdict["card_action_chars"] == cs.ACTION_MAX + 1
    assert any("no numeric trigger" in w for w in verdict["fail_reasons"])
    assert any("card action 201 c" in w for w in verdict["fail_reasons"])
    assert verdict["action_cap_surface"] == cs.G7_CAPPED_SURFACE


def test_tally_is_reported_and_no_record_fails_either_clause():
    report = _report()
    tally = report["tally"]
    assert (tally["numeric_trigger"] + tally["whitelisted_judgment"]
            + tally["fail"]) == report["total_records"] == 31, tally
    assert report["fail_ids"] == [], (
        f"S3-G7 CITATION_SHAPE_FAIL: {report['fail_ids']}\n"
        f"{report['fail_detail']}\n"
        f"tally={tally} — fix the generator/record in a separate task; this gate "
        "only reports, it never edits the rulebook"
    )
