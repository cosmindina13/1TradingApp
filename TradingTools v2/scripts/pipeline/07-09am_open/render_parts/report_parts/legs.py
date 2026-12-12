"""E \u2014 leg structure per phase (was D / E / F).

WHAT CHANGED 2026-11-19
----------------------
D (leg structure per half)     REMOVED. Redundant with E: E already carries
                               legs / medium / large per phase, and the
                               size bands now come from
                               shared.measurements.leg_size_counts.
E (per session, 17 rows)       REMOVED. Per-day rows live in the snapshot
                               JSON; only the distribution is printed.
F (per phase, both halves)     PROMOTED TO E. This is the only table that
                               crosses the detector's own phase label with
                               leg structure \u2014 it tests whether a phase
                               actually trends. It kept its averages.

Legs come from shared/smc_events.build_legs: consecutive ALTERNATING swing
pivots, measured extreme-to-extreme, never close-to-close. Size bands and the
trading-read string come from shared.measurements so every section buckets legs
the same way.
"""
from . import common
from .common import tbl
from shared.measurements import (
    dominant_size, leg_size_counts, summary_stats,
)


def structure(L, s, sp, ex):
    rows = s["tools"]["pre_london"].get("per_session") or {}
    per_day, halves, no_peak = common.leg_counts(rows)

    L.append("## E \u00b7 Leg structure \u2014 how many moves, how big")
    L.append("")
    L.append("A leg is the span between consecutive **alternating swing "
             "pivots**, measured extreme-to-extreme. Legs come from "
             "`shared.smc_events.build_legs`; the size bands come from "
             "`shared.measurements` \u2014 `medium` at **\u226520pt** and "
             "`large` at **>40pt**, with everything under 20pt counted as "
             "`small` rather than discarded. These are *counts within* the "
             "phase, so no movement is censored out.")
    L.append("")
    if common.LEG_ERROR:
        L.append(f"> \u26a0\ufe0f **LEG MEASUREMENT UNAVAILABLE** \u2014 "
                 f"`{common.LEG_ERROR}`. Every leg figure in this section reads 0 "
                 f"and is **not** a market result.")
        L.append("")

    # group per-phase: (legs, small, medium, large) per session
    byphase = {}
    for d, legs_n, med_n, large_n, _e, _b, small_n in per_day:
        byphase.setdefault(rows[d].get("phase"), []).append(
            (legs_n, small_n, med_n, large_n))

    prows = []
    for ph in ["NEUTRAL", "BUILDUP", "RESISTANCE_TAG", "COORDINATED_SELL"]:
        v = byphase.get(ph)
        if not v:
            continue
        lg = summary_stats([x[0] for x in v])
        sm = summary_stats([x[1] for x in v])
        md = summary_stats([x[2] for x in v])
        rg = summary_stats([x[3] for x in v])
        am = md["mean"] if md["count"] else 0.0
        ag = rg["mean"] if rg["count"] else 0.0
        prows.append([f"`{ph}`", len(v),
                      f"{lg['mean']:.2f}",
                      f"{sm['mean']:.2f}" if sm["count"] else "\u2014",
                      f"{md['mean']:.2f}",
                      f"{rg['mean']:.2f}",
                      dominant_size(am, ag)])
    L.append(tbl(["phase", "sessions", "legs avg", "small avg", "medium avg",
                  "large avg", "read"], prows,
                 ["---", "---:", "---:", "---:", "---:", "---:", "---"]))
    L.append("> `small` <20pt, `medium` 20\u201340pt, `large` >40pt \u2014 "
             "exclusive, and they sum to `legs`.")
    L.append("")