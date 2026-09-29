"""Small 1-minute measurement core for the 10:20-11:15 UTC study."""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

import duckdb


DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
INSTRUMENT = "NQ"
Row = tuple[datetime, float, float, float, float, int]

WINDOWS = {
    "discovery": (time(10, 15), time(11, 15), 60),
    "prior": (time(9, 50), time(10, 20), 30),
    "volume_baseline": (time(10, 0), time(11, 0), 60),
    "early_turn": (time(10, 20), time(10, 35), 15),
    "continuation": (time(10, 35), time(10, 48), 13),
    "contest": (time(10, 48), time(10, 55), 7),
    "pre_transition": (time(10, 55), time(11, 0), 5),
    "follow_through": (time(11, 0), time(11, 15), 15),
}
FLAT_POINTS = 0.25
FLAT_EFFICIENCY = 0.05
MODERATE_EFFICIENCY = 0.40
STRONG_EFFICIENCY = 0.60
LOCAL_SPIKE_RATIO = 1.30
MIN_LEG_POINTS = 0.50
MIN_RECOVERY_RATIO = 0.50


def round_value(value: float | int | None, digits: int = 2) -> float | int | None:
    return None if value is None else round(float(value), digits)


def slice_rows(rows: Iterable[Row], start: time, end: time) -> list[Row]:
    """Select a half-open UTC window, including overnight minute rollover."""
    selected = []
    for row in rows:
        clock = datetime.combine(date(2000, 1, 1), row[0].time())
        if datetime.combine(date(2000, 1, 1), start) <= clock < datetime.combine(date(2000, 1, 1), end):
            selected.append(row)
    return sorted(selected, key=lambda item: item[0])


def expected_timestamps(day: date, start: time, end: time) -> list[datetime]:
    cursor = datetime.combine(day, start)
    stop = datetime.combine(day, end)
    result = []
    while cursor < stop:
        result.append(cursor)
        cursor += timedelta(minutes=1)
    return result


def coverage_for_rows(rows: Iterable[Row], segment: str, day: date) -> dict[str, Any]:
    observed = sorted(rows, key=lambda item: item[0])
    expected = expected_timestamps(day, *WINDOWS[segment][:2])
    expected_bars = WINDOWS[segment][2]
    stamps = [item[0] for item in observed]
    missing = [stamp for stamp in expected if stamp not in set(stamps)]
    return {
        "segment": segment,
        "date": day.isoformat(),
        "expected_bars": expected_bars,
        "observed_bars": len(observed),
        "missing_bars": len(missing),
        "duplicate_bars": max(0, len(stamps) - len(set(stamps))),
        "missing_timestamps": [stamp.isoformat() for stamp in missing],
        "complete": not missing and len(observed) == expected_bars and len(stamps) == len(set(stamps)),
    }


def direction_label(net_points: float, range_points: float) -> str:
    if abs(net_points) <= max(FLAT_POINTS, FLAT_EFFICIENCY * range_points):
        return "FLAT"
    return "UP" if net_points > 0 else "DOWN"


def strength_label(net_points: float, range_points: float) -> str:
    direction = direction_label(net_points, range_points)
    if direction == "FLAT":
        return "FLAT"
    efficiency = abs(net_points) / range_points if range_points else 0.0
    if efficiency >= STRONG_EFFICIENCY:
        return "STRONG"
    if efficiency >= MODERATE_EFFICIENCY:
        return "MODERATE"
    return "WEAK"


def _local_average(rows: list[Row], start: time, minutes: int = 10) -> float | None:
    start_dt = datetime.combine(date(2000, 1, 1), start)
    values = [
        int(row[5])
        for row in rows
        if start_dt - timedelta(minutes=minutes) <= datetime.combine(date(2000, 1, 1), row[0].time()) < start_dt
    ]
    return sum(values) / len(values) if values else None


