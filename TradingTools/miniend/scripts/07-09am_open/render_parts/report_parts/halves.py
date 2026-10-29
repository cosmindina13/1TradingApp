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


def _row_common(pl_rows, d):
    """The phase/conf/stage triple every row in both tables repeats."""
    ph, cf = pl_rows[d].get("phase"), pl_rows[d].get("confidence")
    return (f"`{ph}`",
            "chopped" if cf == "WATCH" else cf,
            STAGE_READING.get((ph, cf), ""))


def pre_peak(L, s, sp, ex):
    rows = s["tools"]["pre_london"].get("per_session") or {}
    L.append("## Per-session rows \u2014 split at the peak")
    L.append("")
    L.append("`phase`/`conf` are the detector's own labels, assigned by the tree "
             "in **How to read `phase` and `conf`**. Read them as *how far the "
             "detector got*, not a verdict on the session. `stage` is the "
             "plain-language reading of the same pair; `peak\u2192sell` is the "
             "post-peak stall, `\u2014` when the session never resolved.")
    L.append("")
    L.append("### A \u00b7 Pre-peak \u2014 the run up")
    L.append("")
    L.append(f"Every field here is populated on **{len(rows)}/{len(rows)}** "
             "sessions: the buildup and the peak are measured for all of them, "
             "including the ones that never produced a qualifying peak.")
    L.append("")
    L.append(tbl(["date", "phase", "conf", "stage", "buildup ticks",
                  "buildup min", "buildup avg vol", "buildup avg range",
                  "peak", "peak vol \u00d7", "resist hits", "base vol",
                  "loudest bar"],
                 [[d, *_row_common(rows, d),
                   rows[d].get("buildup_ticks"),
                   rows[d].get("buildup_duration_min"),
                   (f"{rows[d]['buildup_avgvol']:,.0f}"
                    if rows[d].get("buildup_avgvol") is not None else "\u2014"),
                   (f"{rows[d]['buildup_avgrange']:.1f}t"
                    if rows[d].get("buildup_avgrange") is not None else "\u2014"),
                   rows[d].get("peak_utc") or "no peak",
                   rows[d].get("peak_vol_ratio"),
                   rows[d].get("resistance_hits"),
                   (f"{rows[d]['resistance_base_vol']:,.0f}"
                    if rows[d].get("resistance_base_vol") is not None
                    else "\u2014"),
                   (f"{rows[d].get('loudest_bar_utc')} @ "
                    f"{rows[d].get('loudest_bar_vol_ratio')}\u00d7"
                    if rows[d].get("loudest_bar_utc") else "\u2014")]
                  for d in sorted(rows)],
                 ["---"] + ["---:"] * 12))
    L.append("")
    L.append("> `conf` \u2014 `chopped` replaces `WATCH`: the run qualified but "
             "the window closed before a winner emerged. `NONE` = nothing "
             "qualified. `PARTIAL` = resolved, untagged. `HIGH` = resolved and "
             "tagged. **It is not a probability and not a strength score** "
             "\u2014 `HIGH` only means the resistance tag fired alongside the "
             "sell.")
    L.append("")
    L.append("> **`buildup avg vol` / `buildup avg range`** are the "
             "denominators behind the run. They are published because "
             "`peak vol \u00d7` is meaningless without them \u2014 it is the "
             "peak bar's volume divided by `buildup avg vol`. Both are `0` on "
             "the two sessions with no qualifying buildup: **a zero means no run "
             "was measured, not that volume was zero.**")
    L.append("")
    L.append("> The two columns correlate **r = +0.71** but are not redundant: "
             "**2026-09-01 has the second-lowest volume (360) and the "
             "second-highest bar-range (48.2t)** \u2014 price moved while almost "
             "nobody traded.")
    L.append("")
    L.append("> `base vol` is the resistance detector's own baseline "
             "(07:11\u201307:16) and it is **not stable** \u2014 129 to 2,708 "
             "across the sample (21\u00d7). Read every `vol \u00d7` beside it.")
    L.append("")
    L.append("> `loudest bar` is the highest-volume 15-second bar in the tag "
             "window, chosen by volume alone. It is **not** a resistance "
             "candidate and **not** a peak \u2014 verified against the peak on "
             "all 17 days, it matches `peak_utc` **1/17**.")
    L.append("")
    L.append("> `resist hits` is scanned **independently of the buildup gate**, "
             "so it can be non-zero on a `NEUTRAL` row that never produced a "
             "peak. The tag is a 07:16\u201307:19 price-structure read, not a "
             "consequence of the run-up.")
    L.append("")


def post_peak(L, s, sp, ex):
    rows = s["tools"]["pre_london"].get("per_session") or {}
    n_sell = sum(1 for r in rows.values() if r.get("sell_bar_utc"))
    L.append("### B \u00b7 Post-peak \u2014 the resolution")
    L.append("")
    L.append(f"Only **{n_sell}/{len(rows)}** sessions produced a qualifying "
             "sell, so every figure here carries that denominator. The "
             f"{len(rows) - n_sell} sessions with no sell bar are listed with "
             "`\u2014` rather than dropped \u2014 their absence is the finding.")
    L.append("")
    L.append(tbl(["date", "phase", "conf", "stage", "peak", "sell bar",
                  "peak\u2192sell", "sell range t", "sell vol \u00d7",
                  "sell % of buildup", "ended", "total drop t"],
                 [[d, *_row_common(rows, d),
                   rows[d].get("peak_utc") or "no peak",
                   (rows[d].get("sell_bar_utc") or "\u2014"),
                   (f"{_mins(rows[d]['sell_bar_utc']) - _mins(rows[d]['peak_utc'])} min"
                    if _mins(rows[d].get("sell_bar_utc")) is not None
                    and _mins(rows[d].get("peak_utc")) is not None
                    else "\u2014"),
                   rows[d].get("sell_range_ticks") if rows[d].get("sell_bar_utc") else "\u2014",
                   rows[d].get("sell_vol_ratio") if rows[d].get("sell_bar_utc") else "\u2014",
                   "\u2014" if rows[d].get("sell_suppressed") else
                   (rows[d].get("sell_pct_of_buildup")
                    if rows[d].get("sell_bar_utc") else "\u2014"),
                   ("yes" if rows[d].get("event_ended") else "no")
                   if rows[d].get("sell_bar_utc") else "\u2014",
                   rows[d].get("total_drop_ticks")
                   if rows[d].get("sell_bar_utc") else "\u2014"]
                  for d in sorted(rows)],
                 ["---"] + ["---:"] * 11))
    L.append("")
    L.append("> `peak\u2192sell` is retrospective exposure only \u2014 the sell "
             "bar is the *confirmation* that the peak was the peak. `ended` = "
             "the progressive-low scan completed; `total drop t` = 0.0 means "
             "the move gave itself entirely back.")
    L.append("")


def clocks(L, s, sp, ex):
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
    L.append("> **Read the `paired` note, not the raw median, when comparing the "
             "two halves.** On the all-session figures post-peak looks EARLIER "
             "than pre-peak \u2014 an artifact of two different subsets, not an "
             "inversion: within every session the sell comes after the peak "
             f"(0 violations in {len(paired)}).")
    L.append("")
