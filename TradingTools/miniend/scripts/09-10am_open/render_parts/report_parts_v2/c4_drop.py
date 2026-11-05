"""Chapter 4 — 09:19 Drop (kept 1:1 from p1 §09:19 drop)."""
from __future__ import annotations

from collections import Counter

from .common import pct


def render(ctx) -> list[str]:
    drop = ctx["complete"]["0919_drop"]
    lines = ["", "## 4. 09:19 Drop", "", "| Category | Count | Rate |", "|---|---:|---:|"]
    categories = Counter(r.get("labels", {}).get("category", "UNKNOWN") for r in drop)
    for label, count in categories.most_common():
        lines.append(f"| `{label}` | {count} | {pct(count, len(drop))} |")
    range_types = Counter(r.get("labels", {}).get("range_type", "UNKNOWN") for r in drop)
    aftermaths = Counter(r.get("labels", {}).get("aftermath", "UNKNOWN") for r in drop)
    lines += ["", "| Dimension | Label | Count | Rate |", "|---|---|---:|---:|"]
    for dimension, counter in (("Range", range_types), ("Aftermath", aftermaths)):
        for label, count in counter.most_common():
            lines.append(f"| {dimension} | `{label}` | {count} | {pct(count, len(drop))} |")
    lines += ["", "- Interpretation: 09:19 is a named event with a local threshold set. The legacy `prediction` field is retained as evidence only and is not counted as an outcome claim."]
    return lines
