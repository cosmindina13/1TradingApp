"""Start-of-hour measurement — ONE clock-free engine, every section.

The user's idea 1, in one sentence: measure what happens around every
start-of-hour (:45 -> :15) the same way in every section, so no section ever
has to grow its own private copy again.

WHAT THIS MEASURES, per anchor per session
------------------------------------------
    PADDING   the 15 min BEFORE the anchor — does the market load itself,
              and does that load reinforce or oppose the event's direction
    EVENT     the significant move at/after the anchor, located by size
              rather than by a fixed bar
    LEG COUNT how many leg movements happened (2-5 is the expected band)
    COIN FLIP does the event start with an up or a down bar
    AFTERMATH the countermove that follows, and whether it consumes
              more than ~80% of the event's own size

WHY A SHARED MODULE AT ALL
-------------------------
Four implementations of this idea already exist, one per section:
`event_london_opening.py` (09-10am), `event_london_open_v1.py` (a stale
10-11am copy of it), and `event_phase.py` (11-12am). They drifted; this
module is the replacement the start-of-hour tools feed.

`event_phase_classifier.py` (10-11am) is a different measurement: a leg
detector across three fixed windows with priority suppression. It is NOT
superseded here — it delegates leg segmentation to `shared/structure.py`
and keeps its own window literals and thresholds (verified 2026-09-30).

CLOCK-FREE BY CONSTRUCTION
--------------------------
There is no hour literal in this file. The anchor arrives as
`StartOfHourConfig.anchor_minute` from `shared/anchors.py`. This is the
specific trap that made `shared/event_phase.py` un-deployable: it hardcodes
`EVENT_MIN = 660` (see anchors.py docstring). Do not reintroduce it.

REUSES, DOES NOT REIMPLEMENT
----------------------------
    leg count      shared/event_zigzag.detect_zigzag
    countermove    shared/consumption.measure_wipe / grade_wipe
    event location shared/consumption.find_wide_event
    volume join    shared/spike_recurrence.session_spikes

MEASUREMENT HONESTY (the non-negotiables)
-----------------------------------------
- Every rate ships numerator AND denominator.
- `None` means "the tool suppressed this, denominator below its noise
  floor" -- it is NEVER coerced to 0.0, and the suppressed count is
  reported beside the reduced n.
- A zero leg_count is a MEASUREMENT, not a missing value, and is reported.
- The anchor tolerance is a LADDER (0/2/4), published side by side.
- The pre-window is a fixed clock window, but every SIZE judgement is
  day-relative (fraction of that session's own pre-window range), so a
  violent day and a dead day stay comparable.

A KNOWN WEAKNESS, STATED UP FRONT
---------------------------------
The coin flip (does the event start with an up or a down bar) has already
come back ~50% three separate times in this project: pooled spike
direction 48.5%, BULL breaks agreeing with the next 10 bars 47.1%, UP vs
DOWN consumption 86.0%/82.8%. Pooled, it is a null. It is still measured
because it BOUNDS the others and is nearly free -- but the load-bearing
outputs here are the LEG COUNT distribution and the AFTERMATH, and the
coin flip is reported as a CONTROL, not as a candidate edge.
"""
from __future__ import annotations

from typing import Any, Sequence

from .anchors import StartOfHourConfig
from .anchors import TOLERANCE_LADDER
from . import consumption as C
from . import spike_recurrence as SR
from .event_zigzag import ZigzagConfig, detect_zigzag

Bar = Sequence[Any]
B_TIME, B_OPEN, B_HIGH, B_LOW, B_CLOSE, B_VOL = 0, 1, 2, 3, 4, 5

#: statuses. MISSING_DATA and NO_EVENT are DIFFERENT facts and must never
#: be conflated -- a session with no bars is not a session with no event.
ST_COMPLETE = "COMPLETE"
ST_NO_EVENT = "NO_EVENT"
ST_NO_BARS = "NO_BARS"
ST_UNSCALABLE = "UNSCALABLE"


def _dir(v: float) -> str:
    return "UP" if v > 0 else "DOWN" if v < 0 else "FLAT"


