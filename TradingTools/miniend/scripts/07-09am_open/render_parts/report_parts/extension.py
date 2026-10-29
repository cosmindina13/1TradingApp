"""H - what happens AFTER the tool stops looking.

The pre-London tool's window ends at 07:50. A peak printed at 07:40 has ten
minutes to produce a qualifying sell, so it is scored "no sell bar" - which
reads like the market refused to move. It often did not.
"""
from .common import tbl


def extension(L, s, sp, ex):
    if not ex:
        return
    L.append("## H \u00b7 Average time for unresolved movements")
    L.append("")
    L.append(f"The tool measures **{ex['tool_window_utc']}** and stops. This "
             f"section extends the same scan to "
             f"**{ex['extension_window_utc']}** to find out what the unresolved "
             "sessions actually did. The tool's own verdicts are carried "
             "through untouched \u2014 this is a continuation, not a "
             "correction.")
    L.append("")
    L.append("> " + ex["directional_honesty"])
    L.append("")
    sc, tot = ex["state_counts"], ex["sessions"]
    L.append("### H1 \u00b7 What happened to every session")
    L.append("")
    L.append(tbl(["outcome", "sessions", f"of {tot}", "meaning"],
                 [[f"**`{k}`**", sc.get(k, 0), f"{sc.get(k, 0)}/{tot}",
                   {"RESOLVED_DOWN": "moved down from the peak and held",
                    "RESOLVED_UP": "moved up from the peak and held "
                                   "\u2014 **invisible to the tool**",
                    "CHOPPED": "went back and forth, ended near the peak",
                    "NO_PEAK": "buildup under 40 ticks; nothing to extend",
                    "UNRESOLVED": "still travelling at 08:30"}.get(k, "")]
                  for k in ["RESOLVED_DOWN", "RESOLVED_UP", "CHOPPED",
                            "NO_PEAK", "UNRESOLVED"] if sc.get(k)],
                 ["---", "---:", "---:", "---"]))
    L.append("")
    L.append(f"The tool resolves a movement inside its own window on "
             f"**{ex['resolved_in_tool_window']}/{tot}**. The other "
             f"**{ex['unresolved_in_tool_window']}** are labelled \"no sell "
             f"bar\" \u2014 which reads like the market refused to move. It "
             f"often did not.")
    L.append("")
    L.append("### H2 \u00b7 How long until it resolves")
    L.append("")
    sm, em = ex["start_of_move_clock"], ex["end_of_move_clock"]
    lm, tv = ex["length_min"], ex["travel_ticks"]
    L.append(tbl(["measure", "n", "earliest", "median", "latest", "mean"],
                 [["**start of movement**", sm["n"], sm["earliest"],
                   sm["median"], sm["latest"], "\u2014"],
                  ["**end of movement**", em["n"], em["earliest"],
                   em["median"], em["latest"], "\u2014"],
                  ["**length** (min)", lm["n"], lm["min"], lm["median"],
                   lm["max"], lm["mean"]],
                  ["travel (ticks)", tv["n"], tv["min"], tv["median"],
                   tv["max"], tv["mean"]]],
                 ["---", "---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    L.append(f"**A movement takes a median of {lm['median']} minutes** to "
             f"resolve, and **{ex['resolved_after_tool_window']} of {tot}** "
             f"resolve **after 07:50** \u2014 after the tool has stopped "
             f"looking. The scan simply ends before most of these moves do.")
    L.append("")
    L.append("### H3 \u00b7 Late resolutions and extra-long movements")
    L.append("")
    L.append(tbl(["category", "sessions", f"of {tot}", "what it means"],
                 [["resolved **after** 07:50",
                   ex["resolved_after_tool_window"],
                   f"{ex['resolved_after_tool_window']}/{tot}",
                   "the outcome existed but the tool was no longer watching"],
                  ["**extra long** (>10 min to resolve)",
                   ex["extra_long_count"], f"{ex['extra_long_count']}/{tot}",
                   "slow build, not an impulsive spike"]],
                 ["---", "---:", "---:", "---"]))
    L.append("")
    L.append("> **These two are not the same thing.** A *late resolution* means "
             "the market was still deciding after 07:50. An *extra-long "
             "movement* means it took long to resolve **regardless of when** it "
             "started \u2014 slow to commit, not merely slow to be noticed.")
    L.append("")
    L.append("### H4 \u00b7 Per session")
    L.append("")
    L.append(tbl(["date", "phase", "peak", "tool said", "start", "end",
                  "length", "travel", "direction", "outcome", "late"],
                 [[r["date"], f"`{r.get('phase')}`",
                   r.get("peak_utc") or "\u2014",
                   "resolved" if r["resolved_in_tool_window"] else "no sell bar",
                   r.get("start_of_move") or "\u2014",
                   r.get("end_of_move") or "\u2014",
                   f"{r['length_min']}m" if r.get("length_min") is not None else "\u2014",
                   f"{r['travel_ticks']}t" if r.get("travel_ticks") is not None else "\u2014",
                   r.get("direction") or "\u2014",
                   f"`{r['state']}`",
                   "yes" if r.get("resolved_after_tool_window") else "\u2014"]
                  for r in ex["per_session"]],
                 ["---"] + ["---:"] * 10))
    L.append("")
    L.append("> `\u2014` in the timing columns means the session had **no peak "
             "to extend from** (08-06 and 09-02, both `NEUTRAL` with a 0-tick "
             "buildup). A measured absence, not a gap.")
    L.append("")
    L.append("> **Definitions, stated once.** `start of movement` = first 1-min "
             "bar closing \u22651 tick from the peak bar's close. `end of "
             "movement` = the extreme reached in that direction. A movement "
             "*resolves* only if that extreme is still the extreme **3 minutes "
             "later**; otherwise it is `CHOPPED`. That 3-minute hold mirrors the "
             "tool's own stall logic rather than inventing a new rule.")
    L.append("")
