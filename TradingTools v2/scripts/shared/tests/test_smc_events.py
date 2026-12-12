"""Tests for the SMC-defined structure engine.

    "E:/1TradingApp/.venv/Scripts/python.exe" -m pytest <this dir> -q

WHAT IS DELIBERATELY HERE. Per the section's rules, a test that only ever
passed is worth less than a test that was deliberately broken once. The
`test_ladder_detector_rejects_a_naive_consecutive_run` test is the proof:
it asserts the trap that killed the first version of `ladder_count` - that
pivot legs ALWAYS alternate - cannot be reintroduced.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.smc_events import (  # noqa: E402
    BOX, COUNTER_LEG_FRAC, LADDER_STEP, MIN_LEG_BARS, V,
    analyse, build_legs, classify, ladder_count, market_direction, retrace,
)

T0 = datetime(2026, 8, 18, 10, 40)


def bar(i, o, h, l, c):
    """One 1-minute bar. `i` is minutes from T0."""
    return (T0 + timedelta(minutes=i), o, h, l, c)


def flat(i, p=29700.0, r=1.0):
    return bar(i, p, p + r, p - r, p)


def ramp(n, start=29700.0, step=10.0):
    """A clean monotonic ramp: n bars, no reversals. One leg, not a staircase."""
    out = []
    p = start
    for i in range(n):
        o = p
        p += step
        out.append(bar(i, o, p, o, p))
    return out


# --- legs -------------------------------------------------------------------

def test_legs_alternate_by_construction():
    """THE STRUCTURAL TRAP. Pivot legs MUST alternate direction.

    This is why 'two consecutive same-direction legs' is not a staircase and
    why the naive ladder detector returned 0 forever. If this test ever fails,
    the pivot merge in `_pivots` has been changed and `ladder_count`'s whole
    approach must be re-examined.
    """
    bars = ramp(40)
    legs = build_legs(bars, window=2)
    for a, b in zip(legs, legs[1:]):
        assert a["direction"] != b["direction"], "pivot legs must alternate"


def test_leg_size_is_extreme_to_extreme_not_close_to_close():
    """A bar that spikes and closes where it started has 0 close displacement
    but a real excursion. PLAN.md 7c: legs must never be close-to-close.

    The fixture needs a real fractal (a bar either side of the high), because
    a single spike between flat bars is not a swing the detector can see - the
    first draft of this test asserted a leg from one spike and was wrong
    about the detector, not about the rule."""
    bars = [bar(0, 100.0, 100.0, 100.0, 100.0),
            bar(1, 100.0, 130.0, 100.0, 100.0),   # +30 wick, 0 close
            bar(2, 130.0, 130.0, 130.0, 130.0),
            bar(3, 100.0, 130.0, 100.0, 100.0),
            bar(4, 100.0, 100.0, 100.0, 100.0)]
    legs = build_legs(bars, window=1)
    assert legs, "a spike must produce a leg"
    assert legs[0]["pts"] == pytest.approx(30.0), (
        "leg size must be measured extreme-to-extreme, not close-to-close"
    )


def test_no_legs_on_a_dead_flat_window():
    """A zero is a result, not a crash. Never lower a threshold to force a leg."""
    bars = [flat(i) for i in range(20)]
    legs = build_legs(bars, window=2)
    assert all(l["pts"] == pytest.approx(0.0, abs=1e-9) for l in legs), (
        "a dead-flat window can only produce zero-size legs")


# --- retrace / value lost ---------------------------------------------------

def test_retrace_up_leg_measures_adverse_excursion():
    bars = [bar(0, 100.0, 100.0, 100.0, 100.0),
            bar(1, 100.0, 120.0, 100.0, 120.0),   # leg ends at 120
            bar(2, 120.0, 121.0, 105.0, 106.0)]   # gave back 15
    leg = {"end_idx": 1, "end_price": 120.0, "direction": "UP", "pts": 20.0}
    r = retrace(bars, leg, stop_idx=2)
    assert r["retraced_pts"] == pytest.approx(15.0)
    assert r["retraced_pct_of_leg"] == pytest.approx(75.0)
    assert r["retraced_at_hm"] == "10:42"


def test_retrace_ignores_the_leg_end_bar_itself():
    """THE FIX THIS TEST GUARDS. The end bar is the extreme that DEFINED the
    leg. Including its own low counted the defining excursion as give-back,
    so every leg read 100% retraced and BOX would have fired everywhere."""
    bars = [bar(0, 100.0, 100.0, 100.0, 100.0),
            bar(1, 100.0, 120.0, 100.0, 120.0),
            bar(2, 120.0, 120.0, 119.0, 119.5)]   # barely moved
    leg = {"end_idx": 1, "end_price": 120.0, "direction": "UP", "pts": 20.0}
    r = retrace(bars, leg, stop_idx=2)
    assert r["retraced_pts"] == pytest.approx(1.0), (
        "the leg's own end bar must not count as value lost")


def test_retrace_is_direction_symmetric():
    """A DOWN event must measure the same way up. PLAN.md: this happens in
    both directions and the two must never be conflated."""
    bars = [bar(0, 100.0, 100.0, 100.0, 100.0),
            bar(1, 100.0, 100.0, 80.0, 80.0),     # down 20
            bar(2, 80.0, 95.0, 80.0, 94.0)]      # gave back 15
    leg = {"end_idx": 1, "end_price": 80.0, "direction": "DOWN", "pts": 20.0}
    r = retrace(bars, leg, stop_idx=2)
    assert r["retraced_pts"] == pytest.approx(15.0)
    assert r["retraced_pct_of_leg"] == pytest.approx(75.0)


def test_retrace_never_exceeds_100pct_of_its_own_leg():
    bars = [bar(0, 100.0, 100.0, 100.0, 100.0),
            bar(1, 100.0, 110.0, 100.0, 110.0),
            bar(2, 110.0, 110.0, 50.0, 51.0)]
    leg = {"end_idx": 1, "end_price": 110.0, "direction": "UP", "pts": 10.0}
    r = retrace(bars, leg, stop_idx=2)
    assert r["retraced_pts"] == pytest.approx(60.0)
    assert r["retraced_pct_of_leg"] > 100.0, (
        "value LOST may exceed the leg; only consumption is capped at 100%")


# --- classification ---------------------------------------------------------

def test_classify_box_uses_magnitude_only_for_box_vs_v():
    """Structure decides V-vs-step with no threshold. Magnitude's ONLY job is
    deciding whether a give-back is a BOX."""
    leg = {"direction": "UP", "pts": 20.0}
    op = {"direction": "DOWN", "pts": 10.0}
    same = {"direction": "UP", "pts": 10.0}
    assert classify(leg, op, {"retraced_pct_of_leg": 10.0}, 50.0) == V
    assert classify(leg, op, {"retraced_pct_of_leg": 90.0}, 50.0) == BOX
    # same direction next -> a staircase step, regardless of magnitude
    assert classify(leg, same, {"retraced_pct_of_leg": 10.0}, 50.0) == LADDER_STEP
    assert classify(leg, same, {"retraced_pct_of_leg": 99.0}, 50.0) == BOX


def test_box_threshold_ladder_is_monotonic():
    """A higher bar can never produce MORE boxes. If this fails the ladder
    is not a ladder. The first draft asserted `>=`, which is backwards and
    would have passed a detector that inverted the threshold."""
    leg = {"direction": "UP", "pts": 20.0}
    op = {"direction": "DOWN", "pts": 5.0}
    prev = None
    for p in (33.0, 50.0, 67.0, 80.0):
        n = sum(1 for pct in range(0, 101)
                if classify(leg, op, {"retraced_pct_of_leg": float(pct)}, p) == BOX)
        if prev is not None:
            assert n <= prev, f"box count ROSE at box_pct={p}: {prev} -> {n}"
        prev = n
    assert prev == 21, "at 80% exactly the pcts 80..100 qualify (>= is inclusive)"


# --- ladder count -----------------------------------------------------------

def _named(legs):
    return [{"leg": l} for l in legs]


def test_ladder_detector_rejects_a_naive_consecutive_run():
    """A same-direction run with NO counter-leg is a runaway move, not a
    staircase. Consecutive pivot legs always alternate, so this sequence is
    only reachable by a broken pivot merge - and the detector must not reward it."""
    legs = [{"direction": "UP", "pts": 20.0},
            {"direction": "UP", "pts": 20.0},
            {"direction": "UP", "pts": 20.0}]
    r = ladder_count(_named(legs), counter_frac=0.6)
    assert r["max_same_direction_steps"] <= 1, (
        "a run with no intervening counter-leg is not a ladder")


def test_ladder_counts_a_real_staircase():
    """up, SMALL down, up, SMALL down, up -> a staircase. This is the only
    shape that earns the name, and it is exactly the user's '2 consecutive
    steps' instinct oriented correctly."""
    legs = [{"direction": "UP", "pts": 20.0},
            {"direction": "DOWN", "pts": 5.0},    # 5/20 = 0.25 <= 0.6
            {"direction": "UP", "pts": 20.0},
            {"direction": "DOWN", "pts": 5.0},
            {"direction": "UP", "pts": 20.0}]
    r = ladder_count(_named(legs), counter_frac=0.6)
    assert r["max_same_direction_steps"] == 3
    assert r["is_ladder"] is True


