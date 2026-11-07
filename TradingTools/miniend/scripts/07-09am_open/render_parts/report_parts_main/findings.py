"""The cross-day finding sections plus volume recurrence."""

from .common import Ctx, tbl, sparkline, cons_cells, _chron, _volume_scanner_section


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
    # Imported here, not at module top: start_of_hour has no dependency on this
    # module, but keeping the import local makes the dependency explicit and
    # avoids any import-order surprise when render_report loads both.
    from . import start_of_hour

    p, c, t, N = x.p, x.c, x.t, x.N
    L.append("## [p1] 1. Where both happen — spike **and** structure break together")
    L.append("")
    rr3 = _chron(x.s["clusters"]["BOTH"])
    if rr3:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 f"{r['n_events_per_day']}",
                 r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]]
                for r in rr3]
        L.append(tbl(["UTC range", "**n/days**", "events/day", "up-first",
                      "**consumed**", "H/P/F", "**give-back starts**",
                      "mean pts", "max pts"],
                     data,
                     ["---", ":---:", "---:", "---:", "---:",
                      "---:", "---:", "---:", "---:"]))
        L.append("")
        lg = x.s["length"]
    else:
        L.append("_none_")
    L.append("")
    # The 07:00 / 08:00 anchor event belongs to this table's story: it is the
    # only clock in the section carrying a directional lean, measured on the
    # same legs. Emitted here rather than as its own numbered section so it
    # reads as part of §1 instead of a detached appendix.
    # HTML is the mid-market surface: tables only, no prose. The .md keeps every
    # measurement note. Move-size line is .md-only for the same reason.
    terse = bool(getattr(x, "terse", False))
    if not terse:
        L.append(f"**Move size when both occur:** median "
                 f"**{x.s['length']['median_move_pts']} pts**, mean "
                 f"{x.s['length']['mean_move_pts']} pts, max "
                 f"{x.s['length']['max_move_pts']} pts (n={x.s['length']['n']}).")
    L.append("")
    start_of_hour.anchor_table(L, x, terse=terse)
    start_of_hour.verdict(L, x, terse=terse)


def trailing_episodes(L, x):
    L.append("## [p3b] 3b. Trailing-baseline episodes - LIVE view")
    L.append("")
    te = x.s.get("trailing_episodes") or {}
    warm = (te.get("config") or {}).get("warmup_from") or "06:00"
    warm_hm = warm[:5]
    terse = bool(getattr(x, "terse", False))
    if not terse:
        L.append("One-minute bars at or above 1.3x the mean of the preceding 30 "
                 f"minutes, detection warmed from {warm_hm} so the 07:00 baseline "
                 "is not starved. Only episodes whose PEAK is at or after 07:00 "
                 "are shown.")
        L.append("")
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
    L.append(f"{len(eps)} episodes with a {warm_hm} warm-up; a cold in-window "
             "baseline under-reports.")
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