def measure_segment(
    rows: Iterable[Row],
    segment: str,
    day: date,
    *,
    baseline_average_volume: float | None = None,
    local_baseline_average: float | None = None,
) -> dict[str, Any] | None:
    selected = sorted(rows, key=lambda item: item[0])
    if not selected:
        return None
    first_open = float(selected[0][1])
    last_close = float(selected[-1][4])
    highs = [float(row[2]) for row in selected]
    lows = [float(row[3]) for row in selected]
    volumes = [int(row[5]) for row in selected]
    net = last_close - first_open
    path = sum(float(row[2]) - float(row[3]) for row in selected)
    range_points = max(highs) - min(lows)
    average_volume = sum(volumes) / len(volumes)
    session_ratio = average_volume / baseline_average_volume if baseline_average_volume else None
    local_ratio = average_volume / local_baseline_average if local_baseline_average else None
    return {
        "segment": segment,
        "date": day.isoformat(),
        "bars": len(selected),
        "duration_min": float(len(selected)),
        "first_open": round(first_open, 2),
        "last_close": round(last_close, 2),
        "net_points": round(net, 2),
        "path_points": round(path, 2),
        "range_points": round(range_points, 2),
        "up_excursion_points": round(max(highs) - first_open, 2),
        "down_excursion_points": round(first_open - min(lows), 2),
        "efficiency": round(abs(net) / path, 4) if path else 0.0,
        "direction": direction_label(net, range_points),
        "strength": strength_label(net, range_points),
        "total_volume": sum(volumes),
        "average_volume": round(average_volume, 1),
        "volume": {
            "session_average": round(baseline_average_volume, 1) if baseline_average_volume is not None else None,
            "session_ratio": round(session_ratio, 4) if session_ratio is not None else None,
            "local_baseline_average": round(local_baseline_average, 1) if local_baseline_average is not None else None,
            "local_ratio": round(local_ratio, 4) if local_ratio is not None else None,
            "local_spike": local_ratio is not None and local_ratio >= LOCAL_SPIKE_RATIO,
        },
        "coverage": coverage_for_rows(selected, segment, day),
    }


def _leg(rows: list[Row]) -> dict[str, Any]:
    first_open = float(rows[0][1])
    last_close = float(rows[-1][4])
    net = last_close - first_open
    range_points = max(float(row[2]) for row in rows) - min(float(row[3]) for row in rows)
    return {
        "start_utc": rows[0][0].isoformat(),
        "end_utc": rows[-1][0].isoformat(),
        "bars": len(rows),
        "duration_min": float(len(rows)),
        "net_points": round(net, 2),
        "range_points": round(range_points, 2),
        "direction": direction_label(net, range_points),
        "efficiency": round(abs(net) / sum(float(row[2]) - float(row[3]) for row in rows), 4),
    }


def detect_v_shape(rows: Iterable[Row]) -> dict[str, Any]:
    selected = sorted(rows, key=lambda item: item[0])
    best: tuple[float, dict[str, Any]] | None = None
    for turn in range(1, len(selected) - 2):
        for left_len in range(2, 7):
            left_start = turn - left_len + 1
            if left_start < 0:
                continue
            for right_len in range(2, 7):
                right_end = turn + right_len
                if right_end > len(selected):
                    continue
                left = _leg(selected[left_start : turn + 1])
                right = _leg(selected[turn:right_end])
                if left["direction"] == right["direction"] or left["direction"] == "FLAT" or right["direction"] == "FLAT":
                    continue
                left_size = abs(float(left["net_points"]))
                right_size = abs(float(right["net_points"]))
                if min(left_size, right_size) < MIN_LEG_POINTS:
                    continue
                recovery = min(left_size, right_size) / max(left_size, right_size)
                if recovery < MIN_RECOVERY_RATIO:
                    continue
                shape = "V" if left["direction"] == "DOWN" else "REVERSE_V"
                confidence = "MEASURED" if recovery >= 0.75 else "PARTIAL"
                candidate = {
                    "shape": shape,
                    "confidence": confidence,
                    "turn_timestamp_utc": selected[turn][0].isoformat(),
                    "left_direction": left["direction"],
                    "right_direction": right["direction"],
                    "left_leg": left,
                    "right_leg": right,
                    "recovery_ratio": round(recovery, 4),
                    "range_points": round(max(float(left["range_points"]), float(right["range_points"])), 2),
                }
                score = left_size + right_size + recovery
                if best is None or score > best[0]:
                    best = (score, candidate)
    if best is None:
        return {"shape": "NONE", "confidence": "NONE", "turn_timestamp_utc": None, "left_direction": None, "right_direction": None, "left_leg": None, "right_leg": None, "recovery_ratio": None, "range_points": None}
    return best[1]