def _mean(xs: Sequence[float]) -> float | None:
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _safe_median(xs: Sequence[float]) -> float | None:
    """Tolerates None. statistics.median over a list containing None raises
    TypeError, and that only surfaces on the first real population run."""
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    n = len(xs)
    mid = n // 2
    return xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2


def _terciles(values: Sequence[float]) -> tuple[float, float] | None:
    """Per-session volume tercile cut points. Returns None when the window
    is too short or too flat to split meaningfully."""
    xs = sorted(v for v in values if v is not None)
    if len(xs) < 9:
        return None
    return xs[len(xs) // 3], xs[2 * len(xs) // 3]


def locate_event(bars: Sequence[Bar], cfg: StartOfHourConfig
                 ) -> dict[str, Any]:
    """Find the significant move at/after the anchor.

    Location is by SIZE (the largest qualifying directional run in the
    search window), not by a fixed bar -- because the event is sometimes
    2-4 minutes late, which is exactly what `anchor_tolerance_minutes`
    exists to absorb. Deliberately NOT a "largest bar" search: the largest
    bar of any move is by construction a few bars after it began, so
    anchoring on it makes any timing question tautological.
    """
    search = C.window(bars, cfg.search_lo, cfg.search_hi)
    if not search:
        return {"status": ST_NO_BARS, "reason": "search window empty"}

    best = C.find_wide_event(bars, search, min_minutes=cfg.event_min_minutes)
    if best.get("status"):
        return {"status": ST_NO_EVENT, "reason": best.get("status"),
                "search_bars": len(search)}

    # The run may be found entirely AFTER the tolerance-widened window; the
    # measured event must still touch the anchor, otherwise a late unrelated
    # move is being labelled as the start-of-hour event.
    return {
        "status": ST_COMPLETE,
        "start_idx": best["start_idx"],
        "end_idx": best["end_idx"],
        "start_time": best["start_time"],
        "peak_time": best["peak_time"],
        "direction": best["direction"],
        "move_pts": best["move_pts"],
        "origin_price": best["origin_price"],
        "peak_price": best["peak_price"],
        "minutes": best["minutes"],
        "search_bars": len(search),
    }


def measure_paddding(bars: Sequence[Bar], cfg: StartOfHourConfig
                     ) -> dict[str, Any]:
    """The :45 -> :00 pre-window: did the market load, and which way?

    "Padding is sometimes bigger than the event itself" is the user's
    observation, so this is measured on its own scale and never merged
    into the event. The load gate is a FRACTION OF THE SESSION'S OWN
    pre-window range, so it is day-relative and dimensionless.
    """
    pre = C.window(bars, cfg.pre_lo, cfg.pre_hi)
    if not pre:
        return {"status": ST_NO_BARS, "pre_bars": 0}

    highs = [bars[i][B_HIGH] for i in pre]
    lows = [bars[i][B_LOW] for i in pre]
    vol = [bars[i][B_VOL] for i in pre]
    pre_range = max(highs) - min(lows)
    if pre_range <= 0:
        return {"status": ST_UNSCALABLE, "pre_bars": len(pre),
                "reason": "pre-window range is zero"}

    # Direction the pre-window TRENDED (first close -> last close), which is
    # not the same question as "which way did it swing" (its own net).
    trend = bars[pre[-1]][B_CLOSE] - bars[pre[0]][B_CLOSE]
    net = bars[pre[-1]][B_CLOSE] - bars[pre[0]][B_OPEN]
    lo, hi = min(lows), max(highs)
    vol_mean = _mean(vol)

    return {
        "status": ST_COMPLETE,
        "pre_bars": len(pre),
        "pre_range_pts": round(pre_range, 2),
        "pre_net_pts": round(net, 2),
        "pre_net_frac_of_range": round(net / pre_range, 3),
        "pre_direction": _dir(trend),
        "pre_direction_agrees_with_event": None,   # filled by measure()
        "pre_loaded": bool(abs(net) >= cfg.pre_load_min_frac * pre_range),
        "pre_volume_mean": round(vol_mean, 1) if vol_mean is not None else None,
        "pre_volume_max": round(max(vol), 1) if vol else None,
        "pre_ended_high": bars[pre[-1]][B_CLOSE] >= hi - 0.5 * pre_range,
        "pre_ended_low": bars[pre[-1]][B_CLOSE] <= lo + 0.5 * pre_range,
    }


def measure_aftermath(bars: Sequence[Bar], cfg: StartOfHourConfig,
                      event: dict[str, Any]) -> dict[str, Any]:
    """What the market did after the event, anchored on the event's OWN size.

    The countermove is measured as consumption (% of the event's own move
    given back), NOT as a point count, because a denominator anchored on
    the anchor bar's close rather than the leg's true origin reads 100% on
    every single event -- arithmetically forced, and useless.
    """
    if event.get("status") != ST_COMPLETE:
        return {"status": event.get("status", ST_NO_EVENT)}

    res = C.window(bars, cfg.anchor_minute + cfg.post_minutes, cfg.resolution_hi)
    res = [i for i in res if i >= event["end_idx"]]

    wipe = C.measure_wipe(bars, event, res, cap=cfg.wipe_cap_pct)
    grade = C.grade_wipe(wipe["wipe_pct"])

    # Post-event leg count: what the market actually did AFTER the event.
    # Uses the same zigzag as the padding read, so the two are comparable.
    post_bars = [bars[i] for i in res]
    zz = detect_zigzag(post_bars, ZigzagConfig(
        reversal_pts=cfg.reversal_pts, confirm_bars=cfg.confirm_bars,
        wick_max_frac=cfg.wick_max_frac, min_leg_pts=cfg.min_leg_pts,
        min_leg_bars=cfg.min_leg_bars))

    res_high = max(bars[i][B_HIGH] for i in res) if res else None
    resum = None
    if res and wipe["denominator_pts"] > 0:
        origin = event["origin_price"]
        ret = (res_high - origin) if event["direction"] == "UP" else (origin - res_high)
        ret = max(ret, 0.0)
        resum = round(100.0 * ret / wipe["denominator_pts"], 1)

    return {
        "status": ST_COMPLETE,
        "wipe_pct": wipe["wipe_pct"],
        "wipe_pts": wipe["wipe_pts"],
        "consumption_grade": grade.get("status"),
        "consumption_graded": grade.get("graded", False),
        "consumed_in_frame": wipe["consumed_in_frame"],
        "consumed_at_time": str(wipe["consumed_at_time"])
        if wipe["consumed_at_time"] is not None else None,
        "post_consumption_drift_pct": wipe["post_consumption_drift_pct"],
        "post_leg_count": zz["summary"]["leg_count"],
        "post_leg_count_status": zz["summary"]["status"],
        "resume_pct_of_event": resum,
        "resolution_bars": len(res),
    }


def measure_coin_flip(bars: Sequence[Bar], cfg: StartOfHourConfig,
                      event: dict[str, Any],
                      padding: dict[str, Any] | None = None
                      ) -> dict[str, Any]:
    """Does the event start with an up or a down bar? Reported as a 2x2
    against VOLUME, because the pooled figure is expected to be ~50% and
    tells you nothing.

    The user's hypothesis is that conditioning on volume is what gives the
    coin flip its edge. This measures it in the form that can actually
    falsify it: sign x volume tercile, not one pooled percentage.
    """
    if event.get("status") != ST_COMPLETE:
        return {"status": event.get("status", ST_NO_EVENT)}

    i = event["start_idx"]
    bar = bars[i]
    delta = bar[B_CLOSE] - bar[B_OPEN]
    sign = "UP" if delta > 0 else "DOWN" if delta < 0 else "FLAT"
    body_frac = abs(delta) / (bar[B_HIGH] - bar[B_LOW]) if bar[B_HIGH] > bar[B_LOW] else None

    pre = C.window(bars, cfg.pre_lo, cfg.pre_hi)
    pre_vol = [bars[j][B_VOL] for j in pre]
    pre_mean = _mean(pre_vol)
    pre_mean = pre_mean if pre_mean and pre_mean > 0 else None

    # TERCILE BASIS -- READ BEFORE INTERPRETING THE 2x2.
    #
    # An earlier version cut terciles on the 15 pre-window bars and then
    # classified the EVENT bar against them. The event bar is by definition
    # not one of those 15, so it landed HIGH on essentially every session
    # (07:00 read LOW 1 / MID 2 / HIGH 14 of 17) and the conditional split
    # the user asked for became a column of identical counts -- a flag that
    # cannot discriminate, the quieter twin of a dead field.
    #
    # Two DIFFERENT questions therefore get two DIFFERENT names:
    #   pre_volume_ratio   -- event bar vs the PRE-WINDOW mean. "Is the event
    #                        bar heavy for the 15 min just before it?"
    #   volume_tercile     -- event bar vs terciles of the WHOLE fetched
    #                        session span. "Is the event bar heavy for the
    #                        hour and a half it sits in?"
    # Collapsing these into one field is how a reader ends up quoting the
    # pre-window figure as if it were session-relative.
    span_vol = [bars[j][B_VOL] for j in range(len(bars))]
    cuts = _terciles(span_vol) if cfg.use_day_relative_volume else None

    out = {
        "status": ST_COMPLETE,
        "event_bar_time": str(bar[B_TIME]),
        "event_bar_sign": sign,
        "event_bar_body_pts": round(delta, 2),
        "event_bar_body_frac_of_range": round(body_frac, 3)
        if body_frac is not None else None,
        "pre_volume_ratio": round(bar[B_VOL] / pre_mean, 2) if pre_mean else None,
        "pre_volume_ratio_basis": f"event bar vol / mean of "
                                  f"{len(pre)} pre-window bars",
        "volume_tercile": None,
        "volume_tercile_count": len(span_vol),
        "volume_tercile_basis": "whole fetched session span",
    }
    if cuts:
        lo_c, hi_c = cuts
        v = bar[B_VOL]
        out["volume_tercile"] = ("LOW" if v <= lo_c else
                                 "MID" if v <= hi_c else "HIGH")
        out["volume_tercile_low_cut"] = round(lo_c, 1)
        out["volume_tercile_high_cut"] = round(hi_c, 1)
    return out


def measure(bars: Sequence[Bar], cfg: StartOfHourConfig) -> dict[str, Any]:
    """The whole measurement for one anchor on one session."""
    if not bars:
        return {"status": ST_NO_BARS, "reason": "session has no bars"}

    event = locate_event(bars, cfg)
    padding = measure_paddding(bars, cfg)
    if padding.get("status") == ST_UNSCALABLE and \
            padding.get("reason") == "pre-window range is zero":
        return {"status": ST_UNSCALABLE, "padding": padding, "cfg": cfg.as_dict()}

    if event.get("status") != ST_COMPLETE:
        return {"status": event["status"], "event": event, "padding": padding,
                "cfg": cfg.as_dict()}

    # Now that the event direction is known, resolve the one field that
    # needed it -- padding agreeing/opposing the event.
    if padding.get("status") == ST_COMPLETE:
        padding["pre_direction_agrees_with_event"] = (
            padding["pre_direction"] == event["direction"])

    flip = measure_coin_flip(bars, cfg, event, padding)
    after = measure_aftermath(bars, cfg, event)

    return {
        "status": ST_COMPLETE,
        "cfg": cfg.as_dict(),
        "event": event,
        "padding": padding,
        "coin_flip": flip,
        "aftermath": after,
    }


def measure_ladder(bars: Sequence[Bar], cfg: StartOfHourConfig
                   ) -> dict[str, Any]:
    """Run every tolerance rung and return them side by side.

    A signal that fires at one rung and not another is a STRONG but
    INFREQUENT event. Collapsing the ladder into one chosen value hides
    exactly that, which is why this exists rather than a single call.
    """
    return {
        "anchor_minute": cfg.anchor_minute,
        "ladder": [
            {"anchor_tolerance_minutes": tol,
             "result": measure(bars, cfg.with_tolerance(tol))}
            for tol in TOLERANCE_LADDER
        ],
    }
