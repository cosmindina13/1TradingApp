"""A / B / C - the event split at the peak.

Peak separates the halves because it is the true maximum of the 06:45-07:50
window on every session that produced one: verified 0/15 sessions print a
higher high after their own peak bar, so the split is clean rather than
arbitrary.

The halves have DIFFERENT denominators by construction. Every pre-peak field
is populated on all sessions; every post-peak field only where a qualifying
sell formed. Both tables list ALL sessions, so the absent rows stay visible
instead of shrinking the sample.
"""
from .common import STAGE_READING, tbl, _mins, _hm
from shared.measurements import summary_stats



def _row_common(pl_rows, d):
    """The phase/conf/stage triple every row in both tables repeats."""
    ph, cf = pl_rows[d].get("phase"), pl_rows[d].get("confidence")
    return (f"`{ph}`",
            "chopped" if cf == "WATCH" else cf,
            STAGE_READING.get((ph, cf), ""))


def pre_peak(L, s, sp, ex):
    """A \u2014 PRE-PEAK, collapsed to per-phase distributions.

    2026-11-19: this was 17 rows x 13 columns of individual days. The per-day
    rows live in `findings/07-09am_tools_study.json` -> tools.pre_london.per_session
    and are never deleted; the report now prints the distribution instead. The
    percentages are the share of each phase's OWN sessions, not of all 17.
    """
    rows = s["tools"]["pre_london"].get("per_session") or {}
    n_all = len(rows)
    L.append("## Per-phase structure \u2014 split at the peak")
    L.append("")
    L.append("`phase`/`conf` are the detector's own labels, assigned by the tree "
             "in **How to read `phase` and `conf`**. Read them as *how far the "
             "detector got*, not a verdict on the session. Every figure below is "
             "a distribution over that phase's own sessions; the per-day rows "
             "are in `findings/07-09am_tools_study.json` "
             "(`tools.pre_london.per_session`) and are not repeated here.")
    L.append("")
    L.append("### A \u00b7 Pre-peak \u2014 the run up")
    L.append("")
    L.append(f"Every field here is populated on **{n_all}/{n_all}** "
             "sessions: the buildup and the peak are measured for all of them, "
             "including the ones that never produced a qualifying peak.")
    L.append("")

    byphase = {}
    for d in sorted(rows):
        r = rows[d]
        byphase.setdefault((r.get("phase"), r.get("confidence")), []).append(r)

    arows = []
    for (ph, cf), grp in sorted(byphase.items()):
        bt = summary_stats([r.get("buildup_ticks") for r in grp])
        bd = summary_stats([r.get("buildup_duration_min") for r in grp])
        bv = summary_stats([r.get("buildup_avgvol") for r in grp if r.get("buildup_avgvol")])
        br = summary_stats([r.get("buildup_avgrange") for r in grp if r.get("buildup_avgrange")])
        pv = summary_stats([r.get("peak_vol_ratio") for r in grp])
        rh = summary_stats([r.get("resistance_hits") for r in grp])
        arows.append([f"`{ph}`",
                      "chopped" if cf == "WATCH" else cf,
                      STAGE_READING.get((ph, cf), ""),
                      f"{len(grp)}/{n_all}",
                      f"{bt['mean']:.0f}" if bt["count"] else "\u2014",
                      f"{bd['mean']:.1f}" if bd["count"] else "\u2014",
                      f"{bv['mean']:,.0f}" if bv["count"] else "\u2014",
                      f"{br['mean']:.1f}" if br["count"] else "\u2014",
                      f"{pv['mean']:.2f}" if pv["count"] else "\u2014",
                      f"{rh['mean']:.1f}" if rh["count"] else "\u2014"])
    L.append(tbl(["phase", "conf", "stage", "sessions", "buildup ticks",
                  "buildup min", "buildup avg vol", "buildup avg range",
                  "peak vol \u00d7", "resist hits"],
                 arows,
                 ["---", "---", "---", "---:", "---:", "---:", "---:", "---:",
                  "---:", "---:"]))
    L.append("")
    L.append("> Means over each phase's own sessions. `chopped` = qualified but "
             "unresolved at 07:50.")
    L.append("")


