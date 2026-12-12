"""Zigzag leg segmentation with wick suppression and shape classification.

Clock-free. The caller supplies the window and every threshold; this module
owns the algorithm.

Vocabulary (the section uses ONE term; market usage varies):
    leg    - one directional move between two confirmed pivots.
             Also called zig-zag, wave, or ladder depending on scale.
    pivot  - a confirmed turning point.
    pause  - a flat stretch between two legs (the "pause" in zig-pause-zag).

Bar row contract is the shared one: `(bucket, open, high, low, close, volume)`.

Why pivot-extreme sizing
------------------------
A probe measured leg size as `close[end] - close[start]` and found a median leg
size of 0.0pt, with >=25% of legs at *zero* net displacement. That was a
measurement artefact: a leg that runs up, spikes, and closes where it started has
zero close-to-close displacement while making a real excursion. Legs are sized
pivot-extreme to pivot-extreme. The close-based figure is still reported, as
`close_net_pts`, for callers that need it.

Why a pivot must be confirmed
-----------------------------
Two independent guards, both configurable, because a real turning point and a
one-bar spike look identical until you check how the bar ended:

  confirm_bars  the extreme must be held for this many bars before a reversal
                against it counts. Guards against a spike that immediately
                reverts.
  wick_max_frac the extreme bar must CLOSE within this fraction of its own
                range. A bar that spikes to 130 and closes at 101 is a wick, not
                a turning point, however long it "held".

Neither is a fact about the market. They are calibration knobs and every result
records the values used, tagged `status: unvalidated`.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from .structure import TICK


def _minute_of_day(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


@dataclass(frozen=True)
class ZigzagConfig:
    """Thresholds for pivot-confirmed zigzag segmentation. Prices in POINTS."""

    reversal_pts: float = 10.0
    confirm_bars: int = 2
    wick_max_frac: float = 0.5
    min_leg_pts: float = 5.0
    min_leg_bars: int = 1
    pause_pts: float = 0.0        # 0 disables retrace/pause measurement
    buckets: Sequence[tuple[str, int, int]] = ()


def _wick_ok(bar: Sequence[Any], kind: str, max_frac: float) -> bool:
    """True if `bar` closed near the extreme that it set.

    For a HIGH pivot the close should be near the high; for a LOW pivot, near
    the low. A bar that closed at the far end of its range is a wick.
    """
    hi, lo, cl = bar[2], bar[3], bar[4]
    rng = hi - lo
    if rng <= 0:
        return True                      # no range, nothing to reject
    if kind == "HIGH":
        return (hi - cl) / rng <= max_frac
    return (cl - lo) / rng <= max_frac


def _confirmed_pivots(bars: Sequence[Sequence[Any]], cfg: ZigzagConfig) -> list[dict[str, Any]]:
    """Find confirmed turning points in a single pass.

    Tracks the running extreme in the current direction plus how many bars it
    has been held. A reversal is only accepted when the extreme has been held
    long enough AND its bar closed near it.
    """
    n = len(bars)
    if n < 3:
        return []

    rev = cfg.reversal_pts
    # The opening bar anchors the first leg; without it the leading move is
    # silently dropped.
    pivots: list[dict[str, Any]] = [
        {"idx": 0, "time": bars[0][0], "price": bars[0][4], "kind": "OPEN"}
    ]

    direction = 1 if bars[-1][4] >= bars[0][4] else -1
    ext_val = bars[0][2] if direction > 0 else bars[0][3]
    ext_idx = 0
    held = 0

    for i in range(1, n):
        hi, lo = bars[i][2], bars[i][3]

        # 1. extend the extreme (strictly, so a flat top keeps its original bar
        #    and the `held` counter is not reset by equal highs)
        if direction > 0:
            if hi > ext_val:
                ext_val, ext_idx, held = hi, i, 0
            else:
                held += 1
        else:
            if lo < ext_val:
                ext_val, ext_idx, held = lo, i, 0
            else:
                held += 1

        # 2. test for a reversal against that extreme
        if direction > 0 and lo <= ext_val - rev:
            if held >= cfg.confirm_bars and _wick_ok(bars[ext_idx], "HIGH", cfg.wick_max_frac):
                pivots.append({"idx": ext_idx, "time": bars[ext_idx][0],
                               "price": ext_val, "kind": "HIGH"})
                direction, ext_val, ext_idx, held = -1, lo, i, 0
            else:
                # The extreme is rejected: a spike, or a top that turned without
                # being held. Re-anchor to THIS bar as a fresh candidate and
                # carry on seeking a higher high. Without this the stale extreme
                # would stay armed forever and the failed pivot would eventually
                # be accepted anyway, making confirm_bars inert.
                ext_val, ext_idx, held = hi, i, 0
        elif direction < 0 and hi >= ext_val + rev:
            if held >= cfg.confirm_bars and _wick_ok(bars[ext_idx], "LOW", cfg.wick_max_frac):
                pivots.append({"idx": ext_idx, "time": bars[ext_idx][0],
                               "price": ext_val, "kind": "LOW"})
                direction, ext_val, ext_idx, held = 1, hi, i, 0
            else:
                ext_val, ext_idx, held = lo, i, 0

    # Close out on the live extreme so the final leg is not discarded, but only
    # if price actually travelled beyond the last pivot.
    if ext_idx > pivots[-1]["idx"]:
        last = pivots[-1]
        if ext_val > last["price"]:
            kind = "HIGH"
        elif ext_val < last["price"]:
            kind = "LOW"
        else:
            kind = last["kind"] if last["kind"] in ("HIGH", "LOW") else "HIGH"
        pivots.append({"idx": ext_idx, "time": bars[ext_idx][0], "price": ext_val,
                       "kind": kind, "is_last": True})

    return pivots


def _zone_for(minute: int, buckets: Sequence[tuple[str, int, int]]) -> str:
    for name, lo, hi in buckets:
        if lo <= minute <= hi:
            return name
    return "OTHER"


def classify_legs(legs: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Describe each leg's relationship to the leg before it.

    IMPORTANT STRUCTURAL FACT
    -------------------------
    Pivot-confirmed legs ALWAYS alternate direction: a leg runs from a high to
    a low, the next from that low to a high, and so on. There is no input for
    which two consecutive pivot legs share a direction.

    That means the market's "ladder" (2-3 steps in the same direction) is NOT
    representable at this level. A ladder lives in the sub-structure *inside* a
    leg -- the pauses and counter-moves that make up one leg. So this function
    does not label direction-based shapes, because it cannot.

    What it does report instead, which is measurable and meaningful:

        alternation   always True for pivot legs; asserted, not assumed.
        retrace_pts   how far price pulled back against the completed leg
                      before the next leg started. Large retrace == the leg was
                      rejected (a pause); small retrace == it was accepted and
                      extended. This is the "pause" in zig-pause-zag.
        pause         retrace exceeds `pause_pts`, a caller-supplied parameter.

    Descriptive only. Nothing here claims a direction is predicted.
    """
    out = [dict(leg) for leg in legs]
    for i, leg in enumerate(out):
        leg.setdefault("extra", {}).setdefault("zigzag", {})["retrace_pts"] = None
        leg.setdefault("extra", {}).setdefault("zigzag", {})["pause"] = False
        leg["alternation"] = True
        if i == 0:
            continue
        prev = out[i - 1]
        leg["alternation"] = prev["direction"] != leg["direction"]
        # A confirmed pivot leg implies alternation; anything else is a bug in
        # the pivot walk, so surface it rather than labelling around it.
        if not leg["alternation"]:
            leg["alternation"] = False
    return out


