"""Descriptive post-contest outcome study for the late-hour measurement layer."""
from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

import duckdb
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402


HERE = Path(__file__).resolve().parent
CORE_PATH = HERE.parent / "tools" / "late_hour_windows.py"
SPEC = importlib.util.spec_from_file_location("late_hour_core_outcome_runtime", CORE_PATH)
assert SPEC is not None and SPEC.loader is not None
core = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = core
SPEC.loader.exec_module(core)

DB_PATH = Path(str(_paths.REPLAY_DB))
FINDINGS = HERE.parent / "context" / "findings"
ANCHOR_TIME = time(10, 54)
HORIZONS = (5, 10, 15)
Row = tuple[datetime, float, float, float, float, int]


def _round(value: float | None) -> float | None:
    return None if value is None else round(value, 4)


def _range(values: list[float]) -> list[float] | None:
    return None if not values else [_round(min(values)), _round(max(values))]


def _median(values: list[float]) -> float | None:
    return _round(statistics.median(values)) if values else None


def measure_outcomes(rows: Iterable[Row], prior_direction: str, contest_proxy: bool) -> dict[str, Any]:
    """Measure close-to-close travel from the final contest bar (10:54)."""
    ordered = sorted(rows, key=lambda item: item[0])
    anchor = next((row for row in reversed(ordered) if row[0].time() == ANCHOR_TIME), None)
    if anchor is None:
        return {
            "date": ordered[0][0].date().isoformat() if ordered else None,
            "cohort": "RESISTED" if contest_proxy else "UNRESISTED",
            "prior_direction": prior_direction,
            "contest_proxy": contest_proxy,
            "anchor_timestamp_utc": None,
            "anchor_close": None,
            "horizons": {str(hours): {"coverage": False} for hours in HORIZONS},
        }

    closes = {row[0]: float(row[4]) for row in ordered}
    anchor_time = anchor[0]
    horizons: dict[str, Any] = {}
    for hours in HORIZONS:
        target = anchor_time + timedelta(minutes=hours)
        if target not in closes:
            horizons[str(hours)] = {"coverage": False}
            continue
        signed = closes[target] - float(anchor[4])
        aligned = signed if prior_direction == "UP" else -signed if prior_direction == "DOWN" else None
        window = [row for row in ordered if anchor_time < row[0] <= target]
        displacements = [float(row[4]) - float(anchor[4]) for row in window]
        with_prior = [value for value in displacements if value >= 0]
        against_prior = [value for value in displacements if value <= 0]
        horizons[str(hours)] = {
            "coverage": True,
            "endpoint_timestamp_utc": target.isoformat(),
            "signed_net_points": _round(signed),
            "absolute_travel_points": _round(abs(signed)),
            "prior_direction_aligned_points": _round(aligned),
            "max_with_prior_excursion_points": _round(max(with_prior)) if with_prior else 0.0,
            "max_against_prior_excursion_points": _round(abs(min(against_prior))) if against_prior else 0.0,
        }
    return {
        "date": anchor_time.date().isoformat(),
        "cohort": "RESISTED" if contest_proxy else "UNRESISTED",
        "prior_direction": prior_direction,
        "contest_proxy": contest_proxy,
        "anchor_timestamp_utc": anchor_time.isoformat(),
        "anchor_close": _round(float(anchor[4])),
        "horizons": horizons,
    }


def summarize_cohorts(outcomes: list[dict[str, Any]]) -> dict[str, Any]:
    cohort_sizes = dict(Counter(item["cohort"] for item in outcomes))
    horizon_summaries: dict[str, Any] = {}
    for hours in HORIZONS:
        key = str(hours)
        cohorts: dict[str, Any] = {}
        for cohort in ("RESISTED", "UNRESISTED"):
            members = [item for item in outcomes if item["cohort"] == cohort]
            covered = [item for item in members if item["horizons"][key].get("coverage")]
            signed = [item["horizons"][key]["signed_net_points"] for item in covered]
            absolute = [item["horizons"][key]["absolute_travel_points"] for item in covered]
            aligned = [item["horizons"][key]["prior_direction_aligned_points"] for item in covered if item["horizons"][key]["prior_direction_aligned_points"] is not None]
            cohorts[cohort] = {
                "count": len(covered),
                "denominator": len(members),
                "missing_count": len(members) - len(covered),
                "median_signed_net_points": _median(signed),
                "median_absolute_travel_points": _median(absolute),
                "median_prior_direction_aligned_points": _median(aligned),
                "signed_net_range": _range(signed),
                "absolute_travel_range": _range(absolute),
                "prior_direction_aligned_range": _range(aligned),
            }
        horizon_summaries[key] = cohorts
    comparisons: dict[str, Any] = {}
    for key, cohorts in horizon_summaries.items():
        resisted, unresisted = cohorts["RESISTED"], cohorts["UNRESISTED"]
        comparisons[key] = {
            "resisted_minus_unresisted_median_signed_net_points": _round(
                (resisted["median_signed_net_points"] or 0) - (unresisted["median_signed_net_points"] or 0)
            ) if resisted["median_signed_net_points"] is not None and unresisted["median_signed_net_points"] is not None else None,
            "resisted_minus_unresisted_median_absolute_travel_points": _round(
                (resisted["median_absolute_travel_points"] or 0) - (unresisted["median_absolute_travel_points"] or 0)
            ) if resisted["median_absolute_travel_points"] is not None and unresisted["median_absolute_travel_points"] is not None else None,
        }
    return {
        "cohort_sizes": cohort_sizes,
        "horizon_summaries": horizon_summaries,
        "cohort_comparisons": comparisons,
        "future_likelihood_eligible": False,
        "eligibility_reason": "Descriptive cohort comparison only; recurrent-event and out-of-sample gates are not met.",
    }


