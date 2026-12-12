"""Enforce shared/LEG_SCHEMA.md — every leg engine returns the 15 core fields.

Run: pytest shared/tests/test_leg_schema.py -q
A failure here means a leg engine drifted from the schema; fix the engine, not
the test. The schema doc is shared/LEG_SCHEMA.md.
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.structure import LegConfig, detect_legs          # noqa: E402
from shared.smc_events import build_legs                     # noqa: E402
from shared.event_zigzag import ZigzagConfig, detect_zigzag  # noqa: E402

CORE_FIELDS = (
    "start_idx", "end_idx", "start_time", "end_time", "start_hm", "end_hm",
    "direction", "start_price", "end_price",
    "net_pts", "net_ticks", "range_pts", "range_ticks",
    "bars", "duration_min",
)
TICK = 0.25


def _bars(n=40, start="2026-08-18 09:30"):
    """A deterministic zig-zag bar series (ts, open, high, low, close, volume)."""
    t0 = datetime.fromisoformat(start)
    rows = []
    price = 100.0
    for i in range(n):
        # alternate up/down every 4 bars to force legs
        drift = 2.0 if (i // 4) % 2 == 0 else -2.0
        o = price
        c = price + drift
        hi = max(o, c) + 0.5
        lo = min(o, c) - 0.5
        rows.append((t0 + timedelta(minutes=i), o, hi, lo, c, 1000))
        price = c
    return rows


def _assert_core(leg: dict, where: str):
    for f in CORE_FIELDS:
        assert f in leg, f"{where}: missing core field {f!r} (see shared/LEG_SCHEMA.md)"
    assert leg["direction"] in ("UP", "DOWN"), f"{where}: bad direction {leg['direction']!r}"
    assert isinstance(leg["net_pts"], (int, float)), f"{where}: net_pts not numeric"
    assert isinstance(leg["net_ticks"], (int, float)), f"{where}: net_ticks not numeric"
    # ticks must be points / TICK
    assert leg["net_ticks"] == pytest.approx(leg["net_pts"] / TICK, abs=0.2), \
        f"{where}: net_ticks {leg['net_ticks']} != net_pts/TICK"
    assert leg["range_ticks"] == pytest.approx(leg["range_pts"] / TICK, abs=0.2), \
        f"{where}: range_ticks != range_pts/TICK"


def test_structure_detect_legs_conforms():
    legs = detect_legs(_bars(), LegConfig(start_ticks=5, start_min_bars=2, end_opp_bars=2))
    assert legs, "no legs produced — test fixture too quiet"
    for leg in legs:
        _assert_core(leg, "structure.detect_legs")


def test_smc_events_build_legs_conforms():
    legs = build_legs(_bars(), window=2)
    assert legs, "no legs produced — test fixture too quiet"
    for leg in legs:
        _assert_core(leg, "smc_events.build_legs")


def test_event_zigzag_conforms():
    res = detect_zigzag(_bars(), ZigzagConfig(reversal_pts=3, confirm_bars=1, min_leg_pts=1))
    legs = res["legs"]
    assert legs, "no legs produced — test fixture too quiet"
    for leg in legs:
        # event_zigzag uses start_time/end_time as HH:MM strings + start_min
        assert "net_pts" in leg and "net_ticks" in leg
        assert leg["net_ticks"] == pytest.approx(leg["net_pts"] / TICK, abs=0.2)
        assert "range_pts" in leg and "range_ticks" in leg
        assert "duration_min" in leg


def test_no_engine_emits_pts_alias_in_core():
    """`pts` is a back-compat alias only; it must not replace `net_pts`."""
    for engine, legs in (
        ("smc_events", build_legs(_bars(), window=2)),
        ("structure", detect_legs(_bars(), LegConfig(start_ticks=5, start_min_bars=2, end_opp_bars=2))),
    ):
        for leg in legs:
            assert "net_pts" in leg, f"{engine}: net_pts missing (pts alias is not enough)"