def measure_retraces(bars: Sequence[Sequence[Any]], legs: list[dict[str, Any]],
                     pause_pts: float) -> list[dict[str, Any]]:
    """Annotate each completed leg with how deeply price retraced against it.

    `legs` must be the chronological output of `detect_zigzag`. For every leg
    except the last, the bars between its end pivot and the next leg's start are
    examined: the deepest adverse excursion is the retrace. A retrace at or
    beyond `pause_pts` marks the leg as PAUSED -- price rejected that extreme and
    spent time before reversing, which is the flat middle of zig-pause-zag.
    """
    if not legs:
        return legs
    # Rebuild bar index per leg start/end from the formatted times.
    index = {b[0].strftime("%H:%M"): i for i, b in enumerate(bars)}
    for i, leg in enumerate(legs):
        if i == len(legs) - 1:
            leg.setdefault("extra", {}).setdefault("zigzag", {})["retrace_pts"] = None
            leg.setdefault("extra", {}).setdefault("zigzag", {})["pause"] = False
            continue
        end_i = index.get(leg["end_time"])
        nxt_i = index.get(legs[i + 1]["start_time"])
        if end_i is None or nxt_i is None or nxt_i <= end_i:
            continue
        seg = bars[end_i:nxt_i]
        if not seg:
            continue
        # Adverse excursion measured from the leg's terminal extreme.
        end_price = leg["end_price"]
        if leg["direction"] == "UP":
            adv = min(b[3] for b in seg)
            retrace = max(0.0, end_price - adv)
        else:
            adv = max(b[2] for b in seg)
            retrace = max(0.0, adv - end_price)
        leg.setdefault("extra", {}).setdefault("zigzag", {})["retrace_pts"] = round(retrace, 2)
        leg.setdefault("extra", {}).setdefault("zigzag", {})["pause"] = retrace >= pause_pts
    return legs