def analyze_source(source_path: Path, db_path: Path) -> dict[str, Any]:
    source = json.loads(source_path.read_text(encoding="utf-8"))
    sessions = [item for item in source.get("sessions", []) if item.get("status") == "COMPLETE" and "contest" in item]
    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        outcomes = []
        for session in sessions:
            day = date.fromisoformat(session["date"])
            rows = core.load_rows(conn, day)
            outcomes.append(measure_outcomes(rows, session.get("prior", {}).get("direction", "FLAT"), bool(session.get("contest", {}).get("contest_proxy"))))
    finally:
        conn.close()
    summary = summarize_cohorts(outcomes)
    return {
        "study": "10:48-10:55 contest outcome at 5/10/15 minutes",
        "source": str(source_path),
        "database": str(db_path),
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("++00:00", "Z").replace("+00:00", "Z"),
        "anchor": "10:54 close; endpoints at 11:00, 11:05, and 11:10 UTC",
        "outcomes": outcomes,
        **summary,
    }


def markdown_report(result: dict[str, Any]) -> str:
    lines = [
        "# NQ Late-Hour Resistance Outcome Study",
        "",
        f"Source: `{result['source']}`",
        f"Anchor: {result['anchor']}",
        "",
        "| Cohort | Size |",
        "|---|---:|",
    ]
    for name in ("RESISTED", "UNRESISTED"):
        lines.append(f"| {name} | {result['cohort_sizes'].get(name, 0)} |")
    lines.extend(["", "| Horizon | Cohort | Count / Denominator | Median signed pts | Median absolute pts | Median aligned pts | Absolute range pts |", "|---|---|---:|---:|---:|---:|---:|"])
    for key in ("5", "10", "15"):
        for name in ("RESISTED", "UNRESISTED"):
            values = result["horizon_summaries"][key][name]
            abs_range = values["absolute_travel_range"] or [None, None]
            lines.append(f"| {key} min | {name} | {values['count']} / {values['denominator']} | {values['median_signed_net_points']} | {values['median_absolute_travel_points']} | {values['median_prior_direction_aligned_points']} | {abs_range[0]} to {abs_range[1]} |")
    lines.extend(["", "Descriptive cohort comparison only. This is not a prediction or trading recommendation.", ""])
    return "\n".join(lines)


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def write_outputs(result: dict[str, Any], output_dir: Path, label: str) -> tuple[Path, Path]:
    json_path = output_dir / f"resistance_outcome_{label}.json"
    markdown_path = output_dir / f"resistance_outcome_{label}.md"
    atomic_write(json_path, json.dumps(result, indent=2) + "\n")
    atomic_write(markdown_path, markdown_report(result))
    return json_path, markdown_path


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compare resisted and unresisted late-hour outcomes using 1-minute bars.")
    parser.add_argument("--date", type=parse_date)
    parser.add_argument("--all-dates", action="store_true")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--output-dir", type=Path, default=FINDINGS)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.date is None and not args.all_dates:
        raise SystemExit("choose --date YYYY-MM-DD or --all-dates")
    source = args.source or (FINDINGS / ("late_hour_movement_all.json" if args.all_dates else f"late_hour_movement_{args.date.isoformat()}.json"))
    result = analyze_source(source, args.db)
    label = args.date.isoformat() if args.date else "all"
    json_path, markdown_path = write_outputs(result, args.output_dir, label)
    print(f"Resistance outcome complete: json={json_path}, markdown={markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
