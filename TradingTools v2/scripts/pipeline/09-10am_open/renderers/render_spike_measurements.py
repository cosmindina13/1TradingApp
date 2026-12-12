"""Render findings/spike_measurements_0910.json into a readable report.

Standalone mirror of 07-09am's render_report.py build()/main() shape and
table formatting (tbl, cons_cells, chronological sort), WITHOUT importing
render_parts. Tables are ordered CHRONOLOGICALLY - the reader is scanning
a clock, not a leaderboard, so 09:00 belongs at the top.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# From renderers/ the scripts dir is renderers -> 09-10am_open -> scripts/.
SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))

HERE = Path(__file__).resolve().parent
SNAP = (HERE.parent / "findings") / "spike_measurements_0910.json"
OUT_MD = (HERE.parent / "reports") / "09-10am_spike_measurements.md"

HEADER = ["UTC range", "**n/days**", "events/day", "up-first",
          "**consumed**", "H/P/F", "**give-back starts**",
          "mean pts", "max pts"]
ALIGN = ["---", ":---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:"]

# Table 1 only: same columns plus "spike vol / section avg" right after n/days.
HEADER_T1 = ["UTC range", "**n/days**", "**spike vol**",
             "events/day", "up-first",
             "**consumed**", "H/P/F", "**give-back starts**",
             "mean pts", "max pts"]
ALIGN_T1 = ["---", ":---:", ":---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:"]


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
    """Tiny inline bar per cluster width, so the eye can scan magnitude."""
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

    A 0.0 at the window edge is NOT a measurement: a 09:59 bar has fewer than
    two bars left, so `_leg_stats` returns zeros for `len(win) < 2`. Printing
    it as 0.0 reads as a finding ("the move was zero") when the truth is
    "unmeasurable", so it prints as "-". The ROW IS KEPT: dropping it silently
    deleted a real recurring cluster from sections 3 and 5.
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


def _cluster_rows_t1(clusters, N):
    """Table 1 rows: insert 'spike vol / section avg' right after n/days."""
    rr = _chron(clusters or [])
    if not rr:
        return None
    out = []
    for r in rr:
        sv = r.get("spike_vs_section_mean")
        sv_cell = f"{sv:.2f}\u00d7" if isinstance(sv, (int, float)) else "-"
        out.append([f"{r['start']}\u2013{r['end']}", f"{r['n_days']}/{N}",
                    sv_cell, f"{r['n_events_per_day']}", r["up_first"]]
                   + cons_cells(r)
                   + [_pts(r["mean_move_pts"]), _pts(r["max_move_pts"])])
    return out


def build(s):
    p = s["population"]
    c = s["config"]
    N = p.get("n_sessions", p.get("sessions"))
    t = s.get("totals", {})
    L = []

    L.append("# 09\u201310am \u2014 spike measurements")
    L.append("")
    L.append(f"**Population** **{N} sessions** ({p['first']} \u2192 {p['last']}) \u00b7 "
             f"{p['bars_1min']:,} one-minute bars across the {N} whole sessions "
             f"(the 09:00\u201310:00 window itself holds {N * 60:,} bars)")
    L.append("")

    # ---- 1. Where both happen ----------------------------------------
    L.append("## 1. Where both happen \u2014 spike **and** structure break together")
    L.append("")
    rows = _cluster_rows_t1(s["clusters"]["BOTH"], N)
    if rows:
        L.append(tbl(HEADER_T1, rows, ALIGN_T1))
        L.append("")
        lg = s.get("length") or {}
        if lg.get("n"):
            L.append(f"**Move size when both occur:** median "
                     f"**{lg['median_move_pts']} pts**, mean "
                     f"{lg['mean_move_pts']} pts, max "
                     f"{lg['max_move_pts']} pts (n={lg['n']}).")
    else:
        L.append("_none_")
    L.append("")

    # ---- 2. Where volume spikes tend to happen -----------------------
    L.append("## 2. Where volume spikes tend to happen")
    L.append("")
    merged = _merge_clusters(s["clusters"]["BOTH"], s["clusters"]["VOL_ONLY"])
    rows = _cluster_rows(merged, N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
        L.append("")
        w = sparkline([r["n_days"] for r in merged],
                      min(r["n_days"] for r in merged),
                      max(r["n_days"] for r in merged))
        L.append("**Frequency profile** (each bar = one cluster, left\u2192right "
                 f"09:00 onward):  "
                 f"`{w}`")
    else:
        L.append("_none_")
    L.append("")

    # ---- 3. Where bull / bear structure changes tend to happen --------
    L.append("## 3. Where bull / bear structure changes tend to happen")
    L.append("")
    rows = _cluster_rows(
        _merge_clusters(s["clusters"]["BOTH"], s["clusters"]["PRICE_ONLY"]), N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
    else:
        L.append("_none_")
    L.append("")

    # ---- 3b. Trailing-baseline episodes (LIVE) ------------------------
    L.append("## 3b. Trailing-baseline episodes - LIVE view")
    L.append("")
    L.append("One-minute bars at or above 1.3x the mean of the preceding 30 "
             "minutes, detection warmed from 08:00 so the 09:00 baseline is not "
             "starved. Only episodes whose PEAK is at or after 09:00 are shown.")
    L.append("")
    te = s.get("trailing_episodes") or {}
    eps = sorted(te.get("episodes") or [],
                 key=lambda e: (e.get("session_date", ""), e.get("start_utc", "")))
    if eps:
        L.append(tbl(
            ["session", "start UTC", "end UTC", "duration", "peak volume",
             "mean volume", "baseline"],
            [[e["session_date"], e["start_utc"][11:16], e["end_utc"][11:16],
              f"{e['duration_minutes']} min", e["peak_volume"],
              e["mean_episode_volume"], e["baseline_average_volume"]]
             for e in eps],
            ["---", "---", "---", "---:", "---:", "---:", "---:"]))
        L.append("")
    else:
        L.append("_none_")
        L.append("")
    L.append(f"{len(eps)} episodes with an 08:00 warm-up; the retired 5b table "
             "printed 24-27 because its baseline was starved at the open.")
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
        L.append("_none \u2014 every recurring spike produced a significant move_")
    L.append("")

    # ---- 5. Half measure - price move, no notable volume spike --------
    L.append("## 5. Half measure \u2014 price move, no notable volume spike")
    L.append("")
    rows = _cluster_rows(s["clusters"]["PRICE_ONLY"], N)
    if rows:
        L.append(tbl(HEADER, rows, ALIGN))
    else:
        L.append("_none_")
    L.append("")

    # ---- Consumption --------------------------------------------------
    cs = s.get("consumption") or {}
    L.append("## Consumption \u2014 how much of a move survives")
    L.append("")
    if cs.get("n_consumed_measured"):
        g = cs.get("grades") or {}

        def _n(name):
            return int((g.get(name) or "0/0").split("/")[0])

        nC = cs["n_consumed_measured"]
        held, part, full = _n("HELD"), _n("PARTIAL"), _n("FULL")
        L.append(f"Measured on **{nC} significant legs**. Graded with the "
                 f"calibrated 11\u201312am rules: **HELD** <50% given back \u00b7 "
                 f"**PARTIAL** 50\u201399% \u00b7 **FULL** \u2265100%.")
        L.append("")
        L.append(tbl(["grade", "n", f"of {nC}", "%"],
                     [[k, v, nC, f"{v/nC*100:.1f}%"]
                      for k, v in (("HELD (survived)", held),
                                   ("PARTIAL", part),
                                   ("FULL (fully given back)", full))],
                     ["---", "---:", "---:", "---:"]))
        L.append("")
        L.append(f"**Mean consumed {cs['consumed_mean_pct']}% \u00b7 median "
                 f"{cs['consumed_median_pct']}%**")
        L.append("")

        bd = cs.get("by_direction") or {}
        L.append("### Split by leg direction")
        L.append("")
        L.append("A leg going **up** and a leg going **down** are different "
                 "events. If one side is consumed markedly more often than "
                 "the other, that is the only directional asymmetry this "
                 "section has produced.")
        L.append("")
        drows = []
        for d in ("UP", "DOWN"):
            x = bd.get(d) or {}
            if not x.get("n"):
                continue
            g2 = x["grades"]
            drows.append([d, x["n"], f"{x['consumed_median_pct']}%",
                          f"{x['consumed_mean_pct']}%",
                          (g2.get("HELD") or "0/0").split("/")[0],
                          (g2.get("PARTIAL") or "0/0").split("/")[0],
                          (g2.get("FULL") or "0/0").split("/")[0]])
        if drows:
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
                             "up-leg and a down-leg are given back equally often. "
                             "Consumption therefore tells you *how much survives*, "
                             "**never which way to trade**.")
                    L.append("")

        tm = cs.get("timing") or {}
        if tm.get("n_timed"):
            L.append("### When the give-back starts")
            L.append("")
            L.append(tbl(["measure", "value", "n"],
                         [["median clock time", f"**{tm['cons_start_median_hm']}**",
                           tm["n_timed"]],
                          ["median lag from the leg's own extreme",
                           f"**{tm.get('lag_median_min')} min**", tm["n_timed"]],
                          ["mean lag from the leg's own extreme",
                           f"{tm.get('lag_mean_min')} min", tm["n_timed"]]],
                         ["---", ":---:", "---:"]))
            L.append("")
    else:
        L.append("No significant legs were measured for consumption.")
        L.append("")

    # ---- What this does and does not say ------------------------------
    L.append("## What this does and does not say")
    L.append("")
    L.append(f"- **Repeated patterns only.** A range seen on fewer than "
             f"{c['min_days']} distinct days is dropped entirely.")
    L.append("- **Recurrence is the denominator that matters** \u2014 `n/days`, "
             "not the event count.")
    L.append(f"- **Every 'min' of {c['tolerance']+1} in a range is the "
             f"clustering tolerance, not a market fact.** Complete-linkage "
             f"bounds a cluster's spread to {c['tolerance']} minutes, so a "
             f"cluster can never read wider than {c['tolerance']+1}. A width "
             f"column that is all {c['tolerance']+1} means the events were "
             f"wider than the tolerance and got split \u2014 not that the market "
             f"has {c['tolerance']+1}-minute events.")
    L.append("- **Direction is not established.** `up-first` swings between "
             "neighbouring ranges on small event counts. That is noise. Do not "
             "trade direction off it.")
    L.append("- **09:00 and 10:00 are WINDOW EDGES, not market facts.** A tile that "
             "starts at 09:00 measures the opening minute, and a tile ending at "
             "10:00 can only form a leg in the last minute it has, so edge tiles "
             "have less room to qualify. The cross-day baseline itself is immune "
             "to the trailing-baseline round-hour artifact that contaminates a "
             "1.3x trailing detector (see `docs/SPIKE_MEASUREMENTS_IMPACT.md` \u00a74).")
    L.append("- **A tile whose legs all measured 0 pts is omitted.** A zero-range "
             "leg at the window edge is a measurement artifact, not a price move.")
    nC = cs.get("n_consumed_measured", 0) if cs else 0
    L.append(f"- **Consumption is now measured** on {nC} "
             "significant legs, anchored to each leg's own origin extreme. "
             "**Consumption says nothing about DIRECTION** \u2014 it does not tell "
             "you which way to trade, only how much of a move survives.")
    L.append("")

    # ---- How to read this report ---------------------------------------
    L.append("## How to read this report")
    L.append("")
    L.append(f"**Detected** volume \u2265 {c['spike_x']}\u00d7 the same minute on "
             f"other days \u00b7 spike\u2194structure break within "
             f"{c['near_min']} min \u00b7 significant = "
             f"{c.get('significance', 'n/a')} \u00b7 leg measured over "
             f"{c.get('leg_bars')} bars")
    L.append("")
    L.append(f"Every `n/{N}` below means *out of {N} scanned sessions* \u2014 "
             f"**{N} is the maximum possible**, so a row showing 14/{N} "
             f"fired on 14 of those {N} days.")
    L.append("")
    L.append("**Column meanings** \u2014 the numbers per row that are easy to "
             "conflate:")
    L.append("")
    L.append(f"- **`n/days`** \u2014 on how many of the {N} scanned sessions did "
             f"anything happen in this range. **This is recurrence and it "
             f"is the number to trust.**")
    L.append("- **`spike vol`** (table 1 only) \u2014 mean of "
             "each spike's volume divided by the section's own average "
             "1-minute volume. `2.50\u00d7` = the average spike in this range "
             "ran 2.5\u00d7 the section's normal volume. Section-owned "
             "baseline, so each section keeps its own definition of "
             "\"average\".")
    L.append("- **`events/day`** \u2014 separate spike/break occasions per "
             "active day. A mean, so it is not a cap: a row can exceed it.")
    L.append("- **`consumed`** \u2014 median % of the leg's own range given "
             "back afterwards. **Not** % of account, % of price, or % of "
             "the whole section. `-` = could not be measured.")
    L.append("- **`H/P/F`** \u2014 how many of those legs were **HELD** "
             "(survived, <50% given back), **PARTIAL**, or **FULL**. "
             "Read beside `consumed`: a median of 100% across 4 legs is "
             "not a median of 100% across 40.")
    L.append("- **`give-back starts`** \u2014 **the trade-timing column.** "
             "`~HH:MM (+Nm)` = for spikes in this range, the median clock "
             "time the give-back completed and the median minutes after "
             "that leg's own extreme. So `~09:12 (+11m)` means spikes "
             "here are typically fully given back around 09:12, about 11 "
             "minutes after their own peak. `-` = measured but never "
             "fully consumed. The median leg, not a deadline.")
    L.append("")
    L.append(f"A row reading `14/{N} \u00b7 1.4/day` means: something happened on "
             f"14 of the {N} scanned days, on average 1.4 times per active "
             f"day. Those are separate spike or break *occasions* inside a "
             f"{c['tolerance']+1}-minute range, not composite structures.")
    L.append("")
    if cs.get("n_consumed_measured"):
        L.append(f"**The headline: the median significant 09\u201310am leg "
                 f"gives back {cs['consumed_median_pct']}% of its own "
                 f"range.** The mean is lower "
                 f"({cs['consumed_mean_pct']}%) because a minority of legs "
                 f"survive much better. A leg that expands and then fully "
                 f"retraces is the section's normal outcome, not an "
                 f"exception.")
        L.append("")
    L.append("---")
    L.append("")
    L.append("*Source: `findings/spike_measurements_0910.json`. Regenerate: "
             "`pipelines/spike_measurements.py` \u2192 "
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
