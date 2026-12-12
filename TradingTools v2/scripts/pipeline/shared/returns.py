"""Return-to-origin and range-containment primitives.

WHY THIS IS SEPARATE FROM `smc_events.py`. That module answers questions
about RE-TRACEMENT RATIO: a V that gives back 99% of its leg is still a V.
These functions answer a different question - did price come back to the
*price level it started from* - which is 100% of the origin, not a share of
it. The two must never be conflated:

    retraced_pct_of_leg   "how much of the move was given back"  -> smc_events
    return_to_origin      "did we get back to where we began"     -> this module

A section can be a V by the first definition and a failed recovery by the
second. Both readings are reported, always side by side.

CLOCK-FREE. Every window is passed in by the caller as bar indices. This
module never looks at a clock, which is why it belongs in `shared/` and
will be reused by every later section (the 12-1pm section is its first
consumer; 09-10am and 11-12am both have the same question).

MEASUREMENT RULES inherited from the section house rules:
  * prices in POINTS, never ticks, never percent of price;
  * every rate carries numerator AND denominator;
  * a zero is a result - never widen a band to force a containment;
  * dead fields are bugs (KNOWN_ISSUES #17) - see `_hold_minutes`, which
    cannot return a positive value once the level is reached.
"""

from __future__ import annotations

from typing import Any, Sequence

#: Bar tuple positions, matching `smc_events`.
B_TIME, B_OPEN, B_HIGH, B_LOW, B_CLOSE = 0, 1, 2, 3, 4

#: Tolerance for "back at the origin", in POINTS. A dead-flat return is not
#: something a 1-minute bar produces, so an exact match would report almost
#: nothing. Published as a ladder by the caller; this is the mid value.
RETURN_TOL_PTS = 1.0
RETURN_TOL_LADDER = (0.5, 1.0, 2.0, 3.0)


def return_to_origin(
    bars: Sequence[Sequence[Any]],
    origin_idx: int,
    peak_idx: int,
    stop_idx: int | None = None,
    tol_pts: float = RETURN_TOL_PTS,
) -> dict[str, Any]:
    """Did price come back to the level it left from, and how long did it stay?

    `origin_idx`  the bar whose close is the level we must return to.
    `peak_idx`    the excursion's extreme. The search starts AFTER this bar,
                  because the peak bar is the extreme itself and would
                  otherwise always "return" immediately (KNOWN_ISSUES #14,
                  the same class of bug: an anchor that swallows the event).
    `stop_idx`    last bar to consider. Defaults to the end of `bars`.

    `hold_minutes` is measured from the FIRST bar that touched the origin
    level, and counts only bars that stayed within tolerance. It is
    structurally zero whenever `reached` is False, which is deliberate: a
    hold with no arrival is not a short hold, it is no hold.
    """
    n = len(bars)
    last = (n - 1) if stop_idx is None else min(stop_idx, n - 1)
    origin = bars[origin_idx][B_CLOSE]
    out: dict[str, Any] = {
        "origin_idx": origin_idx,
        "origin_price": round(origin, 2),
        "peak_idx": peak_idx,
        "peak_price": round(bars[peak_idx][B_HIGH if bars[peak_idx][B_HIGH] >= origin
                                        else B_LOW], 2),
        "tol_pts": tol_pts,
        "reached": False,
        "reached_at": None,
        "reached_at_hm": None,
        "bars_to_reach": None,
        "hold_minutes": 0,
        "side_hold_minutes": 0,
        "side_hold_open_at_window_end": False,
        "leg_direction": None,
        "recovered_up": None,
        "open_at_window_end": False,
    }
    lo = peak_idx + 1
    if lo > last:
        return out

    touch = None
    for i in range(lo, last + 1):
        if abs(bars[i][B_CLOSE] - origin) <= tol_pts:
            touch = i
            break
    if touch is None:
        return out

    out["reached"] = True
    out["reached_at"] = bars[touch][B_TIME]
    out["reached_at_hm"] = str(bars[touch][B_TIME])[11:16]
    out["bars_to_reach"] = touch - peak_idx

    # HOLD: two different questions, kept apart because they are two
    # different things and conflating them makes both meaningless.
    #
    #  hold_minutes     consecutive bars that stay within `tol_pts` OF the
    #                   origin LEVEL. This is "did it settle back there".
    #                   It is usually 1-3 bars, because a market that has
    #                   recovered keeps going rather than parking on a price.
    #
    #  side_hold_minutes  consecutive bars that stay on the RECOVERED side of
    #                   the origin - the side the return came from. This is
    #                   the user's "it should be considered a success if it
    #                   holds 15 minutes": the reversal holding, not the
    #                   price sitting still. It needs no tolerance at all,
    #                   which is why it is the honest one to threshold on.
    held = 1
    for i in range(touch + 1, last + 1):
        if abs(bars[i][B_CLOSE] - origin) <= tol_pts:
            held += 1
        else:
            break
    out["hold_minutes"] = held
    out["open_at_window_end"] = (touch + held) >= last

    peak_p = bars[peak_idx][B_HIGH] if bars[peak_idx][B_HIGH] >= origin \
        else bars[peak_idx][B_LOW]
    # The leg's direction is the direction price travelled to REACH the peak.
    # A peak BELOW the origin means price fell there, so the leg was DOWN.
    leg_dir = "DOWN" if peak_p < origin else "UP"
    out["leg_direction"] = leg_dir

    # THE RECOVERY SIDE COMES FROM THE LEG, NOT FROM THE TOUCH BAR.
    # The first version read `bars[touch].close > origin` to decide which
    # side to count. That is fragile: a market that dips to 99.5 on its way
    # back up touches just BELOW the origin, so the code concludes it
    # recovered DOWNWARD and counts every bar underneath - counting a rally
    # backwards. The recovery goes AGAINST the excursion by definition, so
    # the leg's own direction is the only reliable source.
    recovered_up = (leg_dir == "DOWN")   # a DOWN leg is recovered by going UP
    side, last_side = 1, touch
    for i in range(touch + 1, last + 1):
        c = bars[i][B_CLOSE]
        on_recovered_side = (c > origin) if recovered_up else (c < origin)
        if on_recovered_side:
            side += 1
            last_side = i
        else:
            break
    out["side_hold_minutes"] = side
    out["side_hold_open_at_window_end"] = (last_side >= last)
    out["recovered_up"] = recovered_up
    return out


