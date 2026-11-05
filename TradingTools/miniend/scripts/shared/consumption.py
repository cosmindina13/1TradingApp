"""E7 consumption: was the 11-12 move taken back?

SPEC LOCKED 2026-09-28 from the user's `what_i_noticed.md` "understanding
event #7". Every constant below traces to a user decision. Do not retune one
without changing the spec, not the code.

THE EVENT. A wide directional move occurs somewhere in 10:40-12:00 (start is
NOT fixed - 11:07, 11:11, 11:13, 11:22, 11:30 all qualify), lasts at least
20 minutes, and is then given back. What matters is only the OUTCOME, not
what happened in the middle.

WINDOWS
    scan        10:30-13:00   full view of the market
    search      10:40-12:00   where the wide event may live
    pre_origin  10:30-11:00   the lowest/highest point BEFORE 11:00
    resolution  12:00-12:45   1pm is EXCLUDED - other events pollute it

ANCHORS (the user answered all of these directly)
    Wipe is measured against the extreme reached in the 11-12 period, as a
    percentage of that event's OWN size. Not against price, not against the
    pre-11 level. 50% is already "a noticeable drop"; 100% is success.

THE 100% CAP - THIS IS THE POINT.
    "If 100% is consumed (or exceeded) we can stop the filter and consider the
    event successful." Without this, a continuation after consumption runs the
    percentage to -600% and destroys the rate. The moment the event's own
    excursion is fully retraced, measurement STOPS and the day is a success.
    Post-consumption drift is recorded separately as `post_consumption_drift`
    and is never allowed to reduce the wipe.

DIRECTION-SYMMETRIC. Works identically for up and down events. The user was
explicit: "this can happen in both directions."

CLOCK-FREE ALGORITHM. This module knows nothing about 11:00 except where the
caller tells it the boundaries. A later section can reuse it unchanged.
"""

from __future__ import annotations

from typing import Any, Sequence

B_TIME, B_OPEN, B_HIGH, B_LOW, B_CLOSE = 0, 1, 2, 3, 4

# --- grades -----------------------------------------------------------------
NOT_FOUND = "NO_WIDE_EVENT"
HELD = "HELD"                        # < 50%
PARTIAL = "PARTIAL"                  # 50-99%
FULL = "FULL"                        # >= 100%  -> event successful
GRADES = (HELD, PARTIAL, FULL)

#: percentages at or above this count as "a noticeable drop" (user: 50%)
NOTABLE_PCT = 50.0
#: the 100% cap — at/above this the event is a success
FULL_PCT = 100.0


