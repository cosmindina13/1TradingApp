"""Chapter 7 — Parked / Low-confidence.

The BOX / FLAG (band-box) subsection was RETIRED 2026-11-18: the band-box
detector (`shared/structure.detect_boxes` + `tools/event_box_pattern_scanner.py`)
was a strict subset of the retrace box (every band-box session also fires
`smc_events` BOX), so it was archived to `.retired/` and its useful
band-height geometry lifted into `smc_events.analyse()["boxes"]`. What remains
here is the prior-session association block, still LOW CONFIDENCE.
"""
from __future__ import annotations

from .common import pct


def render(ctx) -> list[str]:
    lines = ["", "## 7. Parked / Low-confidence", ""]

    context = ctx["context"] or {}
    if context:
        lines += ["### 7b. Prior-session / current-pattern association — LOW CONFIDENCE", "",
                  "Immediate previous available replay session versus current 09:15–10:00 pattern. Descriptive only.", "",
                  "| Previous direction | Current direction | Pattern | Count |", "|---|---|---|---:|"]
        for row in context.get("association_table", []):
            lines.append(f"| `{row['previous_direction']}` | `{row['current_direction']}` | `{row['pattern']}` | {row['count']} |")
