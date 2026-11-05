"""Chapter 7 — Parked / Low-confidence.

Absorbs: p1 §BOX / FLAG (PARKED — known band-tracking defect, not repaired here) and
p1 §Prior-session association (demoted: Spearman ~0.098 is indistinguishable from noise).
"""
from __future__ import annotations

from collections import Counter

from .common import pct


def render(ctx) -> list[str]:
    boxes = ctx["complete"]["box_flag"]
    box_counts = [len(r.get("events", [])) for r in boxes]
    box_sessions = sum(1 for count in box_counts if count)
    box_total = sum(box_counts)
    lines = ["", "## 7. Parked / Low-confidence", "",
             "### 7a. BOX / FLAG — PARKED", "",
             "The detector is kept and left unrepaired: it carries a documented band-tracking defect.",
             "Its numbers are published so the defect stays visible; they are not a signal.",
             "",
             f"- Sessions with at least one box: **{box_sessions} ({pct(box_sessions, len(boxes))})**",
             f"- Total detected boxes: **{box_total}**",
             f"- Box count distribution: `{dict(Counter(box_counts))}`",
             "- Known defect: the band tracker follows the wrong edge on trend days, so box counts on "
             "C/D sessions are unreliable. Design work for the 3–4 variants is deferred to "
             "`docs/BOX_FLAG_VARIANTS.md`; nothing is repaired during this migration."]

    context = ctx["context"] or {}
    if context:
        correlations = context.get("association_spearman", {}) or {}
        lines += ["", "### 7b. Prior-session / current-pattern association — LOW CONFIDENCE", "",
                  "Immediate previous available replay session versus current 09:15–10:00 pattern. Descriptive only.", "",
                  "| Previous direction | Current direction | Pattern | Count |", "|---|---|---|---:|"]
        for row in context.get("association_table", []):
            lines.append(f"| `{row['previous_direction']}` | `{row['current_direction']}` | `{row['pattern']}` | {row['count']} |")
        lines += ["", f"- Spearman previous/current direction: `{correlations.get('previous_vs_current')}`",
                  f"- Spearman previous direction vs `A_TREND_CONTINUATION`: `{correlations.get('previous_up_vs_pattern_A')}`",
                  "- Demoted, not deleted: with n=17 and a correlation near 0.1 this is indistinguishable "
                  "from noise. It is reported so the reader can see why it is not promoted."]
    else:
        lines += ["", "### 7b. Prior-session association", "", "No context evidence was available for this run."]
    return lines
