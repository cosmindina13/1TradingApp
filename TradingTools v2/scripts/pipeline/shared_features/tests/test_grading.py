"""Tests for the three-axis grader (``shared_features.grading``).

Ported from ``30min_map_prototype/tests/test_grade_scale.py`` — every test
kept, import style changed: the module is imported normally from
``shared_features``, never loaded by path.

These exist because the grading logic produced two silent wrongnesses that
only reading the render caught:
  * POS saturating at -3 on every block (absolute-price basis);
  * transitions mislabelling equal scores as ACCEL and sign flips as DECEL.

A wrong grade looks exactly like a right one in JSON. These pin the edges.
Then WP-2 adds the saturation guard and the leave-one-day-out ruler contract.
"""
from __future__ import annotations

from datetime import date

import duckdb
import pytest

from shared_features import features
from shared_features import grading as g
from shared_features import nulls
from shared_features import transitions as t


# ---------------------------------------------------------------- DIR
def test_dir_is_zero_for_a_dead_net():
    assert g.grade_dir(0.0, 20.0) == 0
    assert g.grade_dir(5.0, 20.0) == 0      # 0.25x, under the first rung


def test_dir_sign_follows_net():
    assert g.grade_dir(-40.0, 20.0) < 0
    assert g.grade_dir(40.0, 20.0) > 0


def test_dir_is_symmetric_about_zero():
    """A +30pt move and a -30pt move in the same block must grade equal."""
    for net in (10.0, -10.0, 30.0, -30.0, 50.0, -50.0):
        assert g.grade_dir(net, 20.0) == -g.grade_dir(-net, 20.0)


def test_dir_top_rung_is_reachable():
    """The 2.0x rung was measured unreachable; 1.5x must reach +/-3."""
    assert g.grade_dir(2.0 * 20.0, 20.0) == 3
    assert g.grade_dir(-2.0 * 20.0, 20.0) == -3


def test_dir_handles_degenerate_median():
    """A zero median must not divide by zero -- it grades 0, not crash."""
    assert g.grade_dir(50.0, 0.0) == 0
    assert g.grade_dir(-50.0, 0.0) == 0


# ---------------------------------------------------------------- ACT
def test_act_is_never_negative():
    """ACT is a magnitude: range has no sign."""
    for rng in (-100.0, -1.0, 0.0, 30.0, 100.0):
        assert g.grade_act(rng, 50.0) >= 0


def test_act_increases_with_range():
    grades = [g.grade_act(r, 50.0) for r in (10.0, 30.0, 50.0, 90.0, 400.0)]
    assert grades == sorted(grades)


def test_act_top_rung_exists():
    assert g.grade_act(400.0, 50.0) == 3


def test_act_handles_degenerate_median():
    assert g.grade_act(50.0, 0.0) == 0


# ---------------------------------------------------------------- POS
def test_pos_is_session_relative_not_absolute():
    """THE SATURATION BUG, pinned.

    The original definition compared against an ABSOLUTE cross-day median
    close, so any day trading far from the sample pinned every block at
    -3. Measured against the session's own open, the same prices grade
    normally -- a +1000pt offset from the session open is a genuine +3.
    """
    day_base, med_rng = 29000.0, 50.0
    assert g.grade_pos(29000.0, day_base, med_rng) == 0      # at the open
    assert g.grade_pos(29100.0, day_base, med_rng) == 2      # +2 med-ranges
    assert g.grade_pos(29500.0, day_base, med_rng) == 3      # +1000pt = +20
    assert g.grade_pos(28500.0, day_base, med_rng) == -3


def test_pos_keeps_a_slow_block_visible():
    """The slow-section requirement: quiet movement, but displaced.

    A block whose typical range is 48pt that drifts 36pt (0.75 med-ranges)
    must read -1, NOT 0. This is the case that motivated POS: under a
    net-only grade a slow block is indistinguishable from a dead one.
    """
    med_rng = 48.0
    assert g.grade_pos(0.0, 0.0, med_rng) == 0
    assert g.grade_pos(-36.0, 0.0, med_rng) == -1      # 0.75 med-ranges
    assert g.grade_pos(-12.0, 0.0, med_rng) == 0      # 0.25 is under the rung


def test_pos_is_symmetric_about_zero():
    for pts in (10.0, -10.0, 60.0, -60.0, 250.0, -250.0):
        assert g.grade_pos(pts, 0.0, 50.0) == -g.grade_pos(-pts, 0.0, 50.0)


