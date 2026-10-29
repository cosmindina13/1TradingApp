"""D / E / F - leg structure.

Legs come from shared/smc_events.build_legs: consecutive ALTERNATING swing
pivots, measured extreme-to-extreme, never close-to-close. The engine applies
NO size floor, so `medium` and `large` are COUNTS of legs at or above a size
and nothing is censored out of the table.

The two no-peak sessions (08-06, 09-02) have no split point, so they are
measured as ONE whole-window half rather than dropped: a peak that never
printed is not an absence of movement, and its waves are still tradable.
"""
from . import common
from .common import leg_counts, tbl, _stat


def _read(m, g):
    """Trading read from COUNTS. Exact leg size is deliberately not used:
    many medium legs imply conflict, few large ones imply a slow and
    predictable market, and few of either implies neither."""
    if m >= 5 and g <= 1:
        return "**volatile** \u2014 many medium legs; conflict, favours scalping"
    if g >= 2:
        return "**large moves** \u2014 fewer, bigger legs; slower fills, wider holds"
    if m >= 2:
        return "**mixed** \u2014 some waves, some travel"
    return "**calm** \u2014 neither waves nor large moves; little to trade"


def structure(L, s, sp, ex):
    rows = s["tools"]["pre_london"].get("per_session") or {}
    per_day, halves, no_peak = leg_counts(rows)
    L.append("### D \u00b7 Leg structure \u2014 how many moves, how big")
    L.append("")
    L.append("A leg is the span between consecutive **alternating swing "
             "pivots**, measured extreme-to-extreme. A leg counts `medium` at "
             "**\u226520pt** and `large` at **>40pt**. These are *counts "
             "within* the half, so no movement is discarded, and direction is "
             "not used anywhere in this section.")
    L.append("")
    drows = []
    for lbl in ("pre-peak", "post-peak", "whole (no peak)"):
        v = halves[lbl]
        la, lo_, hi_ = _stat(v, 0)
        ma, _, _ = _stat(v, 1)
        ga, _, _ = _stat(v, 2)
        drows.append([lbl, len(v), la, lo_, hi_, ma, ga])
    allv = [x for v in halves.values() for x in v]
    la, lo_, hi_ = _stat(allv, 0)
    ma, _, _ = _stat(allv, 1)
    ga, _, _ = _stat(allv, 2)
    drows.append(["**all halves**", len(allv), la, lo_, hi_, ma, ga])
    L.append(tbl(["scope", "halves", "legs avg", "legs min", "legs max",
                  "medium avg", "large avg"], drows,
                 ["---", "---:", "---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    if common.LEG_ERROR:
        L.append(f"> \u26a0\ufe0f **LEG MEASUREMENT UNAVAILABLE** \u2014 "
                 f"`{common.LEG_ERROR}`. Every leg figure in this section reads 0 and "
                 f"is **not** a market result.")
        L.append("")
    L.append("> `legs avg` counts pivots, so a session whose peak printed in "
             "the first minutes has fewer chances to form a swing \u2014 read "
             "it against the 65-bar window.")
    L.append("")

    L.append("### E \u00b7 Per session \u2014 both halves combined")
    L.append("")
    L.append("`start`\u2192`end` is the measured span. With no peak the span is "
             "the whole window, because the split point does not exist but the "
             "movement does.")
    L.append("")
    L.append(tbl(["date", "phase", "span", "bars", "legs",
                  "medium \u226520pt", "large >40pt", "read"],
                 [[d, f"`{rows[d].get('phase')}`",
                   ("06:45\u201307:50 whole" if not rows[d].get("peak_utc")
                    else f"06:45\u2192{end} + post \u2192 07:50"),
                   bars_n, legs_n, med_n, large_n, _read(med_n, large_n)]
                  for d, legs_n, med_n, large_n, end, bars_n in per_day],
                 ["---"] + ["---:"] * 7))
    L.append("")
    L.append("> `bars` sits beside the leg count **on purpose**. A `0 legs` row "
             "usually means the peak printed before the window had room for two "
             "pivots \u2014 07-30 peaked after **1 bar** \u2014 not that the "
             "market was flat. Read legs-per-bar, never legs alone.")
    L.append("")

    L.append("### F \u00b7 Per phase \u2014 both halves combined")
    L.append("")
    L.append("**Purpose: which kind of trading each phase suits.** Halves are "
             "combined per session first, so phases are compared on "
             "whole-session structure rather than on a split that is itself an "
             "artefact of the peak.")
    L.append("")
    byphase = {}
    for d, legs_n, med_n, large_n, _e, _b in per_day:
        byphase.setdefault(rows[d].get("phase"), []).append(
            (legs_n, med_n, large_n))
    prows = []
    for ph in ["NEUTRAL", "BUILDUP", "RESISTANCE_TAG", "COORDINATED_SELL"]:
        v = byphase.get(ph)
        if not v:
            continue
        am = sum(x[1] for x in v) / len(v)
        ag = sum(x[2] for x in v) / len(v)
        prows.append([f"`{ph}`", len(v),
                      f"{sum(x[0] for x in v) / len(v):.2f}",
                      f"{am:.2f}", f"{ag:.2f}", _read(round(am), round(ag))])
    L.append(tbl(["phase", "sessions", "legs avg", "medium avg", "large avg",
                  "read"], prows,
                 ["---", "---:", "---:", "---:", "---:", "---"]))
    L.append("")
    L.append("> **Descriptive, not a recommendation.** It reports what the "
             "structure looked like per phase. `NEUTRAL` "
             f"({len(byphase.get('NEUTRAL', []))} sessions) has no peak split at "
             "all, so its row describes whole-window movement only.")
    L.append("")
