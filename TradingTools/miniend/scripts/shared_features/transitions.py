"""The six-category block-to-block transition classifier (WP-2).

Lifted from ``30min_map_prototype/scan_grade_scale.py`` unchanged: six
categories, no seventh, and the two probe bugs its docstring records stay
recorded here because they are the reason the rules are ordered as they are.

    UNCHANGED  a == b            (magnitude-only comparison would print ACCEL)
    BUILD      a == 0, b != 0    nothing -> something
    DIE        b == 0, a != 0    something -> nothing
    REVERSAL   sign(a) != sign(b) (signed-distance comparison would print DECEL)
    ACCEL      same sign, |b| > |a|
    DECEL      same sign, |b| < |a|

``transition_counts`` counts the categories over per-session grade sequences.
Each count carries its denominator (``pairs``); with zero pairs the counts are
empty and ``pairs`` is 0 -- a rate is never invented.

The note is deliberately ONE sentence. The prototype's published text had the
sentence duplicated ("No p-value is published for this table. So no p-value is
published for this table.."); the fix lives here only, the prototype folder
stays untouched (see ``WP2_NOTES.md``).
"""
from __future__ import annotations

from typing import Iterable, Sequence

__all__ = ["transition", "transition_counts", "TRANSITION_NOTE"]


def transition(a: int, b: int) -> str:
    """What changed between consecutive block scores.

    TWO PROBE BUGS FIXED HERE:
      * equal scores must read UNCHANGED -- magnitude-only comparison
        printed ACCEL for +3 -> +3;
      * a sign flip is REVERSAL, not DECEL -- signed comparison printed
        DECEL for -1 -> +2.
    """
    if a == b:
        return "UNCHANGED"
    if a == 0:
        return "BUILD"
    if b == 0:
        return "DIE"
    if (a > 0) != (b > 0):
        return "REVERSAL"
    return "ACCEL" if abs(b) > abs(a) else "DECEL"


#: One sentence, one full stop. Do not append a second restatement.
TRANSITION_NOTE = (
    "These pairs are NOT independent -- adjacent blocks share a day -- so no "
    "p-value is published for this table."
)


def transition_counts(
    grade_sequences: Iterable[Sequence[int]],
) -> dict[str, object]:
    """Count transition categories over per-session grade lists.

    ``grade_sequences`` is one sequence of grades per session (DIR grades are
    the intended input). Only adjacent pairs inside a session are counted, so
    a session boundary never becomes a pair. Returns ``{"counts": {...},
    "pairs": n, "note": ...}``; every count is over ``pairs``, and a zero-pair
    input yields an empty ``counts`` (rates stay blank, never 0).
    """
    counts: dict[str, int] = {}
    pairs = 0
    for sequence in grade_sequences:
        previous = None
        for grade in sequence:
            if previous is not None:
                category = transition(previous, grade)
                counts[category] = counts.get(category, 0) + 1
                pairs += 1
            previous = grade
    return {"counts": counts, "pairs": pairs, "note": TRANSITION_NOTE}