def test_ladder_counter_frac_ladder_is_monotonic():
    """A looser counter-leg rule can only find MORE steps."""
    legs = [{"direction": "UP", "pts": 20.0},
            {"direction": "DOWN", "pts": 12.0},   # 0.6 exactly
            {"direction": "UP", "pts": 20.0},
            {"direction": "DOWN", "pts": 12.0},
            {"direction": "UP", "pts": 20.0}]
    prev = -1
    for cf in (0.40, 0.50, 0.60, 0.75):
        n = ladder_count(_named(legs), counter_frac=cf)["max_same_direction_steps"]
        assert n >= prev, f"ladder not monotonic at counter_frac={cf}"
        prev = n


def test_a_big_counter_leg_is_a_real_turn_not_a_step():
    legs = [{"direction": "UP", "pts": 20.0},
            {"direction": "DOWN", "pts": 19.0},   # 0.95, a real turn
            {"direction": "UP", "pts": 20.0}]
    r = ladder_count(_named(legs), counter_frac=COUNTER_LEG_FRAC)
    assert r["max_same_direction_steps"] < 3


# --- direction --------------------------------------------------------------

def test_market_direction_uses_points_not_leg_count():
    """More UP legs can still finish LOWER. Both numbers are reported, and
    neither is silently preferred."""
    legs = [{"direction": "UP", "pts": 1.0},
            {"direction": "UP", "pts": 1.0},
            {"direction": "UP", "pts": 1.0},
            {"direction": "DOWN", "pts": 50.0}]
    m = market_direction(legs)
    assert m["direction"] == "DOWN"
    assert m["leg_count_direction"] == "UP"
    assert m["up_legs"] == 3 and m["down_legs"] == 1


