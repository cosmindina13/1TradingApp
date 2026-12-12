"""General-purpose 1-minute volume baseline and recurrence scanner.

The scanner compares a target UTC window with a preceding baseline window,
detects local and baseline-relative volume expansions, and reports recurring
time areas across sessions. It is intentionally independent of the calibrated
event scripts.

Examples:
    python volume_filter_scanner.py --start-date 2026-07-30 --end-date 2026-09-15
    python volume_filter_scanner.py --dates 2026-08-10,2026-08-12 \\
        --baseline 09:00,10:00 --target 10:00,11:00
    python volume_filter_scanner.py --all-dates --output findings/volume_filter.json \\
        --format both
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

import duckdb
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

SCHEMA_VERSION = 1
DEFAULT_DB = str(_paths.REPLAY_DB)


def parse_time(value: str) -> time:
    try:
        return datetime.strptime(value, "%H:%M").time()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid UTC time {value!r}; use HH:MM") from exc


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid date {value!r}; use YYYY-MM-DD") from exc


def parse_date_list(value: str) -> list[date]:
    dates = []
    for item in value.split(","):
        item = item.strip()
        if item:
            dates.append(parse_date(item))
    if not dates:
        raise argparse.ArgumentTypeError("date list is empty")
    return sorted(set(dates))


def minutes_between(start: time, end: time) -> int:
    start_minutes = start.hour * 60 + start.minute
    end_minutes = end.hour * 60 + end.minute
    if end_minutes <= start_minutes:
        end_minutes += 24 * 60
    return end_minutes - start_minutes


def combine(day: date, value: time) -> datetime:
    return datetime.combine(day, value)


def minute_key(value: datetime) -> str:
    return value.strftime("%H:%M")


def round_number(value: float | None, digits: int = 2) -> float | None:
    return None if value is None else round(value, digits)


def mean(values: list[float]) -> float | None:
    return statistics.mean(values) if values else None


def median(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def pct_change(later: float, earlier: float) -> float | None:
    return None if not earlier else (later - earlier) / earlier * 100


def ratio(numerator: float, denominator: float) -> float | None:
    return None if not denominator else numerator / denominator


def fetch_dates(conn: duckdb.DuckDBPyConnection, instrument: str) -> list[date]:
    rows = conn.execute(
        "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min "
        "WHERE instrument = ? ORDER BY 1",
        [instrument],
    ).fetchall()
    return [row[0] for row in rows]


def minute_of_day(value: time) -> int:
    return value.hour * 60 + value.minute


def next_minute(value: time) -> time:
    return (datetime.combine(date(2000, 1, 1), value) + timedelta(minutes=1)).time()


def time_in_window(value: datetime, start: time, end: time) -> bool:
    """Return whether a timestamp falls in a half-open UTC time window."""
    current = minute_of_day(value.time())
    start_minute = minute_of_day(start)
    end_minute = minute_of_day(end)
    if end_minute > start_minute:
        return start_minute <= current < end_minute
    return current >= start_minute or current < end_minute


def fetch_bars(
    conn: duckdb.DuckDBPyConnection,
    instrument: str,
    start_day: date,
    end_day: date,
    baseline_start: time,
    target_end: time,
) -> list[tuple[datetime, float, float, float, float, float]]:
    start = combine(start_day, baseline_start)
    # The target end is exclusive in analysis; fetch one extra day when the
    # target window crosses midnight so the half-open bound remains correct.
    end = combine(end_day, target_end)
    if target_end <= baseline_start:
        end += timedelta(days=1)
    rows = conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument = ? AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [instrument, start, end],
    ).fetchall()
    return [(row[0], float(row[1]), float(row[2]), float(row[3]), float(row[4]), float(row[5])) for row in rows]


def build_session(
    day: date,
    bars: list[tuple[datetime, float, float, float, float, float]],
    baseline_start: time,
    baseline_end: time,
    target_start: time,
    target_end: time,
    trailing_minutes: int,
    local_threshold: float,
    baseline_threshold: float,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    baseline_expected = minutes_between(baseline_start, baseline_end)
    target_expected = minutes_between(target_start, target_end)
    baseline = [row for row in bars if time_in_window(row[0], baseline_start, baseline_end)]
    target = [row for row in bars if time_in_window(row[0], target_start, target_end)]
    coverage = {
        "date": day.isoformat(),
        "baseline_bars": len(baseline),
        "baseline_expected": baseline_expected,
        "target_bars": len(target),
        "target_expected": target_expected,
        "complete": len(baseline) == baseline_expected and len(target) == target_expected,
    }
    if not coverage["complete"]:
        return None, coverage

    baseline_volumes = [row[5] for row in baseline]
    target_volumes = [row[5] for row in target]
    baseline_average = statistics.mean(baseline_volumes)
    target_average = statistics.mean(target_volumes)
    session = {
        "date": day.isoformat(),
        "baseline_bars": len(baseline),
        "target_bars": len(target),
        "baseline_total_volume": sum(baseline_volumes),
        "target_total_volume": sum(target_volumes),
        "baseline_average_volume": baseline_average,
        "target_average_volume": target_average,
        "target_to_baseline_ratio": ratio(target_average, baseline_average),
        "target_vs_baseline_pct": pct_change(target_average, baseline_average),
        "target_higher": target_average > baseline_average,
        "target_lower": target_average < baseline_average,
        "minute_observations": [],
        "local_spike_minutes": [],
        "baseline_spike_minutes": [],
    }

    for index, row in enumerate(target):
        bucket = row[0]
        position = bars.index(row)
        prior = bars[max(0, position - trailing_minutes):position]
        prior_volumes = [item[5] for item in prior]
        local_baseline = statistics.mean(prior_volumes) if prior_volumes else None
        local_ratio = ratio(row[5], local_baseline) if local_baseline else None
        baseline_ratio = ratio(row[5], baseline_average)
        item = {
            "minute": minute_key(bucket),
            "volume": row[5],
            "local_baseline_average": local_baseline,
            "local_ratio": local_ratio,
            "baseline_ratio": baseline_ratio,
            "local_spike": local_ratio is not None and local_ratio >= local_threshold,
            "baseline_spike": baseline_ratio is not None and baseline_ratio >= baseline_threshold,
        }
        session["minute_observations"].append(item)
        if item["local_spike"]:
            session["local_spike_minutes"].append(item)
        if item["baseline_spike"]:
            session["baseline_spike_minutes"].append(item)
    return session, coverage


def aggregate(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    if not sessions:
        return {
            "valid_sessions": 0,
            "baseline_average_volume": None,
            "target_average_volume": None,
            "target_vs_baseline_pct": None,
            "target_to_baseline_ratio": None,
            "target_higher_sessions": 0,
            "target_lower_sessions": 0,
        }
    baseline_values = [s["baseline_average_volume"] for s in sessions]
    target_values = [s["target_average_volume"] for s in sessions]
    baseline_average = statistics.mean(baseline_values)
    target_average = statistics.mean(target_values)
    return {
        "valid_sessions": len(sessions),
        "baseline_average_volume": baseline_average,
        "target_average_volume": target_average,
        "target_difference_volume": target_average - baseline_average,
        "target_vs_baseline_pct": pct_change(target_average, baseline_average),
        "target_to_baseline_ratio": ratio(target_average, baseline_average),
        "target_higher_sessions": sum(s["target_higher"] for s in sessions),
        "target_lower_sessions": sum(s["target_lower"] for s in sessions),
        "sessions_with_any_local_spike": sum(bool(s["local_spike_minutes"]) for s in sessions),
        "sessions_with_any_baseline_spike": sum(bool(s["baseline_spike_minutes"]) for s in sessions),
    }


def minute_statistics(sessions: list[dict[str, Any]], target_start: time, target_end: time) -> list[dict[str, Any]]:
    observations: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for session in sessions:
        for item in session["minute_observations"]:
            observations[item["minute"]].append({"session": session["date"], **item})
    # Include every target minute, including minutes with no spikes.
    expected_minutes = minutes_between(target_start, target_end)
    cursor = target_start
    rows = []
    for _ in range(expected_minutes):
        key = minute_key(combine(date(2000, 1, 1), cursor))
        all_values = observations.get(key, [])
        local = [v for v in all_values if v["local_spike"]]
        baseline = [v for v in all_values if v["baseline_spike"]]
        rows.append({
            "minute": key,
            "sessions": len(sessions),
            "local_spike_sessions": len({v["session"] for v in local}),
            "baseline_spike_sessions": len({v["session"] for v in baseline}),
            "local_spike_dates": sorted({v["session"] for v in local}),
            "baseline_spike_dates": sorted({v["session"] for v in baseline}),
            "average_volume": mean([v["volume"] for v in all_values]),
            "average_local_ratio": mean([v["local_ratio"] for v in all_values if v["local_ratio"] is not None]),
            "average_baseline_ratio": mean([v["baseline_ratio"] for v in all_values if v["baseline_ratio"] is not None]),
            "max_local_ratio": max((v["local_ratio"] for v in all_values if v["local_ratio"] is not None), default=None),
            "max_baseline_ratio": max((v["baseline_ratio"] for v in all_values if v["baseline_ratio"] is not None), default=None),
        })
        cursor = next_minute(cursor)
    return rows


def build_areas(minute_rows: list[dict[str, Any]], minimum_recurrence: int, valid_sessions: int) -> list[dict[str, Any]]:
    recurring = [row for row in minute_rows if row["local_spike_sessions"] >= minimum_recurrence]
    groups: list[list[dict[str, Any]]] = []
    for row in recurring:
        if groups and int(row["minute"][3:]) == int(groups[-1][-1]["minute"][3:]) + 1:
            groups[-1].append(row)
        else:
            groups.append([row])
    areas = []
    for group in groups:
        dates = sorted({d for row in group for d in row["local_spike_dates"]})
        baseline_dates = sorted({d for row in group for d in row["baseline_spike_dates"]})
        strongest = max(group, key=lambda row: (row["local_spike_sessions"], row["baseline_spike_sessions"], row["minute"]))
        areas.append({
            "start": group[0]["minute"],
            "end": group[-1]["minute"],
            "minutes": len(group),
            "qualifying_sessions": len(dates),
            "observed_recurrence_rate_pct": ratio(len(dates), valid_sessions) * 100 if valid_sessions else None,
            "limited_sample_gate_met": len(dates) >= minimum_recurrence,
            "strongest_minute": strongest["minute"],
            "strongest_minute_local_spike_sessions": strongest["local_spike_sessions"],
            "strongest_minute_baseline_spike_sessions": strongest["baseline_spike_sessions"],
            "local_spike_dates": dates,
            "baseline_spike_dates": baseline_dates,
            "average_volume": mean([row["average_volume"] for row in group if row["average_volume"] is not None]),
            "average_local_ratio": mean([row["average_local_ratio"] for row in group if row["average_local_ratio"] is not None]),
            "average_baseline_ratio": mean([row["average_baseline_ratio"] for row in group if row["average_baseline_ratio"] is not None]),
            "max_local_ratio": max((row["max_local_ratio"] for row in group if row["max_local_ratio"] is not None), default=None),
            "max_baseline_ratio": max((row["max_baseline_ratio"] for row in group if row["max_baseline_ratio"] is not None), default=None),
            "minute_details": [{
                "minute": row["minute"],
                "local_spike_sessions": row["local_spike_sessions"],
                "baseline_spike_sessions": row["baseline_spike_sessions"],
                "average_local_ratio": row["average_local_ratio"],
                "average_baseline_ratio": row["average_baseline_ratio"],
            } for row in group],
        })
    return sorted(areas, key=lambda area: (area["start"]))


def render_markdown(result: dict[str, Any]) -> str:
    comparison = result["hour_comparison"]
    leaders = result.get("minute_leaders") or sorted(
        result["minute_statistics"],
        key=lambda row: (-row["local_spike_sessions"], -row["baseline_spike_sessions"], row["minute"]),
    )[:15]
    incomplete_dates = result.get("coverage", {}).get("incomplete_dates", [])
    lines = [
        "# 1-minute volume filter report",
        "",
        f"- Instrument: `{result['instrument']}`",
        f"- Source: `{result['source_db']}`",
        f"- Resolution: `{result['resolution']}`",
        f"- Baseline window: `{result['windows']['baseline']}` UTC",
        f"- Target window: `{result['windows']['target']}` UTC",
        f"- Valid sessions: **{comparison['valid_sessions']}**",
        "",
        "## Hour comparison",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Baseline average volume | {comparison['baseline_average_volume']:.2f} |",
        f"| Target average volume | {comparison['target_average_volume']:.2f} |",
        f"| Target minus baseline | {comparison['target_difference_volume']:.2f} |",
        f"| Target versus baseline | {comparison['target_vs_baseline_pct']:.2f}% |",
        f"| Target higher / lower sessions | {comparison['target_higher_sessions']} / {comparison['target_lower_sessions']} |",
        "",
        "## Recurring local-spike areas",
        "",
        "A local spike is current-minute volume divided by the preceding N-minute average. Areas are counted by session, not by minute row.",
        "",
        "| Area UTC | Sessions | Observed recurrence | Strongest minute | Avg local ratio | Avg baseline ratio |",
        "|---|---:|---:|---|---:|---:|",
    ]
    for area in result["spike_areas"]:
        lines.append(
            f"| {area['start']}–{area['end']} | {area['qualifying_sessions']} | "
            f"{area['observed_recurrence_rate_pct']:.1f}% | {area['strongest_minute']} "
            f"({area['strongest_minute_local_spike_sessions']}) | "
            f"{area['average_local_ratio']:.2f}x | {area['average_baseline_ratio']:.2f}x |"
        )
    lines += [
        "",
        "## Exact-minute leaders",
        "",
        "| Minute | Local-spike sessions | Baseline-spike sessions | Avg local ratio | Avg baseline ratio |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in leaders:
        lines.append(
            f"| {row['minute']} | {row['local_spike_sessions']} | {row['baseline_spike_sessions']} | "
            f"{row['average_local_ratio']:.2f}x | {row['average_baseline_ratio']:.2f}x |"
        )
    lines += [
        "",
        "## Interpretation",
        "",
        "The recurrence percentage is the observed frequency in this limited sample, not a predictive probability. A three-session gate creates an investigation candidate; recurrent-event language still requires at least 30 valid sessions and a separate outcome test.",
        "",
        "Local expansions can occur inside a quiet hour. Use the baseline-spike dates to distinguish a local expansion from a move that is large relative to the preceding hour.",
        "",
        "## Coverage",
        "",
        f"- Complete sessions: {comparison['valid_sessions']}",
        f"- Incomplete sessions excluded: {result.get('sample', {}).get('incomplete_sessions', len(incomplete_dates))}",
    ]
    if incomplete_dates:
        lines.append("- Incomplete dates: " + ", ".join(incomplete_dates))
    return "\n".join(lines) + "\n"


def compact_areas(areas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return investigation summaries without per-minute raw observations."""
    fields = (
        "start",
        "end",
        "minutes",
        "qualifying_sessions",
        "observed_recurrence_rate_pct",
        "limited_sample_gate_met",
        "strongest_minute",
        "strongest_minute_local_spike_sessions",
        "strongest_minute_baseline_spike_sessions",
        "average_volume",
        "average_local_ratio",
        "average_baseline_ratio",
        "max_local_ratio",
        "max_baseline_ratio",
    )
    return [{field: area.get(field) for field in fields} for area in areas]


