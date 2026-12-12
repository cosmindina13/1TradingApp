"""The rotate-by-day null for same-direction continuation (WP-2).

Lifted from ``30min_map_prototype/scan_grade_scale.py`` ``main()``: the observed
rate is the share of adjacent non-zero DIR grades that keep their sign within a
session; the null rotates each session's grade sequence by ``r`` positions
(``r != 0``) and recomputes the same share. Rotation preserves within-day
autocorrelation and the day's overall drift while destroying the block-to-block
alignment, so a real continuation signal has to beat it.

Nothing is retuned: ``N_TRIALS`` comes from :mod:`shared_features.grading`
(5000), the seed is 11, and the percentile index is the prototype's
``int(0.95 * len(rates))``.

Denominators are explicit. A zero denominator (no adjacent non-zero pairs) is
``None`` for every rate and the verdict ``"no denominator"`` -- never 0.0%.
"""
from __future__ import annotations

import random
from typing import Iterable, Sequence

from .grading import N_TRIALS

__all__ = ["rotate_by_day_null"]


def rotate_by_day_null(
    grade_sequences: Iterable[Sequence[int]],
    *,
    n_trials: int = N_TRIALS,
    seed: int = 11,
) -> dict[str, object]:
    """Observed same-direction rate vs the rotate-by-day null.

    Returns ``observed_same_direction_pct``, ``numerator``, ``denominator``,
    ``null_median_pct``, ``null_p95_pct``, ``beats_null_p95`` and ``verdict``.
    A sequence shorter than two grades cannot be rotated and contributes
    nothing (it has no pairs and no null draw).
    """
    sequences = [list(sequence) for sequence in grade_sequences]

    numerator = 0
    denominator = 0
    for sequence in sequences:
        for index in range(len(sequence) - 1):
            x, y = sequence[index], sequence[index + 1]
            if x == 0 or y == 0:
                continue
            denominator += 1
            if (x > 0) == (y > 0):
                numerator += 1

    if not denominator:
        return {
            "observed_same_direction_pct": None,
            "numerator": 0,
            "denominator": 0,
            "null_median_pct": None,
            "null_p95_pct": None,
            "beats_null_p95": None,
            "verdict": "no denominator",
        }

    observed = 100.0 * numerator / denominator

    rng = random.Random(seed)
    rates: list[float] = []
    for _ in range(n_trials):
        agree = total = 0
        for sequence in sequences:
            size = len(sequence)
            if size < 2:
                continue
            r = rng.randrange(1, size)
            rotated = sequence[r:] + sequence[:r]
            for index in range(size - 1):
                x, y = sequence[index], rotated[index]
                if x == 0 or y == 0:
                    continue
                total += 1
                if (x > 0) == (y > 0):
                    agree += 1
        if total:
            rates.append(100.0 * agree / total)

    if not rates:
        return {
            "observed_same_direction_pct": round(observed, 1),
            "numerator": numerator,
            "denominator": denominator,
            "null_median_pct": None,
            "null_p95_pct": None,
            "beats_null_p95": None,
            "verdict": "no null trials",
        }

    rates.sort()
    null_median = rates[len(rates) // 2]
    null_p95 = rates[int(0.95 * len(rates))]
    beats = observed > null_p95
    return {
        "observed_same_direction_pct": round(observed, 1),
        "numerator": numerator,
        "denominator": denominator,
        "null_median_pct": round(null_median, 1),
        "null_p95_pct": round(null_p95, 1),
        "beats_null_p95": bool(beats),
        "verdict": (
            "no continuation edge" if not beats
            else "above null p95 -- retest before believing"
        ),
    }
