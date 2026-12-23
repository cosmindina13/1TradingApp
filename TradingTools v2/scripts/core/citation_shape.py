#!/usr/bin/env python3
"""S3-G7 — CITATION SHAPE validator (read-only gate over the 31 rule records).

The gate, verbatim (S3_FINAL.md:116)::

    G7 Citation shape — actions ≤200 c with ≥1 numeric trigger, or whitelist JUDGMENT

For every ``### R-`` record in ``miniend/rules/rulebook-v1.md`` this validator
reads the record's **action** (the ``**What to Do Differently:**`` body) and its
**Trigger Conditions** block, and checks::

    action_chars <= 200  AND  (numeric_trigger OR whitelisted JUDGMENT)

A record that fails either clause is flagged ``CITATION_SHAPE_FAIL`` with its
rule id and why. The rulebook is NEVER edited here: a failing record is a
REPORT, not a repair.

Why two shapes of "numeric trigger"
-----------------------------------
The trigger clause is satisfied when any of these literal numeric forms appears
in the record's Trigger Conditions block (the four forms the brief names):

* a percentage          e.g. ``>40%`` / ``±50`` / ``50%``
* a tick count          e.g. ``40 ticks`` / ``8-15 ticks``
* an ATR multiple       e.g. ``1-2 ATR`` / ``2x ATR``
* a multiple            e.g. ``3x`` / ``2+`` / ``10x``

A plain number token (``3+``, ``+1,490``, ``09:00``) also counts: it is a
quantity, not a judgment. ``R-MGMT-01`` satisfies the clause through the ratio
literal ``1.0`` (``ratio < 1.0``). The only records with NO numeric trigger are
the ones the JUDGMENT whitelist covers (``miniend/rules/citation-whitelist-v1.json``)
— each with the record line quoted and the reason a numeric trigger cannot exist.

The whitelist
-------------
``miniend/rules/citation-whitelist-v1.json`` is the sole authority for the
JUDGMENT exception. Every entry carries ``{rule_id, reason, evidence}``:
``evidence`` is the verbatim Trigger Conditions line(s) showing there is no
number to quote, and ``reason`` says why a numeric trigger is impossible.
An entry whose rule already has a numeric trigger is a whitelist-schema error
(it would be a silent override), and is reported as a FAIL.

Usage::

    python scripts/core/citation_shape.py             # tally + failing ids
    python scripts/core/citation_shape.py --json      # per-record verdicts
    python scripts/core/citation_shape.py --check     # exit 1 on any FAIL

Exit codes: 0 = clean (no failing records), 1 = a record failed (see report),
2 = the whitelist/rules file is malformed or cannot be read.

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
WHITELIST = V2_ROOT / "miniend" / "rules" / "citation-whitelist-v1.json"

ACTION_MAX = 200
#: OWNER RULING 2026-12-19: G7's "actions ≤200 c" is the RENDER SURFACE — the
#: card action emitted by ``scripts/core/card_project.py`` (G6, measured max
#: 199 c). The record's full ``**What to Do Differently:**`` body is longer by
#: design (202..443 c) and is NOT capped here. ``action_chars`` below still
#: reports the full record action for evidence; ``card_action_chars`` is the
#: capped surface the gate asserts.
G7_CAPPED_SURFACE = "card_action"
SCHEMA = "citation-shape/1"

_ACTION_FIELD = "**What to Do Differently:**"
_TRIGGER_FIELD = "**Trigger Conditions:**"

#: A "numeric trigger" is any of: percentage, tick count, ATR multiple, multiple,
#: or a bare number token (quantity). Rendered digits are era-independent.
_NUM_RE = re.compile(
    r"""
    (?:
        \d+(?:\.\d+)?\s*%                        # percentage: 40%, 50%
      | \d+(?:\.\d+)?\s*(?:×|x\b)                # multiple: 3x, 10×
      | \d+(?:\.\d+)?\s*(?:-\s*\d+(?:\.\d+)?\s*)?(?:ticks?|ATR|bars?|min(?:ute)?s?|sec(?:ond)?s?)\b  # tick/ATR/bar count
      | \+?\d{1,3}(?:,\d{3})+(?:\.\d+)?          # grouped number: +1,490
      | \b\d+(?:\.\d+)?\b                         # bare number token: 3+, ±50, 1.0
    )
    """,
    re.VERBOSE,
)

#: Sections that end a field block (a `**Field:**` at line start).
_FIELD_START = re.compile(r"^\*\*[^*]+?:\*\*")


def split_records(text: str) -> list[tuple[str, list[str]]]:
    """Split the rulebook into (rule_id, record_lines) on ``### R-`` headings.

    Mirrors the splitter in ``scripts/core/card_project.py`` and
    ``tests/test_rulebook_schema.py`` so this gate reads exactly the same 31
    records the other gates read.
    """
    lines = text.splitlines()
    heads = [i for i, line in enumerate(lines) if line.startswith("### R-")]
    bounds = heads + [len(lines)]
    out: list[tuple[str, list[str]]] = []
    for start, end in zip(bounds, bounds[1:]):
        rid = lines[start].split()[1]
        out.append((rid, lines[start:end]))
    return out


def field_block(block: list[str], field: str) -> list[str]:
    """The body lines of a ``**Field:**`` up to the next ``**Field:**`` or blank run."""
    try:
        i = next(k for k, line in enumerate(block) if line.startswith(field))
    except StopIteration:
        return []
    rest = block[i].split(field, 1)[1].strip()
    parts = [rest] if rest else []
    j = i + 1
    while j < len(block) and block[j].strip() and not _FIELD_START.match(block[j]):
        parts.append(block[j].strip())
        j += 1
    return parts


def _clean(text: str) -> str:
    """One line, whitespace collapsed, no leading list marker / bold label."""
    t = " ".join(text.split())
    t = re.sub(r"^[-*]\s+", "", t)
    t = re.sub(r"^\*\*(.+?):\*\*\s*", "", t)
    return t.strip()


def action_text(block: list[str]) -> str:
    """The record's action: the full ``What to Do Differently`` body, one line."""
    parts = [_clean(p) for p in field_block(block, _ACTION_FIELD)]
    parts = [p for p in parts if p]
    return " ".join(parts)