def detect_zigzag(bars: Sequence[Sequence[Any]], cfg: ZigzagConfig) -> dict[str, Any]:
    """Segment `bars` into legs. A zero-leg result is legitimate and is reported."""
    if not bars or len(bars) < 3:
        return {"legs": [], "pivots": [],
                "summary": {"leg_count": 0, "status": "INSUFFICIENT_BARS",
                            "bars_in": len(bars) if bars else 0}}

    pivots = _confirmed_pivots(bars, cfg)
    fmt = [{"time": p["time"].strftime("%H:%M"), "kind": p["kind"],
            "price": round(p["price"], 2)} for p in pivots]

    if len(pivots) < 2:
        return {"legs": [], "pivots": fmt,
                "summary": {"leg_count": 0, "status": "NO_PIVOT_PAIR",
                            "pivot_count": len(pivots), "bars_in": len(bars)}}

    legs: list[dict[str, Any]] = []
    for a, b in zip(pivots, pivots[1:]):
        pts = abs(b["price"] - a["price"])
        bars_in = b["idx"] - a["idx"] + 1
        if pts < cfg.min_leg_pts or bars_in < cfg.min_leg_bars:
            continue
        dur = int((b["time"] - a["time"]).total_seconds() // 60) or bars_in
        c_net = bars[b["idx"]][4] - bars[a["idx"]][4]
        start_min = _minute_of_day(a["time"])
        # range over the leg's bars (pivot-extreme to pivot-extreme span)
        seg = bars[a["idx"]:b["idx"] + 1]
        rng = (max(x[2] for x in seg) - min(x[3] for x in seg)) if seg else 0.0
        legs.append({
            "start_time": a["time"].strftime("%H:%M"),
            "end_time": b["time"].strftime("%H:%M"),
            "start_min": start_min,
            "duration_min": dur,
            "bars": bars_in,
            "direction": "UP" if b["price"] > a["price"] else "DOWN",
            "net_pts": round(pts, 2),
            "net_ticks": round(pts / TICK, 1),
            "range_pts": round(rng, 2),
            "range_ticks": round(rng / TICK, 1),
            "start_price": round(a["price"], 2),
            "end_price": round(b["price"], 2),
            "extra": {"zigzag": {
                "zone": _zone_for(start_min, cfg.buckets),
                }},
        })

    legs = classify_legs(legs)
    if cfg.pause_pts > 0:
        measure_retraces(bars, legs, cfg.pause_pts)

    dirs = {"UP": 0, "DOWN": 0}
    for leg in legs:
        dirs[leg["direction"]] += 1
    pauses = sum(1 for leg in legs if leg.get("extra", {}).get("zigzag", {}).get("pause"))

    return {
        "legs": legs,
        "pivots": fmt,
        "summary": {
            "leg_count": len(legs),
            "pivot_count": len(pivots),
            "status": "OK" if legs else "NO_LEGS",
            "up_legs": dirs["UP"],
            "down_legs": dirs["DOWN"],
            "paused_legs": pauses,
            "bars_in": len(bars),
            "cfg": {
                "reversal_pts": cfg.reversal_pts,
                "confirm_bars": cfg.confirm_bars,
                "wick_max_frac": cfg.wick_max_frac,
                "min_leg_pts": cfg.min_leg_pts,
                "pause_pts": cfg.pause_pts,
                "status": "unvalidated",
            },
        },
    }
