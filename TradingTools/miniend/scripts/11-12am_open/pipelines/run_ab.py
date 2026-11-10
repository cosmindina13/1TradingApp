"""A/B: the atom census vs minimum-separation pivot legs.

    "E:/1TradingApp/.venv/Scripts/python.exe" run_ab.py
    "E:/1TradingApp/.venv/Scripts/python.exe" run_ab.py 2026-08-18 2026-08-14
    "E:/1TradingApp/.venv/Scripts/python.exe" run_ab.py --dates 2026-08-18 --depths 2 3 5

Runs BOTH approaches on the same bars and writes a side-by-side .md so the
two can be compared instead of argued about.

WHY COMPARE AND NOT REPLACE. The census is a record: it labels every bar and
discards nothing. The pivot detector is a structure: it is sparse by
construction, and a pivot it does not find is a pivot that does not exist in
its output. Those are different jobs. The question this answers is whether
the pivot legs are USEFUL as a second view, not which one is correct.

Everything here is PROVISIONAL. `depth` is swept and published as a LADDER,
never a single chosen value (PLAN.md, zigzag threshold ladder).

WINDOW: census scan 10:40-12:30 UTC half-open; the 11:00-12:00 measured frame
is applied by the detector.
POPULATION: default = the 17 usable sessions of 20 candidate dates via
`shared/population.usable_sessions`; the three overnight-rollover days
(2026-07-31, 2026-08-05, 2026-08-11) are excluded, never "missing". The old
hardcoded default was the single literal 2026-08-18.
AUTHORITY: `python run_section.py --only ladder_ab` (also runnable standalone).

`reports/pivot_depth_ladder.json` is the MEASURED record; the Markdown prose
is not. Per depth it carries `legs_n` (pivot legs pooled over the whole
population), `sessions_n` (population sessions that returned bars in the scan
window), `median_leg_bars` (median of `leg["bars"]` pooled over every leg of
that depth - not a median of per-session medians) and `agree_with_census_n`
(legs whose BOTH anchors sit on a census segment boundary of the SAME session).

READ `agree_with_census_n` FOR WHAT IT IS: anchor coincidence only. The census
runs at ~1.4 bars/segment, so most bars are already a segment edge and this
count is high at every depth. It answers "do pivots land where the census
changes label", NOT "do the two views name the same structure" - a strong
reading would need a direction test that does not exist yet.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from detect_atoms import AtomConfig, census  # noqa: E402
from pivot_separation import (  # noqa: E402
    alternating_pivots, legs_from_pivots, pivots_by_separation,
)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.population import usable_sessions  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
SECTION = Path(__file__).resolve().parent.parent
REPORTS = SECTION / "findings"
OUT = SECTION / "reports" / "event_1100_ladder_vs_pivots.md"
DEPTHS = (1, 2, 3, 4, 5, 6, 8, 10)

#: the clock lives at the call site, not in the detector (V8).
SCAN_LO, SCAN_HI = 640, 750
MEASURED_LO, MEASURED_HI = 660, 720
ZONES = (("SCAN_PRE", 640, 660), ("EARLY_LEG", 660, 690),
         ("LATE_LEG", 690, 720), ("SCAN_POST", 720, 750))


def fetch(date_str: str) -> list[tuple]:
    hh, mm = divmod(SCAN_LO, 60)
    eh, em = divmod(SCAN_HI, 60)
    with duckdb.connect(DB, read_only=True) as con:
        return con.execute(
            "SELECT bucket, open, high, low, close FROM bars_1min "
            "WHERE instrument = 'NQ' AND CAST(bucket AS DATE) = ? "
            "AND bucket >= ? AND bucket < ? ORDER BY bucket",
            [date_str, f"{date_str} {hh:02d}:{mm:02d}:00",
             f"{date_str} {eh:02d}:{em:02d}:00"],
        ).fetchall()


def day_scale_pts(bars) -> float:
    r = sorted(b[2] - b[3] for b in bars)
    n = len(r)
    if n == 0:
        return 0.0
    m = n // 2
    return r[m] if n % 2 else (r[m - 1] + r[m]) / 2


def pivot_stats(legs, n_pivots: int, scale: float) -> dict:
    if not legs:
        return {"pivots": n_pivots, "legs": 0, "up": 0, "down": 0,
                "median_pts": 0.0, "median_bars": 0, "sub_floor": 0}
    sizes = sorted(l["net_pts"] for l in legs)
    bars_ = sorted(l["bars"] for l in legs)
    # a leg is "below floor" if it never travelled a meaningful share of the
    # day's own bar range - the same relative yardstick the census uses.
    floor = max(2.0, 0.60 * scale)
    return {
        "pivots": n_pivots, "legs": len(legs),
        "up": sum(1 for l in legs if l["direction"] == "UP"),
        "down": sum(1 for l in legs if l["direction"] == "DOWN"),
        # FULL SPREAD, not a bare median. A median barely moves when the
        # sample halves, so it hid whether coarser depth produced FEWER but
        # BIGGER legs or just fewer legs. min/p25/med/p75/max shows that.
        "min_pts": round(sizes[0], 2), "p25_pts": round(sizes[len(sizes)//4], 2),
        "median_pts": round(sizes[len(sizes)//2], 2),
        "p75_pts": round(sizes[(3*len(sizes))//4], 2),
        "max_pts": round(sizes[-1], 2),
        "median_bars": bars_[len(bars_)//2],
        "sub_floor": sum(1 for l in legs if l["net_pts"] < floor),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dates", nargs="*",
                    help="explicit YYYY-MM-DD sessions "
                         "(default: the shared 17-session population)")
    ap.add_argument("--dates", dest="dates_opt", nargs="*", default=[],
                    help="same as the positional dates; both are concatenated")
    ap.add_argument("--depths", nargs="*", type=int, default=list(DEPTHS),
                    help="zigzag separation ladder "
                         f"(default: {' '.join(str(d) for d in DEPTHS)})")
    ns = ap.parse_args()
    dates = list(ns.dates) + list(ns.dates_opt)
    depths = tuple(ns.depths) or DEPTHS

    if dates:
        population: dict = {"sessions": dates, "n_sessions": len(dates)}
    else:
        con = duckdb.connect(DB, read_only=True)
        try:
            dates, population = usable_sessions(con, "bars_1min")
        finally:
            con.close()

    #: depth -> pooled counts over the whole population (the JSON artifact)
    ladder: dict[str, dict] = {
        str(d): {"legs_n": 0, "sessions_n": 0, "leg_bars": [],
                 "agree_with_census_n": 0}
        for d in depths}

    lines: list[str] = []
    a = lines.append

    a("# Tool 2 — census vs minimum-separation pivots")
    a("")
    a("**A/B of two ways to find structure in the same bars.**")
    a("")
    a("| | Census (current) | Pivot legs (new) |")
    a("|---|---|---|")
    a("| Idea | label every bar, merge, compose | find turning points, connect |")
    a("| Discards | **nothing** | everything between pivots |")
    a("| Natural unit | segment / structure | leg |")
    a("| Scale knob | `min_run_bars`, `max_pattern_bars` | `depth` |")
    a("")
    a("They are **not competitors.** The census is a record; the pivot detector")
    a("is a structure. A pivot it fails to find simply is not in its output.")
    a("")
    a("The idea is `scipy.signal.find_peaks(series, distance=depth)` — a pivot")
    a("must be at least `depth` bars from the last one. Taken from")
    a("[liraeng/ta-zigzag-indicator](https://github.com/liraeng/ta-zigzag-indicator)")
    a("(MIT). Reimplemented in numpy because **scipy is not installed here**;")
    a("that package also deletes pivots below a percent threshold (this census")
    a("never discards) and its ROI helper references an undefined `paper_fees`")
    a("global, so it cannot run unmodified.")
    a("")
    a("> **PROVISIONAL.** `depth` has no calibration. The ladder below is the")
    a("> result; no single value is a finding. n is small and every day is a")
    a("> *named* example day — falsification only, never calibration.")
    a("")

    for date_str in dates:
        bars = fetch(date_str)
        if not bars:
            a(f"## {date_str} — NO DATA in scan window")
            a("")
            continue
        scale = day_scale_pts(bars)
        c = census(bars, AtomConfig(conflict_body_frac=0.30, flat_range_pts=2.0,
                                    relative_flat_frac=0.60, max_pattern_bars=15,
                                    min_run_bars=2, status="provisional"),
                   scan_lo=SCAN_LO, scan_hi=SCAN_HI,
                   measured_lo=MEASURED_LO, measured_hi=MEASURED_HI,
                   zones=ZONES)
        segs, pats = c["segments"], c["patterns"]
        named = [p for p in pats if p["named"]]
        conf = sum(1 for s in segs if s.get("confirmed"))
        # one census per session, reused by every depth below
        boundaries = ({s["start_time"] for s in segs}
                      | {s["end_time"] for s in segs})

        a(f"## {date_str}")
        a("")
        a(f"- {len(bars)} bars, 10:40–12:30 · day median bar range **{scale:.2f}pt**")
        a(f"- census: {len(segs)} segments, {conf} confirmed, "
          f"{len(named)}/{len(pats)} patterns named")
        a(f"- census density: **{len(bars)/max(len(segs),1):.2f} bars/segment**")
        a("")

        a("### Pivot legs across the depth ladder")
        a("")
        a("| depth | pivots | legs | UP | DOWN | min | p25 | med | p75 | max | med bars | sub-floor |")
        a("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for d in depths:
            pivots_d = alternating_pivots(bars, d)
            legs_d = legs_from_pivots(bars, pivots_d)
            s = pivot_stats(legs_d, len(pivots_d), scale)
            a(f"| {d} | {s['pivots']} | {s['legs']} | {s['up']} | {s['down']} "
              f"| {s['min_pts']:.2f} | {s['p25_pts']:.2f} | {s['median_pts']:.2f} "
              f"| {s['p75_pts']:.2f} | {s['max_pts']:.2f} "
              f"| {s['median_bars']} | {s['sub_floor']} |")
            pooled = ladder[str(d)]
            pooled["sessions_n"] += 1
            pooled["legs_n"] += len(legs_d)
            pooled["leg_bars"].extend(l["bars"] for l in legs_d)
            pooled["agree_with_census_n"] += sum(
                1 for l in legs_d
                if l["start_time"] in boundaries and l["end_time"] in boundaries)
        a("")
        a("`depth` is the scale knob: larger = coarser. Read the whole ladder —")
        a("a single chosen number would be meaningless (PLAN.md).")
        a("")

        d0 = 3
        pivots = alternating_pivots(bars, d0)
        legs = legs_from_pivots(bars, pivots)
        if legs:
            a(f"<details><summary>Pivot legs at depth={d0}, in time order</summary>")
            a("")
            a("| # | start | end | bars | dir | pts |")
            a("|---:|---|---|---:|---|---:|")
            for i, l in enumerate(legs, 1):
                a(f"| {i} | {str(l['start_time'])[11:16]} | {str(l['end_time'])[11:16]} "
                  f"| {l['bars']} | {l['direction']} | {l['net_pts']:.2f} |")
            a("")
            a("</details>")
            a("")

        namedc: dict[str, int] = {}
        for p in named:
            namedc[p["pattern"]] = namedc.get(p["pattern"], 0) + 1
        if namedc:
            a("### Census structures, for comparison")
            a("")
            a("| structure | count |")
            a("|---|---:|")
            for k, v in sorted(namedc.items(), key=lambda kv: -kv[1]):
                a(f"| {k} | {v} |")
            a("")

    a("## How to read the comparison")
    a("")
    a("1. **Census density** near 1.0–1.5 means the census is too fine to be")
    a("   useful. The pivot legs at a comparable `depth` are the denser view.")
    a("2. **`sub-floor`** is the pivot version of noise: legs that never")
    a("   travelled a meaningful share of the day's range. If it is large, the")
    a("   depth is too small. Unlike the census these legs are simply absent —")
    a("   which is the one real weakness of this approach.")
    a("3. **median bars** is the duration measure you asked for. A usable depth")
    a("   gives legs of a few minutes, not 1 and not 40.")
    a("4. If pivot legs look clean but the census structures still match the")
    a("   chart, **use both**: pivots for legs and triggers, census for the")
    a("   record and the structures.")
    a("")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (REPORTS / "pivot_depth_ladder.json").write_text(json.dumps({
        "depths": list(depths),
        "status": "provisional",
        "window": {"scan_min_of_day": [SCAN_LO, SCAN_HI],
                   "measured_min_of_day": [MEASURED_LO, MEASURED_HI]},
        "population": population,
        "sessions_n": max((v["sessions_n"] for v in ladder.values()), default=0),
        "ladder": {
            d: {"legs_n": v["legs_n"],
                "sessions_n": v["sessions_n"],
                "median_leg_bars": (statistics.median(v["leg_bars"])
                                    if v["leg_bars"] else None),
                "agree_with_census_n": v["agree_with_census_n"]}
            for d, v in ladder.items()},
    }, indent=2), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
