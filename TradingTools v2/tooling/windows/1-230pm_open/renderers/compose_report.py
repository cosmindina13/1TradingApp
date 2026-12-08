"""compose_report.py — ONE 1-230pm renderer (V2 Phase D).

Replaces three renderers:
  * `compose_all_days_report.py`   -> chapters 1,2,3,4,5,6,7 (all-days evidence)
  * `compose_secondary_report.py`  -> folded into chapters 2d (London), 3b/3c (legs),
                                      5c (recurrence), 11 (limits)
  * `compose_event_report.py`      -> the `--date` per-session mode (`render_report`)

Shape (the 07–09am rule): **parts = wording, `common.py` = numbers, `ORDER` = order.**
This file is deliberately thin: it loads the evidence once, then joins the chapters.

Output: ONE report, `reports/1-230pm.md` (+ an `event_data/reports/` mirror).
The old `report_09am_30days_part1.md` / `part2.md` filenames are still written as
LEGACY ALIASES of the same document until the coordinator approves their removal.

    python compose_report.py                 # the one report (+ legacy aliases)
    python compose_report.py --date 2026-08-12   # per-session projection, print only
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SECTION = HERE.parent
REPOSITORY = SECTION / "event_data"
REPORTS = SECTION / "reports"

# `render_parts/` holds the chapter package; load it as a package, not by file path.
if str(SECTION / "render_parts") not in sys.path:
    sys.path.insert(0, str(SECTION / "render_parts"))

from report_parts_v2 import (  # noqa: E402
    c1_scope, c2_opening, c3_legs_phase, c4_drop, c5_volume_spikes,
    c6_cross_event, c7_parked, c8_rules,
)
from report_parts_v2 import common  # noqa: E402

#: THE order. Chapter modules are additive: drop one here to drop it from the report.
#: 8 chapters per the section blueprint; chapters 7 and 8 are mandatory.
ORDER = (
    "c1_scope",
    "c2_opening",
    "c3_legs_phase",
    "c4_drop",
    "c5_volume_spikes",
    "c6_cross_event",
    "c7_parked",
    "c8_rules",
)
CHAPTERS = {
    "c1_scope": c1_scope.render,
    "c2_opening": c2_opening.render,
    "c3_legs_phase": c3_legs_phase.render,
    "c4_drop": c4_drop.render,
    "c5_volume_spikes": c5_volume_spikes.render,
    "c6_cross_event": c6_cross_event.render,
    "c7_parked": c7_parked.render,
    "c8_rules": c8_rules.render,
}

REPORT_NAME = "1-230pm.md"

#: per-session mode (former compose_event_report)
SESSION_MODULES = ("1300_1330", "1330_1400", "1400_1430", "event_length")


def render(repository: Path = REPOSITORY, bundle: dict[str, Any] | None = None) -> str:
    """The one report: every chapter in ORDER, joined."""
    ctx = bundle if bundle is not None else common.bundle(repository)
    lines: list[str] = []
    for name in ORDER:
        lines += CHAPTERS[name](ctx)
    return "\n".join(lines) + "\n"


def write(report: str, reports_dir: Path = REPORTS, repository: Path = REPOSITORY) -> list[Path]:
    """Write the one report + its `event_data/reports/` mirror. Returns every path written.

    The v1 `report_09am_30days_part1/2.md` aliases were REMOVED (2026-11-05, coordinator
    sign-off): one report, one filename. Consumers must read `reports/1-230pm.md`.
    """
    written: list[Path] = []
    for directory in (reports_dir, repository / "reports"):
        directory.mkdir(parents=True, exist_ok=True)
        primary = directory / REPORT_NAME
        primary.write_text(report, encoding="utf-8")
        written.append(primary)
    return written


# ---------------------------------------------------------------------------
# per-session mode (former compose_event_report.py)
# ---------------------------------------------------------------------------
SESSION_TITLES = {
    "1300_1330": "13:00–13:30 Opening",
    "1330_1400": "13:30–14:00",
    "1400_1430": "14:00–14:30",
    "event_length": "Leg length",
}


def read_day(repository: Path, day: str) -> dict[str, Any]:
    records = {}
    for module in SESSION_MODULES:
        path = repository / "normalized" / module / f"{day}.json"
        records[module] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    return records


def render_report(day: str, records: dict[str, Any]) -> str:
    """Per-session projection. Read-only: it never reruns scanner logic."""
    present = [key for key, record in records.items() if record]
    lines = [
        f"# 1-230pm Event Evidence — {day}",
        "",
        "> Per-session projection of the same evidence the section report reads. "
        "Descriptive only; no prediction or trading instruction.",
        "",
        "## Scope & Coverage",
        "",
        "| Event | Module | Coverage | Records |",
        "|---|---|---|---:|",
    ]
    for module in SESSION_MODULES:
        record = records[module]
        lines.append(f"| {SESSION_TITLES[module]} | `{module}` | {record['coverage']['status'] if record else 'MISSING'} | {'1' if record else '0'} |")
    lines += ["", "## Event Summary", ""]
    for module in present:
        record = records[module]
        lines += [f"### {SESSION_TITLES[module]}", "", f"Module: `{record['module']}`", "",
                  f"Coverage: `{record['coverage']['status']}` ({record['coverage']['observed_bars']}/{record['coverage']['expected_bars']} bars)", ""]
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
    lines += ["## Repository", "", f"Available event records: **{len(present)}/{len(SESSION_MODULES)}**", "",
              "This projection reads normalized JSON evidence only. It does not rerun scanner logic."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--reports-dir", type=Path, default=REPORTS)
    parser.add_argument("--date", help="per-session mode: print one session, write nothing")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if args.date:
        print(render_report(args.date, read_day(args.repository, args.date)))
        return 0
    report = render(args.repository)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
        print(args.output)
        return 0
    for path in write(report, args.reports_dir, args.repository):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