def numeric_triggers(block: list[str]) -> list[str]:
    """Number tokens found in the record's ``Trigger Conditions`` block, in order."""
    trig = field_block(block, _TRIGGER_FIELD)
    text = " ".join(trig)
    return [m.group(0) for m in _NUM_RE.finditer(text)]


def trigger_line(block: list[str]) -> str:
    """The first non-empty Trigger Conditions line (for evidence/reporting)."""
    trig = [p.strip() for p in field_block(block, _TRIGGER_FIELD) if p.strip()]
    return trig[0] if trig else ""


def load_whitelist(path: Path = WHITELIST) -> dict[str, dict]:
    """Load ``citation-whitelist-v1.json`` -> {rule_id: entry}."""
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data.get("entries", [])
    out: dict[str, dict] = {}
    for e in entries:
        rid = e.get("rule_id")
        if not rid or rid in out:
            raise ValueError(f"citation-whitelist: bad or duplicate rule_id: {rid!r}")
        out[rid] = e
    return out


def card_action_chars(rule_id: str, block: list[str]) -> int:
    """Length of the RENDERED card action (the G7-capped surface, G6).

    Derives the card via ``scripts/core/card_project.py`` so the number the
    gate asserts is the same number the trader reads on the card. Falls back to
    the record action length when the projection is unavailable.
    """
    try:
        import card_project as cp  # same sys.path as this validator
    except Exception:
        return len(action_text(block))
    try:
        card = cp.project_card(rule_id, block)
        return int(card.get("action_chars", 0))
    except Exception:
        return len(action_text(block))