def compact_result(result: dict[str, Any], incomplete_count: int) -> dict[str, Any]:
    """Keep the default report to averages, candidates, and coverage counts."""
    leaders = sorted(
        result["minute_statistics"],
        key=lambda row: (-row["local_spike_sessions"], -row["baseline_spike_sessions"], row["minute"]),
    )[:10]
    return {
        "schema_version": result["schema_version"],
        "generated_utc": result["generated_utc"],
        "source_db": result["source_db"],
        "instrument": result["instrument"],
        "resolution": result["resolution"],
        "windows": result["windows"],
        "thresholds": result["thresholds"],
        "sample": {
            "valid_sessions": result["hour_comparison"]["valid_sessions"],
            "incomplete_sessions": incomplete_count,
        },
        "hour_comparison": result["hour_comparison"],
        "spike_areas": compact_areas(result["spike_areas"]),
        "minute_leaders": leaders,
        "interpretation": result["interpretation"],
    }


def analyze(args: argparse.Namespace) -> dict[str, Any]:
    conn = duckdb.connect(args.db, read_only=True)
    try:
        if args.all_dates:
            days = fetch_dates(conn, args.instrument)
        elif args.dates:
            days = args.dates
        else:
            days = list(date_range(args.start_date, args.end_date))
        if not days:
            raise ValueError("no session dates selected")

        bars = fetch_bars(conn, args.instrument, days[0], days[-1], args.baseline_start, args.target_end)
    finally:
        conn.close()

    by_day: dict[date, list[tuple[datetime, float, float, float, float, float]]] = defaultdict(list)
    for row in bars:
        by_day[row[0].date()].append(row)

    sessions = []
    incomplete = []
    for day in days:
        session, coverage = build_session(
            day,
            by_day.get(day, []),
            args.baseline_start,
            args.baseline_end,
            args.target_start,
            args.target_end,
            args.trailing_minutes,
            args.local_threshold,
            args.baseline_threshold,
        )
        if session:
            sessions.append(session)
        else:
            incomplete.append(coverage)

    minute_rows = minute_statistics(sessions, args.target_start, args.target_end)
    result = {
        "schema_version": SCHEMA_VERSION,
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_db": args.db,
        "instrument": args.instrument,
        "resolution": "1min",
        "windows": {
            "baseline": f"{args.baseline_start.strftime('%H:%M')}-{args.baseline_end.strftime('%H:%M')}",
            "target": f"{args.target_start.strftime('%H:%M')}-{args.target_end.strftime('%H:%M')}",
        },
        "thresholds": {
            "local_trailing_minutes": args.trailing_minutes,
            "local_spike_ratio": args.local_threshold,
            "baseline_spike_ratio": args.baseline_threshold,
            "minimum_recurrence_sessions": args.minimum_recurrence,
        },
        "selected_dates": [day.isoformat() for day in days],
        "sessions": sessions if args.include_details else [],
        "coverage": {
            "incomplete_dates": [row["date"] for row in incomplete],
            "incomplete_details": incomplete if args.include_details else [],
        },
        "hour_comparison": aggregate(sessions),
        "minute_statistics": minute_rows,
        "spike_areas": build_areas(minute_rows, args.minimum_recurrence, len(sessions)),
    }
    result["interpretation"] = {
        "hour_volume_direction": "higher" if result["hour_comparison"]["target_vs_baseline_pct"] > 0 else "lower",
        "candidate_definition": "contiguous target minutes with local-spike recurrence >= minimum_recurrence_sessions",
        "recurrence_meaning": "observed frequency in selected sessions; not a predictive probability",
    }
    if args.include_details:
        return result
    return compact_result(result, len(incomplete))


