"""Render findings/07-09am_tools_study.json into the two section reports.

PART 1  the three per-session tools, aggregated across every valid session
PART 2  the cross-day volume scanner

Separate because they answer different questions and have different
denominators, which is the same split 09-10am uses.
"""
from __future__ import annotations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAP = HERE / "findings" / "07-09am_tools_study.json"
#: Named after the TOOL each one reports, not "part1"/"part2".
#: "part1" said nothing: opening it and reading two lines was the only way to
#: learn whether it held the per-session event table or the cross-day volume
#: work. The filename now answers that before the file is opened.
#:
#: The old names are retired, not deleted -- see LEGACY_NAMES below, which the
#: runner still knows about so a stale file cannot linger beside the new one.
OUT1 = HERE / "reports" / "07-09am_tool_event_french_market_v4__per_session.md"
OUT2 = HERE / "reports" / "07-09am_tool_volume_filter_scanner__cross_day_volume.md"

#: superseded filenames, removed on the next successful render
LEGACY_NAMES = ["07-09am_tools_part1.md", "07-09am_tools_part2.md"]

#: same stamp the section used for its 2026-09-30 retirement
RETIRED_STAMP = "20260930_035333"


def tbl(head, rows, align=None):
    a = align or ["---"] * len(head)
    o = ["| " + " | ".join(head) + " |", "|" + "|".join(a) + "|"]
    for r in rows:
        o.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(o)


def d_row(label, d, unit=""):
    if not d or not d.get("n"):
        return [label, "n=0", "-", "-", "-", "-"]
    return [label, d["n"], f"{d['min']}{unit}", f"{d['median']}{unit}",
            f"{d['mean']}{unit}", f"{d['max']}{unit}"]


