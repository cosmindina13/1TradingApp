"""SMC-defined structures across sessions: legs, boxes, ladders, direction.

    "E:/1TradingApp/.venv/Scripts/python.exe" run_structures.py [date ...]

Writes event_1100_structures.md + reports/event_1100_structures.json.

- WINDOW: 10:40-12:30 UTC scan; the 11:00-12:00 section is the measured frame.
- POPULATION: 17 usable sessions of 20 candidate dates via `shared/population.usable_sessions`; the three overnight-rollover days (2026-07-31, 2026-08-05, 2026-08-11) are excluded, never "missing".
- AUTHORITY: `python run_section.py --only structures` (also runnable standalone).

THE USER'S RULING (2026-09-29). Two filters worked and disagreed, so
structure is decided by SMC, not by the atom census:

  * SMC may be imprecise mid-move; that is acceptable. The only question
    that survives is "was a real give-back registered, or is it noise we
    should not care about".
  * A structure is named only when it is a MAJOR event. Micro-movements
    are reported as legs and never named - they do not repeat at the same
    place and time, so there is nothing to validate.
  * Per event the two numbers that matter are event LENGTH and value LOST
    versus the initial leg that initiated the event.
  * A ladder is a COUNT of same-direction steps, not a named shape.

OUTPUT ORDER follows the staged plan: the two basic validations first, the
BOX threshold ladder second, per-session detail last. A rate is never
published before the yes/no it depends on, and every rate carries its
numerator and denominator.
"""

from __future__ import annotations

import argparse
import json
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
    BOX, BOX_PCT_LADDER, COUNTER_LEG_LADDER, LADDER_STEP, V, analyse,
    ladder_count,
)
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
REPORTS = SECTION / "findings"
OUT = SECTION / "reports" / "event_1100_structures.md"

SCAN_LO, SCAN_HI = 640, 750   # 10:40-12:30
#: Fractal windows. Published as a ladder; the whole ladder is read, never
#: one row. 2 is mid-range, not an edge.
WINDOWS = (2, 3, 5)
#: The configured box threshold sits mid-ladder on purpose.
BOX_PCT = 50.0
#: The ONE session rendered in section 5. Every other session's detail stays
#: in findings/event_1100_structures.json - all 17 was noise (user, Phase 2).
EXAMPLE_DATE = "2026-08-18"


