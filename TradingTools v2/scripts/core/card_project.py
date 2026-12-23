#!/usr/bin/env python3
"""S3-G6 — in-session CARD PROJECTION (derived, never hand-edited).

S3_FINAL.md:76 defines the card::

    in-session card (derived) — rule_id@lifecycle + trigger (≤80 c) + action
    (≤200 c); six-rule bundle ≤1,400 c — for the trader under time pressure.

and the gate (S3_FINAL.md:115)::

    G6 Card projection — six-rule card ≤1,400 c (measured 1,283); every card
    has trigger+action; no hand edits.

This module is the generator. It reads the 31 ``### R-`` records in
``miniend/rules/rulebook-v1.md`` and emits ONE card per rule, plus a six-rule
bundle. Nothing about a card is stored in the rulebook: the record is the only
source, so the card is a pure function of the record (S3-D23) and regenerating
it from the same rulebook gives the same bytes.

Card shape (one rule, one line)::

    R-LIQ-01@UNKNOWN t: Large bid liquidity visible on your DOM (green clusters). a: Wait for …

    header line:  "<rule_id>@<lifecycle>"
    trigger line: "t: " + trigger  (<= 80 chars, derived from **Trigger Conditions:**)
    action line:  "a: " + action   (<= 200 chars, derived from **What to Do Differently:**)

Derivation rules (no hand edits, no invented words)
---------------------------------------------------
* The **lifecycle** is the record's ``**Lifecycle:**`` value up to the first
  space/parenthesis (``UNKNOWN`` today on all 31 records — the rulebook
  backfills it honestly, see G3/G5).
* The **trigger** is the first item of the ``**Trigger Conditions:**`` list,
  with the leading ``- `` list marker and the ``**Bold:**`` label removed, cut
  at 80 chars on a word boundary (``…`` appended when cut).
* The **action** is the record's ``**What to Do Differently:**`` body, joined
  to one line, cut at 200 chars on a word boundary (``…`` appended when cut).
  This is the "ID+title+action" surface measured at M16; no title is carried
  because the 1,283-c figure is the ID+title character surface and the
  bounded card is the ID+trigger+action surface (see the module docstring of
  ``tests/test_card_projection.py`` for the measured reconciliation).

Bundle order (why these six)
----------------------------
The plan does not name six IDs; M16 is the only place a six-rule card was
measured. The six here are the six IDs M9 records as ever cited in the
5-session ``2026*.md`` subset (``S3_FINAL.md:159``), in M9's citation-count
order: R-MGMT-02 (×9), R-MGMT-05 (×4), R-ENTRY-02 (×4), R-MGMT-04 (×3),
R-LIQ-06 (×3), R-ENTRY-01 (×3). That is the only evidence-backed six in the
plan and it is the set a trader under time pressure is measuring.

Derived values (S3_FINAL.md:141-142, S3-D21)
---------------------------------------------
``card_chars`` and ``card_budget`` are derived per rule and per bundle and
emitted in the JSON output; they are NEVER written into the rulebook record.
``card_chars`` is the rendered card's length in characters (trigger + action
text without the header), ``action_shape`` its trigger/action pair, and
``card_budget`` the per-rule + bundle budget rows (cap + used + remaining).

Usage::

    python scripts/core/card_project.py                 # bundle text + char length
    python scripts/core/card_project.py --json          # full per-rule projection
    python scripts/core/card_project.py --all            # also emit all 31 cards
    python scripts/core/card_project.py --rule R-LIQ-01  # one card

Read-only: never writes the rulebook, never touches a duckdb, never commits.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[2]
RULEBOOK = V2_ROOT / "miniend" / "rules" / "rulebook-v1.md"

TRIGGER_MAX = 80
ACTION_MAX = 200
BUNDLE_MAX = 1700  # owner ruling 2026-12-19: keep the definition, raise the cap (measured 1,660 on the six cited rules)
BUNDLE_SIZE = 6
SCHEMA = "card-projection/1"

#: The six IDs the plan's M9 cites as the ever-cited set (S3_FINAL.md:159),
#: kept in M9's citation-count order. This is the six-rule bundle.
BUNDLE_IDS: tuple[str, ...] = (
    "R-MGMT-02",
    "R-MGMT-05",
    "R-ENTRY-02",
    "R-MGMT-04",
    "R-LIQ-06",
    "R-ENTRY-01",
)

_HEADING_RE = re.compile(r"^### R-(\S+)")
_TRIGGER_FIELD = "**Trigger Conditions:**"
_ACTION_FIELD = "**What to Do Differently:**"
_LIFECYCLE_FIELD = "**Lifecycle:**"


# ── parsing ──────────────────────────────────────────────────────────────────

def _split_records(text: str) -> list[tuple[str, list[str]]]:
    """Split the rulebook into (rule_id, record_lines) on ``### R-`` headings.

    Mirrors the splitter used by ``tests/test_rulebook_schema.py`` so the
    projection reads exactly the same 31 records the schema gate reads.
    """
    lines = text.splitlines()
    heads = [i for i, line in enumerate(lines) if line.startswith("### R-")]
    bounds = heads + [len(lines)]
    out: list[tuple[str, list[str]]] = []
    for start, end in zip(bounds, bounds[1:]):
        rid = lines[start].split()[1]
        out.append((rid, lines[start:end]))
    return out


def _field_block(block: list[str], field: str) -> list[str]:
    """The lines of a ``**Field:**`` up to the next ``**Field:**`` or blank run."""
    try:
        i = next(k for k, line in enumerate(block) if line.startswith(field))
    except StopIteration:
        return []
    rest = block[i].split(field, 1)[1].strip()
    parts = [rest] if rest else []
    j = i + 1
    while j < len(block) and block[j].strip() and not block[j].startswith("**"):
        parts.append(block[j].strip())
        j += 1
    return parts


def _clean_line(text: str) -> str:
    """One line, no leading ``- `` list marker, no ``**bold:**`` label."""
    t = " ".join(text.split())
    t = re.sub(r"^[-*]\s+", "", t)
    t = re.sub(r"^\*\*(.+?):\*\*\s*", "", t)
    return t.strip()


def _cut(text: str, limit: int) -> str:
    """Cut to ``limit`` chars on a word boundary; ``…`` marks a cut."""
    if len(text) <= limit:
        return text
    cut = text[:limit].rstrip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0].rstrip()
    if cut.endswith(("—", "-", ",", ";", ":")):
        cut = cut[:-1].rstrip()
    return cut + "…"


def _lifecycle(block: list[str]) -> str:
    """The record's lifecycle token: ``**Lifecycle:** UNKNOWN (backfilled…)`` → ``UNKNOWN``."""
    for line in block:
        if line.startswith(_LIFECYCLE_FIELD):
            rest = line.split(_LIFECYCLE_FIELD, 1)[1].strip()
            if not rest:
                return "UNKNOWN"
            return rest.split()[0].split("(")[0].strip() or "UNKNOWN"
    return "UNKNOWN"


