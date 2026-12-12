"""H - what happens AFTER the tool stops looking.

The pre-London tool's window ends at 07:50. A peak printed at 07:40 has ten
minutes to produce a qualifying sell, so it is scored "no sell bar" - which
reads like the market refused to move. It often did not.
"""
from .common import tbl
from shared.measurements import summary_stats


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
    L.append("")

    # H3 is folded in here (2026-11-19): two counts that were their own section
    # are now one paragraph, because H2's table already carries the numbers.
    L.append(f"**A movement takes a median of {lm['median']} minutes** to "
             f"resolve, and **{ex['resolved_after_tool_window']} of {tot}** "
             f"resolve **after 07:50** \u2014 after the tool has stopped "
             f"looking. The scan simply ends before most of these moves do.")
    L.append("")
    L.append(f"**{ex['extra_long_count']}/{tot} took more than 10 minutes to "
             f"resolve at all.** These two counts are not the same thing: a "
             f"*late resolution* means the market was still deciding after "
             f"07:50, while an *extra-long movement* means it was slow to commit "
             f"**regardless of when** it started. Slow to be noticed is not slow "
             f"to move.")
    L.append("")

    L.append("### H3 \u00b7 Per phase \u2014 how each phase resolves")
    L.append("")
    L.append("Every figure is a distribution over that phase's own sessions. "
             "The per-day rows are in "
             "`findings/event_extension_0830.json` (`per_session`).")
    L.append("")

    byphase = {}
    for r in ex["per_session"]:
        byphase.setdefault(r.get("phase"), []).append(r)

    hrows = []
    for ph in ["NEUTRAL", "BUILDUP", "RESISTANCE_TAG", "COORDINATED_SELL"]:
        grp = byphase.get(ph)
        if not grp:
            continue
        # only sessions with a measurable movement contribute to length/travel
        moved = [r for r in grp if r.get("length_min") is not None]
        ln = summary_stats([r.get("length_min") for r in moved])
        tv = summary_stats([r.get("travel_ticks") for r in moved])
        late = sum(1 for r in moved if r.get("resolved_after_tool_window"))
        up = sum(1 for r in moved if r.get("direction") == "UP")
        hrows.append([f"`{ph}`", f"{len(grp)}/{tot}",
                      f"{len(moved)}",
                      f"{ln['mean']:.0f}" if ln["count"] else "\u2014",
                      f"{tv['mean']:.0f}" if tv["count"] else "\u2014",
                      f"{late}/{len(moved)}" if moved else "\u2014",
                      f"{up}/{len(moved)}" if moved else "\u2014"])
    L.append(tbl(["phase", "sessions", "moved", "length avg (min)",
                  "travel avg (t)", "late", "UP"], hrows,
                 ["---", "---:", "---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    L.append("> `moved` of `sessions` produced a movement.")
    L.append("")
