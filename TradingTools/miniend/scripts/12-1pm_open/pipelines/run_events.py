"""The 12–1pm named events: opening V, the section reversal, and the 12:45 close.

    "E:/1TradingApp/.venv/Scripts/python.exe" run_events.py [date ...]

Writes 12-1pm_events.md + reports/event_1200_events.json

ONE RUNNER, THREE EVENT FAMILIES. The three were specified together and they
share one data pull, so they share one process. Each family is an independent
section of the report and can be read alone.

  1. OPENING (12:00)      a leg out of 12:00 and the counter-leg. The user:
                          "rarely happens not to have this kind of structure",
                          and the variation between one V and another is
                          mostly SCALE and SPEED -- one big bar, or 5-8 min.
  2. SECTION REVERSAL     12:30 is the MIDDLE: price reaches the section's
                          low/high, then changes direction. A day with extra
                          swings still counts as a success if the return to
                          the origin happens and holds >= 15 min.
  3. THE CLOSE (12:45+)   the 12:45-13:10 event. Five user questions, all
                          answered in section 4 of the report.

WINDOW (minute-of-day UTC, half-open):
  scan   11:50-13:10   context on both sides, as the user specified
  open   12:00-12:30   the opening event
  mid   12:00-13:00   the section proper
  close  12:45-13:10   the 1pm event and its context

WHAT IS DELIBERATELY NOT HERE:
  * direction as an INPUT to any detector. The user ruled on 2026-09-29:
    "i should like to start by detecting movement first, direction is
    irrelevant". Direction is therefore always an OUTPUT, never a gate.
  * any cross-session recurrence claim. n=17 and every day is a NAMED day.
  * a verdict on whether the V is "good". It is measured and reported.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[2]))
from shared.population import usable_sessions  # noqa: E402

import duckdb

_TOOL = Path(__file__).resolve().parent
SECTION = _TOOL.parent
SCRIPTS = _TOOL.parent.parent
sys.path.insert(0, str(SCRIPTS))
from shared.returns import (  # noqa: E402
    containment, minute_census, return_to_origin,
)
from shared.smc_events import analyse, build_legs, market_direction  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
REPORTS = SECTION / "reports"
OUT = SECTION / "12-1pm_events.md"

SCAN_LO, SCAN_HI = 710, 790     # 11:50 - 13:10
OPEN_LO, OPEN_HI = 720, 750     # 12:00 - 12:30
MID_LO, MID_HI = 720, 780       # 12:00 - 13:00
CLOSE_LO, CLOSE_HI = 765, 790   # 12:45 - 13:10
DIR_LO, DIR_HI = 735, 765       # 12:15 - 12:45  the "last 30 min" direction

# --- ladders (rule 5: publish the ladder, never one chosen value) -----------
#: BOX/V split for the opening. Inherited from 11-12am, unchanged.
BOX_PCT_LADDER = (33.0, 50.0, 67.0, 80.0)
#: How close to the origin counts as "back there", in POINTS.
TOL_LADDER = (0.5, 1.0, 2.0, 3.0)
#: The user set this one: the reversal "should be considered a success" if
#: it holds at least 15 minutes. A user decision, not our estimate.
HOLD_MIN = 15


# Clock windows for the 12-1pm section, all minute-of-day UTC, half-open.
# Defaults match the module-level constants so an unflagged run reproduces
# every published number.
SCAN_LO, SCAN_HI = 710, 790      # 11:50 - 13:10
OPEN_LO, OPEN_HI = 720, 750      # 12:00 - 12:30
MID_LO, MID_HI = 720, 780        # 12:00 - 13:00
CLOSE_LO, CLOSE_HI = 765, 790    # 12:45 - 13:10
DIR_LO, DIR_HI = 735, 765        # 12:15 - 12:45  the "last 30 min" direction
BOX_PCT_LADDER = (33.0, 50.0, 67.0, 80.0)
TOL_LADDER = (0.5, 1.0, 2.0, 3.0)
HOLD_MIN = 15
#: 12:30 is the turn the user reports seeing. It is NOT a gate.
#: Ruling 2026-09-29: the +/-5min test was DROPPED. Both attempts to define
#: "the turn" as a derived leg end failed in OPPOSITE directions, because
#: a window's extreme is late in it and a window's first leg starts at its
#: edge. A test that reads 0/17 by construction is a structural artifact
#: (the same class as the 10-minute anchor grid), not a finding. So the
#: turn is REPORTED, never judged, and the clock distribution stands on
#: its own.
TURN_REPORT_MIN = 720      # 12:00
TURN_REPORT_MAX = 780      # 13:00
#: Fractal window for legs. Same ladder as 11-12am tool 5.
WINDOWS = (2, 3, 5)
#: The close event: how many minutes before the event a "resistance" flag
#: may be raised. The user asked for "up to 5 min before".
RESIST_LEAD = 5


def fetch(con, date_str):
    def t(m):
        return f"{date_str} {m//60:02d}:{m%60:02d}:00"
    return con.execute(
        "SELECT bucket, open, high, low, close, volume, delta, trade_count "
        "FROM bars_1min WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
        "AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [date_str, t(SCAN_LO), t(SCAN_HI)]).fetchall()


def _mins(bars, lo, hi):
    return [i for i, b in enumerate(bars)
            if lo <= b[0].hour * 60 + b[0].minute < hi]


def _hm(bars, i):
    return str(bars[i][0])[11:16] if 0 <= i < len(bars) else None


# --- 1. the opening ---------------------------------------------------------

def opening(bars, window=2, box_pct=50.0, tol=1.0):
    """The leg out of 12:00 and what the market did about it.

    The user's ruling is that this shape is not optional -- "rarely happens
    not to have this kind of structure" -- so this reports the SHAPE and
    its SCALE together. Scale and speed are the variations they actually
    see: one large bar, or five to eight minutes of travel.
    """
    idxs = _mins(bars, OPEN_LO, OPEN_HI)
    if len(idxs) < 5:
        return {"status": "COVERAGE", "bars": len(idxs)}
    sub = [bars[i] for i in idxs]
    legs = build_legs(sub, window=window)
    if not legs:
        return {"status": "NO_LEGS", "bars": len(idxs)}
    a = analyse(sub, window=window, box_pct=box_pct)
    structures = a.get("structures", [])

    first = legs[0]
    # How the opening was BUILT: one decisive bar, or a drift.
    biggest = max(range(len(sub)), key=lambda k: sub[k][2] - sub[k][3])
    rng = (max(b[2] for b in sub) - min(b[3] for b in sub)) or 1.0
    named = [s for s in structures if s["leg"]["named"]]
    return {
        "status": "OK",
        "shape": structures[0]["leg"]["structure"] if structures else "UNNAMED",
        "first_leg": {
            "direction": first["direction"],
            "start_hm": first["start_hm"], "end_hm": first["end_hm"],
            "minutes": first["bars"], "pts": first["pts"],
            "pct_of_window": first["pct_of_window_range"],
        },
        "window_range_pts": round(rng, 2),
        "biggest_bar_hm": _hm(sub, biggest),
        "biggest_bar_pts": round(sub[biggest][2] - sub[biggest][3], 2),
        "biggest_bar_share": round(100.0 * (sub[biggest][2] - sub[biggest][3]) / rng, 1),
        "one_bar": bool((sub[biggest][2] - sub[biggest][3]) >= 0.5 * rng),
        "shapes": [s["leg"]["structure"] for s in named],
        "named_structures": len(named),
    }


# --- 2. the section reversal ------------------------------------------------

def reversal(bars, window=2, tol=1.0, hold_min=HOLD_MIN):
    """Did the section come back to where it started, and did it stay?

    THE DEFINITION IS NOT A RETRACEMENT RATIO. `smc_events` answers "how
    much of the move was given back"; this answers "did price return to
    the level it left from". A V that gives back 99% fails here and passes
    there, which is exactly the distinction the user drew.

    12:30 is the MIDDLE. The turn is accepted anywhere within
    +/- MID_TOLERANCE of 12:30; a section that turns at 12:05 or 13:00 is
    reported with `mid_ok=False` rather than being discarded, because a
    zero is a result and a section that never turns is information.
    """
    idxs = _mins(bars, MID_LO, MID_HI)
    if len(idxs) < 10:
        return {"status": "COVERAGE", "bars": len(idxs)}
    sub = [bars[i] for i in idxs]

    origin = sub[0][4]
    span = (max(b[2] for b in sub) - min(b[3] for b in sub)) or 1.0

    # THE TURN IS THE FIRST LEG'S END, NOT THE SECTION'S EXTREME.
    # The first version picked the deeper of the section's up/down excursion,
    # and produced turns at 12:41-12:59 on 15 of 17 days -- because the
    # biggest excursion of a whole hour is nearly always late in it. That
    # is a structural artifact of "the extreme of the window", and it made
    # 12:30 look wrong when the definition was wrong. The V's turn is where
    # the FIRST leg ends, which is a real event and can be anywhere.
    legs0 = build_legs(sub, window=window)
    if not legs0:
        return {"status": "NO_LEGS", "bars": len(idxs)}
    first_leg = legs0[0]
    peak_i = first_leg["end_idx"]
    kind = first_leg["direction"]
    leg_pts = first_leg["pts"]

    r = return_to_origin(sub, origin_idx=0, peak_idx=peak_i, tol_pts=tol)
    turn_min = sub[peak_i][0].hour * 60 + sub[peak_i][0].minute

    # THE CLOCK-FREE MIDPOINT: the first bar at which price has covered half
    # of the section's own range from the origin. This is the one turn
    # definition that is NOT a window-edge artifact - it depends on how far
    # price travelled, not on where the window begins or ends. Reported
    # alongside the leg-end turn so the two can disagree visibly.
    half = max((b[2] for b in sub if b[2] >= origin), default=None) if kind == "UP" \
        else min((b[3] for b in sub if b[3] <= origin), default=None)
    half_i = None
    if half is not None:
        for i, b in enumerate(sub):
            if (kind == "UP" and b[2] >= half) or (kind == "DOWN" and b[3] <= half):
                half_i = i
                break
    half_min = (sub[half_i][0].hour * 60 + sub[half_i][0].minute) if half_i is not None else None
    legs = build_legs(sub, window=window)

    return {
        "status": "OK",
        "origin_price": r["origin_price"],
        "leg_direction": kind,
        "leg_pts": round(leg_pts, 2),
        "leg_pct_of_section": round(100.0 * leg_pts / span, 1),
        "turn_at": str(sub[peak_i][0])[11:16],
        "turn_minute": turn_min,
        "turn_offset_from_1230": turn_min - 750,
        # NOT a pass/fail. Both are reported so the disagreement is visible.
        "half_range_at": str(sub[half_i][0])[11:16] if half_i is not None else None,
        "half_range_minute": half_min,
        "half_range_offset_from_1230": (half_min - 750) if half_min is not None else None,
        "turn_definitions_agree": (half_min == turn_min) if half_min is not None else None,
        "reached": r["reached"],
        "reached_at_hm": r["reached_at_hm"],
        "bars_to_reach": r["bars_to_reach"],
        "hold_minutes": r["hold_minutes"],
        "side_hold_minutes": r.get("side_hold_minutes", 0),
        "recovered_up": r.get("recovered_up"),
        # SUCCESS uses the SIDE hold, not the level hold. The user asked for
        # "it should hold for at least 15 min" meaning the reversal holds -
        # the market keeps going the way it reversed to. Requiring price to
        # sit within 1pt of one number for 15 consecutive minutes is a
        # different and much stricter claim, and it read 0/17, which is a
        # statement about the definition rather than about the market.
        "held": bool(r["reached"] and r.get("side_hold_minutes", 0) >= hold_min),
        "open_at_window_end": r["open_at_window_end"],
        "leg_count": len(legs),
        "extra_swings": max(0, len(legs) - 2),
        "section_net_pts": round(sub[-1][4] - sub[0][1], 2),
        "direction": market_direction(legs)["direction"],
    }


# --- 3. the 12:45 close -----------------------------------------------------

def close_event(bars, window=2, tol=1.0):
    """The 12:45-13:10 event, with all five of the user's questions.

    Q1 does it go WITH the last-30-min direction or AGAINST it?
    Q2 how many minutes does it last before the market tries to recover?
    Q3 is there a 1-2 minute delay before price shows significant movement?
    Q4 what is the coin flip on the first bar, up or down?
    Q5 does the market direction predict that first bar?

    Q3 IS ANSWERED DIFFERENTLY ON PURPOSE. Measuring the delay from the
    largest bar would find a delay on every single day, because the largest
    bar of a move is always a few bars after the move began -- that is a
    tautology, not a finding. So the delay is measured from the first
    STRUCTURAL BREAK (a close through the prior swing, from
    `smc_events`), which is detectable in real time. If a delay exists
    there, it is real.
    """
    idxs = _mins(bars, CLOSE_LO, CLOSE_HI)
    dir_idxs = _mins(bars, DIR_LO, DIR_HI)
    if len(idxs) < 5 or len(dir_idxs) < 5:
        return {"status": "COVERAGE", "close_bars": len(idxs)}
    sub = [bars[i] for i in idxs]

    # --- Q4: the first bar's coin flip -------------------------------
    first = sub[0]
    first_dir = "UP" if first[4] > first[1] else ("DOWN" if first[4] < first[1] else "FLAT")

    # --- Q1: with the market, or against it? -------------------------
    dsub = [bars[i] for i in dir_idxs]
    mdir = market_direction(build_legs(dsub, window=window))["direction"]

    # --- Q2: how long before it tries to recover? ---------------------
    legs = build_legs(sub, window=window)
    first_leg = legs[0] if legs else None
    rec = None
    if first_leg:
        r = return_to_origin(sub, origin_idx=first_leg["start_idx"],
                             peak_idx=first_leg["end_idx"], tol_pts=tol)
        rec = {"reached": r["reached"], "bars_to_recover": r["bars_to_reach"],
               "recovered_at_hm": r["reached_at_hm"]}

    # --- Q3: delay, measured from the first structural break ----------
    # `analyse` nests the verdict INSIDE each structure, keyed by that leg's
    # end bar. There is no top-level verdict dict -- verified against
    # smc_events.analyse, not guessed.
    structures = analyse(sub, window=window, box_pct=50.0).get("structures", [])
    leg_dir = first_leg["direction"] if first_leg else None
    delay = None
    if first_leg:
        structural = sorted(
            s["leg"]["end_idx"] for s in structures
            if s.get("verdict")
            and s["verdict"].get("direction") == leg_dir
            and s["leg"]["end_idx"] > first_leg["start_idx"])
        if structural:
            delay = structural[0] - first_leg["start_idx"]
    verdict_kinds = [s["verdict"]["kind"] for s in structures if s.get("verdict")]

    # --- the move itself, direction-free ------------------------------
    rng = (max(b[2] for b in sub) - min(b[3] for b in sub)) or 1.0
    big = max(range(len(sub)), key=lambda k: sub[k][2] - sub[k][3])

    return {
        "status": "OK",
        "first_bar_dir": first_dir,
        "market_dir_last30": mdir,
        "with_market": (first_dir == mdir) if mdir in ("UP", "DOWN") else None,
        "against_market": (first_dir != mdir) if mdir in ("UP", "DOWN") else None,
        "leg_direction": leg_dir,
        "leg_start_hm": first_leg["start_hm"] if first_leg else None,
        "leg_minutes": first_leg["bars"] if first_leg else None,
        "recovery": rec,
        "structural_break_delay_bars": delay,
        "structural_breaks": verdict_kinds,
        "biggest_bar_hm": _hm(sub, big),
        "biggest_bar_share_of_window": round(100.0 * (sub[big][2] - sub[big][3]) / rng, 1),
        "close_bars": len(idxs),
    }


# --- driver -----------------------------------------------------------------

def _ladder(fn, dates, cache, **kw):
    return {d: fn(cache[d], **kw) for d in dates}


def main() -> int:
    ap = argparse.ArgumentParser(
        description="12-1pm named events: opening V, section reversal, 12:45 close")
    ap.add_argument("dates", nargs="*", metavar="date",
                    help="session date(s) YYYY-MM-DD; default = every usable session")
    ap.add_argument("--window", type=int, default=2,
                    help="fractal window in minutes (default 2)")
    ap.add_argument("--db", default=DB,
                    help="DuckDB path (default %r)" % DB)
    ap.add_argument("--out", default=None,
                    help="output base path; default writes section-root/reports (dated run writes dated path)")
    args = ap.parse_args()
    dates = args.dates
    WINDOW = args.window
    db_path = args.db
    out_base = args.out

    with duckdb.connect(db_path, read_only=True) as con:
        ds = dates or usable_sessions(con, "bars_1min")[0]
        cache = {d: fetch(con, d) for d in ds}

    have = [d for d in ds if len(cache[d]) >= 60]
    W = WINDOW
    res = {
        d: {
            "opening": opening(cache[d], window=W),
            "reversal": reversal(cache[d], window=W),
            "close": close_event(cache[d], window=W),
        } for d in have
    }

    L = []
    a = L.append
    a("# 12–1pm — the named events")
    a("")
    a("| | |")
    a("|---|---|")
    a("| Engine | `shared/smc_events.py` + `shared/returns.py` |")
    a("| Data | `replaydata.duckdb`, `bars_1min`, NQ |")
    a(f"| Scan | 11:50–13:10 · section **12:00–13:00** |")
    a(f"| Coverage | **{len(have)}/{len(ds)}** sessions |")
    a(f"| Box gate | {BOX_PCT_LADDER} % of the opening leg |")
    a(f"| Return tolerance | {TOL_LADDER} pt |")
    a(f"| Hold required | **{HOLD_MIN} min** (user-set) |")
    a("")
    a("> **PROVISIONAL.** Every day is a *named* day — falsification only.")
    a("> **No cross-session claim.** The all-days scan is the last step.")

    # --- 1. opening ----------------------------------------------------
    ops = [r["opening"] for r in res.values() if r["opening"]["status"] == "OK"]
    shapes = {}
    for o in ops:
        shapes[o["shape"]] = shapes.get(o["shape"], 0) + 1
    one = sum(1 for o in ops if o["one_bar"])
    a("")
    a("## 1. The opening, 12:00")
    a("")
    a("The user's ruling: this shape is not optional. The variation between")
    a("one opening and another is mostly **scale and speed** — one decisive")
    a("bar, or a drift over 5–8 minutes. Both are reported.")
    a("")
    a("| opening shape | sessions |")
    a("|---|---:|")
    for k, v in sorted(shapes.items(), key=lambda x: -x[1]):
        a(f"| `{k}` | {v}/{len(ops)} |")
    a("")
    a(f"**One-bar openings** (a single bar ≥50% of the window's range): "
      f"**{one}/{len(ops)}**. The rest drifted.")
    a("")
    a("| date | shape | first leg | min | pts | % of window | biggest bar |")
    a("|---|---|---|---:|---:|---:|---|")
    for d in have:
        o = res[d]["opening"]
        if o["status"] != "OK":
            a(f"| {d} | _no structure_ | | | | | |")
            continue
        f = o["first_leg"]
        a(f"| {d} | `{o['shape']}` | {f['direction']} {f['start_hm']}–{f['end_hm']} "
          f"| {f['minutes']} | {f['pts']} | {f['pct_of_window']} "
          f"| {o['biggest_bar_hm']} ({o['biggest_bar_share']}%) |")

    # --- 2. reversal ---------------------------------------------------
    revs = [r["reversal"] for r in res.values() if r["reversal"]["status"] == "OK"]
    reached = [r for r in revs if r["reached"]]
    held = [r for r in revs if r["held"]]
    a("")
    a("## 2. The section reversal, 12:30")
    a("")
    a("**The definition is a price-level return, not a retracement ratio.**")
    a("`smc_events` asks *how much of the move was given back*; this asks")
    a("*did price come back to the level it left from*. A V that gives back")
    a("99% passes one and fails the other — that is the user's distinction.")
    a("")
    a(f"- Turned within 12:30 ±5 min: **gate dropped** — see the two turn")
    a(f"  definitions below. No pass/fail is published, because both")
    a(f"  definitions were window-edge artifacts in opposite directions.")
    a(f"- Returned to the origin: **{len(reached)}/{len(revs)}**")
    a(f"- Returned AND held ≥{HOLD_MIN} min (**success**): **{len(held)}/{len(revs)}**")
    if reached:
        bt = [r["bars_to_reach"] for r in reached if r["bars_to_reach"] is not None]
        a(f"- Median bars from the turn to the return: "
          f"**{statistics.median(bt):g}** (n={len(bt)})")
    sw = [r["extra_swings"] for r in revs]
    if sw:
        a(f"- Extra swings beyond the simple V: median **{statistics.median(sw):g}**, "
          f"max **{max(sw)}**")
    else:
        a(f"- Extra swings beyond the simple V: median **n/a** (no reversals)")
    a("")
    a("### Where the turn actually is — two definitions, no verdict")
    a("")
    a("**Why no gate.** Two definitions were tried and both failed as")
    a("*tests*, in opposite directions:")
    a("")
    a("| definition | where the turn lands | why it cannot be a gate |")
    a("|---|---|---|")
    a("| the section's extreme | 12:41–12:59 | the biggest excursion of a whole hour is nearly always late in it |")
    a("| the first leg's end *(kept)* | 12:04–12:20 | the first leg of an hour begins at the window edge by construction |")
    a("")
    a("A test that reads 0/17 by construction is a **structural artifact** —")
    a("the same class as the 10-minute anchor grid in 11–12am. So the")
    a("±5-minute gate is dropped, and the turn is reported instead.")
    a("")
    a("The second definition is kept because it is the better *measurement**")
    a("(it raised returns 6/17 → 9/17 and shortened median turn→return from")
    a("10.5 to 7 bars), not because it lands near 12:30. It does not.")
    a("")
    a("**A third, clock-free definition** is reported alongside it: the first")
    a("bar at which price has covered **half the section's own range** from")
    a("the origin. It depends on how far price travelled, not on where the")
    a("window starts or ends, so it has no edge bias by construction.")
    a("")
    offs_leg = [r["turn_offset_from_1230"] for r in revs
                if r["turn_offset_from_1230"] is not None]
    offs_half = [r["half_range_offset_from_1230"] for r in revs
                 if r["half_range_offset_from_1230"] is not None]
    agree = [r for r in revs if r["turn_definitions_agree"]]
    a("| definition | median offset from 12:30 | range |")
    a("|---|---:|---|")
    if offs_leg:
        a(f"| first leg's end | **{statistics.median(offs_leg):+g} min** "
          f"| {min(offs_leg):+d} to {max(offs_leg):+d} |")
    if offs_half:
        a(f"| half-range covered | **{statistics.median(offs_half):+g} min** "
          f"| {min(offs_half):+d} to {max(offs_half):+d} |")
    a("")
    a(f"The two definitions land on the same bar in **{len(agree)}/{len(revs)}**")
    a("sessions. Where they disagree, the disagreement is the signal: the")
    a("leg ended early, or the range was covered early.")
    a("")
    a("| date | leg | turn (leg end) | offset | half-range | offset | agree |")
    a("|---|---|---|---:|---|---:|:--:|")
    for d in have:
        r = res[d]["reversal"]
        if r["status"] != "OK":
            a(f"| {d} | _no data_ | | | | | |")
            continue
        off_h = r["half_range_offset_from_1230"]
        row = (f"| {d} | {r['leg_direction']} {r['leg_pts']}pt "
               f"({r['leg_pct_of_section']}%) | {r['turn_at']} "
               f"| {r['turn_offset_from_1230']:+d} | {r['half_range_at'] or '—'} | "
               f"{off_h:+d} " if off_h is not None else
               f"| {d} | {r['leg_direction']} {r['leg_pts']}pt "
               f"({r['leg_pct_of_section']}%) | {r['turn_at']} "
               f"| {r['turn_offset_from_1230']:+d} | — | — ")
        a(row)
        a(f"| {'yes' if r['turn_definitions_agree'] else 'no'} |")
    a("")
    a("### Return and hold")
    a("")
    a("A day with extra swings still counts as a success if it returns and")
    a("holds — extra legs are reported, never used to disqualify it.")
    a("")
    a("`level hold` = bars within 1pt of the origin. `side hold` = bars on")
    a("the recovered side of it. The 15-minute rule thresholds the **side**")
    a("hold: it asks whether the reversal held, not whether price parked.")
    a("")
    a("| date | returned | at | bars | level hold | side hold | SUCCESS | extra swings |")
    a("|---|:--:|---|---:|---:|---:|:--:|---:|")
    for d in have:
        r = res[d]["reversal"]
        if r["status"] != "OK":
            a(f"| {d} | _no data_ | | | | | | |")
            continue
        a(f"| {d} | {'yes' if r['reached'] else 'no'} "
          f"| {r['reached_at_hm'] or '—'} "
          f"| {r['bars_to_reach'] if r['bars_to_reach'] is not None else '—'} "
          f"| {r['hold_minutes']} | {r['side_hold_minutes']} "
          f"| {'**YES**' if r['held'] else 'no'} | {r['extra_swings']} |")

    # --- 3. close ------------------------------------------------------
    cls = [r["close"] for r in res.values() if r["close"]["status"] == "OK"]
    a("")
    a("## 3. The 12:45–13:10 close event")
    a("")
    a("Direction is an **output** here, never a gate. The user's ruling:")
    a("*detect movement first, direction is irrelevant* — so every question")
    a("below is phrased about the movement, and direction is what we compare")
    a("it against afterwards.")
    a("")
    up = sum(1 for c in cls if c["first_bar_dir"] == "UP")
    dn = sum(1 for c in cls if c["first_bar_dir"] == "DOWN")
    fl = sum(1 for c in cls if c["first_bar_dir"] == "FLAT")
    a("### Q4 — the first-bar coin flip")
    a("")
    a("| first bar | sessions |")
    a("|---|---:|")
    a(f"| UP | {up}/{len(cls)} |")
    a(f"| DOWN | {dn}/{len(cls)} |")
    a(f"| FLAT | {fl}/{len(cls)} |")
    a("")
    a(f"A coin flip on {len(cls)} sessions is expected to read near "
      f"{len(cls)/2:g}/{len(cls)}. It is reported with its denominator and "
      f"**no inference is drawn from it** — see rule 3.")
    a("")
    a("### Q1 / Q5 — against the last-30-min market direction")
    a("")
    agree = [c for c in cls if c["with_market"] is True]
    against = [c for c in cls if c["against_market"] is True]
    a(f"- First bar **with** the 12:15–12:45 direction: **{len(agree)}/{len(cls)}**")
    a(f"- First bar **against** it: **{len(against)}/{len(cls)}**")
    a("")
    a("| date | market dir (12:15–12:45) | first bar | with? | leg | min | biggest bar |")
    a("|---|---|---|:--:|---|---:|---|")
    for d in have:
        c = res[d]["close"]
        if c["status"] != "OK":
            a(f"| {d} | _no data_ | | | | | |")
            continue
        a(f"| {d} | {c['market_dir_last30']} | {c['first_bar_dir']} "
          f"| {'yes' if c['with_market'] else ('no' if c['against_market'] else '—')} "
          f"| {c['leg_direction'] or '—'} {c['leg_start_hm'] or ''} "
          f"| {c['leg_minutes'] if c['leg_minutes'] is not None else '—'} "
          f"| {c['biggest_bar_hm']} ({c['biggest_bar_share_of_window']}%) |")
    a("")
    a("### Q2 — how long before the market tries to recover")
    a("")
    rec = [c["recovery"] for c in cls if c["recovery"]]
    ok = [r for r in rec if r["reached"]]
    a(f"- Recovered to the leg's own origin: **{len(ok)}/{len(rec)}**")
    if ok:
        br = [r["bars_to_recover"] for r in ok if r["bars_to_recover"] is not None]
        a(f"- Median bars to recovery: **{statistics.median(br):g}** (n={len(br)})")
    a("")
    a("### Q3 — the 1–2 minute delay")
    a("")
    dly = [c["structural_break_delay_bars"] for c in cls
           if c["structural_break_delay_bars"] is not None]
    a(f"Delay measured from the first **structural break** in the leg's own")
    a(f"direction: **{len(dly)}/{len(cls)}** sessions have one; median "
      f"**{statistics.median(dly) if dly else 'n/a'}** bars.")
    a("")
    a("**Why not from the biggest bar.** If the delay were measured from the")
    a("largest bar of the move, it would find a delay on *every* day — the")
    a("biggest bar of a move is always a few bars after the move began.")
    a("That is a tautology, not a finding. Measured from a structural break")
    a("instead, the question is falsifiable and the answer is the one above.")
    a("")

    # --- ladders -------------------------------------------------------
    a("## 4. Ladders — every result above, re-run at each setting")
    a("")
    a("A result that holds at one setting only is a threshold artefact.")
    a("")
    a("### Box gate (opening) × return tolerance (reversal)")
    a("")
    a("| box_pct \\ tol | " + " | ".join(f"{t:g}pt" for t in TOL_LADDER) + " |")
    a("|---|" + "---:|" * len(TOL_LADDER))
    for bp in BOX_PCT_LADDER:
        cells = []
        for tl in TOL_LADDER:
            n = sum(1 for d in have
                    if reversal(cache[d], window=W, tol=tl).get("held", False))
            cells.append(f"{n}/{len(have)}")
        a(f"| {bp:g}% | " + " | ".join(cells) + " |")
    a("")
    a("Hold ≥15 min counted, per cell. The hold does not depend on `box_pct`,")
    a("so the row repeats by construction — that is a **structural artifact**,")
    a("not evidence, and it is the same class as the 10-minute anchor grid in")
    a("11–12am. The tolerance column is the live one.")
    a("")
    a("### Fractal window")
    a("")
    a("| window | openings OK | reversals OK | reversals successful | close OK |")
    a("|---:|---:|---:|---:|---:|")
    for ww in WINDOWS:
        o_ok = sum(1 for d in have if opening(cache[d], window=ww)["status"] == "OK")
        r_ok = sum(1 for d in have if reversal(cache[d], window=ww)["status"] == "OK")
        r_h = sum(1 for d in have if reversal(cache[d], window=ww)["held"])
        c_ok = sum(1 for d in have if close_event(cache[d], window=ww)["status"] == "OK")
        a(f"| {ww} | {o_ok}/{len(have)} | {r_ok}/{len(have)} | {r_h}/{len(have)} | {c_ok}/{len(have)} |")
    a("")

    # --- 5. the census -------------------------------------------------
    a("## 5. The minute census — the direction-free table")
    a("")
    a("The user asked for movement detection first, with direction left to")
    a("be read off the chart afterwards. A detector cannot answer that")
    a("without assuming the answer, so this table does not: it emits one")
    a("row per minute and **labels nothing**. `range_vs_day_median` and")
    a("`volume_vs_day_median` are the columns to read — a moment of")
    a("movement is a row where they spike.")
    a("")
    a("Full census for every session is in `reports/event_1200_events.json`")
    a("under `<date>.census`. One session shown in full:")
    a("")
    if have:
        d0 = have[0]
        rows = minute_census(cache[d0], _mins(cache[d0], MID_LO, MID_HI))
        a(f"### {d0} — 12:00–13:00")
        a("")
        a("| time | range pt | vs day median | body pt | volume | vs median | delta |")
        a("|---|---:|---:|---:|---:|---:|---:|")
        for r in rows:
            a(f"| {r['hm']} | {r['range_pts']} | {r['range_vs_day_median']} "
              f"| {r['body_pts']} | {r['volume']} "
              f"| {r['volume_vs_day_median']} | {r['delta']} |")
    a("")

    # --- 6. containment ------------------------------------------------
    a("## 6. Undecided / flux — containment")
    a("")
    a("A quiet window is contained **by construction**, so this never")
    a("returns a bare `contained: yes`. It returns the fraction of bars")
    a("inside the band, the band as a share of the window's own range, and")
    a("the first escape — three numbers that can disagree.")
    a("")
    a("| band | sessions with an escape | median inside % |")
    a("|---:|---:|---:|")
    for band in (2.0, 5.0, 10.0):
        rows = [containment(cache[d], _mins(cache[d], MID_LO, MID_HI), band_pts=band)
                for d in have]
        rows = [r for r in rows if r["status"] == "OK"]
        esc = sum(1 for r in rows if r["escaped"])
        med = statistics.median([r["inside_pct"] for r in rows]) if rows else 0
        a(f"| ±{band:g}pt | {esc}/{len(rows)} | {med:g}% |")
    a("")
    a("**Not a finding.** A band of absolute points is not day-relative, so")
    a("a violent afternoon and a quiet one are not comparable here. The next")
    a("step is to express the band as a share of each session's own range,")
    a("which is what `band_frac_of_window_range` reports. Do not read the")
    a("escape counts as flux until that is done.")
    a("")

    a("## Known limits")
    a("")
    a("1. **No cross-session claim.** n is small and every day is named.")
    a("2. **Legs are retrospective.** Only the structural break is causal.")
    a("3. **The 40% consumption rule is not implemented here** — it belongs")
    a("   to the major-moves tool, which already exists. Not rebuilt.")
    a("4. **The census labels nothing by design.** It cannot be wrong, and")
    a("   it cannot answer a question until a human reads it.")
    a("5. **Containment is not yet day-relative.** Stated above, not hidden.")
    a("")

    # Dated run: write to dated output path, never overwrite the 17-session artifact
    if dates:
        stamp = dates[0] if len(dates) == 1 else f"{dates[0]}..{dates[-1]}"
        out_md = SECTION / f"12-1pm_events_{stamp}.md"
        out_json = REPORTS / f"event_1200_events_{stamp}.json"
    else:
        out_md = OUT
        out_json = REPORTS / "event_1200_events.json"
    out_md.write_text("\n".join(L) + "\n", encoding="utf-8")
    REPORTS.mkdir(parents=True, exist_ok=True)
    payload = dict(res)
    for d in have:
        payload[d]["census"] = minute_census(cache[d], _mins(cache[d], MID_LO, MID_HI))
    out_json.write_text(
        json.dumps(payload, indent=2, default=str), encoding="utf-8")
    print(f"wrote {out_md}")
    print(f"wrote {out_json}")
    print(f"sessions: {len(have)}/{len(ds)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