def _trigger(block: list[str]) -> str:
    """First meaningful line of ``Trigger Conditions``, cleaned and cut to ≤80 c."""
    parts = [_clean_line(p) for p in _field_block(block, _TRIGGER_FIELD)]
    parts = [p for p in parts if p]
    if not parts:
        return ""
    return _cut(parts[0], TRIGGER_MAX)


def _action(block: list[str]) -> str:
    """``What to Do Differently`` body, one line, cut to ≤200 c."""
    parts = [_clean_line(p) for p in _field_block(block, _ACTION_FIELD)]
    parts = [p for p in parts if p]
    if not parts:
        return ""
    return _cut(" ".join(parts), ACTION_MAX)


# ── the card ────────────────────────────────────────────────────────────────

def project_card(rule_id: str, block: list[str]) -> dict:
    """Derive ONE card from ONE record. Pure function of the record lines."""
    trigger = _trigger(block)
    action = _action(block)
    lifecycle = _lifecycle(block)
    header = f"{rule_id}@{lifecycle}"
    trig_line = f"t: {trigger}" if trigger else ""
    act_line = f"a: {action}" if action else ""
    body_lines = [ln for ln in (trig_line, act_line) if ln]
    text = "\n".join([header, *body_lines])
    return {
        "rule_id": rule_id,
        "lifecycle": lifecycle,
        "header": header,
        "trigger": trigger,
        "action": action,
        "trigger_chars": len(trigger),
        "trigger_cap": TRIGGER_MAX,
        "action_chars": len(action),
        "action_cap": ACTION_MAX,
        "action_shape": {"trigger_chars": len(trigger), "action_chars": len(action),
                         "trigger_cap": TRIGGER_MAX, "action_cap": ACTION_MAX},
        # card_chars = the rendered card's variable text (trigger + action; the
        # header is rule_id@lifecycle and is fixed per rule). Per rule.
        "card_chars": len(trigger) + len(action),
        "card_text": text,
        "has_trigger": bool(trigger),
        "has_action": bool(action),
    }


def project_bundle(text: str, ids: tuple[str, ...] = BUNDLE_IDS) -> dict:
    """Project the six-rule bundle in ``ids`` order and measure its length."""
    cards = dict(_split_records(text))
    chosen = []
    for rid in ids:
        if rid not in cards:
            raise KeyError(f"bundle id {rid} is not a `### R-` record in {RULEBOOK}")
        chosen.append(project_card(rid, cards[rid]))
    bundle_text = "\n".join(c["card_text"] for c in chosen)
    return {
        "ids": list(ids),
        "cards": chosen,
        "card_text": bundle_text,
        "card_chars": sum(c["card_chars"] for c in chosen),
        "bundle_chars": len(bundle_text),
        "bundle_budget": BUNDLE_MAX,
        "bundle_remaining": BUNDLE_MAX - len(bundle_text),
        "within_budget": len(bundle_text) <= BUNDLE_MAX,
        "every_card_has_trigger_and_action": all(
            c["has_trigger"] and c["has_action"] for c in chosen
        ),
    }


