"""Pivot detection by MINIMUM SEPARATION - the one good idea from
liraeng/ta-zigzag-indicator (github.com/liraeng/ta-zigzag-indicator, MIT).

The upstream package is a 170-line wrapper around
`scipy.signal.find_peaks(series, distance=depth)` with a percent-deviation
filter on top. We take the ONE rule worth taking:

    a pivot is only a pivot if it is at least `depth` bars from the
    previously accepted pivot.

and implement it in numpy. We do NOT use the rest of that package:

  - its deviation filter is a percent of the whole window range, a fixed
    number for the entire window - the opposite of the day-relative
    yardstick this section settled on;
  - it DELETES pivots below that deviation, and this census is built on
    never discarding anything (rule 1);
  - its ROI helper references an undefined `paper_fees` global, so it
    raises NameError on any real input. It has never run end to end.

Why we implement it ourselves rather than depend on scipy: scipy is not
installed in this project, and `numpy` is. The rule is a greedy one-pass
scan, which is shorter than the scipy call it replaces.

PROVISIONAL. `depth` is a parameter with no calibration behind it. Per
PLAN.md, every threshold here is a first estimate, not a finding.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np

B_TIME, B_OPEN, B_HIGH, B_LOW, B_CLOSE = 0, 1, 2, 3, 4

PIVOT_HIGH = "PIVOT_HIGH"
PIVOT_LOW = "PIVOT_LOW"


def _local_extrema(values: Sequence[float], want_high: bool,
                   margin: int) -> list[int]:
    """Indices that are strict local extrema with at least `margin` bars either side.

    DEVIATION FROM SCIPY, deliberate: `scipy.signal.find_peaks` never returns
    the first or last sample, because it assumes the series continues past the
    window. Ours does not - the scan window has hard edges at 10:40 and 12:30,
    and the price entering or leaving the window IS a turning point we need.
    The edges are therefore admitted as one-sided extrema.

    A plateau yields no extrema here; `pivots_by_separation` resolves them.
    """
    n = len(values)
    if n == 0:
        return []
    arr = np.asarray(values, dtype=float)
    out: list[int] = []

    # one-sided edges
    if n == 1:
        return [0]
    if want_high and arr[0] > arr[1]:
        out.append(0)
    elif not want_high and arr[0] < arr[1]:
        out.append(0)
    if want_high and arr[-1] > arr[-2]:
        out.append(n - 1)
    elif not want_high and arr[-1] < arr[-2]:
        out.append(n - 1)

    for i in range(margin, n - margin):
        lo, hi = arr[i - margin], arr[i + margin]
        # Non-strict on BOTH sides so a plateau of equal highs/lows still
        # registers as an extremum; `_plateau_centre` then collapses the
        # whole run to one pivot. Strict comparison here would silently drop
        # every flat top, which is exactly the shape a box makes.
        #
        # A monotone run still cannot fire: a rising series has arr[i] > hi,
        # a falling one has arr[i] < lo.
        if want_high and arr[i] >= lo and arr[i] >= hi:
            out.append(i)
        elif not want_high and arr[i] <= lo and arr[i] <= hi:
            out.append(i)
    return sorted(set(out))


def _thin(indices: Sequence[int], scores: dict[int, float],
          depth: int) -> list[int]:
    """Keep the strongest index in every `depth`-length neighbourhood.

    This is Option 1 and it matches `scipy.signal.find_peaks(v, distance=d)`:
    a peak is KEPT if it is the tallest one within `d` bars of it, and is
    dropped otherwise. Greedy in index order, exactly like SciPy. Returns the
    kept indices in chronological order.
    """
    kept: list[int] = []
    for i in indices:
        if not kept or i - kept[-1] >= depth:
            kept.append(i)          # far enough from the last one - accept
        elif scores[i] > scores[kept[-1]]:
            kept[-1] = i             # closer, but stronger - it replaces it
        # else: closer AND weaker - drop it silently
    return kept


def pivots_by_separation(values: Sequence[float], depth: int,
                         kind: str, margin: int = 1) -> list[dict[str, Any]]:
    """Local extrema, thinned so accepted pivots are >= `depth` bars apart.

    SEMANTICS (Option 1, matching SciPy `distance=depth`): depth is the
    MINIMUM INDEX SEPARATION between accepted pivots. It is NOT "hold the
    extreme for N bars" - an earlier draft conflated the two and could never
    commit a pivot for depth>1.

    Plateaus resolve to the index closest to the middle of the plate, so a
    flat top does not drift to one edge of it.
    """
    if depth < 1:
        raise ValueError(f"depth must be >= 1, got {depth}")
    n = len(values)
    if n == 0:
        return []
    arr = np.asarray(values, dtype=float)
    if n == 0 or np.all(arr == arr[0]):
        # A series that never changes has no turning points. Emitting pivots
        # here would invent structure; a flat window is a RESULT (PLAN.md).
        return []
    want_high = kind == PIVOT_HIGH
    cand = _local_extrema(arr, want_high, margin)
    if not cand:
        return []

    # plateau midpoint: walk the candidate list, extend while equal, take centre
    resolved: list[int] = []
    for k in range(len(cand)):
        grp = [cand[k]]
        while k + 1 < len(cand) and arr[cand[k + 1]] == arr[cand[k]]:
            k += 1
            grp.append(cand[k])
        resolved.append(grp[len(grp) // 2])

    scores = {i: float(arr[i]) for i in resolved}
    kept = _thin(resolved, scores, depth)
    return [{"idx": i, "value": float(arr[i]), "kind": kind} for i in kept]


def alternating_pivots(bars: Sequence[Sequence[Any]], depth: int) -> list[dict[str, Any]]:
    """Highs and lows merged into one chronological, alternating pivot list.

    Same-direction neighbours are collapsed to the more extreme one, which is
    what makes the result a genuine zig-zag: peaks and valleys strictly
    alternate, so consecutive legs always oppose.
    """
    highs = pivots_by_separation([b[B_HIGH] for b in bars], depth, PIVOT_HIGH)
    lows = pivots_by_separation([b[B_LOW] for b in bars], depth, PIVOT_LOW)
    merged = sorted(highs + lows, key=lambda p: p["idx"])

    out: list[dict[str, Any]] = []
    for p in merged:
        if out and out[-1]["kind"] == p["kind"]:
            better = ((p["kind"] == PIVOT_HIGH and p["value"] > out[-1]["value"])
                      or (p["kind"] == PIVOT_LOW and p["value"] < out[-1]["value"]))
            if better:
                out[-1] = p
            continue
        out.append(p)
    return out


def legs_from_pivots(bars: Sequence[Sequence[Any]],
                      pivots: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Consecutive pivot pairs become legs. Anchor-extreme to anchor-extreme.

    Size is measured high-to-low between the two pivots, NOT close-to-close.
    PLAN.md 7c: close-to-close legs came out with a median size of 0.0pt and
    >=25% of legs at zero displacement, because a bar that spikes and closes
    where it started has zero close displacement but a real excursion.
    """
    legs: list[dict[str, Any]] = []
    for a, b in zip(pivots, pivots[1:]):
        direction = "UP" if b["value"] > a["value"] else "DOWN"
        if direction == "UP":
            extent = b["value"] - a["value"]
        else:
            extent = a["value"] - b["value"]
        legs.append({
            "start_idx": a["idx"], "end_idx": b["idx"],
            "start_time": bars[a["idx"]][B_TIME], "end_time": bars[b["idx"]][B_TIME],
            "bars": b["idx"] - a["idx"],
            "direction": direction,
            "net_pts": round(extent, 2),
            "start_price": round(a["value"], 2), "end_price": round(b["value"], 2),
        })
    return legs
