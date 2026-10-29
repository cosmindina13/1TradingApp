"""Tests for the three-axis grader.

These exist because the grading logic produced two silent wrongnesses that
only reading the render caught:
  * POS saturating at -3 on every block (absolute-price basis);
  * transitions mislabelling equal scores as ACCEL and sign flips as DECEL.

A wrong grade looks exactly like a right one in JSON. These pin the edges.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent.parent   # the prototype dir, not tests/
_spec = importlib.util.spec_from_file_location(
    "scan_grade_scale", _HERE / "scan_grade_scale.py")
sg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sg)


# ---------------------------------------------------------------- DIR
def test_dir_is_zero_for_a_dead_net():
    assert sg.grade_dir(0.0, 20.0) == 0
    assert sg.grade_dir(5.0, 20.0) == 0      # 0.25x, under the first rung


def test_dir_sign_follows_net():
    assert sg.grade_dir(-40.0, 20.0) < 0
    assert sg.grade_dir(40.0, 20.0) > 0


def test_dir_is_symmetric_about_zero():
    """A +30pt move and a -30pt move in the same block must grade equal."""
    for net in (10.0, -10.0, 30.0, -30.0, 50.0, -50.0):
        assert sg.grade_dir(net, 20.0) == -sg.grade_dir(-net, 20.0)


def test_dir_top_rung_is_reachable():
    """The 2.0x rung was measured unreachable; 1.5x must reach +/-3."""
    assert sg.grade_dir(2.0 * 20.0, 20.0) == 3
    assert sg.grade_dir(-2.0 * 20.0, 20.0) == -3


def test_dir_handles_degenerate_median():
    """A zero median must not divide by zero -- it grades 0, not crash."""
    assert sg.grade_dir(50.0, 0.0) == 0
    assert sg.grade_dir(-50.0, 0.0) == 0


# ---------------------------------------------------------------- ACT
def test_act_is_never_negative():
    """ACT is a magnitude: range has no sign."""
    for rng in (-100.0, -1.0, 0.0, 30.0, 100.0):
        assert sg.grade_act(rng, 50.0) >= 0


def test_act_increases_with_range():
    grades = [sg.grade_act(r, 50.0) for r in (10.0, 30.0, 50.0, 90.0, 400.0)]
    assert grades == sorted(grades)


def test_act_top_rung_exists():
    assert sg.grade_act(400.0, 50.0) == 3


def test_act_handles_degenerate_median():
    assert sg.grade_act(50.0, 0.0) == 0


# ---------------------------------------------------------------- POS
def test_pos_is_session_relative_not_absolute():
    """THE SATURATION BUG, pinned.

    The original definition compared against an ABSOLUTE cross-day median
    close, so any day trading far from the sample pinned every block at
    -3. Measured against the session's own open, the same prices grade
    normally -- a +1000pt offset from the session open is a genuine +3.
    """
    day_base, med_rng = 29000.0, 50.0
    assert sg.grade_pos(29000.0, day_base, med_rng) == 0      # at the open
    assert sg.grade_pos(29100.0, day_base, med_rng) == 2      # +2 med-ranges
    assert sg.grade_pos(29500.0, day_base, med_rng) == 3      # +1000pt = +20
    assert sg.grade_pos(28500.0, day_base, med_rng) == -3


def test_pos_keeps_a_slow_block_visible():
    """The slow-section requirement: quiet movement, but displaced.

    A block whose typical range is 48pt that drifts 36pt (0.75 med-ranges)
    must read -1, NOT 0. This is the case that motivated POS: under a
    net-only grade a slow block is indistinguishable from a dead one.
    """
    med_rng = 48.0
    assert sg.grade_pos(0.0, 0.0, med_rng) == 0
    assert sg.grade_pos(-36.0, 0.0, med_rng) == -1      # 0.75 med-ranges
    assert sg.grade_pos(-12.0, 0.0, med_rng) == 0      # 0.25 is under the rung


def test_pos_is_symmetric_about_zero():
    for pts in (10.0, -10.0, 60.0, -60.0, 250.0, -250.0):
        assert sg.grade_pos(pts, 0.0, 50.0) == -sg.grade_pos(-pts, 0.0, 50.0)


def test_pos_handles_degenerate_median():
    assert sg.grade_pos(500.0, 0.0, 0.0) == 0


# --------------------------------------------------------- TRANSITION
@pytest.mark.parametrize("a,b,expected", [
    (3, 3, "UNCHANGED"),
    (-2, -2, "UNCHANGED"),
    (0, 0, "UNCHANGED"),
    (1, 2, "ACCEL"),
    (2, 1, "DECEL"),
    (-1, -3, "ACCEL"),
    (-3, -1, "DECEL"),
    (0, 2, "BUILD"),
    (-1, 0, "DIE"),
    (2, 0, "DIE"),
    (1, -1, "REVERSAL"),
    (-1, 2, "REVERSAL"),      # the exact case the first version got wrong
])
def test_transition_categories(a, b, expected):
    assert sg.transition(a, b) == expected


def test_transition_is_total():
    """Every grade pair must return a category, never None."""
    for a in (-3, -2, -1, 0, 1, 2, 3):
        for b in (-3, -2, -1, 0, 1, 2, 3):
            assert sg.transition(a, b) in {
                "UNCHANGED", "BUILD", "DIE", "REVERSAL", "ACCEL", "DECEL"}


def test_transition_never_returns_none():
    """Guard on the bug where ACCEL/DECEL fell off a missing return."""
    for a in range(-3, 4):
        for b in range(-3, 4):
            assert sg.transition(a, b) is not None


# ------------------------------------------------------- rung integrity
def test_rungs_are_ordered_and_reach_the_top():
    for ladder in (sg.RUNGS, sg.ACT_RUNGS, sg.POS_RUNGS):
        cuts = [c for c, _ in ladder]
        grades = [g for _, g in ladder]
        assert cuts == sorted(cuts), "rung cuts must increase"
        assert grades == sorted(grades), "rung grades must increase"
        assert max(grades) == 3, "every ladder must reach grade 3"


def test_lbl_formatting():
    assert sg.lbl(7 * 60) == "07:00"
    assert sg.lbl(13 * 60) == "13:00"
    assert sg.lbl(9 * 60 + 30) == "09:30"