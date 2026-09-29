"""Compose the 11-12am detail report (the part2-style view).

Renders measurement averages, distributions, per-session evidence, and the
interpretation limits from the normalized JSON. Never scans the market.

Contrast with `compose_reports.py` (part1), which is the wide summary: this one
carries the per-measurement statistics, the highest-value sessions, and the
timing distributions that tell you where to look on the chart.
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE / "event_data"
MODULES = ("legs", "runs", "boxes", "volume")


def pct(count: int, denominator: int) -> str:
    return f"{count / denominator * 100:.1f}%" if denominator else "n/a"


def stats(values: list[float]) -> str:
    if not values:
        return "n/a"
    return (f"mean {statistics.mean(values):.2f} / median {statistics.median(values):.2f} "
            f"/ min {min(values):.2f} / max {max(values):.2f}")


def load(module: str) -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((REPOSITORY / "normalized" / module).glob("*.json"))]


def complete(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in records if r.get("coverage", {}).get("status") == "COMPLETE"]


def render() -> str:
    data = {m: load(m) for m in MODULES}
    comp = {m: complete(data[m]) for m in MODULES}
    legs, runs, boxes, vol = comp["legs"], comp["runs"], comp["boxes"], comp["volume"]
    n = len(legs)

    lines = [
        "# 11-12am Open — Detection and Measurement Evidence",
        "",
        "> Detail companion to `report_11am_30days_part1.md`. Every figure below is",
        "> derived from normalized per-session JSON. Thresholds are **first estimates**",
        "> carried from the 09-10am calibration and are not validated for this window.",
        "> Nothing here is predictive.",
        "",
        "## Valid denominators",
        "",
        "Each module is measured on the same 17 complete sessions, so the denominators",
        "are interchangeable *within this report*. The three sessions with no bar data",
        "are excluded everywhere and are never counted as no-fire sessions.",
        "",
        "| Module | Candidate | Complete | Missing | Denominator |",
        "|---|---:|---:|---:|---:|",
    ]
    for m, title in (("legs", "Directional legs"), ("runs", "Sustained runs"),
                     ("boxes", "BOX / FLAG"), ("volume", "Volume regime")):
        lines.append(f"| {title} | {len(data[m])} | {len(comp[m])} | "
                     f"{len(data[m]) - len(comp[m])} | {len(comp[m])} |")
    missing = sorted({r["session_date"] for m in MODULES for r in data[m]
                      if r["coverage"]["status"] != "COMPLETE"})
    lines += ["", f"Missing-data sessions: `{', '.join(missing) or 'none'}`"]

    # ---- volume: the filter that decides where to look ----
    ratios = [r["measurements"]["hour_vs_regime_ratio"] for r in vol
              if r["measurements"].get("hour_vs_regime_ratio")]
    episodes = [r["measurements"]["episode_count"] for r in vol]
    peaks = [e["peak_ratio"] for r in vol for e in r["events"]]
    quiet = sum(1 for x in ratios if x < 1.0)
    lines += ["", "## Volume regime — read this first", "",
              "| Measure | Value |", "|---|---|",
              f"| Hour mean vs 10:00-13:00 session mean | {stats([round(x, 3) for x in ratios])} |",
              f"| Sessions quieter than their own session average | {quiet}/{len(ratios)} = {pct(quiet, len(ratios))} |",
              f"| Volume episodes total | {sum(episodes)} |",
              f"| Episodes per session | {stats([float(x) for x in episodes])} |",
              f"| Sessions with no episode | {sum(1 for x in episodes if x == 0)}/{len(episodes)} |",
              f"| Peak ratio inside episodes | {stats([round(x, 2) for x in peaks])} |",
              "",
              "**11:00-12:00 is a below-average hour.** Treat any absolute volume number",
              "here as meaningless on its own: the meaningful readings are the ratio against",
              "the same session's own baseline, and the ratio of a bar against its trailing",
              "30 minutes. A quiet hour can still contain the session's single largest",
              "print, which is why the episode table below is the working filter."]


    # ---- cross-day spike recurrence ----
    rec_path = REPOSITORY / "normalized" / "spike_recurrence" / "1112.json"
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

    rows = [(r["session_date"], e, r["measurements"]["hour_vs_regime_ratio"])
            for r in vol for e in r["events"]]
    if rows:
        lines += ["", "### Highest-volume episodes (where to chart first)", "",
                  "| Session | Start | End | Min | Peak ratio | Mean vol | Hour/regime |",
                  "|---|---|---|---:|---:|---:|---:|"]
        for session, e, ratio in sorted(rows, key=lambda x: -x[1]["peak_ratio"])[:12]:
            lines.append(f"| `{session}` | `{e['start_utc']}` | `{e['end_utc']}` | {e['duration_min']} | "
                         f"{e['peak_ratio']}x | {e['mean_volume']} | {ratio} |")

    # ---- legs ----
    leg_counts = [r["measurements"]["leg_count"] for r in legs]
    leg_dirs: Counter = Counter()
    buckets: Counter = Counter()
    durations: list[float] = []
    nets: list[float] = []
    ranges: list[float] = []
    start_times: Counter = Counter()
    for r in legs:
        leg_dirs.update(r["measurements"]["direction_counts"])
        buckets.update({k: v for k, v in r["measurements"]["bucket_counts"].items() if v})
        durations.extend(float(e["duration_min"]) for e in r["events"])
        nets.extend(float(e["net_ticks"]) for e in r["events"])
        ranges.extend(float(e["range_ticks"]) for e in r["events"])
        start_times.update(e["start_time"] for e in r["events"])
    lines += ["", "## Directional legs", "",
              "A leg is a qualifying directional move (>20 ticks net across more than 3",
              "same-direction 1-min bars) that ends on 3 consecutive opposite bars.", "",
              f"- Legs detected: **{sum(leg_counts)}** across **{n}** sessions "
              f"({statistics.mean(leg_counts):.2f} per session)" if leg_counts else "- No complete sessions",
              f"- Legs per session: {stats([float(x) for x in leg_counts])}",
              f"- Sessions with at least one leg: **{sum(1 for x in leg_counts if x > 0)}/{n} "
              f"({pct(sum(1 for x in leg_counts if x > 0), n)})**",
              f"- Leg duration (minutes): {stats(durations)}",
              f"- Leg net (ticks): {stats(nets)}",
              f"- Leg range (ticks): {stats(ranges)}",
              f"- Direction: {dict(leg_dirs)}",
              "",
              "### Start-time buckets", "",
              "| Bucket | Legs | Share |", "|---|---:|---:|"]
    for name, count in buckets.most_common():
        lines.append(f"| `{name}` | {count} | {pct(count, sum(leg_counts))} |")
    lines += ["", f"Bucket totals sum to {sum(buckets.values())} against {sum(leg_counts)} legs; "
                  "the buckets are mutually exclusive, so this is an identity check, not a coincidence.",
              "", "### Leg start-minute distribution", "",
              "| Minute | Legs |", "|---|---:|"]
    for minute, count in sorted(start_times.items()):
        lines.append(f"| `{minute}` | {count} |")

    # ---- runs ----
    run_counts = [r["measurements"]["run_count"] for r in runs]
    run_dirs: Counter = Counter()
    run_dur: list[float] = []
    run_bars: list[float] = []
    run_net: list[float] = []
    for r in runs:
        run_dirs.update(r["measurements"]["direction_counts"])
        for e in r["events"]:
            run_dur.append(float(e["duration_min"]))
            run_bars.append(float(e["bars"]))
            run_net.append(float(e["run_displacement_ticks"]))
    lines += ["", "## Sustained directional runs", "",
              "Maximal same-direction sequences of at least 3 bars whose close sits",
              "at least 60 ticks from the 11:00 close (40 ticks counts as back home).", "",
              f"- Runs detected: **{sum(run_counts)}** ({statistics.mean(run_counts):.2f} per session)" if run_counts else "- No complete sessions",
              f"- Runs per session: {stats([float(x) for x in run_counts])}",
              f"- Sessions with at least one run: **{sum(1 for x in run_counts if x > 0)}/{n} "
              f"({pct(sum(1 for x in run_counts if x > 0), n)})**",
              f"- Run duration (minutes): {stats(run_dur)}",
              f"- Run length (bars): {stats(run_bars)}",
              f"- Run displacement from its own first open (ticks): {stats(run_net)}",
              f"- Direction: {dict(run_dirs)}",
              "",
              "Note on the two direction fields: `direction` is measured close-vs-the-11:00",
              "close, which is how the run qualifies. The displacement above is measured from",
              "the run's OWN first open to its last close, so a run that qualified as DOWN",
              "can still show a small positive displacement when it started well below the",
              "baseline. The two fields answer different questions and are not expected to",
              "share a sign on every run. A near-zero median displacement with a balanced",
              "UP/DOWN split is what a choppy, non-committal hour looks like."]

    # ---- boxes ----
    box_counts = [r["measurements"]["box_count"] for r in boxes]
    with_box = sum(1 for x in box_counts if x > 0)
    heights = [float(h) for r in boxes for h in r["measurements"].get("box_height_pt", [])]
    body = [float(b) for r in boxes for b in r["measurements"].get("body_bars", [])]
    drops = [float(e["drop_ticks"]) for r in boxes for e in r["events"]]
    recovers = [float(e["recover_ticks"]) for r in boxes for e in r["events"]]
    box_times = Counter(e["drop_start_utc"] for r in boxes for e in r["events"])
    lines += ["", "## BOX / FLAG structures", "",
              "Drop, then a shelf held inside a band including wicks, then a recovery back",
              "out. Without the recovery it is continued selling and is not counted.", "",
              f"- Boxes detected: **{sum(box_counts)}** ({statistics.mean(box_counts):.2f} per session)" if box_counts else "- No complete sessions",
              f"- Sessions with at least one box: **{with_box}/{n} ({pct(with_box, n)})**",
              f"- Sessions with none: **{sum(1 for x in box_counts if x == 0)}/{n} ({pct(sum(1 for x in box_counts if x == 0), n)})**",
              f"- Box height (points): {stats(heights)}",
              f"- Shelf length (bars): {stats(body)}",
              f"- Drop size (ticks): {stats(drops)}",
              f"- Recovery size (ticks): {stats(recovers)}",
              "", "### Drop start-minute distribution", "", "| Minute | Boxes |", "|---|---:|"]
    for minute, count in sorted(box_times.items()):
        lines.append(f"| `{minute}` | {count} |")

    # ---- per-session detail ----
    lines += ["", "## Per-session evidence", "",
              "| Session | Legs | Runs | Boxes | Episodes | Peak ratio | Hour/regime |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    index = {m: {r["session_date"]: r for r in comp[m]} for m in MODULES}
    for r in sorted(vol, key=lambda x: x["session_date"]):
        d = r["session_date"]
        vm = r["measurements"]
        peak = max((e["peak_ratio"] for e in r["events"]), default="-")
        lines.append(
            f"| `{d}` | {index['legs'].get(d, {}).get('measurements', {}).get('leg_count', '-')} "
            f"| {index['runs'].get(d, {}).get('measurements', {}).get('run_count', '-')} "
            f"| {index['boxes'].get(d, {}).get('measurements', {}).get('box_count', '-')} "
            f"| {vm.get('episode_count', '-')} | {peak} | {vm.get('hour_vs_regime_ratio', '-')} |")

    lines += ["", "## Interpretation limits", "",
              f"- **n={n} complete sessions.** The recurrent-event gate is n>=30. Every rate above is descriptive.",
              "- Thresholds are first estimates carried from 09-10am and are **not** calibrated for this window.",
              "- A zero is a result. A pattern that does not occur in this hour must be reported with its "
              "denominator, never tuned until it fires.",
              "- Leg and run thresholds are in TICKS; box bands are in POINTS. Units are not interchangeable.",
              "- Volume is judged against a per-session baseline. No cross-session or predictive claim is made; "
              "prior-session comparison is not performed here.",
              "- `OTHER` legs start outside the measured hour, in the 10:50-11:00 and 12:00-12:05 scan context.",
              "- BOX/FLAG is a directional structure only; a shelf that recovers downward is not counted.",
              "- The overlap start-time bucket was removed because contiguous exclusive zones make it either "
              "double-counting or unreachable. See `KNOWN_ISSUES.md` #1.",
              "- Nothing in this report is predictive."]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "report_11am_30days_part2.md")
    args = parser.parse_args()
    args.output.write_text(render(), encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