def test_pos_handles_degenerate_median():
    assert g.grade_pos(500.0, 0.0, 0.0) == 0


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
    assert t.transition(a, b) == expected
    # re-exported for convenience by grading
    assert g.transition(a, b) == expected


def test_transition_is_total():
    """Every grade pair must return a category, never None."""
    for a in (-3, -2, -1, 0, 1, 2, 3):
        for b in (-3, -2, -1, 0, 1, 2, 3):
            assert t.transition(a, b) in {
                "UNCHANGED", "BUILD", "DIE", "REVERSAL", "ACCEL", "DECEL"}


def test_transition_never_returns_none():
    """Guard on the bug where ACCEL/DECEL fell off a missing return."""
    for a in range(-3, 4):
        for b in range(-3, 4):
            assert t.transition(a, b) is not None


# ------------------------------------------------------- rung integrity
def test_rungs_are_ordered_and_reach_the_top():
    for ladder in (g.RUNGS, g.ACT_RUNGS, g.POS_RUNGS):
        cuts = [c for c, _ in ladder]
        grades = [gr for _, gr in ladder]
        assert cuts == sorted(cuts), "rung cuts must increase"
        assert grades == sorted(grades), "rung grades must increase"
        assert max(grades) == 3, "every ladder must reach grade 3"


def test_lbl_formatting():
    assert g.lbl(7 * 60) == "07:00"
    assert g.lbl(13 * 60) == "13:00"
    assert g.lbl(9 * 60 + 30) == "09:30"


# --------------------------------------------------- transition counting
def test_transition_counts_carries_its_denominator():
    result = t.transition_counts([[1, 2, 3], [0, 1]])
    assert result["pairs"] == 3
    assert result["counts"] == {"ACCEL": 2, "BUILD": 1}
    assert sum(result["counts"].values()) == result["pairs"]


def test_transition_note_is_one_corrected_sentence():
    note = t.transition_counts([])["note"]
    assert "p-value" in note
    assert note.count("p-value") == 1
    assert "So no p-value" not in note
    assert not note.endswith("..")


def test_transition_counts_empty_has_no_pairs():
    result = t.transition_counts([])
    assert result["pairs"] == 0
    assert result["counts"] == {}


# ------------------------------------------------------ saturation guard
def _spread(dir_distinct=4, act_distinct=4, pos_distinct=4):
    return {
        "dir": {"min": -3, "max": 3, "distinct": dir_distinct},
        "act": {"min": 0, "max": 3, "distinct": act_distinct},
        "pos": {"min": -3, "max": 3, "distinct": pos_distinct},
    }


def test_saturation_guard_passes_three_or_more_distinct():
    g.assert_axes_not_saturated(_spread(3, 4, 3))


def test_saturation_guard_raises_at_two_distinct():
    with pytest.raises(AssertionError, match="pos"):
        g.assert_axes_not_saturated(_spread(pos_distinct=2))


def test_saturation_guard_raises_at_one_distinct():
    with pytest.raises(AssertionError, match="act"):
        g.assert_axes_not_saturated(_spread(act_distinct=1))


def test_saturation_guard_names_every_saturated_axis():
    with pytest.raises(AssertionError) as excinfo:
        g.assert_axes_not_saturated(_spread(dir_distinct=1, pos_distinct=2))
    message = str(excinfo.value)
    assert "dir" in message and "pos" in message


def test_grade_spread_reads_grade_fields():
    rows = [
        {"dir_grade": 0, "act_grade": 1, "pos_grade": -1},
        {"dir_grade": 3, "act_grade": 3, "pos_grade": 2},
        {"dir_grade": None, "act_grade": 1, "pos_grade": -1},
    ]
    spread = g.grade_spread(rows)
    assert spread["dir"] == {"min": 0, "max": 3, "distinct": 2}
    assert spread["act"] == {"min": 1, "max": 3, "distinct": 2}
    assert spread["pos"]["distinct"] == 2


# ------------------------------------------------- rotate-by-day null
def test_rotate_by_day_null_is_blank_on_empty_population():
    result = nulls.rotate_by_day_null([], n_trials=10)
    assert result["observed_same_direction_pct"] is None
    assert result["null_median_pct"] is None
    assert result["null_p95_pct"] is None
    assert result["denominator"] == 0
    assert result["verdict"] == "no denominator"


