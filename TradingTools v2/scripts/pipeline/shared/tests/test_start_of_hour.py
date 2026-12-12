"""Regression tests for the start-of-hour core.

These pin INVARIANTS discovered while verifying parity against the legacy
London tool. They are not fixture-shaped snapshots: each one encodes a rule
that was violated at least once in this project's history.

    test_up_peak_parity_is_exact
        The core and event_london_opening.py agreed on the peak of every UP
        session with a gap of exactly 0.0 pts. If a future edit to
        start_of_hour.py or zigzag.py changes event LOCATION, this fires.

    test_down_event_uses_a_low_not_a_high
        find_peak_after() maximises `high` and therefore returns the FIRST
        post-anchor bar on a down-open day -- a degenerate answer. The core
        must never do that: a DOWN event's peak_price is a low.

    test_no_clock_literal_in_the_core
        event_phase.py hardcodes EVENT_MIN = 660 and cannot be deployed to
        another section. This pins that the core stays clock-free.

    test_ladder_rungs_all_differ
        The tolerance ladder is the load-bearing result; a ladder whose rungs
        are all identical has collapsed to a single boolean.
"""
from __future__ import annotations

import re
import sys
from datetime import datetime, time
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))

import duckdb

from shared.anchors import ANCHORS, TOLERANCE_LADDER, anchor_for
from shared import start_of_hour as SOH
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
UP_DATE = "2026-08-17"       # exact UP parity session
DOWN_DATE = "2026-08-21"     # DOWN event session


def _fetch(day, lo, hi):
    con = duckdb.connect(DB, read_only=True)
    try:
        return con.execute(
            "select bucket, open, high, low, close, volume from bars_1min "
            "where instrument='NQ' and cast(bucket as date)=? "
            "and cast(bucket as time)>=? and cast(bucket as time)<? "
            "order by bucket", [day, lo, hi]).fetchall()
    finally:
        con.close()


@pytest.fixture(scope="module")
def up_event():
    bars = _fetch(UP_DATE, time(8, 0), time(10, 0))
    return bars, SOH.measure(bars, anchor_for("09:00"))


@pytest.fixture(scope="module")
def down_event():
    bars = _fetch(DOWN_DATE, time(8, 0), time(10, 0))
    return bars, SOH.measure(bars, anchor_for("09:00"))


def test_up_peak_parity_is_exact(up_event):
    """The UP peak must equal the highest high at/after the anchor exactly."""
    bars, res = up_event
    assert res["status"] == SOH.ST_COMPLETE, res
    ev = res["event"]
    assert ev["direction"] == "UP"
    post = [b for b in bars
            if (b[0].hour, b[0].minute) >= (9, 0) and b[0].time() < time(9, 15)]
    best_high = max(b[2] for b in post)
    assert ev["peak_price"] == pytest.approx(best_high, abs=1e-9), (
        "UP peak drifted from the legacy anchor -- an event-location change")


def test_down_event_uses_a_low_not_a_high(down_event):
    """A DOWN event's peak must be a LOW, and must NOT be the first bar."""
    bars, res = down_event
    assert res["status"] == SOH.ST_COMPLETE, res
    ev = res["event"]
    assert ev["direction"] == "DOWN"
    # the core's peak for a down run is the extreme LOW
    run = bars[ev["start_idx"]: ev["end_idx"] + 1]
    assert ev["peak_price"] == pytest.approx(min(b[3] for b in run), abs=1e-9)
    # and it is emphatically not the degenerate "first post-anchor bar"
    assert str(ev["peak_time"])[-8:-3] != "09:00", (
        "DOWN event collapsed to the first post-anchor bar -- this is the "
        "exact defect find_peak_after() has; do not reintroduce it")


def test_no_clock_literal_in_the_core():
    """No hardcoded hour-of-day may appear in the shared core.

    The first version of this test used a regex that only matched a digits
    group at END OF LINE, so it silently passed even with `EVENT_MIN = 660`
    injected. Verified failing before being trusted.
    """
    src = (SCRIPTS / "shared" / "start_of_hour.py").read_text(encoding="utf-8")
    body = "\n".join(
        line for line in src.splitlines()
        if not line.strip().startswith("#"))
    # any minutes-of-day assignment: NAME = <int>  (module or function level)
    m = re.findall(r"^\s*[A-Z_][A-Z0-9_]*\s*=\s*(\d{3,4})\b", body, re.M)
    assert not m, (
        f"the core hardcodes a minutes-of-day literal {m}; the anchor must "
        "be passed in via StartOfHourConfig")


def test_ladder_rungs_are_distinct():
    assert len(set(TOLERANCE_LADDER)) == len(TOLERANCE_LADDER)
    assert TOLERANCE_LADDER[0] == 0, "ladder must include the un-widened rung"


def test_anchor_lookup_raises_on_unknown():
    with pytest.raises(KeyError):
        anchor_for("13:37")


def test_anchor_windows_are_half_open_and_ordered():
    for hhmm, cfg in ANCHORS.items():
        assert cfg.pre_lo < cfg.pre_hi, hhmm
        assert cfg.search_hi > cfg.search_lo, hhmm
        assert cfg.resolution_hi > cfg.search_hi, hhmm
