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

POPULATION. 17 of the 20 dates in `bars_1min` carry a 12:00-13:00 hour.
The other three - 2026-07-31, 2026-08-05 and 2026-08-11 - are overnight
rollover days with NO session, so the section is unmeasurable there. They
are EXCLUDED, not missing: `shared/population.py` reports 17/20, and that
provenance is stated in the header table and written into the JSON as the
top-level `population` key.

WINDOWS (minute-of-day UTC, half-open):
  scan   11:40-13:00  full view; 11:40-12:00 is lead-in context
  major  12:00-13:00  the section proper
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
    analyse, build_legs, market_direction, retrace,
)

sys.path.insert(0, str(SECTION))
from renderers.render_major_moves import (  # noqa: E402
    render_coverage_markdown, render_markdown,
)

try:  # loaded by run_section.py: the section dir is on sys.path
    from pipelines import store_adapter  # noqa: E402
except ImportError:  # run directly: `python pipelines/run_major_moves.py`
    import store_adapter  # noqa: E402,F401
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
REPORTS = SECTION / "reports"
OUT = SECTION / "12-1pm_moves.md"

#: Clock windows for the 12-1pm section, minute-of-day UTC, half-open.
#: Hoisted into ONE mapping passed `main` -> `fetch` -> `measure` -> `in_major`
#: (R2): the clock is a parameter, not a literal read inside a function, so a
#: later section reuses this file without editing a constant in a body.
#: The values are today's published clocks and must not change.
WINDOW = {
    "scan_lo": 700, "scan_hi": 780,     # 11:40 - 13:00
    "major_lo": 720, "major_hi": 780,   # 12:00 - 13:00
}

#: The two free parameters, published as ladders per PLAN.md rule 5.
#: Sizes are a share of the session's own 12-13:00 range, in percent.
SIZE_LADDER = (20.0, 30.0, 40.0, 50.0)
MIN_MINUTES = 5
MINUTES_LADDER = (3, 5, 10, 15)
#: Fractal window for leg detection. Same ladder as tool 5.
WINDOWS = (2, 3, 5)

#: A complete 12:00-13:00 hour is 60 one-minute bars. Below that the section
#: span is set by a handful of bars and every small leg scores "major" (R8b),
#: so a short section is reported as COVERAGE and never graded. All 17 usable
#: sessions carry 60 bars, so this gate moves no published number today.
MIN_SECTION_BARS = 60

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
MINUTES_LADDER = (3, 5, 10, 15)


