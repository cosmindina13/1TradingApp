"""compose_outcomes.py — the OUTCOMES companion renderer (Phase 2).

Companion to `reports/09-10am.md`: that report stops at phase/leg naming because the
consumption, post-window resolution and give-back measurements have their own stage.
This renderer turns the stage's evidence into prose and writes ONE file,
`reports/09-10am_outcomes.md`. It never touches `09-10am.md` / `09-10am.html`.

Shape (the 07–09am rule): **evidence holds the numbers, this file holds only wording.**
Thin on purpose: load the roll-up + the 17 per-session records once, join the chapters.

**No arithmetic lives here.** Every count, median and percentage printed below is read
from `findings/outcomes_0910.json`. Formatting (`HH:MM`, an integer, a `%` sign) is
allowed; summing, averaging and dividing are not, so a "rate" is always written as
`count of denominator` rather than a computed percentage.

Evidence (read-only):
  * `findings/outcomes_0910.json`                     — cross-session roll-up
  * `event_data/normalized/outcomes/<day>.json`       — one record per usable session

    python compose_outcomes.py                       # writes reports/09-10am_outcomes.md
    python compose_outcomes.py --output /tmp/out.md  # write one explicit file instead
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SECTION = HERE.parent
REPOSITORY = SECTION / "event_data"
REPORTS = SECTION / "reports"
FINDINGS = SECTION / "findings" / "outcomes_0910.json"

REPORT_NAME = "09-10am_outcomes.md"

#: The 09:00 / 10:00 anchor ladder is owned elsewhere (chapter 4 is link-only).
LADDER_OWNER = "../../07-09am_open/reports/report_start_of_hour_all_sections.md"

DASH = "—"


# ---------------------------------------------------------------------------
# evidence loading
# ---------------------------------------------------------------------------
def load_evidence() -> dict[str, Any]:
    """The cross-session roll-up: population, constants, and every summary block."""
    return json.loads(FINDINGS.read_text(encoding="utf-8"))


def load_sessions(repository: Path = REPOSITORY) -> list[dict[str, Any]]:
    """The per-session records, sorted by session date (one file per usable session)."""
    folder = repository / "normalized" / "outcomes"
    records = [json.loads(path.read_text(encoding="utf-8"))
               for path in sorted(folder.glob("*.json"))]
    return sorted(records, key=lambda record: record.get("session_date")
                  or record["consumption"]["date"])


# ---------------------------------------------------------------------------
# formatting only — never arithmetic
# ---------------------------------------------------------------------------
def _text(value: Any) -> str:
    """Print an evidence value, `—` for a missing one."""
    return DASH if value is None else str(value)


def _num(value: Any) -> str:
    """Print a numeric evidence value without inventing precision."""
    return DASH if value is None else f"{value:g}"


def _pct1(value: Any) -> str:
    """Print a percentage with the one decimal the evidence carries (`100.0`)."""
    return DASH if value is None else f"{value:.1f}"


def _date(record: dict[str, Any]) -> str:
    return str(record.get("session_date") or record["consumption"]["date"])


# ---------------------------------------------------------------------------
# chapters
# ---------------------------------------------------------------------------
def chapter_consumption(evidence: dict[str, Any]) -> list[str]:
    """Ch. 1 — extends `09-10am.md` ch. 3 (Legs & Phase)."""
    consumption = evidence["summary"]["consumption"]
    graded = consumption["n_graded"]
    usable = consumption["n_sessions"]
    counts = consumption["status_counts"]
    ungraded = consumption.get("ungraded") or []
    search = evidence["windows_utc"]["search"]
    peak = evidence["windows_utc"]["peak"]

    lines = [
        "## 1. Consumption — did the wide move get given back?",
        "",
        "This chapter extends chapter 3 (Legs & Phase) of `09-10am.md`: that chapter names "
        "the phase and the leg, this one grades whether the wide move was given back inside "
        "the scan window. The grade is the shared `shared/consumption.py` one — HELD below "
        f"{_num(evidence['constants']['notable_pct'])} %, PARTIAL from "
        f"{_num(evidence['constants']['notable_pct'])} % up to "
        f"{_num(evidence['constants']['full_pct'])} %, FULL at or above "
        f"{_num(evidence['constants']['full_pct'])} % of the wide move.",
        "",
        "| Consumption label | Sessions graded (n = " + str(graded) + ") |",
        "|---|---:|",
    ]
    for label in ("HELD", "PARTIAL", "FULL"):
        count = counts.get(label)
        lines.append(f"| {label} | {_text(count)} |")
    lines += [
        "",
        f"HELD: {_text(counts.get('HELD'))} of {graded} graded sessions "
        f"({usable} usable sessions in total). "
        f"PARTIAL: {_text(counts.get('PARTIAL'))} of {graded} graded sessions "
        f"({usable} usable sessions in total). "
        f"FULL: {_text(counts.get('FULL'))} of {graded} graded sessions "
        f"({usable} usable sessions in total).",
        "",
        f"In other words {graded} of the {usable} usable sessions could be graded at all; "
        "the rest are listed next rather than silently dropped from the population.",
        "",
        f"Window caution: consumption searches {search[0]}–{search[1]}, while chapter 2's "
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
    return lines


def chapter_resolution(evidence: dict[str, Any]) -> list[str]:
    """Ch. 2 — post-window resolution past 09:35 (algorithm B, in prose)."""
    resolution = evidence["summary"]["resolution"]
    usable = resolution["n_sessions"]
    counts = resolution["status_counts"]
    no_peak_pct = evidence["constants"]["no_peak_min_pct"]
    peak = evidence["windows_utc"]["peak"]
    post = evidence["windows_utc"]["post_window"]

    lines = [
        "## 2. Post-window resolution past 09:35",
        "",
        f"Origin is the open of the first bar at or after {peak[0]}. Across the peak window "
        f"{peak[0]}–{peak[1]} the larger of the up excursion (highest high minus origin) and "
        f"the down excursion (origin minus lowest low) picks the leg; if that larger "
        f"excursion is under {no_peak_pct:g} % of the origin the session is NO_PEAK, with no "
        "extreme and no timing. For an UP leg the first post-window bar that closes at or "
        "below the origin is RESOLVED_DOWN, and the first that trades above the leg extreme "
        "is RESOLVED_UP; whichever arrives first wins. A DOWN leg is mirrored. If neither "
        f"happens between {post[0]} and {post[1]} the session is CHOPPED.",
        "",
        "| Resolution label | Sessions (n = " + str(usable) + ") |",
        "|---|---:|",
    ]
    for label in ("RESOLVED_DOWN", "RESOLVED_UP", "CHOPPED", "NO_PEAK"):
        lines.append(f"| {label} | {_text(counts.get(label))} |")
    lines += [
        "",
        f"RESOLVED_DOWN: {_text(counts.get('RESOLVED_DOWN'))} of {usable} sessions. "
        f"RESOLVED_UP: {_text(counts.get('RESOLVED_UP'))} of {usable} sessions. "
        f"CHOPPED: {_text(counts.get('CHOPPED'))} of {usable} sessions. "
        f"NO_PEAK: {_text(counts.get('NO_PEAK'))} of {usable} sessions.",
        "",
        f"Timing exists only for sessions that actually resolved: "
        f"{_text(resolution.get('n_timed'))} of {usable} sessions carry a time, and the "
        f"median time to resolve for those {_text(resolution.get('n_timed'))} sessions is "
        f"{_num(resolution.get('median_time_to_resolve_min'))} minutes after {post[0]}. "
        "CHOPPED and NO_PEAK sessions are uncounted in that median by construction.",
        "",
    ]
    return lines


def chapter_giveback(evidence: dict[str, Any]) -> list[str]:
    """Ch. 3 — give-back timing, denominators stated."""
    giveback = evidence["summary"]["giveback"]
    with_leg = giveback["n_with_leg"]
    usable = evidence["population"]["n_sessions"]

    return [
        "## 3. Give-back timing",
        "",
        "For every session with a leg, the give-back print is the furthest retrace against "
        "the leg after the peak window: the lowest low for an UP leg, the highest high for a "
        "DOWN leg, first bar achieving it. Only NO_PEAK sessions are excluded from this "
        f"measurement, which leaves {with_leg} of {usable} usable sessions as the "
        "denominator.",
        "",
        f"The median give-back clock time is {_text(giveback.get('median_clock_utc'))} UTC, "
        f"measured across the {with_leg} sessions with a leg. That figure is a median of "
        "minute-of-day across those sessions, not one session's turn — it says where the "
        "middle give-back print lands on the clock, not what any single day did.",
        "",
        f"The median lag from the leg extreme to the give-back print is "
        f"{_num(giveback.get('median_lag_min'))} minutes, again over the {with_leg} sessions "
        "with a leg. Extreme-relative lag and clock time answer different questions: a late "
        "clock can still sit close to the extreme, and an early clock can sit far from it.",
        "",
    ]


def chapter_ladder() -> list[str]:
    """Ch. 4 — LINK-ONLY. No rate, therefore no denominator, and it says so."""
    return [
        "## 4. Anchor ladder 09:00 / 10:00 (link-only)",
        "",
        f"The 09:00 and 10:00 anchor ladder, together with the first-bar UP/DOWN "
        f"measurement against those anchors, is owned by the start-of-hour report: "
        f"[report_start_of_hour_all_sections.md]({LADDER_OWNER}).",
        "",
        "It is deliberately NOT re-derived here. This chapter publishes no rate and no "
        "denominator at all — not a zero, not an unavailable marker, simply nothing — "
        "because the measurement already lives at the path above and a second copy would "
        "be a second source of truth. Read the owner file for the ladder and the first-bar "
        "direction; read this report for consumption, resolution and give-back only.",
        "",
    ]


def chapter_roster(records: list[dict[str, Any]]) -> list[str]:
    """Ch. 5 — one row per usable session, straight from the per-session evidence."""
    lines = [
        "## 5. Per-session roster",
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
                status=_text(consumption.get("status")),
                wipe=_num(consumption.get("wipe_pct")),
                label=_text(resolution.get("label")),
                timing=_num(resolution.get("time_to_resolve_min")),
                clock=_text(giveback.get("clock_utc")),
                lag=_num(giveback.get("lag_from_extreme_min")),
            )
        )
    lines.append("")
    return lines


def closing(evidence: dict[str, Any]) -> list[str]:
    usable = evidence["population"]["n_sessions"]
    return [
        "---",
        "",
        f"Evidence: `findings/outcomes_0910.json` plus "
        f"`event_data/normalized/outcomes/` (one record per session). Population: "
        f"{usable} usable NQ sessions, UTC throughout. This is descriptive measurement of "
        "what the sessions did — not a trading signal, and not a forecast.",
        "",
    ]


# ---------------------------------------------------------------------------
# public API (run_section.render_one() calls this shape generically)
# ---------------------------------------------------------------------------
def render(repository: Path = REPOSITORY) -> str:
    """The companion report: provenance line, five chapters, closing note."""
    evidence = load_evidence()
    records = load_sessions(repository)
    population = evidence["population"]
    generated = evidence.get("generated_at_utc", "")

    lines = [
        "# 09–10am OUTCOMES — companion report",
        "",
        f"> {population['n_sessions']} usable sessions, UTC, evidence = "
        "findings/outcomes_0910.json + event_data/normalized/outcomes/ "
        f"(instrument {evidence.get('instrument', 'NQ')}, generated {generated}).",
        "",
        "Companion to `09-10am.md`, not a replacement: the eight chapters there carry the "
        "event structure, these five carry its outcomes. Every figure below is read from "
        "the staged evidence; nothing is recomputed in the renderer.",
        "",
    ]
    lines += chapter_consumption(evidence)
    lines += chapter_resolution(evidence)
    lines += chapter_giveback(evidence)
    lines += chapter_ladder()
    lines += chapter_roster(records)
    lines += closing(evidence)
    return "\n".join(lines) + "\n"


def write(report: str, reports_dir: Path = REPORTS,
          repository: Path = REPOSITORY) -> list[Path]:
    """Write ONLY `reports_dir/09-10am_outcomes.md`. Never `09-10am.md`/`.html`."""
    del repository  # the companion report has no event_data/ mirror
    reports_dir.mkdir(parents=True, exist_ok=True)
    path = reports_dir / REPORT_NAME
    path.write_text(report, encoding="utf-8")
    return [path]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--reports-dir", type=Path, default=REPORTS)
    parser.add_argument("--output", type=Path,
                        help=f"write this file instead of reports/{REPORT_NAME}")
    args = parser.parse_args(argv)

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
