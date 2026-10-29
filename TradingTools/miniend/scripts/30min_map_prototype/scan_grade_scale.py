"""scan_grade_scale.py -- FEATURE BASIC 1: the three-axis section grader.

WHAT THIS REPLACES
------------------
The first iteration (`scan_30min_map.py`) graded blocks on ONE number: the
block's net points, made day-relative against that session's own total. It
had three measured failures, each found by probe and fixed here:

  1. DIRECTION ONLY. A block with 415pt of path and a 2.2pt net (Sep 15,
     10:00, efficiency 0.04) reads "0 = nothing happened". It was the most
     violent chop of the day. One number cannot carry "how far" and
     "which way" at once.

  2. DAY-RELATIVE, NOT SECTION-RELATIVE. Dividing by the day's own total
     lets one section own the scale whenever the rest of the day was dead.
     Calibration is per CLOCK BLOCK, across sessions.

  3. NO POSITION. A block's grade said nothing about where price finished,
     so a quiet block read as absent rather than quiet-and-displaced.

THREE AXES, NEVER FUSED
-----------------------
  DIR  -3..+3  which way, net vs that block's own median |net|
  ACT  0..3    how much fight, range vs that block's own median range
  POS  -3..+3  where it ended, close vs THAT SESSION'S OWN opening level,
               denominated in that block's own median range

  path_points and efficiency stay RAW, never graded. Path is what
  separates a clean trend from a violent fight that nets out flat, and
  fusing it into a score destroys exactly that.

CALIBRATION IS LEAVE-ONE-DAY-OUT, FOR EVERY SESSION
---------------------------------------------------
Each session is scored using medians computed from the OTHER sessions
only. Not just the focus day -- every day. A day that contributes to its
own ruler measures itself with a ruler it helped draw.

    python scan_grade_scale.py
"""
from __future__ import annotations

import argparse
import json
import random
import statistics as st
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
HERE = Path(__file__).resolve().parent
OUT = HERE / "findings" / "grade_scale.json"
SCHEMA = "miniend.grade_scale/1.1"

START_MIN, END_MIN = 7 * 60, 13 * 60          # 07:00-13:00

#: DIR rungs as multiples of the block's own median |net|.
#: TOP RUNG 1.5, NOT 2.0 -- measured UNREACHABLE: 0/15 blocks ever hit
#: 2.0x, so the scale had no top rung. 1.5 reaches all of them.
RUNGS = ((0.33, 1), (1.0, 2), (1.5, 3))
#: ACT rungs as multiples of the block's own median range.
#: CHOSEN SO THE SCALE SPREADS 0..3, not derived from any prior. Published
#: as a ladder so a re-slice changes it without a rescan.
ACT_RUNGS = ((0.8, 1), (1.3, 2), (1.8, 3))
#: POS rungs: session-relative displacement / block's own median range.
POS_RUNGS = ((0.75, 1), (2.0, 2), (4.0, 3))

N_TRIALS = 5000
#: SUB-SCORES ARE 10-MIN, NOT 5-MIN. User correction: most 30-min blocks
#: contain few distinct movements, and 6 sub-scores per block was too
#: fine a resolution for the question being asked -- it grades noise.
#: 10 minutes gives 3 ordered readings per block, enough to show
#: "started one way, finished another" without inventing structure that
#: the tape did not produce.
SUB_MIN = 10
MIN_BARS_PER_BLOCK = 25                        # out of 30