def check_record(rule_id: str, block: list[str],
                 whitelist: dict[str, dict]) -> dict:
    """Return ONE record's verdict. Pure function of the record lines."""
    action = action_text(block)
    action_chars = len(action)
    card_chars = card_action_chars(rule_id, block)
    nums = numeric_triggers(block)
    has_numeric = bool(nums)
    wl = whitelist.get(rule_id)
    whitelisted = wl is not None

    fails: list[str] = []
    # OWNER RULING 2026-12-19: the 200-c cite is the CARD action (G6, measured
    # max 199). The record's full body is longer by design — recorded, not failed.
    if card_chars > ACTION_MAX:
        fails.append(f"card action {card_chars} c > {ACTION_MAX} c")
    if not has_numeric and not whitelisted:
        fails.append("no numeric trigger in Trigger Conditions and not whitelisted JUDGMENT")
    if whitelisted and has_numeric:
        fails.append(
            "whitelisted JUDGMENT but Trigger Conditions carries numeric trigger "
            f"({nums[0]!r}) — whitelist entry is an override, not an exception"
        )

    # Raw Triggers are the record lines as they are — a quoted evidence line
    # that does not appear verbatim in the record is a fake citation.
    return {
        "rule_id": rule_id,
        "action_chars": action_chars,
        "card_action_chars": card_chars,
        "action_cap": ACTION_MAX,
        "action_cap_surface": G7_CAPPED_SURFACE,
        "action": action,
        "has_numeric_trigger": has_numeric,
        "numeric_tokens": nums,
        "trigger_lines": [ln.strip() for ln in field_block(block, _TRIGGER_FIELD)
                         if ln.strip()],
        "trigger_line": trigger_line(block),
        "whitelisted_judgment": whitelisted,
        "whitelist_reason": (wl or {}).get("reason"),
        "fail": bool(fails),
        "fail_reasons": fails,
        "label": "CITATION_SHAPE_FAIL" if fails else (
            "WHITELISTED_JUDGMENT" if whitelisted else "NUMERIC_TRIGGER"),
    }


def build(text: str, whitelist: dict[str, dict]) -> dict:
    """Validate every record and assemble the tally."""
    records = [check_record(rid, block, whitelist)
               for rid, block in split_records(text)]
    numeric = [r["rule_id"] for r in records
               if not r["fail"] and r["label"] == "NUMERIC_TRIGGER"]
    judgment = [r["rule_id"] for r in records
                if not r["fail"] and r["label"] == "WHITELISTED_JUDGMENT"]
    failed = [r for r in records if r["fail"]]
    return {
        "schema": SCHEMA,
        "gate": "S3-G7",
        "rulebook": str(RULEBOOK.relative_to(V2_ROOT)).replace("\\", "/"),
        "whitelist": str(WHITELIST.relative_to(V2_ROOT)).replace("\\", "/"),
        "total_records": len(records),
        "tally": {
            "numeric_trigger": len(numeric),
            "whitelisted_judgment": len(judgment),
            "fail": len(failed),
        },
        "numeric_trigger_ids": numeric,
        "whitelisted_judgment_ids": judgment,
        "fail_ids": [r["rule_id"] for r in failed],
        "fail_detail": {r["rule_id"]: r["fail_reasons"] for r in failed},
        "records": records,
    }


def _print_report(report: dict) -> None:
    n = report["tally"]["numeric_trigger"]
    w = report["tally"]["whitelisted_judgment"]
    f = report["tally"]["fail"]
    print(f"S3-G7 CITATION SHAPE — {report['total_records']} records in {report['rulebook']}")
    print(f"  numeric-trigger        : {n}")
    print(f"  whitelisted JUDGMENT   : {w}")
    print(f"  FAIL                   : {f}")
    if report["whitelisted_judgment_ids"]:
        print("  whitelisted: " + ", ".join(report["whitelisted_judgment_ids"]))
    if f:
        print("  FAIL ids:")
        for rid in report["fail_ids"]:
            for why in report["fail_detail"][rid]:
                print(f"    - {rid}  CITATION_SHAPE_FAIL  {why}")
    print(f"  STATUS: G7 FAIL" if f else "  STATUS: G7 PASS")
    print(f"  capped surface : {G7_CAPPED_SURFACE} <= {ACTION_MAX} c "
          f"(owner ruling 2026-12-19; record bodies reported, not capped)")
    mx = max((r.get("card_action_chars", 0) for r in report["records"]), default=0)
    print(f"  max card action: {mx} c")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="emit the full JSON report")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if any record is CITATION_SHAPE_FAIL")
    args = ap.parse_args(argv)
    try:
        text = RULEBOOK.read_text(encoding="utf-8")
        whitelist = load_whitelist()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"citation_shape: cannot read rules: {exc}", file=sys.stderr)
        return 2
    report = build(text, whitelist)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        _print_report(report)
    if args.check and report["tally"]["fail"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
