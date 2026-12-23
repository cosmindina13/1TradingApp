"""S3-G6 — the in-session card is DERIVED from the rule records (never hand-edited).

S3_FINAL.md:76 defines the card:
    in-session card (derived) — rule_id@lifecycle + trigger (≤80 c) + action (≤200 c);
    six-rule bundle ≤1,400 c

Owner ruling 2026-12-19: keep the definition (trigger+action), RAISE the cap to ≥1,700 c —
the honest measured cost on the six cited rules is 1,660 c (the plan's 1,283 c measured a
different surface: ID+title+action).
"""
import json
import subprocess
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "scripts" / "core" / "card_project.py"


def _json():
    out = subprocess.run([sys.executable, str(GEN), "--json"], cwd=str(ROOT),
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_every_card_has_trigger_and_action():
    d = _json()
    cards = d["cards"]
    assert len(cards) == 31, len(cards)
    for c in cards:
        assert c["has_trigger"], f"no trigger: {c['rule_id']}"
        assert c["has_action"], f"no action: {c['rule_id']}"
        assert c["trigger_chars"] <= 80, (c["rule_id"], c["trigger_chars"])
        assert c["action_chars"] <= 200, (c["rule_id"], c["action_chars"])
        assert c["card_chars"] <= 280, (c["rule_id"], c["card_chars"])


def test_six_rule_bundle_is_within_the_raised_cap():
    d = _json()
    bundle = d["bundle"]
    assert len(bundle["ids"]) == 6, bundle["ids"]
    text = bundle["card_text"]
    assert bundle["bundle_chars"] <= 1700, bundle["bundle_chars"]
    assert bundle["within_budget"] is True
    assert bundle["every_card_has_trigger_and_action"] is True
    assert "t:" in text and "a:" in text


def test_card_is_a_pure_function_of_the_record():
    """Regenerating from the same rulebook gives identical bytes."""
    a = subprocess.run([sys.executable, str(GEN)], cwd=str(ROOT),
                       capture_output=True, text=True, check=True).stdout
    b = subprocess.run([sys.executable, str(GEN)], cwd=str(ROOT),
                       capture_output=True, text=True, check=True).stdout
    assert a == b
