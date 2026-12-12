"""Markdown for the 12-1pm major moves — the text half of `pipelines/run_major_moves.py`.

Split out at Step 5 of `docs/PHASE1_TOOL_VERDICTS.md` so the pipeline measures and
this module prints. Every line below was lifted verbatim out of
`run_major_moves.main()`, so the published report is byte-identical.

The three ladders (size, length, window) and the consumption ladder re-run the
pipeline's own `measure()` over the bar cache the caller hands in — a ladder being
printed, not a second opinion. The rungs, the clock and the window all arrive as
arguments; none is restated here.
"""

from __future__ import annotations

import statistics
from typing import Any, Callable, Mapping, Sequence


def render_coverage_markdown(pop_note: str, n: int) -> str:
    """The header-only report for a population with no measurable session.

    Lifted verbatim from the old early-return branch: same text, same trailing
    blank line, so an unmeasurable population still emits a byte-identical file.
    """
    branches = ["# 12–1pm — major market moves", "",
                "| | |", "|---|---|",
                f"| Population | {pop_note} |",
                f"| Sessions measured | **0/{n}** |",
                "| Status | **COVERAGE** — no session in the population "
                "has a complete 12:00–13:00 hour |", ""]
    return "\n".join(branches) + "\n"


def render_markdown(*, res: Mapping[str, Mapping[str, Any]],
                    cache: Mapping[str, Sequence[tuple]],
                    have: Sequence[str], n: int, window: int,
                    size_pct: float, min_minutes: int, pop_note: str,
                    measure: Callable[..., Any],
                    clock: Mapping[str, Any],
                    ladders: Mapping[str, Any]) -> str:
    """Return the whole `12-1pm_moves.md` body, trailing newline included."""
    # Bind the names the extracted body was written against.
    w = window  # the body's local name for the fractal window
    SIZE_LADDER = ladders["size"]
    MINUTES_LADDER = ladders["minutes"]
    WINDOWS = ladders["windows"]
    CONSUMED_LADDER = ladders["consumed"]
    CONSUMED_PCT = ladders["consumed_pct"]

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
    a(f"| Population | {pop_note} |")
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
    # --- AT A GLANCE ----------------------------------------------------
    # Counts only. `tot_legs`/`tot_major` are the same sums section 1 prints;
    # the conclusion counts come from re-running the pipeline's own `measure()`
    # with exactly the arguments section 7's ladder uses, so the two agree by
    # construction. Nothing is measured differently and no number is invented.
    tot_legs = sum(res[d][str(w)]["legs"] for d in have)
    tot_major = sum(res[d][str(w)]["major"] for d in have)
    p40 = 40.0 if 40.0 in CONSUMED_LADDER else min(CONSUMED_LADDER)

    def _concluded_at(cp: float) -> int:
        rows = [measure(cache[d], window=w, consumed_pct=cp, size_pct=size_pct,
                        min_minutes=min_minutes, clock=clock) for d in have]
        return sum(r["concluded"] for r in rows)

    a("## AT A GLANCE")
    a("")
    a("| read this | value |")
    a("|---|---|")
    a(f"| legs clearing both gates | **{tot_major}/{tot_legs}** legs |")
    a(f"| sessions with ≥1 major move | "
      f"**{sum(1 for d in have if res[d][str(w)]['major'])}/{len(have)}** sessions |")
    a(f"| concluded at the working default {CONSUMED_PCT:g}% | "
      f"**{_concluded_at(CONSUMED_PCT)}/{tot_major}** major moves |")
    a(f"| concluded at {p40:g}% (user's original) | "
      f"**{_concluded_at(p40)}/{tot_major}** major moves |")
    a("")
    a("**Read first:** the ladder — a conclusion at 40% is a pause, at 60%+ "
      "it is a turn.")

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
    a("`../11-12am_open/docs/KNOWN_ISSUES.md` #2.")
    a("")
    a("Micro-movements are never named. They do not repeat at the same place")
    a("at the same time, so there is nothing to validate — the ruling from")
    a("11–12am on 2026-09-29, carried over.")
    a("")

    a(f"## 1. Summary at window={w}, size ≥{size_pct:g}%, ≥{min_minutes} min")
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
    a(f"Length fixed at {min_minutes} min. Published as a ladder: a result that only holds")
    a("at one setting is a threshold artefact.")
    a("")
    a("| size ≥ | major legs | of all legs | sessions with ≥1 |")
    a("|---:|---:|---:|---:|")
    for s in SIZE_LADDER:
        rows = [measure(cache[d], window=w, size_pct=s,
                         min_minutes=min_minutes, clock=clock) for d in have]
        m = sum(r["major"] for r in rows)
        hit = sum(1 for r in rows if r["major"])
        share = f"{100*m/tot_legs:.0f}%" if tot_legs else "-"
        a(f"| {s:g}% | {m}/{tot_legs} | {share} | {hit}/{len(have)} |")
    a("")
    a("## 4. Length ladder — how many legs clear the gate")
    a("")
    a(f"Size fixed at {size_pct:g}%.")
    a("")
    a("| ≥ min | major legs | of all legs | sessions with ≥1 |")
    a("|---:|---:|---:|---:|")
    for mm in MINUTES_LADDER:
        rows = [measure(cache[d], window=w, min_minutes=mm,
                         size_pct=size_pct, clock=clock) for d in have]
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
        rows = [measure(cache[d], window=ww, size_pct=size_pct,
                         min_minutes=min_minutes, clock=clock) for d in have]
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
    a("## 7. The conclusion rule — when is a major move over?")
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
    a(f"At window={w}, size ≥{size_pct:g}%, ≥{min_minutes} min. **{len(have)}** sessions.")
    a("")
    a("| consumed ≥ | concluded (adverse) | concluded (by a major move) | still being given back at 13:00 |")
    a("|---:|---:|---:|---:|")
    for cp in CONSUMED_LADDER:
        rows = [measure(cache[d], window=w, consumed_pct=cp,
                         size_pct=size_pct, min_minutes=min_minutes,
                         clock=clock) for d in have]
        c = sum(r["concluded"] for r in rows)
        cm = sum(r["concluded_by_major"] for r in rows)
        op = sum(r["still_being_given_back"] for r in rows)
        tag = "  ← user's original 40%" if cp == 40.0 else ("  ← **working default**" if cp == CONSUMED_PCT else "")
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
    a("   (`shared/smc_pyvsmc_package.py`); that is the next tool, not this one.")
    a("3. **No outcome grading beyond give-back.** Whether a major move is")
    a("   later given back is Event 7's question, and `shared/consumption.py`")
    a("   does **not** answer it: that module grades ONE wide 10:40–12:00")
    a("   event capped at 100% consumption, while this study grades per-leg")
    a("   12:00–13:00 major moves with no cap. Different question, different")
    a("   unit — reuse is not available, and this section must not claim it.")
    a("4. **Pure price geometry.** No volume, no news, no session context.")
    a("5. **Not a strategy.** It labels bars. It has no opinion about edges.")
    a("")
    return "\n".join(L) + "\n"
