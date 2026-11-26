"""Opening shape + resistance/flow timing -- ONE clock-free engine, every anchor.

WHY THIS FILE EXISTS
--------------------
`09-10am_open/tools/event_0900_0910_patterns.py` classified the 09:00-09:10
window into CONTINUATION / V_SHAPE / REV_V_SHAPE / FH_FLAT_SH_MOVE /
FH_MOVE_SH_FLAT, and located the RESISTANCE bar (largest range in the second
half moving AGAINST the first half) and the FLOW bar (largest range moving
WITH it). It was section-local and carried the 09:00 clock in its SQL.

Five other sections have an opening hour and no shape classifier at all, so
the measurement could not be compared across anchors. This module is the
replacement: the anchor arrives as `anchor_minute`, never as a literal.

CLOCK-FREE BY CONSTRUCTION
--------------------------
No hour literal appears below. `measure_opening_shape(bars, anchor_minute)`
splits the window at `split_minutes` after the anchor. The caller owns the
window; this file owns the arithmetic. Do not reintroduce a clock.

WHAT IT MEASURES
----------------
    SHAPE       first half vs second half, same direction or not
    RESISTANCE  the second-half bar with the LARGEST range that moves
                OPPOSITE to the first half -- where the market fights back
    FLOW        the same, but moving WITH the first half -- where it is accepted

HONESTY
-------
- A session with fewer than 2*split_minutes bars returns None, never a guess.
- `resistance` / `flow` are None when no bar qualifies; that is a MEASUREMENT
  (the second half never opposed / never followed), not missing data.
- Every rate ships numerator AND denominator.
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Iterable

TICK = 0.25  # NQ tick size, points


def measure_opening_shape(
    bars: Iterable[tuple],
    anchor_minute: int,
    split_minutes: int = 5,
    flat_threshold_ticks: float = 10.0,
) -> dict[str, Any] | None:
    """Classify one session's opening window.

    `bars` are (bucket, open, high, low, close, volume) ordered by bucket,
    starting at the anchor. Returns None when the window is too short.
    """
    bars = list(bars)
    need = split_minutes * 2
    if len(bars) < need:
        return None

    fh_open, fh_close = bars[0][1], bars[split_minutes - 1][4]
    sh_open, sh_close = bars[split_minutes][1], bars[need - 1][4]
    fh_net, sh_net = fh_close - fh_open, sh_close - sh_open
    fh_ticks, sh_ticks = fh_net / TICK, sh_net / TICK
    fh_sign = 1 if fh_net > 0 else (-1 if fh_net < 0 else 0)

    fh_vols = [r[5] for r in bars[:split_minutes]]
    sh_vols = [r[5] for r in bars[split_minutes:need]]
    fh_avg = sum(fh_vols) / len(fh_vols)
    sh_avg = sum(sh_vols) / len(sh_vols)

    def _extreme(lo: int, hi: int, want_sign: int) -> dict | None:
        best, best_range = None, 0.0
        for i in range(lo, hi):
            net = bars[i][4] - bars[i][1]
            rng = bars[i][2] - bars[i][3]
            bar_sign = 1 if net > 0 else (-1 if net < 0 else 0)
            if fh_sign == 0 or bar_sign * fh_sign != want_sign:
                continue
            if rng > best_range:
                best_range = rng
                best = {"time": bars[i][0].strftime("%H:%M"),
                        "range_ticks": round(rng / TICK, 1),
                        "net_ticks": round(net / TICK, 1),
                        "volume": bars[i][5]}
        return best

    fh_flat = abs(fh_ticks) < flat_threshold_ticks
    sh_flat = abs(sh_ticks) < flat_threshold_ticks
    if fh_flat and sh_flat:
        pattern = "FLAT"
    elif not fh_flat and not sh_flat:
        if (fh_net > 0) == (sh_net > 0):
            pattern = "CONTINUATION"
        elif fh_net < 0 and sh_net > 0:
            pattern = "V_SHAPE"
        else:
            pattern = "REV_V_SHAPE"
    elif fh_flat:
        pattern = "FH_FLAT_SH_MOVE"
    else:
        pattern = "FH_MOVE_SH_FLAT"

    return {
        "date": bars[0][0].strftime("%Y-%m-%d"),
        "anchor_minute": anchor_minute,
        "fh_net_pts": round(fh_net, 2), "fh_dir": "UP" if fh_net > 0 else ("DOWN" if fh_net < 0 else "FLAT"),
        "sh_net_pts": round(sh_net, 2), "sh_dir": "UP" if sh_net > 0 else ("DOWN" if sh_net < 0 else "FLAT"),
        "full_net_pts": round(bars[need - 1][4] - bars[0][1], 2),
        "pattern": pattern,
        "vol_ratio": round(sh_avg / fh_avg, 2) if fh_avg > 0 else 0.0,
        "resistance": _extreme(split_minutes, need, -1),
        "flow": _extreme(split_minutes, need, +1),
    }


def aggregate(results: list[dict | None]) -> dict[str, Any]:
    """Counts + timing histograms. n is the number of MEASURED sessions."""
    valid = [r for r in results if r]
    n = len(valid)
    if not n:
        return {"n": 0}
    pats = Counter(r["pattern"] for r in valid)
    res_t, flow_t = Counter(), Counter()
    for r in valid:
        if r.get("resistance"):
            res_t[r["resistance"]["time"]] += 1
        if r.get("flow"):
            flow_t[r["flow"]["time"]] += 1
    return {
        "n": n,
        "pattern_distribution": {k: c for k, c in pats.most_common()},
        "fh_direction": dict(Counter(r["fh_dir"] for r in valid)),
        "resistance_timing": dict(res_t.most_common()),
        "flow_timing": dict(flow_t.most_common()),
        "resistance_present": sum(1 for r in valid if r.get("resistance")),
        "flow_present": sum(1 for r in valid if r.get("flow")),
        "vol_ratio_mean": round(sum(r["vol_ratio"] for r in valid) / n, 2),
    }
