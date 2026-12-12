"""PARITY: one shared builder must reproduce BOTH sections' published numbers.

THE DEFECT THIS PINS
--------------------
`09-10am_open/pipelines/spike_measurements.py` and
`07-09am_open/pipelines/scan_07_09am.py` carried ~330 duplicated lines each
(`_leg_stats` / `scan` / `_consumption_stats` / `cluster`). They now call ONE
`shared.spike_builder.build_spike_events`, parameterised by `lo`, `hi`,
`pre_roll` and `section_range`.

The merge is only safe if the published totals do not move. Two parameters
are load-bearing (see `09-10am_open/docs/SPIKE_DATA_AUDIT.md` Q2):

  * `section_range` - the significance denominator. 09-10am restricts it to
    the section window; 07-09am uses the whole selection including pre-roll.
    Mixing them up moved `BOTH` 308 -> 310.
  * `pre_roll` - the structure-break context start. Forcing it to 0 on
    09-10am gave 112 events instead of 127.

So these literals are FROZEN: a change here is a change to two published
reports, not a refactor. Each section keeps its OWN population loader below
(importing the pipelines would run their `main()` side effects).

    python -m pytest shared/tests/test_spike_builder_parity.py -q
"""
from __future__ import annotations

import sys
from collections import defaultdict
from datetime import time
from pathlib import Path

import duckdb
import pytest

SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))

from shared.population import usable_sessions  # noqa: E402
from shared.spike_builder import build_spike_events  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))

#: 09-10am window: the section, its pre-roll, and its own-range denominator.
LO_0910, HI_0910, PRE_0910 = time(9, 0), time(10, 0), time(8, 0)
#: 07-09am window: two hours, a 06:00 pre-roll, whole-selection denominator.
LO_0709, HI_0709, PRE_0709 = time(7, 0), time(9, 0), time(6, 0)


def _rows():
    """Every NQ 1-minute bar, as (date-string, bar-list) - shared by both loads."""
    con = duckdb.connect(str(DB), read_only=True)
    try:
        rows = con.execute(
            "select cast(bucket as date) d,bucket,open,high,low,close,volume "
            "from bars_1min order by d,bucket").fetchall()
    finally:
        con.close()
    by = defaultdict(list)
    for d, ts, o, h, l, c, v in rows:
        by[str(d)].append((ts, o, h, l, c, v or 0))
    return by


def load_0910():
    """The EXACT body of 09-10am `spike_measurements.load()` (population only).

    Population comes from `shared.population.usable_sessions`, so rollover
    days (no intraday session) are never counted as missing sessions.
    """
    by = _rows()
    con = duckdb.connect(str(DB), read_only=True)
    try:
        days, _prov = usable_sessions(con, 'bars_1min')
    finally:
        con.close()
    assert days, "usable_sessions returned no days"
    # restrict to the usable population; rollover days are not sessions
    usable = set(days)
    return {d: b for d, b in by.items() if d in usable}


def load_0709():
    """The EXACT body of 07-09am `scan_07_09am.load()`.

    A usable session has the full window; rollover days do not.
    """
    by = _rows()
    return {d: b for d, b in by.items()
            if sum(1 for t, *_ in b if LO_0709 <= t.time() < HI_0709) >= 115}


def test_0910am_parity():
    """09-10am must stay 127 events / 110 BOTH / 15 VOL_ONLY / 2 PRICE_ONLY."""
    r = build_spike_events(load_0910(), lo=LO_0910, hi=HI_0910,
                           pre_roll=PRE_0910,
                           section_range=(LO_0910, HI_0910))
    assert r["totals"]["events"] == 127
    assert r["totals"]["BOTH"] == 110
    assert r["totals"]["VOL_ONLY"] == 15
    assert r["totals"]["PRICE_ONLY"] == 2
    assert r["length"] == {"n": 110, "median_move_pts": 34.9,
                           "mean_move_pts": 40.59, "max_move_pts": 147.0}
    assert set(r) == {"events", "totals", "clusters", "consumption", "length"}


def test_0709am_parity():
    """07-09am must stay 355 events / 308 BOTH / 42 VOL_ONLY / 5 PRICE_ONLY."""
    r = build_spike_events(load_0709(), lo=LO_0709, hi=HI_0709,
                           pre_roll=PRE_0709, section_range=None)
    assert r["totals"]["events"] == 355
    assert r["totals"]["BOTH"] == 308
    assert r["totals"]["VOL_ONLY"] == 42
    assert r["totals"]["PRICE_ONLY"] == 5
    assert r["length"] == {"n": 308, "median_move_pts": 38.5,
                           "mean_move_pts": 40.39, "max_move_pts": 108.0}
    assert set(r) == {"events", "totals", "clusters", "consumption", "length"}


@pytest.mark.parametrize("missing", ["lo", "hi", "pre_roll"])
def test_window_args_are_required(missing):
    """A missing window must RAISE, never fall back to another section's clock.

    `shared/event_phase.py` hardcoded 11:00 windows; every caller that reused
    it silently measured 11:00. Here an omitted window is a TypeError.
    """
    kwargs = {"lo": LO_0910, "hi": HI_0910, "pre_roll": PRE_0910}
    del kwargs[missing]
    with pytest.raises(TypeError):
        build_spike_events({}, **kwargs)
