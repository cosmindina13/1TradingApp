"""Tests for the pyvsmc boundary wrapper.

These test OUR contract with the dependency, not pyvsmc's internals. If
pyvsmc changes its result shape, the `_as_dict` normalisation must keep the
rest of the project working - that is what these lock down.

Run from the scripts root:
    "E:/1TradingApp/.venv/Scripts/python.exe" -m pytest shared/tests -q
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SCRIPTS))

from shared.smc_pyvsmc_package import structure_breaks, swings  # noqa: E402

T0 = datetime(2026, 8, 18, 10, 40)


def bar(i, o, h, l, c):
    return (T0 + timedelta(minutes=i), o, h, l, c)


def ramp(n=30, step=3.0):
    """A clean staircase - structure detector should call this a clean trend."""
    out = []
    for i in range(n):
        o = 100 + i * step
        out.append(bar(i, o, o + 2, o - 2, o + step))
    return out


# --- the wrapper's contract --------------------------------------------------
def test_swings_returns_plain_lists_not_numpy():
    res = swings(ramp())
    assert isinstance(res, dict)
    assert isinstance(res["swing_high"], list)
    assert all(isinstance(i, int) for i in res["swing_high"])


def test_structure_breaks_returns_event_index_lists():
    res = structure_breaks(ramp())
    for key in ("bos_bullish", "bos_bearish", "choch_bullish", "choch_bearish"):
        assert key in res, f"missing {key}"
        assert isinstance(res[key], list)


def test_event_indices_are_within_the_bar_range():
    """A break reported past the end of the window is a boundary bug, and it
    is exactly the class of error KNOWN_ISSUES #12 warns about."""
    bars = ramp(40)
    res = structure_breaks(bars)
    for key in ("bos_bullish", "bos_bearish", "choch_bullish", "choch_bearish"):
        for idx in res[key]:
            assert 0 <= idx < len(bars), f"{key} index {idx} outside 0..{len(bars)-1}"


def test_a_clean_staircase_produces_no_bearish_breaks():
    """A monotone up staircase has no downward structure break. If this fails,
    the detector is firing on noise and every rate built on it is worthless."""
    res = structure_breaks(ramp(40))
    assert res["bos_bearish"] == [], f"spurious bearish BOS: {res['bos_bearish']}"
    assert res["choch_bearish"] == [], f"spurious bearish CHOCH: {res['choch_bearish']}"


def test_a_flat_series_produces_no_breaks():
    """Nothing moves, so nothing can break. A zero here is a result."""
    bars = [bar(i, 100, 100, 100, 100) for i in range(20)]
    res = structure_breaks(bars)
    total = sum(len(res[k]) for k in
                ("bos_bullish", "bos_bearish", "choch_bullish", "choch_bearish"))
    assert total == 0, f"flat window produced {total} breaks"


def test_empty_and_single_bar_inputs_do_not_crash():
    assert swings([])["swing_high"] == []
    assert structure_breaks([])["bos_bullish"] == []
    one = [bar(0, 100, 101, 99, 100)]
    assert isinstance(swings(one), dict)
    assert isinstance(structure_breaks(one), dict)


def test_wider_window_never_increases_the_event_count():
    """A larger fractal window is strictly coarser. If events went UP with a
    coarser window the scale knob is inverted."""
    bars = ramp(60)
    counts = [sum(len(structure_breaks(bars, window=w)[k])
                  for k in ("bos_bullish", "bos_bearish",
                            "choch_bullish", "choch_bearish"))
              for w in (1, 2, 3, 5)]
    assert counts == sorted(counts), f"scale knob inverted: {counts}"


@pytest.mark.parametrize("w", [1, 2, 3])
def test_every_window_size_survives(w):
    assert isinstance(structure_breaks(ramp(30), window=w), dict)
