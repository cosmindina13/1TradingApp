"""Chapter 7 — Parked / Low-confidence.

Absorbs: p1 §BOX / FLAG (LOW CONFIDENCE — band-tracking defect fixed by the shared
`detect_boxes` adapter on 2026-11-05; counts stay descriptive) and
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
             "### 7a. BOX / FLAG — LOW CONFIDENCE", "",
             "The detector now delegates to the shared band-box algorithm "
             "(`shared/structure.py::detect_boxes`), so the old band-tracking defect — a "
             "no-op rollback that folded the break bar into the reported box height — is gone.",
             "Its counts are published as descriptive evidence; they are not a signal.",
             "",
             f"- Sessions with at least one box: **{box_sessions} ({pct(box_sessions, len(boxes))})**",
             f"- Total detected boxes: **{box_total}**",
             f"- Box count distribution: `{dict(Counter(box_counts))}`",
             "- Band tracking: the box ends at the first bar that breaks the band, so box heights "
             "no longer absorb the break bar; counts are unchanged. The 3–4 design variants stay "
             "deferred to `docs/BOX_FLAG_VARIANTS.md`."]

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
