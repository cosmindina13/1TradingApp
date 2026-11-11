"""Major 12–1pm market moves — the fundamentals of the 12:00–13:00 section.

    "E:/1TradingApp/.venv/Scripts/python.exe" run_major_moves.py [date ...]

Writes 12-1pm_moves.md + reports/event_1200_major_moves.json.

WHY THIS IS THE FIRST TOOL. 11–12am taught us to start coarse. Two filters
worked and disagreed, so the verdict filter became the authority and the
census became the record. This tool starts where that left off: it reuses
`shared/smc_events.py` rather than rebuilding legs, and it looks only at
LARGE movements, because a micro-movement never repeats at the same place at
the same time and therefore has nothing to validate.

WHAT COUNTS AS MAJOR — two independent gates, both published as ladders:
  1. SIZE   the leg's travel as a share of that SESSION'S own 12–1pm range.
            Day-relative on purpose: an absolute point threshold fires on a
            violent afternoon and stays silent on a quiet one.
  2. LENGTH the leg's duration in minutes. A 60pt move that took 2 minutes
            and a 20pt move that took 25 minutes are different animals.
A leg passes when it clears BOTH. There is no third condition and no scoring
system — a leg is either a major move or it is not, and a zero is a result.

WHAT IS DELIBERATELY NOT HERE YET:
  * no cross-session scan (that is the last step, not the first);
  * no consumption/consumption-style outcome grading;
  * no recurrence claim of any kind. n is small and every day measured is a
    NAMED day, so anything cross-session is falsification only.

WINDOWS (minute-of-day UTC, half-open):
  scan   11:40-13:00  full view; 11:40-12:00 is lead-in context
  major  12:00-13:00  the section proper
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
from shared.smc_events import (  # noqa: E402
    analyse, build_legs, market_direction,
)

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
REPORTS = SECTION / "reports"
OUT = SECTION / "12-1pm_moves.md"

SCAN_LO, SCAN_HI = 700, 780     # 11:40 - 13:00
MAJOR_LO, MAJOR_HI = 720, 780   # 12:00 - 13:00

#: The two free parameters, published as ladders per PLAN.md rule 5.
#: Sizes are a share of the session's own 12-13:00 range, in percent.
SIZE_LADDER = (20.0, 30.0, 40.0, 50.0)
MIN_MINUTES = 5
MINUTES_LADDER = (3, 5, 10, 15)
#: Fractal window for leg detection. Same ladder as tool 5.
WINDOWS = (2, 3, 5)

#: THE CONCLUSION RULE — "if at least 40% of the first movement is consumed,
#: it can be considered the reset and conclusion of that first measurement"
#: (user, 2026-09-29).
#:
#: The user then refined it: 40% is not a hard rule, it is "just a high enough
#: % so it doesn't get confused for a ladder structure". That is the real
#: constraint, and it is a REAL one, because 0.40 is the BOTTOM of
#: `COUNTER_LEG_LADDER` in shared/smc_events.py. A counter-leg of 0.40-0.50
#: of its neighbours' size is a PAUSE between staircase steps; at 0.60+ it is
#: a real turn. So a 40% conclusion threshold sits exactly on the ambiguous
#: edge - it will count pauses as conclusions.
#:
#: Therefore it is published as a LADDER, never one value, and the report
#: prints it next to the counter-leg ladder so the overlap is visible.
CONSUMED_LADDER = (40.0, 50.0, 60.0, 67.0, 80.0)
#: Mid-range, and the first rung that clears the counter-leg ambiguity.
CONSUMED_PCT = 60.0


# Clock windows for the 12-1pm section, all minute-of-day UTC, half-open.
# Defaults match the module-level constants so an unflagged run reproduces
# every published number.
SCAN_LO, SCAN_HI = 700, 780     # 11:40 - 13:00
MAJOR_LO, MAJOR_HI = 720, 780   # 12:00 - 13:00
SIZE_LADDER = (20.0, 30.0, 40.0, 50.0)
MIN_MINUTES = 5
MINUTES_LADDER = (3, 5, 10, 15)
WINDOWS = (2, 3, 5)


def fetch(con, date_str):
    def t(m):
        return f"{date_str} {m//60:02d}:{m%60:02d}:00"
    return con.execute(
        "SELECT bucket, open, high, low, close FROM bars_1min "
        "WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
        "AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [date_str, t(SCAN_LO), t(SCAN_HI)]).fetchall()


def in_major(i, bars):
    m = bars[i][0].hour * 60 + bars[i][0].minute
    return MAJOR_LO <= m < MAJOR_HI


def _conclude(moves, bars, stop_idx, pct):
    """Was each major move CONCLUDED - i.e. given back by `pct` of its own size?

    The user: "if at least 40% of the first movement is consumed, it can be
    considered the reset and conclusion of that first measurement".

    TWO ANCHORS, REPORTED SEPARATELY, because conflating them is how a
    wick becomes a conclusion (the same class of error as E7_SECTION_WIPE
    vs E7_WIPE in 11-12am):

      adverse   the worst excursion against the move, ANY bar. A wick counts.
      major     only an OPPOSING MAJOR MOVE counts. A clean statement that
                "this leg is over" that a 2-minute dip cannot trigger.

    A move that is never concluded by the end of the window is flagged
    `concluded_open_at_window_end`, so a truncated observation is never
    mistaken for a move that simply did not conclude (KNOWN_ISSUES #16).
    """
    out = []
    for m in moves:
        if not m["is_major"]:
            continue
        up = m["direction"] == "UP"
        i0, i1 = m["_i0"], m["_i1"]
        worst, worst_i = 0.0, i1
        for i in range(i1 + 1, min(stop_idx, len(bars) - 1) + 1):
            adv = (m["end_price"] - bars[i][3]) if up else (bars[i][2] - m["end_price"])
            if adv > worst:
                worst, worst_i = adv, i
        leg = m["pts"] or 0.0
        cpct = 100.0 * worst / leg if leg else None

        # STRICT reading: only an OPPOSING MAJOR move that starts after the
        # give-back began can conclude this one. A wick cannot.
        strict, strict_hm = 0.0, None
        for o in moves:
            if not o["is_major"] or o["direction"] == m["direction"]:
                continue
            if o["_i0"] <= worst_i:
                continue
            if o["pts"] > strict:
                strict, strict_hm = o["pts"], o["start_hm"]
        spct = 100.0 * strict / leg if leg else None
        out.append({
            **m,
            "consumed_pts": round(worst, 2),
            "consumed_pct": round(cpct, 1) if cpct is not None else None,
            "consumed_at_hm": str(bars[worst_i][0])[11:16],
            "concluded": bool(cpct is not None and cpct >= pct),
            "concluded_by_major": bool(spct is not None and spct >= pct),
            "concluded_at_hm": strict_hm,
            # still being given back when the window ended - not a failure
            "concluded_open_at_window_end": bool(
                cpct is not None and 0 < cpct < pct),
        })
    return out


def measure(bars, window=2, size_pct=30.0, min_minutes=MIN_MINUTES,
            consumed_pct=CONSUMED_PCT):
    """Legs in the 12-13:00 section, with the major ones flagged.

    The denominator is the session's OWN 12-13:00 range, never an absolute
    point value and never a percentage of price. A 30,000 index and a 5,000
    one are not comparable in percent-of-price, and mixing the two anchors is
    the error recorded in KNOWN_ISSUES #2.
    """
    idxs = [i for i, b in enumerate(bars) if in_major(i, bars)]
    if not idxs:
        return {"status": "COVERAGE", "graded": False}
    sub = [bars[i] for i in idxs]
    hi = max(b[2] for b in sub)   # B_HIGH
    lo = min(b[3] for b in sub)   # B_LOW
    span = (hi - lo) or 1.0

    legs = build_legs(sub, window=window)
    out = []
    for lg in legs:
        share = 100.0 * lg["pts"] / span
        rec = {
            "start_hm": lg["start_hm"], "end_hm": lg["end_hm"],
            "direction": lg["direction"],
            "minutes": lg["bars"],
            "pts": lg["pts"],
            "start_price": lg["start_price"], "end_price": lg["end_price"],
            # indices into `sub`, kept for the conclusion rule. Prefixed
            # with _ because they are section-local, not portable.
            "_i0": lg["start_idx"], "_i1": lg["end_idx"],
            "size_pct_of_section": round(share, 1),
            "is_major": bool(share >= size_pct and lg["bars"] >= min_minutes),
            "passes_size": bool(share >= size_pct),
            "passes_length": bool(lg["bars"] >= min_minutes),
        }
        out.append(rec)
    majors = [r for r in out if r["is_major"]]
    concluded = _conclude(out, sub, len(sub) - 1, consumed_pct)
    return {
        "status": "OK", "graded": True,
        "window": window, "size_pct": size_pct, "min_minutes": min_minutes,
        "consumed_pct": consumed_pct,
        "section_bars": len(idxs),
        "section_high": round(hi, 2), "section_low": round(lo, 2),
        "section_range_pts": round(span, 2),
        "section_net_pts": round(sub[-1][4] - sub[0][1], 2),
        "direction": market_direction(legs),
        "legs": len(out), "major": len(majors),
        "major_up": sum(1 for r in majors if r["direction"] == "UP"),
        "major_down": sum(1 for r in majors if r["direction"] == "DOWN"),
        # the conclusion rule - how many major moves got given back
        "concluded": sum(1 for c in concluded if c["concluded"]),
        "concluded_by_major": sum(1 for c in concluded if c["concluded_by_major"]),
        "still_being_given_back": sum(1 for c in concluded
                                      if c["concluded_open_at_window_end"]),
        "conclusions": concluded,
        "moves": out,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="12-1pm major moves")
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
        if dates:
            ds = dates
        else:
            ds, _pop_prov = usable_sessions(con, "bars_1min")
        cache = {d: fetch(con, d) for d in ds}
        res = {d: {str(w): measure(cache[d], window=w) for w in WINDOWS}
               for d in ds}

    n = len(ds)
    have = [d for d in ds if res[d][str(WINDOW)]["status"] == "OK"]
    w = WINDOW

    L = []
    a = L.append
    a("# 12–1pm — major market moves")
    a("")
    a("**Fundamentals. Large movements only, named day by day.**")
    a("")
    a("| | |")
    a("|---|---|")
    a("| Engine | `shared/smc_events.py` (same legs as 11–12am tool 5) |")
    a("| Data | `replaydata.duckdb`, `bars_1min`, NQ |")
    a("| Scan | 11:40–13:00 · section **12:00–13:00** |")
    a("| Windows | 11:40–12:00 is lead-in context, kept but not measured |")
    a("| Size gate | share of the session's own 12–1pm range (ladder) |")
    a("| Length gate | minutes (ladder) |")
    a("| Coverage | "
      f"**{len(have)}/{n}** sessions with a complete 12:00–13:00 hour |")
    a("")
    a("> **PROVISIONAL.** Every day below is a *named* day — falsification")
    a("> only, never calibration. **No cross-session claim is made yet**; the")
    a("> all-days scan is deliberately the LAST step, not the first.")
    a("")
    a("## What counts as a major move")
    a("")
    a("Two independent gates. Both must pass. There is no scoring system —")
    a("a leg is major or it is not, and **a zero is a result.**")
    a("")
    a("| Gate | Rule | Why |")
    a("|---|---|---|")
    a("| **Size** | leg travel ≥ a share of *this session's own* 12–1pm range | day-relative, so a violent afternoon and a quiet one are both measurable |")
    a("| **Length** | leg duration ≥ N minutes | a 60pt move in 2 minutes and a 20pt move in 25 are different animals |")
    a("")
    a("The denominator is **never** an absolute point value and **never** a")
    a("percentage of price. Mixing those two anchors is the error recorded in")
    a("`11-12am_open/KNOWN_ISSUES.md` #2.")
    a("")
    a("Micro-movements are never named. They do not repeat at the same place")
    a("at the same time, so there is nothing to validate — the ruling from")
    a("11–12am on 2026-09-29, carried over.")
    a("")

    tot_legs = sum(res[d][str(w)]["legs"] for d in have)
    tot_major = sum(res[d][str(w)]["major"] for d in have)
    a("## 1. Summary at window=2, size ≥30%, ≥5 min")
    a("")
    a("| | |")
    a("|---|---|")
    a(f"| sessions measured | **{len(have)}/{n}** |")
    a(f"| legs found in 12–1pm | **{tot_legs}** |")
    a(f"| **legs clearing BOTH gates** | **{tot_major}/{tot_legs}** |")
    a(f"| sessions with ≥1 major move | "
      f"**{sum(1 for d in have if res[d][str(w)]['major'])}/{len(have)}** |")
    a("")
    a("## 2. Market direction per session")
    a("")
    a("Both measures reported because they disagree — more UP legs can still")
    a("finish lower. Neither alone is the answer.")
    a("")
    a("| date | dir | UP legs | DOWN legs | UP pts | DOWN pts | net pts | section range | net over hour |")
    a("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for d in have:
        r = res[d][str(w)]
        m = r["direction"]
        a(f"| {d} | **{m['direction']}** | {m['up_legs']} | {m['down_legs']} "
          f"| {m['up_pts']} | {m['down_pts']} | {m['net_pts']} "
          f"| {r['section_range_pts']} | {r['section_net_pts']} |")
    a("")

    a("## 3. Size ladder — how many legs clear the gate")
    a("")
    a("Length fixed at 5 min. Published as a ladder: a result that only holds")
    a("at one setting is a threshold artefact.")
    a("")
    a("| size ≥ | major legs | of all legs | sessions with ≥1 |")
    a("|---:|---:|---:|---:|")
    for s in SIZE_LADDER:
        rows = [measure(cache[d], window=w, size_pct=s) for d in have]
        m = sum(r["major"] for r in rows)
        hit = sum(1 for r in rows if r["major"])
        share = f"{100*m/tot_legs:.0f}%" if tot_legs else "-"
        a(f"| {s:g}% | {m}/{tot_legs} | {share} | {hit}/{len(have)} |")
    a("")
    a("## 4. Length ladder — how many legs clear the gate")
    a("")
    a("Size fixed at 30%.")
    a("")
    a("| ≥ min | major legs | of all legs | sessions with ≥1 |")
    a("|---:|---:|---:|---:|")
    for mm in MINUTES_LADDER:
        rows = [measure(cache[d], window=w, min_minutes=mm) for d in have]
        m = sum(r["major"] for r in rows)
        hit = sum(1 for r in rows if r["major"])
        share = f"{100*m/tot_legs:.0f}%" if tot_legs else "-"
        a(f"| {mm} min | {m}/{tot_legs} | {share} | {hit}/{len(have)} |")
    a("")
    a("## 5. Fractal window ladder")
    a("")
    a("| window | legs | major legs | sessions with ≥1 |")
    a("|---:|---:|---:|---:|")
    for ww in WINDOWS:
        rows = [measure(cache[d], window=ww) for d in have]
        lg = sum(r["legs"] for r in rows)
        m = sum(r["major"] for r in rows)
        hit = sum(1 for r in rows if r["major"])
        a(f"| {ww} | {lg} | {m}/{lg} | {hit}/{len(have)} |")
    a("")

    a("## 6. Per-session detail — the major moves only")
    a("")
    for d in have:
        r = res[d][str(w)]
        a(f"### {d} — **{r['direction']['direction']}**, "
          f"{r['section_range_pts']} pt range, {r['section_net_pts']} pt net")
        a("")
        majors = [m for m in r["moves"] if m["is_major"]]
        if not majors:
            a("**No leg cleared both gates.** A zero is a result — do not")
            a("loosen the thresholds to force one.")
            a("")
            a("| leg | dir | min | pts | size % | size | length |")
            a("|---|---|---:|---:|---:|:--:|:--:|")
            for m in r["moves"]:
                a(f"| {m['start_hm']}–{m['end_hm']} | {m['direction']} "
                  f"| {m['minutes']} | {m['pts']} | {m['size_pct_of_section']} "
                  f"| {'PASS' if m['passes_size'] else 'fail'} "
                  f"| {'PASS' if m['passes_length'] else 'fail'} |")
            a("")
            continue
        a("| # | leg | dir | min | pts | size % of section |")
        a("|---:|---|---|---:|---:|---:|")
        for i, m in enumerate(majors, 1):
            a(f"| {i} | {m['start_hm']}–{m['end_hm']} | {m['direction']} "
              f"| {m['minutes']} | {m['pts']} | {m['size_pct_of_section']} |")
        a("")

    a("")
    a("## 6. The conclusion rule — when is a major move over?")
    a("")
    a("> **The user's rule:** *\"if at least 40% of the first movement is**")
    a("> **consumed, it can be considered the reset and conclusion of that**")
    a("> **first measurement.\"*")
    a("")
    a("> **Then refined:** 40% is not a hard rule — it is *\"just a high**")
    a("> **enough % so it doesn't get confused for a ladder structure.\"***")
    a("")
    a("That refinement is the real constraint, and it is a genuine one.")
    a("`shared/smc_events.COUNTER_LEG_LADDER` sits at **0.40 / 0.50 / 0.60 /")
    a("0.75**: a counter-leg at 0.40–0.50 of its neighbours' size is a **pause**")
    a("between staircase steps, and only at 0.60+ is it a real turn. So a 40%")
    a("conclusion threshold lands exactly on the ambiguous edge, and will")
    a("count pauses as conclusions. It is therefore published as a **ladder**,")
    a("never one value, printed next to the counter-leg ladder so the overlap")
    a("is visible rather than hidden.")
    a("")
    a("### Two readings, never mixed")
    a("")
    a("| field | what concludes the move | a 2-minute wick |")
    a("|---|---|---|")
    a("| `concluded` | **any** adverse excursion vs the move's own size | ✅ counts |")
    a("| `concluded_by_major` | only an **opposing major move** | ❌ cannot |")
    a("")
    a("Conflating these is how a wick becomes a conclusion — the same class")
    a("of error as `E7_SECTION_WIPE` vs `E7_WIPE` in 11–12am. Both are")
    a("reported; neither is the answer alone.")
    a("")
    a("### The ladder")
    a("")
    a(f"At window={w}, size ≥30%, ≥5 min. **{len(have)}** sessions.")
    a("")
    a("| consumed ≥ | concluded (adverse) | concluded (by a major move) | still being given back at 13:00 |")
    a("|---:|---:|---:|---:|")
    for cp in CONSUMED_LADDER:
        rows = [measure(cache[d], window=w, consumed_pct=cp) for d in have]
        c = sum(r["concluded"] for r in rows)
        cm = sum(r["concluded_by_major"] for r in rows)
        op = sum(r["still_being_given_back"] for r in rows)
        tag = "  ← user's 40%" if cp == 40.0 else ("  ← ladder default" if cp == CONSUMED_PCT else "")
        a(f"| {cp:g}%{tag} | {c}/{tot_major} | {cm}/{tot_major} | {op}/{tot_major} |")
    a("")
    a(f"`{tot_major}` is every major move across all measured sessions — the")
    a("denominator, stated once and used throughout.")
    a("")
    a("### Per-session: how many major moves, and how many concluded")
    a("")
    a("| date | major moves | concluded | by a major move | still given back |")
    a("|---|---:|---:|---:|---:|")
    for d in have:
        r = res[d][str(w)]
        a(f"| {d} | {r['major']} | {r['concluded']} | {r['concluded_by_major']} "
          f"| {r['still_being_given_back']} |")
    a("")
    n_maj = [res[d][str(w)]["major"] for d in have]
    n_con = [res[d][str(w)]["concluded"] for d in have]
    a(f"**Moves per session:** median **{statistics.median(n_maj):g}**, "
      f"range **{min(n_maj)}–{max(n_maj)}**.")
    a("")
    a(f"**Your expectation was 2–4 per day.** Observed median "
      f"**{statistics.median(n_maj):g}** — "
      + ("inside that band."
         if 2 <= statistics.median(n_maj) <= 4 else
         "**outside** that band, which is a finding worth your eye against the chart."))
    a("")
    a("### Every major move, with its conclusion")
    a("")
    a("| date | leg | dir | min | pts | consumed pt | consumed % | concluded | by major |")
    a("|---|---|---|---:|---:|---:|---:|:--:|:--:|")
    for d in have:
        for c in res[d][str(w)]["conclusions"]:
            a(f"| {d} | {c['start_hm']}–{c['end_hm']} | {c['direction']} "
              f"| {c['minutes']} | {c['pts']} | {c['consumed_pts']} "
              f"| {c['consumed_pct']} "
              f"| {'**YES**' if c['concluded'] else 'no'} "
              f"| {'YES' if c['concluded_by_major'] else 'no'} |")
    a("")

    a("## What to verify against the chart")
    a("")
    a("- Do the flagged legs land where you see a genuinely large move?")
    a("- **Direction first** — if the flagged moves disagree with the chart's")
    a("  direction, the leg detection is wrong, not the threshold.")
    a("- Is a 3-minute 60pt spike a major move or a wick? The length ladder")
    a("  exists precisely because that call is a judgement, not a fact.")
    a("- Any move you would call major that is missing here is a **grain**")
    a("  problem, not a threshold problem. Do not fix it by lowering a gate.")
    a("")
    a("## Known limits")
    a("")
    a("1. **No cross-session result yet.** By design — the scan is last.")
    a("2. **Legs are retrospective.** SMC BOS/CHOCH adds a causal verdict")
    a("   (`shared/smc_structure.py`); that is the next tool, not this one.")
    a("3. **No outcome grading.** Whether a major move is later given back is")
    a("   Event 7's question, and `shared/consumption.py` already answers it —")
    a("   reuse, do not rebuild.")
    a("4. **Pure price geometry.** No volume, no news, no session context.")
    a("5. **Not a strategy.** It labels bars. It has no opinion about edges.")
    a("")

    # Dated run: write to dated output path, never overwrite the 17-session artifact
    if dates:
        stamp = dates[0] if len(dates) == 1 else f"{dates[0]}..{dates[-1]}"
        out_md = SECTION / f"12-1pm_moves_{stamp}.md"
        out_json = REPORTS / f"event_1200_major_moves_{stamp}.json"
    else:
        out_md = OUT
        out_json = REPORTS / "event_1200_major_moves.json"
    out_md.write_text("\n".join(L) + "\n", encoding="utf-8")
    REPORTS.mkdir(parents=True, exist_ok=True)
    out_json.write_text(
        json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(f"wrote {out_md}")
    print(f"wrote {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
