"""Chapter 4 — Drop / Reversal check.

There is no 09:19-style scheduled drop in the 13:00–14:30 window. This chapter
records that explicitly rather than silently omitting it — a reader must know
the question was asked and the answer is "no scheduled drop exists here".

If a future session adds a drop scanner, this chapter is where it lands.
"""
from __future__ import annotations

from .common import WINDOWS, MODULES, TITLES


def render(ctx) -> list[str]:
    modules = ctx["modules"]
    stats = ctx["module_stats"]

    lines = [
        "## 4. Drop / Reversal Check",
        "",
        "**No scheduled drop event exists in the 13:00–14:30 window.** Unlike the "
        "09:00–10:00 section (which owns the 09:19 drop), this section's window "
        "starts at 13:00 and ends at 14:30 — there is no comparable single-minute "
        "event to scan for.",
        "",
        "The closest analogues are:",
        "",
        "| Candidate | Window (UTC) | What it is | Why it is not a drop |",
        "|---|---|---|---|",
        "| `1300_open` | 13:00–13:30 | First 30 minutes after the 12:00 hour | "
        "The 12:00→13:00 leg is the *setup* (Q1 anchor), not a drop |",
        "| `1330_mid` | 13:30–14:00 | Mid-window, contains the 13:30 round hour | "
        "13:30 is a round-hour volume artifact (2.34× median), not a directional drop |",
        "| `1400_hour` | 14:00–14:25 | Contains the 14:00 round hour | "
        "14:00 is a round-hour volume artifact (1.90× median), not a directional drop |",
        "",
        "### What this chapter would contain if a drop existed",
        "",
        "If a future iteration adds a drop scanner (e.g. a 13:05–13:10 window), "
        "this chapter would report:",
        "",
        "- Drop direction (UP / DOWN / FLAT) per session",
        "- Drop magnitude (points and ticks)",
        "- Volume at the drop bar vs cross-day hour-slot baseline",
        "- Post-drop recovery (HELD / PARTIAL / FULL consumption grade)",
        "- The same 7-block spike measurement structure used in chapter 5",
        "",
        "**Verdict: no drop in this window.** The 13:00–14:30 window is a "
        "continuation/extension window (Q1), not a reversal window. The 12:00→13:00 "
        "leg is the anchor, not the event.",
        "",
        "> Source: `findings/*_event_data.json` (`continuation_q1` field), "
        "`event_data/normalized/<module>/*.json` (`events` arrays — no drop events).",
        "",
        "> This chapter is intentionally short. It exists so the reader knows the "
        "question was asked, not forgotten.",
        "",
    ]
    return lines