"""The cross-day finding sections plus volume recurrence."""

import json
from pathlib import Path

from .common import Ctx, tbl, sparkline, cons_cells, _chron, _volume_scanner_section

DASH = "—"


def volume_spikes(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    L.append("## [p2] 2. Where volume spikes tend to happen")
    L.append("")
    rows1 = _chron(x.s["clusters"]["BOTH"] + x.s["clusters"]["VOL_ONLY"])
    seen, rr = set(), []
    for r in rows1:
        if r["start"] not in seen:
            seen.add(r["start"]); rr.append(r)
    if rr:
        w = sparkline([r["n_days"] for r in rr],
                      min(x["n_days"] for x in rr),
                      max(x["n_days"] for x in rr))
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 f"{r['n_events_per_day']}", r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]]
                for r in rr]
        L.append(tbl(["UTC range", "**n/days**", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data,
                     ["---", ":---:", "---:", "---:",
                      "---:", "---:", "---:", "---:"]))
        L.append("")
        L.append(f"**Frequency profile** (each bar = one cluster, left→right 07:00 onward):  "
                 f"`{w}`")
    else:
        L.append("_none_")
    L.append("")



def structure(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    L.append("## [p3] 3. Where bull / bear structure changes tend to happen")
    L.append("")
    rows2 = _chron(x.s["clusters"]["BOTH"] + x.s["clusters"]["PRICE_ONLY"])
    seen, rr2 = set(), []
    for r in rows2:
        if r["start"] not in seen:
            seen.add(r["start"]); rr2.append(r)
    if rr2:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 f"{r['n_events_per_day']}", r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]]
                for r in rr2]
        L.append(tbl(["UTC range", "**n/days**", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data,
                     ["---", ":---:", "---:", "---:",
                      "---:", "---:", "---:", "---:"]))
    else:
        L.append("_none_")
    L.append("")



def both_happen(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    L.append("## [p1] 1. Where both happen — spike **and** structure break together")
    L.append("")
    rr3 = _chron(x.s["clusters"]["BOTH"])
    if rr3:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 (f"{r['spike_vs_section_mean']:.2f}\u00d7"
                  if isinstance(r.get("spike_vs_section_mean"), (int, float))
                  else "-"),
                 f"{r['n_events_per_day']}",
                 r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]]
                for r in rr3]
        L.append(tbl(["UTC range", "**n/days**", "**spike vol**",
                      "events/day", "up-first",
                      "**consumed**", "H/P/F", "**give-back starts**",
                      "mean pts", "max pts"],
                     data,
                     ["---", ":---:", ":---:", "---:", "---:", "---:",
                      "---:", "---:", "---:", "---:"]))
        L.append("")
        lg = x.s["length"]
    else:
        L.append("_none_")
    L.append("")
    # The 07:00 / 08:00 anchor event USED to be emitted here as a nested
    # `### The 07:00 / 08:00 anchor event` table. Removed 2026-11-22: that
    # measurement is owned by `reports/report_start_of_hour.md` (renderer
    # `render_start_of_hour_report.py`, evidence `findings/start_of_hour_all.json`,
    # stored in `section_findings` tool='start_of_hour'). Publishing it twice --
    # once here, once there -- is how two copies of one rate drift apart, and the
    # copy here was the one with no gate. Read the owner instead.
    # HTML is the mid-market surface: tables only, no prose. The .md keeps every
    # measurement note. Move-size line is .md-only for the same reason.
    terse = bool(getattr(x, "terse", False))
    if not terse:
        L.append(f"**Move size when both occur:** median "
                 f"**{x.s['length']['median_move_pts']} pts**, mean "
                 f"{x.s['length']['mean_move_pts']} pts, max "
                 f"{x.s['length']['max_move_pts']} pts (n={x.s['length']['n']}).")
    L.append("")
    if not terse:
        L.append("> **The 07:00 / 08:00 anchor event is not repeated here.** "
                 "It is owned by "
                 "[`report_start_of_hour.md`](report_start_of_hour.md) "
                 "(§1-§2: eight anchors, tolerance ladder, volume split). "
                 "This report covers where spikes and breaks happen; that "
                 "report covers the anchor measurement. One number, one home.")
        L.append("")


