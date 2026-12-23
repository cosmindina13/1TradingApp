"""S3-G12 — CARD GENERATION + ID IMMUTABILITY gate.

S3_FINAL.md:121, verbatim::

    | 12 | **G12 Card generation + ID immutability** | card is a pure function
       of the record; 0 stale cards; 0 reused retired IDs; every redirect
       resolves | — |

Three clauses, asserted over the LIVE rulebook (read-only input):

  * the card projection is deterministic — re-project twice, bytes equal;
  * 0 stale cards — every card artifact on disk equals the current projection
    (and when none exists the projection IS the only card surface);
  * 0 reused retired IDs + every ``redirect_to`` resolves + acyclic — a
    retired id from the namespace census may never appear as a live ``### R-``
    heading, and every non-empty ``**redirect_to:**`` target must be a live id
    or a named tombstone.

The rulebook is never edited by this test: a failure is REPORTED by
``scripts/core/id_immutability.py``.

Run: E:/1TradingApp/.venv/Scripts/python.exe -m pytest tests/test_id_immutability.py -q
"""
from __future__ import annotations

import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V2_ROOT / "scripts" / "core"))

import id_immutability as ii  # noqa: E402

RULEBOOK = V2_ROOT / "miniend" / "rules" / "rulebook-v1.md"


def _report() -> dict:
    return ii.build()


def _clause(report: dict, name: str) -> dict:
    return next(c for c in report["clauses"] if c["clause"] == name)


def test_gate_passes_on_the_live_rulebook():
    report = _report()
    assert report["pass"] is True, report
    for c in report["clauses"]:
        assert c["pass"] is True, c


def test_card_projection_is_deterministic_on_31_records():
    report = _report()
    c = _clause(report, "card is a pure function of the record")
    assert c["deterministic"] is True
    assert c["cards"] == 31, c["cards"]


def test_retired_census_ids_are_not_live_headings():
    report = _report()
    c = _clause(report, "0 reused retired IDs · every redirect resolves")
    assert c["reused_retired_ids"] == []
    # the census names 6 tombstones — a gate that finds 0 retired ids would be
    # checking nothing, so the live set must be non-empty and disjoint
    assert len(c["retired_ids"]) == 6, c["retired_ids"]
    assert c["retired_ids"] and c["live_ids"]

    live = {rid for rid, _ in ii._split_records(RULEBOOK.read_text(encoding="utf-8"))}
    for rid in c["retired_ids"]:
        assert rid not in live, f"retired id reappears as a live heading: {rid}"


def test_a_reused_retired_id_fails_the_gate():
    """A retired census id that becomes a live heading MUST fail clause 3."""
    text = RULEBOOK.read_text(encoding="utf-8")
    # inject a fake heading for a tombstoned id; the real file is never written
    injected = text + "\n### R-MGMT-07 synthetic reuse\n**Trigger Conditions:**\n- x\n"
    report = ii.build(injected)
    c = _clause(report, "0 reused retired IDs · every redirect resolves")
    assert c["pass"] is False, c
    assert "R-MGMT-07" in c["reused_retired_ids"], c["reused_retired_ids"]


def test_an_unresolved_redirect_fails_the_gate():
    """A ``redirect_to`` pointing at nothing MUST fail clause 3."""
    text = RULEBOOK.read_text(encoding="utf-8")
    injected = text.replace(
        "**redirect_to:** -", "**redirect_to:** R-NOPE-99", 1
    )
    report = ii.build(injected)
    c = _clause(report, "0 reused retired IDs · every redirect resolves")
    assert c["unresolved_redirects"], c
    assert any("R-NOPE-99" in u for u in c["unresolved_redirects"])


def test_a_redirect_cycle_is_detected():
    """A cycle must be reported, not silently accepted."""
    text = RULEBOOK.read_text(encoding="utf-8")
    # two live rules point at each other
    live = [rid for rid, _ in ii._split_records(text)]
    a, b = live[0], live[1]
    injected = text.replace("**redirect_to:** -", f"**redirect_to:** {b}", 1)
    # replace the next '-' (the second record) with a -> cycle a<->b
    injected = injected.replace("**redirect_to:** -", f"**redirect_to:** {a}", 1)
    report = ii.build(injected)
    c = _clause(report, "0 reused retired IDs · every redirect resolves")
    assert c["redirect_cycles"], c