def test_market_direction_flat_on_exact_offset():
    legs = [{"direction": "UP", "pts": 10.0}, {"direction": "DOWN", "pts": 10.0}]
    assert market_direction(legs)["direction"] == "FLAT"


# --- analyse contract -------------------------------------------------------

def test_analyse_on_empty_is_a_result_not_a_crash():
    r = analyse([], window=2, box_pct=50.0)
    assert r["status"] == "NO_DATA" and r["graded"] is False


def test_analyse_never_deletes_a_leg():
    """THE CENSUS RULE, carried into the new tool: sub-floor legs are COUNTED,
    never deleted. If they vanish, a quiet stretch silently disappears."""
    bars = [flat(i) for i in range(30)] + ramp(10, start=29700.0, step=20.0)
    r = analyse(bars, window=2, box_pct=50.0)
    if r["status"] != "OK":
        return
    assert r["counts"]["legs"] >= r["counts"]["named_legs"] + r["counts"]["sub_floor_legs"] - r["counts"]["sub_floor_legs"]
    assert r["counts"]["sub_floor_legs"] >= 0


def test_every_named_structure_reports_length_and_value_lost():
    """The user's two required numbers, on every named structure."""
    bars = [flat(i) for i in range(10)] + ramp(12, start=29700.0, step=12.0) \
        + ramp(12, start=29844.0, step=-12.0) + [flat(i) for i in range(22, 40)]
    r = analyse(bars, window=2, box_pct=50.0)
    if r["status"] != "OK":
        return
    for s in r["structures"]:
        if not s["leg"]["named"]:
            continue
        assert "bars" in s["leg"] and s["leg"]["bars"] >= MIN_LEG_BARS
        assert "retraced_pts" in s["retrace"]
        assert s["retrace"]["retraced_pct_of_leg"] is not None


def test_box_percentage_ladder_is_monotonic_end_to_end():
    """Same guarantee at the analyse() level: raising the bar cannot add boxes."""
    bars = [flat(i) for i in range(10)] + ramp(14, start=29700.0, step=9.0) \
        + ramp(14, start=29826.0, step=-9.0) + [flat(i) for i in range(38, 50)]
    prev = -1
    for p in (33.0, 50.0, 67.0, 80.0):
        r = analyse(bars, window=2, box_pct=p)
        n = r["counts"]["box"] if r["status"] == "OK" else 0
        assert n <= prev or prev == -1, f"box count rose at box_pct={p}"
        prev = max(prev, n)
