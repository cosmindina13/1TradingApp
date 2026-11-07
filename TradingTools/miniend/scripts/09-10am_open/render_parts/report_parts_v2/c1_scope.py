"""Chapter 1 — Scope & Coverage.

One denominator table for every module: what was measured, on how many dates,
and on what valid denominator. Analyzer-specific detail (secondary windows,
15-second availability, data-quality notes) lives in the chapters that own it.
"""
from __future__ import annotations

from .common import MODULES, TITLES


def render(ctx) -> list[str]:
    dates = ctx["dates"]
    resolutions = ctx["resolutions"]
    resolution_summary = "; ".join(f"{TITLES.get(m, m)}: {v}" for m, v in resolutions.items())
    records, complete = ctx["records"], ctx["complete"]

    lines = [
        "# 09–10am Open — One Report (v2, 11 chapters)",
        "",
        "- Scope: `{}` available NQ session dates".format(len(dates)),
        "- UTC date range: `{}` through `{}`".format(dates[0] if dates else "n/a",
                                                     dates[-1] if dates else "n/a"),
        "- Resolution (per module): {}".format(resolution_summary or "n/a"),
        "- Time basis: UTC (literal; never converted)",
        "- Source: normalized `event_data/normalized/` records + `event_data/context_diagnostics.json`",
        "",
        "## 1. Scope & Coverage",
        "",
        "| Module | Candidate dates | Complete | Missing/partial | Valid denominator |",
        "|---|---:|---:|---:|---:|",
    ]
    for module in MODULES:
        values = records[module]
        valid = complete[module]
        lines.append(f"| {TITLES[module]} | {len(values)} | {len(valid)} | {len(values) - len(valid)} | {len(valid)} |")
    return lines
