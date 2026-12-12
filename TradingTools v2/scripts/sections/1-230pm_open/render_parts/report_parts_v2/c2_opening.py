"""Chapter 2 — The 13:00 Opening.

Minute 780 (13:00 UTC) is the event minute of this section: the bar the phase
classifier treats as the spike and the bar the 12:00 move is handed over to.
This chapter reports that bar and the half-hour it opens — nothing is re-measured.

Every value is read from `findings/<date>_event_data.json` (`phase.result.spike`,
`phase.result.flow`, `modules.1300_open`) and
`event_data/normalized/1300_open/<date>.json` (`measurements`, `events`).
"""
from __future__ import annotations

from .common import counter_text, dash_num, numeric_summary, pct, stats


def render(ctx) -> list[str]:
    phase = ctx["phase"]
    stat = ctx["module_stats"]["1300_open"]
    sessions = ctx["counts"]["sessions"]
    spike_n = phase["n"]
    real = phase["spike_real"].get(True, 0)
    volume = numeric_summary(phase["spike_volume"])
    body = numeric_summary(phase["spike_body_pts"])
    span = numeric_summary(phase["spike_range_pts"])
    frac = numeric_summary(phase["spike_range_frac"])
    flow_frac = numeric_summary(phase["flow_frac"])

    lines = [
        "## 2. The 13:00 Opening",
        "",
        "Minute `780` = **13:00 UTC** is the anchor bar. Its direction is "
        f"{counter_text(phase['spike_direction'])} over {spike_n} sessions, and the phase classifier "
        f"calls it a real spike on **{real}/{spike_n} = {pct(real, spike_n)}** of them "
        "(`phase.result.spike.is_real_spike`; the classifier's own configuration is still marked "
        "`unvalidated`, see chapter 7).",
        "",
        "| 13:00 bar (minute 780) | Value across sessions |",
        "|---|---|",
        f"| Volume | {dash_num(volume['mean'])} mean · {dash_num(volume['median'])} median · "
        f"{dash_num(volume['min'])}–{dash_num(volume['max'])} range |",
        f"| Body (pts) | {dash_num(body['mean'])} mean · {dash_num(body['min'])}–{dash_num(body['max'])} |",
        f"| Range (pts) | {dash_num(span['mean'])} mean · {dash_num(span['min'])}–{dash_num(span['max'])} |",
        f"| Range as fraction of the 12:00–13:00 range | {dash_num(frac['mean'])} mean · "
        f"{dash_num(frac['min'])}–{dash_num(frac['max'])} |",
        "",
        "For reference, the 12:00–13:00 flow window it follows has fraction "
        f"{dash_num(flow_frac['mean'])} mean ({dash_num(flow_frac['min'])}–{dash_num(flow_frac['max'])}) "
        f"on a denominator of {phase['denominator'].most_common(1)[0][0] if phase['denominator'] else 'n/a'} "
        "1-minute bars.",
        "",
        "**The half-hour after the open (13:00–13:30)** — module `1300_open`, "
        f"{stat['records']} records, {stat['complete']} complete, {stat['observed_bars']}/"
        f"{stat['expected_bars']} bars observed:",
        "",
        "| Measure | 13:00–13:30 |",
        "|---|---:|",
        f"| Range (pts) | {stats(stat['range_pts'])} |",
        f"| Net (pts) | {stats(stat['net_pts'])} |",
        f"| Eligible minutes | {stat['eligible_minutes']} |",
        f"| Volume spikes (cross-day `3×`) | {stat['spikes']} / {stat['eligible_minutes']} = "
        f"{pct(stat['spikes'], stat['eligible_minutes'])} |",
        "",
        "The window opens wide and closes nearly where it started: the range average and the net "
        "average above are the two numbers to compare — the net is not a drift estimate, it is the "
        "close-minus-open of each session's own half-hour, averaged over the sessions.",
        "",
        "> Source: `findings/*_event_data.json` → `phase.result.spike`, `phase.result.flow`, "
        "`modules.1300_open`; `event_data/normalized/1300_open/*.json` → `measurements`, `events`.",
        "",
    ]
    return lines
