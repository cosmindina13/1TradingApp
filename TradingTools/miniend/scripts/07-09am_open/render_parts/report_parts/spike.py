"""G - the 07:16-07:19 spike event, plus G3, the baseline it is measured against.

WHY THE EVENT IS DEFINED SO NARROWLY
------------------------------------
An earlier draft reported a "median 23 minute event". That was the AFTERMATH
running on past the tag, mislabelled as the event - it cannot have been the
event, which cannot outlast its own 3-minute window. The event length here is
first hit to last hit INSIDE 07:16-07:19 and nothing else.

G3 exists because the two windows are one detector, not two: every hit in G
is decided by the 07:11-07:16 baseline. They were separate sections for a
while, which made it look like G was describing something the baseline section
was separately measuring.
"""
from .common import tbl


def spike(L, s, sp, ex):
    if not sp:
        return
    L.append("## G \u00b7 Event: the 07:16\u201307:19 spike "
             "(baseline 07:11\u201307:16)")
    L.append("")
    L.append("Measured **inside its own perimeter**. Market direction, "
             "continuation and aftermath are **deliberately not measured "
             "here** \u2014 they are separate questions needing their own "
             "definitions.")
    L.append("")
    L.append(f"A 15-second bar in **{sp['window_utc']}** qualifies when all "
             "three hold: small body (rejection, not continuation), loud "
             f"against its own baseline, and a real upper wick. The window "
             f"holds {sp['window_bars']} bars.")
    L.append("")
    L.append(f"**{sp['sessions_tagged']} of {sp['sessions_scanned']}** "
             "sessions contain at least one qualifying bar.")
    L.append("")

    def _r(label, dd, unit=""):
        if not dd:
            return [label, "\u2014", "\u2014", "\u2014", "\u2014"]
        return [label, dd["n"], f"{dd['median']}{unit}",
                f"{dd['min']}\u2013{dd['max']}{unit}", f"{dd['mean']}{unit}"]

    L.append(tbl(["measure", "n", "median", "range", "mean"],
                 [_r("**event length** (first\u2192last hit)",
                     sp["event_length_seconds"], "s"),
                  _r("hits per tagged session", sp["hit_counts"]),
                  _r("event wick (high\u2192close)", sp["event_wick_ticks"], "t"),
                  _r("event range (high\u2192low)", sp["event_range_ticks"], "t")],
                 ["---", "---:", "---:", "---:", "---:"]))
    L.append("")
    el = sp["event_length_seconds"]
    L.append(f"**The event is short.** Median **{el['median']}s**, longest "
             f"observed **{el['max']}s** \u2014 inside a "
             f"{sp['window_bars']}-bar window.")
    L.append("")
    L.append(tbl(["date", "phase", "hits", "event length", "first", "last",
                  "wick", "range", "vol \u00d7", "body %"],
                 [[r["date"], f"`{r.get('phase')}`", r.get("hits"),
                   f"{r.get('event_length_s')}s" if r.get("tagged") else "\u2014",
                   r.get("first_hit") or "\u2014",
                   r.get("last_hit") or "\u2014",
                   f"{r.get('event_wick_ticks')}t" if r.get("tagged") else "\u2014",
                   f"{r.get('event_range_ticks')}t" if r.get("tagged") else "\u2014",
                   r.get("event_vol_ratio") if r.get("tagged") else "\u2014",
                   r.get("event_body_pct") if r.get("tagged") else "\u2014"]
                  for r in sp["per_session"]],
                 ["---"] + ["---:"] * 9))
    L.append("")
    L.append("> `\u2014` means the session produced **no qualifying bar** "
             "\u2014 a measured result, not missing data. For those rows the "
             "gate inputs of the loudest bar are still published in "
             "`findings/0716_spike_event.json`, so a silent day can be audited "
             "rather than taken on trust.")
    L.append("")
    L.append("> **Direction is not measured and not implied.** The gate is a "
             "single-bar shape \u2014 small body, loud, long upper wick. That "
             "is consistent with sellers hitting that bar, and with nothing "
             "beyond it.")
    L.append("")
    L.append(f"> n={sp['sessions_tagged']} is below the project's 30-session "
             "threshold. Descriptive distribution only.")
    L.append("")