def measure_contest(rows: Iterable[Row], prior_rows: Iterable[Row], day: date, baseline_average_volume: float | None = None) -> dict[str, Any]:
    selected = sorted(rows, key=lambda item: item[0])
    prior = sorted(prior_rows, key=lambda item: item[0])[-10:]
    local_average = _local_average(prior, time(10, 48))
    metric = measure_segment(selected, "contest", day, baseline_average_volume=baseline_average_volume, local_baseline_average=local_average)
    if metric is None:
        return {"contest_proxy": False, "reason": "NO_DATA", "efficiency": None, "volume": {}, "boundary_failure": None}
    prior_high = max((float(row[2]) for row in prior), default=float(selected[0][1]))
    prior_low = min((float(row[3]) for row in prior), default=float(selected[0][1]))
    upper_failure = max(float(row[2]) for row in selected) <= prior_high
    lower_failure = min(float(row[3]) for row in selected) >= prior_low
    prior_direction = direction_label(float(prior[-1][4]) - float(prior[0][1]), max(float(row[2]) for row in prior) - min(float(row[3]) for row in prior)) if prior else "FLAT"
    boundary_failure = upper_failure if prior_direction == "UP" else lower_failure if prior_direction == "DOWN" else upper_failure and lower_failure
    volume_spike = bool(metric["volume"]["local_ratio"] is not None and metric["volume"]["local_ratio"] >= LOCAL_SPIKE_RATIO)
    low_efficiency = float(metric["efficiency"]) <= MODERATE_EFFICIENCY
    return {
        "contest_proxy": volume_spike and low_efficiency and boundary_failure,
        "reason": "MEASURED" if volume_spike and low_efficiency and boundary_failure else "NOT_CONTEST",
        "prior_direction": prior_direction,
        "efficiency": metric["efficiency"],
        "volume": metric["volume"],
        "boundary_high": round(prior_high, 2),
        "boundary_low": round(prior_low, 2),
        "upper_failure": upper_failure,
        "lower_failure": lower_failure,
        "boundary_failure": boundary_failure,
        "volume_spike": volume_spike,
        "low_efficiency": low_efficiency,
    }


def build_session(rows: Iterable[Row], day: date) -> dict[str, Any]:
    ordered = sorted(rows, key=lambda item: item[0])
    baseline_rows = slice_rows(ordered, *WINDOWS["volume_baseline"][:2])
    baseline_average = sum(int(row[5]) for row in baseline_rows) / len(baseline_rows) if baseline_rows else None
    discovery = slice_rows(ordered, *WINDOWS["discovery"][:2])
    segments: dict[str, Any] = {}
    for name in ("early_turn", "continuation", "contest", "pre_transition", "follow_through"):
        start, end, _ = WINDOWS[name]
        selected = slice_rows(ordered, start, end)
        local_average = _local_average(ordered, start)
        metric = measure_segment(selected, name, day, baseline_average_volume=baseline_average, local_baseline_average=local_average)
        if metric is not None:
            segments[name] = metric
    prior = measure_segment(slice_rows(ordered, *WINDOWS["prior"][:2]), "prior", day, baseline_average_volume=baseline_average, local_baseline_average=None)
    shape = detect_v_shape(slice_rows(ordered, *WINDOWS["early_turn"][:2]))
    contest = measure_contest(slice_rows(ordered, *WINDOWS["contest"][:2]), slice_rows(ordered, time(10, 38), time(10, 48)), day, baseline_average)
    coverage = coverage_for_rows(discovery, "discovery", day)
    return {
        "date": day.isoformat(),
        "status": "COMPLETE" if coverage["complete"] else "INCOMPLETE",
        "coverage": coverage,
        "prior": prior,
        "segments": segments,
        "shape": shape,
        "contest": contest,
        "volume_baseline_average": round(baseline_average, 1) if baseline_average is not None else None,
    }


def aggregate_results(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    valid = [session for session in sessions if session.get("status") == "COMPLETE"]
    denominator = len(valid)
    shapes = Counter(str(session.get("shape", {}).get("shape", "NONE")) for session in valid)
    contest_count = sum(bool(session.get("contest", {}).get("contest_proxy")) for session in valid)
    shape_summary = {name: {"count": shapes.get(name, 0), "denominator": denominator, "rate": round(100 * shapes.get(name, 0) / denominator, 1) if denominator else 0.0} for name in ("V", "REVERSE_V", "NONE")}
    return {
        "valid_sessions": denominator,
        "incomplete_sessions": len(sessions) - denominator,
        "shape_observed_recurrence": shape_summary,
        "contest_observed_recurrence": {"count": contest_count, "denominator": denominator, "rate": round(100 * contest_count / denominator, 1) if denominator else 0.0},
        "future_likelihood_eligible": denominator >= 30,
    }


def load_rows(conn: duckdb.DuckDBPyConnection, day: date) -> list[Row]:
    start = datetime.combine(day, time(9, 50))
    end = datetime.combine(day, time(11, 15))
    rows = conn.execute("SELECT bucket, open, high, low, close, volume FROM bars_1min WHERE instrument = ? AND bucket >= ? AND bucket < ? ORDER BY bucket", [INSTRUMENT, start, end]).fetchall()
    return [(row[0], float(row[1]), float(row[2]), float(row[3]), float(row[4]), int(row[5])) for row in rows]
