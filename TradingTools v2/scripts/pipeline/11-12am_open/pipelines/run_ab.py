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
(2026-07-31, 2026-08-05, 2026-08-11) are excluded, never "missing". The
population feeds the pooled ladder in the JSON; the REPORT renders a single
example session (`EXAMPLE_DATE`) unless the caller names dates.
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
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402



def pivots_by_separation(values, depth, kind):
    """Not supported post-retire: pivot extraction is inside build_legs now."""
    raise NotImplementedError(
        "pivots_by_separation retired with pivot_separation.py; "
        "use shared.smc_events.build_legs(bars, window=depth) instead")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.population import usable_sessions  # noqa: E402

# pivot_separation.py RETIRED 2026-11-18 (weakest of the four leg engines;
# nothing it produced was unavailable elsewhere). The depth ladder is now the
# smc_events fractal-window ladder -- `window` IS the depth knob, same integers.
from shared.smc_events import build_legs as _build_legs  # noqa: E402


def alternating_pivots(bars, depth):
    """Retired pivot_separation API -> smc_events.build_legs(window=depth)."""
    return _build_legs(bars, window=depth)


def legs_from_pivots(bars, pivots):
    """Identity passthrough: build_legs already returns the legs."""
    return pivots

DB = str(_paths.REPLAY_DB)
SECTION = Path(__file__).resolve().parent.parent
REPORTS = SECTION / "findings"
OUT = SECTION / "reports" / "event_1100_ladder_vs_pivots.md"
DEPTHS = (1, 2, 3, 4, 5, 6, 8, 10)

#: The report renders ONE example session, not the whole population. The
#: pooled ladder still covers every population session (that is the JSON
#: record); only the Markdown blocks are limited. A caller who names dates
#: gets exactly those blocks, so any day can be rendered on demand.
EXAMPLE_DATE = "2026-08-18"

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
    sizes = sorted(l["pts"] for l in legs)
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
        "sub_floor": sum(1 for l in legs if l["pts"] < floor),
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
    #: a caller who names dates gets exactly those blocks rendered; the
    #: default run keeps the whole population for the JSON and prints ONE.
    requested = bool(dates)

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
    a("**Status: BOX-MEASUREMENT CANDIDATE — revisit after the remaining sections land.**")
    a("Do not promote to `shared/` yet; it is the most complex of the box tools and its")
    a("overlap with the shared spike/consumption tooling (zigzag / spike-recurrence) is unverified.")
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

    #: date -> its rendered Markdown block. Every population session is
    #: analysed (the pooled ladder in the JSON needs them all) but the blocks
    #: are printed selectively, further down.
    blocks: dict[str, list[str]] = {}

    for date_str in dates:
        block: list[str] = []
        b = block.append
        blocks[date_str] = block
        bars = fetch(date_str)
        if not bars:
            b(f"## {date_str} — NO DATA in scan window")
            b("")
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

        b(f"## {date_str}")
        b("")
        b(f"- {len(bars)} bars, 10:40–12:30 · day median bar range **{scale:.2f}pt**")
        b(f"- census: {len(segs)} segments, {conf} confirmed, "
          f"{len(named)}/{len(pats)} patterns named")
        b(f"- census density: **{len(bars)/max(len(segs),1):.2f} bars/segment**")
        b("")

        b("### Pivot legs across the depth ladder")
        b("")
        b("| depth | pivots | legs | UP | DOWN | min | p25 | med | p75 | max | med bars | sub-floor |")
        b("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for d in depths:
            pivots_d = alternating_pivots(bars, d)
            legs_d = legs_from_pivots(bars, pivots_d)
            s = pivot_stats(legs_d, len(pivots_d) + 1, scale)
            b(f"| {d} | {s['pivots']} | {s['legs']} | {s['up']} | {s['down']} "
              f"| {s['min_pts']:.2f} | {s['p25_pts']:.2f} | {s['median_pts']:.2f} "
              f"| {s['p75_pts']:.2f} | {s['max_pts']:.2f} "
              f"| {s['median_bars']} | {s['sub_floor']} |")
            pooled = ladder[str(d)]
            pooled["sessions_n"] += 1
            pooled["legs_n"] += len(legs_d)
            pooled["leg_bars"].extend(l["bars"] for l in legs_d)
            pooled["agree_with_census_n"] += sum(
                1 for l in legs_d
                if l["start_hm"] in boundaries and l["end_hm"] in boundaries)
        b("")
        b("`depth` is the scale knob: larger = coarser. Read the whole ladder —")
        b("a single chosen number would be meaningless (PLAN.md).")
        b("")

        d0 = 3
        pivots = alternating_pivots(bars, d0)
        legs = legs_from_pivots(bars, pivots)
        if legs:
            b(f"<details><summary>Pivot legs at depth={d0}, in time order</summary>")
            b("")
            b("| # | start | end | bars | dir | pts |")
            b("|---:|---|---|---:|---|---:|")
            for i, l in enumerate(legs, 1):
                b(f"| {i} | {l['start_hm']} | {l['end_hm']} "
                  f"| {l['bars']} | {l['direction']} | {l['pts']:.2f} |")
            b("")
            b("</details>")
            b("")

        namedc: dict[str, int] = {}
        for p in named:
            namedc[p["pattern"]] = namedc.get(p["pattern"], 0) + 1
        if namedc:
            b("### Census structures, for comparison")
            b("")
            b("| structure | count |")
            b("|---|---:|")
            for k, v in sorted(namedc.items(), key=lambda kv: -kv[1]):
                b(f"| {k} | {v} |")
            b("")

    #: ONE example by default; a caller-supplied date list keeps its own blocks.
    if requested:
        render = list(dates)
    elif EXAMPLE_DATE in blocks:
        render = [EXAMPLE_DATE]
    else:  # pragma: no cover - only if the population stops containing the example
        render = dates[:1]
    for date_str in render:
        lines.extend(blocks[date_str])

    a("---")
    a("")
    a("**Full per-session comparison is retained in the JSON, not printed here.**")
    a("`findings/pivot_depth_ladder.json` holds the pooled depth ladder over the")
    a("whole population; `findings/event_1100_ladder_<date>.json` holds each")
    a("session's own record. Run")
    a("`python pipelines/run_ab.py <YYYY-MM-DD>` to have that date's block")
    a("rendered on demand. This report deliberately shows a single example")
    a("(`" + EXAMPLE_DATE + "`): the cross-section box-measurement comparison is")
    a("not resolved yet, so there is no settled basis for publishing 17 blocks.")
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
