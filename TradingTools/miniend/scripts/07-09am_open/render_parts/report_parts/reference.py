"""Reference sections: tool scope, pre-London distributions, stall, limits,
metric glossary and the label tutorial.

The tutorial is emitted LAST on purpose: a reader only needs the phase/conf
decoder after they have met the labels in a table.
"""
from .common import (agg_field, d_row, tbl, stall, STAGE_READING)


def tool(L, s, sp, ex):
    pl = s["tools"]["pre_london"]
    L.append("## Tool \u00b7 what this measures")
    L.append("")
    L.append(tbl(["tool", "window", "what it measures"],
                 [[f"`{pl['script']}`", pl["window"], pl["measures"]]]))
    L.append("")
    L.append("---")
    L.append("")


def prelondon(L, s, sp, ex):
    pl = s["tools"]["pre_london"]
    rows = pl.get("per_session") or {}
    n = s["population"]["sessions"]
    L.append("## Pre-London scanner \u2014 06:45\u201307:50 UTC")
    L.append("")
    L.append("### Phase distribution")
    L.append("")
    # the bare `n` column was dropped 2026-10-02: `| of 17 |` already carries
    # it, and two adjacent count columns read as two different denominators.
    L.append(tbl(["phase", f"of {n}", "rate"],
                 [[f"`{k}`", f"{v['n']}/{v['of']}", f"{v['pct']}%"]
                  for k, v in pl["phases"].items()],
                 ["---", ":---:", "---:"]))
    L.append("")
    L.append("### Confidence distribution")
    L.append("")
    tot = sum(pl["confidence"].values())
    # WATCH prints as `chopped` here too, matching the per-session rows: the
    # raw value stays the lookup key, only the printed label changes.
    L.append(tbl(["confidence", f"of {tot}", "rate"],
                 [["chopped" if k == "WATCH" else k, f"{v}/{tot}",
                   f"{v / tot * 100:.1f}%"]
                  for k, v in pl["confidence"].items()],
                 ["---", ":---:", "---:"]))
    L.append("")
    L.append("### Measurements")
    L.append("")
    L.append(tbl(["measure (n)", "min", "median", "mean", "max"],
                 [d_row("buildup (ticks)", pl["buildup_ticks"], n_in_label=True),
                  d_row("sell as % of buildup", pl["sell_pct_of_buildup"],
                        n_in_label=True),
                  d_row("buildup avg vol", agg_field(rows, "buildup_avgvol", True),
                        "", True),
                  d_row("buildup avg range (ticks)",
                        agg_field(rows, "buildup_avgrange", True), "", True),
                  d_row("peak body %", agg_field(rows, "peak_body_pct"), "", True)],
                 ["---", "---:", "---:", "---:", "---:"]))
    L.append("")
    sup = pl["sell_pct_of_buildup"].get("suppressed_below_noise", 0)
    if sup:
        L.append(f"> `sell as % of buildup` is measured on only "
                 f"**{pl['sell_pct_of_buildup']['n']} of {n}** sessions. The "
                 f"other **{sup}** emitted `null` because the buildup was under "
                 f"14 ticks \u2014 dividing a reversal by a near-zero buildup "
                 f"is meaningless, so the tool suppresses it. That is a "
                 f"deliberate guard, not missing data, and the suppressed "
                 f"sessions are excluded from the median rather than counted as "
                 f"zero.")
        L.append("")


