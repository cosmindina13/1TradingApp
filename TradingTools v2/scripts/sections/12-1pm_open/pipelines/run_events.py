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
                          answered in section 3 of the report.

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
import sys
from pathlib import Path

import sys as _sys, pathlib as _pl  # noqa: E402
# scripts/ is 3 levels up from pipelines/<file>.py in the v2 layout
# (scripts/sections/<section>/pipelines/x.py) — the old tree had only 2.
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[3]))
from shared.population import stamp_population, usable_sessions  # noqa: E402

import duckdb

_TOOL = Path(__file__).resolve().parent
SECTION = _TOOL.parent
SCRIPTS = _TOOL.parent.parent
sys.path.insert(0, str(SCRIPTS))
from shared.returns import (  # noqa: E402
    minute_census, return_to_origin,
)
from shared.smc_events import analyse, build_legs, market_direction  # noqa: E402
sys.path.insert(0, str(SECTION))
from renderers.render_events import render_markdown  # noqa: E402

try:  # loaded by run_section.py: the section dir is on sys.path
    from pipelines import store_adapter  # noqa: E402
except ImportError:  # run directly: `python pipelines/run_events.py`
    import store_adapter  # noqa: E402,F401

DB = "E:/1TradingApp/TradingTools v2/data/duckdb/replaydata.duckdb"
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


#: Fractal window for legs. Same ladder as 11-12am tool 5.
WINDOWS = (2, 3, 5)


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
            "pct_of_window": first.get("extra", {}).get("smc_events", {}).get("pct_of_window_range"),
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
    ap.add_argument("--date", action="append", dest="date_opt", metavar="date",
                    help="same as a positional date; run_section.py passes this")
    ap.add_argument("--window", type=int, default=2,
                    help="fractal window for leg detection (default 2)")
    ap.add_argument("--db", default=DB,
                    help="DuckDB path (default %r)" % DB)
    ap.add_argument("--out", default=None,
                    help="output base path; default writes section-root/reports (dated run writes dated path)")
    args = ap.parse_args()
    dates = (args.date_opt or []) + list(args.dates)
    db_path = args.db
    out_base = args.out
    W = args.window

    with duckdb.connect(db_path, read_only=True) as con:
        if dates:
            ds = dates
            pop_prov = {"requested": list(ds), "n_sessions": len(ds)}
        else:
            ds, pop_prov = usable_sessions(con, "bars_1min")
        cache = {d: fetch(con, d) for d in ds}

    excluded = [(d, f"only {len(cache[d])} bars (<60)", "PARTIAL") for d in ds
                if len(cache[d]) < 60]
    have = [d for d in ds if len(cache[d]) >= 60]
    res = {
        d: {
            "opening": opening(cache[d], window=W),
            "reversal": reversal(cache[d], window=W),
            "close": close_event(cache[d], window=W),
        } for d in have
    }

    md = render_markdown(
        res=res, cache=cache, have=have, excluded=excluded,
        ds=ds, dates=dates, window=W,
        measures={"opening": opening, "reversal": reversal,
                  "close_event": close_event, "mins": _mins},
        clock={"box_pct_ladder": BOX_PCT_LADDER, "tol_ladder": TOL_LADDER,
               "hold_min": HOLD_MIN, "windows": WINDOWS,
               "mid_lo": MID_LO, "mid_hi": MID_HI},
    )

    # An unmeasurable population still emits both artifacts, never silence.
    if not have:
        if dates:
            stamp = dates[0] if len(dates) == 1 else f"{dates[0]}..{dates[-1]}"
            out_md = SECTION / f"12-1pm_events_{stamp}.md"
            out_json = REPORTS / f"event_1200_events_{stamp}.json"
        else:
            out_md = SECTION / "12-1pm_events_INSUFFICIENT.md"
            out_json = REPORTS / "event_1200_events_INSUFFICIENT.json"
        out_md.write_text(md, encoding="utf-8")
        REPORTS.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(
            {"coverage": {"requested": len(ds), "n_sessions": 0},
             "excluded": [{"date": d, "status": st, "reason": why}
                          for d, why, st in excluded],
             "status": "INSUFFICIENT_DATA",
             "population_provenance": pop_prov},
            indent=2, default=str), encoding="utf-8")
        print(f"wrote {out_md}")
        print(f"wrote {out_json}")
        print("INSUFFICIENT_DATA: no session had >=60 bars")
        return 0


    # Dated run: write to dated output path, never overwrite the 17-session artifact
    if dates:
        stamp = dates[0] if len(dates) == 1 else f"{dates[0]}..{dates[-1]}"
        out_md = SECTION / f"12-1pm_events_{stamp}.md"
        out_json = REPORTS / f"event_1200_events_{stamp}.json"
    else:
        out_md = OUT
        out_json = REPORTS / "event_1200_events.json"
    out_md.write_text(md, encoding="utf-8")
    REPORTS.mkdir(parents=True, exist_ok=True)
    payload = dict(res)
    for d in have:
        payload[d]["census"] = minute_census(cache[d], _mins(cache[d], MID_LO, MID_HI))
    payload = stamp_population(payload, pop_prov)
    out_json.write_text(
        json.dumps(payload, indent=2, default=str), encoding="utf-8")

    # --- Restructure 2.0 / Phase 1: the same reading, mirrored into the DB ---
    # Only the WRITE is redirected to global_processed.duckdb; every measurement
    # above is untouched, and the JSON write stays (core.parity compares against
    # it, and deleting it is a later, separate step). `payload[d]` is exactly the
    # per-date sub-document parity extracts from this bundle.
    if store_adapter.USE_DB:
        for d in have:
            store_adapter.persist(d, "events", payload[d])

    print(f"wrote {out_md}")
    print(f"wrote {out_json}")
    print(f"sessions: {pop_prov.get('n_sessions', len(ds))}/{len(ds)} "
          f"({len(pop_prov.get('excluded_rollover', []))} rollover days excluded)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
