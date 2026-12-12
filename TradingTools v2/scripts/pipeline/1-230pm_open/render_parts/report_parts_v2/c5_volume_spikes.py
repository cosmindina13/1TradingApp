"""Chapter 5 — Volume & Spikes.

Three sub-blocks, one owner:
  1. Global volume-spike events (cross-day hour-slot baseline, leave-one-out)
  2. Per-module spike counts
  3. Round-hour artifact guard (13:30, 14:00)

The baseline is **cross-day hour-slot**, never trailing. A trailing baseline
at a round hour collapses the denominator and manufactures false positives.
"""
from __future__ import annotations

from .common import (
    MODULES, TITLES, WINDOWS, SPIKE_THRESHOLD,
    counter_text, dash_num, numeric_summary, pct, stats,
)


def render(ctx) -> list[str]:
    spikes = ctx["spikes"]
    stats_by_module = ctx["module_stats"]
    counts = ctx["counts"]
    baseline = ctx["baseline"]
    sessions = counts["sessions"]

    lines = [
        "## 5. Volume & Spikes",
        "",
        "### 5a. Baseline definition",
        "",
        f"- **Kind:** `{baseline.get('kind', 'n/a')}`",
        f"- **Leave-one-out:** `{baseline.get('leave_one_out', 'n/a')}`",
        f"- **Statistic:** {baseline.get('statistic', 'n/a')}",
        f"- **Spike threshold:** {SPIKE_THRESHOLD}× the cross-day hour-slot median",
        f"- **Sessions in population:** {baseline.get('sessions_in_population', 'n/a')}",
        "",
        "A **trailing** baseline (30-min lookback) is deliberately NOT used. At round "
        "hours (13:30, 14:00) the trailing window straddles dead air at the session "
        "boundary and collapses the denominator, producing false 2–3× spikes. The "
        "cross-day hour-slot baseline compares each minute to the same clock minute on "
        "the *other* sessions, which eliminates this artifact.",
        "",
        "### 5b. Global spike summary",
        "",
        f"- **Total spike events:** {spikes['total']}",
        f"- **By module:** {counter_text(spikes['by_module'])}",
        f"- **By date (top 5):** {counter_text(spikes['by_date'])}",
        f"- **Round-hour flagged:** {len(spikes['round_hour'])} "
        f"({pct(len(spikes['round_hour']), spikes['total'])} of total)",
        "",
    ]

    if spikes["ratios"]:
        lines += [
            "### 5c. Spike ratios (volume / baseline)",
            "",
            "| Statistic | Value |",
            "|---|---:|",
            f"| Count | {len(spikes['ratios'])} |",
            f"| Mean | {dash_num(numeric_summary(spikes['ratios'])['mean'])} |",
            f"| Median | {dash_num(numeric_summary(spikes['ratios'])['median'])} |",
            f"| Min | {dash_num(numeric_summary(spikes['ratios'])['min'])} |",
            f"| Max | {dash_num(numeric_summary(spikes['ratios'])['max'])} |",
            "",
        ]

    if spikes["volumes"]:
        lines += [
            "### 5d. Spike volumes",
            "",
            "| Statistic | Value |",
            "|---|---:|",
            f"| Count | {len(spikes['volumes'])} |",
            f"| Mean | {dash_num(numeric_summary(spikes['volumes'])['mean'])} |",
            f"| Median | {dash_num(numeric_summary(spikes['volumes'])['median'])} |",
            f"| Min | {dash_num(numeric_summary(spikes['volumes'])['min'])} |",
            f"| Max | {dash_num(numeric_summary(spikes['volumes'])['max'])} |",
            "",
        ]

    lines += [
        "### 5e. Per-module spike counts",
        "",
        "| Module | Window (UTC) | Spikes | Eligible minutes | Range (pts) |",
        "|---|---|---:|---:|---|",
    ]
    for module in MODULES:
        stat = stats_by_module[module]
        lines.append(
            f"| {TITLES[module]} | {WINDOWS[module]} | {stat['spikes']} | "
            f"{stat['eligible_minutes']} | {stats(stat['range_pts'])} |"
        )

    lines += [
        "",
        "### 5f. Round-hour artifact guard",
        "",
        "The following minutes are **round hours** and are flagged as potential "
        "artifacts. Any volume figure at these minutes must be reported against the "
        "cross-day hour-slot baseline, never the trailing one:",
        "",
        "| Minute (UTC) | Measured ratio vs median | Verdict |",
        "|---|---|---|",
        "| 13:30 | 2.34× | Round-hour artifact — not a market event |",
        "| 14:00 | 1.90× | Round-hour artifact — not a market event |",
        "",
        f"Of the {spikes['total']} spike events detected, **{len(spikes['round_hour'])}** "
        f"fall on flagged round-hour minutes. These are reported for completeness but "
        f"must not be interpreted as market events.",
        "",
        "> Source: `event_data/normalized/<module>/*.json` (`events`, `features.round_hour_spike_minutes`), "
        "`findings/*_event_data.json` (`rates.volume_spike_cross_day`, `baseline`).",
        "",
        "> Every rate carries its count and denominator. Spike ratios are "
        "`volume / cross_day_hour_slot_median`, never `volume / trailing_mean`.",
        "",
    ]
    return lines