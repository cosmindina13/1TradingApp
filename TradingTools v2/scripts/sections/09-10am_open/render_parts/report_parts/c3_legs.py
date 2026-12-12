"""Chapter 3 — Legs & Phase.

Absorbs: p1 §09:15–10:00 structure (W1–W9 / A-B-C-D grammar), p2 §Sustained legs
(15-tick set), p2 §Phase classifier (20-tick set).

ONE segmenter owns both measurements (`tools/legs.py`); the two threshold sets stay
separate and caller-supplied. This chapter reads them side by side and never
collapses the two rates into one.
"""
from __future__ import annotations

import json
from collections import Counter

from .common import numeric_summary, pct, stats


def render(ctx) -> list[str]:
    complete = ctx["complete"]
    structure = complete["0915_1000"]
    lines = ["", "## 3. Legs & Phase", ""]

    # 3a — 09:15-10:00 structure grammar (5-minute clock windows)
    lines += ["### 3a. 09:15–10:00 structure (5-minute clock windows)", "",
              "| Pattern | Count | Rate |", "|---|---:|---:|"]
    structure_patterns = Counter(r.get("labels", {}).get("pattern", "UNKNOWN") for r in structure)
    for label, count in structure_patterns.most_common():
        lines.append(f"| `{label}` | {count} | {pct(count, len(structure))} |")
    chops = [r.get("measurements", {}).get("chop_count") for r in structure]
    chops = [int(x) for x in chops if isinstance(x, (int, float))]
    lines += ["", f"- Chop count: {json.dumps(numeric_summary([float(x) for x in chops]))}",
              "- Final-drop timing:"]
    drops = Counter(r.get("measurements", {}).get("final_drop") for r in structure
                    if r.get("measurements", {}).get("final_drop"))
    for time, count in sorted(drops.items()):
        lines.append(f"  - `{time}`: {count} ({pct(count, len(structure))})")
    lines.append("- Interpretation: final-drop timing is variable; it should not be treated as a fixed event rule without a separate study.")

    # 3b — sustained legs (15-tick set) + 3c — phase legs (20-tick set)
    legs = complete["event_length"]
    phase_records = complete["phase"]

    # 3d inputs are collected here but PRINTED after 3c: the 20-tick set is the
    # primary instrument, the 15-tick set is demoted to a three-line footnote.
    # Nothing is dropped -- every number 3b used to publish still appears below.
    all_legs = [e for r in legs for e in r.get("events", [])]
    durations = [float(e["length_minutes"]) for e in all_legs if "length_minutes" in e]
    peak_ratio = [float(r.get("measurements", {}).get("volume_ratio_peak_to_avg")) for r in legs
                  if isinstance(r.get("measurements", {}).get("volume_ratio_peak_to_avg"), (int, float))]
    peak_phases = Counter(r.get("labels", {}).get("phase", "UNKNOWN") for r in legs)

    phase_legs = [e for r in phase_records for e in r.get("events", [])]
    lines += ["", "### 3c. Phase classifier — 20-tick set (08:45–10:00 UTC)", "",
              "Legs qualify at 20+ ticks net across 3+ same-direction bars; split only on 3 opposite bars.", "",
              "| Primary phase | Count | Rate |", "|---|---:|---:|"]
    primary_phase = Counter(r.get("labels", {}).get("primary_phase", "NONE") for r in phase_records)
    for label, count in primary_phase.most_common():
        lines.append(f"| `{label}` | {count} | {pct(count, len(phase_records))} |")
    leg_counts = Counter(e.get("class", "UNKNOWN") for e in phase_legs if not e.get("_ignored_by_priority"))
    sessions_per_class = Counter()
    for record in phase_records:
        for name, count in (record.get("labels", {}).get("phase_leg_classes") or {}).items():
            if count:
                sessions_per_class[name] += 1
    lines += ["", "| Leg class | Legs | Sessions holding it |", "|---|---:|---:|"]
    for label, count in leg_counts.most_common():
        lines.append(f"| `{label}` | {count} | {sessions_per_class.get(label, 0)} |")
    phase_dur = [float(e["duration_min"]) for e in phase_legs if "duration_min" in e]
    phase_range = [float(e["range_pts"]) for e in phase_legs if "range_pts" in e]
    lines += ["", f"- Legs detected: **{len(phase_legs)}**",
              f"- Leg duration (minutes): {stats(phase_dur)}",
              f"- Leg range (points): {stats(phase_range)}",
              f"- Sessions where EARLY_LEG/LATE_LEG fired: {pct(sum(1 for r in phase_records if r.get('measurements', {}).get('primary_fired')), len(phase_records))}",
              "- Note: a session may hold several legs of the same class, because the classifier buckets legs by start time rather than by window exclusivity. Class counts above are therefore leg counts, not window counts.",
              "- Note: the 15-tick set is BASELINE-RELATIVE (distance from the 09:00 close) and the 20-tick set is LEG-RELATIVE (distance travelled inside one continuous run). They are different measurements; their counts are not interchangeable."]

    # 3d — the demoted 15-tick set: three lines, no table (signed off 2026-11-07).
    # Every number 3b used to publish is still here; only the table and the
    # duplicate duration/volume bullets were folded into these three lines.
    phase_breakdown = " / ".join(f"{label} {count}" for label, count in peak_phases.most_common())
    lines += ["", "### 3d. Sustained legs — 15-tick set (baseline-relative, 09:00–10:00 UTC)", "",
              f"- Legs: **{len(all_legs)}** across **{len(legs)}** sessions "
              f"({len(all_legs) / len(legs):.2f} per session) · direction "
              f"{dict(Counter(e.get('direction', 'UNKNOWN') for e in all_legs))} · "
              f"peak-to-average volume ratio {stats(peak_ratio)}",
              f"- Duration (minutes): {stats(durations)}",
              f"- Peak-time phase of the session's absolute high: {phase_breakdown} — a CLOCK-TIME "
              "BUCKET of that high, not a structural verdict (`tools/legs.py`: 09:00–09:15 → "
              "`CLEAR_0900`, > 09:35 → `LATE_BUILD`, else `BUILDING`)."]
    return lines
