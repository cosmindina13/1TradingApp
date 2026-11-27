"""Chapter 8 — Consumption: did the wide move get given back?

Extends chapter 3 (Legs & Phase): that chapter names the phase and the leg, this
one grades whether the wide move was given back inside the scan window.

**No arithmetic lives here.** Every count, median and percentage printed below is
read from `findings/outcomes_0910.json` (`ctx["outcomes"]`). Formatting (`HH:MM`,
an integer, a `%` sign) is allowed; summing, averaging and dividing are not, so a
"rate" is always written as `count of denominator` rather than a computed
percentage. Give-back timing is measured in the evidence (`summary.giveback`) but
has no verdict yet, so this chapter prints no give-back table.
"""
from __future__ import annotations

from .common import dash_num, dash_text


def render(ctx) -> list[str]:
    evidence = ctx["outcomes"]
    consumption = evidence["summary"]["consumption"]
    graded = consumption["n_graded"]
    usable = consumption["n_sessions"]
    counts = consumption["status_counts"]
    ungraded = consumption.get("ungraded") or []
    search = evidence["windows_utc"]["search"]
    peak = evidence["windows_utc"]["peak"]

    lines = [
        "",
        "## 8. Consumption — did the wide move get given back?",
        "",
        "This chapter extends chapter 3 (Legs & Phase) of `09-10am.md`: that chapter names "
        "the phase and the leg, this one grades whether the wide move was given back inside "
        "the scan window. The grade is the shared `shared/consumption.py` one — HELD below "
        f"{dash_num(evidence['constants']['notable_pct'])} %, PARTIAL from "
        f"{dash_num(evidence['constants']['notable_pct'])} % up to "
        f"{dash_num(evidence['constants']['full_pct'])} %, FULL at or above "
        f"{dash_num(evidence['constants']['full_pct'])} % of the wide move.",
        "",
        "| Consumption label | Sessions graded (n = " + str(graded) + ") |",
        "|---|---:|",
    ]
    for label in ("HELD", "PARTIAL", "FULL"):
        count = counts.get(label)
        lines.append(f"| {label} | {dash_text(count)} |")
    lines += [
        "",
        f"HELD: {dash_text(counts.get('HELD'))} of {graded} graded sessions "
        f"({usable} usable sessions in total). "
        f"PARTIAL: {dash_text(counts.get('PARTIAL'))} of {graded} graded sessions "
        f"({usable} usable sessions in total). "
        f"FULL: {dash_text(counts.get('FULL'))} of {graded} graded sessions "
        f"({usable} usable sessions in total).",
        "",
        f"In other words {graded} of the {usable} usable sessions could be graded at all; "
        "the rest are listed next rather than silently dropped from the population.",
        "",
        f"Window caution: consumption searches {search[0]}–{search[1]}, while chapter 9's "
        f"peak window ends at {peak[1]}, so a session can carry a consumption grade here "
        "and still be NO_PEAK there (2026-08-17 is the one instance: its leg peaks after "
        f"{peak[1]}).",
        "",
    ]
    if ungraded:
        listed = "; ".join(f"{item['date']} — {item['status']}" for item in ungraded)
        lines += [f"Ungraded sessions, kept visible: {listed}.", ""]
    else:
        lines += ["Ungraded sessions: none.", ""]
    lines += [
        "Give-back timing is measured in the evidence (`summary.giveback`) but has no "
        "verdict yet, so no table is printed here.",
        "",
    ]
    return lines