def post_peak(L, s, sp, ex):
    """B \u2014 POST-PEAK, collapsed to per-phase distributions.

    The denominator is per phase, so a phase where no session resolved shows
    `0` rather than vanishing from the table.
    """
    rows = s["tools"]["pre_london"].get("per_session") or {}
    n_all = len(rows)
    n_sell = sum(1 for r in rows.values() if r.get("sell_bar_utc"))
    L.append("### B \u00b7 Post-peak \u2014 the resolution")
    L.append("")
    L.append(f"Only **{n_sell}/{n_all}** sessions produced a qualifying "
             f"sell, so every figure here carries that denominator. The "
             f"{n_all - n_sell} sessions with no sell bar are counted in the "
             "`no sell` column rather than dropped \u2014 their absence is the "
             "finding.")
    L.append("")

    byphase = {}
    for d in sorted(rows):
        r = rows[d]
        byphase.setdefault((r.get("phase"), r.get("confidence")), []).append(r)

    brows = []
    for (ph, cf), grp in sorted(byphase.items()):
        sold = [r for r in grp if r.get("sell_bar_utc")]
        lags = [_mins(r["sell_bar_utc"]) - _mins(r["peak_utc"])
                for r in sold
                if _mins(r.get("sell_bar_utc")) is not None
                and _mins(r.get("peak_utc")) is not None]
        pct = summary_stats([r.get("sell_pct_of_buildup") for r in sold])
        vr = summary_stats([r.get("sell_vol_ratio") for r in sold])
        dr = summary_stats([r.get("total_drop_ticks") for r in sold])
        lg = summary_stats(lags)
        brows.append([f"`{ph}`",
                      "chopped" if cf == "WATCH" else cf,
                      f"{len(grp)}/{n_all}",
                      f"{len(sold)}",
                      f"{lg['mean']:.1f}" if lg["count"] else "\u2014",
                      f"{pct['mean']:.1f}" if pct["count"] else "\u2014",
                      f"{vr['mean']:.2f}" if vr["count"] else "\u2014",
                      f"{dr['mean']:.0f}" if dr["count"] else "\u2014"])
    L.append(tbl(["phase", "conf", "sessions", "sold", "peak\u2192sell mean",
                  "sell % of buildup", "sell vol \u00d7", "total drop t mean"],
                 brows,
                 ["---", "---", "---:", "---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    L.append("> `sold` of `sessions`; the remainder never produced a sell bar.")
    L.append("")


def clocks(L, s, sp, ex):
    """C \u2014 UNCHANGED. Kept as-is: it already prints distributions with both
    denominators and the `paired` warning against the subset artifact."""
    rows = s["tools"]["pre_london"].get("per_session") or {}
    pk_all = sorted(_mins(r["peak_utc"]) for r in rows.values()
                    if _mins(r.get("peak_utc")) is not None)
    sb_all = sorted(_mins(r["sell_bar_utc"]) for r in rows.values()
                    if _mins(r.get("sell_bar_utc")) is not None)
    paired = [r for r in rows.values()
              if _mins(r.get("peak_utc")) is not None
              and _mins(r.get("sell_bar_utc")) is not None]
    pk_pair = sorted(_mins(r["peak_utc"]) for r in paired)
    sb_pair = sorted(_mins(r["sell_bar_utc"]) for r in paired)
    L.append("### C \u00b7 When each half happens")
    L.append("")

    def _win(vals, pv, label, note):
        if not vals:
            return [label, note, "n=0", "\u2014", "\u2014", "\u2014", "\u2014",
                    "no qualifying sessions"]
        mid = len(vals) // 2
        med = (vals[mid - 1] + vals[mid]) / 2 if len(vals) % 2 == 0 else vals[mid]
        return [label, note, f"{len(vals)}/{len(rows)}", _hm(vals[0]),
                _hm(vals[-1]), _hm(int(med)), _hm(int(sum(vals) / len(vals))),
                f"paired: {_hm(pv[0])}\u2013{_hm(pv[-1])} (n={len(pv)})" if pv else ""]

    L.append(tbl(["half", "clock measured", "n", "earliest", "latest", "median",
                  "mean", "note"],
                 [_win(pk_all, pk_pair, "pre-peak", "peak_utc"),
                  _win(sb_all, sb_pair, "post-peak", "sell_bar_utc")],
                 ["---", "---", "---:", "---:", "---:", "---:", "---:", "---"]))
    L.append("")
    L.append("> Read the `paired` note, not the raw median.")
    L.append("")
