"""Tests for the minimum-separation pivot rule.

The reference is scipy.signal.find_peaks(series, distance=depth). scipy is NOT
installed here, so these tests pin the BEHAVIOUR we are claiming to match,
not an equality against scipy. If scipy is ever installed, add a parity test
against it - that is the real proof.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "tools"))
from pivot_separation import (  # noqa: E402
    PIVOT_HIGH, PIVOT_LOW, alternating_pivots, legs_from_pivots,
    pivots_by_separation,
)

T0 = datetime(2026, 8, 18, 11, 0)


def bar(i, o, h, l, c):
    return (T0 + timedelta(minutes=i), o, h, l, c)


# --- the separation rule itself ---------------------------------------------
def test_pivots_are_never_closer_than_depth():
    vals = [0, 5, 1, 6, 2, 7, 3, 8]
    out = pivots_by_separation(vals, 3, PIVOT_HIGH)
    for a, b in zip(out, out[1:]):
        assert b["idx"] - a["idx"] >= 3, "separation is the whole point"


def test_depth_one_keeps_every_rising_extreme():
    vals = [0, 1, 2, 3]
    out = pivots_by_separation(vals, 1, PIVOT_HIGH)
    assert [p["idx"] for p in out] == [3], "last bar is the extreme"


def test_flat_plateau_resolves_to_its_midpoint():
    """A plate of equal highs is ONE pivot, not four, and it sits in the
    middle of the plate - not at either edge. Anchoring to an edge would make
    the pivot's timestamp depend on which side the window happened to cut."""
    vals = [0, 5, 5, 5, 5]
    out = pivots_by_separation(vals, 2, PIVOT_HIGH)
    assert len(out) == 1, f"a plateau is one pivot, got {len(out)}"
    assert out[0]["value"] == 5.0
    assert out[0]["idx"] in (2, 3), f"want the plate centre, got {out[0]['idx']}"


def test_depth_must_be_positive():
    with pytest.raises(ValueError):
        pivots_by_separation([1, 2, 3], 0, PIVOT_HIGH)


def test_empty_and_single_inputs():
    assert pivots_by_separation([], 3, PIVOT_HIGH) == []
    assert len(pivots_by_separation([5.0], 3, PIVOT_HIGH)) <= 1


# --- merging highs and lows into a true zig-zag -----------------------------
def test_pivots_strictly_alternate():
    bars = [bar(0, 100, 101, 99, 100), bar(1, 100, 105, 100, 104),
            bar(2, 104, 106, 103, 104), bar(3, 104, 104, 99, 100),
            bar(4, 100, 102, 98, 101), bar(5, 101, 110, 100, 109),
            bar(6, 109, 111, 100, 101)]
    pivots = alternating_pivots(bars, 2)
    kinds = [p["kind"] for p in pivots]
    assert all(a != b for a, b in zip(kinds, kinds[1:])), f"not alternating: {kinds}"


def test_same_direction_neighbours_collapse_to_the_extreme():
    bars = [bar(0, 100, 110, 100, 109), bar(1, 109, 108, 105, 106),
            bar(2, 106, 115, 106, 114), bar(3, 114, 113, 90, 91)]
    pivots = alternating_pivots(bars, 2)
    highs = [p for p in pivots if p["kind"] == PIVOT_HIGH]
    assert max(p["value"] for p in highs) == 115.0


# --- legs: extent measured anchor to anchor, never close to close ------------
def test_leg_size_is_anchor_extreme_not_close_to_close():
    """The PLAN.md 7c regression: a spike that closes where it started has zero
    close displacement but a real excursion. Leg size must be non-zero."""
    bars = [bar(0, 96, 100, 95, 96),        # genuine pivot low at 95
            bar(1, 100, 130, 100, 100),     # spikes to 130, closes at 100
            bar(2, 100, 100, 100, 100)]
    pivots = alternating_pivots(bars, 1)
    legs = legs_from_pivots(bars, pivots)
    assert legs, "expected at least one leg"
    assert all(leg["net_pts"] > 0 for leg in legs), "zero-size legs are the bug"
    assert legs[0]["net_pts"] == 35.0, "measured anchor-low to anchor-high"


def test_a_perfectly_flat_series_has_no_pivots():
    """A series that never turns has no turning points. Reporting one would
    be inventing structure - a flat window is a result, not a leg."""
    bars = [bar(i, 100, 100, 100, 100) for i in range(6)]
    assert alternating_pivots(bars, 2) == []


def test_leg_direction_follows_price_not_time():
    bars = [bar(0, 100, 110, 100, 109), bar(1, 109, 109, 95, 96)]
    pivots = alternating_pivots(bars, 1)
    legs = legs_from_pivots(bars, pivots)
    assert legs[0]["direction"] == "DOWN"


def test_leg_count_is_pivots_minus_one():
    bars = [bar(i, 100 + i, 101 + i, 99 + i, 100 + i) for i in range(12)]
    pivots = alternating_pivots(bars, 2)
    assert len(legs_from_pivots(bars, pivots)) == max(len(pivots) - 1, 0)


def test_deeper_depth_yields_fewer_legs():
    """More separation = coarser structure. This is the scale knob."""
    bars = [bar(0, 100, 100, 100, 100), bar(1, 100, 106, 100, 105),
            bar(2, 105, 105, 101, 102), bar(3, 102, 108, 102, 107),
            bar(4, 107, 107, 96, 97), bar(5, 97, 112, 97, 111),
            bar(6, 111, 111, 98, 99), bar(7, 99, 118, 99, 117),
            bar(8, 117, 117, 92, 93)]
    counts = [len(legs_from_pivots(bars, alternating_pivots(bars, d)))
              for d in (1, 2, 3, 4)]
    assert counts == sorted(counts, reverse=True), f"not monotone: {counts}"
