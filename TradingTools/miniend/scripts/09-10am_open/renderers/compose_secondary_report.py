"""Compose the all-available-days secondary-analyzer report for 09–10am."""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

SECTION = Path(__file__).resolve().parent
REPOSITORY = SECTION / "event_data"

MODULES = ("event_length", "phase", "london_open")
TITLES = {
    "event_length": "Sustained legs (09:00–10:00 UTC)",
    "phase": "Phase classifier (08:45–10:00 UTC)",
    "london_open": "London-open engine (08:45–09:15 UTC)",
}
WINDOWS = {
    "event_length": "09:00–10:00",
    "phase": "08:45–10:00",
    "london_open": "08:45–09:15",
}


def pct(count: int, denominator: int) -> str:
    return f"{count / denominator * 100:.1f}%" if denominator else "n/a"


def stats(values: list[float]) -> str:
    if not values:
        return "n/a"
    return (f"mean {statistics.mean(values):.1f} / median {statistics.median(values):.1f} "
            f"/ min {min(values):.1f} / max {max(values):.1f}")


def load(module: str) -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((REPOSITORY / "normalized" / module).glob("*.json"))]


def render() -> str:
    lines = [
        "# 09–10am All-Available-Days — Secondary Analyzers",
        "",
        "> Companion report for the three secondary analyzers. Each has its own declared UTC window,",
        "> so its valid denominator is independent of the four primary 09–10am detectors.",
        "",
        "## Coverage and valid denominators",
        "",
        "Repository module keys are shown so each section maps back to `event_data/normalized/<module>/`.",
        "",
        "| Analyzer | Module key | Declared window UTC | Candidate dates | Complete | Missing/partial | Valid denominator |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    data = {module: load(module) for module in MODULES}
    complete = {m: [r for r in data[m] if r.get("coverage", {}).get("status") == "COMPLETE"] for m in MODULES}
    for module in MODULES:
        lines.append(f"| {TITLES[module]} | `{module}` | {WINDOWS[module]} | {len(data[module])} | {len(complete[module])} | "
                     f"{len(data[module]) - len(complete[module])} | {len(complete[module])} |")

    # event_length
    legs = complete["event_length"]
    lines += ["", "## Sustained legs — measurement evidence", "", "A leg qualifies at 15+ ticks from the 09:00 baseline with 3+ consecutive bars.", ""]
    phases = Counter(r.get("labels", {}).get("phase", "UNKNOWN") for r in legs)
    lines += ["| Phase | Count | Rate |", "|---|---:|---:|"]
    for label, count in phases.most_common():
        lines.append(f"| `{label}` | {count} | {pct(count, len(legs))} |")
    all_legs = [e for r in legs for e in r.get("events", [])]
    durations = [float(e["length_minutes"]) for e in all_legs if "length_minutes" in e]
    peak_ratio = [float(r.get("measurements", {}).get("volume_ratio_peak_to_avg")) for r in legs
                  if isinstance(r.get("measurements", {}).get("volume_ratio_peak_to_avg"), (int, float))]
    lines += ["", f"- Detected legs: **{len(all_legs)}** across **{len(legs)}** sessions ({pct(len(all_legs), len(legs))} per session)",
              f"- Leg duration (minutes): {stats(durations)}",
              f"- Peak-to-average volume ratio: {stats(peak_ratio)}"]
    directions = Counter(e.get("direction", "UNKNOWN") for e in all_legs)
    lines.append(f"- Leg direction: {dict(directions)}")

    # phase
    phase_records = complete["phase"]
    phase_legs = [e for r in phase_records for e in r.get("events", [])]
    lines += ["", "## Phase classifier — structural evidence", "", "Legs qualify at 20+ ticks net across 3+ same-direction bars; split only on 3 opposite bars.", ""]
    primary_phase = Counter(r.get("labels", {}).get("primary_phase", "NONE") for r in phase_records)
    lines += ["Primary phase fired (first non-ignored leg class per session)", "", "| Primary phase | Count | Rate |", "|---|---:|---:|"]
    for label, count in primary_phase.most_common():
        lines.append(f"| `{label}` | {count} | {pct(count, len(phase_records))} |")
    leg_counts = Counter(e.get("class", "UNKNOWN") for e in phase_legs if not e.get("_ignored_by_priority"))
    lines += ["", "| Leg class | Legs | Sessions holding it |", "|---|---:|---:|"]
    sessions_per_class = Counter()
    for record in phase_records:
        for name, count in (record.get("labels", {}).get("phase_leg_classes") or {}).items():
            if count:
                sessions_per_class[name] += 1
    for label, count in leg_counts.most_common():
        lines.append(f"| `{label}` | {count} | {sessions_per_class.get(label, 0)} |")
    phase_dur = [float(e["duration_min"]) for e in phase_legs if "duration_min" in e]
    phase_range = [float(e["range_pts"]) for e in phase_legs if "range_pts" in e]
    lines += ["", f"- Legs detected: **{len(phase_legs)}**", f"- Leg duration (minutes): {stats(phase_dur)}",
              f"- Leg range (points): {stats(phase_range)}",
              f"- Sessions where EARLY_LEG/LATE_LEG fired: {pct(sum(1 for r in phase_records if r.get('measurements', {}).get('primary_fired')), len(phase_records))}",
              "- Note: a session may hold several legs of the same class, because the classifier buckets legs by start time rather than by window exclusivity. Class counts above are therefore leg counts, not window counts."]

    # london_open
    london = complete["london_open"]
    with_peak = [r for r in london if r.get("labels", {}).get("london_open_peak_detected")]
    sell_ended = [r for r in london if r.get("labels", {}).get("sell_event_ended")]
    confirmed = [r for r in london if r.get("labels", {}).get("event_confirmed")]
    no_peak = [r for r in london if (r.get("measurements") or {}).get("error")]
    peak_times = Counter((r.get("measurements") or {}).get("peak_ts", "??")[:5] for r in with_peak)
    sell_times = Counter(
        str((r.get("measurements", {}).get("sell") or {}).get("bar_utc", ""))[11:16]
        for r in sell_ended
    )
    resolutions = sorted({r.get("resolution", "unknown") for r in london})
    expected_bars = london[0].get("coverage", {}).get("expected_bars") if london else None
    lines += ["", "## London-open engine — detection evidence", "",
              f"Engine run at {', '.join(resolutions)} bars"
              + (f" ({expected_bars} bars per session)." if expected_bars else "."),
              "A completed London-open event requires a post-09:00 peak PLUS a sell scan that",
              "terminates. Peak is anchored to the 08:45–09:15 opening window; the sell scan",
              "runs to 09:35 so a fade starting after 09:15 is not truncated.", ""]
    lines += [f"- Sessions with a post-open peak: **{len(with_peak)} ({pct(len(with_peak), len(london))})**",
              f"- Sessions with a sell bar AND a terminated event: **{len(sell_ended)} ({pct(len(sell_ended), len(london))})**",
              f"- Sessions with a fully confirmed event (peak + terminated sell): **{len(confirmed)} ({pct(len(confirmed), len(london))})**",
              f"- Sessions with no post-open peak: **{len(no_peak)}**",
              "", "### Post-open peak timing", "", "| Peak minute (UTC) | Sessions |", "|---|---:|"]
    for minute, count in sorted(peak_times.items()):
        lines.append(f"| `{minute}` | {count} |")
    if sell_times:
        lines += ["", "### Sell-bar timing (confirmed fades only)", "", "| Sell bar (UTC) | Sessions |", "|---|---:|"]
        for minute, count in sorted(sell_times.items()):
            lines.append(f"| `{minute}` | {count} |")

    # --- measurement averages (what the per-day evidence contains) -----------
    buildup = [float(r["measurements"]["buildup_min"]) for r in london
               if isinstance((r.get("measurements") or {}).get("buildup_min"), (int, float))]
    surges = [float(r["measurements"]["surge"]["vol_ratio"]) for r in london
              if isinstance(((r.get("measurements") or {}).get("surge") or {}).get("vol_ratio"), (int, float))]
    first_moves = Counter((r.get("measurements") or {}).get("first_move", "UNKNOWN") for r in london)
    sell_recs = [(r.get("measurements") or {}).get("sell") or {} for r in sell_ended]
    sell_range = [float(s["sell_range_ticks"]) for s in sell_recs
                  if isinstance(s.get("sell_range_ticks"), (int, float))]
    sell_volr = [float(s["sell_vol_ratio"]) for s in sell_recs
                 if isinstance(s.get("sell_vol_ratio"), (int, float))]
    sell_pct = [float(s["sell_pct_of_buildup"]) for s in sell_recs
                if isinstance(s.get("sell_pct_of_buildup"), (int, float))]
    sell_pct_suppressed = sum(1 for s in sell_recs if s.get("sell_pct_of_buildup") is None)
    end_reasons = Counter(s.get("end_reason", "legacy") for s in
                          [(r.get("measurements") or {}).get("sell") or {} for r in london])
    nwin = [len(s.get("scan_windows") or []) for s in sell_recs]

    lines += ["", "### Measurement averages", "",
              f"- Buildup length (minutes): {stats(buildup)}",
              f"- Surge volume ratio vs pre-open: {stats(surges)}",
              f"- First move after 09:00: {dict(first_moves)}",
              f"- Sell-bar range (ticks): {stats(sell_range)}",
              f"- Sell-bar volume ratio vs trailing: {stats(sell_volr)}",
              f"- Sell as % of buildup: {stats(sell_pct)}"
              + (f" (suppressed as below-noise on {sell_pct_suppressed} session(s))" if sell_pct_suppressed else ""),
              f"- Continuation windows per fade: {stats([float(n) for n in nwin])}",
              f"- Fade end reason: {dict(end_reasons)}"]

    lines += ["", "**Interpretation note:** a post-open peak is NOT an event. Every complete session has a highest "
              "point after 09:00, so peak detection is structural and only proves the session has data. The event "
              "signal is the confirmed fade (peak + terminating sell scan). Read the confirmation rate, not the "
              "peak count, as the frequency of the London-open surge-and-fade pattern."]


    # ---- cross-day spike recurrence ----
    rec_path = REPOSITORY / "normalized" / "spike_recurrence" / "0910.json"
    if rec_path.exists():
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        rs = rec["summary"]
        rc = rec["config"]
        lines += ["", "## Recurring volume windows (cross-day)", "",
                  f"Where volume expansion repeats across independent sessions. A single spike is",
                  f"indistinguishable from news or a glitch; a window that expands on many days is a",
                  f"candidate structural event. Spikes are marked at >= {rc['spike_ratio']}x the preceding",
                  f"{rc['baseline_minutes']} minutes, clustered within +/-{rc['tolerance_minutes']} min, and kept",
                  f"only when seen on >= {rc['min_sessions']} distinct sessions.", "",
                  f"- Spikes detected: **{rs['spikes_total']}** across **{rs['sessions_with_data']}** sessions",
                  f"- Recurring windows: **{rs['recurring_windows']}**",
                  f"- Spikes inside a recurring window: **{rs['spikes_in_recurring_windows']}**",
                  f"- Isolated spikes discarded as non-recurring: **{rs['spikes_dropped_as_non_recurring']}**", ""]
        if rec["recurring_windows"]:
            lines += ["| Window UTC | Center | Width | Sessions | Rate | Mean peak | Dates |",
                      "|---|---|---:|---:|---:|---:|---|"]
            for w in rec["recurring_windows"]:
                lines.append(f"| `{w['window_start_utc']}-{w['window_end_utc']}` | `{w['center_utc']}` | "
                             f"{w['window_width_minutes']} min | {w['session_count']}/{rs['sessions_with_data']} | "
                             f"{w['rate_pct']}% | {w['peak_ratio_mean']}x | "
                             f"{', '.join(d[5:] for d in w['dates'])} |")
            lines += ["", "**These are candidates, not events.** The session counts are what justify chart",
                      "review; the rates are observed across this sample only and are not probabilities."]
        else:
            lines += ["No window met the recurrence gate in this sample. That is a result: this hour does",
                      "not show a reliably repeating volume window at these thresholds."]

    lines += ["", "## Interpretation limits", "",
              "- These analyzers declare different UTC windows, so their denominators are not interchangeable.",
              "- `EARLY_LEG` and `LATE_LEG` are start-time buckets specific to this section's leg window.",
              "- London-open detection thresholds are event-owned and not global. The sell gate uses a "
              "trailing baseline (1.5x range AND 2.0x volume) calibrated on 17 complete sessions; it is a "
              "working calibration, not a promoted rule.",
              "- `sell_pct_of_buildup` divides a reversal size by a buildup size. It is emitted as null when "
              "the buildup is under 14 ticks (near-zero denominator) and clamped to +/-250% above that.",
              "- `event_ended=False` alone is ambiguous; read `end_reason` "
              "(`stopped` / `window_exhausted` / `no_sell_bar`).",
              "- Sustained-leg thresholds are event-owned; the leg concept is the reusable part.",
              "- Nothing in this report is a predictive claim."]

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=REPOSITORY / "reports" / "report_09am_30days_part2.md")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(), encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