def fetch(con, date_str):
    def t(m):
        return f"{date_str} {m//60:02d}:{m%60:02d}:00"
    return con.execute(
        "SELECT bucket, open, high, low, close FROM bars_1min "
        "WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
        "AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [date_str, t(SCAN_LO), t(SCAN_HI)]).fetchall()


def main() -> int:
    global SCAN_LO, SCAN_HI, WINDOWS, BOX_PCT
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dates", nargs="*", help="explicit YYYY-MM-DD sessions (default: shared population)")
    ap.add_argument("--date", action="append", default=[], help="session (repeatable); same as positional")
    ap.add_argument("--scans", default="640,750", help="scan window LO,HI in minutes after midnight (default 640,750)")
    ap.add_argument("--windows", default="2,3,5", help="fractal window ladder, comma list (default 2,3,5)")
    ap.add_argument("--box-pct", type=float, default=50.0, help="box threshold (default 50.0)")
    a = ap.parse_args()
    SCAN_LO, SCAN_HI = (int(x) for x in a.scans.split(","))
    WINDOWS = tuple(int(x) for x in a.windows.split(","))
    BOX_PCT = a.box_pct
    dates = list(a.dates) + list(a.date)
    with duckdb.connect(DB, read_only=True) as con:
        if dates:
            ds = dates
        else:
            # Population is owned by shared/population.py. The old query
            # swept a whole CALENDAR YEAR, which pulled in the three
            # overnight-rollover dates (07-31, 08-05, 08-11). They hold no
            # 10:40-12:30 session, so every rate here was divided by 20
            # instead of 17. A silently wrong denominator is worse than a
            # small one: the count looks complete.
            ds, _pop_prov = usable_sessions(con, "bars_1min")
        cache = {d: fetch(con, d) for d in ds}
        sessions = {}
        for d in ds:
            row = {}
            for w in WINDOWS:
                rec = analyse(cache[d], window=w, box_pct=BOX_PCT)
                if rec.get("status") == "NO_LEGS":
                    rec["status"] = "INSUFFICIENT_DATA"
                    rec["reason"] = "no qualifying legs"
                row[str(w)] = rec
            sessions[d] = row

    n = len(ds)
    have = [d for d in ds if sessions[d]["2"]["status"] == "OK"]
    base = sessions[have[0]]["2"] if have else {}

    L = []
    a = L.append
    a("# Tool 5 — `event_1100_structures` — SMC-defined boxes / V / ladders")
    a("")
    a("**SMC decides structure. The atom census is the record, not the authority.**")
    a("")
    a("**Status: ANALYSIS TOOL, not a standing report — deploy for a requested day instead of reading all sessions.**")
    a("")
    a("| | |")
    a("|---|---|")
    a("| Engine | `shared/smc_events.py` over `shared/smc_pyvsmc_package.py` (pyvsmc) |")
    a("| Data | `replaydata.duckdb`, `bars_1min`, NQ, 10:40–12:30 |")
    a(f"| Sessions | **{n}** with data |")
    a("| Fractal windows | 2 / 3 / 5 — read the whole ladder |")
    a("| Break rule | `close` — a level must be closed through, not wicked |")
    a("| Box threshold | published as a ladder, never one chosen value |")
    a("")
    a("> **PROVISIONAL.** n is small and every day is a *named* example day —")
    a("> falsification only, never calibration. Rates carry numerator and")
    a("> denominator. The census `V`/`BOX`/`LADDER` grammar is **not** used")
    a("> here: it named ~6% of shapes because its grain is too fine.")
    a("")
    a("## Why this tool exists")
    a("")
    a("Two filters worked and gave different answers, and we cannot check every")
    a("day to see which is right. So structure is decided by the one filter that")
    a("survived the noise: **SMC.** It may be imprecise in the middle of a move —")
    a("acceptable, because the only question that matters is whether a real")
    a("give-back was *registered* or not.")
    a("")
    a("Three consequences, all from the user's ruling:")
    a("")
    a("1. **A structure is named only when it is a major event.** Micro-movements")
    a("   are reported as legs and never named — they do not repeat at the same")
    a("   place and time, so there is nothing to validate.")
    a("2. **The two numbers per event are length and value lost** versus the")
    a("   initial leg that initiated the event, as a percentage of that leg.")
    a("3. **A ladder is a count of same-direction steps**, not a named shape. Two")
    a("   V's that alternate direction are a zigzag, not a staircase.")
    a("")
    a("## 1. The two basic validations (asked for first)")
    a("")
    a("| Validation | Result |")
    a("|---|---|")
    a(f"| sessions with at least one named structure | **{len(have)}/{n}** |")
    tot_legs = sum(sessions[d]["2"]["counts"]["named_legs"] for d in have)
    tot_box = sum(sessions[d]["2"]["counts"]["box"] for d in have)
    if have:
        a(f"| named structures that are boxes | **{tot_box}/{tot_legs}** |")
        a(f"| **BOX counted as a real give-back** (registered drop) | "
          f"**{'yes' if tot_box else 'no'}** |")
    a("")
    a("A session with no named structure is a result, not a gap. Its legs are")
    a("still counted in `sub_floor_legs`.")
    a("")
    a("## 2. Market direction")
    a("")
    a("Reported two ways because they can disagree — a market can have more UP")
    a("legs and still finish lower. Neither number alone is the answer.")
    a("")
    a("| date | direction | UP legs | DOWN legs | UP pts | DOWN pts | net pts |")
    a("|---|---|---:|---:|---:|---:|---:|")
    for d in have:
        m = sessions[d]["2"]["direction"]
        a(f"| {d} | **{m['direction']}** | {m['up_legs']} | {m['down_legs']} "
          f"| {m['up_pts']} | {m['down_pts']} | {m['net_pts']} |")
    a("")
    a("## 3. Structure mix, and the BOX threshold ladder")
    a("")
    a("A V and a ladder step are separated by **structure, not size** — the next")
    a("leg's direction. Size's only job is BOX-vs-V: a give-back at/above")
    a("`box_pct` of the initiating leg is a BOX, below it a V. Published as a")
    a("ladder; a result that only holds at one setting is a threshold artefact.")
    a("")
    a("| box_pct | boxes | of named structures | sessions with >=1 box |")
    a("|---:|---:|---:|---:|")
    for p in BOX_PCT_LADDER:
        rs = [analyse(cache[d], window=2, box_pct=p) for d in have]
        b = sum(r["counts"]["box"] for r in rs)
        s = sum(1 for r in rs if r["counts"]["box"])
        share = (f"{100*b/tot_legs:.0f}%" if tot_legs else "-")
        a(f"| {p:g}% | {b}/{tot_legs} | {share} | {s}/{len(have)} |")
    a("")
    a("| counter_leg_frac | max steps, median across sessions | sessions with a ladder |")
    a("|---:|---:|---:|")
    for cf in COUNTER_LEG_LADDER:
        steps = []
        hits = 0
        for d in have:
            r = analyse(cache[d], window=2, box_pct=BOX_PCT)
            n = ladder_count([s for s in r["structures"] if s["leg"]["named"]],
                             counter_frac=cf)["max_same_direction_steps"]
            steps.append(n)
            hits += 1 if n >= 3 else 0
        med = sorted(steps)[len(steps) // 2] if steps else None
        a(f"| {cf:g} | {med} | {hits}/{len(have)} |")

    a("## 4. Ladders — a count, not a label")
    a("")
    a("| date | max same-direction steps | ladder? |")
    a("|---|---:|---|")
    for d in have:
        Ld = sessions[d]["2"]["ladder"]
        a(f"| {d} | {Ld['max_same_direction_steps']} "
          f"| {'yes' if Ld['is_ladder'] else 'no'} |")
    a("")
    a("## 5. Per-session detail")
    a("")
    example = [EXAMPLE_DATE] if EXAMPLE_DATE in have else []
    if not example:
        a(f"**{EXAMPLE_DATE} is not part of this run**, so no example is shown.")
        a("")
    for d in example:
        r = sessions[d]["2"]
        c = r["counts"]
        a(f"### {d} — **{r['direction']['direction']}**, {c['named_legs']} named "
          f"of {c['legs']} legs")
        a("")
        a("| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |")
        a("|---|---|---|---:|---:|---:|---:|---|")
        for s in r["structures"]:
            lg, rt, v = s["leg"], s["retrace"], s["verdict"] or {}
            mark = "" if lg["named"] else " _(sub-floor)_"
            a(f"| {lg['structure']}{mark} | {lg['start_hm']}–{lg['end_hm']} "
              f"| {lg['direction']} | {lg['bars']} | {lg['pts']} "
              f"| {rt['retraced_pts']} | {rt['retraced_pct_of_leg']} "
              f"| {v.get('kind','—')} |")
        a("")
        if r["boxes"]:
            a(f"**Boxes: median event length {r['median_event_bars']} bars, "
              f"median value lost {r['median_lost_pct']}% of the initial leg.**")
            a("")
        a("**What to verify against the chart:** do the BOX rows land where you")
        a("see a real give-back rather than a wick? The `lost % of leg` column is")
        a("the one to sanity-check — if it reads 90% for a 2pt wobble, the grain")
        a("is too fine and the grain is the problem, not the threshold.")
    a("")
    a("Full per-session detail for every session is in `findings/event_1100_structures.json`; request a date and it will be rendered on demand.")
    a("")

    a("## Known limits")
    a("")
    a("1. **The sub-floor count is a design choice, not a finding.** Legs under")
    a("   the floor are counted, never deleted, so nothing disappears.")
    a("2. **`box_pct` is uncalibrated.** It is published as a ladder. The only")
    a("   available calibration remains chart verification on named days.")
    a("3. **pyvsmc is pure price geometry** — no volume, no clock, no notion of")
    a("   what 'big' means today. The day-relative yardstick is the census's;")
    a("   this tool uses the *event's own leg* as the yardstick instead.")
    a("4. **Not a strategy.** It labels bars. It has no opinion about edges.")
    a("")

    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    (REPORTS / "event_1100_structures.json").write_text(
        json.dumps(sessions, indent=2, default=str), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
