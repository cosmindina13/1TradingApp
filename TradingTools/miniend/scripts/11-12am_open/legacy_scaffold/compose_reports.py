"""Compose the 11-12am evidence report from the normalized JSON.

Renders only; it never scans the market. Every percentage is reported with its
raw count and its denominator, and every threshold is labelled unvalidated.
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
TITLES = {
    "legs": "Directional legs",
    "runs": "Sustained directional runs",
    "boxes": "BOX / FLAG structures",
    "volume": "Volume regime and spikes",
}
COUNT_KEY = {"legs": "leg_count", "runs": "run_count", "boxes": "box_count", "volume": "episode_count"}


def pct(count: int, denominator: int) -> str:
    return f"{count / denominator * 100:.1f}%" if denominator else "n/a"


def stats(values: list[float]) -> str:
    if not values:
        return "n/a"
    return (f"mean {statistics.mean(values):.1f} / median {statistics.median(values):.1f} "
            f"/ min {min(values):.1f} / max {max(values):.1f}")


def load(module: str) -> list[dict[str, Any]]:
    folder = REPOSITORY / "normalized" / module
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]


def complete(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in records if r.get("coverage", {}).get("status") == "COMPLETE"]


def render() -> str:
    data = {m: load(m) for m in MODULES}
    comp = {m: complete(data[m]) for m in MODULES}

    lines = [
        "# 11-12am Open — All-Available-Days Evidence",
        "",
        "> Descriptive evidence from generic structural detectors and volume",
        "> measurement. Not predictive. Thresholds are first estimates carried from",
        "> the 09-10am calibration and are **not validated for this window**.",
        "",
        "## Coverage and denominators",
        "",
        "| Module | Candidate dates | Complete | Missing/partial | Valid denominator |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in MODULES:
        n, c = len(data[m]), len(comp[m])
        lines.append(f"| {TITLES[m]} | {n} | {c} | {n - c} | {c} |")

    missing_dates = sorted({r["session_date"] for r in data["legs"] if r["coverage"]["status"] != "COMPLETE"})
    lines += ["", f"Missing-data sessions (excluded from every denominator): `{', '.join(missing_dates) or 'none'}`"]

    # ---- volume first: it decides which sessions are worth studying ----
    vol = comp["volume"]
    lines += ["", "## Volume regime and spikes", "",
              f"Local expansion = bar volume / preceding {30} minutes. "
              f"Hour-regime ratio = 11:00-12:00 mean / 10:00-13:00 mean, same session.", ""]
    ratios = [r["measurements"]["hour_vs_regime_ratio"] for r in vol
              if r["measurements"].get("hour_vs_regime_ratio")]
    episodes = [r["measurements"]["episode_count"] for r in vol]
    peaks = [e["peak_ratio"] for r in vol for e in r["events"]]
    quiet = sum(1 for x in ratios if x < 1.0)
    lines += [
        f"- Hour vs session regime ratio: {stats([round(x, 3) for x in ratios])}",
        f"- Sessions quieter than the session average: **{quiet}/{len(ratios)} ({pct(quiet, len(ratios))})**",
        f"- Volume episodes (>=2 contiguous bars at >=1.3x local mean): **{sum(episodes)}** total, "
        f"mean {statistics.mean(episodes):.1f}/session, zero-fire sessions {sum(1 for x in episodes if x == 0)}/{len(episodes)}",
        f"- Peak spike ratio within episodes: {stats([round(x, 2) for x in peaks])}",
        "",
        "**Interpretation:** 11:00-12:00 is a **below-average hour** relative to the",
        "surrounding 10:00-13:00 session. Absolute volume is not comparable to a",
        "different day's absolute volume, and a quiet hour can still contain the",
        "largest single-bar prints of the session. Read the episode table, not the",
        "raw counts.",
    ]
    if peaks:
        lines += ["", "### Highest-volume episodes", "",
                  "| Session | Start | End | Minutes | Peak ratio | Mean volume |", "|---|---|---|---:|---:|---:|"]
        rows = [(r["session_date"], e) for r in vol for e in r["events"]]
        for session, e in sorted(rows, key=lambda item: -item[1]["peak_ratio"])[:10]:
            lines.append(f"| `{session}` | `{e['start_utc']}` | `{e['end_utc']}` | {e['duration_min']} | "
                         f"{e['peak_ratio']}x | {e['mean_volume']} |")

    # ---- structural detectors ----
    legs = comp["legs"]
    leg_counts = [r["measurements"]["leg_count"] for r in legs]
    buckets: Counter = Counter()
    for r in legs:
        buckets.update({k: v for k, v in r["measurements"]["bucket_counts"].items() if v})
    directions: Counter = Counter()
    for r in legs:
        directions.update(r["measurements"]["direction_counts"])
    durations = [r["measurements"]["max_duration_min"] for r in legs]
    lines += ["", "## Directional legs", "",
              "A leg is a qualifying directional move that ends on 3 opposite bars. "
              "Buckets are mutually exclusive start-time zones, so bucket totals "
              "sum to the leg count.", "",
              f"- Total legs: **{sum(leg_counts)}** across **{len(legs)}** sessions "
              f"({statistics.mean(leg_counts):.1f}/session)" if leg_counts else "- No complete sessions",
              f"- Legs per session: {stats([float(x) for x in leg_counts])}",
              f"- Sessions with no leg: **{sum(1 for x in leg_counts if x == 0)}/{len(legs)} ({pct(sum(1 for x in leg_counts if x == 0), len(legs))})**",
              f"- Direction split: {dict(directions)}",
              f"- Longest leg per session (minutes): {stats([float(x) for x in durations])}",
              "", "| Start-time bucket | Legs | Share of legs |", "|---|---:|---:|"]
    total_legs = sum(leg_counts)
    for name, count in buckets.most_common():
        lines.append(f"| `{name}` | {count} | {pct(count, total_legs)} |")

    runs = comp["runs"]
    run_counts = [r["measurements"]["run_count"] for r in runs]
    run_dirs: Counter = Counter()
    for r in runs:
        run_dirs.update(r["measurements"]["direction_counts"])
    lines += ["", "## Sustained directional runs", "",
              f"- Total runs: **{sum(run_counts)}** ({statistics.mean(run_counts):.1f}/session)" if run_counts else "- No complete sessions",
              f"- Runs per session: {stats([float(x) for x in run_counts])}",
              f"- Sessions with no run: **{sum(1 for x in run_counts if x == 0)}/{len(runs)} ({pct(sum(1 for x in run_counts if x == 0), len(runs))})**",
              f"- Direction split: {dict(run_dirs)}",
              f"- Longest run per session (minutes): {stats([float(r['measurements']['max_duration_min']) for r in runs])}"]

    boxes = comp["boxes"]
    box_counts = [r["measurements"]["box_count"] for r in boxes]
    with_box = sum(1 for x in box_counts if x > 0)
    heights = [h for r in boxes for h in r["measurements"].get("box_height_pt", [])]
    body = [b for r in boxes for b in r["measurements"].get("body_bars", [])]
    lines += ["", "## BOX / FLAG structures", "",
              "Drop, then a horizontal shelf held inside a band, then a recovery back out. "
              "Without the recovery it is continued selling, not a box.", "",
              f"- Total boxes: **{sum(box_counts)}** ({statistics.mean(box_counts):.1f}/session)" if box_counts else "- No complete sessions",
              f"- Sessions with at least one box: **{with_box}/{len(boxes)} ({pct(with_box, len(boxes))})**",
              f"- Sessions with none: **{sum(1 for x in box_counts if x == 0)}/{len(boxes)}**",
              f"- Box height (points): {stats([float(x) for x in heights])}",
              f"- Shelf length (bars): {stats([float(x) for x in body])}"]

    # ---- per-session matrix ----
    lines += ["", "## Per-session matrix", "",
              "| Session | Coverage | Legs | Runs | Boxes | Episodes | Hour/regime |",
              "|---|---|---:|---:|---:|---:|---:|"]
    by_date = {r["session_date"]: r for r in vol}
    for r in sorted(legs, key=lambda x: x["session_date"]):
        d = r["session_date"]
        v = by_date.get(d, {})
        vm = v.get("measurements", {})
        lines.append(
            f"| `{d}` | {r['coverage']['status']} | {r['measurements']['leg_count']} | "
            f"| {next((x['measurements']['run_count'] for x in comp['runs'] if x['session_date'] == d), '-')} | "
            f"| {next((x['measurements']['box_count'] for x in comp['boxes'] if x['session_date'] == d), '-')} | "
            f"| {vm.get('episode_count', '-')} | {vm.get('hour_vs_regime_ratio', '-')} |")

    lines += ["", "## Interpretation limits", "",
              f"- **n={len(legs)} complete sessions.** The recurrent-event gate is n>=30. Everything above is descriptive.",
              "- Thresholds are first estimates carried from 09-10am and are **not** calibrated for this window.",
              "- A zero is a result, not a failure. A pattern that does not occur in this hour must be reported as such, not tuned until it fires.",
              "- Buckets are mutually exclusive, so their totals sum to the leg count.",
              "- BOX/FLAG is a directional structure only; a shelf that recovers downward is not counted.",
              "- Volume is judged against a per-session baseline. Cross-session claims require prior-session comparison, which this report does not make.",
              "- Nothing here is predictive."]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "report_11am_30days_part1.md")
    args = parser.parse_args()
    args.output.write_text(render(), encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