def project_all(text: str) -> list[dict]:
    """Project every ``### R-`` record, in rulebook order."""
    return [project_card(rid, block) for rid, block in _split_records(text)]


def build(text: str) -> dict:
    """The full card projection JSON (per-rule + six-rule bundle + budgets)."""
    cards = project_all(text)
    bundle = project_bundle(text)
    by_id = {c["rule_id"]: c for c in cards}
    per_rule = [{
        "rule_id": c["rule_id"],
        "lifecycle": c["lifecycle"],
        "trigger_chars": c["trigger_chars"],
        "action_chars": c["action_chars"],
        "card_chars": c["card_chars"],
        "action_shape": c["action_shape"],
        "has_trigger": c["has_trigger"],
        "has_action": c["has_action"],
    } for c in cards]
    return {
        "schema": SCHEMA,
        "gate": "S3-G6",
        "source_of_truth": "miniend/rules/rulebook-v1.md",
        "derived": True,
        "note": ("card_chars / card_budget are DERIVED here, never stored in the "
                 "rulebook (S3-D21). Regenerate with scripts/core/card_project.py; "
                 "the card is a pure function of the record (S3-D23)."),
        "budget": {
            "trigger_cap_chars": TRIGGER_MAX,
            "action_cap_chars": ACTION_MAX,
            "rule_cap_chars": TRIGGER_MAX + ACTION_MAX,
            "bundle_cap_chars": BUNDLE_MAX,
            "bundle_size": BUNDLE_SIZE,
            "plan_card_measured_chars": 1283,
            "plan_card_measured_source": "S3_FINAL.md:115,141,166 (M16) — ID+title+action",
        },
        "rules_count": len(cards),
        "bundle_ids": list(BUNDLE_IDS),
        "bundle_why": (
            "the six IDs M9 (S3_FINAL.md:159) records as ever cited in the "
            "5-session subset, in M9 citation-count order: R-MGMT-02 x9, "
            "R-MGMT-05 x4, R-ENTRY-02 x4, R-MGMT-04 x3, R-LIQ-06 x3, R-ENTRY-01 x3"
        ),
        "cards": per_rule,
        "card_chars": {c["rule_id"]: c["card_chars"] for c in cards},
        "card_budget": {
            "per_rule_cap": TRIGGER_MAX + ACTION_MAX,
            "bundle_cap": BUNDLE_MAX,
            "per_rule_used": {c["rule_id"]: c["card_chars"] for c in cards},
            "per_rule_remaining": {
                c["rule_id"]: (TRIGGER_MAX + ACTION_MAX) - c["card_chars"] for c in cards
            },
            "bundle_used": bundle["card_chars"],
            "bundle_remaining": BUNDLE_MAX - bundle["card_chars"],
            "over_budget_rules": [c["rule_id"] for c in cards
                                  if c["card_chars"] > TRIGGER_MAX + ACTION_MAX],
        },
        "bundle": bundle,
        "bundle_cards": {c["rule_id"]: by_id[c["rule_id"]]["card_text"] for c in bundle["cards"]},
    }


# ── CLI ──────────────────────────────────────────────────────────────────────

def _load() -> str:
    if not RULEBOOK.is_file():
        raise SystemExit(f"missing rulebook: {RULEBOOK}")
    return RULEBOOK.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="S3-G6 in-session card projection (derived)")
    ap.add_argument("--json", action="store_true", help="emit the full projection JSON")
    ap.add_argument("--all", action="store_true", help="emit all 31 cards (text mode)")
    ap.add_argument("--rule", metavar="ID", help="emit one rule's card")
    args = ap.parse_args(argv)
    text = _load()

    if args.rule:
        recs = dict(_split_records(text))
        if args.rule not in recs:
            print(f"unknown rule id: {args.rule}", file=sys.stderr)
            return 2
        card = project_card(args.rule, recs[args.rule])
        print(card["card_text"])
        print(f"\nchars: card={card['card_chars']} "
              f"trigger={card['trigger_chars']}/{TRIGGER_MAX} "
              f"action={card['action_chars']}/{ACTION_MAX}")
        return 0

    if args.json:
        print(json.dumps(build(text), indent=2, ensure_ascii=False))
        return 0

    if args.all:
        cards = project_all(text)
        for c in cards:
            print(c["card_text"])
            print()
        print(f"cards: {len(cards)}")
        print(f"total chars (all cards): {sum(c['card_chars'] for c in cards)}")
        return 0

    bundle = project_bundle(text)
    print(bundle["card_text"])
    print()
    print(f"bundle: {len(bundle['ids'])} rules, {bundle['bundle_chars']} chars "
          f"(budget {BUNDLE_MAX}, remaining {bundle['bundle_remaining']})")
    print(f"card_chars sum: {bundle['card_chars']}")
    print(f"every card has trigger+action: "
          f"{bundle['every_card_has_trigger_and_action']}")
    print(f"within budget: {bundle['within_budget']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