def build_part1(s):
    t = s["tools"]; pl = t["pre_london"]
    n = s["population"]["sessions"]
    L = []
    L.append("# 07–09am All-Available-Days — Per-Session Tools")
    L.append("")
    L.append(f"- Scope: **{n}** available NQ session dates "
             f"({s['population']['dates'][0]} → {s['population']['dates'][-1]})")
    L.append("- Time basis: UTC. Prices in points, thresholds in ticks.")
    L.append("- Source: `findings/07-09am_tools_study.json`, produced by "
             "`study_tools.py` calling each tool through its own CLI.")
    L.append("- Status: descriptive evidence, not predictive.")
    L.append("")
    L.append("## What each tool measures")
    L.append("")
    L.append(tbl(["tool", "window", "what it measures"],
                 [[f"`{pl['script']}`", pl["window"], pl["measures"]]]))
    L.append("")
    L.append("> **Retired 2026-09-30.** `early_london_measurement.py`, "
             "`early_london_adapter.py`, `event_measurer.py` and "
             "`volume_filter_scanner.py` were removed from this section. The "
             "first two were redundant with the 30-minute feature table, which "
             "already covers 06:00-13:00 across all 17 sessions with the same "
             "net/range/path/efficiency/volume fields; `event_measurer.py` was "
             "byte-identical to `event_french_market_v4.py`; the volume "
             "scanner's cross-day results are frozen in "
             "`findings/07-09am_volume_scanner.json` and still render in the "
             "main report as section 3b.")
    L.append("")
    L.append("---")
    L.append("")

    # ---- pre-London ----
    L.append("## Pre-London scanner — 06:45–07:50 UTC")
    L.append("")
    L.append(f"Sessions run: **{pl['sessions_ok']}/{n}**"
             + (f" · failed: {pl['failed_dates']}" if pl["failed_dates"] else ""))
    L.append("")
    L.append("### Phase distribution")
    L.append("")
    rows = [[f"`{k}`", v["n"], f"{v['n']}/{v['of']}", f"{v['pct']}%"]
            for k, v in pl["phases"].items()]
    L.append(tbl(["phase", "n", f"of {n}", "rate"], rows,
                 ["---", "---:", ":---:", "---:"]))
    L.append("")
    L.append("### Confidence distribution")
    L.append("")
    tot = sum(pl["confidence"].values())
    L.append(tbl(["confidence", "sessions", f"of {tot}", "rate"],
                 [[k, v, tot, f"{v/tot*100:.1f}%"]
                  for k, v in pl["confidence"].items()],
                 ["---", "---:", "---:", "---:"]))
    L.append("")
    L.append("### Measurements")
    L.append("")
    L.append(tbl(["measure", "n", "min", "median", "mean", "max"],
                 [d_row("buildup (ticks)", pl["buildup_ticks"]),
                  d_row("sell as % of buildup", pl["sell_pct_of_buildup"])],
                 ["---", "---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    sup = pl["sell_pct_of_buildup"].get("suppressed_below_noise", 0)
    if sup:
        L.append(f"> `sell as % of buildup` is measured on only "
                 f"**{pl['sell_pct_of_buildup']['n']} of {n}** sessions. The "
                 f"other **{sup}** emitted `null` because the buildup was under "
                 f"14 ticks — dividing a reversal by a near-zero buildup is "
                 f"meaningless, so the tool suppresses it. That is a "
                 f"deliberate guard, not missing data, and the suppressed "
                 f"sessions are excluded from the median rather than counted "
                 f"as zero.")
        L.append("")
    L.append("### Resistance tag — 07:16–07:19 (15-second bars)")
    L.append("")
    L.append(f"- Sessions where resistance **detected**: "
             f"**{pl['resistance_detected_sessions']}/{n}** "
             f"({pl['resistance_detected_sessions']/n*100:.1f}%)")
    L.append(f"- Total rejection hits across all sessions: "
             f"**{pl['resistance_hits_total']}**")
    L.append("")
    L.append("### Peak-time distribution (5-minute buckets)")
    L.append("")
    L.append(tbl(["bucket", "sessions"],
                 [[k, v] for k, v in pl["peak_utc_distribution"].items()]))
    L.append("")
    L.append("> Peak time is **spread across the whole 06:45–07:50 window** "
             "with no dominant bucket — the largest is 2 sessions. A peak is "
             "also not an event: every session has a highest point inside "
             "65 minutes. Read the phase distribution, not the peak count.")
    L.append("")
    L.append("---")
    L.append("")

    # ---- early London ----
    L.append("## Interpretation limits")
    L.append("")
    L.append("- Every rate above carries its denominator, and each tool has its "
             "own: the pre-London window is 06:45–07:50, the early-London core "
             "is 08:00–09:00. **They are not interchangeable.**")
    L.append("- `null` fields are deliberate tool guards, not gaps. They are "
             "excluded from denominators rather than counted as zero.")
    L.append("- n=17 is below the project's 30-session threshold for recurrence "
             "claims. These are descriptive distributions.")
    L.append("- Phase and confidence are the pre-London tool's own calibrated "
             "outputs. They are not a forecast and have not been scored against "
             "outcomes in this report.")
    L.append("- **Nothing here is a predictive claim.**")
    L.append("")
    L.append("*Generated by `render_tools_report.py` from "
             "`findings/07-09am_tools_study.json`.*")
    return "\n".join(L)


def build_part2(s):
    vs = s["tools"]["volume_scanner"]
    n = s["population"]["sessions"]
    L = []
    L.append("# 07–09am All-Available-Days — Cross-Day Volume")
    L.append("")
    L.append(f"- Scope: **{n}** available NQ session dates")
    L.append(f"- Tool: `{vs['script']}`")
    L.append(f"- Target window: **{vs['window']}**")
    L.append("- Time basis: UTC. Resolution: 1 minute.")
    L.append("- Status: descriptive evidence, not predictive.")
    L.append("")
    samp = vs.get("sample") or {}
    th = vs.get("thresholds") or {}
    L.append("## Method and denominators")
    L.append("")
    L.append(tbl(["setting", "value"],
                 [["valid sessions", samp.get("valid_sessions")],
                  ["incomplete sessions", samp.get("incomplete_sessions")],
                  ["local trailing baseline", f"{th.get('local_trailing_minutes')} min"],
                  ["local spike ratio", f"{th.get('local_spike_ratio')}×"],
                  ["baseline spike ratio", f"{th.get('baseline_spike_ratio')}×"],
                  ["minimum recurrence", f"{th.get('minimum_recurrence_sessions')} distinct sessions"]],
                 ["---", "---:"]))
    L.append("")
    L.append("A minute qualifies only if volume clears **both** a trailing "
             "local baseline and the prior-hour baseline, and only if it "
             "repeats on at least "
             f"{th.get('minimum_recurrence_sessions')} distinct sessions. Both "
             "ratios are reported side by side because they answer different "
             "questions — *big right now* versus *big for the time of day*.")
    L.append("")
    L.append("## Recurring spike areas")
    L.append("")
    rows = []
    for a in (vs.get("spike_areas") or []):
        rows.append([f"{a['start']}–{a['end']}", a["minutes"],
                     f"{a['qualifying_sessions']}/{n}",
                     f"{a['observed_recurrence_rate_pct']:.0f}%",
                     f"{a['average_local_ratio']:.2f}×",
                     f"{a['average_baseline_ratio']:.2f}×",
                     f"{a['max_baseline_ratio']:.2f}×"])
    L.append(tbl(["UTC range", "min", "sessions", "rate",
                  "avg local", "avg baseline", "max baseline"],
                 rows, ["---", "---:", ":---:", "---:", "---:", "---:", "---:"]))
    L.append("")
    L.append("---")
    L.append("")
    L.append("## How to read this")
    L.append("")
    L.append("- **A recurring window is a candidate, not an event.** The session "
             "count is what justifies chart review; the rates are observed "
             "across this sample only and are not probabilities.")
    L.append("- **Round hours are suspect.** A perfect rate at 07:00, 08:00 or "
             "09:00 usually means the baseline straddles a data boundary, not "
             "that the market acts. The trailing local ratio and the "
             "prior-hour baseline ratio are printed side by side precisely so "
             "this can be checked rather than assumed.")
    L.append("- **n=17.** Below the project's 30-session recurrence threshold. "
             "Descriptive only.")
    L.append("- This tool was written to run cross-day and **had not been run "
             "for 07–09am before this report**. Its output is independent of "
             "the spike-recurrence engine used in the main 07–09am report, so "
             "agreement between the two is genuine corroboration and "
             "disagreement is a real finding.")
    L.append("")
    L.append("*Generated by `render_tools_report.py` from "
             "`findings/07-09am_tools_study.json`.*")
    return "\n".join(L)


def main():
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    OUT1.parent.mkdir(parents=True, exist_ok=True)
    OUT1.write_text(build_part1(snap), encoding="utf-8")
    OUT2.write_text(build_part2(snap), encoding="utf-8")
    print(f"wrote {OUT1.name}")
    print(f"wrote {OUT2.name}")

    # Retire the vague names. Superseded, not deleted: the content is byte-
    # for-byte what the new files now hold, so keeping both would mean two
    # files claiming to be the truth.
    for legacy in LEGACY_NAMES:
        old_path = HERE / "reports" / legacy
        if old_path.exists():
            old_path.replace(HERE / ".retired" / RETIRED_STAMP / legacy)
            print(f"retired {legacy} -> .retired/{RETIRED_STAMP}/{legacy}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
