"""Render reports/shared_smc_events.md - SMC structure over the buffered 09-10am window.

`shared.smc_events.analyse` on the 150 buffered bars 08:45-10:15 UTC, one call per
usable session, summed across the population. Caveats, in the order they are most
often forgotten:

  * SMC is the authority on STRUCTURE, not on entry. It labels bars after the fact
    and has no opinion about edges, entries or direction bias.
  * Every threshold is a percentage of the EVENT'S OWN INITIAL LEG, never of price.
    That is what lets one setting survive a violent and a quiet session.
  * `BOX_PCT_LADDER` is 33/50/67/80. 50 is the mid-point reported here, not a chosen
    truth - read the ladder, not this row.
  * Clock-free: the module knows nothing about 07:00. The window is ours.
  * A zero is a result. Legs under the naming floor are counted in `sub_floor_legs`
    and never deleted; a leg that is not named is still a leg.
"""
from __future__ import annotations

import sys
from datetime import time
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

from shared import population as population  # noqa: E402
from shared import smc_events as smc  # noqa: E402
from shared.measurements import summary_stats  # noqa: E402

DB = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
OUT = HERE.parent / "reports" / "shared_smc_events.md"

WINDOW_START = time(8, 45)
WINDOW_END = time(10, 15)
WINDOW_BARS = 90  # 08:45 -> 10:15 half-open, one bar per minute
FRACTAL_WINDOW = 2
BOX_PCT = 50.0

SQL_BARS = (
    "SELECT bucket, open, high, low, close, volume FROM bars_1min "
    "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
    "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket"
)

#: Clock zones of THIS section's buffered window (08:45-10:15 = 525-615),
# in minutes of the UTC day, inclusive.
#: These were a copy of 07-09am's values, where two zones were inverted
# (525->419 and 590->479) and three fell outside the window. That is why 53.2%
# of legs landed in OTHER: the zones could not match the bars they were given.
PHASES: tuple[tuple[str, str, int, int], ...] = (
    ("priming",    "08:45-08:59", 525, 539),
    ("pre_london", "09:00-09:14", 540, 554),
    ("edge",       "09:15-09:29", 555, 569),
    ("morning",    "09:30-10:14", 570, 614),
)
DIRECTIONS = ("DOWN", "UP", "FLAT")
STRUCTURES = (smc.BOX, smc.V, smc.LADDER_STEP)
DASH = "\u2014"


def _num(value) -> str:
    """Integers with thousands separators; a missing value stays missing."""
    if value is None:
        return DASH
    return f"{int(value):,}"


def _pts(value) -> str:
    """Points to 2 decimals; a missing value is a dash, never a zero."""
    if value is None:
        return DASH
    return f"{value:,.2f}"


def _mean(values: list) -> float | None:
    """Group mean via `summary_stats`; None values drop out instead of becoming 0."""
    return summary_stats(values)["mean"]


def _share(part: int, whole: int) -> str:
    if not whole:
        return DASH
    return f"{100.0 * part / whole:.1f}%"


def _minutes(hm: str) -> int:
    """`HH:MM` -> minutes of the UTC day. Legs carry their own start clock."""
    return int(hm[:2]) * 60 + int(hm[3:5])


