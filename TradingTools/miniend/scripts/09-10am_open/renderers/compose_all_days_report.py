"""Compose an all-available-days 09–10am evidence report from event_data."""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

MODULES = ("0900_0910", "0915_1000", "0919_drop", "box_flag", "event_length", "phase", "london_open", "normalized_15s")
TITLES = {
    "0900_0910": "09:00–09:10 Opening",
    "0915_1000": "09:15–10:00 Structure",
    "0919_drop": "09:19 Drop",
    "box_flag": "BOX / FLAG",
    "event_length": "Sustained legs (09:00–10:00)",
    "phase": "Phase classifier (08:45–10:00)",
    "london_open": "London-open engine (08:45–09:15)",
    "normalized_15s": "15-second normalized surge (08:58–09:15)",
}


def load_records(repository: Path) -> dict[str, list[dict[str, Any]]]:
    output: dict[str, list[dict[str, Any]]] = {}
    for module in MODULES:
        if module == "normalized_15s":
            paths = sorted((repository / "normalized_15s").glob("*.json"))
        else:
            paths = sorted((repository / "normalized" / module).glob("*.json"))
        output[module] = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    return output


def load_context(repository: Path) -> dict[str, Any]:
    path = repository / "context_diagnostics.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def pct(count: int, denominator: int) -> str:
    return f"{count / denominator * 100:.1f}%" if denominator else "n/a"


def numeric_summary(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "mean": None, "median": None, "min": None, "max": None}
    return {
        "count": len(values),
        "mean": round(statistics.mean(values), 2),
        "median": round(statistics.median(values), 2),
        "min": round(min(values), 2),
        "max": round(max(values), 2),
    }


