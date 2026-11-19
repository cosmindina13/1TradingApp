"""SMC-defined structures: legs, boxes, ladders, direction.

WHY THIS EXISTS. The section had two filters that worked and disagreed: the
atom census (retrospective, too fine - 1.38 bars/segment, ~6% of its shapes
named) and SMC/pyvsmc (a causal verdict, coarse, survived the noise). The user
ruled (2026-09-29):

  * SMC is the authority on STRUCTURE. It may be imprecise in the middle of a
    move, but that does not matter - the only question that survives is
    "was a real drop registered, or was it noise we should not care about".
  * A structure is only worth naming when it is big enough to be a major
    event. Micro-movements are never named and never validated: they do not
    repeat at the same place at the same time, so there is nothing to check.
  * The two numbers that matter per event are therefore:
        - event LENGTH (bars)
        - value LOST versus the INITIAL leg that initiated the event
  * Ladders are not a top-level label. Individual steps are detected, so the
    staircase is a count, not a shape.

DESIGN. Everything is a percentage OF THE EVENT'S OWN INITIAL LEG, never of
price and never an absolute point threshold. That is what makes one tool work
on a violent day (Aug-18, 9.00pt median bar) and a quiet one (Aug-14, 5.62pt)
without retuning.

CLOCK-FREE. This module knows nothing about 11:00. Windows come from the
caller. A later section reuses it unchanged.

NO CLOCK, NO VOLUME. pyvsmc is pure price geometry. The only judgement added
here is the BOX_PCT ladder, and it is published as a ladder, never as one
chosen value.
"""

from __future__ import annotations

from typing import Any, Sequence

B_TIME, B_OPEN, B_HIGH, B_LOW, B_CLOSE = 0, 1, 2, 3, 4

from .structure import TICK  # NQ tick size, for net_ticks/range_ticks

#: A retrace at or above this share of the initiating leg is a BOX (a
#: registered give-back). Published as a ladder; see `BOX_PCT_LADDER`.
BOX_PCT_LADDER = (33.0, 50.0, 67.0, 80.0)

#: Minimum length, in bars, for a leg to be reported as a structure at all.
#: Below this the "structure" is a micro-movement and is deliberately not
#: named - it would not repeat at the same place and time, so there is
#: nothing to validate. A zero is still a result: legs under the floor are
#: counted in `sub_floor_legs`, never deleted.
MIN_LEG_BARS = 2

#: A leg must also be worth a share of the window's own range to count.
LEG_RANGE_FRAC = 0.10

#: A counter-leg at or below this share of its neighbours' leg size is a
#: PAUSE between staircase steps, not a real turn. Published as a ladder in
#: the report; 0.60 is mid-range, not an edge.
COUNTER_LEG_FRAC = 0.60
COUNTER_LEG_LADDER = (0.40, 0.50, 0.60, 0.75)


# Structure labels
V = "V"                 # opposite leg, retrace under the box threshold
BOX = "BOX"             # retrace at/above the box threshold
LADDER_STEP = "LADDER"  # same direction as the leg before it -> a step


def _hm(ts: Any) -> str:
    return str(ts)[11:16]


def _pivots(bars: Sequence[Sequence[Any]], window: int) -> list[int]:
    """Merged, alternating swing highs and lows, in time order.

    pyvsmc gives swing highs and swing lows as two index lists. A leg is the
    span between consecutive ALTERNATING pivots, so the two lists are merged
    and any pivot that would break alternation is dropped in favour of the
    one further from the previous accepted pivot. Ties in time resolve to the
    earlier index, which is deterministic.
    """
    from shared.smc_pyvsmc_package import swings
    sw = swings(bars, window=window)
    highs = list(sw.get("swing_high", []))
    lows = list(sw.get("swing_low", []))
    cand = sorted([(i, "HIGH") for i in highs] + [(i, "LOW") for i in lows],
                  key=lambda t: (t[0], 0 if t[1] == "LOW" else 1))
    out: list[tuple[int, str]] = []
    for i, kind in cand:
        if not out:
            out.append((i, kind))
            continue
        if out[-1][1] == kind:
            # same kind twice in a row: keep whichever is the more extreme
            prev_i = out[-1][0]
            better = (bars[i][B_HIGH] > bars[prev_i][B_HIGH]) if kind == "HIGH" \
                else (bars[i][B_LOW] < bars[prev_i][B_LOW])
            if better:
                out[-1] = (i, kind)
        else:
            out.append((i, kind))
    return out