def post_peak_stall(L, s, sp, ex):
    pl_rows = (s["tools"]["pre_london"].get("per_session") or {})
    st = stall(pl_rows)
    L.append("### Post-peak stall \u2014 peak to sell bar")
    L.append("")
    if not st["qual"]:
        L.append("_no qualifying peak/sell pairs in this snapshot_")
        L.append("")
        return
    q = st["qual"]
    L.append(tbl(["measure", "n", "min", "median", "mean", "max"],
                 [["peak \u2192 sell bar (min)", len(q), min(q),
                   f"{_med(q):g}", f"{sum(q) / len(q):.1f}", max(q)]],
                 ["---", "---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    L.append(f"- Distribution: {sorted(q)}")
    L.append(f"- **{len(st['lags'])}/{st['n_all']}** sessions produced both "
             f"timestamps; **{st['no_sell']}/{st['n_all']}** produced no sell "
             f"bar.")
    L.append("")
    L.append("> **Retrospective exposure only.** The sell bar is the "
             "*confirmation* that the peak was the peak, so this lag is "
             "unknowable live. It sizes how long a detected peak sat before "
             "resolving \u2014 it is **not** an entry or exit trigger, and it "
             "has no null model.")
    L.append("")


def _med(v):
    s = sorted(v)
    m = len(s) // 2
    return (s[m - 1] + s[m]) / 2 if len(s) % 2 == 0 else s[m]


def peaks(L, s, sp, ex):
    pl = s["tools"]["pre_london"]
    L.append("### Peak-time distribution (5-minute buckets)")
    L.append("")
    L.append(tbl(["bucket", "sessions"],
                 [[k, v] for k, v in pl["peak_utc_distribution"].items()]))
    L.append("")
    L.append("> Peak time is **spread across the whole 06:45\u201307:50 "
             "window** with no dominant bucket \u2014 the largest is 2 "
             "sessions. A peak is not an event: every session has a highest "
             "point inside 65 minutes. Read the phase distribution, not the "
             "peak count.")
    L.append("")


def limits(L, s, sp, ex):
    n = s["population"]["sessions"]
    L.append("## Interpretation limits")
    L.append("")
    L.append("- Every rate above carries its denominator, and each tool has its "
             "own: the pre-London window is 06:45\u201307:50. **They are not "
             "interchangeable.**")
    L.append("- `null` fields are deliberate tool guards, not gaps. They are "
             "excluded from denominators rather than counted as zero.")
    L.append(f"- n={n} is below the project's 30-session threshold for "
             "recurrence claims. These are descriptive distributions.")
    L.append("- Phase and confidence are the pre-London tool's own calibrated "
             "outputs. They are not a forecast and have not been scored against "
             "outcomes in this report.")
    L.append("- Coverage is constant at `COMPLETE` for every session (1-min and "
             "15-sec bars present, no gaps or duplicates). The guard still "
             "exists in code \u2014 a non-`COMPLETE` session is excluded rather "
             "than graded.")
    L.append("- **Nothing here is a predictive claim.**")
    L.append("")


def metrics(L, s, sp, ex):
    L.append("## What each metric means")
    L.append("")
    L.append(tbl(["metric", "meaning", "unit"],
                 [["`buildup_ticks`",
                   "How far price ran before the peak. 0 = no directional run",
                   "ticks"],
                  ["`buildup_duration_min`", "How many minutes that run took",
                   "min"],
                  ["`buildup_avgvol` / `buildup_avgrange`",
                   "Typical volume and bar-range during the run", "\u2014"],
                  ["`peak_utc`", "When the highest point printed", "UTC"],
                  ["`peak_body_pct`",
                   "How solid the peak bar was \u2014 a small body = rejection",
                   "%"],
                  ["`peak_vol_ratio`",
                   "Peak volume \u00f7 the buildup's own average. **Below 1.0 = "
                   "the peak printed on sub-baseline volume**", "\u00d7"],
                  ["`resistance_base_vol`",
                   "Average volume over 07:11\u201307:16 \u2014 the yardstick "
                   "every `vol \u00d7` in section G is measured against",
                   "contracts"],
                  ["`loudest_bar_utc` / `loudest_bar_vol_ratio`",
                   "Highest-volume 15-sec bar in the tag window. **Volume "
                   "argmax only** \u2014 not a resistance candidate, not a peak",
                   "UTC / \u00d7"],
                  ["`sell_range_ticks`", "Size of the drop bar", "ticks"],
                  ["`sell_vol_ratio`",
                   "That drop's volume \u00f7 buildup average", "\u00d7"],
                  ["`sell_pct_of_buildup`",
                   "How big the drop was relative to the run up. The headline "
                   "number", "%"],
                  ["`resistance_detected`",
                   "Did the 07:16\u201307:19 tag fire", "bool"],
                  ["`event_ended`", "Did the drop complete its scan", "bool"],
                  ["`total_drop_ticks`",
                   "The scan's net result \u2014 0.0 means the move gave itself "
                   "entirely back", "ticks"],
                  ["`coverage_status`", "COMPLETE = all bars present", "\u2014"]],
                 ["---", "---", ":---:"]))
    L.append("")
    L.append("> **`resistance_zone_detected` is deliberately NOT published** "
             "(decided 2026-10-02). It is broader than `resist hits` because it "
             "counts momentum bars as well as rejections, and the section has no "
             "cross-day denominator for that wider definition. Publishing it "
             "would put two different tag definitions in one table.")
    L.append("")


def tutorial(L, s, sp, ex):
    L.append("## How to read `phase` and `conf`")
    L.append("")
    L.append("Both are assigned by one decision tree over two booleans. They "
             "describe **how far the detector got inside the 06:45\u201307:50 "
             "window** \u2014 they are not a forecast and not a score.")
    L.append("")
    L.append(tbl(["`phase`", "`conf`", "gate that produced it", "stage reached"],
                 [["`NEUTRAL`", "`NONE`", "buildup < 40 ticks",
                   "1 \u2014 nothing qualified"],
                  ["`BUILDUP`", "`chopped`",
                   "buildup \u2265 40t, no resistance tag, **no sell bar**",
                   "2 \u2014 ran up, unresolved"],
                  ["`RESISTANCE_TAG`", "`chopped`",
                   "buildup \u2265 40t, tag fired, **no sell bar**",
                   "3 \u2014 tagged, unresolved"],
                  ["`COORDINATED_SELL`", "`PARTIAL`",
                   "sell bar \u2265 1.5\u00d7 buildup range **and** \u2265 "
                   "1.5\u00d7 buildup volume, **no** resistance tag",
                   "4 \u2014 sold, untagged"],
                  ["`COORDINATED_SELL`", "`HIGH`",
                   "same sell gate **and** resistance tag fired",
                   "5 \u2014 sold, tagged"]],
                 ["---", "---", "---", "---"]))
    L.append("")
    L.append("**`chopped` replaces `WATCH`.** The tool can only grade a session "
             "once the window closes, so `WATCH` meant \"the run qualified and "
             "the story never resolved inside 06:45\u201307:50\". *Chopped* "
             "says the same thing without pretending to be a confidence level: "
             "a cut-off event, not a weak one. Its practical reading is **do not "
             "commit until the market names a winner**.")
    L.append("")
    L.append("**`HIGH` vs `PARTIAL` is not a strength score.** Both are "
             "`COORDINATED_SELL`; `HIGH` merely adds that the "
             "07:16\u201307:19 tag also fired. It does not mean the move was "
             "bigger, longer, or more correct.")
    L.append("")
    L.append("#### \u26a0\ufe0f `BUILDUP` is a fallthrough, not a stage")
    L.append("")
    L.append("`BUILDUP` does **not** mean \"no consumption\", and it does "
             "**not** mean \"building again after the event ended\". It means "
             "exactly one thing: a \u226540-tick run qualified, and **neither** "
             "the resistance tag **nor** the sell bar fired. The tool fell "
             "through to its last branch.")
    L.append("")
    L.append("> **The tool is structurally one-directional.** It takes the "
             "window's maximum high as the peak, then scans for progressively "
             "**lower** lows below it. There is no mirror path for an up-move, "
             "so `sell` is a placeholder for \"the post-peak move\", not a "
             "claim about direction \u2014 and an up-move can be reported as "
             "\"no sell bar\". Section H measures the up case separately.")
    L.append("")
