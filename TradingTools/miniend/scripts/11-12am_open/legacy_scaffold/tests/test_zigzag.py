"""Tests for shared/zigzag.py.

Each case is built with an exact expected answer. A passing assertion that was
never deliberately broken proves nothing, so where a test exists to prove a
guard works, the same input is also run with the guard disabled and the two
results are required to differ.
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from shared.zigzag import ZigzagConfig, detect_zigzag  # noqa: E402

BASE = datetime(2026, 8, 12, 11, 0, 0)


def mk(series, start=BASE):
    """Bars from (high, low, close) triples at 1-minute spacing."""
    return [(start + timedelta(minutes=i), c, h, l, c, 1000)
            for i, (h, l, c) in enumerate(series)]


def cfg(**kw):
    base = dict(reversal_pts=5.0, confirm_bars=1, wick_max_frac=0.5, min_leg_pts=1.0)
    base.update(kw)
    return ZigzagConfig(**base)


def test_single_clean_leg_is_detected():
    """A rise, a turn, and a fall is UP then DOWN."""
    bars = mk([(100, 100, 100), (110, 100, 109), (120, 100, 119),
               (120, 100, 120), (100, 100, 101), (100, 100, 100)])
    legs = detect_zigzag(bars, cfg())["legs"]
    dirs = [l["direction"] for l in legs]
    assert dirs[0] == "UP", legs
    assert "DOWN" in dirs, legs
    assert legs[0]["net_pts"] == 20.0, legs[0]


def test_leg_size_is_pivot_extreme_not_close_to_close():
    """Regression for the 0.0pt median leg-size defect.

    The leg runs to 130 but closes at 101, so close-to-close says ~1pt while
    the pivot excursion is a real 30pt. Sizing must follow the pivot.
    """
    bars = mk([(100, 100, 100), (130, 100, 101), (100, 100, 100), (100, 100, 100)])
    legs = detect_zigzag(bars, cfg())["legs"]
    assert legs, "expected the up leg to be detected"
    assert legs[0]["net_pts"] == 30.0, legs[0]
    assert legs[0]["close_net_pts"] < 5.0, legs[0]
    assert all(l["net_pts"] > 0 for l in legs), legs


def test_wick_filter_actually_suppresses_a_spike():
    """The same spike, with and without the wick filter, must differ.

    The spike bar ranges 99-130 but closes at 100.5, i.e. at the bottom of its
    own range. Permissive settings treat it as a turning point; strict
    settings reject it.
    """
    spike = mk([(100, 100, 100), (100, 100, 100), (130, 99, 100.5),
                (100, 100, 100), (100, 100, 100), (100, 100, 100)])
    strict = len(detect_zigzag(spike, cfg(wick_max_frac=0.25))["legs"])
    permissive = len(detect_zigzag(spike, cfg(wick_max_frac=1.0))["legs"])
    assert strict < permissive, (
        f"wick filter is doing nothing: strict={strict} permissive={permissive}")


def test_confirm_bars_actually_delays_an_unconfirmed_reversal():
    """An unconfirmed extreme is not accepted as a pivot on the spot.

    `confirm_bars` DELAYS the confirming pivot rather than deleting it -- a
    rejected extreme re-anchors and the market keeps seeking a real high, so
    the turning point is found later (or never). The test asserts the delay,
    which is the observable effect of the knob.
    """
    bars = mk([(100, 100, 100), (125, 100, 124), (100, 100, 100), (100, 100, 100),
               (100, 100, 100), (100, 100, 100), (100, 100, 100)])
    eager = detect_zigzag(bars, cfg(confirm_bars=0))["pivots"]
    patient = detect_zigzag(bars, cfg(confirm_bars=3))["pivots"]
    eager_low = next(p["time"] for p in eager if p["kind"] == "LOW")
    patient_low = next(p["time"] for p in patient if p["kind"] == "LOW")
    assert patient_low > eager_low, (
        f"confirm_bars inert: eager pivot at {eager_low}, patient at {patient_low}")


def test_flat_series_reports_no_legs_explicitly():
    res = detect_zigzag(mk([(100, 100, 100)] * 30), cfg())
    assert res["legs"] == []
    assert res["summary"]["leg_count"] == 0
    assert res["summary"]["status"] in {"NO_PIVOT_PAIR", "NO_LEGS"}


def test_threshold_ladder_is_monotonic():
    """Lower reversal threshold must not produce fewer legs."""
    bars = mk([(100 + (i % 7) * 3, 100, 100 + (i % 7) * 3) for i in range(60)])
    counts = [detect_zigzag(bars, cfg(reversal_pts=t))["summary"]["leg_count"]
              for t in (4.0, 8.0, 16.0)]
    assert counts[0] >= counts[1] >= counts[2], f"non-monotonic ladder: {counts}"


def test_zones_are_exclusive_and_cover_every_leg():
    bars = mk([(100 + (i % 9) * 4, 100 - (i % 4), 100 + (i % 9) * 4) for i in range(60)])
    c = cfg(reversal_pts=6.0, buckets=(("EARLY", 660, 689), ("LATE", 690, 719)))
    legs = detect_zigzag(bars, c)["legs"]
    assert legs, "need legs to test zones"
    for leg in legs:
        assert leg["zone"] in {"EARLY", "LATE", "OTHER"}
    # exclusivity: a leg is in exactly one zone, so bucket totals sum to the count
    assert sum(1 for leg in legs if leg["zone"] in {"EARLY", "LATE", "OTHER"}) == len(legs)


def test_wave_requires_three_same_direction_legs():
    """Pivot legs always alternate; a same-direction run is a structural bug.

    This test documents the design fact rather than a market behaviour: there
    is no input for which two consecutive pivot legs share a direction, so a
    top-level 'ladder' or 'wave' label is not representable. A ladder is
    sub-structure inside a leg and needs a separate detector.
    """
    bars = mk([(100, 100, 100), (110, 100, 109), (100, 100, 100),
               (130, 100, 129), (100, 100, 100), (160, 100, 159), (100, 100, 100)])
    legs = detect_zigzag(bars, cfg(reversal_pts=4.0))["legs"]
    assert len(legs) >= 4, legs
    for i, leg in enumerate(legs):
        assert leg["alternation"] is True, f"non-alternating legs at {i}: {legs}"
        if i:
            assert leg["direction"] != legs[i - 1]["direction"], legs
    # the direction-based shape vocabulary must NOT be present any more
    for leg in legs:
        assert "shape" not in leg, leg


def test_insufficient_bars_is_explicit():
    res = detect_zigzag([(BASE, 1, 1, 1, 1, 1)], cfg())
    assert res["summary"]["status"] == "INSUFFICIENT_BARS"
    assert res["legs"] == []
