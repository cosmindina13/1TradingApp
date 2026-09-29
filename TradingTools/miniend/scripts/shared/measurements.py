"""Small shared measurement primitives; event thresholds remain caller-owned."""
from __future__ import annotations
from typing import Any, Iterable

TICK = 0.25

def segment_metrics(rows: Iterable[tuple[Any, float, float, float, float, int]]) -> dict[str, Any]:
    rows = list(rows)
    if not rows:
        return {"bar_count": 0, "net_points": None, "range_points": None, "path_points": None, "efficiency": None}
    highs = [r[2] for r in rows]; lows = [r[3] for r in rows]
    net = rows[-1][4] - rows[0][1]; high = max(highs); low = min(lows); span = high-low
    return {"bar_count": len(rows), "net_points": round(net, 2), "range_points": round(span, 2), "path_points": round(sum(r[2]-r[3] for r in rows), 2), "efficiency": round(abs(net)/span, 4) if span else 0.0}

def ticks_to_points(value: float | None) -> float | None:
    return None if value is None else round(value * TICK, 2)

def points_to_ticks(value: float | None) -> float | None:
    return None if value is None else round(value / TICK, 2)