def date_range(start: date, end: date) -> list[date]:
    if end < start:
        raise ValueError("end date precedes start date")
    days = []
    current = start
    while current <= end:
        days.append(current)
        current += timedelta(days=1)
    return days


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="General 1-minute volume baseline and recurrence scanner")
    parser.add_argument("--db", default=DEFAULT_DB, help="DuckDB replay database")
    parser.add_argument("--instrument", default="NQ", help="Instrument symbol")
    parser.add_argument("--baseline", default="09:00,10:00", help="Baseline UTC window HH:MM,HH:MM")
    parser.add_argument("--target", default="10:00,11:00", help="Target UTC window HH:MM,HH:MM")
    parser.add_argument("--trailing-minutes", type=int, default=10, help="Prior bars used for local volume baseline")
    parser.add_argument("--local-threshold", type=float, default=1.3, help="Local volume ratio threshold")
    parser.add_argument("--baseline-threshold", type=float, default=1.3, help="Prior-hour baseline volume ratio threshold")
    parser.add_argument("--minimum-recurrence", type=int, default=3, help="Minimum qualifying sessions for a candidate area")
    parser.add_argument("--start-date", type=parse_date, help="First date when not using --dates or --all-dates")
    parser.add_argument("--end-date", type=parse_date, help="Last date; defaults to --start-date")
    parser.add_argument("--dates", type=parse_date_list, help="Comma-separated UTC dates")
    parser.add_argument("--all-dates", action="store_true", help="Use every date available for the instrument")
    parser.add_argument("--include-details", action="store_true", help="Include per-session and per-minute observations in output")
    parser.add_argument("--output", type=Path, help="Output path; extension selects JSON/Markdown unless --format is set")
    parser.add_argument("--format", choices=["json", "markdown", "both"], default=None, help="Output format")
    args = parser.parse_args(argv)
    try:
        baseline_parts = args.baseline.split(",")
        target_parts = args.target.split(",")
        if len(baseline_parts) != 2 or len(target_parts) != 2:
            raise ValueError("--baseline and --target must use HH:MM,HH:MM")
        args.baseline_start, args.baseline_end = map(parse_time, baseline_parts)
        args.target_start, args.target_end = map(parse_time, target_parts)
        if minutes_between(args.baseline_start, args.baseline_end) <= 0 or minutes_between(args.target_start, args.target_end) <= 0:
            raise ValueError("windows must have positive duration")
        if args.end_date is None:
            args.end_date = args.start_date
        if not args.all_dates and not args.dates and args.start_date is None:
            raise ValueError("provide --start-date, --dates, or --all-dates")
        if args.minimum_recurrence < 1:
            raise ValueError("--minimum-recurrence must be at least 1")
    except (ValueError, argparse.ArgumentTypeError) as exc:
        parser.error(str(exc))
    return args


