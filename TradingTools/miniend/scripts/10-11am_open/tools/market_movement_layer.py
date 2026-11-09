"""Layer 2 market-movement context for the frozen NQ shape scanner.

This script measures the current 09:50-10:30 UTC path, compares it with the
previous available NQ trading day's same-time path, and joins those observations
to the immutable 1-minute and 15-second V1 scanner labels.

All windows are half-open UTC intervals. OHLC values in ``bars_1min`` are native
points; tick values are retained only when joining the V1 scanner's own fields.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import tempfile
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

import duckdb


DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
DEFAULT_SCANNER_JSON = Path(
    "E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/findings/"
    "shape_0950_1020_both_all.json"
)
DEFAULT_OUTPUT_DIR = Path(
    "E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/context/findings"
)
INSTRUMENT = "NQ"
TICK = 0.25

WINDOW_SPECS: dict[str, dict[str, Any]] = {
    "first_move": {
        "start": time(9, 50),
        "end": time(10, 0),
        "expected_bars": 10,
        "purpose": "immediate reaction at target start",
    },
    "middle_move": {
        "start": time(10, 0),
        "end": time(10, 10),
        "expected_bars": 10,
        "purpose": "continuation, reversal, or exhaustion",
    },
    "target_core": {
        "start": time(10, 10),
        "end": time(10, 20),
        "expected_bars": 10,
        "purpose": "scanner's final core segment",
    },
    "aftermath": {
        "start": time(10, 20),
        "end": time(10, 30),
        "expected_bars": 10,
        "purpose": "first clean post-target extension",
    },
    "full_movement": {
        "start": time(9, 50),
        "end": time(10, 30),
        "expected_bars": 40,
        "purpose": "overall same-time movement",
    },
}

STRENGTH_ORDER = {"FLAT": 0, "WEAK": 1, "MODERATE": 2, "STRONG": 3}
SEGMENT_NAMES = ("first_move", "middle_move", "target_core", "aftermath")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def round_value(value: float | int | None, digits: int = 2) -> float | int | None:
    if value is None:
        return None
    return round(float(value), digits)


def combine(day: date, value: time) -> datetime:
    return datetime.combine(day, value)


def slice_rows(
    rows: Iterable[tuple[datetime, float, float, float, float, int]],
    start: time,
    end: time,
) -> list[tuple[datetime, float, float, float, float, int]]:
    """Return rows in a half-open UTC window."""
    start_dt = datetime.combine(date(2000, 1, 1), start)
    end_dt = datetime.combine(date(2000, 1, 1), end)
    selected = []
    for row in rows:
        clock = datetime.combine(date(2000, 1, 1), row[0].time())
        if start_dt <= clock < end_dt:
            selected.append(row)
    return sorted(selected, key=lambda row: row[0])


def expected_timestamps(day: date, start: time, end: time) -> list[datetime]:
    cursor = combine(day, start)
    stop = combine(day, end)
    result = []
    while cursor < stop:
        result.append(cursor)
        cursor += timedelta(minutes=1)
    return result


def coverage_for_rows(
    rows: Iterable[tuple[datetime, float, float, float, float, int]],
    segment: str,
    day: date,
) -> dict[str, Any]:
    spec = WINDOW_SPECS[segment]
    observed_rows = sorted(rows, key=lambda row: row[0])
    observed_timestamps = [row[0] for row in observed_rows]
    expected = expected_timestamps(day, spec["start"], spec["end"])
    observed_set = set(observed_timestamps)
    missing = [item for item in expected if item not in observed_set]
    duplicates = max(0, len(observed_timestamps) - len(observed_set))
    return {
        "segment": segment,
        "date": day.isoformat(),
        "window_start_utc": combine(day, spec["start"]).isoformat(),
        "window_end_utc_exclusive": combine(day, spec["end"]).isoformat(),
        "expected_bars": spec["expected_bars"],
        "observed_bars": len(observed_rows),
        "missing_bars": len(missing),
        "duplicate_bars": duplicates,
        "missing_timestamps": [item.isoformat() for item in missing],
        "first_timestamp_utc": observed_timestamps[0].isoformat() if observed_timestamps else None,
        "last_timestamp_utc": observed_timestamps[-1].isoformat() if observed_timestamps else None,
        "complete": not missing and duplicates == 0 and len(observed_rows) == spec["expected_bars"],
    }


def direction_label(
    net_points: float,
    range_points: float,
    *,
    flat_points: float = 0.25,
    flat_efficiency: float = 0.05,
) -> str:
    if abs(net_points) <= max(flat_points, flat_efficiency * range_points):
        return "FLAT"
    return "UP" if net_points > 0 else "DOWN"


def strength_label(
    net_points: float,
    range_points: float,
    *,
    flat_points: float = 0.25,
    flat_efficiency: float = 0.05,
    moderate_efficiency: float = 0.40,
    strong_efficiency: float = 0.60,
) -> str:
    direction = direction_label(net_points, range_points, flat_points=flat_points, flat_efficiency=flat_efficiency)
    if direction == "FLAT":
        return "FLAT"
    efficiency = abs(net_points) / range_points if range_points else 0.0
    if efficiency >= strong_efficiency:
        return "STRONG"
    if efficiency >= moderate_efficiency:
        return "MODERATE"
    return "WEAK"


def measure_segment(
    rows: Iterable[tuple[datetime, float, float, float, float, int]],
    segment: str,
    day: date,
    *,
    flat_points: float = 0.25,
    flat_efficiency: float = 0.05,
    moderate_efficiency: float = 0.40,
    strong_efficiency: float = 0.60,
) -> dict[str, Any] | None:
    selected = sorted(rows, key=lambda row: row[0])
    if not selected:
        return None

    first_open = float(selected[0][1])
    last_close = float(selected[-1][4])
    highs = [float(row[2]) for row in selected]
    lows = [float(row[3]) for row in selected]
    volumes = [int(row[5]) for row in selected]
    net_points = last_close - first_open
    path_points = sum(max(0.0, float(row[2]) - float(row[3])) for row in selected)
    range_points = max(highs) - min(lows)
    coverage = coverage_for_rows(selected, segment, day)
    duration_min = len(selected)

    return {
        "segment": segment,
        "date": day.isoformat(),
        "window_start_utc": combine(day, WINDOW_SPECS[segment]["start"]).isoformat(),
        "window_end_utc_exclusive": combine(day, WINDOW_SPECS[segment]["end"]).isoformat(),
        "purpose": WINDOW_SPECS[segment]["purpose"],
        "bars": len(selected),
        "duration_min": duration_min,
        "first_open": round(first_open, 2),
        "last_close": round(last_close, 2),
        "net_points": round(net_points, 2),
        "path_points": round(path_points, 2),
        "range_points": round(range_points, 2),
        "up_excursion_points": round(max(highs) - first_open, 2),
        "down_excursion_points": round(first_open - min(lows), 2),
        "efficiency": round(abs(net_points) / path_points, 4) if path_points else 0.0,
        "direction": direction_label(
            net_points,
            range_points,
            flat_points=flat_points,
            flat_efficiency=flat_efficiency,
        ),
        "strength": strength_label(
            net_points,
            range_points,
            flat_points=flat_points,
            flat_efficiency=flat_efficiency,
            moderate_efficiency=moderate_efficiency,
            strong_efficiency=strong_efficiency,
        ),
        "total_volume": sum(volumes),
        "average_volume": round(statistics.fmean(volumes), 1),
        "max_bar_range_points": round(max(float(row[2]) - float(row[3]) for row in selected), 2),
        "coverage": coverage,
    }


def build_session_movement(
    rows_by_day: dict[date, list[tuple[datetime, float, float, float, float, int]]],
    day: date,
    *,
    flat_points: float,
    flat_efficiency: float,
    moderate_efficiency: float,
    strong_efficiency: float,
) -> dict[str, Any] | None:
    rows = rows_by_day.get(day, [])
    segments: dict[str, dict[str, Any]] = {}
    for name, spec in WINDOW_SPECS.items():
        segment_rows = slice_rows(rows, spec["start"], spec["end"])
        metric = measure_segment(
            segment_rows,
            name,
            day,
            flat_points=flat_points,
            flat_efficiency=flat_efficiency,
            moderate_efficiency=moderate_efficiency,
            strong_efficiency=strong_efficiency,
        )
        if metric is not None:
            segments[name] = metric

    if "full_movement" not in segments:
        return None

    directional = [segments[name]["direction"] for name in SEGMENT_NAMES if segments[name]["direction"] != "FLAT"]
    up_count = directional.count("UP")
    down_count = directional.count("DOWN")
    if not directional:
        dominant_direction = "FLAT"
    elif up_count == down_count:
        dominant_direction = "MIXED"
    else:
        dominant_direction = "UP" if up_count > down_count else "DOWN"

    compact_directions = [segments[name]["direction"] for name in SEGMENT_NAMES if segments[name]["direction"] != "FLAT"]
    reversal_count = sum(left != right for left, right in zip(compact_directions, compact_directions[1:]))

    return {
        "date": day.isoformat(),
        "segments": segments,
        "full_movement": segments["full_movement"],
        "characteristics": {
            "dominant_segment_direction": dominant_direction,
            "up_segment_count": up_count,
            "down_segment_count": down_count,
            "flat_segment_count": 4 - len(directional),
            "alignment_count": max(up_count, down_count),
            "reversal_count": reversal_count,
        },
    }


def previous_available_date(current: date, available: set[date]) -> date | None:
    candidates = sorted(item for item in available if item < current)
    return candidates[-1] if candidates else None


def available_dates(
    conn: duckdb.DuckDBPyConnection,
    instrument: str,
    start_day: date,
    end_day: date,
) -> set[date]:
    start = combine(start_day, time(9, 50))
    end = combine(end_day, time(10, 30))
    rows = conn.execute(
        "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min "
        "WHERE instrument = ? AND bucket >= ? AND bucket < ? "
        "AND CAST(bucket AS TIME) >= TIME '09:50:00' "
        "AND CAST(bucket AS TIME) < TIME '10:30:00'",
        [instrument, start, end],
    ).fetchall()
    return {row[0] for row in rows}


def load_scanner_sessions(scanner_data: dict[str, Any]) -> dict[str, dict[str, dict[str, Any]]]:
    result: dict[str, dict[str, dict[str, Any]]] = {}
    for resolution in ("1min", "15sec"):
        sessions = scanner_data.get("resolutions", {}).get(resolution, {}).get("sessions", [])
        by_date: dict[str, dict[str, Any]] = {}
        for session in sessions:
            day = session.get("date")
            if not day:
                raise ValueError(f"{resolution} scanner session is missing date")
            if day in by_date:
                raise ValueError(f"duplicate {resolution} scanner session for {day}")
            by_date[day] = session
        result[resolution] = by_date
    return result


def scanner_join(session: dict[str, Any] | None) -> dict[str, Any] | None:
    if session is None:
        return None
    scenario = session.get("scenario", {})
    anchors = {}
    for construct in session.get("constructs", []):
        anchors[construct.get("name", "unnamed")] = {
            "primary": construct.get("primary"),
            "direction": construct.get("direction"),
            "net_ticks": construct.get("net_ticks"),
            "range_ticks": construct.get("range_ticks"),
            "duration_bars": construct.get("duration_bars"),
            "duration_min": construct.get("duration_min"),
            "detected_start_utc": construct.get("detected_start_utc"),
            "detected_end_utc": construct.get("detected_end_utc"),
            "confidence": construct.get("confidence"),
        }
    return {
        "scenario_primary": scenario.get("primary"),
        "scenario_candidates": list(scenario.get("candidates", [])),
        "scenario_direction": scenario.get("direction"),
        "scenario_evidence": dict(scenario.get("evidence", {})),
        "anchors": anchors,
        "volume": dict(session.get("volume", {})),
    }


def direction_change(previous: str | None, current: str | None) -> str:
    if previous is None and current in {"UP", "DOWN"}:
        return f"NEWLY_{current}"
    if current is None:
        return "FLAT"
    if previous == current and previous in {"UP", "DOWN"}:
        return f"SAME_{previous}"
    if {previous, current} == {"UP", "DOWN"}:
        return "FLIPPED"
    if previous == "FLAT" and current in {"UP", "DOWN"}:
        return "FLAT_TO_DIRECTIONAL"
    if previous in {"UP", "DOWN"} and current == "FLAT":
        return "DIRECTIONAL_TO_FLAT"
    return "FLAT"


def strength_change(previous: str | None, current: str | None) -> str:
    if previous == current:
        return "SIMILAR"
    if current == "FLAT" and previous in {"WEAK", "MODERATE", "STRONG"}:
        return "FLATTER"
    if previous == "FLAT" and current in {"WEAK", "MODERATE", "STRONG"}:
        return "STRONGER"
    if previous is None or current is None:
        return "SIMILAR"
    return "STRONGER" if STRENGTH_ORDER[current] > STRENGTH_ORDER[previous] else "WEAKER"


def compare_movement(
    previous: dict[str, Any] | None,
    current: dict[str, Any] | None,
) -> dict[str, Any] | None:
    if previous is None or current is None:
        return None
    segments = {}
    for name in WINDOW_SPECS:
        before = previous["segments"][name]
        after = current["segments"][name]
        segments[name] = {
            "previous_direction": before["direction"],
            "current_direction": after["direction"],
            "direction_change": direction_change(before["direction"], after["direction"]),
            "previous_strength": before["strength"],
            "current_strength": after["strength"],
            "strength_change": strength_change(before["strength"], after["strength"]),
        }
    return {
        "segments": segments,
        "full_movement": segments["full_movement"],
    }


def count_distribution(
    rows: list[dict[str, Any]],
    key: str,
    denominator: int,
    output_key: str | None = None,
) -> list[dict[str, Any]]:
    output_name = output_key or key
    counts = Counter(str(row[key]) for row in rows)
    return [
        {output_name: value, "sessions": count, "pct": round(count / denominator * 100.0, 1), "denominator": denominator}
        for value, count in sorted(counts.items())
    ]


def grouped_scenario_distribution(
    rows: list[dict[str, Any]],
    group_key: str,
    denominator_by_group: dict[str, int],
) -> list[dict[str, Any]]:
    counts = Counter(
        (str(row[group_key]), str(row["scanner_1min"]["scenario_primary"]))
        for row in rows
        if row["scanner_1min"].get("scenario_primary") is not None
    )
    output = []
    for (group, scenario), count in sorted(counts.items()):
        denominator = denominator_by_group[group]
        output.append(
            {
                "group": group,
                "scenario": scenario,
                "sessions": count,
                "pct": round(count / denominator * 100.0, 1),
                "denominator": denominator,
            }
        )
    return output


def build_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    paired = [row for row in rows if row["status"] == "COMPLETE"]
    denominator = len(paired)
    summary_rows = []
    for row in paired:
        item = dict(row)
        item["current_full_direction"] = row["current"]["full_movement"]["direction"]
        item["current_full_strength"] = row["current"]["full_movement"]["strength"]
        item["alignment_count"] = row["characteristics"]["alignment_count"]
        item["reversal_count"] = row["characteristics"]["reversal_count"]
        summary_rows.append(item)

    agreement = sum(
        row["scanner_1min"].get("scenario_primary") == row["scanner_15sec"].get("scenario_primary")
        for row in paired
        if row["scanner_1min"].get("scenario_primary") is not None
        and row["scanner_15sec"].get("scenario_primary") is not None
    )

    direction_denominators = dict(
        Counter(row["current_full_direction"] for row in summary_rows)
    )
    strength_denominators = dict(
        Counter(row["current_full_strength"] for row in summary_rows)
    )
    alignment_denominators = dict(Counter(str(row["alignment_count"]) for row in summary_rows))

    direction_transitions = []
    strength_transitions = []
    segment_transitions: dict[str, list[dict[str, Any]]] = {}
    for name in WINDOW_SPECS:
        segment_rows = []
        for row in summary_rows:
            comparison = row["comparison"]["segments"][name]
            item = {
                "comparison": comparison,
                "scenario": row["scanner_1min"]["scenario_primary"],
            }
            segment_rows.append(item)
        segment_counts = Counter(item["comparison"]["direction_change"] for item in segment_rows)
        segment_transitions[name] = [
            {
                "transition": transition,
                "sessions": count,
                "pct": round(count / denominator * 100.0, 1),
                "denominator": denominator,
            }
            for transition, count in sorted(segment_counts.items())
        ]

    full_comparisons = [row["comparison"]["full_movement"] for row in summary_rows]
    direction_transitions = [item["direction_change"] for item in full_comparisons]
    strength_transitions = [item["strength_change"] for item in full_comparisons]

    return {
        "scanner_sessions": len(rows),
        "valid_paired_sessions": denominator,
        "missing_previous_sessions": sum(row["status"] == "MISSING_PREVIOUS" for row in rows),
        "missing_current_sessions": sum(row["status"] == "MISSING_CURRENT" for row in rows),
        "current_direction": count_distribution(
            summary_rows, "current_full_direction", denominator, output_key="direction"
        ) if denominator else [],
        "current_strength": count_distribution(
            summary_rows, "current_full_strength", denominator, output_key="strength"
        ) if denominator else [],
        "direction_transitions": [
            {"transition": value, "sessions": count, "pct": round(count / denominator * 100.0, 1), "denominator": denominator}
            for value, count in sorted(Counter(direction_transitions).items())
        ] if denominator else [],
        "strength_transitions": [
            {"transition": value, "sessions": count, "pct": round(count / denominator * 100.0, 1), "denominator": denominator}
            for value, count in sorted(Counter(strength_transitions).items())
        ] if denominator else [],
        "scenario_by_current_direction": grouped_scenario_distribution(
            summary_rows, "current_full_direction", direction_denominators
        ),
        "scenario_by_current_strength": grouped_scenario_distribution(
            summary_rows, "current_full_strength", strength_denominators
        ),
        "scenario_by_alignment_count": grouped_scenario_distribution(
            summary_rows, "alignment_count", alignment_denominators
        ),
        "scenario_by_reversal_count": grouped_scenario_distribution(
            summary_rows, "reversal_count", dict(Counter(str(row["reversal_count"]) for row in summary_rows))
        ),
        "resolution_agreement": {
            "sessions": agreement,
            "pct": round(agreement / denominator * 100.0, 1) if denominator else 0.0,
            "denominator": denominator,
        },
        "segment_direction_transitions": segment_transitions,
    }


def analyze(
    conn: duckdb.DuckDBPyConnection,
    scanner_data: dict[str, Any],
    instrument: str,
    *,
    database_path: str | None = None,
    flat_points: float = 0.25,
    flat_efficiency: float = 0.05,
    moderate_efficiency: float = 0.40,
    strong_efficiency: float = 0.60,
) -> dict[str, Any]:
    scanner_sessions = load_scanner_sessions(scanner_data)
    scanner_dates = sorted(date.fromisoformat(day) for day in scanner_sessions["1min"])
    if not scanner_dates:
        raise ValueError("scanner JSON contains no 1-minute sessions")

    query_start = min(scanner_dates) - timedelta(days=1)
    query_end = max(scanner_dates)
    observed_dates = available_dates(conn, instrument, query_start, query_end)
    rows = conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument = ? AND bucket >= ? AND bucket < ? "
        "AND CAST(bucket AS TIME) >= TIME '09:50:00' "
        "AND CAST(bucket AS TIME) < TIME '10:30:00' "
        "ORDER BY bucket",
        [instrument, combine(query_start, time(9, 50)), combine(query_end, time(10, 30))],
    ).fetchall()
    typed_rows: list[tuple[datetime, float, float, float, float, int]] = [
        (row[0], float(row[1]), float(row[2]), float(row[3]), float(row[4]), int(row[5]))
        for row in rows
    ]
    rows_by_day: dict[date, list[tuple[datetime, float, float, float, float, int]]] = {}
    for row in typed_rows:
        rows_by_day.setdefault(row[0].date(), []).append(row)

    complete_dates = {
        day
        for day, day_rows in rows_by_day.items()
        if (metric := measure_segment(day_rows, "full_movement", day)) is not None
        and metric["coverage"]["complete"]
    }

    output_rows = []
    for day in scanner_dates:
        current = build_session_movement(
            rows_by_day,
            day,
            flat_points=flat_points,
            flat_efficiency=flat_efficiency,
            moderate_efficiency=moderate_efficiency,
            strong_efficiency=strong_efficiency,
        )
        previous_day = previous_available_date(day, complete_dates)
        previous = build_session_movement(
            rows_by_day,
            previous_day,
            flat_points=flat_points,
            flat_efficiency=flat_efficiency,
            moderate_efficiency=moderate_efficiency,
            strong_efficiency=strong_efficiency,
        ) if previous_day is not None else None

        if current is None:
            status = "MISSING_CURRENT"
            reasons = ["current 09:50-10:30 coverage is incomplete or absent"]
        elif previous is None:
            status = "MISSING_PREVIOUS"
            reasons = ["no earlier date with complete 09:50-10:30 coverage"]
        else:
            status = "COMPLETE"
            reasons = []

        output_rows.append(
            {
                "status": status,
                "date": day.isoformat(),
                "previous_date": previous_day.isoformat() if previous_day else None,
                "current": current,
                "previous": previous,
                "comparison": compare_movement(previous, current),
                "characteristics": current["characteristics"] if current else {
                    "dominant_segment_direction": None,
                    "alignment_count": None,
                    "reversal_count": None,
                },
                "scanner_1min": scanner_join(scanner_sessions["1min"].get(day.isoformat())),
                "scanner_15sec": scanner_join(scanner_sessions["15sec"].get(day.isoformat())),
                "missing_data_reasons": reasons,
            }
        )

    return {
        "schema_version": "1.0",
        "generated_utc": utc_now(),
        "instrument": instrument,
        "database": database_path,
        "source_scanner": scanner_data.get("database"),
        "windows": {
            name: {
                "start_utc": spec["start"].isoformat(timespec="minutes"),
                "end_utc_exclusive": spec["end"].isoformat(timespec="minutes"),
                "expected_bars": spec["expected_bars"],
                "purpose": spec["purpose"],
            }
            for name, spec in WINDOW_SPECS.items()
        },
        "heuristics": {
            "units": "OHLC values are native NQ points from bars_1min",
            "flat_points": flat_points,
            "flat_efficiency": flat_efficiency,
            "moderate_efficiency": moderate_efficiency,
            "strong_efficiency": strong_efficiency,
            "direction_rule": "FLAT when abs(net) is at most max(flat_points, flat_efficiency * range); otherwise UP/DOWN",
            "strength_rule": "directional movement is WEAK below 0.40 efficiency, MODERATE at 0.40-0.5999, STRONG at 0.60+",
            "alignment_count": "count of the dominant non-flat direction among four 10-minute segments",
            "reversal_count": "adjacent non-flat segment direction changes; flat segments are ignored",
            "status": "descriptive and heuristic, not optimized or predictive",
        },
        "coverage": {
            "observed_dates": sorted(day.isoformat() for day in observed_dates),
            "complete_dates": sorted(day.isoformat() for day in complete_dates),
        },
        "sessions": output_rows,
        "summary": build_summary(output_rows),
    }


def markdown_report(result: dict[str, Any]) -> str:
    summary = result["summary"]
    lines = [
        "# NQ 09:50-10:30 UTC Market-Movement Layer",
        "",
        f"Generated: `{result['generated_utc']}`  ",
        f"Database: `{result['database'] or 'in-memory'}`  ",
        "Timezone: UTC; all windows are half-open.",
        "",
        "## Scope",
        "",
        "This Layer 2 report measures basic market movement around the frozen V1 event. It does not alter V1 labels or make trading predictions.",
        "",
        "| Item | Count |",
        "|---|---:|",
        f"| Scanner sessions | {summary['scanner_sessions']} |",
        f"| Complete previous/current pairs | {summary['valid_paired_sessions']} |",
        f"| Missing previous day | {summary['missing_previous_sessions']} |",
        f"| Missing current coverage | {summary['missing_current_sessions']} |",
        "",
        "## Descriptive Heuristics",
        "",
        f"- Flat direction: absolute net movement is at most max({result['heuristics']['flat_points']} points, {result['heuristics']['flat_efficiency']} x range).",
        f"- Moderate/strong: directional efficiency reaches {result['heuristics']['moderate_efficiency']} / {result['heuristics']['strong_efficiency']}.",
        "- Strength is scale-relative and intentionally coarse.",
        "",
        "## Current Full-Movement Direction",
        "",
        "| Direction | Sessions | Percent | Denominator |",
        "|---|---:|---:|---:|",
    ]
    for row in summary["current_direction"]:
        lines.append(f"| {row['direction']} | {row['sessions']} | {row['pct']:.1f}% | {row['denominator']} |")

    lines.extend([
        "",
        "## Previous -> Current Direction",
        "",
        "| Transition | Sessions | Percent | Denominator |",
        "|---|---:|---:|---:|",
    ])
    for row in summary["direction_transitions"]:
        lines.append(f"| {row['transition']} | {row['sessions']} | {row['pct']:.1f}% | {row['denominator']} |")

    lines.extend([
        "",
        "## Current Full-Movement Strength",
        "",
        "| Strength | Sessions | Percent | Denominator |",
        "|---|---:|---:|---:|",
    ])
    for row in summary["current_strength"]:
        lines.append(f"| {row['strength']} | {row['sessions']} | {row['pct']:.1f}% | {row['denominator']} |")

    lines.extend([
        "",
        "## V1 Scenario By Current Direction",
        "",
        "| Current direction | V1 1-minute scenario | Sessions | Percent | Denominator |",
        "|---|---|---:|---:|---:|",
    ])
    for row in summary["scenario_by_current_direction"]:
        lines.append(f"| {row['group']} | {row['scenario']} | {row['sessions']} | {row['pct']:.1f}% | {row['denominator']} |")

    lines.extend([
        "",
        "## V1 Scenario By Current Strength",
        "",
        "| Current strength | V1 1-minute scenario | Sessions | Percent | Denominator |",
        "|---|---|---:|---:|---:|",
    ])
    for row in summary["scenario_by_current_strength"]:
        lines.append(f"| {row['group']} | {row['scenario']} | {row['sessions']} | {row['pct']:.1f}% | {row['denominator']} |")

    lines.extend([
        "",
        "## Resolution Agreement",
        "",
        f"{summary['resolution_agreement']['sessions']}/{summary['resolution_agreement']['denominator']} = {summary['resolution_agreement']['pct']:.1f}% across complete pairs.",
        "",
        "## Per-Session Read",
        "",
        "| Date | Previous date | Current | Transition | V1 1-minute | V1 15-second | Reversals | Alignment |",
        "|---|---|---|---|---|---|---:|---:|",
    ])
    for row in result["sessions"]:
        current = row["current"]["full_movement"] if row["current"] else None
        transition = row["comparison"]["full_movement"]["direction_change"] if row["comparison"] else None
        one_min = row["scanner_1min"]["scenario_primary"] if row["scanner_1min"] else None
        fifteen_sec = row["scanner_15sec"]["scenario_primary"] if row["scanner_15sec"] else None
        lines.append(
            f"| {row['date']} | {row['previous_date'] or '-'} | "
            f"{current['direction'] + '/' + current['strength'] if current else '-'} | "
            f"{transition or '-'} | {one_min or '-'} | {fifteen_sec or '-'} | "
            f"{row['characteristics']['reversal_count'] if row['characteristics']['reversal_count'] is not None else '-'} | "
            f"{row['characteristics']['alignment_count'] if row['characteristics']['alignment_count'] is not None else '-'} |"
        )

    lines.extend([
        "",
        "## Interpretation Guardrail",
        "",
        "These are conditional frequencies from a small exploratory sample. A percentage is not a prediction, and no relationship is promoted without more data and out-of-sample testing.",
        "",
    ])
    return "\n".join(lines)


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent, text=True)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        Path(temporary_name).replace(path)
    except Exception:
        Path(temporary_name).unlink(missing_ok=True)
        raise


def write_outputs(result: dict[str, Any], output_dir: Path, date_label: str) -> tuple[Path, Path]:
    json_path = output_dir / f"market_movement_{date_label}.json"
    markdown_path = output_dir / f"market_movement_{date_label}.md"
    atomic_write(json_path, json.dumps(result, indent=2, sort_keys=False) + "\n")
    atomic_write(markdown_path, markdown_report(result))
    return json_path, markdown_path


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Join frozen V1 shape labels to 09:50-10:30 UTC market movement."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--date", type=parse_date, help="one scanner session date")
    mode.add_argument("--all-dates", action="store_true", help="run every date in scanner JSON")
    parser.add_argument("--scanner-json", type=Path, default=DEFAULT_SCANNER_JSON)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--instrument", default=INSTRUMENT)
    parser.add_argument("--flat-points", type=float, default=0.25)
    parser.add_argument("--flat-efficiency", type=float, default=0.05)
    parser.add_argument("--moderate-efficiency", type=float, default=0.40)
    parser.add_argument("--strong-efficiency", type=float, default=0.60)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    scanner_data = json.loads(args.scanner_json.read_text(encoding="utf-8"))
    if args.date is not None:
        scanner_dates = {
            session["date"]
            for session in scanner_data.get("resolutions", {}).get("1min", {}).get("sessions", [])
        }
        if args.date.isoformat() not in scanner_dates:
            raise ValueError(f"{args.date.isoformat()} is not present in the scanner JSON")
        scanner_data["resolutions"]["1min"]["sessions"] = [
            session
            for session in scanner_data["resolutions"]["1min"]["sessions"]
            if session["date"] == args.date.isoformat()
        ]
        scanner_data["resolutions"]["15sec"]["sessions"] = [
            session
            for session in scanner_data["resolutions"]["15sec"].get("sessions", [])
            if session["date"] == args.date.isoformat()
        ]
        date_label = args.date.isoformat()
    else:
        date_label = "all"

    conn = duckdb.connect(str(args.db), read_only=True)
    try:
        result = analyze(
            conn,
            scanner_data,
            args.instrument,
            database_path=str(args.db),
            flat_points=args.flat_points,
            flat_efficiency=args.flat_efficiency,
            moderate_efficiency=args.moderate_efficiency,
            strong_efficiency=args.strong_efficiency,
        )
    finally:
        conn.close()

    json_path, markdown_path = write_outputs(result, args.output_dir, date_label)
    summary = result["summary"]
    print(
        f"Layer 2 complete: scanner={summary['scanner_sessions']}, "
        f"paired={summary['valid_paired_sessions']}, "
        f"missing_previous={summary['missing_previous_sessions']}, "
        f"json={json_path}, markdown={markdown_path}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, ValueError, duckdb.Error, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