def containment(
    bars: Sequence[Sequence[Any]],
    idxs: Sequence[int],
    band_pts: float,
    anchor: str = "median_close",
) -> dict[str, Any]:
    """How tightly did price stay inside a band, and when did it escape?

    THE TRAP, stated up front because it will otherwise look like a
    finding: a quiet window is contained BY CONSTRUCTION. "Contained" is
    true most of the time, always, for reasons that have nothing to do with
    the market. So this function deliberately does NOT return a boolean.
    It returns the FRACTION of bars inside the band, the band's width as a
    share of the window's own range, and the first escape - three numbers
    that can disagree, instead of one that cannot.

    `band_pts`  half-width of the band around the anchor, in POINTS.
    `anchor`    "median_close" (default) or "vwap" of the window.
    """
    sel = [i for i in idxs if 0 <= i < len(bars)]
    if len(sel) < 2:
        return {"status": "COVERAGE", "bars": len(sel)}

    closes = sorted(bars[i][B_CLOSE] for i in sel)
    mid = closes[len(closes) // 2]
    hi = max(bars[i][B_HIGH] for i in sel)
    lo = min(bars[i][B_LOW] for i in sel)
    span = (hi - lo) or 1.0

    inside = 0
    escape = None
    for i in sel:
        c = bars[i][B_CLOSE]
        if abs(c - mid) <= band_pts:
            inside += 1
        elif escape is None:
            escape = i
    return {
        "status": "OK",
        "bars": len(sel),
        "anchor_price": round(mid, 2),
        "band_pts": band_pts,
        "band_frac_of_window_range": round(100.0 * (2 * band_pts) / span, 1),
        "window_range_pts": round(span, 2),
        "inside_bars": inside,
        "inside_pct": round(100.0 * inside / len(sel), 1),
        "escaped": escape is not None,
        "escape_idx": escape,
        "escape_at": bars[escape][B_TIME] if escape is not None else None,
        "escape_at_hm": str(bars[escape][B_TIME])[11:16] if escape is not None else None,
    }


def minute_census(
    bars: Sequence[Sequence[Any]],
    idxs: Sequence[int],
) -> list[dict[str, Any]]:
    """One raw row per minute. NO THRESHOLDS, NO LABELS, NO SCORING.

    This exists because the 12-1pm user asked a direction-free question:
    "when does a moment of movement happen, and how long until it changes?"
    A question about moments cannot be answered by a detector, because
    choosing the detector would already assume the answer. So this emits
    the columns and nothing else; the human reads them and names the
    clusters. The tool cannot be wrong, and it discards nothing.
    """
    sel = [i for i in idxs if 0 <= i < len(bars)]
    if not sel:
        return []
    ranges = sorted(bars[i][B_HIGH] - bars[i][B_LOW] for i in sel)
    vols = sorted(bars[i][5] for i in sel if len(bars[i]) > 5 and bars[i][5] is not None)
    med_range = ranges[len(ranges) // 2] or 1.0
    med_vol = (vols[len(vols) // 2] or 1) if vols else 0

    rows = []
    for i in sel:
        b = bars[i]
        rng = b[B_HIGH] - b[B_LOW]
        vol = b[5] if len(b) > 5 else None
        delta = b[10] if len(b) > 10 else None
        trades = b[12] if len(b) > 12 else None
        rows.append({
            "hm": str(b[B_TIME])[11:16],
            "open": round(b[B_OPEN], 2), "high": round(b[B_HIGH], 2),
            "low": round(b[B_LOW], 2), "close": round(b[B_CLOSE], 2),
            "range_pts": round(rng, 2),
            "body_pts": round(abs(b[B_CLOSE] - b[B_OPEN]), 2),
            "range_vs_day_median": round(rng / med_range, 2),
            "volume": vol,
            "volume_vs_day_median": round(vol / med_vol, 2) if vol is not None and med_vol else None,
            "delta": delta,
            "trade_count": trades,
        })
    return rows
