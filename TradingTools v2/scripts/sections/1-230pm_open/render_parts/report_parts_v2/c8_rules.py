"""Chapter 8 — Reading Rules & Limits (MANDATORY, LAST).

This chapter states the rules a reader must follow when interpreting the
report. It is mandatory and must be the last chapter.

Rules covered:
1. Settlement ramp exclusion (14:25–14:29)
2. Round-hour artifact guard (13:30, 14:00)
3. Cross-day hour-slot baseline (not trailing)
4. Population denominator (17 sessions, not 20 dates)
5. Q1 interpretation (continuation vs reversal)
6. No prediction, no trading instruction
"""
from __future__ import annotations

from .common import (
    BARS_PER_SESSION, EXCLUDED_UTC, EXCLUDED_MINUTES, MODULES, SPIKE_THRESHOLD,
    WINDOWS, WINDOW_UTC, X0_MIN, X1_MIN,
)


def render(ctx) -> list[str]:
    counts = ctx["counts"]
    sessions = counts["sessions"]
    spikes = ctx["spikes"]
    phase = ctx["phase"]
    q1 = ctx["q1"]

    lines = [
        "## 8. Reading Rules & Limits",
        "",
        "### 8.1 Window definition",
        "",
        f"- **Window:** `{WINDOW_UTC[0]}`–`{WINDOW_UTC[1]}` UTC = "
        f"half-open minutes-of-day `[{X0_MIN}, {X1_MIN})` = "
        f"**{BARS_PER_SESSION} one-minute bars** per session.",
        f"- **Closed form `[{X0_MIN}, {X1_MIN}]` returns 91 bars** — "
        f"0 of {sessions} dates have 90 bars in the closed form. "
        f"The half-open form is the only encoding that returns 90.",
        f"- **15-second data exists** (`bars_15sec`, 360 bars/date × {sessions}) "
        f"but is NOT used in this report. The 1-minute basis is the standard. "
        f"If 15s is added later, it is an overlay, never a replacement.",
        "",
        "### 8.2 Population denominator",
        "",
        f"- **Population:** **{sessions} sessions** with intraday data.",
        f"- **Excluded:** `07-31`, `08-05`, `08-11` — overnight rollover days with "
        f"only 300 bars (00:00–04:59), no 13:00–14:30 session. "
        f"They are **excluded, not missing**.",
        f"- **Every rate carries its count AND denominator** in the same paragraph. "
        f"A rate without a denominator is not a measurement.",
        "",
        "### 8.3 Settlement ramp exclusion",
        "",
        f"- **Excluded minutes:** `{EXCLUDED_MINUTES[0]}–{EXCLUDED_MINUTES[-1]}` "
        f"({EXCLUDED_UTC} UTC).",
        f"- **Why:** The last 5 minutes of the window (14:25–14:29) carry "
        f"**1.65× the body volume** (median). This is settlement mechanics, not "
        f"market behaviour. Including it in event rates silently mixes a market "
        f"measurement with a settlement artifact.",
        f"- **Effect:** The `1425_close` module has **0 eligible minutes** by design. "
        f"Its range and net are measured and published (chapter 3) but never enter "
        f"a rate denominator.",
        "",
        "### 8.4 Round-hour artifact guard",
        "",
        f"- **Flagged minutes:** `13:30` (2.34× median) and `14:00` (1.90× median).",
        f"- **Why:** A trailing baseline (30-min lookback) at a round hour straddles "
        f"dead air at the session boundary and collapses the denominator, producing "
        f"false 2–3× spikes. The cross-day hour-slot baseline eliminates this.",
        f"- **Rule:** Any volume figure at 13:30 or 14:00 must be reported against "
        f"the **cross-day hour-slot baseline**, never the trailing one.",
        f"- **Measured:** {len(spikes.get('round_hour', []))} spike events fall on "
        f"flagged round-hour minutes. They are reported for completeness but must "
        f"not be interpreted as market events.",
        "",
        "### 8.5 Baseline rule",
        "",
        f"- **Baseline:** `{ctx['baseline'].get('kind', 'cross_day_hour_slot')}`, "
        f"leave-one-out.",
        f"- **Statistic:** median volume of the same clock minute on the **other** "
        f"sessions.",
        f"- **Spike threshold:** {SPIKE_THRESHOLD}× the cross-day hour-slot median.",
        f"- **NOT trailing:** A trailing baseline answers \"is this minute big RIGHT "
        f"NOW\" (reactive). The hour-slot baseline answers \"is this minute big FOR "
        f"Its TIME OF DAY\" (structural). This report uses the structural baseline "
        f"because the section's question (Q1) is about continuation, not reaction.",
        "",
        "### 8.6 Q1 interpretation",
        "",
        f"- **Question:** Does the afternoon extend or retrace the 12:00 move?",
        f"- **Anchors:** 12:00 = close of 11:59 bar, 13:00 = close of 12:59 bar, "
        f"14:29 = close of 14:29 bar.",
        f"- **Measured continuation:** {q1.get('measured', 'n/a')} sessions, "
        f"{q1.get('verdict', 'n/a')}.",
        f"- **Plan's falsifier:** 71% continuation (12/17 dates).",
        f"- **Rule:** The 14:29 anchor is a measurement endpoint, never a rate input. "
        f"It is used only to measure the full leg, not to compute event rates.",
        "",
        "### 8.7 What this report is NOT",
        "",
        "- **Not a prediction.** Every number is descriptive evidence.",
        "- **Not a trading instruction.** No signal, no entry, no stop.",
        "- **Not a cross-sectional comparison.** Other sections own their windows.",
        "- **Not a 15-second analysis.** 1-min basis only.",
        "- **Not a complete market picture.** NQ only, 17 sessions, one window.",
        "",
        "### 8.8 Source authority",
        "",
        "- **Evidence:** `findings/<date>_event_data.json` (17 files).",
        "- **Normalized modules:** `event_data/normalized/<module>/<date>.json` "
        f"({len(MODULES)} modules).",
        "- **Manifest:** `event_data/manifest.json` "
        f"(schema `{ctx['manifest'].get('schema', 'n/a')}`).",
        "- **Bars:** `TradingTools v2/data/duckdb/replaydata.duckdb` (`bars_1min`, NQ), read-only.",
        "- **Never write to:** `replaydata.duckdb`.",
        "",
        "> This chapter is mandatory per the section blueprint. It must be present "
        "and must be the last chapter.",
        "",
        "> Every rate in this report carries its count and its denominator in the "
        "same paragraph. A rate without a denominator is not a measurement.",
        "",
    ]
    return lines