def render(records: dict[str, list[dict[str, Any]]], context: dict[str, Any] | None = None) -> str:
    context = context or {}
    dates = sorted({record["session_date"] for values in records.values() for record in values if record.get("session_date")})
    # Resolution is per-module, not global: the 15-sec normalizer and the
    # London-open engine run on bars_15sec while the 1-min detectors do not.
    resolutions = {}
    for module, values in records.items():
        found = sorted({r.get("resolution", "unknown") for r in values if r.get("resolution")})
        if found:
            resolutions[module] = ", ".join(found)
    resolution_summary = "; ".join(f"{TITLES.get(m, m)}: {v}" for m, v in resolutions.items())
    lines = [
        "# 09–10am All-Available-Days Evidence Report",
        "",
        f"- Scope: `{len(dates)}` available NQ session dates",
        f"- UTC date range: `{dates[0] if dates else 'n/a'}` through `{dates[-1] if dates else 'n/a'}`",
        f"- Resolution (per module): {resolution_summary or 'n/a'}",
        "- Time basis: UTC",
        "- Source: normalized `event_data/normalized/` records",
        "- Status: descriptive evidence; not predictive",
        "",
        "## Coverage and valid denominators",
        "",
        "Percentages below use complete records only. Missing/partial records remain visible but do not enter the denominator.",
        "",
        "| Module | Candidate dates | Complete | Missing/partial | Valid denominator |",
        "|---|---:|---:|---:|---:|",
    ]
    complete = {module: [r for r in values if r.get("coverage", {}).get("status") == "COMPLETE"] for module, values in records.items()}
    for module in MODULES:
        values = records[module]
        valid = complete[module]
        invalid = len(values) - len(valid)
        lines.append(f"| {TITLES[module]} | {len(values)} | {len(valid)} | {invalid} | {len(valid)} |")

    # Opening module
    opening = complete["0900_0910"]
    lines += ["", "## 09:00–09:10 opening evidence", "", "### Pattern distribution", "", "| Pattern | Count | Rate |", "|---|---:|---:|"]
    patterns = Counter(r.get("labels", {}).get("pattern", "UNKNOWN") for r in opening)
    for label, count in patterns.most_common(): lines.append(f"| `{label}` | {count} | {pct(count, len(opening))} |")
    fh_dirs = Counter(r.get("measurements", {}).get("fh_dir", "UNKNOWN") for r in opening)
    lines += ["", "### Direction and volume evidence", "", "| First-half direction | Count | Rate |", "|---|---:|---:|"]
    for label, count in fh_dirs.most_common(): lines.append(f"| `{label}` | {count} | {pct(count, len(opening))} |")
    ratios = [r.get("measurements", {}).get("vol_ratio") for r in opening]
    ratios = [float(x) for x in ratios if isinstance(x, (int, float))]
    lines += ["", f"- SH/FH volume ratio: {json.dumps(numeric_summary(ratios))}", "- Interpretation: the stored FH/SH split is descriptive; resistance/flow identity is not promoted to a universal signal."]
    resistance_times = Counter(r.get("features", {}).get("resistance", {}).get("time") for r in opening if r.get("features", {}).get("resistance"))
    flow_times = Counter(r.get("features", {}).get("flow", {}).get("time") for r in opening if r.get("features", {}).get("flow"))
    lines += ["", "### Resistance and flow timing", "", "| Evidence | Time | Count | Rate among complete opening records |", "|---|---|---:|---:|"]
    for label, counter in (("Resistance", resistance_times), ("Flow", flow_times)):
        for time, count in sorted(counter.items()): lines.append(f"| {label} | `{time}` | {count} | {pct(count, len(opening))} |")

    # Structure module
    structure = complete["0915_1000"]
    lines += ["", "## 09:15–10:00 structure evidence", "", "### Pattern distribution", "", "| Pattern | Count | Rate |", "|---|---:|---:|"]
    structure_patterns = Counter(r.get("labels", {}).get("pattern", "UNKNOWN") for r in structure)
    for label, count in structure_patterns.most_common(): lines.append(f"| `{label}` | {count} | {pct(count, len(structure))} |")
    chops = [r.get("measurements", {}).get("chop_count") for r in structure]
    chops = [int(x) for x in chops if isinstance(x, (int, float))]
    lines += ["", f"- Chop count: {json.dumps(numeric_summary([float(x) for x in chops]))}", "- Final-drop timing:"]
    drops = Counter(r.get("measurements", {}).get("final_drop") for r in structure if r.get("measurements", {}).get("final_drop"))
    for time, count in sorted(drops.items()): lines.append(f"  - `{time}`: {count} ({pct(count, len(structure))})")
    lines.append("- Interpretation: final-drop timing is variable; it should not be treated as a fixed event rule without a separate study.")

    # Drop module
    drop = complete["0919_drop"]
    lines += ["", "## 09:19 drop evidence", "", "### Category", "", "| Category | Count | Rate |", "|---|---:|---:|"]
    categories = Counter(r.get("labels", {}).get("category", "UNKNOWN") for r in drop)
    for label, count in categories.most_common(): lines.append(f"| `{label}` | {count} | {pct(count, len(drop))} |")
    range_types = Counter(r.get("labels", {}).get("range_type", "UNKNOWN") for r in drop)
    aftermaths = Counter(r.get("labels", {}).get("aftermath", "UNKNOWN") for r in drop)
    lines += ["", "### Range and aftermath", "", "| Dimension | Label | Count | Rate |", "|---|---|---:|---:|"]
    for dimension, counter in (("Range", range_types), ("Aftermath", aftermaths)):
        for label, count in counter.most_common(): lines.append(f"| {dimension} | `{label}` | {count} | {pct(count, len(drop))} |")
    lines += ["", "- Interpretation: 09:19 is a named event with a local threshold set. The legacy `prediction` field is retained as evidence only and is not counted as an outcome claim."]

    # Boxes
    boxes = complete["box_flag"]
    box_counts = [len(r.get("events", [])) for r in boxes]
    box_sessions = sum(1 for count in box_counts if count)
    box_total = sum(box_counts)
    lines += ["", "## BOX / FLAG evidence", "", f"- Sessions with at least one box: **{box_sessions} ({pct(box_sessions, len(boxes))})**", f"- Total detected boxes: **{box_total}**", f"- Box count distribution: `{dict(Counter(box_counts))}`", "- Interpretation: BOX/FLAG remains event-specific and carries the documented known band-tracking defect; no repair is implied by this report."]

    # Context diagnostics from global 30-minute layer, prior session, and 15-sec overlay
    if context:
        lines += ["", "## Global volume-spike context", "", f"Candidate boundary: `{context.get('spike_ratio_boundary', 'n/a')}x` the same-window historical mean. This is a visibility marker, not a tuned filter.", "", "| UTC window | Mean baseline ratio | High-volume candidate sessions |", "|---|---:|---:|"]
        for window, summary in context.get("volume_summary", {}).items():
            lines.append(f"| `{window}`–`{('10:00:00' if window == '09:00:00' else '10:00:00')}` | {summary.get('mean_ratio')} | {summary.get('high_volume_candidate_sessions')} |")
        lines += ["", "### Exact 1-minute spike episodes", "", "Contiguous 1-minute bars at or above 1.3x the preceding 30-minute average.", "", "| Session | Start UTC | End UTC | Duration | Peak volume | Mean volume |", "|---|---|---|---:|---:|---:|"]
        for spike in context.get("one_minute_spikes", []):
            lines.append(f"| `{spike['session_date']}` | `{spike['start_utc']}` | `{spike['end_utc']}` | {spike['duration_minutes']} min | {spike['peak_volume']} | {spike['mean_episode_volume']} |")
        lines += ["", "### 15-second comparison availability", ""]
        overlay = context.get("fifteen_second_overlay", {})
        lines.append(f"- `bars_15sec` coverage for 09:00–10:00: **{overlay.get('covered_dates', 0)}/{overlay.get('candidate_dates', 0)} dates**")
        lines.append(f"- Expected 15-second bars per covered date: **{overlay.get('expected_bars', 0)}**")
        lines.append(f"- Interpretation: {overlay.get('note', 'No 15-second overlay available.')}")
        lines += ["", "## Prior-session / current-pattern association", "", "Immediate previous available replay session versus current 09:15–10:00 pattern. Descriptive only.", "", "| Previous direction | Current direction | Pattern | Count |", "|---|---|---|---:|"]
        for row in context.get("association_table", []):
            lines.append(f"| `{row['previous_direction']}` | `{row['current_direction']}` | `{row['pattern']}` | {row['count']} |")
        correlations = context.get("association_spearman", {})
        lines += ["", f"- Spearman previous/current direction: `{correlations.get('previous_vs_current')}`", f"- Spearman previous direction vs `A_TREND_CONTINUATION`: `{correlations.get('previous_up_vs_pattern_A')}`", "- Interpretation: this is association evidence, not predictive probability."]

    # 15-second normalized surge
    norm15 = complete["normalized_15s"]
    all_norm15 = records["normalized_15s"]
    windows = all_norm15[0].get("windows", {}) if all_norm15 else {}
    key = next(iter(windows), None)
    statuses = Counter(r.get("labels", {}).get(f"{key}_status", "MISSING") for r in all_norm15) if key else Counter()
    broke = [r for r in norm15 if (r.get("measurements", {}).get(key) or {}).get("broke_below_baseline")]
    within = [r for r in norm15
              if (r.get("measurements", {}).get(key) or {}).get("drop_pct_of_event") is not None and r not in broke]
    drops = [float(r["measurements"][key]["drop_pct_of_event"]) for r in within
             if r.get("measurements", {}).get(key, {}).get("drop_pct_of_event") is not None]
    ranges = [float(r["measurements"][key]["event_range_ticks"]) for r in norm15
              if r.get("measurements", {}).get(key, {}).get("event_range_ticks") is not None]
    peak_times = [r.get("features", {}).get(key) for r in norm15 if key]
    lines += ["", "## 15-second normalized surge (08:58–09:15 UTC)", "",
              "Baseline 0% = 08:58 close, peak = 100%. Produced by the reusable normalizer on `bars_15sec`.", ""]
    lines += ["| Status | Sessions |", "|---|---:|"]
    for label, count in statuses.most_common():
        lines.append(f"| `{label}` | {count} |")
    lines += ["", f"- Event range (ticks): {json.dumps(numeric_summary(ranges))}",
              f"- Sessions that broke below the 08:58 baseline: **{len(broke)}/{len(norm15)}**",
              f"- Within-range drop only: {json.dumps(numeric_summary(drops))}",
              f"- Peak minute distribution: `{dict(Counter(t[:5] for t in peak_times if t))}`",
              "- Note: a drop above 100% of the event range means price moved back past the baseline, so "
              "the within-range average deliberately excludes those sessions."]

    # Cross-module date coverage and label combinations
    by_date = defaultdict(dict)
    for module, values in records.items():
        for record in values: by_date[record.get("session_date")][module] = record
    combinations = Counter()
    for session in by_date.values():
        opening_label = session.get("0900_0910", {}).get("labels", {}).get("pattern", "MISSING")
        structure_label = session.get("0915_1000", {}).get("labels", {}).get("pattern", "MISSING")
        if opening_label != "MISSING" and structure_label != "MISSING": combinations[(opening_label, structure_label)] += 1
    lines += ["", "## Cross-event combinations", "", "| 09:00–09:10 | 09:15–10:00 | Count |", "|---|---|---:|"]
    for (opening_label, structure_label), count in combinations.most_common(): lines.append(f"| `{opening_label}` | `{structure_label}` | {count} |")
    lines += ["", "This table is descriptive co-occurrence only. It is not a conditional prediction table and has not been tested for future outcomes.", "", "## Data-quality notes", "", f"- Candidate records: **{sum(len(v) for v in records.values())}**", f"- Complete records: **{sum(len(v) for v in complete.values())}**", f"- Missing/partial records: **{sum(len(records[m]) - len(complete[m]) for m in MODULES)}**", "- Existing scanner labels and thresholds are preserved; this report does not change them.", "- Percentages are observed rates, not probabilities or recommendations."]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parent / "event_data")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = render(load_records(args.repository), load_context(args.repository))
    output = args.output or args.repository / "reports" / "report_09am_30days_part1.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