def _flattened_rows(name, *, n_sessions=17):
    """Read one flattened episode table from findings/<name>.json.

    Both 3b tables are produced the same way: a scanner writes per-session
    episodes to the DB, then a flattener clusters their START minutes into UTC
    ranges and writes findings/<name>.json. This reads that file.

    Returns (rows, meta) or ([], {}) when the file is absent, so the section
    degrades to a message instead of failing -- a report must never die because
    an optional measurement was not rebuilt.
    """
    path = (Path(__file__).resolve().parent.parent.parent / "findings"
            / f"{name}.json")
    if not path.exists():
        return [], {}
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return [], {}
    n = ((doc.get("population") or {}).get("n_sessions") or n_sessions)
    rows = []
    for c in doc.get("clusters") or []:
        rows.append(c)
    return rows, {"n_sessions": n, "totals": doc.get("totals") or {}}


def _range_rows(x):
    """Rows for 3b-i (range, points)."""
    rows, meta = _flattened_rows("range_episodes")
    out = []
    for c in rows:
        out.append([
            f"{c['start']}–{c['end']}",
            f"{c['n_days']}/{meta['n_sessions']}",
            f"{c['per_day']}",
            f"{c['duration_median_min']:g}m",
            f"{c['duration_max_min']}m",
            f"{c['peak_pts_mean']:.1f}",
            f"{c['peak_pts_max']:.1f}",
            f"{c['baseline_pts_mean']:.1f}",
            f"{c['peak_over_baseline']:.2f}x" if c.get("peak_over_baseline") else DASH,
        ])
    return out, meta


def _volume_rows(x):
    """Rows for 3b-ii (volume, contracts)."""
    rows, meta = _flattened_rows("volume_episodes")
    out = []
    for c in rows:
        out.append([
            f"{c['start']}–{c['end']}",
            f"{c['n_days']}/{meta['n_sessions']}",
            f"{c['per_day']}",
            f"{c['duration_median_min']:g}m",
            f"{c['duration_max_min']}m",
            f"{c['peak_vol_mean']:,.0f}",
            f"{c['peak_vol_max']:,.0f}",
            f"{c['baseline_vol_mean']:,.0f}",
            f"{c['peak_over_baseline']:.2f}x" if c.get("peak_over_baseline") else DASH,
        ])
    return out, meta


