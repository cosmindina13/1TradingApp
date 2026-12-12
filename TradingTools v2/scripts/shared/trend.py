"""Market-trend primitives — clock-free and instrument-agnostic.

`TrendConfig` holds the strength bands; `persistence` and `rollup` report how a
direction label carries hour to hour. Nothing here knows what time it is or
which instrument it is looking at — the caller supplies bars.

WHY BANDS AND NOT A SINGLE NUMBER
----------------------------------
The user described hours as "LOW UP, FLAT, STRONG DOWN". A signed magnitude
needs a flat band around zero and a strength ladder above it. Every boundary is
a parameter, because an absolute point threshold calibrated on NQ at 30,000 does
not transfer to a different instrument. `scale_pct` exists for that: express the
flat band and strength ladder as a PERCENTAGE of a reference move rather than in
points, so the same config works on any instrument.

Hour measurement now lives in shared_features/features.py (interval="1h"); this module keeps TrendConfig plus persistence/rollup.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

TICK = 0.25


@dataclass(frozen=True)
class TrendConfig:
    """Bands for classifying an hour's movement. All in POINTS unless noted."""

    flat_pts: float = 5.0
    low_pts: float = 20.0
    strong_pts: float = 50.0
    # When set, the three bands above are multiplied by this value to give the
    # effective thresholds. Use it to port the config across instruments.
    scale_pts: float = 1.0
    hours: Sequence[int] = ()          # hours to measure; empty = all present
    require_full: bool = True          # 60 bars for 1-min, 240 for 15-sec


def _minute(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def slice_hour(bars: Sequence[Sequence[Any]], hour: int) -> list[Sequence[Any]]:
    lo, hi = hour * 60, (hour + 1) * 60
    return [b for b in bars if lo <= _minute(b[0]) < hi]


def persistence(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """How often does an hour's direction survive into the next hour?

    This is the cross-check the user asked for. A 65% rate means momentum
    carries; 50% means the hours are independent and no trend label carries
    information forward.
    """
    usable = [r for r in rows if r.get("direction") in ("UP", "DOWN")]
    pairs = 0
    same = 0
    for a, b in zip(usable, usable[1:]):
        if b["hour"] != a["hour"] + 1:
            continue                      # do not pair across a data gap
        pairs += 1
        if a["direction"] == b["direction"]:
            same += 1
    return {
        "pairs": pairs,
        "same_direction": same,
        "rate_pct": round(100 * same / pairs, 1) if pairs else None,
        "denominator_note": "consecutive hours only; gaps are skipped, not bridged",
    }


def rollup(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Distribution of hourly strength bands, with counts and denominator."""
    ok = [r for r in rows if r.get("status") == "OK"]
    bands: dict[str, int] = {}
    dirs: dict[str, int] = {}
    for r in ok:
        bands[r["strength"]] = bands.get(r["strength"], 0) + 1
        dirs[r["direction"]] = dirs.get(r["direction"], 0) + 1
    return {
        "hours_measured": len(ok),
        "bands": bands,
        "directions": dirs,
        "band_rates": {k: round(100 * v / len(ok), 1) for k, v in bands.items()} if ok else {},
        "direction_rates": {k: round(100 * v / len(ok), 1) for k, v in dirs.items()} if ok else {},
    }
