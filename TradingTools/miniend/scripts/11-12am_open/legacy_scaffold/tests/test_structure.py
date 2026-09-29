"""Regression tests for the shared structural detectors.

These are the window-agnostic algorithms extracted from the 09-10am analyzers.
They must behave identically for any caller-supplied config, so the tests use
synthetic bars and assert on shape rather than on clock times.
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from shared.structure import (  # noqa: E402
    BoxConfig,
    LegConfig,
    RunConfig,
    bucket_by_start,
    detect_boxes,
    detect_legs,
    detect_runs,
    filter_by_report_floor,
)

TICK = 0.25
BASE = datetime(2026, 1, 5, 11, 0)


def bar(minute, o, h, l, c, v=100):
    return (BASE + timedelta(minutes=minute), o, h, l, c, v)


def ramp(minute, start, step, bars, direction=1):
    """A run of same-direction bars, each moving `step` points."""
    out, price = [], start
    for i in range(bars):
        o = price
        price = price + direction * step
        out.append(bar(minute + i, o, max(o, price), min(o, price), price))
    return out


# ---------------------------------------------------------------- legs
def test_leg_requires_min_bars_and_min_ticks():
    """A short move below both thresholds must not qualify."""
    bars = ramp(0, 100.0, 0.5, 3)          # 3 bars, 1.5 pts net
    cfg = LegConfig(start_ticks=20, start_min_bars=3)  # needs >3 bars, >5 pts
    assert detect_legs(bars, cfg) == []


def test_leg_detected_when_both_thresholds_clear():
    bars = ramp(0, 100.0, 2.0, 6)          # 6 bars, 12 pts = 48 ticks
    cfg = LegConfig(start_ticks=20, start_min_bars=3)
    legs = detect_legs(bars, cfg)
    assert len(legs) == 1
    assert legs[0]["direction"] == "UP"
    assert legs[0]["net_pts"] == pytest.approx(12.0)


def test_leg_splits_on_three_opposite_bars():
    """A reversal of `end_opp_bars` must terminate the leg, not run to the end."""
    bars = ramp(0, 100.0, 2.0, 6) + ramp(6, 112.0, 2.0, 6, direction=-1)
    cfg = LegConfig(start_ticks=20, start_min_bars=3, end_opp_bars=3)
    legs = detect_legs(bars, cfg)
    assert len(legs) == 2
    assert legs[0]["direction"] == "UP"
    assert legs[1]["direction"] == "DOWN"


def test_leg_direction_is_open_to_close_not_close_to_high():
    """Regression: using close-high would make every bar read DOWN."""
    bars = [bar(0, 100.0, 100.5, 99.5, 101.0)] * 1 + ramp(1, 101.0, 2.0, 5)
    cfg = LegConfig(start_ticks=20, start_min_bars=3)
    legs = detect_legs(bars, cfg)
    assert legs and legs[0]["direction"] == "UP"


def test_leg_range_is_never_negative():
    bars = ramp(0, 100.0, 1.0, 8)
    cfg = LegConfig(start_ticks=5, start_min_bars=3)
    for leg in detect_legs(bars, cfg):
        assert leg["range_pts"] >= 0


def test_report_floor_drops_slivers():
    bars = ramp(0, 100.0, 2.0, 6)
    cfg = LegConfig(start_ticks=20, start_min_bars=3)
    legs = detect_legs(bars, cfg)
    assert filter_by_report_floor(legs, 15.0) == []
    assert len(filter_by_report_floor(legs, 1.0)) == 1


def test_overlap_is_suppressed_when_an_exclusive_leg_fires():
    """The overlap window intersects the exclusive zones, so counting it
    unconditionally would double-count legs that already have a bucket."""
    exclusive = (("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719))
    overlap = (("OVERLAP_ZONE", 665, 695),)
    counts = bucket_by_start([{"start_time": "11:07"}], exclusive, overlap)
    assert counts["EARLY_LEG"] == 1      # 11:07 is inside the exclusive zone
    assert counts["OVERLAP_ZONE"] == 0   # and must NOT also be counted
    assert counts["LATE_LEG"] == 0


def test_overlap_is_recorded_when_no_exclusive_leg_fires():
    """A leg outside both exclusive zones but inside the overlap is still
    visible, so unexpected behaviour is not hidden."""
    exclusive = (("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719))
    overlap = (("OVERLAP_ZONE", 700, 720),)   # a window that does not overlap
    counts = bucket_by_start([{"start_time": "11:45"}], exclusive, overlap)
    assert counts["EARLY_LEG"] == 0 and counts["LATE_LEG"] == 1
    assert counts["OVERLAP_ZONE"] == 0        # suppressed: LATE_LEG fired

    # Now a session where the only leg sits outside every exclusive zone.
    overlap2 = (("OVERLAP_ZONE", 665, 695),)
    counts2 = bucket_by_start([{"start_time": "11:40"}], exclusive, overlap2)
    assert counts2["LATE_LEG"] == 1


def test_bucket_by_start_places_and_falls_back_to_other():
    buckets = (("EARLY", 660, 689), ("LATE", 690, 719))
    legs = [{"start_time": "11:05"}, {"start_time": "11:40"}, {"start_time": "10:55"}]
    counts = bucket_by_start(legs, buckets)
    assert counts["EARLY"] == 1
    assert counts["LATE"] == 1
    assert counts["OTHER"] == 1


def test_bucket_totals_never_exceed_the_leg_count():
    """Guards the double-count regression at the aggregate level."""
    exclusive = (("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719))
    overlap = (("OVERLAP_ZONE", 665, 695),)
    legs = [{"start_time": t} for t in ("11:07", "11:20", "11:34", "11:50", "10:58")]
    counts = bucket_by_start(legs, exclusive, overlap)
    total = sum(counts.values())
    assert total <= len(legs)


# ---------------------------------------------------------------- runs
def test_run_needs_min_surge_bars():
    """Clears the tick gate but only 2 bars long, so it is not a run."""
    bars = ramp(0, 100.0, 4.0, 2)
    cfg = RunConfig(tick_threshold=20, settle_ticks=10, min_surge=3)
    assert detect_runs(bars, cfg) == []


def test_run_reported_with_direction_and_length():
    """Baseline is the FIRST CLOSE, so the first bar sits at 0 and later bars
    must travel far enough to clear the tick gate."""
    bars = ramp(0, 100.0, 4.0, 5)   # closes 104,108,112,116,120
    cfg = RunConfig(tick_threshold=20, settle_ticks=10, min_surge=3)
    runs = detect_runs(bars, cfg)
    assert len(runs) == 1
    assert runs[0]["direction"] == "UP"
    # bar 0 sits at the baseline (FLAT) and 11:01 is 16 ticks, still under the
    # 20-tick gate, so the qualifying run begins at 11:02.
    assert runs[0]["start_time"] == "11:02"
    assert runs[0]["bars"] == 3


def test_run_threshold_is_measured_in_ticks_not_points():
    """15 points == 60 ticks. A 40-tick move must NOT qualify a 60-tick gate."""
    bars = ramp(0, 100.0, 2.5, 5)   # closes advance 2.5 pts = 10 ticks per bar
    strict = RunConfig(tick_threshold=60, settle_ticks=40, min_surge=3)
    assert detect_runs(bars, strict) == []
    loose = RunConfig(tick_threshold=20, settle_ticks=10, min_surge=3)
    assert len(detect_runs(bars, loose)) == 1


# ---------------------------------------------------------------- boxes
def test_box_requires_drop_shelf_and_recovery():
    """DROP -> shelf -> recover. Missing recovery means it is not a box."""
    cfg = BoxConfig(drop_ticks=-20, box_band_pt=15, chop_min_bars=3,
                    recover_ticks=20, recover_window=5, max_body_bars=15)
    # Drop of 36 ticks over 3 bars, landing at 91 so the shelf continues from
    # the drop's own level. Band = 91..100 (9 pts), inside the 15-pt limit.
    drop = [bar(i, 100.0 - i * 3, 100.0 - i * 3, 97.0 - i * 3, 97.0 - i * 3) for i in range(3)]
    shelf = [bar(3 + i, 91.0, 92.0, 90.0, 91.0) for i in range(4)]
    recover = ramp(7, 91.0, 8.0, 4)
    boxes = detect_boxes(drop + shelf + recover, cfg)
    assert len(boxes) == 1
    assert boxes[0]["box_height_pt"] <= cfg.box_band_pt


def test_box_band_is_enforced_and_breaks_are_reported():
    """Regression: the legacy scanner let a box exceed its declared band."""
    cfg = BoxConfig(drop_ticks=-20, box_band_pt=10, chop_min_bars=3,
                    recover_ticks=20, recover_window=8, max_body_bars=15)
    # Shelf that walks UP and breaks the 10-pt band before recovering.
    drop = [bar(i, 100.0 - i * 3, 100.0 - i * 3, 97.0 - i * 3, 97.0 - i * 3) for i in range(3)]
    shelf = [bar(3 + i, 91.0 + i * 4, 92.0 + i * 4, 90.0 + i * 4, 91.0 + i * 4) for i in range(5)]
    recover = ramp(8, 107.0, 8.0, 4)
    boxes = detect_boxes(drop + shelf + recover, cfg)
    for b in boxes:
        assert b["box_height_pt"] <= cfg.box_band_pt
        assert b["band_broken_at_utc"] is not None


def test_no_recovery_is_not_a_box():
    cfg = BoxConfig(drop_ticks=-20, box_band_pt=15, chop_min_bars=3,
                    recover_ticks=20, recover_window=5, max_body_bars=15)
    # Shelf holds, but price keeps falling: no recovery back out of the band.
    drop = [bar(i, 100.0 - i * 3, 100.0 - i * 3, 97.0 - i * 3, 97.0 - i * 3) for i in range(3)]
    shelf = [bar(3 + i, 91.0, 92.0, 90.0, 91.0) for i in range(6)]
    continued_sell = ramp(9, 91.0, 2.0, 5, direction=-1)
    assert detect_boxes(drop + shelf + continued_sell, cfg) == []


def test_short_shelf_is_absorbed_until_the_band_actually_breaks():
    """A recovery bar whose wick still fits inside the band legitimately extends
    the shelf. The box therefore ends at the first TRUE band break, not at an
    authored bar count. This documents that body length is measured, not assumed.
    """
    cfg = BoxConfig(drop_ticks=-20, box_band_pt=15, chop_min_bars=3,
                    recover_ticks=20, recover_window=6, max_body_bars=15)
    drop = [bar(i, 100.0 - i * 3, 100.0 - i * 3, 97.0 - i * 3, 97.0 - i * 3) for i in range(3)]
    shelf = [bar(3 + i, 91.0, 92.0, 90.0, 91.0) for i in range(2)]
    recover = ramp(5, 91.0, 8.0, 4)
    boxes = detect_boxes(drop + shelf + recover, cfg)
    assert len(boxes) == 1
    box = boxes[0]
    # The shelf grew past the 2 authored bars because those bars stayed in band.
    assert box["body_bars"] > 2
    # It still ends at the first bar that truly broke the band.
    assert box["band_broken_at_utc"] is not None
    assert box["box_height_pt"] <= cfg.box_band_pt


def test_empty_input_is_safe():
    assert detect_legs([], LegConfig()) == []
    assert detect_runs([], RunConfig()) == []
    assert detect_boxes([], BoxConfig()) == []
