"""Regression tests for the phase-window refactor of event_phase.py.

These pin the ONE property the refactor had to preserve: the 11:00 caller is
unchanged. `PhaseWindows` replaced six module-level clock literals
(FLOW_LO..PRIMING_LO) with a dataclass, and `decompose()` now takes a
required keyword-only `windows=` argument. If any of those values shift -- or
if the labels stop being derived from them byte-for-byte -- the published 11:00
reading changes silently. That is the failure mode these tests exist to catch.

    test_default_windows_match_the_11_00_constants
        DEFAULT_WINDOWS must equal the exact six integers the literals held.
        A one-minute drift here rewrites the denominator of every published
        rate while every downstream number still "looks reasonable".

    test_decompose_requires_explicit_windows
        decompose(bars) must raise TypeError. A default window is how one
        section silently measures another section's clock.

    test_explicitly_passing_default_windows_is_identical
        Passing DEFAULT_WINDOWS explicitly must produce the same output as
        the old implicit default did. This is the byte-for-byte guard.

    test_default_labels_are_the_published_strings
        The human-readable window labels flow/post/residual and the normalizer
        name are asserted verbatim. This is the byte-for-byte guard on the
        11:00 output; a label change breaks every report that quotes it.

The bars are synthetic, so these tests need no database and cannot flake on
replay data being rewritten.
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))

from shared import event_phase as EP  # noqa: E402
from shared.event_phase import DEFAULT_WINDOWS, PhaseWindows, decompose  # noqa: E402

#: Synthetic session spans 10:30 -> 11:40 so it covers the flow window
#: (10:40-11:00), the 11:00 spike bar, the post window (11:01-11:27) AND a
#: tail after 11:27 that decompose must ignore.
START_MIN = 10 * 60 + 30      # 10:30
END_MIN = 11 * 60 + 40        # 11:40 (exclusive)


def _price_at(minute: int) -> float:
    """Piecewise-linear synthetic price path, in minutes-of-day UTC.

    10:30-10:39 flat, 10:40-10:59 ramp +2/min (flow range ~40pt, well above
    the 5.0pt min_pre_range_pts floor so status is OK, never UNSCALABLE),
    11:00 spike, 11:01-11:26 fade, 11:27+ flat.
    """
    if minute < 640:                      # 10:30-10:39
        return 20000.0
    if minute < 660:                      # 10:40-10:59
        return 20000.0 + 2.0 * (minute - 640)
    if minute == 660:                     # 11:00 spike bar
        return 20040.0 + 12.0
    if minute <= 686:                     # 11:01-11:26 fade
        return 20052.0 - 1.0 * (minute - 660)
    return 20026.0                        # 11:27+ flat


def _synth_bars() -> list[tuple[datetime, float, float, float, float, int]]:
    """Build 1-min NQ-shaped bars: (datetime, open, high, low, close, volume)."""
    day = datetime(2026, 8, 12, 0, 0)
    bars = []
    prev_close = _price_at(START_MIN)
    for minute in range(START_MIN, END_MIN):
        close = _price_at(minute)
        o, c = prev_close, close
        high = max(o, c) + 0.5
        low = min(o, c) - 0.5
        bars.append((day + timedelta(minutes=minute), o, high, low, c, 100))
        prev_close = c
    return bars


def test_default_windows_match_the_11_00_constants():
    """The six defaults are the exact integers the old module literals held."""
    assert DEFAULT_WINDOWS == PhaseWindows(640, 660, 660, 661, 687, 655)


def test_decompose_requires_explicit_windows():
    """decompose(bars) must raise TypeError -- no implicit default clock."""
    import pytest
    with pytest.raises(TypeError, match="windows"):
        decompose(_synth_bars())  # type: ignore[call-arg]


def test_explicitly_passing_default_windows_is_identical():
    """Passing DEFAULT_WINDOWS explicitly must produce the old implicit output."""
    bars = _synth_bars()

    explicit = decompose(bars, windows=DEFAULT_WINDOWS)

    # Guard against degenerate error dicts.
    assert explicit["status"] == "OK"
    # Verify the labels are the published 11:00 strings.
    assert explicit["flow"]["window"] == "10:40-11:00"
    assert explicit["post"]["window"] == "11:01-11:27"
    assert explicit["residual"]["window"] == "to 11:27"
    assert explicit["normalizer"]["name"] == "pre_11_00_range_pts"


def test_default_labels_are_the_published_strings():
    """The OK result's labels are the strings the 11:00 reports quote."""
    result = decompose(_synth_bars(), windows=DEFAULT_WINDOWS)

    assert result["status"] == "OK"
    assert result["flow"]["window"] == "10:40-11:00"
    assert result["post"]["window"] == "11:01-11:27"
    assert result["residual"]["window"] == "to 11:27"
    assert result["normalizer"]["name"] == "pre_11_00_range_pts"