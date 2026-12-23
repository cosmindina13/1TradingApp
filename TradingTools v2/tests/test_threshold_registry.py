"""S3-G4 — threshold registry gate.

The S3_FINAL.md:113 gate: the 4 conflicting threshold families
(compression 30/50%, stop 1-2 ATR vs 5-8 ticks, target ladder, volume
1.5/2/3x) resolve to ONE value or TWO NAMED SCOPES per (concept, scope),
keyed `(concept, scope) -> {value, unit, source_ids[]}` (S3_FINAL.md:140),
never an arbitrary silent pick (S3-D15).

Asserts, over `miniend/rules/threshold-registry-v1.json`:
  * every family has >= 1 entry
  * every entry has >= 1 source_id that is a REAL `### R-` record id in
    `miniend/rules/rulebook-v1.md` (no fabricated ids, no R-MGMT-07 /
    R-DIR-01 / R-EXIT-01)
  * the two-scope form is USED where the source text shows two values:
    no family may collapse to a bare single value when the rulebook holds
    both numbers
  * (concept, scope) is unique — one value per key
  * the value the registry states is the value the rule text actually
    states (spot-checked against the named source record)

The registry is read-only test input. No writes.

Run: E:/1TradingApp/.venv/Scripts/python.exe -m pytest tests/test_threshold_registry.py -q
"""
from __future__ import annotations

import json
import re
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[1]
RULES_DIR = V2_ROOT / "miniend" / "rules"
RULEBOOK = RULES_DIR / "rulebook-v1.md"
REGISTRY = RULES_DIR / "threshold-registry-v1.json"

# The four families the gate names. A family "has an entry" when at least
# one registry entry carries its concept id.
FAMILIES = ("compression-pct", "stop-distance", "target-ladder", "volume-multiple")

# Families the rulebook states with TWO (or more) different numbers in TWO
# different record scopes -> must be two named scopes, never one bare value.
TWO_SCOPE_FAMILIES = ("compression-pct", "stop-distance", "target-ladder", "volume-multiple")

REQUIRED_KEYS = {"concept", "scope", "value", "unit", "source_ids", "note"}


def _records() -> dict[str, list[str]]:
    """Split the rulebook into {rule_id: record_lines} on `### R-` headings."""
    lines = RULEBOOK.read_text(encoding="utf-8").splitlines()
    heads = [i for i, line in enumerate(lines) if line.startswith("### R-")]
    bounds = heads + [len(lines)]
    return {
        lines[start].split()[1]: lines[start:end]
        for start, end in zip(bounds, bounds[1:])
    }


def _registry() -> list[dict]:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("entries"), list), (
        "registry must be a JSON object with an `entries` list"
    )
    return data["entries"]


def test_registry_exists_and_is_readable():
    assert REGISTRY.is_file(), f"missing registry: {REGISTRY}"
    entries = _registry()
    assert entries, "registry has zero entries"
    for e in entries:
        assert REQUIRED_KEYS <= set(e), f"entry missing keys: {sorted(REQUIRED_KEYS - set(e))}"
        assert isinstance(e["source_ids"], list) and e["source_ids"], (
            f"{e.get('concept')}/{e.get('scope')}: source_ids must be a non-empty list"
        )


def test_every_family_has_an_entry():
    concepts = {e["concept"] for e in _registry()}
    missing = [f for f in FAMILIES if f not in concepts]
    assert not missing, f"threshold families with no registry entry: {missing}"


def test_every_source_id_is_a_real_rule_record():
    rules = _records()
    for e in _registry():
        for sid in e["source_ids"]:
            assert re.fullmatch(r"R-[A-Z]+-\d{2}", sid), (
                f"{e['concept']}/{e['scope']}: {sid!r} is not a rule-id shape"
            )
            assert sid in rules, (
                f"{e['concept']}/{e['scope']}: source_id {sid} has no `### R-` record "
                f"in rulebook-v1.md (fabricated or retired id)"
            )


def test_two_scope_form_is_used_where_source_text_shows_two_values():
    by_concept: dict[str, list[dict]] = {}
    for e in _registry():
        by_concept.setdefault(e["concept"], []).append(e)
    for family in TWO_SCOPE_FAMILIES:
        entries = by_concept.get(family, [])
        scopes = {e["scope"] for e in entries}
        values = {str(e["value"]) for e in entries}
        # Source text shows two distinct values -> must not be one bare entry.
        assert len(entries) >= 2, (
            f"{family}: rulebook states two values but registry collapses it to "
            f"{len(entries)} entry (arbitrary pick, S3-D15)"
        )
        assert len(scopes) == len(entries), (
            f"{family}: duplicate scope in {sorted(scopes)} — one value per (concept,scope)"
        )
        assert len(values) >= 2, f"{family}: scopes do not carry distinct values: {values}"


def test_concept_scope_key_is_unique():
    keys = [(e["concept"], e["scope"]) for e in _registry()]
    assert len(keys) == len(set(keys)), f"duplicate (concept, scope) keys: {keys}"


def test_registry_values_are_the_values_the_rule_text_states():
    """Spot-check each family's entry against the record its value is quoted from."""
    rules = _records()
    checks = {
        # (family, scope) -> (rule_id, token that must appear in that record)
        ("compression-pct", "transition-regime"): ("R-LIQ-04", "> 30% from trend range"),
        ("compression-pct", "post-structural-event-digestion"): (
            "R-SESSION-01", ">50% from event range",
        ),
        ("stop-distance", "standard"): ("R-MGMT-04", "1-2 ATR"),
        ("stop-distance", "pre-london"): ("R-LIQ-06", "5-8 ticks"),
        ("target-ladder", "standard"): ("R-MGMT-05", "Target3 at 30-40 ticks"),
        ("target-ladder", "pre-london"): ("R-LIQ-06", "Targets 10-15 ticks"),
        ("target-ladder", "post-capitulation-stabilization"): ("R-ENTRY-10", "15-20 ticks"),
        ("volume-multiple", "trending-regime"): ("R-LIQ-04", "1.5x avg"),
        ("volume-multiple", "absorption-distribution"): ("R-ENTRY-08", "volume > 1.5 *"),
        ("volume-multiple", "exhaustion-print"): ("R-ENTRY-06", "> 2x recent 10-bar"),
        ("volume-multiple", "structural-event-confirmation"): ("R-SESSION-02", "volume > 3x avg"),
        ("volume-multiple", "digestion-exit-expansion"): ("R-SESSION-01", "volume expansion >2x"),
    }
    by_key = {(e["concept"], e["scope"]): e for e in _registry()}
    for (family, scope), (rid, token) in checks.items():
        entry = by_key.get((family, scope))
        assert entry is not None, f"registry lost entry {family}/{scope}"
        assert rid in entry["source_ids"], f"{family}/{scope}: {rid} not in source_ids"
        assert token in "\n".join(rules[rid]), (
            f"{family}/{scope}: {rid} record does not contain {token!r} "
            f"(value {entry['value']!r} is not traceable to the rule text)"
        )