def write_result(result: dict[str, Any], args: argparse.Namespace) -> None:
    output_format = args.format or ("both" if args.output and args.output.suffix.lower() in {".json", ".md"} else "json")
    if args.output:
        if output_format == "json":
            paths = [args.output if args.output.suffix.lower() == ".json" else args.output.with_suffix(".json")]
        elif output_format == "markdown":
            paths = [args.output if args.output.suffix.lower() in {".md", ".markdown"} else args.output.with_suffix(".md")]
        else:
            paths = [args.output.with_suffix(".json"), args.output.with_suffix(".md")]
        for path in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.suffix.lower() == ".json":
                path.write_text(json.dumps(result, indent=2, default=str) + "\n", encoding="utf-8")
            else:
                path.write_text(render_markdown(result), encoding="utf-8")
        print(json.dumps({"written": [str(path) for path in paths]}, indent=2))
        return
    if output_format in {"json", "both"}:
        print(json.dumps(result, indent=2, default=str))
    if output_format in {"markdown", "both"}:
        if output_format == "both":
            print("\n--- MARKDOWN ---\n")
        print(render_markdown(result), end="")


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
        result = analyze(args)
        write_result(result, args)
        return 0
    except (duckdb.Error, OSError, ValueError) as exc:
        print(f"volume_filter_scanner: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