def test_rotate_by_day_null_is_blank_on_all_zero_population():
    result = nulls.rotate_by_day_null([[0, 0, 0], [0, 0, 0]], n_trials=10)
    assert result["observed_same_direction_pct"] is None
    assert result["observed_same_direction_pct"] != 0.0
    assert result["denominator"] == 0
    assert result["verdict"] == "no denominator"


def test_rotate_by_day_null_is_deterministic_for_its_seed():
    sequences = [[1, -1, 2, 0, 3], [-2, -1, 1, 2, 3]]
    first = nulls.rotate_by_day_null(sequences, n_trials=50)
    second = nulls.rotate_by_day_null(sequences, n_trials=50)
    assert first == second
    assert first["denominator"] > 0


# ------------------------------------------------- leave-one-day-out ruler
def _row(day: date, window: str, net: float, span: float) -> dict:
    return {
        "session_date": day,
        "window_name": window,
        "net_points": net,
        "range_points": span,
        "close": net,
        "day_open": 0.0,
    }


W = "07:00_07:30"


def test_grade_rows_uses_a_leave_one_day_out_ruler():
    d1, d2, d3 = date(2026, 1, 5), date(2026, 1, 6), date(2026, 1, 7)
    rows = [
        _row(d1, W, 100.0, 40.0),
        _row(d2, W, 20.0, 40.0),
        _row(d3, W, 60.0, 40.0),
    ]
    graded = g.grade_rows(rows, rows)

    # d1 is graded by median(|20|, |60|) = 40, not by the population median 60.
    assert graded[(d1, W)]["net_ratio"] == pytest.approx(2.5)
    assert graded[(d1, W)]["dir_grade"] == g.grade_dir(100.0, 40.0)
    assert graded[(d1, W)]["net_ratio"] != pytest.approx(round(100.0 / 60.0, 3))

    # d2: median(|100|, |60|) = 80.
    assert graded[(d2, W)]["net_ratio"] == pytest.approx(0.25)
    assert graded[(d2, W)]["dir_grade"] == 0

    # d3: median(|100|, |20|) = 60.
    assert graded[(d3, W)]["net_ratio"] == pytest.approx(1.0)
    assert graded[(d3, W)]["dir_grade"] == g.grade_dir(60.0, 60.0)

    for key in graded:
        assert graded[key]["ruler_days"] == 2


def test_grade_rows_ruler_days_follow_the_population():
    d1, d2 = date(2026, 1, 5), date(2026, 1, 6)
    rows = [_row(d1, W, 100.0, 40.0), _row(d2, W, 20.0, 40.0)]
    graded = g.grade_rows(rows[:1], rows)
    entry = graded[(d1, W)]
    assert entry["ruler_days"] == 1
    assert entry["net_ratio"] == pytest.approx(5.0)   # 100 / |20|


def test_ruler_excludes_the_named_session():
    d1, d2, d3 = date(2026, 1, 5), date(2026, 1, 6), date(2026, 1, 7)
    rows = [
        _row(d1, W, 100.0, 40.0),
        _row(d2, W, 20.0, 30.0),
        _row(d3, W, 60.0, 50.0),
    ]
    both = g.population_ruler(rows, [W])
    assert both[W]["med_net"] == pytest.approx(60.0)
    assert both[W]["med_range"] == pytest.approx(40.0)

    without_d1 = g.ruler(rows, [W], d1)
    assert without_d1[W]["med_net"] == pytest.approx(40.0)
    assert without_d1[W]["med_range"] == pytest.approx(40.0)


# ------------------------------------------------------- DB-backed spread
requires_replay_db = pytest.mark.skipif(
    not features.REPLAY_DB_PATH.exists(),
    reason="replaydata.duckdb is not available",
)


@requires_replay_db
def test_population_grades_are_not_saturated():
    conn = duckdb.connect(str(features.REPLAY_DB_PATH), read_only=True)
    try:
        rows = features.build_features(
            conn, "NQ", features.DEFAULT_WINDOWS_30M, "30m", "market_features/2"
        )
        graded = features.build_features(
            conn, "NQ", features.DEFAULT_WINDOWS_30M, "30m", "market_features/2",
            population=rows,
        )
    finally:
        conn.close()

    assert len(graded) == len(features.DEFAULT_WINDOWS_30M) * 17
    assert all(row["dir_grade"] is not None for row in graded)
    spread = g.grade_spread(graded)
    g.assert_axes_not_saturated(spread)
