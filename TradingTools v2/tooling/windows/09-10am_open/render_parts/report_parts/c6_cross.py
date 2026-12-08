"""Chapter 6 — Cross-event Combination (kept 1:1 from p1 §Cross-event combinations)."""
from __future__ import annotations

from collections import Counter


def render(ctx) -> list[str]:
    combinations = Counter()
    for session in ctx["by_date"].values():
        opening_label = session.get("0900_0910", {}).get("labels", {}).get("pattern", "MISSING")
        structure_label = session.get("0915_1000", {}).get("labels", {}).get("pattern", "MISSING")
        if opening_label != "MISSING" and structure_label != "MISSING":
            combinations[(opening_label, structure_label)] += 1
    lines = ["", "## 6. Cross-event Combination", "",
             "| 09:00–09:10 | 09:15–10:00 | Count |", "|---|---|---:|"]
    for (opening_label, structure_label), count in combinations.most_common():
        lines.append(f"| `{opening_label}` | `{structure_label}` | {count} |")
    lines += ["", "This table is descriptive co-occurrence only. It is not a conditional prediction table and has not been tested for future outcomes."]
    return lines
