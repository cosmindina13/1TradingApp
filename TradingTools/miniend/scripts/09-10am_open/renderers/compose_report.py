"""compose_report.py — ONE 09–10am renderer (V2 Phase D).

Replaces three renderers:
  * `compose_all_days_report.py`   -> chapters 1,2,3,4,5,6,7 (all-days evidence)
  * `compose_secondary_report.py`  -> folded into chapters 2d (London), 3b/3c (legs),
                                      5c (recurrence), 11 (limits)
  * `compose_event_report.py`      -> the `--date` per-session mode (`render_report`)

Shape (the 07–09am rule): **parts = wording, `common.py` = numbers, `ORDER` = order.**
This file is deliberately thin: it loads the evidence once, then joins the chapters.

Output: ONE report, `reports/09-10am.md` — no mirror. Per-session evidence is
read from DuckDB `section_findings`.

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
REPORTS = SECTION / "reports"

# `render_parts/` holds the chapter package; load it as a package, not by file path.
if str(SECTION / "render_parts") not in sys.path:
    sys.path.insert(0, str(SECTION / "render_parts"))
# ``report_parts_v2/common`` imports ``shared.measurements``; ``shared`` lives one
# level above the section, in scripts/. Without this the renderer dies with
# ModuleNotFoundError: No module named 'shared' (pre-existing, not from the merge).
if str(SECTION.parent) not in sys.path:
    sys.path.insert(0, str(SECTION.parent))
# `core.store` (section_findings reads) lives under scripts/core/.
_SCRIPTS = SECTION.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from core.store import read_rows  # noqa: E402

from report_parts_v2 import (  # noqa: E402
    c1_scope, c2_opening, c3_legs, c4_drop, c5_volume, c6_cross, c7_parked,
    c8_consumption, c9_resolution, c10_roster, c11_rules,
)
from report_parts_v2 import common  # noqa: E402

#: THE order. Chapter modules are additive: drop one here to drop it from the report.
#: Chapters 1-7 are the original event chapters; 8-10 are the merged outcomes
#: chapters; 11 is the reading-rules appendix and stays LAST.
ORDER = (
    "c1_scope",
    "c2_opening",
    "c3_legs",
    "c4_drop",
    "c5_volume",
    "c6_cross",
    "c7_parked",
    "c8_consumption",
    "c9_resolution",
    "c10_roster",
    "c11_rules",
)
CHAPTERS = {
    "c1_scope": c1_scope.render,
    "c2_opening": c2_opening.render,
    "c3_legs": c3_legs.render,
    "c4_drop": c4_drop.render,
    "c5_volume": c5_volume.render,
    "c6_cross": c6_cross.render,
    "c7_parked": c7_parked.render,
    "c8_consumption": c8_consumption.render,
    "c9_resolution": c9_resolution.render,
    "c10_roster": c10_roster.render,
    "c11_rules": c11_rules.render,
}

REPORT_NAME = "09-10am.md"

#: per-session mode (former compose_event_report)
SESSION_MODULES = ("0900_0910", "0915_1000", "0919_drop")


def render(bundle: dict[str, Any] | None = None) -> str:
    """The one report: every chapter in ORDER, joined."""
    ctx = bundle if bundle is not None else common.bundle()
    lines: list[str] = []
    for name in ORDER:
        lines += CHAPTERS[name](ctx)
    return "\n".join(lines) + "\n"


def write(report: str, reports_dir: Path = REPORTS, repository: Path | None = None) -> list[Path]:
    """Write the ONE report into `reports_dir`. Returns every path written.

    `repository` is accepted and ignored: per-session evidence now lives in
    DuckDB (`section_findings`), so the old `event_data/reports/` mirror is gone
    — one report, one location.

    The v1 `report_09am_30days_part1/2.md` aliases were REMOVED (2026-11-05, coordinator
    sign-off): one report, one filename. Consumers must read `reports/09-10am.md`.
    """
    del repository  # ignored (kept for call compatibility)
    written: list[Path] = []
    reports_dir.mkdir(parents=True, exist_ok=True)
    primary = reports_dir / REPORT_NAME
    primary.write_text(report, encoding="utf-8")
    written.append(primary)
    return written


# ---------------------------------------------------------------------------
# per-session mode (former compose_event_report.py)
# ---------------------------------------------------------------------------
SECTION_ID = "09-10am_open"

SESSION_TITLES = {
    "0900_0910": "09:00–09:10 Opening",
    "0915_1000": "09:15–10:00 Structure",
    "0919_drop": "09:19 Drop",
}


def read_day(day: str) -> dict[str, Any]:
    """Per-session records straight from DuckDB `section_findings`.

    Returns `{module: payload_dict | None}` — `None` when that (section, tool,
    session_date) row is absent.
    """
    records: dict[str, Any] = {}
    for module in SESSION_MODULES:
        rows = read_rows("section_findings",
                         section_id=SECTION_ID, tool=module, session_date=day)
        if not rows:
            records[module] = None
            continue
        payload = rows[0].get("payload")
        records[module] = json.loads(payload) if isinstance(payload, str) else payload
    return records


def render_report(day: str, records: dict[str, Any]) -> str:
    """Per-session projection. Read-only: it never reruns scanner logic."""
    present = [key for key, record in records.items() if record]
    lines = [
        f"# 09–10am Event Evidence — {day}",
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
    parser.add_argument("--repository", type=Path, default=None,
                        help="DEPRECATED/ignored: evidence now lives in DuckDB "
                             "(section_findings). Kept for backward compatibility.")
    parser.add_argument("--reports-dir", type=Path, default=REPORTS)
    parser.add_argument("--date", help="per-session mode: print one session, write nothing")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if args.date:
        print(render_report(args.date, read_day(args.date)))
        return 0
    report = render()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
        print(args.output)
        return 0
    for path in write(report, args.reports_dir):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
