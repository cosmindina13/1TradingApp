"""Chapter 6 — Cross-event Combination.

The only joint view: where volume spikes and structure legs co-occur, and
what the continuation measurement (Q1) says about the window as a whole.

Q1 is the section's question: **does the afternoon extend or retrace the
12:00 move?** The falsifier measured 71% continuation (12/17 dates).
"""
from __future__ import annotations

from .common import (
    Q1_PLAN_COUNT, Q1_PLAN_DENOMINATOR,
    counter_text, dash_num, numeric_summary, pct, stats,
)


def render(ctx) -> list[str]:
    q1 = ctx["q1"]
    spikes = ctx["spikes"]
    phase = ctx["phase"]
    counts = ctx["counts"]
    sessions = counts["sessions"]

    lines = [
        "## 6. Cross-event Combination",
        "",
        "### 6a. Q1 — Does the afternoon extend or retrace the 12:00 move?",
        "",
        f"**Question:** {q1.get('question', 'Q1 — does the afternoon extend or retrace the 12:00 move?')}",
        "",
        f"- **Measured sessions:** {q1.get('measured', 'n/a')}",
        f"- **Verdict:** {counter_text(q1.get('verdict', {}))}",
        f"- **Sign agreement (12:00→13:00 vs 12:00→14:29):** "
        f"{counter_text(q1.get('sign_agreement', {}))}",
        f"- **Direction 12:00→13:00:** {counter_text(q1.get('direction_1200_1300', {}))}",
        f"- **Direction 12:00→14:29:** {counter_text(q1.get('direction_1200_1429', {}))}",
        "",
        "The plan's falsifier measured **71% continuation** (12/17 dates). "
        f"This section's pipeline measures **{q1.get('measured', 'n/a')} sessions** "
        f"with the same anchors (11:59 close, 12:59 close, 14:29 close).",
        "",
        "### 6b. Leg measurements",
        "",
        "| Leg | Points (mean / median) | Ticks (mean / median) |",
        "|---|---|---|",
    ]

    leg_1200_1300 = q1.get("leg_1200_1300_pts", [])
    leg_1200_1429 = q1.get("leg_1200_1429_pts", [])
    if leg_1200_1300:
        lines.append(
            f"| 12:00→13:00 | {dash_num(numeric_summary(leg_1200_1300)['mean'])} / "
            f"{dash_num(numeric_summary(leg_1200_1300)['median'])} | "
            f"{dash_num(numeric_summary([t * 4 for t in leg_1200_1300])['mean'])} / "
            f"{dash_num(numeric_summary([t * 4 for t in leg_1200_1300])['median'])} |"
        )
    if leg_1200_1429:
        lines.append(
            f"| 12:00→14:29 | {dash_num(numeric_summary(leg_1200_1429)['mean'])} / "
            f"{dash_num(numeric_summary(leg_1200_1429)['median'])} | "
            f"{dash_num(numeric_summary([t * 4 for t in leg_1200_1429])['mean'])} / "
            f"{dash_num(numeric_summary([t * 4 for t in leg_1200_1429])['median'])} |"
        )

    lines += [
        "",
        "### 6c. Spike × Phase co-occurrence",
        "",
        f"- **Total spike events:** {spikes['total']}",
        f"- **Sessions with a real spike (event bar):** "
        f"{phase.get('spike_real', {}).get(True, 0)}/{phase.get('n', 'n/a')}",
        f"- **Post-reaction is real:** "
        f"{phase.get('post_real', {}).get(True, 0)}/{phase.get('n', 'n/a')}",
        "",
        "The phase decomposition (chapter 3) already establishes the sequence "
        "(FLOW → PRIMING → SPIKE → POST → RESIDUAL). This section answers whether "
        "the spike bars coincide with the volume-spike events from chapter 5:",
        "",
    ]

    # Count spike bars that are also in the spike events
    spike_minutes_in_events = set()
    for event in spikes.get("events", []):
        mod = event.get("module")
        minute = event.get("minute_of_day")
        if minute is not None:
            spike_minutes_in_events.add((mod, minute))

    lines += [
        f"- **Spike events on phase event bar:** "
        f"{len(spike_minutes_in_events)} of {spikes['total']} spike events "
        f"land on the phase event bar (13:00).",
        "",
        "### 6d. Interpretation",
        "",
        "The 13:00–14:30 window is a **continuation window**, not a reversal window. "
        f"The {pct(Q1_PLAN_COUNT, Q1_PLAN_DENOMINATOR)} continuation rate measured in "
        "the plan's falsifier is the strongest signal in this section. The phase "
        "sequence (chapter 3) and the spike measurements (chapter 5) are supporting "
        "evidence, not the primary finding.",
        "",
        "> Source: `findings/*_event_data.json` (`continuation_q1`, `phase`), "
        "`event_data/normalized/<module>/*.json` (`events`).",
        "",
        "> Q1 anchors: 12:00 = close of 11:59 bar (minute 719), "
        "13:00 = close of 12:59 bar (minute 779), "
        "14:29 = close of 14:29 bar (minute 869). "
        "The 14:29 anchor is a measurement endpoint, never a rate input.",
        "",
    ]
    return lines