def trailing_episodes(L, x):
    """3b -- two reactive views over the same bars: RANGE (pts) and VOLUME.

    WHY BOTH
    --------
    Volume asks "was this minute busy?"; range asks "did it travel?". They are
    different questions and routinely disagree. The volume view fires at every
    round hour (07:00, 08:00) because its trailing baseline straddles a data
    boundary; the range view does not share that failure mode, and it finds the
    same 07:59-08:05 clock window for a structural reason instead. Publishing
    one alone would hide the other's blind spot.

    Both are REACTIVE (trailing baseline: "big right now"), NOT the cross-day
    hour-slot view section 1 uses. Neither substitutes for the other.
    """
    L.append("## [p3b] 3b. Trailing-baseline episodes — range and volume")
    L.append("")
    te = x.s.get("trailing_episodes") or {}
    warm = (te.get("config") or {}).get("warmup_from") or "06:00"
    warm_hm = warm[:5]
    terse = bool(getattr(x, "terse", False))

    if not terse:
        L.append("Both tables are **reactive** readings: each bar is compared "
                 "with the **preceding 30 bars of the same session** "
                 "(\"is this minute big right now\"), detection warmed from "
                 f"**{warm_hm}** so the 07:00 baseline is not starved. That is "
                 "NOT the cross-day hour-slot view section 1 uses — the "
                 "two answer different questions and neither substitutes for "
                 "the other.")
        L.append("")
        L.append("**Range** asks *did this minute travel*; **volume** asks "
                 "*was this minute busy*. They disagree routinely, and the "
                 "round-hour volume spikes in the second table are a known "
                 "data-boundary artifact — read the range table first.")
        L.append("")

    # ---- 3b-i. RANGE, flattened -------------------------------------
    rr, rmeta = _range_rows(x)
    L.append("### 3b-i · Range episodes (points)")
    L.append("")
    if rr:
        L.append(tbl(["UTC range", "**n/days**", "ep/day", "dur med", "dur max",
                      "peak pts mean", "peak pts max", "baseline pts",
                      "peak / baseline"],
                     rr,
                     ["---", ":---:", "---:", "---:", "---:", "---:", "---:",
                      "---:", "---:"]))
        L.append("")
        L.append("Clustered on each episode's **start** minute (5-min "
                 "tolerance, >=2 days). The per-session rows behind this "
                 "table are not printed: they live in "
                 "`section_findings` (`section_id='07-09am'`, "
                 "`tool='range_episodes'`) and in "
                 "`findings/range_episodes.json`.")
    else:
        L.append("_range_episodes.json not built — run "
                 "`pipelines/scan_range_episodes.py`._")
    L.append("")

    # ---- 3b-ii. VOLUME, flattened -----------------------------------
    L.append("### 3b-ii · Volume episodes (contracts)")
    L.append("")
    if not terse:
        L.append("1-minute bars at or above **1.3x** the mean of the preceding "
                 f"30 minutes, warmed from {warm_hm}. Only episodes whose PEAK "
                 "is at or after 07:00 are kept. Clustered on each episode's "
                 "**start** minute (5-min tolerance, >=2 days).")
        L.append("")
    vr, vmeta = _volume_rows(x)
    if vr:
        L.append(tbl(["UTC range", "**n/days**", "ep/day", "dur med", "dur max",
                      "peak vol mean", "peak vol max", "baseline vol",
                      "peak / baseline"],
                     vr,
                     ["---", ":---:", "---:", "---:", "---:", "---:", "---:",
                      "---:", "---:"]))
        L.append("")
        n_ep = (vmeta.get("totals") or {}).get("episodes")
        L.append(f"{n_ep} episodes flattened into {len(vr)} UTC ranges. The "
                 "per-session rows are not printed: they live in "
                 "`section_findings` (`section_id='07-09am'`, "
                 "`tool='volume_episodes'`) and in "
                 "`findings/volume_episodes.json`.")
    else:
        L.append("_volume_episodes.json not built — run "
                 "`pipelines/scan_volume_episodes.py`._")
    L.append("")
    if not terse:
        L.append("**The round-hour spikes are real and structural.** 06:58-07:04 "
                 "and 07:55-08:01 read 17/17 with the longest durations "
                 "(16m and 37m maxima) -- the trailing baseline straddles a "
                 "session boundary there, so the denominator collapses. Read "
                 "them as a data artifact, never as a market event; 3b-i is "
                 "the view that does not share this failure mode.")
        L.append("")
        L.append("**R10 caution (moved here 2026-11-22).** This block used to "
                 "live in the anchor-event section, which has been removed from "
                 "this report and is now owned by "
                 "`report_start_of_hour.md`. The warning belongs with the "
                 "volume numbers it is about, so it moved here. A near-perfect "
                 "rate on a round hour is often structural. `08:00` volume "
                 "reads 16-17/17 on a trailing baseline; the cross-day "
                 "hour-slot baseline removes every perfect round hour while "
                 "**08:00 stays 15/17** -- so 08:00 survives a better baseline, "
                 "but treat perfect round-hour rates as artifacts, not market "
                 "events.")
        L.append("")


def volume_recurrence(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    L.append("## [p3c] 3c. Volume recurrence - second method")
    L.append("")
    L.extend(_volume_scanner_section(x.s))
    L.append("")



def half_vol(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    L.append("## [p6] 4. Half measure — volume spike, no significant price move")
    L.append("")
    L.append("_Kept on purpose. At 17 sessions we cannot separate a real "
             "artifact from a rare coincidence from noise. Revisit when the "
             "population grows — re-read this file each run._")
    L.append("")
    rr4 = _chron(x.s["clusters"]["VOL_ONLY"])
    if rr4:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 f"{r['n_events_per_day']}", r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]] for r in rr4]
        L.append(tbl(["UTC range", "**n/days**", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data, ["---", ":---:", "---:", "---:", "---:", "---:",
                            "---:", "---:", "---:", "---:"]))
    else:
        L.append("_none — every recurring spike produced a significant move_")
    L.append("")



def half_price(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    L.append("## [p7] 5. Half measure — price move, no notable volume spike")
    L.append("")
    rr5 = _chron(x.s["clusters"]["PRICE_ONLY"])
    if rr5:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 f"{r['n_events_per_day']}", r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]] for r in rr5]
        L.append(tbl(["UTC range", "**n/days**", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data, ["---", ":---:", "---:", "---:", "---:", "---:",
                            "---:", "---:", "---:", "---:"]))
    else:
        L.append("_none_")
    L.append("")
