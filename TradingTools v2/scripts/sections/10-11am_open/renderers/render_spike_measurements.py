"""Render findings/spike_measurements_1011.json into a readable report.

Standalone mirror of 09-10am's render_spike_measurements.py table formatting
(tbl, cons_cells, chronological sort, sparkline) WITHOUT the old `config` /
`population.provenance` reads: this artifact carries its own `window` and a
root `rules` block, and the population is a date list, not a bar count.

Tables are ordered CHRONOLOGICALLY - the reader is scanning a clock.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# From renderers/ the scripts dir is renderers -> 10-11am_open -> scripts/.
SCRIPTS = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SCRIPTS))

HERE = Path(__file__).resolve().parent
SNAP = (HERE.parent / "findings") / "spike_measurements_1011.json"
OUT_MD = (HERE.parent / "reports") / "10-11am_spike_measurements.md"

HEADER = ["UTC range", "**n/days**", "events/day", "up-first",
          "**consumed**", "H/P/F", "**give-back starts**",
          "mean pts", "max pts"]
ALIGN = ["---", ":---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:"]


def tbl(headers, rows, aligns=None):
    al = aligns or ["---"] * len(headers)
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(a for a in al) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def cons_cells(r):
    """Three cells: % consumed, HELD/PARTIAL/FULL mix, and the START time.

    "-" means consumption could not be measured for that cluster, which is
    a different thing from 0%.
    """
    n = r.get("n_consumed_measured", 0)
    if not n:
        return ["-", "-", "-"]
    g = r.get("grades") or {}

    def c(name):
        return (g.get(name) or "0/0").split("/")[0]

    t = r.get("timing") or {}
    started = t.get("cons_start_median_hm")
    lag = t.get("lag_median_min")
    if started and lag is not None:
        est = f"~{started} (+{lag}m)"
    elif started:
        est = f"~{started}"
    else:
        est = "-"          # measured, but never fully consumed
    return [f"{r['consumed_median_pct']}%",
            f"{c('HELD')}/{c('PARTIAL')}/{c('FULL')}",
            est]


def _chron(rows):
    """Sort clusters by start minute, the direction a human reads a clock."""
    return sorted(rows, key=lambda r: r["start"])


def sparkline(counts, lo, hi):
    """Tiny inline bar per cluster, so the eye can scan magnitude."""
    blocks = "\u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588"
    if hi <= lo:
        return blocks[0] * len(counts)
    return "".join(blocks[min(7, int((c - lo) / (hi - lo) * 8))]
                   for c in counts)


def _merge_clusters(primary, secondary):
    """Union two cluster flavours, chronological, one row per start minute.

    BOTH is passed first, so a BOTH cluster wins over a VOL_ONLY/PRICE_ONLY
    cluster that starts on the same minute.
    """
    seen, out = set(), []
    for r in _chron((primary or []) + (secondary or [])):
        if r["start"] in seen:
            continue
        seen.add(r["start"])
        out.append(r)
    return out


def _pts(value):
    """Format a points cell.

    A 0.0 at a window edge is NOT a measurement: a 10:59 bar has fewer than
    two bars left, so `_leg_stats` returns zeros for `len(win) < 2`. Printing
    it as 0.0 reads as a finding ("the move was zero") when the truth is
    "unmeasurable", so it prints as "-". The ROW IS KEPT: dropping it silently
    deletes a real recurring cluster from sections 3 and 5.
    """
    if not isinstance(value, (int, float)):
        return value
    return "-" if value == 0 else f"{value:.1f}"


def _cluster_rows(clusters, N):
    rr = _chron(clusters or [])
    if not rr:
        return None
    return [[f"{r['start']}\u2013{r['end']}", f"{r['n_days']}/{N}",
             f"{r['n_events_per_day']}", r["up_first"]]
            + cons_cells(r)
            + [_pts(r["mean_move_pts"]), _pts(r["max_move_pts"])]
            for r in rr]


def _empty_class(cls, N, min_days):
    return (f"**0/{N}** \u2014 no recurring {cls} cluster met the "
            f">= {min_days}-day rule.")


def build(s):
    p = s["population"]
    w = s["window"]
    R = s.get("rules") or {}
    N = p["n_sessions"]
    n_excl = len(p.get("excluded_rollover") or [])
    n_cand = N + n_excl
    lo, hi = w["lo"], w["hi"]
    pre_roll = w["pre_roll"]
    near = s.get("near_min", R.get("near_min"))
    min_days = R.get("min_days")
    tol = R.get("tolerance")
    L = []

    L.append("# 10-11am \u2014 spike measurements")
    L.append("")
    L.append(f"**Population** **{N} usable of {n_cand} candidates** "
             f"({n_excl} overnight-rollover days excluded, never called missing) "
             f"\u00b7 {s['instrument']} \u00b7 all times UTC")
    L.append("")
    L.append(f"**Window** {lo}\u2013{hi} UTC \u00b7 pre-roll {pre_roll} \u00b7 "
             f"NEAR {near} min")
    L.append("")
    L.append("Normalized per-session JSON is the **authority**. Markdown is "
             "generated output and must never be hand-edited.")
    L.append("")
    if p.get("excluded_rollover"):
        L.append("Excluded overnight-rollover dates (no session, not missing): "
                 + ", ".join(p["excluded_rollover"]) + ".")
        L.append("")
    if p.get("sessions_without_bars"):
        L.append("**Sessions with no bars at all:** "
                 + ", ".join(p["sessions_without_bars"]) + ".")
        L.append("")

    # ---- 1. Where both happen ----------------------------------------
    L.append("## 1. Where both happen \u2014 spike **and** structure break together")
    L.append("")
    rows = _cluster_rows(s["clusters"]["BOTH"], N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
        L.append("")
        lg = s.get("length") or {}
        if lg.get("n"):
            L.append(f"**Move size when both occur:** median "
                     f"**{lg['median_move_pts']} pts**, mean "
                     f"{lg['mean_move_pts']} pts, max "
                     f"{lg['max_move_pts']} pts (n={lg['n']}).")
    else:
        L.append(_empty_class("BOTH", N, min_days))
    L.append("")

    # ---- 2. Where volume spikes tend to happen -----------------------
    L.append("## 2. Where volume spikes tend to happen")
    L.append("")
    merged = _merge_clusters(s["clusters"]["BOTH"], s["clusters"]["VOL_ONLY"])
    rows = _cluster_rows(merged, N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
        L.append("")
        w_ = sparkline([r["n_days"] for r in merged],
                       min(r["n_days"] for r in merged),
                       max(r["n_days"] for r in merged))
        L.append("**Frequency profile** (each bar = one cluster, left\u2192right "
                 f"{lo} onward):  `{w_}`")
    else:
        L.append(_empty_class("spike", N, min_days))
    L.append("")

    # ---- 3. Where bull / bear structure changes tend to happen --------
    L.append("## 3. Where bull / bear structure changes tend to happen")
    L.append("")
    rows = _cluster_rows(
        _merge_clusters(s["clusters"]["BOTH"], s["clusters"]["PRICE_ONLY"]), N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
    else:
        L.append(_empty_class("structure-break", N, min_days))
    L.append("")

    # ---- 3b. Trailing-baseline episodes (LIVE) ------------------------
    L.append("## 3b. Trailing-baseline episodes - LIVE view")
    L.append("")
    te = s.get("trailing_episodes") or {}
    tr = te.get("rules") or {}
    L.append("**LIVE view, NOT the cross-day detector.** One-minute bars at or "
             f"above {tr.get('spike_ratio')}\u00d7 the mean of the preceding "
             f"{tr.get('baseline_minutes')} minutes"
             + (", contiguous" if tr.get("contiguous") else "")
             + f", warmed from {tr.get('warmup_from')} so the {lo} baseline is "
             f"not starved. Only episodes whose PEAK falls in "
             f"`{tr.get('peak_gate')}` are shown. Section 1\u20133 use the "
             "cross-day leave-one-out baseline instead; these two counts are not "
             "comparable.")
    L.append("")
    eps = sorted(te.get("episodes") or [],
                 key=lambda e: (e.get("session_date", ""), e.get("start_utc", "")))
    if eps:
        L.append(tbl(
            ["session", "start UTC", "end UTC", "duration", "peak UTC",
             "peak volume", "mean volume", "baseline"],
            [[e["session_date"], e["start_utc"][11:16], e["end_utc"][11:16],
              f"{e['duration_minutes']} min", e.get("peak_utc", "")[11:16] or "-",
              f"{e['peak_volume']:,.0f}", f"{e['mean_episode_volume']:,.1f}",
              f"{e['baseline_average_volume']:,.1f}"]
             for e in eps],
            ["---", "---", "---", "---:", "---:", "---:", "---:", "---:"]))
        L.append("")
    else:
        L.append("_none_")
        L.append("")
    L.append(f"**{te.get('n_episodes', len(eps))} episodes** across "
             f"{N} sessions, {tr.get('warmup_from')} warm-up. This is a "
             "same-session trailing baseline, so it is the round-hour-sensitive "
             "view \u2014 use it to see WHEN volume bursts, not to claim a "
             "count of recurring clusters.")
    L.append("")

    # ---- 4. Half measure - volume spike, no significant price move ----
    L.append("## 4. Half measure \u2014 volume spike, no significant price move")
    L.append("")
    L.append("_Kept on purpose. At 17 sessions we cannot separate a real "
             "artifact from a rare coincidence from noise. Revisit when the "
             "population grows \u2014 re-read this file each run._")
    L.append("")
    rows = _cluster_rows(s["clusters"]["VOL_ONLY"], N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
    else:
        L.append(_empty_class(
            "VOL_ONLY", N, min_days)
            + " Every recurring spike produced a significant move.")
    L.append("")

    # ---- 5. Half measure - price move, no notable volume spike --------
    L.append("## 5. Half measure \u2014 price move, no notable volume spike")
    L.append("")
    rows = _cluster_rows(s["clusters"]["PRICE_ONLY"], N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
        L.append("")
        L.append("A `-` in `mean pts` / `max pts` means the legs of that row "
                 "were unmeasurable (all 0 pts at the window edge), **not** "
                 "that the move was zero. The row is kept because the "
                 "recurrence is real.")
    else:
        L.append(_empty_class("PRICE_ONLY", N, min_days))
    L.append("")

    # ---- 6. Consumption ------------------------------------------------
    cs = s.get("consumption") or {}
    L.append("## 6. Consumption \u2014 how much of a move survives")
    L.append("")
    if cs.get("n_consumed_measured"):
        g = cs.get("grades") or {}
        nC = cs["n_consumed_measured"]

        def _n(name):
            return int((g.get(name) or "0/0").split("/")[0])

        held, part, full = _n("HELD"), _n("PARTIAL"), _n("FULL")
        L.append(f"Measured on **{nC} significant legs** across the "
                 f"{N} sessions. Grades: **HELD** <50% given back \u00b7 "
                 f"**PARTIAL** 50\u201399% \u00b7 **FULL** \u2265100%.")
        L.append("")
        L.append(tbl(["grade", "n", "% of measured"],
                     [["HELD (survived)", f"{held}/{nC}",
                       f"{held / nC * 100:.1f}%"],
                      ["PARTIAL", f"{part}/{nC}",
                       f"{part / nC * 100:.1f}%"],
                      ["FULL (fully given back)", f"{full}/{nC}",
                       f"{full / nC * 100:.1f}%"]],
                     ["---", "---:", "---:"]))
        L.append("")
        L.append(f"**Mean consumed {cs['consumed_mean_pct']}% \u00b7 median "
                 f"{cs['consumed_median_pct']}%** of the leg's own range "
                 f"(n={nC}).")
        L.append("")
    else:
        L.append("No significant legs were measured for consumption.")
        L.append("")

    # ---- 7. Split by leg direction + when the give-back starts --------
    L.append("## 7. Split by leg direction + when the give-back starts")
    L.append("")
    bd = cs.get("by_direction") or {}
    drows = []
    for d in ("UP", "DOWN"):
        x = bd.get(d) or {}
        if not x.get("n"):
            continue
        g2 = x["grades"]
        n_dir = x["n"]
        drows.append([d, n_dir, f"{x['consumed_median_pct']}%",
                      f"{x['consumed_mean_pct']}%",
                      f"{(g2.get('HELD') or '0/0').split('/')[0]}/{n_dir}",
                      f"{(g2.get('PARTIAL') or '0/0').split('/')[0]}/{n_dir}",
                      f"{(g2.get('FULL') or '0/0').split('/')[0]}/{n_dir}"])
    if drows:
        L.append("**By leg direction** \u2014 an up-leg and a down-leg are "
                 "different events; if one side is consumed markedly more "
                 "often, that is the only directional asymmetry this section "
                 "produces.")
        L.append("")
        L.append(tbl(["leg", "n", "median consumed", "mean consumed",
                      "HELD", "PARTIAL", "FULL"], drows,
                     ["---", "---:", "---:", "---:", "---:", "---:", "---:"]))
        L.append("")
        if len(drows) == 2:
            up_m = float(drows[0][2].rstrip("%"))
            dn_m = float(drows[1][2].rstrip("%"))
            if abs(up_m - dn_m) <= 0.1:
                L.append("> **Both directions share the same median. There is "
                         "no directional asymmetry in consumption** \u2014 an "
                         "up-leg and a down-leg are given back equally often.")
            else:
                more = "DOWN" if dn_m > up_m else "UP"
                L.append(f"> **Medians differ (UP {up_m}% vs DOWN {dn_m}%)** "
                         f"\u2014 {more} legs gave back more of their own range "
                         "in this population. Direction of the *move* is still "
                         "not established; this compares how much survives, "
                         "not which way to trade.")
            L.append("")
    else:
        L.append("_No direction split: no measured legs._")
        L.append("")

    tm = cs.get("timing") or {}
    if tm.get("n_timed"):
        L.append("**When the give-back starts** \u2014 the trade-timing view. "
                 "The median clock time a leg finishes giving back, and how "
                 "long after that leg's own extreme.")
        L.append("")
        L.append(tbl(["measure", "value", "n"],
                     [["median clock time", f"**{tm['cons_start_median_hm']}**",
                       f"{tm['n_timed']}/{cs.get('n_consumed_measured', 0)}"],
                      ["median lag from the leg's own extreme",
                       f"**{tm.get('lag_median_min')} min**",
                       f"{tm['n_timed']}/{cs.get('n_consumed_measured', 0)}"],
                      ["mean lag from the leg's own extreme",
                       f"{tm.get('lag_mean_min')} min",
                       f"{tm['n_timed']}/{cs.get('n_consumed_measured', 0)}"]],
                     ["---", ":---:", "---:"]))
        L.append("")
    else:
        L.append("_No timed legs: no give-back start could be measured._")
        L.append("")

    # ---- What this does and does not say ------------------------------
    L.append("## What this does and does not say")
    L.append("")
    L.append(f"- **Repeated patterns only.** A range seen on fewer than "
             f"{min_days} distinct days is dropped entirely, so an empty block "
             f"means `0/{N}` recurring \u2014 not that nothing happened intraday.")
    L.append("- **Recurrence is the denominator that matters** \u2014 "
             "`n/days`, not the event count. A row can hold 15 events on "
             "12 days; the 12 is the finding.")
    L.append(f"- **Every 'min' of {tol + 1} in a range is the clustering "
             f"tolerance, not a market fact.** Complete-linkage bounds a "
             f"cluster's spread to {tol} minutes, so a cluster can never read "
             f"wider than {tol + 1}. A width that always equals {tol + 1} means "
             f"the events were wider than the tolerance and got split \u2014 "
             f"not that the market has {tol + 1}-minute events.")
    L.append("- **Direction is not established.** `up-first` swings between "
             "neighbouring ranges on small event counts. That is noise. Do "
             "not trade direction off it.")
    L.append(f"- **{lo} and {hi} are WINDOW EDGES, not market facts.** A "
             f"cluster starting at {lo} measures the first minute of the "
             f"window, and a cluster ending at {hi} can only form a leg in the "
             f"last minute it has, so edge rows have less room to qualify. "
             "Nothing special is known to happen at the round hour itself; the "
             "cross-day baseline is deliberately immune to the trailing-baseline "
             "round-hour artifact that contaminates the section 3b view.")
    L.append("- **A row whose legs all measured 0 pts is not a zero-size "
             "move.** A leg with fewer than two bars inside the window is "
             "unmeasurable, so those cells print `-`; the row is kept because "
             "the recurrence is real.")
    nC = cs.get("n_consumed_measured", 0) if cs else 0
    L.append(f"- **Consumption is measured on {nC} significant legs**, "
             "anchored to each leg's own origin extreme. **Consumption says "
             "nothing about DIRECTION** \u2014 it does not tell you which way "
             "to trade, only how much of a move survives. The section 3b "
             "trailing episodes are a LIVE view, **not** the cross-day "
             "detector, so their count must never be read as recurrence.")
    L.append("")

    # ---- How to read this report ---------------------------------------
    L.append("## How to read this report")
    L.append("")
    L.append(f"**Detected** volume \u2265 {R.get('spike_ratio')}\u00d7 the same "
             f"clock minute on other days (floor {R.get('floor')}) \u00b7 "
             f"spike\u2194structure break within {near} min \u00b7 "
             f"significant = {R.get('significance')} \u00b7 leg measured over "
             f"{R.get('leg_bars')} bars")
    L.append("")
    L.append(f"Every `n/{N}` below means *out of {N} usable sessions* \u2014 "
             f"**{N} is the maximum possible**, so a row showing 12/{N} fired "
             f"on 12 of those {N} days.")
    L.append("")
    L.append("**Column meanings** \u2014 the numbers per row that are easy to "
             "conflate:")
    L.append("")
    L.append(f"- **`n/days`** \u2014 on how many of the {N} usable sessions did "
             f"anything happen in this range. **This is recurrence and it is "
             f"the number to trust.**")
    L.append("- **`events/day`** \u2014 separate spike/break occasions per "
             "active day. A mean, so it is not a cap: a row can exceed it.")
    L.append("- **`consumed`** \u2014 median % of the leg's own range given "
             "back afterwards. **Not** % of account, % of price, or % of the "
             "whole section. `-` = could not be measured.")
    L.append("- **`H/P/F`** \u2014 how many of those legs were **HELD** "
             "(survived, <50% given back), **PARTIAL**, or **FULL**. Read "
             "beside `consumed`: a median of 100% across 4 legs is not a "
             "median of 100% across 40.")
    L.append("- **`give-back starts`** \u2014 **the trade-timing column.** "
             "`~HH:MM (+Nm)` = median clock time the give-back completed and "
             f"the median minutes after that leg's own extreme. So `~10:42 "
             f"(+5m)` means legs here are typically fully given back around "
             "10:42, about 5 minutes after their own peak. `-` = measured but "
             "never fully consumed. The median leg, not a deadline.")
    L.append("")
    L.append(f"A row reading `12/{N} \u00b7 1.2/day` means: something happened "
             f"on 12 of the {N} usable days, on average 1.2 times per active "
             "day. Those are separate spike or break *occasions* inside a "
             f"{tol + 1}-minute range, not composite structures.")
    L.append("")
    if cs.get("n_consumed_measured"):
        L.append(f"**The headline: the median significant {lo}\u2013{hi} leg "
                 f"gives back {cs['consumed_median_pct']}% of its own range.** "
                 f"The mean is lower ({cs['consumed_mean_pct']}%) because a "
                 "minority of legs survive much better. A leg that expands and "
                 "then fully retraces is the section's normal outcome, not an "
                 "exception.")
        L.append("")
    L.append("---")
    L.append("")
    L.append("*Source: `findings/spike_measurements_1011.json`. Regenerate: "
             "`pipelines/spike_measurements.py` -> "
             "`renderers/render_spike_measurements.py`*")
    return "\n".join(L)


def main():
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    md = build(snap)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"wrote {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