def minute_of(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def window(bars: Sequence[Sequence[Any]], lo: int, hi: int) -> list[int]:
    """Indices whose minute-of-day is in [lo, hi). Half-open, per KNOWN_ISSES 12."""
    return [i for i, b in enumerate(bars) if lo <= minute_of(b[0]) < hi]


def _extreme(bars, idxs, kind):
    """(price, bar_index) of the highest high or lowest low in `idxs`.

    The index returned is where the extreme ACTUALLY OCCURRED, not the first
    bar of the slice. Returning idxs[0] made every run report a 1-bar span and
    no event was ever found - a silent total failure, caught by the tests.
    """
    field = B_HIGH if kind == "HIGH" else B_LOW
    best, best_i = None, (idxs[0] if idxs else 0)
    for i in idxs:
        v = bars[i][field]
        if best is None or (v > best if kind == "HIGH" else v < best):
            best, best_i = v, i
    return best, best_i


def _origin_before(bars, idxs, peak_pos, kind, max_lookback):
    """The local extreme immediately BEFORE the peak — the event's real origin.

    THE ANCHOR FIX (2026-09-28). The original code used the first close in the
    search window, so any quiet stretch before the move was absorbed into the
    event's size. The denominator became too big and every percentage read too
    low: Aug-14 showed HELD at 34.6% and Aug-18 at 40.4% where the user
    described full consumption. Both had `start` at 10:40-10:51 when the real
    moves began at 11:13 and 11:25.

    For an UP event the origin is the lowest LOW before the peak; for a DOWN
    event, the highest HIGH. `max_lookback` bounds how far back we will look,
    so an event cannot be anchored to a level from hours earlier.
    """
    lo = max(0, peak_pos - max_lookback)
    field = B_LOW if kind == "HIGH" else B_HIGH
    vals = [bars[idxs[pos]][field] for pos in range(lo, peak_pos + 1)]

    # PRICE anchor: the extreme LEVEL, taken from the LAST bar of a flat
    # shelf. A market that sits still at one price for 40 minutes and then
    # runs has a 25-minute event, not a 65-minute one - and its origin price
    # is unchanged either way, because every bar of the shelf is the same
    # level. Taking the FIRST bar of the shelf is what previously made a
    # 37-minute quiet stretch look like part of the event.
    extreme = min(vals) if kind == "HIGH" else max(vals)
    for pos in range(len(vals) - 1, -1, -1):
        if vals[pos] == extreme:
            return extreme, idxs[lo + pos]
    return vals[0], idxs[lo]


def find_wide_event(bars, search_idxs, min_minutes: int = 20,
                    max_lookback: int = 40) -> dict[str, Any]:
    """The largest directional run of at least `min_minutes` inside the search
    window. Option (b) from the user: NO clock assumption about where it starts.

    Duration is measured from the event's ORIGIN (the local extreme before the
    peak) to the peak. The origin is found by `_origin_before`, not by taking
    the first bar in the window.
    """
    best = None
    for pos, start in enumerate(search_idxs):
        tail = search_idxs[pos:]
        for kind in ("HIGH", "LOW"):
            price, peak_i = _extreme(bars, tail, kind)
            peak_pos = tail.index(peak_i)
            origin_price, origin_i = _origin_before(
                bars, tail, peak_pos, kind, max_lookback)
            span = peak_i - origin_i + 1
            if span < min_minutes:
                continue
            size = abs(price - origin_price)
            if best is None or size > best["move_pts"]:
                best = {
                    "start_idx": origin_i, "end_idx": peak_i,
                    "start_time": bars[origin_i][B_TIME],
                    "peak_time": bars[peak_i][B_TIME],
                    "direction": "UP" if kind == "HIGH" else "DOWN",
                    "move_pts": round(size, 2),
                    "origin_price": round(origin_price, 2),
                    "peak_price": round(price, 2),
                    "minutes": span,
                    "lookback_bars": peak_i - origin_i,
                }
    return best or {"status": NOT_FOUND}


def measure_wipe(bars, event, res_idxs, cap: float = FULL_PCT) -> dict[str, Any]:
    """Adverse excursion from the event's PEAK, out to the resolution window.

    The 100% CAP (user: "if 100% is been consumed we can stop the filter and
    consider the event successful") stops the WIPE from growing past 100%. It
    does NOT stop us looking at the market: post-consumption drift is still
    measured across the remainder of the window and reported separately, so
    "how far did it run after it was already consumed" is answerable without
    that drift ever reducing the wipe.
    """
    peak = event["peak_price"]
    target = event["move_pts"]
    up = event["direction"] == "UP"

    wipe, wipe_i, consumed_at = 0.0, event["end_idx"], None
    drift = 0.0
    for i in res_idxs:
        adverse = (peak - bars[i][B_LOW]) if up else (bars[i][B_HIGH] - peak)
        if adverse > wipe:
            wipe, wipe_i = adverse, i
        if adverse >= target > 0 and consumed_at is None:
            consumed_at = i
        # DRIFT is measured from WHERE PRICE WAS WHEN IT WAS CONSUMED, not
        # from the peak. Measuring from the peak made drift permanently
        # non-positive (after consumption price is on the far side of the
        # peak) so it always read 0.0 and the field was dead.
        if consumed_at is not None:
            anchor = bars[consumed_at][B_CLOSE]
            moved = (bars[i][B_HIGH] - anchor) if up else (anchor - bars[i][B_LOW])
            if moved > drift:
                drift = moved

    pct = (100.0 * wipe / target) if target > 0 else None
    if pct is not None:
        pct = min(pct, cap)
    if consumed_at is not None and drift:
        drift_pct = round(100.0 * drift / target, 1)
    else:
        drift_pct = 0.0

    return {
        "wipe_pts": round(wipe, 2),
        "wipe_pct": round(pct, 1) if pct is not None else None,
        "wipe_idx": wipe_i,
        "wipe_time": bars[wipe_i][B_TIME] if 0 <= wipe_i < len(bars) else None,
        "consumed_at_time": bars[consumed_at][B_TIME] if consumed_at is not None else None,
        "consumed_in_frame": consumed_at is not None,
        "post_consumption_drift_pts": round(drift, 2),
        "post_consumption_drift_pct": drift_pct,
        "denominator_pts": round(target, 2),
        "capped": pct is not None and pct >= cap,
    }


def grade_wipe(wipe_pct) -> dict[str, Any]:
    """50% is already a noticeable drop. 100% is success."""
    if wipe_pct is None:
        return {"status": NOT_FOUND, "graded": False}
    if wipe_pct >= FULL_PCT:
        g = FULL
    elif wipe_pct >= NOTABLE_PCT:
        g = PARTIAL
    else:
        g = HELD
    return {"status": g, "graded": True, "pct": wipe_pct,
            "notable": wipe_pct >= NOTABLE_PCT, "successful": wipe_pct >= FULL_PCT}


def section_wipe(bars, pre_idxs, res_idxs, direction) -> dict[str, Any]:
    """Did price return to the pre-11:00 extreme by the end of resolution?

    This is the separate `full_section_wipe` yes/no the user asked for FIRST.
    It is NOT the same measurement as the event wipe: this one is measured
    against the pre-11:00 level, not the event's own size.
    """
    if direction == "UP":
        price, _ = _extreme(bars, pre_idxs, "LOW")
        reached = any(bars[i][B_LOW] <= price for i in res_idxs)
    else:
        price, _ = _extreme(bars, pre_idxs, "HIGH")
        reached = any(bars[i][B_HIGH] >= price for i in res_idxs)
    return {"pre_origin_price": round(price, 2), "reached": bool(reached)}


def count_secondary_attempts(bars, event, res_idxs, min_attempt_pts: float = 5.0,
                            min_attempt_minutes: int = 5) -> dict[str, Any]:
    """Does the market try AGAIN after the event is consumed?

    The user asked this directly: "does market go double consumption if the
    wide_event is been consumed, or does it happen only once with no secondary
    movements after."

    A SECONDARY ATTEMPT is a fresh directional move in the SAME direction as
    the event, starting AFTER the consumption point, lasting at least
    `min_attempt_minutes`, and travelling at least `min_attempt_pts`. Same
    direction only: an opposite move is not a retry, it is a reversal.

    A COUNT and a flag, deliberately. "Was there a second attempt" is only
    meaningful next to "was there room for one", so `resolution_bars_left`
    is reported with it.
    """
    peak = event["peak_price"]
    up = event["direction"] == "UP"
    size = event["move_pts"] or 0.0

    consumed_i = event["end_idx"]
    for i in res_idxs:
        adverse = (peak - bars[i][B_LOW]) if up else (bars[i][B_HIGH] - peak)
        if adverse >= size > 0:
            consumed_i = i
            break

    after = [i for i in res_idxs if i > consumed_i]
    attempts, in_attempt = [], False
    run_start, run_extreme = None, None
    base = bars[consumed_i][B_CLOSE]

    for i in after:
        excursion = (bars[i][B_HIGH] - base) if up else (base - bars[i][B_LOW])
        if excursion >= min_attempt_pts:
            if not in_attempt:
                in_attempt, run_start = True, i
            run_extreme = max(run_extreme or excursion, excursion)
        elif in_attempt:
            in_attempt = False
            if i - run_start >= min_attempt_minutes:
                attempts.append({"start_idx": run_start, "end_idx": i - 1,
                                 "bars": i - run_start,
                                 "pts": round(run_extreme, 2),
                                 "time": bars[run_start][B_TIME],
                                 "open_at_window_end": False})
            run_start, run_extreme = None, None

    # A retry STILL RUNNING at the end of the window counts: the user asked
    # about the market "trying very hard again at 12:20 and 12:40", which is
    # precisely an attempt that has not finished yet. It is flagged
    # `open_at_window_end` so a truncated attempt is never mistaken for a
    # completed one.
    if in_attempt and after and run_start is not None:
        span = after[-1] - run_start
        if span >= min_attempt_minutes:
            attempts.append({"start_idx": run_start, "end_idx": after[-1],
                             "bars": span,
                             "pts": round(run_extreme or 0.0, 2),
                             "time": bars[run_start][B_TIME],
                             "open_at_window_end": True})

    return {
        "secondary_attempts": len(attempts),
        "has_secondary": bool(attempts),
        "attempts": attempts,
        "resolution_bars_left": len(after),
        "min_attempt_pts": min_attempt_pts,
        "min_attempt_minutes": min_attempt_minutes,
    }


def measure_event_geometry(bars, event, res_idxs) -> dict[str, Any]:
    """Split the whole sequence into the INITIAL LEG and everything after it.

    The user asked for: average price movement of the wide event, average
    initial leg, average highest/lowest value, average % movement after the
    initial leg, and how much the SECONDARY movements contribute compared
    with the initial leg.

    Two anchors, never mixed (PLAN.md, KNOWN_ISSUES #2):
      - POINTS, for size
      - PERCENT OF THE EVENT'S OWN SIZE, for comparison
    A percentage-of-price would be meaningless across a 30,000 index, and
    points alone cannot say "half as much again".
    """
    origin = event["origin_price"]
    peak = event["peak_price"]
    up = event["direction"] == "UP"
    size = event["move_pts"] or 0.0

    # the initial leg: origin -> peak, and the extremes inside it
    leg_bars = [b for b in bars[event["start_idx"]:event["end_idx"] + 1]]
    leg_high = max((b[B_HIGH] for b in leg_bars), default=peak)
    leg_low = min((b[B_LOW] for b in leg_bars), default=origin)
    initial_pct_of_price = 100.0 * size / origin if origin else None

    # everything after the peak, out to the resolution window
    after_idx = [i for i in res_idxs if i > event["end_idx"]]
    if after_idx:
        tail = [bars[i] for i in after_idx]
        post_high = max(b[B_HIGH] for b in tail)
        post_low = min(b[B_LOW] for b in tail)
        last = tail[-1]
        net_after = last[B_CLOSE] - peak
    else:
        post_high = post_low = peak
        net_after = 0.0
        last = None

    # full-window extremes, for "average highest/lowest value"
    win_idx = list(range(event["start_idx"], min(after_idx[-1] + 1, len(bars)))) \
        if after_idx else list(range(event["start_idx"], event["end_idx"] + 1))
    win = [bars[i] for i in win_idx]
    win_high = max(b[B_HIGH] for b in win)
    win_low = min(b[B_LOW] for b in win)

    return {
        "origin_price": round(origin, 2),
        "peak_price": round(peak, 2),
        "initial_leg_pts": round(size, 2),
        "initial_leg_minutes": event["minutes"],
        "initial_leg_pct_of_price": round(initial_pct_of_price, 3)
                                    if initial_pct_of_price is not None else None,
        "leg_high": round(leg_high, 2),
        "leg_low": round(leg_low, 2),
        "window_high": round(win_high, 2),
        "window_low": round(win_low, 2),
        "post_high": round(post_high, 2),
        "post_low": round(post_low, 2),
        "net_after_peak_pts": round(net_after, 2),
        "net_after_peak_pct_of_event": round(100.0 * net_after / size, 1)
                                         if size else None,
        "post_range_pts": round(post_high - post_low, 2),
        "post_range_vs_initial_leg": round((post_high - post_low) / size, 2)
                                       if size else None,
        "bars_after_peak": len(after_idx),
        "end_close": round(last[B_CLOSE], 2) if last else None,
    }


def detect_event7(bars, scan_lo=630, scan_hi=780, search_lo=640, search_hi=720,
                  pre_lo=630, pre_hi=660, res_lo=720, res_hi=765,
                  min_minutes=20, max_lookback=40) -> dict[str, Any]:
    """Full E7 record for one session. Windows are minute-of-day UTC."""
    if not bars:
        return {"status": "NO_DATA", "graded": False}

    search = window(bars, search_lo, search_hi)
    pre = window(bars, pre_lo, pre_hi)
    res = window(bars, res_lo, res_hi)
    if not search or not res:
        return {"status": "COVERAGE", "graded": False,
                "search_bars": len(search), "res_bars": len(res)}

    event = find_wide_event(bars, search, min_minutes, max_lookback)
    if event.get("status") == NOT_FOUND:
        return {"status": NOT_FOUND, "graded": False, "wide_event": False,
                "search_bars": len(search)}

    wipe = measure_wipe(bars, event, res)
    graded = grade_wipe(wipe["wipe_pct"])
    section = section_wipe(bars, pre, res, event["direction"])
    secondary = count_secondary_attempts(bars, event, res)
    geometry = measure_event_geometry(bars, event, res)
    secondary["total_pts"] = round(
        sum(a["pts"] for a in secondary["attempts"]), 2)
    secondary["total_vs_initial_leg"] = (
        round(secondary["total_pts"] / geometry["initial_leg_pts"], 2)
        if geometry["initial_leg_pts"] else None)

    return {
        "event": event,
        "wipe": wipe,
        "section": section,
        "secondary": secondary,
        "geometry": geometry,
        "wide_event": True,
        "full_section_wipe": section["reached"],
        **graded,
    }
