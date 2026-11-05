"""Chapter 1 — Scope & Coverage.

Absorbs: p1 §Coverage, p1 §Data-quality notes, p2 §Coverage, p1 §15-second
comparison availability. One denominator table for every module.
"""
from __future__ import annotations

from .common import MODULES, SECONDARY_MODULES, TITLES, WINDOWS, pct


def render(ctx) -> list[str]:
    dates = ctx["dates"]
    resolutions = ctx["resolutions"]
    resolution_summary = "; ".join(f"{TITLES.get(m, m)}: {v}" for m, v in resolutions.items())
    counts = ctx["counts"]
    records, complete = ctx["records"], ctx["complete"]
    overlay = ctx["context"].get("fifteen_second_overlay", {}) or {}

    lines = [
        "# 09–10am Open — One Report (v2, 8 chapters)",
        "",
        "- Scope: `{}` available NQ session dates".format(len(dates)),
        "- UTC date range: `{}` through `{}`".format(dates[0] if dates else "n/a",
                                                     dates[-1] if dates else "n/a"),
        "- Resolution (per module): {}".format(resolution_summary or "n/a"),
        "- Time basis: UTC (literal; never converted)",
        "- Source: normalized `event_data/normalized/` records + `event_data/context_diagnostics.json`",
        "- Status: descriptive evidence; not predictive",
        "",
        "## 1. Scope & Coverage",
        "",
        "Percentages everywhere in this report use complete records only. Missing/partial",
        "records remain visible but do not enter the denominator, so every published rate is",
        "`n/17` on a fixed window.",
        "",
        "| Module | Candidate dates | Complete | Missing/partial | Valid denominator |",
        "|---|---:|---:|---:|---:|",
    ]
    for module in MODULES:
        values = records[module]
        valid = complete[module]
        lines.append(f"| {TITLES[module]} | {len(values)} | {len(valid)} | {len(values) - len(valid)} | {len(valid)} |")

    lines += [
        "",
        "### Secondary analyzers (own declared windows)",
        "",
        "| Analyzer | Module key | Declared window UTC | Candidate dates | Complete | Valid denominator |",
        "|---|---|---|---:|---:|---:|",
    ]
    for module in SECONDARY_MODULES:
        values = records[module]
        valid = complete[module]
        lines.append(f"| {TITLES[module]} | `{module}` | {WINDOWS[module]} | {len(values)} | {len(valid)} | {len(valid)} |")

    lines += [
        "",
        "### 15-second comparison availability",
        "",
        f"- `bars_15sec` coverage for 09:00–10:00: **{overlay.get('covered_dates', 0)}/{overlay.get('candidate_dates', 0)} dates**",
        f"- Expected 15-second bars per covered date: **{overlay.get('expected_bars', 0)}**",
        f"- Interpretation: {overlay.get('note', 'No 15-second overlay available.')}",
        "",
        "### Data-quality notes",
        "",
        f"- Candidate records: **{counts['candidate']}**",
        f"- Complete records: **{counts['complete']}**",
        f"- Missing/partial records: **{counts['missing']}**",
        "- Existing scanner labels and thresholds are preserved; this report does not change them.",
        "- Percentages are observed rates, not probabilities or recommendations.",
    ]
    return lines