def build_legs(bars: Sequence[Sequence[Any]], window: int = 2) -> list[dict[str, Any]]:
    """Consecutive alternating pivots -> legs, measured extreme to extreme.

    Leg size is anchor-extreme to anchor-extreme, never close-to-close
    (`PLAN.md` 7c): a bar that spikes and closes where it started has zero
    close displacement but a real excursion, and close-to-close legs came
    out with a median size of 0.0pt.
    """
    piv = _pivots(bars, window)
    if len(piv) < 2:
        return []
    lo = min(bars[i][B_LOW] for i, _ in piv)
    hi = max(bars[i][B_HIGH] for i, _ in piv)
    span = (hi - lo) or 1.0

    legs: list[dict[str, Any]] = []
    for (i0, k0), (i1, k1) in zip(piv, piv[1:]):
        if i1 == i0:
            continue
        a, b = bars[i0], bars[i1]
        if k0 == "LOW":
            start_p, end_p, direction = a[B_LOW], b[B_HIGH], "UP"
        else:
            start_p, end_p, direction = a[B_HIGH], b[B_LOW], "DOWN"
        pts = abs(end_p - start_p)
        legs.append({
            "start_idx": i0, "end_idx": i1,
            "start_time": a[B_TIME], "end_time": b[B_TIME],
            "start_hm": _hm(a[B_TIME]), "end_hm": _hm(b[B_TIME]),
            "direction": direction,
            "start_price": round(start_p, 2), "end_price": round(end_p, 2),
            "net_pts": round(pts, 2),                       # canonical name
            "pts": round(pts, 2),                         # back-compat alias
            "net_ticks": round(pts / TICK, 1),
            "range_pts": round(max(bars[k][B_HIGH] for k in range(i0, i1 + 1))
                               - min(bars[k][B_LOW] for k in range(i0, i1 + 1)), 2),
            "bars": i1 - i0 + 1,
            "duration_min": int((b[B_TIME] - a[B_TIME]).total_seconds() // 60)
                            or (i1 - i0),
            "extra": {"smc_events": {
                "pct_of_window_range": round(100.0 * pts / span, 1),
                "start_price": round(start_p, 2), "end_price": round(end_p, 2),
            }},
        })
        # range_ticks derived after (needs range_pts)
        legs[-1]["range_ticks"] = round(legs[-1]["range_pts"] / TICK, 1)
    return legs


def _verdicts(bars: Sequence[Sequence[Any]], window: int) -> dict[int, dict[str, Any]]:
    """SMC BOS/CHOCH events, keyed by the bar index they happened on.

    The KEY is the break bar, which is the only causal signal in the section:
    every other tool here describes a stretch of bars after the fact.
    """
    from shared.smc_pyvsmc_package import structure_breaks
    st = structure_breaks(bars, window=window)
    out: dict[int, dict[str, Any]] = {}
    for kind in ("bos_bullish", "bos_bearish", "choch_bullish", "choch_bearish"):
        for i in st.get(kind, []):
            lvl = st.get("bos_level" if kind.startswith("bos") else "choch_level",
                         [None] * len(bars))
            out[i] = {
                "kind": kind,
                "continued": kind.startswith("bos"),
                "direction": "UP" if kind.endswith("bullish") else "DOWN",
                "level": round(lvl[i], 2) if i < len(lvl)
                and isinstance(lvl[i], (int, float)) else None,
            }
    return out


def retrace(bars: Sequence[Sequence[Any]], leg: dict[str, Any],
            stop_idx: int) -> dict[str, Any]:
    """Adverse excursion from the leg's END extreme, up to the next pivot.

    This is the "value lost compared to the initial leg" measurement. It is
    reported as POINTS and as a PERCENT OF THE LEG, never as a percent of
    price - a 30,000 index and a 5,000 one are not comparable that way.
    """
    end_p = leg["end_price"]
    up = leg["direction"] == "UP"
    # START AFTER the leg's end bar. The end bar IS the extreme that
    # defined the leg, so including its own low/high counted the leg's
    # defining excursion as give-back - a 20pt leg ending at 120 whose end
    # bar opened at 100 measured 100% retraced instead of the real 75%.
    lo_i = leg["end_idx"] + 1
    hi_i = max(lo_i, min(stop_idx, len(bars) - 1))
    worst, worst_i = 0.0, leg["end_idx"]
    for i in range(lo_i, hi_i + 1):
        adverse = (end_p - bars[i][B_LOW]) if up else (bars[i][B_HIGH] - end_p)
        if adverse > worst:
            worst, worst_i = adverse, i
    leg_pts = leg.get("net_pts") or leg.get("pts") or 0.0
    return {
        "retraced_pts": round(worst, 2),
        "retraced_pct_of_leg": round(100.0 * worst / leg_pts, 1) if leg_pts else None,
        "retraced_at": bars[worst_i][B_TIME] if 0 <= worst_i < len(bars) else None,
        "retraced_at_hm": _hm(bars[worst_i][B_TIME]) if 0 <= worst_i < len(bars) else None,
        "bars_to_retrace": worst_i - leg["end_idx"],
    }


def classify(leg: dict[str, Any], nxt: dict[str, Any] | None,
             ret: dict[str, Any], box_pct: float) -> str:
    """The structure name. Magnitude's ONLY job is BOX-vs-V.

    A V and a LADDER step are NOT separated by size - they are separated by
    structure, which costs no threshold at all:
        V           = the next leg is the OPPOSITE direction
        LADDER step = the next leg is the SAME direction (a staircase step)
        BOX         = the give-back is REGISTERED and at/above `box_pct`
                       of the leg that initiated it

    BOX is tested first because a V that gave most of itself back is more
    informative described as a box: the retracement is the finding.
    """
    pct = ret.get("retraced_pct_of_leg")
    if pct is not None and pct >= box_pct:
        return BOX
    if nxt is None:
        return BOX if pct is not None and pct >= box_pct else V
    return V if nxt["direction"] != leg["direction"] else LADDER_STEP


def market_direction(legs: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Net direction of the window, in POINTS and in leg count.

    Reported both ways because they can disagree: a market can have more up
    legs and still finish lower. Neither number is a verdict on its own.
    """
    up = [l for l in legs if l["direction"] == "UP"]
    dn = [l for l in legs if l["direction"] == "DOWN"]
    up_pts = sum(l.get("net_pts") or l.get("pts") or 0.0 for l in up)
    dn_pts = sum(l.get("net_pts") or l.get("pts") or 0.0 for l in dn)
    net = up_pts - dn_pts
    if net == 0:
        label = "FLAT"
    elif net > 0:
        label = "UP"
    else:
        label = "DOWN"
    return {
        "direction": label,
        "up_legs": len(up), "down_legs": len(dn), "total_legs": len(legs),
        "up_pts": round(up_pts, 2), "down_pts": round(dn_pts, 2),
        "net_pts": round(net, 2),
        "leg_count_direction": "UP" if len(up) > len(dn)
                               else ("DOWN" if len(dn) > len(up) else "FLAT"),
    }


def ladder_count(structures: Sequence[dict[str, Any]],
                 counter_frac: float | None = None) -> dict[str, Any]:
    """Ladders are a COUNT of same-direction steps, not a named shape.

    THE TRAP, and it is structural, not a threshold. Consecutive pivot legs
    ALWAYS alternate direction by construction - that is what a pivot is. So
    "two consecutive legs in the same direction" can never fire, and a naive
    version of this function returns 0 forever. That is exactly why
    "ladder / wave as a top-level label on pivot legs" sits in the section's
    REJECTED table.

    A staircase step is therefore a same-direction leg whose INTERVENING
    counter-leg is small: up, small down, up. Progress is measured on the
    same-direction legs only, and the counter-leg's size decides whether it
    was a step or a real turn. The yardstick is the event's own leg scale,
    never an absolute point threshold, so it survives a quiet day.
    """
    cf = COUNTER_LEG_FRAC if counter_frac is None else counter_frac
    legs = [s.get("leg", {}) for s in structures]
    best = cur = 0
    prog_dir = None          # direction of PROGRESS, not of the last leg
    run_pts = 0.0
    pending = False          # a small counter-leg was seen: the next
                             # same-direction leg is ANOTHER STEP
    for lg in legs:
        if not lg:
            continue
        pts = abs(lg.get("net_pts") or lg.get("pts") or 0.0)
        d = lg.get("direction")
        if d == prog_dir:
            # A leg in the progress direction. `pending` says whether a small
            # counter-leg intervened, which is what makes this a NEW STEP
            # rather than more of the same one. Without the pending flag the
            # counter-leg was detected and then silently discarded, so a real
            # staircase counted as 1 step.
            if pending:
                cur += 1
                pending = False
            else:
                cur = max(1, cur)
            run_pts += pts
        elif prog_dir is not None:
            # Counter-leg. It is a PAUSE if it is small next to the step it
            # interrupts, in which case the next progress leg counts again.
            nxt = next((x for x in legs[legs.index(lg) + 1:]
                        if x.get("direction") == prog_dir), None)
            scale = max(pts, abs(nxt.get("net_pts") or nxt.get("pts") or 0.0) if nxt else 0.0, 1e-9)
            if pts / scale <= cf:
                pending = True
            else:
                cur, prog_dir, run_pts, pending = 1, d, pts, False
        else:
            cur, prog_dir, run_pts, pending = 1, d, pts, False
        best = max(best, cur)
    return {"max_same_direction_steps": best,
            "is_ladder": best >= 3,
            "counter_leg_frac": cf,
            "run_pts": round(run_pts, 2),
            "note": "a ladder is a count of steps, not a top-level label"}



def analyse(bars: Sequence[Sequence[Any]], window: int = 2,
            box_pct: float = 50.0) -> dict[str, Any]:
    """Full record for one window. One box threshold, published as a ladder."""
    if not bars:
        return {"status": "NO_DATA", "graded": False}
    legs = build_legs(bars, window=window)
    verd = _verdicts(bars, window=window)
    if not legs:
        return {"status": "NO_LEGS", "graded": False, "window": window,
                "bars": len(bars)}

    structures, sub_floor = [], 0
    for n, leg in enumerate(legs):
        nxt = legs[n + 1] if n + 1 < len(legs) else None
        stop = nxt["start_idx"] if nxt else len(bars) - 1
        ret = retrace(bars, leg, stop)
        v = verd.get(leg["end_idx"])
        named = (leg["bars"] >= MIN_LEG_BARS
                 and leg.get("extra", {}).get("smc_events", {}).get("pct_of_window_range", 0) >= LEG_RANGE_FRAC * 100)
        if not named:
            sub_floor += 1
        structures.append({
            "leg": {**leg, "structure": classify(leg, nxt, ret, box_pct),
                    "named": named},
            "verdict": v,
            "retrace": ret,
        })

    named = [s for s in structures if s["leg"]["named"]]
    boxes = [s for s in named if s["leg"]["structure"] == BOX]
    vs = [s for s in named if s["leg"]["structure"] == V]

    ev_lengths = [s["leg"]["bars"] for s in boxes] or [s["leg"]["bars"] for s in named]
    lost = [s["retrace"]["retraced_pct_of_leg"] for s in boxes
            if s["retrace"]["retraced_pct_of_leg"] is not None]

    def _med(xs):
        xs = [x for x in xs if x is not None]
        if not xs:
            return None
        s = sorted(xs)
        n = len(s)
        return round((s[n // 2 - 1] + s[n // 2]) / 2 if n % 2 == 0 else s[n // 2], 1)

    return {
        "status": "OK", "graded": True,
        "window": window, "box_pct": box_pct,
        "bars": len(bars),
        "direction": market_direction([s["leg"] for s in named] or legs),
        "ladder": ladder_count(named),
        "counts": {
            "legs": len(legs), "named_legs": len(named),
            "sub_floor_legs": sub_floor,
            "box": len(boxes), "v": len(vs),
            "ladder_steps": sum(1 for s in named
                                if s["leg"]["structure"] == LADDER_STEP),
            "verdicts": len(verd),
            "bos": sum(1 for v in verd.values() if v["continued"]),
            "choch": sum(1 for v in verd.values() if not v["continued"]),
        },
        "boxes": [
            {"start_hm": s["leg"]["start_hm"], "end_hm": s["leg"]["end_hm"],
             "direction": s["leg"]["direction"],
             "event_bars": s["leg"]["bars"],
             "initial_leg_pts": s["leg"].get("net_pts") or s["leg"].get("pts"),
             "lost_pts": s["retrace"]["retraced_pts"],
             "lost_pct_of_leg": s["retrace"]["retraced_pct_of_leg"],
             "lost_at": s["retrace"]["retraced_at_hm"],
             "verdict": (s["verdict"] or {}).get("kind"),
             # Band-height geometry, lifted from the retired band-box
             # (shared/structure.detect_boxes, 2026-11-18). The retrace box
             # gives retrace DEPTH; this gives the rectangle's SIZE: the
             # high-low span across the leg's own bars, plus floor/top.
             "box_height_pt": (round(
                 max(b[B_HIGH] for b in bars[s["leg"]["start_idx"]:s["leg"]["end_idx"] + 1])
                 - min(b[B_LOW] for b in bars[s["leg"]["start_idx"]:s["leg"]["end_idx"] + 1]),
                 1) if s["leg"]["end_idx"] >= s["leg"]["start_idx"] else None),
             "box_floor": (round(
                 min(b[B_LOW] for b in bars[s["leg"]["start_idx"]:s["leg"]["end_idx"] + 1]),
                 2) if s["leg"]["end_idx"] >= s["leg"]["start_idx"] else None),
             "box_top": (round(
                 max(b[B_HIGH] for b in bars[s["leg"]["start_idx"]:s["leg"]["end_idx"] + 1]),
                 2) if s["leg"]["end_idx"] >= s["leg"]["start_idx"] else None)}
            for s in boxes],
        "median_event_bars": _med(ev_lengths),
        "median_lost_pct": _med(lost),
        "structures": structures,
    }