def baseline(L, s, sp, ex):
    """G3. The yardstick every G hit is measured against."""
    L.append("### G3 \u00b7 Volume baseline \u2014 tested, and deliberately "
             "NOT changed")
    L.append("")
    L.append("**What this measures:** the *yardstick* every hit above is "
             "measured against \u2014 average volume over 07:11\u201307:16. It "
             "does **not** measure market direction, trend or structure.")
    L.append("")
    L.append("Swapped for a cross-day hour-slot baseline as a control: tagged "
             "8/16 vs **11/17**, and a much tighter baseline spread "
             "(2.6\u00d7 vs 21\u00d7). Scored on **actual price rejection** "
             "the control **recovers 2 real rejections and deletes 3**, "
             "including **81.0t** and **50.0t**. **Trailing baseline kept.**")
    L.append("")
    L.append("> **Floor on the baseline: rejected.** Flooring at the median "
             "(1,049) flips 4 sessions \u2014 killing the same 81.0t and 50.0t "
             "real rejections to remove 6.0t and 14.0t of noise. A wash dressed "
             "up as a fix.")
    L.append(">")
    L.append("> **Cap on hit count: rejected as vacuous.** Observed hit counts "
             "are **0, 1, 2 and 3** \u2014 nothing exceeds 3. The "
             "\"7 simultaneous hits\" problem existed only under the rejected "
             "control, so a cap would fix a fault in a baseline not in use.")
    L.append(">")
    L.append("> **What stands:** `base vol` is published per session in table A, "
             "so a reader **sees** when the baseline collapsed (09-01 at 129, "
             "09-02 at 184) and can discount that row. The instability is "
             "**visible rather than silently corrected**. **No threshold was "
             "tuned anywhere in this report.**")
    L.append(">")
    L.append("> **Denominator note:** the control reads **8/16**, not 8/17 "
             "\u2014 2026-09-15 yields no leave-one-out row and was **excluded "
             "rather than defaulted**. A missing baseline is not a zero.")
    L.append("")
    L.append("> `resistance_zone_detected` is **deliberately not published** "
             "(decided 2026-10-02). It is broader than `resist hits` because it "
             "counts momentum bars too, and the section has no cross-day "
             "denominator for that wider definition.")
    L.append("")
    L.append("> **The evidence behind those three decisions** \u2014 every "
             "session the two baselines disagree on, scored on actual price "
             "rejection \u2014 is in the **Appendix** at the end of this "
             "report. Without it \"the control is worse\" would be an "
             "assertion rather than a measurement.")
    L.append("")


def appendix(L, s, sp, ex):
    """The baseline-control evidence, out of the reader's way.

    Every flip between the trailing baseline and the cross-day control, scored
    on the ACTUAL price rejection in the tag window (window high given back to
    close). Without this table the G3 conclusions are assertions.
    """
    L.append("## Appendix \u00b7 Baseline control \u2014 every session that "
             "flipped")
    L.append("")
    L.append("Swapping the trailing 07:11\u201307:16 baseline for a cross-day "
             "hour-slot baseline flips 7 of 17 sessions. A more stable yardstick "
             "looks strictly better on paper. Scored on **actual price "
             "rejection** it is not: the control **recovers 2 real rejections "
             "and deletes 3**, including an 81-tick one.")
    L.append("")
    L.append(tbl(["baseline", "tagged sessions", "spread of the baseline"],
                 [["trailing 07:11\u201307:16 (**kept**)", "**11/17**",
                   "129 \u2013 2,708 = **21\u00d7**"],
                  ["cross-day hour-slot (rejected)", "8/16",
                   "851 \u2013 2,239 = **2.6\u00d7**"]],
                 ["---", ":---:", "---:"]))
    L.append("")
    L.append("| session | flip | rejected | was the trailing read right? |")
    L.append("|---|---|---:|---|")
    for date, flip, rej, verdict in [
        ("2026-07-30", "on", "48.0t", "no \u2014 real rejection, missed"),
        ("2026-08-19", "on", "21.0t", "no \u2014 real rejection, missed"),
        ("2026-09-02", "**off**", "**81.0t**",
         "**yes \u2014 control deleted a real rejection**"),
        ("2026-08-04", "**off**", "**50.0t**",
         "**yes \u2014 control deleted a real rejection**"),
        ("2026-08-17", "off", "14.0t", "plausible cleanup"),
        ("2026-08-12", "off", "6.0t", "plausible cleanup"),
        ("2026-08-14", "off", "14.0t", "plausible cleanup"),
    ]:
        L.append(f"| {date} | {flip} | {rej} | {verdict} |")
    L.append("")
    L.append("> `flip` = the control's verdict differed from the trailing "
             "read. `rejected` = ticks the tag window's high gave back to its "
             "close; **20t or more is treated as a real rejection**, which is "
             "why 81.0t and 50.0t are the two rows that decide the argument.")
    L.append("")
    L.append("> **Why this is an appendix and not a section:** it is detector "
             "maintenance, not a statement about the market. It belongs next to "
             "the decision it justifies, but it must not sit between the reader "
             "and the conclusion.")
    L.append("")
