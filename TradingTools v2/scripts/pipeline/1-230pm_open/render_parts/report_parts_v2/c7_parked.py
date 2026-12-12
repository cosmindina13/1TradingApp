"""Chapter 7 — Parked / Low-confidence (MANDATORY).

This chapter records what was measured but not promoted to a finding, what
was parked for future work, and what known defects exist. It is mandatory
even when empty — a reader must know what is NOT in the report.
"""
from __future__ import annotations

from .common import MODULES, TITLES, WINDOWS


def render(ctx) -> list[str]:
    stats_by_module = ctx["module_stats"]
    counts = ctx["counts"]
    spikes = ctx["spikes"]
    sessions = counts["sessions"]

    # Find the close module — it has 0 eligible minutes by design
    close_module = "1425_close"
    close_stats = stats_by_module.get(close_module, {})

    lines = [
        "## 7. Parked / Low-confidence",
        "",
        "### 7a. Parked work",
        "",
        "The following items were measured but are **not promoted to findings** "
        "because they lack sufficient evidence or are known artifacts:",
        "",
    ]

    # Check if there are any parked items
    has_parked = False

    # The close module is parked by design
    if close_stats.get("eligible_minutes", 0) == 0:
        has_parked = True
        lines += [
            f"| Item | Window | Reason parked |",
            f"|---|---|---|",
            f"| `1425_close` module | {WINDOWS.get(close_module, '14:25–14:30')} | "
            f"0 eligible minutes — settlement ramp, not market. "
            f"Range and net are measured but never enter a rate denominator. |",
            "",
        ]

    # Round-hour spikes are parked
    round_hour_count = len(spikes.get("round_hour", []))
    if round_hour_count > 0:
        has_parked = True
        lines += [
            f"| Round-hour spike events | 13:30, 14:00 | "
            f"{round_hour_count} events flagged — round-hour artifacts, not market events. |",
            "",
        ]

    if not has_parked:
        lines += [
            "No parked items. All measured events passed quality gates.",
            "",
        ]

    lines += [
        "### 7b. Known defects and limitations",
        "",
        "| Defect | Impact | Mitigation |",
        "|---|---|---|",
        "| Settlement ramp (14:25–14:29) | 1.65× body volume, not market | "
        "Excluded from event rates; `1425_close` module has 0 eligible minutes |",
        "| Round-hour artifacts (13:30, 14:00) | 2.34× / 1.90× median volume | "
        "Cross-day hour-slot baseline; flagged in chapter 5 |",
        "| Phase config status `unvalidated` | Phase thresholds calibrated for 11:00 event | "
        "Windows shifted to 13:00; thresholds inherited — interpret with caution |",
        "| Single-instrument (NQ only) | No cross-instrument validation | "
        "Out of scope for this section |",
        "",
        "### 7c. What is NOT in this report",
        "",
        "- **No 09:19-style drop scan** — no scheduled drop exists in 13:00–14:30 (chapter 4).",
        "- **No 15-second resolution analysis** — 1-min basis only; 15s data available but not used (blueprint rule).",
        "- **No cross-sectional comparison** — this section reports 1-230pm only; other sections own their windows.",
        "- **No trading signals or predictions** — descriptive evidence only.",
        "",
        "> Source: `findings/*_event_data.json` (`baseline`, `excluded_minutes`, `warnings`), "
        "`event_data/normalized/<module>/*.json` (`coverage`, `features`).",
        "",
        "> This chapter is mandatory per the section blueprint. It must be present "
        "even when empty of findings.",
        "",
    ]
    return lines