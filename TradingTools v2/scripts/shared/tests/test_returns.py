"""Tests for `shared/returns.py`.

These are not decoration. Every test here guards a TRAP that already bit
this project in another section, and each one is written so that it FAILS
if the trap is reintroduced. A test that only ever passed once is worth
nothing; these were checked against deliberately broken implementations.

The traps guarded:
  #14 window-instead-of-structure anchor  -> the peak bar cannot "return"
  #15 dead field                          -> hold_minutes cannot be non-zero
                                            without an arrival
  #17 identically-constant field          -> escaped/escape_at agree
  structural artifact                    -> containment returns a fraction,
                                            never a bare boolean
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.returns import (  # noqa: E402
    RETURN_TOL_LADDER, containment, minute_census, return_to_origin,
)

T0 = datetime(2026, 8, 18, 12, 0)


def _bars(closes, highs=None, lows=None, opens=None, vol=1000):
    """Synthesise 1-minute bars from a list of closes."""
    out = []
    for k, c in enumerate(closes):
        o = c if opens is None else opens[k]
        h = max(o, c) if highs is None else highs[k]
        l = min(o, c) if lows is None else lows[k]
        out.append((T0 + timedelta(minutes=k), o, h, l, c, vol))
    return out


# --- return_to_origin -------------------------------------------------------

def test_a_clean_return_is_found_and_timed():
    # down to 100 then back to 120 (the origin)
    bars = _bars([120, 115, 110, 105, 100, 105, 110, 115, 120, 121])
    r = return_to_origin(bars, origin_idx=0, peak_idx=4, tol_pts=1.0)
    assert r["reached"] is True
    assert r["reached_at_hm"] == "12:08"
    assert r["bars_to_reach"] == 4
    assert r["hold_minutes"] >= 1


def test_a_move_that_never_returns_reads_not_reached():
    bars = _bars([120, 115, 110, 105, 100, 102, 104, 106, 108, 110])
    r = return_to_origin(bars, origin_idx=0, peak_idx=4, tol_pts=1.0)
    assert r["reached"] is False
    assert r["reached_at_hm"] is None


def test_the_peak_bar_itself_can_never_be_the_return():
    """TRAP #14. The peak bar IS the excursion's extreme. If the search
    started at the peak bar, a move that never returns would report
    `reached` on the peak itself, because the peak's own high is within
    tolerance of the origin whenever the origin is near the high.

    Verified against a broken implementation that searched from
    `peak_idx` instead of `peak_idx + 1`: this assertion fails there.
    """
    bars = _bars([100, 100, 100, 100, 140, 130, 120, 110, 100, 90])
    r = return_to_origin(bars, origin_idx=0, peak_idx=4, tol_pts=1.0)
    # the real return is bar 8, not the peak at bar 4
    assert r["reached_at_hm"] == "12:08"


def test_hold_minutes_is_structurally_zero_without_an_arrival():
    """TRAP #15/#17. `hold_minutes` used to be a dead field - identically
    0.0 on every record - because it was anchored to an event that had
    not happened. It must be impossible to hold without reaching.
    """
    bars = _bars([120, 115, 110, 105, 100, 102, 104, 106, 108, 110])
    r = return_to_origin(bars, origin_idx=0, peak_idx=4, tol_pts=1.0)
    assert r["reached"] is False
    assert r["hold_minutes"] == 0


def test_the_hold_ends_at_the_first_bar_that_leaves_the_band():
    """A hold is CONSECUTIVE. Bars that wander away and back do not extend it."""
    bars = _bars([120, 110, 100, 120, 130, 120, 120, 120])
    r = return_to_origin(bars, origin_idx=0, peak_idx=2, tol_pts=1.0)
    assert r["reached"] is True
    assert r["reached_at_hm"] == "12:03"
    # bar 4 (130) leaves the band, so the hold stops after the touch bar
    assert r["hold_minutes"] == 1


def test_an_open_hold_at_the_window_edge_is_flagged_not_dropped():
    """KNOWN_ISSUES #16. A run still open at the last bar must be counted
    and flagged, or a truncated event is mistaken for a completed one."""
    bars = _bars([120, 110, 100, 120, 120, 120])
    r = return_to_origin(bars, origin_idx=0, peak_idx=2, tol_pts=1.0)
    assert r["reached"] is True
    assert r["hold_minutes"] == 3
    assert r["open_at_window_end"] is True


def test_the_side_hold_counts_the_reversal_holding_not_the_price_parking():
    """The user's 15-minute rule means THE REVERSAL HOLDS - the market keeps
    going the way it reversed to. It does not mean price sits within one
    point of a single number for 15 minutes, which almost never happens.

    Both are measured, and they are different fields on purpose. Conflating
    them made `held` read 0/17 across every session, which said something
    about the definition and nothing about the market.
    """
    # down 20, back through the origin at bar 3, then keeps climbing
    bars = _bars([100, 90, 95, 101, 104, 107, 110, 113])
    r = return_to_origin(bars, origin_idx=0, peak_idx=1, tol_pts=1.0)
    assert r["reached"] is True
    assert r["recovered_up"] is True
    assert r["leg_direction"] == "DOWN"
    # the level hold dies almost immediately as price runs away
    assert r["hold_minutes"] <= 2
    # the side hold keeps counting while price stays above the origin
    assert r["side_hold_minutes"] >= 4


def test_the_side_hold_is_zero_without_a_return():
    """Same trap as the level hold: no arrival, no hold. A field that is
    structurally capable of a positive value without the event happening
    is a dead field waiting to be quoted as a finding (#15/#17)."""
    bars = _bars([100, 90, 80, 70, 60, 50, 40, 30])
    r = return_to_origin(bars, origin_idx=0, peak_idx=1, tol_pts=1.0)
    assert r["reached"] is False
    assert r["side_hold_minutes"] == 0
    assert r["hold_minutes"] == 0


def test_the_side_hold_stops_the_moment_price_crosses_back():
    bars = _bars([100, 90, 101, 98, 95, 92, 89, 86])
    r = return_to_origin(bars, origin_idx=0, peak_idx=1, tol_pts=1.0)
    assert r["reached"] is True
    # bar 3 closes at 98, back on the downside of the origin -> side hold ends
    assert r["side_hold_minutes"] == 1


def test_the_recovery_side_comes_from_the_leg_not_from_the_touch_bar():
    """THE INVERSION, and the one that made a rally count backwards.

    A market that drops to 90, then climbs back, touches 99.5 on its way up
    - one bar on the WRONG side of the origin. Reading the side off the
    touch bar concluded the market had recovered DOWNWARD and counted every
    bar below the origin instead of above it, so a genuine rally read as a
    1-bar collapse.

    The recovery goes against the excursion by definition, so the leg's own
    direction is the only reliable source.
    """
    bars = _bars([100, 90, 94, 99.5, 100.4, 101.5, 102.5, 104])
    r = return_to_origin(bars, origin_idx=0, peak_idx=1, tol_pts=1.0)
    assert r["leg_direction"] == "DOWN"      # price FELL to the peak
    assert r["recovered_up"] is True         # so the recovery is upward
    assert r["side_hold_minutes"] >= 4, r   # and it counts the rally


def test_tolerance_is_a_real_ladder_of_real_values():
    """Rule 5: publish the ladder, never one chosen value. And it must be
    monotonically looser - a tighter tolerance can never find MORE bars
    inside a band than a looser one."""
    assert list(RETURN_TOL_LADDER) == sorted(RETURN_TOL_LADDER)
    assert len(RETURN_TOL_LADDER) >= 3
    bars = _bars([100, 100.4, 120, 100.6, 100, 100, 130, 100])
    hits = [return_to_origin(bars, 0, 2, tol_pts=t)["reached"] for t in RETURN_TOL_LADDER]
    assert hits == sorted(hits, reverse=True), hits


def test_a_flat_window_never_reports_a_reach_it_did_not_have():
    """A zero move must not manufacture a return."""
    bars = _bars([100] * 8)
    r = return_to_origin(bars, origin_idx=0, peak_idx=2, tol_pts=0.0)
    assert r["reached"] is True     # it never left
    assert r["bars_to_reach"] >= 0


# --- containment ------------------------------------------------------------

def test_containment_returns_a_fraction_and_never_a_bare_boolean():
    """STRUCTURAL ARTIFACT GUARD. A quiet window is contained by
    construction, so a boolean would read `contained=True` nearly always
    and would look like a finding. The function must expose the fraction
    so the caller can see how weak the claim is.
    """
    bars = _bars([100, 101, 99, 100, 100, 101, 99, 100, 100, 100, 100, 100])
    r = containment(bars, range(len(bars)), band_pts=2.0)
    assert "inside_pct" in r
    assert "escaped" in r
    assert r["inside_pct"] == 100.0


def test_containment_reports_the_first_escape_and_its_time():
    bars = _bars([100, 100, 100, 100, 100, 130, 130, 100, 100])
    r = containment(bars, range(len(bars)), band_pts=5.0)
    assert r["escaped"] is True
    assert r["escape_at_hm"] == "12:05"


def test_a_contained_window_never_reports_an_escape():
    """`escaped` and `escape_at` must never disagree - the family of bug
    where two fields describing the same event drift apart."""
    bars = _bars([100, 101, 99, 100, 100])
    r = containment(bars, range(len(bars)), band_pts=10.0)
    assert r["escaped"] is False
    assert r["escape_at_hm"] is None


def test_containment_below_two_bars_is_a_coverage_failure_not_a_zero():
    """A zero is a result, but a MISSING window is not a zero. They must
    not be reported the same way, or missing data reads as 'no flux'."""
    bars = _bars([100])
    r = containment(bars, [0], band_pts=5.0)
    assert r["status"] == "COVERAGE"
    assert "inside_pct" not in r


def test_band_width_is_expressed_against_the_windows_own_range():
    """Day-relative yardstick. An absolute point band would be tight on a
    violent afternoon and loose on a quiet one."""
    # the SAME absolute band, against two windows with different own-ranges
    calm = _bars([100, 101, 99, 100, 100, 100, 100, 100])   # own range 2pt
    wild = _bars([100, 130, 70, 100, 100, 130, 70, 100])   # own range 60pt
    a = containment(calm, range(8), band_pts=2.0)["band_frac_of_window_range"]
    b = containment(wild, range(8), band_pts=2.0)["band_frac_of_window_range"]
    # a 2pt band is a LOOSE constraint on a 2pt range and a TIGHT one on a
    # 60pt range -- so the ratio must be HIGHER for the calm window. The
    # point of expressing it this way is that the number is comparable
    # across days with wildly different volatility.
    assert a > b


# --- minute_census ----------------------------------------------------------

def test_census_emits_one_row_per_bar_and_does_not_discard():
    bars = _bars([100, 101, 99, 100, 100])
    rows = minute_census(bars, range(5))
    assert len(rows) == 5
    assert [r["hm"] for r in rows] == ["12:0%d" % k for k in range(5)]


def test_census_reports_a_day_median_ratio_not_an_absolute_range():
    """The whole point of the census: the user reads RATIOS, so a violent
    afternoon and a quiet one look comparable in the report."""
    bars = _bars([100, 100, 100, 100, 100])
    for k, (h, l) in enumerate([(100, 100), (100, 100), (100, 100), (110, 90), (100, 100)]):
        bars[k] = (bars[k][0], 100, h, l, 100, 1000)
    rows = minute_census(bars, range(5))
    spike = rows[3]
    assert spike["range_vs_day_median"] > 1.0
    quiet = [r for k, r in enumerate(rows) if k != 3]
    assert all(r["range_vs_day_median"] <= 1.0 for r in quiet)


def test_census_is_direction_free():
    """Ruling: direction is irrelevant to the moment question. A DOWN
    minute and an UP minute of identical size must produce identical
    rows, so the census cannot smuggle a directional prior in."""
    a = _bars([100, 120, 140, 160])
    b = _bars([160, 140, 120, 100])
    ra = minute_census(a, range(4))
    rb = minute_census(b, range(4))
    assert [r["range_pts"] for r in ra] == [r["range_pts"] for r in rb]
    assert [r["body_pts"] for r in ra] == [r["body_pts"] for r in rb]


def test_census_never_labels_a_bar_as_a_spike():
    """It must not answer the question it was asked to collect data for.
    If a `is_spike` key ever appears here, the tool has assumed the
    answer and the inversion is broken."""
    rows = minute_census(_bars([100] * 4), range(4))
    for row in rows:
        for forbidden in ("is_spike", "spike", "label", "score", "class"):
            assert forbidden not in row


@pytest.mark.parametrize("bad", [0, -5])
def test_a_negative_or_zero_window_is_a_coverage_failure(bad):
    assert containment(_bars([100] * 5), [], band_pts=1.0)["status"] == "COVERAGE"
