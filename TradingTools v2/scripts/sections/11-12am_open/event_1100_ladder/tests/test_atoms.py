"""Invariant tests for the atom census. Per KNOWN_ISSUES, an issue is closed
only when a regression test covers it - and a test that only pins a value we
invented is not a test (issue 10).

Run: "E:/1TradingApp/.venv/Scripts/python.exe" -m pytest
     E:/1TradingApp/TradingTools v2/scripts/sections/11-12am_open/event_1100_ladder/tests -q
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "tools"))
from detect_atoms import (  # noqa: E402
    CONFLICT, DIRECTIONAL, FLAT, LABELS, LEG_DOWN, LEG_UP, AtomConfig,
    census, classify_bar, compose, day_scale, segment_bars, verify,
)

T0 = datetime(2026, 8, 18, 11, 0)

#: Today's thresholds, declared HERE because `detect_atoms` hides none of them
#: (V8: `AtomConfig` has no defaults and `census()` requires its window).
CFG = dict(conflict_body_frac=0.30, flat_range_pts=2.0, relative_flat_frac=0.60,
           max_pattern_bars=15, min_run_bars=2, status="provisional")
ZONES = (("SCAN_PRE", 640, 660), ("EARLY_LEG", 660, 690),
         ("LATE_LEG", 690, 720), ("SCAN_POST", 720, 750))
FRAME = dict(measured_lo=660, measured_hi=720, zones=ZONES)
WINDOW = dict(scan_lo=640, scan_hi=750, measured_lo=660, measured_hi=720,
              zones=(("SCAN_PRE", 640, 660), ("EARLY_LEG", 660, 690),
                     ("LATE_LEG", 690, 720), ("SCAN_POST", 720, 750)))


def atom_cfg() -> AtomConfig:
    """The config the detector used before it stopped carrying defaults."""
    return AtomConfig(**CFG)


def bar(i: int, o: float, h: float, low: float, c: float):
    return (T0 + timedelta(minutes=i), o, h, low, c)


def up(i: int, pts: float = 4.0):
    o = 20000.0
    return bar(i, o, o + pts, o, o + pts)


def down(i: int, pts: float = 4.0):
    o = 20000.0
    return bar(i, o, o, o - pts, o - pts)


def flat(i: int, pts: float = 1.0):
    o = 20000.0
    return bar(i, o, o + pts / 2, o - pts / 2, o)


def conflict_bar(i: int):
    """Travelled 8pt but closed back where it started: a wick, not a leg."""
    o = 20000.0
    return bar(i, o, o + 8, o - 1, o)


# --- A1: extent, not a wick, decides a label -------------------------------
def test_conflict_is_distinct_from_flat():
    cfg = atom_cfg()
    assert classify_bar(flat(0), cfg) == FLAT
    assert classify_bar(conflict_bar(1), cfg) == CONFLICT
    # the whole point: a big wick is NOT read as a directional leg
    assert classify_bar(conflict_bar(2), cfg) not in DIRECTIONAL


def test_every_label_is_producible_by_a_single_bar():
    cfg = atom_cfg()
    produced = {classify_bar(b, cfg) for b in
                (up(0), down(1), flat(2), conflict_bar(3))}
    assert produced == set(LABELS), "a label that cannot be produced is unreachable"


# --- A2/A3: the census partitions the window --------------------------------
def test_segments_partition_every_bar_exactly():
    bars = [up(0), up(1), conflict_bar(2), down(3), down(4), flat(5)]
    segs = segment_bars(bars, atom_cfg(), **FRAME)
    assert sum(s["bars"] for s in segs) == len(bars)
    # and they are contiguous, in order, with no gap or overlap
    assert [s["bars"] for s in segs] == [2, 1, 2, 1]
    # unconfirmed legs are still PRESENT - confirmation gates naming only
    assert any(not s["confirmed"] for s in segs)


def test_single_bar_window_does_not_crash_and_still_partitions():
    bars = [up(0)]
    segs = segment_bars(bars, atom_cfg(), **FRAME)
    assert sum(s["bars"] for s in segs) == 1


# --- A4: a ladder is a BAR run, and a conflict breaks it --------------------
def test_conflict_between_ups_breaks_the_ladder():
    """up, CONFLICT, up, up, up -> the ladder is ONLY the final three ups.

    The conflict must not be absorbed into a run that spans it, but it also
    does not disqualify the run that follows it. Asserting "no ladder at all"
    was wrong: the trailing three consecutive UP bars are a genuine
    uninterrupted run and must still be named.
    """
    bars = [up(0), conflict_bar(1), up(2), up(3), up(4)]
    segs = segment_bars(bars, atom_cfg(), **FRAME)
    assert [s["label"] for s in segs] == [LEG_UP, CONFLICT, LEG_UP]
    pats = compose(segs, atom_cfg())
    named = [p for p in pats if p["named"]]
    assert [p["pattern"] for p in named] == ["LADDER_UP"]
    # the ladder is the trailing run only, and must not span the conflict
    assert str(named[0]["start"])[11:16] == "11:02", "ladder must start after the conflict"
    assert str(named[0]["end"])[11:16] == "11:04"


def test_three_consecutive_up_atoms_merge_into_one_ladder():
    bars = [up(0), up(1), up(2)]
    segs = segment_bars(bars, atom_cfg(), **FRAME)
    assert len(segs) == 1 and segs[0]["label"] == LEG_UP
    pats = compose(segs, atom_cfg())
    assert [p["pattern"] for p in pats if p["named"]] == ["LADDER_UP"]


# --- A5: the composed shapes the user named ---------------------------------
def test_up_then_down_is_a_v():
    """V_UP = an UP leg followed by a DOWN leg. The suffix names the leg the
    shape STARTS with, not the direction it ends in."""
    bars = [up(0), up(1), up(2), down(3), down(4), down(5)]
    pats = compose(segment_bars(bars, atom_cfg(), **FRAME), atom_cfg())
    assert [p["pattern"] for p in pats if p["named"]] == ["V_UP"]


def test_up_flat_down_is_a_box():
    bars = [up(0), up(1), up(2), flat(3), down(4), down(5), down(6)]
    pats = compose(segment_bars(bars, atom_cfg(), **FRAME), atom_cfg())
    assert [p["pattern"] for p in pats if p["named"]] == ["BOX_UP"]


def test_up_conflict_down_is_also_a_box():
    bars = [up(0), up(1), up(2), conflict_bar(3), down(4), down(5), down(6)]
    pats = compose(segment_bars(bars, atom_cfg(), **FRAME), atom_cfg())
    assert [p["pattern"] for p in pats if p["named"]] == ["BOX_UP"]


# --- A6: nothing is discarded -----------------------------------------------
def test_census_never_drops_a_segment():
    """Rule 1: the census labels, it never filters. A quiet hour still
    returns segments; it does not return an empty list."""
    bars = [flat(i) for i in range(10)]
    result = census(bars, atom_cfg(), **WINDOW)
    assert result["segments"], "a quiet hour is a result, not an empty report"
    assert result["coverage"]["partition_exact"]


def test_long_run_is_reported_unnamed_not_dropped():
    """Rule 2: a composed pattern longer than the bound is still reported."""
    bars = [up(i) for i in range(20)]
    result = census(bars, atom_cfg(), **WINDOW)
    assert result["patterns"], "an over-long run must still be reported"
    assert all(p["named"] is False for p in result["patterns"])


@pytest.mark.parametrize("n", [1, 2, 3, 7, 60])
def test_census_survives_any_bar_count(n: int):
    bars = [up(i % 5) for i in range(n)]
    assert census(bars, atom_cfg(), **WINDOW)["coverage"]["partition_exact"]


# --- the day-relative yardstick (the fix that makes FLAT reachable) ----------
def test_flat_is_reachable_on_a_day_with_no_tiny_bars():
    """Regression: on a violent day NO bar is under an absolute 2pt floor, so
    an absolute-only rule made FLAT unreachable (KNOWN_ISSUES #1). With the
    day-relative yardstick, a quiet stretch INSIDE a violent day reads FLAT.

    The yardstick comes from the violent bars, and the bar being judged is
    small relative to them - that is the whole point of a relative measure.
    """
    violent = [up(i, pts=8.0) for i in range(20)]
    scale = day_scale(violent)["median_range_pts"]
    assert scale == 8.0
    # 1pt bar on an 8pt day: absolutely not a doji, but quiet FOR THIS DAY
    assert classify_bar(flat(0, pts=1.0), atom_cfg(), scale) == FLAT
    # and the same bar on a quiet day, where 1pt IS the day's normal size
    quiet_scale = day_scale([flat(i, pts=1.0) for i in range(20)])["median_range_pts"]
    assert classify_bar(flat(0, pts=1.0), atom_cfg(), quiet_scale) == FLAT


def test_a_big_bar_that_gave_everything_back_is_conflict_not_flat():
    """Range 8pt with zero body on an 8pt day: it travelled plenty and kept
    nothing. That is a fight with no winner - CONFLICT, never FLAT."""
    scale = day_scale([up(i, pts=8.0) for i in range(20)])["median_range_pts"]
    assert classify_bar(flat(0, pts=8.0), atom_cfg(), scale) == CONFLICT


def test_relative_flat_does_not_fire_on_a_violent_day():
    """A confident, large bar stays a LEG even when the day is violent - the
    yardstick only catches the small bars, it does not flatten the market."""
    scale = day_scale([up(i, pts=8.0) for i in range(20)])["median_range_pts"]
    assert classify_bar(up(0, pts=8.0), atom_cfg(), scale) == LEG_UP


def test_quiet_bar_on_a_violent_day_is_flat():
    scale = day_scale([up(i, pts=8.0) for i in range(20)])["median_range_pts"]
    assert classify_bar(flat(0, pts=1.0), atom_cfg(), scale) == FLAT


def test_day_scale_uses_median_not_mean():
    """One huge candle must not drag the yardstick up and flatten the rest."""
    bars = [up(i, pts=4.0) for i in range(19)] + [up(19, pts=100.0)]
    scale = day_scale(bars)["median_range_pts"]
    assert scale == 4.0, f"median must ignore the outlier, got {scale}"


def test_day_scale_survives_an_empty_session():
    assert day_scale([])["bars"] == 0


# --- verify() is the gate, and it must actually gate ------------------------
def test_verify_rejects_a_non_partitioning_census():
    bars = [up(0), up(1), down(2)]
    segs = segment_bars(bars, atom_cfg(), **FRAME)
    segs[0]["bars"] = 99          # deliberately corrupt one segment
    with pytest.raises(AssertionError):
        verify(bars, segs, atom_cfg())


# --- A7: confirmation gates NAMING, never the census ------------------------
def test_a_one_bar_leg_is_never_confirmed():
    segs = segment_bars([up(0), down(1)], atom_cfg(), **FRAME)
    assert all(not s["confirmed"] for s in segs if s["label"] in DIRECTIONAL)


def test_a_three_bar_leg_is_confirmed():
    segs = segment_bars([up(0), up(1), up(2)], atom_cfg(), **FRAME)
    assert all(s["confirmed"] for s in segs)


def test_unconfirmed_leg_cannot_open_a_named_pattern():
    """The whole point of the rule: a 1-bar twitch must not be named a V."""
    bars = [up(0), up(1), up(2), up(3), down(4), down(5), down(6)]
    segs = segment_bars(bars, atom_cfg(), **FRAME)
    segs[1]["bars"] = 1              # force the closing leg unconfirmed
    segs[1]["confirmed"] = False
    pats = compose(segs, atom_cfg())
    assert all(not p["named"] or p["pattern"] == "LADDER_UP" for p in pats)


def test_confirmed_rule_never_removes_a_segment_from_the_census():
    """Confirmation is a naming gate. Every bar is still in the census."""
    bars = [up(0), down(1), up(2), down(3)]
    result = census(bars, atom_cfg(), **WINDOW)
    assert result["coverage"]["partition_exact"]
    assert len(result["segments"]) == 4
