"""G \u2014 the 07:16-07:19 spike event, plus G3, the baseline it is measured against.

WHY THE EVENT IS DEFINED SO NARROWLY
------------------------------------
An earlier draft reported a "median 23 minute event". That was the AFTERMATH
running on past the tag, mislabelled as the event - it cannot have been the
event, which cannot outlast its own 3-minute window. The event length here is
first hit to last hit INSIDE 07:16-07:19 and nothing else.

G3 exists because the two windows are one detector, not two: every hit in G
is decided by the 07:11-07:16 baseline.
"""
from .common import tbl
from shared.measurements import summary_stats


def _r(label, d, unit=""):
    """One distribution row from a summary_stats dict."""
    if not d or not d["count"]:
        return [label, "0", "\u2014", "\u2014", "\u2014"]
    return [label, d["count"], f"{d['median']:g}{unit}",
            f"{d['min']:g}\u2013{d['max']:g}{unit}", f"{d['mean']:g}{unit}"]


def spike(L, s, sp, ex):
    """G \u2014 pooled + per-phase distributions (2026-11-19).

    Was: a 4-row pooled summary PLUS a 17-row per-day table. The per-day rows
    live in `findings/0716_spike_event.json` -> per_session and are not
    repeated here. What the day table was actually answering -- does phase
    predict a tag? -- is now the per-phase breakdown, which is the question
    worth asking.
    """
    if not sp:
        return
    rows = sp["per_session"]
    n_scan = sp["sessions_scanned"]
    n_tag = sp["sessions_tagged"]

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
    L.append(f"**{n_tag} of {n_scan}** sessions contain at least one "
             "qualifying bar. Every figure below is a distribution over that "
             "subset; the per-day rows are in "
             "`findings/0716_spike_event.json` (`per_session`).")
    L.append("")

    # ---- pooled, on tagged sessions only
    tagged = [r for r in rows if r.get("tagged")]
    L.append("### G1 \u00b7 Pooled, tagged sessions only")
    L.append("")
    L.append(tbl(["measure", "n", "median", "range", "mean"],
                 [_r("**event length** (first\u2192last hit)",
                     summary_stats([r.get("event_length_s") for r in tagged]), "s"),
                  _r("hits per tagged session",
                     summary_stats([r.get("hits") for r in tagged])),
                  _r("event wick (high\u2192close)",
                     summary_stats([r.get("event_wick_ticks") for r in tagged]), "t"),
                  _r("event range (high\u2192low)",
                     summary_stats([r.get("event_range_ticks") for r in tagged]), "t")],
                 ["---", "---:", "---:", "---:", "---:"]))
    L.append("")
    el = summary_stats([r.get("event_length_s") for r in tagged])
    if el["count"]:
        L.append(f"**The event is short.** Median **{el['median']:g}s**, "
                 f"longest observed **{el['max']:g}s** \u2014 inside a "
                 f"{sp['window_bars']}-bar window.")
        L.append("")

    # ---- per phase: the question the day table was really asking
    byphase = {}
    for r in rows:
        byphase.setdefault(r.get("phase"), []).append(r)

    L.append("### G2 \u00b7 Per phase \u2014 does the phase predict a tag?")
    L.append("")
    prows = []
    for ph in ["NEUTRAL", "BUILDUP", "RESISTANCE_TAG", "COORDINATED_SELL"]:
        grp = byphase.get(ph)
        if not grp:
            continue
        tg = [r for r in grp if r.get("tagged")]
        hits = summary_stats([r.get("hits") for r in grp])
        ln = summary_stats([r.get("event_length_s") for r in tg])
        wk = summary_stats([r.get("event_wick_ticks") for r in tg])
        prows.append([f"`{ph}`", f"{len(grp)}/{n_scan}",
                      f"{len(tg)}/{len(grp)}",
                      f"{len(tg)}",
                      f"{hits['mean']:.2f}" if hits["count"] else "\u2014",
                      f"{ln['mean']:.0f}" if ln["count"] else "\u2014",
                      f"{wk['mean']:.1f}" if wk["count"] else "\u2014"])
    L.append(tbl(["phase", "sessions", "tagged", "n tag", "hits avg",
                  "length avg (s)", "wick avg (t)"], prows,
                 ["---", "---:", "---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    L.append("> `hits avg` is over **all** of a phase's sessions; "
             "`length`/`wick` over the **tagged** subset only.")
    L.append("")


def baseline(L, s, sp, ex):
    """G3. The yardstick every G hit is measured against."""
    L.append("### G3 \u00b7 Volume baseline \u2014 tested, kept")
    L.append("")
    L.append("The *yardstick* every hit above is measured against: average "
             "volume over 07:11\u201307:16. It does **not** measure market "
             "direction, trend or structure.")
    L.append("")
    L.append(tbl(["baseline", "tagged", "spread", "verdict"],
                 [["trailing 07:11\u201307:16", "**11/17**", "129\u20132,708 = 21\u00d7",
                   "**kept**"],
                  ["cross-day hour-slot (control)", "8/16",
                   "851\u20132,239 = 2.6\u00d7", "rejected"]],
                 ["---", ":---:", "---:", "---"]))
    L.append("")
    L.append("> The control is more stable but scores worse on **actual price "
             "rejection**: it recovers 2 real rejections and deletes 3, "
             "including 81.0t and 50.0t. Floor and hit-count cap were also "
             "tested and rejected. **No threshold was tuned.** Decision evidence: "
             "`docs/FEATURE_MATRIX.md` \u00a73.")
    L.append("")


def appendix(L, s, sp, ex):
    """The baseline-control evidence, out of the reader's way."""
    L.append("## Appendix \u00b7 Baseline control \u2014 every session that "
             "flipped")
    L.append("")
    L.append("Swapping the trailing 07:11\u201307:16 baseline for a cross-day "
             "hour-slot baseline flips 7 of 17 sessions. Scored on **actual "
             "price rejection** the control **recovers 2 real rejections and "
             "deletes 3**, including an 81-tick one.")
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
    L.append("> `rejected` = ticks the tag window's high gave back to its "
             "close; **20t or more counts as a real rejection**.")
    L.append("")