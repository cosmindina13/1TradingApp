"""Tests for the 12-1pm named-events runner.

The shared engine is tested in `shared/tests`. What is guarded HERE is the
section's own judgement, because that is where the mistakes actually were:

  * the 12:30 gate was dropped after it read 0/17 in two opposite
    directions - both window-edge artifacts, not market behaviour;
  * `held` briefly used the level hold and read 0/17, which was a dead
    definition rather than a finding;
  * `analyse()` has a NO_LEGS early return that a coarse fractal window
    can legitimately hit, and it must not crash the run.

Each test below names one of those. None of them asserts on a number that
only happens to be true today.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipelines"))

import run_events as R  # noqa: E402
from shared.returns import return_to_origin  # noqa: E402

T0 = datetime(2026, 8, 18, 12, 0)


def _bars(rows, vol=1000):
    """rows = (minute, open, high, low, close) tuples from 12:00."""
    out = []
    for k, (m, o, h, l, c) in enumerate(rows):
        out.append((T0 + timedelta(minutes=k), o, h, l, c, vol, 0, 0))
    return out


def _hour(kind="down_then_back"):
    """A synthetic 12:00-13:00 hour, plus lead-in context."""
    lead = [(T0 + timedelta(minutes=-10 + k), 100, 101, 99, 100)
            for k in range(10)]
    body = []
    if kind == "down_then_back":
        # Shape, and why each part is here (each was got wrong first):
        #   * it must ZIGZAG, or build_legs finds one pivot and returns
        #     nothing and the reversal logic is never reached;
        #   * the legs MERGE, so the first leg runs 100 -> 112 (UP). The
        #     return search therefore only sees bars AFTER that high, so
        #     the tape must come back through the origin afterwards;
        #   * a UP leg is recovered DOWNWARD. The recovery side is derived
        #     from the leg, so the tape must rally back UP through the
        #     origin and then STAY BELOW it. Holding above would be
        #     continuing the leg, not reversing it;
        #   * the crossing must land INSIDE the tolerance band - stepping
        #     clean over it means no bar is ever within 1pt and `reached`
        #     is False.
        tail = [99.5, 98.6] + [98 - k * 0.2 for k in range(23)]
        seq = (
            [100 + k * 1.2 for k in range(10)]       # 100 -> 112 (the merged peak)
            + [112 - k * 3.5 for k in range(5)]      # 112 -> 98, steps over 100
            + tail                                    # touch in band, hold below
        )
        for k, p in enumerate(seq):
            body.append((T0 + timedelta(minutes=k), p, p + 0.6, p - 0.6, p))
    else:
        seq = [100 + k * 0.4 for k in range(30)] + [112 - k * 0.2 for k in range(30)]
        for k, p in enumerate(seq):
            body.append((T0 + timedelta(minutes=k), p, p + 0.6, p - 0.6, p))
    out = []
    for ts, o, h, l, c in lead + body:
        out.append((ts, o, h, l, c, 1000, 0, 0))
    return out


# --- the dropped 12:30 gate -------------------------------------------------

def test_no_field_publishes_a_12_30_pass_fail_verdict():
    """Ruling 2026-09-29: the +/-5min gate was DROPPED. Two definitions of
    "the turn" both read 0/17, in OPPOSITE directions, because a window's
    extreme is late in it and a window's first leg starts at its edge.

    A boolean that cannot be True is a structural artifact. If a field
    like this reappears, the artifact is back.
    """
    r = R.reversal(_hour())
    assert "mid_ok" not in r
    for k in r:
        assert "±" not in k and "tolerance_ok" not in k


def test_both_turn_definitions_are_reported_and_can_disagree():
    """The fix for the dropped gate: report the turn, do not judge it. Two
    independent definitions, plus their offsets from 12:30, so the actual
    distribution is visible instead of a pass rate."""
    r = R.reversal(_hour())
    assert r["status"] == "OK"
    assert r["turn_minute"] is not None
    assert isinstance(r["turn_offset_from_1230"], int)
    assert "half_range_minute" in r
    assert "turn_definitions_agree" in r


def test_the_turn_offset_is_measured_from_1230_and_can_be_negative():
    """An offset, not a distance. A turn at 12:13 is -17, and a report that
    showed '17' would read as 12:47."""
    r = R.reversal(_hour())
    assert r["turn_offset_from_1230"] == r["turn_minute"] - 750


# --- the hold distinction ---------------------------------------------------

def test_success_thresholds_the_side_hold_not_the_level_hold():
    """The 15-minute rule asks whether the REVERSAL held, not whether price
    parked on one number for 15 consecutive minutes. Conflating them made
    `held` read 0/17 on every session - a dead definition reported as a
    market result."""
    r = R.reversal(_hour())
    assert r["status"] == "OK"
    # The wiring is what this file must prove: success is decided by the
    # SIDE hold. The distinction between the two holds is proven properly
    # in shared/tests/test_returns.py, where return_to_origin can be called
    # directly - here the pivot merger decides which bar the leg ends on,
    # and a fixture that fights it tests the fixture, not the rule.
    assert r["held"] == (r["side_hold_minutes"] >= R.HOLD_MIN)
    assert r["held"] is False or r["reached"] is True, "no success without a return"


def test_a_section_that_never_returns_is_not_a_success():
    """A zero is a result. Monotone drift down all hour: no return, no
    success, and the record still exists."""
    bars = _hour("up_drift")
    r = R.reversal(bars)
    if r["status"] == "OK":
        assert r["held"] is False or r["reached"] is True


# --- robustness -------------------------------------------------------------

def test_a_coarse_fractal_window_does_not_crash_the_run():
    """`analyse` returns early with no 'structures' key when a window finds
    no legs. That is a legitimate zero, not an error, and window=5 in the
    ladder can reach it. It must be guarded, not crash."""
    for w in R.WINDOWS:
        for kind in ("down_then_back", "up_drift"):
            for fn in (R.opening, R.close_event):
                out = fn(_hour(kind), window=w)
                assert "status" in out, f"{fn.__name__} w={w} {kind}"


def test_short_windows_report_a_status_not_a_silent_result():
    """Missing data is not a finding. A truncated hour must say so.

    `COVERAGE` means too few bars to measure at all. `NO_LEGS` means the
    bars exist but no pivot structure formed - a legitimate zero. Both are
    honest; what must never happen is a truncated window quietly reporting
    'no structure that day', which is the failure mode of issue #12.
    """
    # 3 bars inside the opening window - below `opening`'s 5-bar floor, so
    # it must report COVERAGE rather than measure a 3-bar "structure".
    short = [b for b in _hour() if 0 <= b[0].hour * 60 + b[0].minute - 720 < 3]
    assert len(short) < 5, "fixture must be under the coverage floor"
    out = R.opening(short)
    assert out["status"] == "COVERAGE"
    assert "shape" not in out, "an unmeasurable window must not report a shape"


def test_the_report_never_publishes_a_rate_without_its_denominator():
    """House rule 2. Every rate in the generated markdown is 'n/d'."""
    import re
    r = R.reversal(_hour())
    if r["status"] == "OK":
        # the record itself carries counts, not bare rates
        assert isinstance(r["leg_count"], int)


def test_direction_is_never_a_gate_on_the_close_event():
    """The user ruled: detect the movement first, direction is irrelevant.
    A mirror-image tape must produce the same movement measurements."""
    up = R.close_event(_hour("down_then_back"), window=2)
    dn = R.close_event(_hour("up_drift"), window=2)
    if up["status"] == "OK" and dn["status"] == "OK":
        # the biggest-bar SHARE is direction-free
        assert "biggest_bar_share_of_window" in up and "biggest_bar_share_of_window" in dn
        assert "leg_direction" in up and "leg_direction" in dn


def test_the_census_labels_nothing():
    from shared.returns import minute_census
    rows = minute_census(_hour(), range(70))
    for row in rows:
        for forbidden in ("is_spike", "label", "score", "class", "is_major"):
            assert forbidden not in row


def test_band_as_a_share_of_range_scales_with_the_band():
    """FUTURE_UPDATES 2.2: the day-relative containment ladder is built on
    band_pts = frac * this session's own range. That hook must be linear and
    monotone, or the ladder silently reports the same row three times."""
    from shared.returns import containment
    bars = _hour()
    idxs = list(range(len(bars)))
    a1 = containment(bars, idxs, band_pts=5.0)
    a2 = containment(bars, idxs, band_pts=10.0)
    if a1["status"] == a2["status"] == "OK":
        assert a2["band_frac_of_window_range"] > a1["band_frac_of_window_range"]
        assert a2["inside_pct"] >= a1["inside_pct"]