def render(per: list[dict], sessions: list[str], prov: dict) -> str:
    n = len(sessions)
    ok = [p for p in per if p["status"] == "OK"]
    no_data = [p for p in per if p["status"] != "OK"]

    counts = {k: sum(p["counts"][k] for p in ok) for k in (
        "legs", "named_legs", "sub_floor_legs", "box", "v", "ladder_steps",
        "verdicts", "bos", "choch")}

    by_dir: dict[str, list[dict]] = {d: [] for d in DIRECTIONS}
    for p in ok:
        d = p["direction"]
        if d["direction"] in by_dir:
            by_dir[d["direction"]].append(d)
    disagree = sum(1 for p in ok
                   if p["direction"]["leg_count_direction"] != p["direction"]["direction"])

    ladder_hist: dict[int, int] = {}
    for p in ok:
        steps = p["ladder"]["max_same_direction_steps"]
        ladder_hist[steps] = ladder_hist.get(steps, 0) + 1
    ladder_sessions = sum(1 for p in ok if p["ladder"]["is_ladder"])

    phase_counts = {name: {s: 0 for s in STRUCTURES} for name, _, _, _ in PHASES}
    for p in ok:
        for s in p["structures"]:
            leg = s["leg"]
            if not leg["named"]:
                continue
            m = _minutes(leg["start_hm"])
            for name, _, lo, hi in PHASES:
                if lo <= m <= hi:
                    phase_counts[name][leg["structure"]] += 1
                    break

    first, last = prov.get("first"), prov.get("last")
    span = f"{first} \u2192 {last}" if first and last else "population empty"

    out: list[str] = []
    out.append("# smc_events \u2014 09-10am")
    out.append("")
    out.append(
        f"{n} usable sessions ({span}), window 08:45-10:15 UTC ({WINDOW_BARS} bars each), "
        f"fractal window={FRACTAL_WINDOW}, box threshold {BOX_PCT:g}% of the initiating leg."
    )
    out.append("")

    # --- A -----------------------------------------------------------------
    named = counts["named_legs"]
    out.append("## A \u00b7 Structure mix")
    out.append("")
    out.append(
        f"{_num(named)} of {_num(counts['legs'])} legs are named; "
        f"{_num(counts['sub_floor_legs'])} fall below the floor "
        f"(>={smc.MIN_LEG_BARS} bars AND >={smc.LEG_RANGE_FRAC * 100:g}% of the "
        f"window's range)."
    )
    out.append("")
    out.append("| structure | legs | share of named |")
    out.append("| --- | --- | --- |")
    for label in STRUCTURES:
        key = {smc.BOX: "box", smc.V: "v", smc.LADDER_STEP: "ladder_steps"}[label]
        out.append(f"| {label} | {_num(counts[key])} | {_share(counts[key], named)} |")
    out.append(f"| named total | {_num(named)} | {_share(named, named)} |")
    out.append(f"| sub-floor (not named) | {_num(counts['sub_floor_legs'])} | {DASH} |")
    out.append("")
    out.append(
        f"verdicts {_num(counts['verdicts'])} \u2192 BOS {_num(counts['bos'])} / "
        f"CHOCH {_num(counts['choch'])}."
    )
    out.append("")

    # --- B -----------------------------------------------------------------
    out.append("## B \u00b7 Market direction")
    out.append("")
    mix = " / ".join(f"{len(by_dir[d])} {d}" for d in DIRECTIONS)
    out.append(
        f"{mix}; in {_num(disagree)} of {_num(n)} sessions the LEG-COUNT direction "
        f"disagrees with the POINT direction \u2014 both are reported because they can."
    )
    out.append("")
    out.append("| direction by net pts | sessions | mean net pts | mean up legs | mean down legs |")
    out.append("| --- | --- | --- | --- | --- |")
    for d in DIRECTIONS:
        group = by_dir[d]
        out.append(
            f"| {d} | {_num(len(group))} | "
            f"{_pts(_mean([g['net_pts'] for g in group]))} | "
            f"{_pts(_mean([g['up_legs'] for g in group]))} | "
            f"{_pts(_mean([g['down_legs'] for g in group]))} |"
        )
    out.append("")

    # --- C -----------------------------------------------------------------
    out.append("## C \u00b7 Ladder counts")
    out.append("")
    out.append(
        f"A ladder is a COUNT of same-direction steps, not a label; "
        f"{_num(ladder_sessions)} of {_num(len(ok))} sessions reach the 3-step threshold."
    )
    out.append("")
    out.append("| max steps reached | sessions | is a ladder |")
    out.append("| --- | --- | --- |")
    for steps in sorted(ladder_hist):
        out.append(
            f"| {_num(steps)} | {_num(ladder_hist[steps])} | "
            f"{'yes' if steps >= 3 else '.'} |"
        )
    out.append("")
    out.append(
        "Consecutive pivot legs always alternate, so a naive \"two legs the same "
        f"direction\" test returns 0 forever \u2014 that is why a step is measured as "
        f"same-direction legs separated by a SMALL counter-leg "
        f"(frac {smc.COUNTER_LEG_FRAC:.2f})."
    )
    out.append("")

    # --- D -----------------------------------------------------------------
    out.append("## D \u00b7 Per-phase legs")
    out.append("")
    tot_phase = sum(sum(v.values()) for v in phase_counts.values())
    out.append(
        f"Every one of the {_num(tot_phase)} named structures bucketed by its leg's own "
        f"start time into 4 clock zones of the buffered window."
    )
    out.append("")
    out.append("| phase | window | legs | BOX | V | LADDER |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    for name, window, _, _ in PHASES:
        c = phase_counts[name]
        out.append(
            f"| {name} | {window} | {_num(sum(c.values()))} | {_num(c[smc.BOX])} | "
            f"{_num(c[smc.V])} | {_num(c[smc.LADDER_STEP])} |"
        )
    _win = f"{PHASES[0][1].split('-')[0]}-{PHASES[-1][1].split('-')[1]}"
    out.append(
        f"| total | {_win} | {_num(tot_phase)} | {_num(counts['box'])} | "
        f"{_num(counts['v'])} | {_num(counts['ladder_steps'])} |"
    )
    out.append("")
    if no_data:
        days = ", ".join(p["day"] for p in no_data)
        out.append(f"> {_num(len(no_data))} session(s) returned no structures: {days}.")
        out.append("")
    return "\n".join(out)


def main() -> int:
    conn = duckdb.connect(str(DB), read_only=True)
    try:
        sessions, prov = population.usable_sessions(conn)
        per: list[dict] = []
        for day in sessions:
            bars = conn.execute(SQL_BARS, [day, WINDOW_START, WINDOW_END]).fetchall()
            a = smc.analyse(bars, window=FRACTAL_WINDOW, box_pct=BOX_PCT)
            per.append({"day": day, "status": a.get("status"), "bars": len(bars), **a})
    finally:
        conn.close()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(per, sessions, prov), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