def lbl(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def grade_dir(net: float, med_net: float) -> int:
    if med_net <= 0:
        return 0
    r = net / med_net
    mag = 0
    for cut, g in RUNGS:
        if abs(r) >= cut:
            mag = g
    if mag == 0:
        return 0
    return mag if r > 0 else -mag


def grade_act(rng: float, med_rng: float) -> int:
    if med_rng <= 0:
        return 0
    r = rng / med_rng
    g = 0
    for cut, a in ACT_RUNGS:
        if r >= cut:
            g = a
    return g


def grade_pos(close: float, day_base: float, med_rng: float) -> int:
    """-3..+3 for WHERE price ended -- magnitude-free position.

    BUG FOUND BY READING THE RENDER: an earlier version compared against
    the absolute cross-day median close. Sep 15 trades far from the rest
    of the sample, so the ratio pinned at -3 on ALL 12 blocks and carried
    zero information -- a saturated axis is worse than no axis because it
    looks like data. Now measured against the session's own opening
    level, so a day is normalised to itself. Denominating in the block's
    own median range keeps a slow-but-drifted block visible.
    """
    if med_rng <= 0:
        return 0
    r = (close - day_base) / med_rng
    mag = 0
    for cut, p in POS_RUNGS:
        if abs(r) >= cut:
            mag = p
    if mag == 0:
        return 0
    return mag if r > 0 else -mag


def transition(a: int, b: int) -> str:
    """What changed between consecutive block scores.

    TWO PROBE BUGS FIXED HERE:
      * equal scores must read UNCHANGED -- magnitude-only comparison
        printed ACCEL for +3 -> +3;
      * a sign flip is REVERSAL, not DECEL -- signed comparison printed
        DECEL for -1 -> +2.
    """
    if a == b:
        return "UNCHANGED"
    if a == 0:
        return "BUILD"
    if b == 0:
        return "DIE"
    if (a > 0) != (b > 0):
        return "REVERSAL"
    return "ACCEL" if abs(b) > abs(a) else "DECEL"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", default=str(OUT))
    ap.add_argument("--focus-day", default="2026-09-15")
    a = ap.parse_args()
    focus = a.focus_day

    conn = duckdb.connect(DB, read_only=True)
    rows = conn.execute(
        "select bucket::date, bucket, open, high, low, close "
        "from bars_1min where instrument='NQ' order by bucket::date, bucket"
    ).fetchall()
    all_days = sorted({str(d) for d, *_ in rows})
    blocks = [lbl(START_MIN + 30 * i)
              for i in range((END_MIN - START_MIN) // 30)]

    # ---- block table, including PATH ---------------------------------
    blk: dict[str, dict[str, dict]] = {}
    for d, ts, o, h, lo, c in rows:
        m = ts.hour * 60 + ts.minute
        if not (START_MIN <= m < END_MIN):
            continue
        b = lbl(m - m % 30)
        day = str(d)
        cell = blk.setdefault(b, {}).setdefault(
            day, {"open": o, "high": h, "low": lo, "close": c,
                  "net": 0.0, "range": 0.0, "path": 0.0, "bars": 0})
        cell["high"] = max(cell["high"], h)
        cell["low"] = min(cell["low"], lo)
        cell["close"] = c
        # PATH = sum(high - low) per bar, matching the canonical contract
        # in tools/build_market_features.py:65 (market_features_30m.
        # path_points). An earlier close-to-close sum gave 210.8pt where
        # the contract gives ~415pt for the same block. The two measure
        # different things and only the contract one is comparable with
        # every other feature in the project.
        cell["path"] += (h - lo)
        cell["net"] = c - cell["open"]
        cell["range"] = cell["high"] - cell["low"]
        cell["bars"] += 1

    # ---- 5-min sub-buckets -------------------------------------------
    sub: dict[str, dict[str, dict]] = {}
    for d, ts, o, h, lo, c in rows:
        m = ts.hour * 60 + ts.minute
        if not (START_MIN <= m < END_MIN):
            continue
        s = lbl(m - m % SUB_MIN)
        cell = sub.setdefault(s, {}).setdefault(str(d), {"open": o, "net": 0.0})
        cell["net"] = c - cell["open"]

    full_grid = [d for d in all_days if all(d in blk[b] for b in blocks)]
    thin = {d: next((b for b in blocks
                     if blk[b][d]["bars"] < MIN_BARS_PER_BLOCK), None)
            for d in full_grid}
    full_grid = [d for d in full_grid if thin[d] is None]
    skipped = sorted(set(all_days) - set(full_grid))
    n = len(full_grid)

    # ---- LEAVE-ONE-DAY-OUT: one ruler per session ---------------------
    def ruler(exclude: str) -> dict[str, dict[str, float]]:
        cal = [d for d in full_grid if d != exclude]
        out: dict[str, dict[str, float]] = {}
        for b in blocks:
            nets = [abs(blk[b][d]["net"]) for d in cal]
            rngs = [abs(blk[b][d]["range"]) for d in cal]
            out[b] = {"med_net": st.median(nets), "med_range": st.median(rngs)}
        return out

    rulers = {d: ruler(d) for d in full_grid}
    # the published table is the population ruler (all valid days)
    pop_ruler = ruler("__none__")

    def sub_med(s: str, exclude: str) -> float:
        vals = [abs(sub[s][d]["net"]) for d in full_grid
                if d != exclude and d in sub[s]]
        return st.median(vals) if vals else 0.0

    sessions: dict[str, dict[str, Any]] = {}
    for d in full_grid:
        cal = rulers[d]
        day_base = blk[blocks[0]][d]["open"]
        row: dict[str, dict[str, Any]] = {}
        for b in blocks:
            cell = blk[b][d]
            mn, mr = cal[b]["med_net"], cal[b]["med_range"]
            row[b] = {
                "net": round(cell["net"], 2),
                "range": round(cell["range"], 2),
                "path": round(cell["path"], 2),
                "close": round(cell["close"], 2),
                "efficiency": round(cell["net"] / cell["range"], 4)
                if cell["range"] else 0.0,
                "path_efficiency": round(abs(cell["net"]) / cell["path"], 4)
                if cell["path"] else 0.0,
                "dir": grade_dir(cell["net"], mn),
                "act": grade_act(cell["range"], mr),
                "pos": grade_pos(cell["close"], day_base, mr),
                "net_ratio": round(cell["net"] / mn, 3) if mn else None,
                "range_ratio": round(cell["range"] / mr, 3) if mr else None,
                "pos_ratio": round((cell["close"] - day_base) / mr, 3)
                if mr else None,
            }
        subs: dict[str, list[dict]] = {}
        n_sub = 30 // SUB_MIN
        for i, b in enumerate(blocks):
            seq = []
            for k in range(n_sub):
                s = lbl(START_MIN + 30 * i + SUB_MIN * k)
                if s not in sub or d not in sub[s]:
                    break
                seq.append({"hm": s, "net": round(sub[s][d]["net"], 2),
                            "dir": grade_dir(sub[s][d]["net"],
                                             sub_med(s, d))})
            if len(seq) == n_sub:
                subs[b] = seq
        sessions[d] = {
            "blocks": row,
            "sub_scores": subs,
            "dir_grades": [row[b]["dir"] for b in blocks],
            "act_grades": [row[b]["act"] for b in blocks],
            "pos_grades": [row[b]["pos"] for b in blocks],
            "ruler_days": len(full_grid) - 1,
        }

    # ---- transitions over the whole population ------------------------
    trans: dict[str, int] = {}
    pairs = 0
    for s in sessions.values():
        g = s["dir_grades"]
        for i in range(len(g) - 1):
            t = transition(g[i], g[i + 1])
            trans[t] = trans.get(t, 0) + 1
            pairs += 1

    # ---- continuation + rotate-by-day null ----------------------------
    agree = tot = 0
    for s in sessions.values():
        g = s["dir_grades"]
        for i in range(len(g) - 1):
            x, y = g[i], g[i + 1]
            if x == 0 or y == 0:
                continue
            tot += 1
            agree += 1 if (x > 0) == (y > 0) else 0
    observed = 100.0 * agree / tot if tot else 0.0

    rng = random.Random(11)
    nb = len(blocks)
    rates: list[float] = []
    for _ in range(N_TRIALS):
        ag = tt = 0
        for s in sessions.values():
            seq = s["dir_grades"]
            r = rng.randrange(1, nb)
            rot = seq[r:] + seq[:r]
            for i in range(nb - 1):
                x, y = seq[i], rot[i]
                if x == 0 or y == 0:
                    continue
                tt += 1
                ag += 1 if (x > 0) == (y > 0) else 0
        if tt:
            rates.append(100.0 * ag / tt)
    rates.sort()
    null_med = rates[len(rates) // 2] if rates else 0.0
    null_p95 = rates[int(0.95 * len(rates))] if rates else 0.0

    # ---- grade spread: is any axis saturated? -------------------------
    spread = {}
    for axis in ("dir", "act", "pos"):
        vals = [row[b][axis] for s in sessions.values()
                for row in [s["blocks"]] for b in blocks]
        spread[axis] = {"min": min(vals), "max": max(vals),
                        "distinct": len(set(vals))}

    snap = {
        "schema": SCHEMA,
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "FEATURE BASIC 1 -- general section grader. Owned by no "
                  "single section; no section cites it yet.",
        "why_three_axes": "DIR/ACT/POS are never summed. A block can be "
                          "quiet AND displaced, or loud with no direction. "
                          "Fusing them loses the distinction the grader "
                          "exists to draw.",
        "axes": {
            "dir": "-3..+3 signed, net vs that block's own median |net|",
            "act": "0..3, range vs that block's own median range",
            "pos": "-3..+3, close vs THAT SESSION'S OWN opening level, in "
                   "units of that block's own median range -- magnitude-"
                   "free position, so a slow displaced block stays visible. "
                   "Session-relative, NOT absolute-price-relative: an "
                   "absolute median saturated every block of a day that "
                   "trades away from the sample.",
            "path_points": "raw sum of per-bar (high - low), matching the "
                           "canonical contract in tools/"
                           "build_market_features.py:65 "
                           "(market_features_30m.path_points). A "
                           "close-to-close sum is a DIFFERENT quantity and "
                           "is not interchangeable with it.",
            "efficiency": "raw net/range, never graded",
        },
        "config": {
            "grid": f"{lbl(START_MIN)}-{lbl(END_MIN)}",
            "dir_rungs": list(RUNGS), "act_rungs": list(ACT_RUNGS),
            "pos_rungs": list(POS_RUNGS),
            "calibration": "leave-one-day-out for EVERY session; each day "
                           "is scored by medians from the other sessions "
                           "only, never its own",
            "null_trials": N_TRIALS, "sub_score_minutes": SUB_MIN,
            "min_bars_per_block": MIN_BARS_PER_BLOCK,
        },
        "population": {
            "sessions_with_1min_bars": len(all_days),
            "valid_denominator": n,
            "ruler_days_per_session": n - 1,
            "skipped": skipped,
            "skipped_reason": "no complete 07:00-13:00 grid, or a block "
                              "under 25 of 30 bars -- the overnight "
                              "rollover days, which are NOT missing data",
            "focus_day": focus,
            "calibration_days_used": n - 1,
        },
        "blocks": blocks,
        "calibration_population_ruler": {
            b: {"med_net": round(pop_ruler[b]["med_net"], 2),
                "med_range": round(pop_ruler[b]["med_range"], 2)}
            for b in blocks},
        "grade_spread": spread,
        "sessions": sessions,
        "transitions": {
            "counts": trans, "pairs": pairs,
            "note": "counts only. These pairs are NOT independent -- "
                    "adjacent blocks share a day -- so no p-value is "
                    "published for this table."},
        "continuation": {
            "observed_same_direction_pct": round(observed, 1),
            "numerator": agree, "denominator": tot,
            "null_median_pct": round(null_med, 1),
            "null_p95_pct": round(null_p95, 1),
            "beats_null_p95": bool(observed > null_p95),
            "verdict": "no continuation edge" if observed <= null_p95
            else "above null p95 -- retest before believing"},
        "ranked_by_median_net": [
            {"block": b, "median_net": round(pop_ruler[b]["med_net"], 2),
             "median_range": round(pop_ruler[b]["med_range"], 2), "rank": i + 1}
            for i, b in enumerate(sorted(
                blocks, key=lambda x: -pop_ruler[x]["med_net"]))],
        "ranked_by_median_range": [
            {"block": b, "median_range": round(pop_ruler[b]["med_range"], 2),
             "median_net": round(pop_ruler[b]["med_net"], 2), "rank": i + 1}
            for i, b in enumerate(sorted(
                blocks, key=lambda x: -pop_ruler[x]["med_range"]))],
    }

    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, indent=2, default=str), encoding="utf-8")

    print(f"grid {lbl(START_MIN)}-{lbl(END_MIN)}  sessions {n}  "
          f"skipped {len(skipped)}  ruler days/session {n - 1}")
    print(f"\n{'block':>6} {'medNET':>8} {'medRANGE':>9}")
    for b in blocks:
        print(f"{b:>6} {pop_ruler[b]['med_net']:>8.1f} "
              f"{pop_ruler[b]['med_range']:>9.1f}")
    print("\nGRADE SPREAD (saturation check):")
    for k, v in spread.items():
        print(f"  {k:>4}: {v['min']:+d}..{v['max']:+d}  "
              f"{v['distinct']} distinct values")
    print(f"\ncontinuation same-direction: {agree}/{tot} = {observed:.1f}%")
    print(f"  null median {null_med:.1f}%  p95 {null_p95:.1f}%  -> "
          f"{'BEATS null' if observed > null_p95 else 'within noise'}")
    print(f"\ntransitions over {pairs} pairs: "
          + "  ".join(f"{k} {v}" for k, v in sorted(trans.items())))
    print(f"\nwrote {out}")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())