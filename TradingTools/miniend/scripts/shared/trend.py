"""Hourly market-trend measurement — clock-free and instrument-agnostic.

This is the reusable primitive the section needs for cross-window correlation:
given bars for any instrument, describe each hour's movement as a direction and
a magnitude band, then report how direction persists hour to hour.

Nothing here knows what time it is or which instrument it is looking at. The
caller supplies bars. That is deliberate: the user wants this usable in other
sections and on other instruments, so it cannot carry an 11-12am assumption.

Bar row contract: `(bucket, open, high, low, close, volume)`.

WHY BANDS AND NOT A SINGLE NUMBER
----------------------------------
The user described hours as "LOW UP, FLAT, STRONG DOWN". A signed magnitude
needs a flat band around zero and a strength ladder above it. Every boundary is
a parameter, because an absolute point threshold calibrated on NQ at 30,000 does
not transfer to a different instrument. `scale_pct` exists for that: express the
flat band and strength ladder as a PERCENTAGE of a reference move rather than in
points, so the same config works on any instrument.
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


def hour_move(bars: Sequence[Sequence[Any]], hour: int) -> dict[str, Any]:
    """Net close-to-close displacement across one hour, plus range and path.

    The baseline is the last bar BEFORE the hour, so the first bar's own body is
    not double-counted. Without that baseline bar the measure reads the hour as
    flat whenever it opens at its own open.
    """
    cur = slice_hour(bars, hour)
    prev = slice_hour(bars, hour - 1)
    if not cur or not prev:
        return {"hour": hour, "status": "NO_BARS", "net_pts": None,
                "direction": None, "range_pts": None, "path_pts": None,
                "bars": len(cur)}
    net = cur[-1][4] - prev[-1][4]
    rng = max(b[2] for b in cur) - min(b[3] for b in cur)
    path = sum(b[2] - b[3] for b in cur)
    return {
        "hour": hour,
        "status": "OK",
        "net_pts": round(net, 2),
        "net_ticks": round(net / TICK, 1),
        "abs_pts": round(abs(net), 2),
        "direction": "UP" if net > 0 else "DOWN" if net < 0 else "FLAT",
        "range_pts": round(rng, 2),
        "path_pts": round(path, 2),
        "efficiency": round(abs(net) / rng, 3) if rng > 0 else None,
        "open_pts": round(cur[0][1], 2),
        "close_pts": round(cur[-1][4], 2),
        "bars": len(cur),
    }


def classify_trend(mv: dict[str, Any], cfg: TrendConfig = TrendConfig()) -> dict[str, Any]:
    """Attach a strength band to an hour's move. FLAT wins over direction."""
    if mv.get("net_pts") is None:
        return {**mv, "strength": "UNKNOWN", "band": None}
    f = cfg.scale_pts
    flat, low, strong = cfg.flat_pts * f, cfg.low_pts * f, cfg.strong_pts * f
    a = abs(mv["net_pts"])
    if a <= flat:
        band = "FLAT"
    elif a < low:
        band = "LOW"
    elif a < strong:
        band = "MEDIUM"
    else:
        band = "STRONG"
    return {**mv, "strength": band,
            "label": f"{band}_{mv['direction']}" if mv["direction"] != "FLAT" else "FLAT",
            "bands": {"flat": flat, "low": low, "strong": strong}}


def measure_hours(bars: Sequence[Sequence[Any]], cfg: TrendConfig = TrendConfig()
                  ) -> list[dict[str, Any]]:
    """Classify every requested hour present in `bars`."""
    hours = list(cfg.hours) if cfg.hours else sorted({b[0].hour for b in bars})
    out = []
    for h in hours:
        mv = hour_move(bars, h)
        rec = classify_trend(mv, cfg)
        if cfg.require_full and rec.get("status") == "OK" and rec["bars"] < 60:
            rec["status"] = "PARTIAL_HOUR"
        out.append(rec)
    return out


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
