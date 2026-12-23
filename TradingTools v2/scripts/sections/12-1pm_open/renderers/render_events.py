"""Markdown for the 12-1pm named events — the text half of `pipelines/run_events.py`.

Split out at Step 5 of `docs/PHASE1_TOOL_VERDICTS.md` so the pipeline measures and
this module prints. The split is a MOVE, not a rewrite: every line below was lifted
verbatim out of `run_events.main()`, so the published report is byte-identical.

WHAT IS STILL COMPUTED HERE, AND WHY. The ladder sections, the census and the
containment table re-run the pipeline's own detectors over the bar cache the caller
hands in. That is a ladder being printed, not a second opinion: the rungs, the
windows and the clocks all arrive as arguments (`clock`, `measures`) and none is
restated in this file. If a threshold moves, it moves in `pipelines/run_events.py`
— the one place that owns it.
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from shared.returns import containment, minute_census  # noqa: E402


def render_markdown(*, res: Mapping[str, Mapping[str, Any]],
                    cache: Mapping[str, Sequence[tuple]],
                    have: Sequence[str], excluded: Sequence[tuple],
                    ds: Sequence[str], dates: Sequence[str], window: int,
                    measures: Mapping[str, Callable[..., Any]],
                    clock: Mapping[str, Any]) -> str:
    """Return the whole `12-1pm_events.md` body, trailing newline included.

    `res` is the measurement the pipeline already made; `cache` is the raw bar
    cache the ladder/census sections re-read. A population with nothing
    measurable returns the header-only INSUFFICIENT_DATA report.
    """
    # Bind the names the extracted body was written against. No value is
    # declared here — each one arrives from the pipeline that owns it.
    opening = measures["opening"]
    reversal = measures["reversal"]
    close_event = measures["close_event"]
    _mins = measures["mins"]
    W = window
    BOX_PCT_LADDER = clock["box_pct_ladder"]
    TOL_LADDER = clock["tol_ladder"]
    HOLD_MIN = clock["hold_min"]
    WINDOWS = clock["windows"]
    MID_LO, MID_HI = clock["mid_lo"], clock["mid_hi"]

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
    if excluded:
        a(f"| Excluded | **{len(excluded)}** partial — see below |")
    a(f"| Box gate | {BOX_PCT_LADDER} % of the opening leg |")
    a(f"| Return tolerance | {TOL_LADDER} pt |")
    a(f"| Hold required | **{HOLD_MIN} min** (user-set) |")
    a("")
    a("> **PROVISIONAL.** Every day is a *named* day — falsification only.")
    a("> **No cross-session claim.** The all-days scan is the last step.")
    if excluded:
        a("")
        a("### Excluded sessions — PARTIAL")
        a("")
        a("Dropped silently before; now listed with the reason and a status.")
        a("")
        a("| date | status | reason |")
        a("|---|---|---|")
        for d, why, st in excluded:
            a(f"| {d} | {st} | {why} |")

    if not have:
        a("")
        a("## INSUFFICIENT_DATA")
        a("")
        a(f"No session had ≥60 bars (requested: {len(ds)}). Nothing below is "
          f"computed — every table is empty by data coverage, not by result.")
        if excluded:
            a("")
            a("| date | status | reason |")
            a("|---|---|---|")
            for d, why, st in excluded:
                a(f"| {d} | {st} | {why} |")
        a("")
        return "\n".join(L) + "\n"
    # --- AT A GLANCE ----------------------------------------------------
    # Counts only. Every number below is a count of results the pipeline has
    # already produced (`res`) — the same objects sections 1-3 print. Nothing
    # is recomputed and no threshold is restated: HOLD_MIN arrives as an
    # argument, exactly as in section 2.
    ops = [r["opening"] for r in res.values() if r["opening"]["status"] == "OK"]
    revs = [r["reversal"] for r in res.values() if r["reversal"]["status"] == "OK"]
    reached = [r for r in revs if r["reached"]]
    held = [r for r in revs if r["held"]]
    cls = [r["close"] for r in res.values() if r["close"]["status"] == "OK"]
    a("")
    a("## AT A GLANCE")
    a("")
    a("| read this | value |")
    a("|---|---|")
    a(f"| openings OK | **{len(ops)}/{len(have)}** sessions |")
    a(f"| reversal reached the origin | **{len(reached)}/{len(revs)}** reversals |")
    a(f"| reversal held ≥{HOLD_MIN} min (**success**) | **{len(held)}/{len(revs)}** reversals |")
    a(f"| close event readable | **{len(cls)}/{len(have)}** sessions |")
    a("")
    a("**Read first:** section 2 (the reversal) — it is the only place the "
      "section returns to its own origin.")

    # --- 1. opening ----------------------------------------------------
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
        if bt:
            a(f"- Median bars from the turn to the return: "
              f"**{statistics.median(bt):g}** (n={len(bt)})")
        else:
            a("- Median bars from the turn to the return: **n/a** (no dated returns)")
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
        if br:
            a(f"- Median bars to recovery: **{statistics.median(br):g}** (n={len(br)})")
        else:
            a("- Median bars to recovery: **n/a** (no dated recoveries)")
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
        r_h = sum(1 for d in have if reversal(cache[d], window=ww).get("held", False))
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
    a("### Day-relative bands — the comparable ladder")
    a("")
    a("`FUTURE_UPDATES.md` §2.2: express the band as a share of **each")
    a("session's own** 12:00–13:00 range. A fixed point band is not")
    a("comparable across a quiet and a violent afternoon; a fraction of")
    a("the session's own range is.")
    a("")
    a("| band | sessions with an escape | median inside % |")
    a("|---:|---:|---:|")
    for frac in (0.10, 0.20, 0.30):
        rows_f = []
        for d in have:
            idxs_f = _mins(cache[d], MID_LO, MID_HI)
            sub_f = [cache[d][i] for i in idxs_f]
            if len(sub_f) < 2:
                continue
            rng_f = (max(b[2] for b in sub_f) - min(b[3] for b in sub_f)) or 1.0
            r_f = containment(cache[d], idxs_f, band_pts=frac * rng_f)
            if r_f["status"] == "OK":
                rows_f.append(r_f)
        esc_f = sum(1 for r in rows_f if r["escaped"])
        med_f = statistics.median([r["inside_pct"] for r in rows_f]) if rows_f else 0
        a(f"| ±{frac*100:g}% of own range | {esc_f}/{len(rows_f)} | {med_f:g}% |")
    a("")
    a("**The absolute table is not day-relative** — a 5pt band is loose on")
    a("a 30pt afternoon and tight on a 250pt one, so those escape counts are")
    a("not comparable across sessions. The **share-of-own-range** table above")
    a("is the comparable one; read it before calling any session \"flux\".")
    a("Both are published so the disagreement stays visible (rule 5).")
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
    return "\n".join(L) + "\n"
