"""Tests for E7 consumption, against the LOCKED 2026-09-28 spec.

Every test traces to a user decision in `what_i_noticed.md` "understanding
event #7". If the spec changes, change these - do not let code drift from
the suite.

FIXTURES ARE BUILT FROM CLOCK TIMES, NOT BAR INDICES. An earlier draft
hardcoded indices against a 10:30 T0 and silently produced sessions that ended
before the resolution window began - failures that all looked like detector
bugs. Clock-based construction makes that class of error impossible.

Run: "E:/1TradingApp/.venv/Scripts/python.exe" -m pytest
     E:/1TradingApp/TradingTools/miniend/scripts/shared/tests -q
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.consumption import (  # noqa: E402
    FULL, HELD, NOT_FOUND, PARTIAL,
    count_secondary_attempts, detect_event7, find_wide_event, grade_wipe,
    measure_event_geometry, measure_wipe, section_wipe, window,
)

SESSION_DATE = "2026-08-18"
SCAN_LO = 630                 # 10:30
SEARCH = (640, 720)           # 10:40 - 12:00
PRE = (630, 660)              # 10:30 - 11:00
RES = (720, 765)              # 12:00 - 12:45


def mm(h, m):
    return datetime.fromisoformat(f"{SESSION_DATE} {h:02d}:{m:02d}:00")


def ramp(start_utc, n, price, step):
    """`n` bars from `start_utc`, each `step` apart, opening at `price`."""
    out = []
    for i in range(n):
        c = price + i * step
        out.append((start_utc + timedelta(minutes=i), price,
                    c + 0.25, c - 0.25, c))
    return out


def join(*parts):
    """Concatenate clock-anchored segments: (hh, mm, n, start_price, step)."""
    bars = []
    for h, m, n, price, step in parts:
        bars += ramp(mm(h, m), n, price, step)
    return bars


def standard(ev_h=11, ev_m=7, ev_n=25, ev_step=1.0, res_n=20, res_step=None,
             base=20000.0):
    """Drifting pre-11, a wide event at ev_h:ev_m, then a resolution from 12:00.

    `res_step=None` makes the resolution OPPOSE the event - the only shape that
    can consume it. An earlier draft hardcoded a negative step, so a DOWN
    event kept falling and nothing was ever given back.
    """
    pre_drift = -0.05 if ev_step > 0 else 0.05
    if res_step is None:
        res_step = -abs(ev_step) * 2.0 if ev_step > 0 else abs(ev_step) * 2.0
    pre_n = (ev_h * 60 + ev_m) - SCAN_LO
    pre_end = base + pre_drift * pre_n
    ev_end = pre_end + ev_step * (ev_n - 1)
    return join((10, 30, pre_n, base, pre_drift),
                (ev_h, ev_m, ev_n, pre_end, ev_step),
                (12, 0, res_n, ev_end, res_step))


# --- Q2 (b): the event is FOUND, not assumed to start at 11:00 ---------------
def test_event_is_found_wherever_it_starts():
    """No clock assumption - a run beginning 11:07 must be found there."""
    bars = standard(ev_h=11, ev_m=7, ev_n=25)
    ev = find_wide_event(bars, window(bars, *SEARCH), min_minutes=20)
    assert ev.get("status") != NOT_FOUND, f"no event found: {ev}"
    assert ev["direction"] == "UP", f"wrong direction: {ev}"
    assert ev["minutes"] >= 20, f"too short: {ev}"
    assert ev["start_time"] == mm(11, 7), f"started {ev['start_time']}, want 11:07"


def test_event_found_at_a_later_start_too():
    """11:22 also qualifies - the start is not fixed at 11:00 or 11:07."""
    bars = standard(ev_h=11, ev_m=22, ev_n=25)
    ev = find_wide_event(bars, window(bars, *SEARCH), min_minutes=20)
    assert ev.get("status") != NOT_FOUND, f"no event found: {ev}"
    assert ev["start_time"] == mm(11, 22)


def test_duration_filter_rejects_a_day_of_only_short_moves():
    """Three separate 5-minute moves, none sustained for 20 minutes.

    This is the DURATION filter tested in isolation. Note the trade-off it
    exposes: a flat prefix followed by a 5-bar spike reads as one long run,
    because `find_wide_event` measures first-close to furthest-extreme. That
    is a real limitation of the definition, recorded rather than hidden, and
    it is why a SIZE floor may also be needed.
    """
    bars = (join((10, 30, 15, 20000.0, 0.0))        # flat
            + ramp(mm(10, 45), 5, 20000.0, 2.0)    # 5-bar move, +10
            + ramp(mm(10, 50), 5, 20010.0, -2.0)   # 5-bar give-back
            + ramp(mm(10, 55), 5, 20000.0, 0.0)    # 5-bar flat
            + ramp(mm(11, 0), 5, 20000.0, 1.2)     # 5-bar move, +6
            + ramp(mm(11, 5), 5, 20006.0, -1.2)    # 5-bar give-back
            + ramp(mm(11, 10), 5, 20000.0, 0.0)    # 5-bar flat
            + ramp(mm(11, 15), 5, 20000.0, 0.8)    # 5-bar move, +4
            + ramp(mm(11, 20), 30, 20004.0, 0.0))  # long flat shelf
    ev = find_wide_event(bars, window(bars, *SEARCH), min_minutes=20)
    assert ev.get("status") == NOT_FOUND, f"short moves qualified: {ev}"


def test_a_flat_day_has_no_wide_event():
    """Q2: 'otherwise it can be just a volatile spark'."""
    bars = join((10, 30, 151, 20000.0, 0.0))
    ev = find_wide_event(bars, window(bars, *SEARCH), min_minutes=20)
    assert ev.get("status") == NOT_FOUND, f"a flat day produced an event: {ev}"


def test_a_20_minute_event_qualifies():
    """Q3: 'a 20min event can be considered medium so yes'."""
    bars = standard(ev_h=11, ev_m=7, ev_n=20)
    ev = find_wide_event(bars, window(bars, *SEARCH), min_minutes=20)
    assert ev.get("status") != NOT_FOUND, f"a 20-min event was rejected: {ev}"


def test_down_events_are_found_too():
    """'this can happen in both directions'."""
    bars = standard(ev_h=11, ev_m=7, ev_n=25, ev_step=-1.0)
    ev = find_wide_event(bars, window(bars, *SEARCH), min_minutes=20)
    assert ev.get("status") != NOT_FOUND, f"no event found: {ev}"
    assert ev["direction"] == "DOWN", f"wrong direction: {ev}"


def test_the_largest_excursion_wins():
    """Two separate runs; the bigger excursion must be chosen.

    The segments are separated by a genuine give-back, otherwise they are
    indistinguishable from one long move - which is correct behaviour but
    tests nothing about selection.
    """
    bars = (join((10, 30, 30, 20000.0, -0.05))     # drift into 11:00
            + ramp(mm(11, 0), 20, 19998.5, 1.0)     # +19, qualifies
            + ramp(mm(11, 20), 10, 20017.5, -1.9)   # given back
            + ramp(mm(11, 30), 30, 19998.5, 2.0))   # +58, the bigger one
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    # 58.5: measured from the true launch low to the peak high, wick
    # included (PLAN.md 7c). The correct run is selected - 11:30, not 11:00.
    assert ev["move_pts"] == pytest.approx(58.5), f"picked the wrong run: {ev}"
    assert ev["start_time"] == mm(11, 30), f"wrong run selected: {ev}"
    assert ev["minutes"] >= 20, f"wrong run selected: {ev}"


# --- THE 100% CAP + drift ---------------------------------------------------
def test_wipe_is_capped_and_drift_is_still_recorded():
    """"if 100% is been consumed we can stop the filter" - without the cap a
    continuation runs the number to -600%.

    The fixture falls to full consumption and THEN turns back up, the only
    shape that produces observable post-consumption drift.
    """
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    bars = (join((10, 30, 37, 20000.0, -0.05))       # drift into 11:07
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 12, peak, -2.0)        # -24: exactly 100%
            + ramp(mm(12, 12), 10, peak - 24.0, 1.0))  # then back up
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    w = measure_wipe(bars, ev, window(bars, *RES))
    assert w["wipe_pct"] == 100.0, f"not capped: {w}"
    assert w["capped"] is True
    assert w["post_consumption_drift_pts"] > 0, f"drift not recorded: {w}"


def test_cap_does_not_stop_measurement_before_100():
    bars = standard(ev_n=25, res_n=6)
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    w = measure_wipe(bars, ev, window(bars, *RES))
    assert w["wipe_pct"] < 100.0, f"capped too early: {w}"
    assert w["capped"] is False
    assert w["post_consumption_drift_pct"] == 0.0


def test_consumption_time_is_recorded():
    bars = standard(ev_n=25, res_n=15)
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    w = measure_wipe(bars, ev, window(bars, *RES))
    assert w["consumed_at_time"] is not None, f"never consumed: {w}"
    assert w["consumed_in_frame"] is True


def test_partial_consumption_has_no_consumed_time():
    bars = standard(ev_n=25, res_n=4)
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    w = measure_wipe(bars, ev, window(bars, *RES))
    assert w["consumed_in_frame"] is False, f"consumed too early: {w}"


# --- GRADES: 50% is notable, 100% is success ---------------------------------
@pytest.mark.parametrize("pct,expected", [
    (0.0, HELD), (49.9, HELD),
    (50.0, PARTIAL), (75.0, PARTIAL), (99.9, PARTIAL),
    (100.0, FULL), (250.0, FULL),
])
def test_grade_thresholds(pct, expected):
    assert grade_wipe(pct)["status"] == expected


def test_half_is_already_a_noticeable_drop():
    """"even 50% is a noticeable drop"."""
    r = grade_wipe(50.0)
    assert r["notable"] is True
    assert r["successful"] is False


def test_none_grade_is_not_found():
    assert grade_wipe(None)["graded"] is False


# --- full_section_wipe: a SEPARATE measurement -------------------------------
def test_section_wipe_reaches_the_pre_11_level():
    """Different anchor from the event wipe - the user asked for both."""
    bars = standard(ev_n=25, res_n=25)
    s = section_wipe(bars, window(bars, *PRE), window(bars, *RES), "UP")
    assert s["reached"] is True, f"never returned to the pre-11 low: {s}"


def test_section_wipe_false_when_it_never_returns():
    bars = standard(ev_n=25, res_n=25, res_step=1.0)   # only drifts back up
    s = section_wipe(bars, window(bars, *PRE), window(bars, *RES), "UP")
    assert s["reached"] is False, f"claimed a return that never happened: {s}"


# --- end to end -------------------------------------------------------------
def test_full_session_up_event_fully_consumed():
    bars = standard(ev_n=25, res_n=15)
    r = detect_event7(bars)
    assert r["wide_event"] is True, r
    assert r["status"] == FULL, f"expected FULL, got {r['status']} ({r.get('pct')}%)"
    assert r["successful"] is True


def test_full_session_up_event_held():
    bars = standard(ev_n=25, res_n=5, res_step=1.0)   # keeps going up
    r = detect_event7(bars)
    assert r["status"] == HELD, f"expected HELD, got {r['status']}"
    assert r["successful"] is False


def test_down_event_is_fully_consumed():
    bars = standard(ev_n=25, ev_step=-1.0, res_n=15)
    r = detect_event7(bars)
    assert r["event"]["direction"] == "DOWN", r
    assert r["status"] == FULL, f"expected FULL, got {r['status']}"


def test_no_wide_event_day_is_a_result_not_a_crash():
    bars = join((10, 30, 151, 20000.0, 0.0))
    r = detect_event7(bars)
    assert r["status"] == NOT_FOUND, r
    assert r["wide_event"] is False


def test_no_data():
    assert detect_event7([])["status"] == "NO_DATA"


def test_every_result_publishes_its_denominator():
    bars = standard(ev_n=25, res_n=6)
    r = detect_event7(bars)
    assert r["wipe"]["denominator_pts"] > 0, f"no denominator: {r}"
    assert r["wipe"]["wipe_pct"] is not None, f"no percentage: {r}"
    assert r["event"]["move_pts"] > 0, f"no move size: {r}"


# --- THE ANCHOR FIX (2026-09-28) -------------------------------------------
def test_origin_is_the_local_extreme_not_the_first_bar():
    """Aug-14 read HELD at 34.6% because the event was anchored at 10:42 with
    a quiet stretch absorbed into its size. The origin must be the LOW before
    the peak, not the first bar of the search window."""
    bars = (join((10, 30, 37, 20000.0, 0.0))        # long quiet stretch
            + ramp(mm(11, 7), 25, 20000.0, 1.0))    # then the real move
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    assert ev["start_time"] == mm(11, 7), (
        f"anchored at {ev['start_time']}, expected the move to start at 11:07")


def test_a_short_move_after_a_long_quiet_stretch_is_not_inflated():
    """10 minutes of movement preceded by 30 flat minutes must not read as a
    40-minute 40pt event."""
    bars = (join((10, 40, 27, 20000.0, 0.0))
            + ramp(mm(11, 7), 10, 20000.0, 4.0))
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    assert ev.get("status") == NOT_FOUND, f"inflated: {ev}"


def test_lookback_bounds_how_far_back_the_origin_may_sit():
    """A far earlier low must not be used as the origin."""
    bars = (join((10, 40, 20, 20000.0, 0.0))
            + ramp(mm(11, 0), 30, 19900.0, 3.0))
    wide = find_wide_event(bars, window(bars, *SEARCH), 20, max_lookback=40)
    # a tight lookback may find nothing at all, which is correct - the event
    # simply is not anchored within that window. The invariant is one-sided:
    # widening the lookback can only find the same event or a larger one.
    for lookback in (5, 10, 20, 30, 40):
        ev = find_wide_event(bars, window(bars, *SEARCH), 20,
                             max_lookback=lookback)
        if ev.get("status") != NOT_FOUND:
            assert ev["move_pts"] <= wide["move_pts"], (
                f"lookback={lookback} produced a bigger event than "
                f"lookback=40: {ev}")


# --- SECONDARY ATTEMPTS -----------------------------------------------------
def test_a_single_consumption_has_no_secondary_attempt():
    """Event up, consumed, then quiet: no retry."""
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    bars = (join((10, 30, 37, 20000.0, -0.05))
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 12, peak, -2.0)       # -24: exactly 100%
            + ramp(mm(12, 12), 8, peak - 24.0, 0.0))  # then flat
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    r = count_secondary_attempts(bars, ev, window(bars, *RES))
    assert r["secondary_attempts"] == 0, f"phantom retry: {r}"
    assert r["has_secondary"] is False


def test_a_retry_in_the_same_direction_is_counted():
    """Event up, consumed, then the market pushes UP again: that is a retry."""
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    bars = (join((10, 30, 37, 20000.0, -0.05))
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 10, peak, -2.5)         # consumed by ~12:10
            + ramp(mm(12, 10), 20, peak - 25.0, 1.5))  # pushes back UP, 20 bars
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    r = count_secondary_attempts(bars, ev, window(bars, *RES))
    assert r["secondary_attempts"] == 1, f"missed the retry: {r}"
    assert r["has_secondary"] is True
    assert r["attempts"][0]["pts"] >= 5.0


def test_an_opposite_move_is_not_a_retry():
    """After an UP event is consumed, continued DOWN movement is a reversal,
    not a second attempt at the same direction."""
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    bars = (join((10, 30, 37, 20000.0, -0.05))
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 20, peak, -2.0))   # consumed and keeps falling
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    r = count_secondary_attempts(bars, ev, window(bars, *RES))
    assert r["secondary_attempts"] == 0, f"a reversal was counted as a retry: {r}"


def test_attempt_count_publishes_its_thresholds_and_room_left():
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    bars = (join((10, 30, 37, 20000.0, -0.05))
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 10, peak, -2.5)
            + ramp(mm(12, 10), 20, peak - 25.0, 1.5))
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    r = count_secondary_attempts(bars, ev, window(bars, *RES))
    assert r["min_attempt_pts"] == 5.0
    assert r["min_attempt_minutes"] == 5
    assert r["resolution_bars_left"] > 0, "must report the room it had"


def test_detect_event7_exposes_the_secondary_field():
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    bars = (join((10, 30, 37, 20000.0, -0.05))
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 10, peak, -2.5)
            + ramp(mm(12, 10), 20, peak - 25.0, 1.5))
    r = detect_event7(bars)
    assert "secondary" in r, r
    assert r["secondary"]["secondary_attempts"] == 1, r["secondary"]


# --- EVENT GEOMETRY (initial leg vs everything after it) -------------------
def _geom_fixture():
    """Quiet pre-11, a 25-min UP event, then a resolution that gives it all back."""
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    return (join((10, 30, 37, 20000.0, -0.05))
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 20, peak, -1.2))


def test_geometry_splits_initial_leg_from_what_follows():
    bars = _geom_fixture()
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    g = measure_event_geometry(bars, ev, window(bars, *RES))
    assert g["initial_leg_pts"] == pytest.approx(ev["move_pts"])
    assert g["initial_leg_minutes"] == ev["minutes"]
    assert g["bars_after_peak"] > 0, "the resolution window must contribute"


def test_geometry_reports_extremes_for_the_leg_and_the_whole_window():
    bars = _geom_fixture()
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    g = measure_event_geometry(bars, ev, window(bars, *RES))
    assert g["leg_high"] >= g["peak_price"], "leg high covers the peak"
    assert g["leg_low"] <= g["origin_price"], "leg low covers the origin"
    assert g["window_high"] >= g["leg_high"]
    assert g["window_low"] <= g["leg_low"]


def test_geometry_expresses_post_move_as_a_share_of_the_initial_leg():
    """The comparison metric the user asked for, in percent of the event's own
    size - never in percent of price."""
    bars = _geom_fixture()
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    g = measure_event_geometry(bars, ev, window(bars, *RES))
    assert g["net_after_peak_pct_of_event"] is not None
    assert g["post_range_vs_initial_leg"] > 0
    assert g["initial_leg_pct_of_price"] is not None


def test_a_fully_consumed_event_ends_near_its_origin():
    bars = _geom_fixture()
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    g = measure_event_geometry(bars, ev, window(bars, *RES))
    # gave back the whole leg, so net-after-peak should be strongly negative
    assert g["net_after_peak_pts"] < 0, f"expected a giveback: {g}"


def test_secondary_total_is_published_against_the_initial_leg():
    peak = 20000.0 - 0.05 * 37 + 1.0 * 24
    bars = (join((10, 30, 37, 20000.0, -0.05))
            + ramp(mm(11, 7), 25, 20000.0 - 0.05 * 37, 1.0)
            + ramp(mm(12, 0), 10, peak, -2.5)
            + ramp(mm(12, 10), 20, peak - 25.0, 1.5))
    r = detect_event7(bars)
    assert r["secondary"]["total_pts"] > 0, r["secondary"]
    assert r["secondary"]["total_vs_initial_leg"] > 0
    assert r["geometry"]["initial_leg_pts"] > 0


def test_geometry_survives_a_missing_resolution_window():
    bars = _geom_fixture()
    ev = find_wide_event(bars, window(bars, *SEARCH), 20)
    g = measure_event_geometry(bars, ev, [])
    assert g["bars_after_peak"] == 0
    assert g["net_after_peak_pts"] == 0.0
    assert g["initial_leg_pts"] > 0, "the leg must still be measured"
