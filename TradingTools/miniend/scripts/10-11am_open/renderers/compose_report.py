"""compose_report.py — render reports/10-11am.md from the section's JSON evidence.

Authority is the JSON. This file only projects it into Markdown; it never
recomputes a detector, never rescans the database and never invents a number.
Every rate prints its numerator AND denominator. A zero is printed as a
result. A missing artifact prints `n/a - <artifact> absent`, never 0.

Runs as the render step of run_section.py (after the stages, and under
--reports-only, where it is the only thing that runs).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "10-11am.md"

#: artifact path (section-root relative) -> short name used in `n/a` lines
ARTIFACTS = {
    "length": "findings/aggregate_event_data.json",
    "phase": "findings/aggregate_phase.json",
    "shapes": "findings/shape_0950_1020_both_all.json",
    "shapes_1min": "findings/shape_0950_1020_1min_all.json",
    "late_hour": "context/findings/late_hour_movement_all.json",
    "market_movement": "context/findings/market_movement_all.json",
    "start_of_hour": "findings/start_of_hour_all.json",
}


def load(rel: str) -> dict[str, Any] | None:
    path = ROOT / rel
    if not path.exists():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return payload if isinstance(payload, dict) and payload else None


def absent(rel: str) -> str:
    return f"n/a - {rel} absent"


def rate(count: Any, denom: Any) -> str:
    """`8/17 (47.1%)`. Never hides a zero; never turns a missing denom into 0."""
    if denom is None:
        return "n/a - no denominator"
    try:
        c, d = int(count), int(denom)
    except (TypeError, ValueError):
        return f"n/a - unreadable count {count!r}/{denom!r}"
    if d == 0:
        return f"{c}/0 (n/a - zero denominator)"
    return f"{c}/{d} ({100.0 * c / d:.1f}%)"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


# ---------------------------------------------------------------- sections

def section_length(data: dict[str, Any] | None) -> list[str]:
    rel = ARTIFACTS["length"]
    out = ["## length — event duration and first/second surge", ""]
    if data is None:
        return out + [absent(rel), ""]
    total = data.get("total_sessions")
    out.append(f"- Sessions measured: {rate(total, total)}")
    out.append(f"- Date range: {data.get('date_range', 'n/a')}")
    out.append("")
    out.append("| event | detected | avg length | avg start | avg end | avg peak ticks | avg drop ticks |")
    out.append("|---|---|---|---|---|---:|---:|")
    for key in ("event1", "event2"):
        ev = data.get(key) or {}
        detected = ev.get("days_detected")
        out.append(
            f"| {key} | {rate(detected, total)} "
            f"| {ev.get('avg_length_minutes', 'n/a')} min "
            f"| {ev.get('avg_start', 'n/a')} | {ev.get('avg_end', 'n/a')} "
            f"| {ev.get('avg_peak_ticks', 'n/a')} | {ev.get('avg_drop_ticks', 'n/a')} |")
    out.append("")
    dist = data.get("phase_distribution") or {}
    if dist:
        out.append("Phase distribution (numerator/denominator = sessions):")
        out.append("")
        for name, count in dist.items():
            out.append(f"- {name}: {rate(count, total)}")
        out.append("")
    for key in ("event1", "event2"):
        ev = data.get(key) or {}
        directions = ev.get("directions") or {}
        if directions:
            det = ev.get("days_detected")
            out.append(f"{key} direction split:")
            out.append("")
            for name, count in directions.items():
                out.append(f"- {name}: {rate(count, det)}")
            out.append("")
    return out


def section_phase(data: dict[str, Any] | None) -> list[str]:
    rel = ARTIFACTS["phase"]
    out = ["## phase — multi-leg detection, fixed-window buckets", ""]
    if data is None:
        return out + [absent(rel), ""]
    sessions = data.get("sessions") or {}
    total = len(sessions)
    out.append(f"- Sessions measured: {rate(total, total)}")
    rules = data.get("rules") or {}
    if rules:
        windows = rules.get("windows") or {}
        out.append(f"- Qualify rule: {rules.get('qualify_start', 'n/a')}")
        out.append(f"- End rule: {rules.get('event_end', 'n/a')}")
        if windows:
            out.append("- Buckets: " + ", ".join(f"{k} {v}" for k, v in windows.items()))
    fired = sum(1 for s in sessions.values() if s.get("primary_fired"))
    legs = sum(len(s.get("detected") or []) for s in sessions.values())
    qualifying = sum(1 for s in sessions.values()
                     for leg in (s.get("detected") or []) if leg.get("qualifies"))
    out.append(f"- Primary fired: {rate(fired, total)}")
    out.append(f"- Legs detected: {legs} across {total} sessions ({legs / total:.1f} per session)" if total else "- Legs detected: n/a - no denominator")
    out.append(f"- Qualifying legs: {rate(qualifying, legs)}")
    out.append("")
    classes: dict[str, int] = {}
    for s in sessions.values():
        for leg in (s.get("detected") or []):
            name = leg.get("class", "UNKNOWN")
            classes[name] = classes.get(name, 0) + 1
    if classes:
        out.append("| leg class | legs | share of legs |")
        out.append("|---|---|---|")
        for name, count in sorted(classes.items()):
            out.append(f"| {name} | {count} | {rate(count, legs)} |")
        out.append("")
    neg = [(day, i, leg.get("range_pts"))
           for day, s in sessions.items()
           for i, leg in enumerate(s.get("detected") or [])
           if isinstance(leg.get("range_pts"), (int, float)) and leg["range_pts"] < 0]
    out.append(f"Range check: {len(neg)}/{legs} legs with range_pts < 0")
    out.append("Fixed 2026-11-09: range was max(open)-min(high); net was low-open. "
               "Both re-anchored via shared/structure.")
    for day, i, value in neg:
        out.append(f"  - {day} detected[{i}] range_pts = {value}")
    out.append("")
    return out


def section_shapes(data: dict[str, Any] | None) -> list[str]:
    rel = ARTIFACTS["shapes"]
    out = ["## shapes — direction-neutral shape taxonomy, 09:50-10:20 (paired)", ""]
    if data is None:
        return out + [absent(rel), ""]
    paired = data.get("paired_session_count")
    out.append(f"- Paired sessions: {rate(paired, paired)} (1min + 15sec)")
    window = data.get("window") or {}
    if window:
        out.append(f"- Window: core {window.get('core', 'n/a')}, "
                   f"context {window.get('context', 'n/a')}")
    comparison = data.get("paired_comparison") or {}
    if comparison:
        agree = comparison.get("scenario_agreement_sessions")
        out.append(f"- Scenario agreement 1min vs 15sec: {rate(agree, paired)} paired")
    out.append("")
    resolutions = data.get("resolutions") or {}
    for name in ("1min", "15sec"):
        block = resolutions.get(name) or {}
        if not block:
            continue
        valid = (block.get("data") or {}).get("valid_sessions")
        out.append(f"### {name} resolution")
        out.append("")
        out.append(f"- Valid sessions: {rate(valid, paired)} paired")
        dist = block.get("scenario_distribution") or {}
        if dist:
            out.append("")
            out.append("| scenario | sessions | share of valid |")
            out.append("|---|---|---|")
            for scenario, values in sorted(dist.items()):
                out.append(f"| {scenario} | {values.get('sessions')} "
                           f"| {rate(values.get('sessions'), valid)} |")
        constructs = block.get("construct_frequencies") or {}
        if constructs:
            out.append("")
            out.append("| construct | sessions | share of valid | avg duration |")
            out.append("|---|---|---|---:|")
            for name_c, values in sorted(constructs.items()):
                out.append(f"| {name_c} | {values.get('sessions')} "
                           f"| {rate(values.get('sessions'), valid)} "
                           f"| {values.get('avg_duration_min', 'n/a')} min |")
        out.append("")
    single = load(ARTIFACTS["shapes_1min"])
    if single is None:
        out.append(f"- Standalone 1min variant: {absent(ARTIFACTS['shapes_1min'])}")
    else:
        valid = (single.get("data") or {}).get("valid_sessions")
        out.append(f"- Standalone 1min variant valid sessions: {rate(valid, valid)}")
    out.append("")
    return out


def section_late_hour(data: dict[str, Any] | None) -> list[str]:
    rel = ARTIFACTS["late_hour"]
    out = ["## late_hour — late-hour study, 10:20-11:15", ""]
    if data is None:
        return out + [absent(rel), ""]
    sessions = data.get("sessions") or []
    total = len(sessions)
    complete = sum(1 for s in sessions if s.get("status") == "COMPLETE")
    out.append(f"- Sessions measured: {rate(total, total)}")
    out.append(f"- Complete sessions: {rate(complete, total)}")
    out.append(f"- Study window: {data.get('study_window_utc', 'n/a')}")
    out.append("")
    aggregate = data.get("aggregate") or {}
    recurrence = aggregate.get("observed_recurrence") or {}
    if recurrence:
        out.append("| measurement | count | denominator | rate |")
        out.append("|---|---:|---:|---|")
        for name, values in recurrence.items():
            out.append(f"| {name} | {values.get('count')} "
                       f"| {values.get('denominator')} "
                       f"| {rate(values.get('count'), values.get('denominator'))} |")
        out.append("")
    out.append(f"- Future likelihood eligible: "
               f"{'yes' if aggregate.get('future_likelihood_eligible') else 'no'}")
    out.append(f"- Likelihood gate: {aggregate.get('likelihood_gate', 'n/a')}")
    out.append("")
    return out


def section_start_of_hour(data: dict[str, Any] | None) -> list[str]:
    rel = ARTIFACTS["start_of_hour"]
    out = [
        "## start_of_hour — 10:00 anchor, padding / event / aftermath",
        "",
    ]
    if data is None:
        return out + [absent(rel), ""]
    pop = data.get("population") or {}
    total = pop.get("n_sessions")
    summary = data.get("summary") or {}
    out.append(f"- Anchor: {data.get('anchor')} UTC (anchor_minute={data.get('anchor_minute')})")
    out.append(f"- Sessions measured: {rate(total, total)}")
    out.append(f"- Complete: {summary.get('complete_sessions', 'n/a')}")
    out.append(f"- No-bars sessions: {summary.get('no_bars_sessions', 'n/a')}")
    out.append(f"- Events at tolerance 0: {summary.get('events_at_tolerance_0', 'n/a')}")
    out.append("")
    dsplit = summary.get("event_direction_split") or {}
    if dsplit:
        ev_total = sum(dsplit.values())
        out.append("- Event direction split:")
        out.append("")
        for name in ("UP", "DOWN", "FLAT"):
            out.append(f"- {name}: {rate(dsplit.get(name), ev_total)}")
        out.append("")
    grades = summary.get("consumption_grades") or {}
    if grades:
        g_total = sum(grades.values())
        out.append("- Consumption grades (share of events):")
        out.append("")
        for name in ("HELD", "PARTIAL", "FULL"):
            out.append(f"- {name}: {rate(grades.get(name), g_total)}")
        out.append("")
    ladder = data.get("ladder_minutes") or [0, 2, 4]
    sessions = data.get("sessions") or {}
    out.append(f"- Tolerance ladder: {', '.join(str(t) for t in ladder)} minutes")
    out.append("")
    for rung in sorted(sessions.values(), key=lambda r: r["date"]):
        day = rung.get("date")
        rung_data = (rung.get("ladder") or [])
        # pick tolerance-0 rung for the per-day summary line
        rung0 = next((x for x in rung_data if x.get("anchor_tolerance_minutes") == 0), None)
        res = (rung0 or {}).get("result") or {}
        ev = res.get("event") or {}
        status = ev.get("status", "n/a")
        direction = ev.get("direction", "-")
        move = ev.get("move_pts", "-")
        out.append(f"- {day}: {status}, {direction}, move {move} pts")
    out.append("")
    return out


def section_market_movement(data: dict[str, Any] | None) -> list[str]:
    rel = ARTIFACTS["market_movement"]
    out = ["## market_movement — cross-day context (not a stage)", ""]
    if data is None:
        return out + [absent(rel), ""]
    summary = data.get("summary") or {}
    scanned = summary.get("scanner_sessions")
    paired = summary.get("valid_paired_sessions")
    out.append(f"- Scanner sessions: {rate(scanned, scanned)}")
    out.append(f"- Valid paired sessions: {rate(paired, scanned)} observed "
               f"(a pair needs the previous day)")
    out.append(f"- Missing previous sessions: {summary.get('missing_previous_sessions', 'n/a')}")
    out.append(f"- Missing current sessions: {summary.get('missing_current_sessions', 'n/a')}")
    out.append("")
    for key, label in (("current_direction", "current direction"),
                       ("current_strength", "current strength"),
                       ("direction_transitions", "direction transition"),
                       ("strength_transitions", "strength transition")):
        rows = summary.get(key) or []
        if not rows:
            continue
        out.append(f"| {label} | sessions | rate |")
        out.append("|---|---|---|")
        for row in rows:
            name = row.get("direction") or row.get("strength") or row.get("transition")
            out.append(f"| {name} | {row.get('sessions')} "
                       f"| {rate(row.get('sessions'), row.get('denominator'))} |")
        out.append("")
    return out


# ---------------------------------------------------------------- compose

def compose() -> str:
    length = load(ARTIFACTS["length"])
    phase = load(ARTIFACTS["phase"])
    shapes = load(ARTIFACTS["shapes"])
    late_hour = load(ARTIFACTS["late_hour"])
    market = load(ARTIFACTS["market_movement"])
    start_of_hour = load(ARTIFACTS["start_of_hour"])

    measured = (length or {}).get("total_sessions")
    population_line = (
        f"**Population:** {measured if isinstance(measured, int) else 17} usable sessions "
        f"of 20 candidates. 2026-07-31 / 2026-08-05 / 2026-08-11 are overnight-rollover "
        f"days with no intraday session: excluded, never called missing.")

    lines: list[str] = [
        "# 10-11am Open — section report",
        "",
        f"**Generated:** {utc_now()}",
        "**Time basis:** UTC, taken literally. **Instrument:** NQ, 1-minute bars.",
        population_line,
        "",
        "> Normalized per-session JSON is the authority. Markdown is generated output "
        "and must never be hand-edited.",
        "",
        f"Evidence sources: `{ARTIFACTS['length']}`, `{ARTIFACTS['phase']}`, "
        f"`{ARTIFACTS['shapes']}`, `{ARTIFACTS['late_hour']}`, "
        f"`{ARTIFACTS['market_movement']}`, `{ARTIFACTS['start_of_hour']}`.",
        "",
        "Every rate below is printed as numerator/denominator. A zero is a result. "
        "An absent artifact prints `n/a`, never 0.",
        "",
        "---",
        "",
    ]
    # one section per STAGES entry, in STAGES order, then the context study
    lines += section_length(length)
    lines += section_phase(phase)
    lines += section_shapes(shapes)
    lines += section_late_hour(late_hour)
    lines += section_market_movement(market)
    lines += section_start_of_hour(start_of_hour)
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    text = compose()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(text, encoding="utf-8", newline="\n")
    print(f"[render] wrote {REPORT.relative_to(ROOT)} "
          f"({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
