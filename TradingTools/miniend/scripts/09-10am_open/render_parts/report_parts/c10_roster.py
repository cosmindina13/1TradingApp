"""Chapter 10 — Per-session roster.

One row per usable session, straight from the per-session outcomes evidence
(`ctx["outcome_sessions"]`, i.e. `event_data/normalized/outcomes/<day>.json`).
The 09:00 / 10:00 anchor ladder is LINK-ONLY here: it is owned by the
start-of-hour report, so this chapter duplicates none of its data.

**No arithmetic lives here.** Every value printed is read from the per-session
records; this module only formats (a dash for a field the session does not have).
"""
from __future__ import annotations

from .common import dash_num, dash_text

#: The 09:00 / 10:00 anchor ladder is owned elsewhere.
#: 2026-11-22: pointed at events_general.md, which was merged INTO
#: report_start_of_hour.md (same scanner, same snapshot, duplicate tables).
#: The old path emitted a dead link into every build of this report.
LADDER_OWNER = "../../07-09am_open/reports/report_start_of_hour.md"
#: The visible link label -- was the deleted filename.
LADDER_LABEL = "report_start_of_hour.md"


def _date(record: dict) -> str:
    return str(record.get("session_date") or record["consumption"]["date"])


def render(ctx) -> list[str]:
    records = ctx["outcome_sessions"]
    lines = [
        "",
        "## 10. Per-session roster",
        "",
        "One row per usable session, in date order, read from "
        "`event_data/normalized/outcomes/`. A dash means the field does not exist for that "
        "session (an ungraded wipe, an untimed resolution, or no leg to give back).",
        "",
        "| Date | Consumption | Wipe % | Resolution | Time to resolve (min) | "
        "Give-back (UTC) | Lag from extreme (min) |",
        "|---|---|---:|---|---:|---|---:|",
    ]
    for record in records:
        consumption = record["consumption"]
        resolution = record["resolution"]
        giveback = record["giveback"]
        lines.append(
            "| {date} | {status} | {wipe} | {label} | {timing} | {clock} | {lag} |".format(
                date=_date(record),
                status=dash_text(consumption.get("status")),
                wipe=dash_num(consumption.get("wipe_pct")),
                label=dash_text(resolution.get("label")),
                timing=dash_num(resolution.get("time_to_resolve_min")),
                clock=dash_text(giveback.get("clock_utc")),
                lag=dash_num(giveback.get("lag_from_extreme_min")),
            )
        )
    lines += [
        "",
        "The 09:00 / 10:00 anchor ladder, together with the first-bar UP/DOWN measurement "
        "against those anchors, is owned by the start-of-hour report: "
        f"[{LADDER_LABEL}]({LADDER_OWNER}).",
        "",
    ]
    return lines