def fetch(con, date_str, window=WINDOW):
    def t(m):
        return f"{date_str} {m//60:02d}:{m%60:02d}:00"
    return con.execute(
        "SELECT bucket, open, high, low, close FROM bars_1min "
        "WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
        "AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [date_str, t(window["scan_lo"]), t(window["scan_hi"])]).fetchall()


def in_major(i, bars, window=WINDOW):
    m = bars[i][0].hour * 60 + bars[i][0].minute
    return window["major_lo"] <= m < window["major_hi"]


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
        i1 = m["_i1"]
        # The adverse anchor IS shared/smc_events.retrace - same start bar
        # (end_idx + 1), same worst-excursion loop, same percent-of-leg. A
        # leg ending on the last bar has no give-back window at all and the
        # shared loop would index past the slice, so state that zero here.
        if i1 < len(bars) - 1:
            rt = retrace(bars, {**m, "end_idx": i1}, stop_idx)
        else:
            rt = {"retraced_pts": 0.0, "retraced_pct_of_leg": 0.0,
                  "bars_to_retrace": 0}
        worst = rt["retraced_pts"]
        worst_i = i1 + rt["bars_to_retrace"]
        leg = m["pts"] or 0.0
        cpct = rt["retraced_pct_of_leg"]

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
            consumed_pct=CONSUMED_PCT, clock=WINDOW):
    """Legs in the 12-13:00 section, with the major ones flagged.

    The denominator is the session's OWN 12-13:00 range - the ALL-BAR high to
    low, exactly the `section_range_pts` printed in section 2 - never an
    absolute point value and never a percentage of price. A 30,000 index and a
    5,000 one are not comparable in percent-of-price, and mixing the two
    anchors is the error recorded in KNOWN_ISSUES #2.

    ONE denominator, deliberately. `build_legs` also publishes
    `pct_of_window_range`, but that divides by the PIVOT bars' span while this
    gate divides by every bar in the hour. Adopting the pivot span would
    restate every published size % - and the major counts built on it - for no
    better reason than two values sharing one name. The all-bar span is the
    anchor; `pct_of_window_range` is deliberately not used here.
    """
    idxs = [i for i, b in enumerate(bars) if in_major(i, bars, clock)]
    if not idxs:
        return {"status": "COVERAGE", "graded": False,
                "section_bars": 0, "reason": "NO_SECTION_BARS"}
    if len(idxs) < MIN_SECTION_BARS:
        return {"status": "COVERAGE", "graded": False,
                "section_bars": len(idxs), "reason": "SHORT_SECTION"}
    sub = [bars[i] for i in idxs]
    hi = max(b[2] for b in sub)   # B_HIGH
    lo = min(b[3] for b in sub)   # B_LOW
    span = hi - lo
    if span <= 0:
        return {"status": "COVERAGE", "graded": False,
                "section_bars": len(idxs), "reason": "FLAT_SECTION"}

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
    ap.add_argument("--date", action="append", dest="date_opt", metavar="date",
                    help="same as a positional date; run_section.py passes this")
    ap.add_argument("--window", type=int, default=2,
                    help="fractal window for leg detection (default 2)")
    ap.add_argument("--size-pct", type=float, default=30.0,
                    help="size gate, %% of the session's own 12-1pm range (default 30)")
    ap.add_argument("--min-minutes", type=int, default=MIN_MINUTES,
                    help="length gate in minutes (default %d)" % MIN_MINUTES)
    ap.add_argument("--db", default=DB,
                    help="DuckDB path (default %r)" % DB)
    ap.add_argument("--out", default=None,
                    help="output base path; default writes section-root/reports (dated run writes dated path)")
    args = ap.parse_args()
    dates = args.date_opt or args.dates
    db_path = args.db
    out_base = args.out
    w, size_pct, min_minutes = args.window, args.size_pct, args.min_minutes
    clock = WINDOW

    # The dated/root output path is chosen BEFORE the body so an unmeasurable
    # population can still emit a header instead of dying inside the report body.
    if dates:
        stamp = dates[0] if len(dates) == 1 else f"{dates[0]}..{dates[-1]}"
        out_md = SECTION / f"12-1pm_moves_{stamp}.md"
        out_json = REPORTS / f"event_1200_major_moves_{stamp}.json"
    else:
        out_md = OUT
        out_json = REPORTS / "event_1200_major_moves.json"

    with duckdb.connect(db_path, read_only=True) as con:
        if dates:
            ds = dates
            pop_prov = {"requested": list(ds), "n_sessions": len(ds)}
        else:
            ds, pop_prov = usable_sessions(con, "bars_1min")
        cache = {d: fetch(con, d, window=clock) for d in ds}
        windows = tuple(sorted(set(WINDOWS) | {w}))
        res = {d: {str(ww): measure(cache[d], window=ww, size_pct=size_pct,
                                    min_minutes=min_minutes, clock=clock)
                   for ww in windows}
               for d in ds}

    n = len(ds)
    have = [d for d in ds if res[d][str(w)]["status"] == "OK"]
    if "all_dates_in_table" in pop_prov:
        pop_note = (f"**{pop_prov['n_sessions']}/"
                    f"{pop_prov['all_dates_in_table']}** "
                    f"({len(pop_prov['excluded_rollover'])} rollover days "
                    f"excluded)")
    else:
        pop_note = f"**{pop_prov['n_sessions']}** requested session(s)"

    if not have:
        out_md.write_text(render_coverage_markdown(pop_note, n),
                          encoding="utf-8")
        print(f"wrote {out_md}")
        print(f"COVERAGE: 0/{n} sessions have a complete 12:00–13:00 hour",
              file=sys.stderr)
        return 1

    md = render_markdown(
        res=res, cache=cache, have=have, n=n, window=w,
        size_pct=size_pct, min_minutes=min_minutes, pop_note=pop_note,
        measure=measure, clock=clock,
        ladders={"size": SIZE_LADDER, "minutes": MINUTES_LADDER,
                 "windows": WINDOWS, "consumed": CONSUMED_LADDER,
                 "consumed_pct": CONSUMED_PCT},
    )


    out_md.write_text(md, encoding="utf-8")
    REPORTS.mkdir(parents=True, exist_ok=True)
    payload = {"population": pop_prov, **res}
    out_json.write_text(
        json.dumps(payload, indent=2, default=str), encoding="utf-8")

    # --- Restructure 2.0 / Phase 1: the same reading, mirrored into the DB ---
    # Only the WRITE is redirected to global_processed.duckdb; every measurement
    # above is untouched, and the JSON write stays (core.parity compares against
    # it, and deleting it is a later, separate step). `payload[d]` is exactly the
    # per-date sub-document parity extracts from this bundle.
    if store_adapter.USE_DB:
        for d in have:
            store_adapter.persist(d, "major_moves", payload[d])

    print(f"wrote {out_md}")
    print(f"wrote {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
