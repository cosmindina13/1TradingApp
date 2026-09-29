"""Compose a one-day 09–10am evidence report from event_data JSON.

This is intentionally read-only with respect to detectors. It reads normalized
records and writes a pilot report for inspection; 3/7/30-day variants remain
deferred until the report content is calibrated.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

MODULES = ("0900_0910", "0915_1000", "0919_drop", "box_flag")
TITLES = {
    "0900_0910": "09:00–09:10 Opening",
    "0915_1000": "09:15–10:00 Structure",
    "0919_drop": "09:19 Drop",
    "box_flag": "BOX / FLAG",
}


def read_day(repository: Path, day: str) -> dict[str, Any]:
    records = {}
    for module in MODULES:
        path = repository / "normalized" / module / f"{day}.json"
        records[module] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    return records


def render_report(day: str, records: dict[str, Any]) -> str:
    present = [key for key, record in records.items() if record]
    lines = [
        f"# 09–10am Event Evidence — {day}",
        "",
        "> Pilot report. Descriptive evidence only; no prediction or trading instruction.",
        "",
        "## Coverage",
        "",
        "| Event | Module | Coverage | Records |",
        "|---|---|---|---:|",
    ]
    for module in MODULES:
        record = records[module]
        lines.append(f"| {TITLES[module]} | `{module}` | {record['coverage']['status'] if record else 'MISSING'} | {'1' if record else '0'} |")
    lines += ["", "## Event Summary", ""]
    for module in present:
        record = records[module]
        lines += [f"### {TITLES[module]}", "", f"Module: `{record['module']}`", "", f"Coverage: `{record['coverage']['status']}` ({record['coverage']['observed_bars']}/{record['coverage']['expected_bars']} bars)", ""]
        labels = record.get("labels", {})
        if labels:
            lines += ["**Labels**", "", *[f"- `{key}`: `{value}`" for key, value in labels.items()], ""]
        events = record.get("events", [])
        if events:
            lines += [f"**Events:** {len(events)}", "", "```json", json.dumps(events, indent=2), "```", ""]
        measurements = record.get("measurements", {})
        if measurements:
            lines += ["**Measurements**", "", "| Field | Value |", "|---|---:|"]
            for key, value in measurements.items():
                if isinstance(value, (dict, list)):
                    value = json.dumps(value, sort_keys=True)
                lines.append(f"| `{key}` | {value} |")
            lines.append("")
        if record.get("features"):
            lines += ["**Features**", "", "```json", json.dumps(record["features"], indent=2), "```", ""]
        if record.get("warnings"):
            lines += ["**Warnings**", "", "```json", json.dumps(record["warnings"], indent=2), "```", ""]
    lines += ["## Repository", "", f"Available event records: **{len(present)}/{len(MODULES)}**", "", "This report reads normalized JSON evidence only. It does not rerun scanner logic."]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True)
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parent / "event_data")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = render_report(args.date, read_day(args.repository, args.date))
    output = args.output or args.repository / "reports" / f"{args.date}.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
