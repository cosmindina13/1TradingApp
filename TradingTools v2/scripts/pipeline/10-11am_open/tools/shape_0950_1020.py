"""Direction-neutral movement-shape scanner for NQ 09:50-10:20 UTC.

The scanner measures the user-described path in auditable pieces rather than
forcing every session into one chart pattern.  The fixed clock slices are
measurement lenses; the labels are assigned from price excursion, overlap,
efficiency, and bar expansion.  UP/DOWN is retained as a secondary descriptor.

Core window: 09:50:00 <= bucket < 10:20:00 UTC
Context:     09:45:00 <= bucket < 10:25:00 UTC

The 1-minute thresholds are calibrated from the available complete sessions.
The 15-second pass maps those definitions with duration- and range-aware
overlays; it is explicitly marked as a refinement, not an independent claim.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

import duckdb

# Population and the net/range/path primitives are owned by `shared/`; the
# scanner keeps only its shape taxonomy and calibrated thresholds.
import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[2]))
from shared.measurements import segment_metrics  # noqa: E402
from shared.population import usable_sessions  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402


DB_PATH = str(_paths.REPLAY_DB)
DEFAULT_OUTPUT_DIR = Path(
    "E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/findings"
)
TICK = 0.25
INSTRUMENT = "NQ"

CORE_START = time(9, 50, 0)
CORE_END = time(10, 20, 0)
CONTEXT_START = time(9, 45, 0)
CONTEXT_END = time(10, 25, 0)

RESOLUTIONS = {
    "1min": {
        "table": "bars_1min",
        "expected_bars": 40,
        "bar_seconds": 60,
        "label": "1-minute",
    },
    "15sec": {
        "table": "bars_15sec",
        "expected_bars": 160,
        "bar_seconds": 15,
        "label": "15-second",
    },
}

ANCHORS = (
    ("initial", time(9, 50), time(9, 55)),
    ("response", time(9, 55), time(9, 56)),
    ("follow", time(9, 56), time(10, 7)),
    ("counter", time(10, 6), time(10, 10)),
    ("bridge", time(10, 10), time(10, 15)),
    ("late", time(10, 15), time(10, 20)),
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def round_value(value: float | int | None, digits: int = 2) -> float | int | None:
    if value is None:
        return None
    return round(float(value), digits)


def quantile(values: list[float], probability: float) -> float | None:
    if not values:
        return None
    ordered = sorted(float(value) for value in values)
    position = (len(ordered) - 1) * probability
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return ordered[low]
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def metric_summary(values: list[float | int | None]) -> dict[str, Any]:
    clean = [float(value) for value in values if value is not None]
    if not clean:
        return {"n": 0, "avg": None, "median": None, "p25": None, "p75": None, "min": None, "max": None}
    return {
        "n": len(clean),
        "avg": round(statistics.fmean(clean), 2),
        "median": round(statistics.median(clean), 2),
        "p25": round_value(quantile(clean, 0.25)),
        "p75": round_value(quantile(clean, 0.75)),
        "min": round(min(clean), 2),
        "max": round(max(clean), 2),
    }


def direction_name(value: float | None, flat_threshold: float = 0.0) -> str:
    if value is None:
        return "UNKNOWN"
    if abs(value) <= flat_threshold:
        return "FLAT"
    return "UP" if value > 0 else "DOWN"


def sign_of(value: float | None) -> int:
    if value is None:
        return 0
    if value > 0:
        return 1
    if value < 0:
        return -1
    return 0


def json_safe(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_safe(item) for item in value]
    return value


def bar_dict(row: tuple[Any, ...]) -> dict[str, Any]:
    bucket, open_price, high, low, close, volume = row
    high_low = max(float(high) - float(low), 0.000001)
    body = abs(float(close) - float(open_price))
    return {
        "ts": bucket,
        "open": float(open_price),
        "high": float(high),
        "low": float(low),
        "close": float(close),
        "volume": int(volume),
        "net_ticks": (float(close) - float(open_price)) / TICK,
        "range_ticks": (float(high) - float(low)) / TICK,
        "body_ticks": body / TICK,
        "body_pct": body / high_low,
        "upper_wick_ticks": (float(high) - max(float(open_price), float(close))) / TICK,
        "lower_wick_ticks": (min(float(open_price), float(close)) - float(low)) / TICK,
    }


def in_window(row: tuple[Any, ...], start: time, end: time) -> bool:
    current = row[0].time().replace(tzinfo=None)
    return start <= current < end


def slice_rows(rows: list[tuple[Any, ...]], start: time, end: time) -> list[tuple[Any, ...]]:
    return [row for row in rows if in_window(row, start, end)]


def path_metrics(rows: list[tuple[Any, ...]], bar_seconds: int) -> dict[str, Any] | None:
    if not rows:
        return None
    first_open = float(rows[0][1])
    last_close = float(rows[-1][4])
    highs = [float(row[2]) for row in rows]
    lows = [float(row[3]) for row in rows]
    # net / range / path come from the shared primitive. Efficiency does NOT:
    # segment_metrics reports |net|/range, while this scanner's thresholds are
    # calibrated on |net|/path (docs/KNOWN_ISSUES.md "Notes that are not
    # defects"). Substituting one for the other would move every calibrated
    # label, so the scanner keeps its own efficiency in the return block.
    segment = segment_metrics(rows)
    net_ticks = float(segment["net_points"]) / TICK
    path_ticks = float(segment["path_points"]) / TICK
    range_ticks = float(segment["range_points"]) / TICK
    return {
        "start_utc": rows[0][0].isoformat(),
        "end_utc": rows[-1][0].isoformat(),
        "bars": len(rows),
        "duration_bars": len(rows),
        "duration_min": round(len(rows) * bar_seconds / 60.0, 3),
        "first_open": round(first_open, 2),
        "last_close": round(last_close, 2),
        "net_ticks": round(net_ticks, 2),
        "net_points": round(net_ticks * TICK, 2),
        "path_ticks": round(path_ticks, 2),
        "range_ticks": round(range_ticks, 2),
        "up_excursion_ticks": round((max(highs) - first_open) / TICK, 2),
        "down_excursion_ticks": round((first_open - min(lows)) / TICK, 2),
        "efficiency": round(abs(net_ticks) / path_ticks, 4) if path_ticks else 0.0,
        "avg_range_ticks": round(statistics.fmean((float(row[2]) - float(row[3])) / TICK for row in rows), 2),
        "avg_volume": round(statistics.fmean(int(row[5]) for row in rows), 1),
        "max_bar_range_ticks": round(max((float(row[2]) - float(row[3])) / TICK for row in rows), 2),
        "max_bar_net_ticks": round(max(abs((float(row[4]) - float(row[1])) / TICK) for row in rows), 2),
    }


def volume_metrics(rows: list[tuple[Any, ...]]) -> dict[str, Any]:
    pre = slice_rows(rows, time(9, 45), time(9, 50))
    core = slice_rows(rows, CORE_START, CORE_END)
    post = slice_rows(rows, time(10, 20), CONTEXT_END)

    def average(items: list[tuple[Any, ...]]) -> float | None:
        return statistics.fmean(int(item[5]) for item in items) if items else None

    pre_avg = average(pre)
    core_avg = average(core)
    post_avg = average(post)
    return {
        "pre_core_avg": round(pre_avg, 1) if pre_avg is not None else None,
        "core_avg": round(core_avg, 1) if core_avg is not None else None,
        "post_core_avg": round(post_avg, 1) if post_avg is not None else None,
        "core_to_pre_ratio": round(core_avg / pre_avg, 3) if core_avg is not None and pre_avg else None,
        "post_to_pre_ratio": round(post_avg / pre_avg, 3) if post_avg is not None and pre_avg else None,
    }


def find_consolidation_band(
    rows: list[tuple[Any, ...]], min_bars: int, band_max_ticks: float, chop_max_ticks: float
) -> dict[str, Any] | None:
    best: dict[str, Any] | None = None
    for start in range(len(rows)):
        high = float(rows[start][2])
        low = float(rows[start][3])
        for end in range(start, len(rows)):
            high = max(high, float(rows[end][2]))
            low = min(low, float(rows[end][3]))
            count = end - start + 1
            if count < min_bars:
                continue
            net_ticks = (float(rows[end][4]) - float(rows[start][1])) / TICK
            height_ticks = (high - low) / TICK
            if abs(net_ticks) > chop_max_ticks or height_ticks > band_max_ticks:
                continue
            candidate = {
                "start_utc": rows[start][0].isoformat(),
                "end_utc": rows[end][0].isoformat(),
                "bars": count,
                "high": high,
                "low": low,
                "height_ticks": round(height_ticks, 2),
                "height_points": round(height_ticks * TICK, 2),
                "net_ticks": round(net_ticks, 2),
            }
            if best is None or count > best["bars"] or (count == best["bars"] and candidate["height_ticks"] < best["height_ticks"]):
                best = candidate
    return best


def bar_is_large(bar: dict[str, Any], thresholds: dict[str, Any]) -> bool:
    return (
        bar["range_ticks"] >= thresholds["large_bar_range_ticks"]
        and abs(bar["net_ticks"]) >= thresholds["impulse_net_min_ticks"]
    )


def bar_is_rejection(bar: dict[str, Any], prior_sign: int, thresholds: dict[str, Any]) -> bool:
    if prior_sign == 0:
        return False
    opposing_wick = bar["upper_wick_ticks"] if prior_sign > 0 else bar["lower_wick_ticks"]
    return (
        sign_of(bar["net_ticks"]) == -prior_sign
        and abs(bar["net_ticks"]) >= max(8.0, thresholds["rejection_wick_min_ticks"])
        and opposing_wick >= thresholds["rejection_wick_min_ticks"]
        and bar["body_pct"] <= 0.50
    )


def best_directional_span(
    rows: list[tuple[Any, ...]],
    target_sign: int,
    min_net_ticks: float,
    min_efficiency: float,
    bar_seconds: int,
) -> dict[str, Any] | None:
    """Return the strongest contiguous open-to-close run in one direction.

    A construct's duration is the span that actually supplied its evidence.  The
    enclosing clock anchor remains available in ``metrics`` as context, but it
    must not inflate a three-bar consolidation into a five-minute event.
    """
    candidates: list[dict[str, Any]] = []
    start: int | None = None
    for index, row in enumerate(rows):
        bar = bar_dict(row)
        current_sign = sign_of(bar["net_ticks"])
        if current_sign == target_sign:
            if start is None:
                start = index
            continue
        if start is not None:
            metrics = path_metrics(rows[start:index], bar_seconds)
            if (
                metrics is not None
                and sign_of(metrics["net_ticks"]) == target_sign
                and abs(float(metrics["net_ticks"])) >= min_net_ticks
                and float(metrics["efficiency"]) >= min_efficiency
            ):
                metrics["qualifying_bars"] = index - start
                candidates.append(metrics)
            start = None
    if start is not None:
        metrics = path_metrics(rows[start:], bar_seconds)
        if (
            metrics is not None
            and sign_of(metrics["net_ticks"]) == target_sign
            and abs(float(metrics["net_ticks"])) >= min_net_ticks
            and float(metrics["efficiency"]) >= min_efficiency
        ):
            metrics["qualifying_bars"] = len(rows) - start
            candidates.append(metrics)
    if not candidates:
        return None
    return max(candidates, key=lambda item: (abs(float(item["net_ticks"])), int(item["duration_bars"])))


def span_for_indices(
    rows: list[tuple[Any, ...]], indices: list[int], bar_seconds: int
) -> dict[str, Any] | None:
    if not indices:
        return None
    start = min(indices)
    end = max(indices)
    metrics = path_metrics(rows[start : end + 1], bar_seconds)
    if metrics is None:
        return None
    metrics["qualifying_bars"] = len(indices)
    return metrics


def span_for_timestamps(
    rows: list[tuple[Any, ...]], start_utc: str, end_utc: str, bar_seconds: int
) -> dict[str, Any] | None:
    indices = [
        index
        for index, row in enumerate(rows)
        if start_utc <= row[0].isoformat() <= end_utc
    ]
    return span_for_indices(rows, indices, bar_seconds)


def breakout_span(
    rows: list[tuple[Any, ...]],
    prior_band: dict[str, Any] | None,
    prior_sign: int,
    bar_seconds: int,
) -> dict[str, Any] | None:
    if prior_band is None or prior_sign == 0:
        return None
    exit_index = None
    for index, row in enumerate(rows):
        close = float(row[4])
        if prior_sign > 0 and close > float(prior_band["high"]):
            exit_index = index
            break
        if prior_sign < 0 and close < float(prior_band["low"]):
            exit_index = index
            break
    if exit_index is None:
        return None
    end = exit_index
    while end + 1 < len(rows) and sign_of(bar_dict(rows[end + 1])["net_ticks"]) == prior_sign:
        end += 1
    return span_for_indices(rows, list(range(exit_index, end + 1)), bar_seconds)


def classify_anchor(
    name: str,
    rows: list[tuple[Any, ...]],
    bar_seconds: int,
    prior_direction: str,
    prior_metrics: dict[str, Any] | None,
    prior_band: dict[str, Any] | None,
    thresholds: dict[str, Any],
) -> dict[str, Any]:
    metrics = path_metrics(rows, bar_seconds)
    if metrics is None:
        return {
            "name": name,
            "start_utc": None,
            "end_utc": None,
            "detected_start_utc": None,
            "detected_end_utc": None,
            "primary": "NO_DATA",
            "direction": "UNKNOWN",
            "metrics": None,
            "detected_metrics": None,
            "duration_bars": None,
            "duration_min": None,
            "anchor_duration_bars": None,
            "anchor_duration_min": None,
            "flags": [],
            "band": None,
            "confidence": "NONE",
            "large_bar_count": 0,
            "rejection_bar_count": 0,
        }

    bars = [bar_dict(row) for row in rows]
    prior_sign = 1 if prior_direction == "UP" else (-1 if prior_direction == "DOWN" else 0)
    net = float(metrics["net_ticks"])
    efficiency = float(metrics["efficiency"])
    impulse_min = float(thresholds["impulse_net_min_ticks"])
    chop_max = float(thresholds["chop_net_max_ticks"])
    large_bars = [bar for bar in bars if bar_is_large(bar, thresholds)]
    rejection_bars = [bar for bar in bars if bar_is_rejection(bar, prior_sign, thresholds)]
    band = find_consolidation_band(
        rows,
        int(thresholds["min_consolidation_bars"]),
        float(thresholds["consolidation_band_max_ticks"]),
        chop_max,
    )
    acceleration = bool(large_bars)
    rejection = bool(rejection_bars)
    consolidation = band is not None
    continuation = bool(
        prior_sign
        and net * prior_sign >= impulse_min
        and efficiency >= float(thresholds["continuation_efficiency_min"])
    )
    counter_attempt = bool(
        prior_sign and net * prior_sign <= -impulse_min
    )
    prior_net = abs(float(prior_metrics["net_ticks"])) if prior_metrics else 0.0
    retracement_ratio = abs(net) / prior_net if prior_net else 0.0
    reversal = bool(
        counter_attempt
        and (
            abs(net) >= impulse_min * 1.25
            or retracement_ratio >= float(thresholds["retracement_min_ratio"])
        )
    )
    breakout = bool(
        prior_band
        and prior_sign
        and (
            (prior_sign > 0 and metrics["last_close"] > float(prior_band["high"]) + impulse_min * TICK)
            or (prior_sign < 0 and metrics["last_close"] < float(prior_band["low"]) - impulse_min * TICK)
        )
        and abs(net) >= impulse_min
        and efficiency >= float(thresholds["continuation_efficiency_min"])
    )
    flags = []
    if acceleration:
        flags.append("ACCELERATION")
    if rejection:
        flags.append("REJECTION")
    if consolidation:
        flags.append("CONSOLIDATION")
    if continuation:
        flags.append("CONTINUATION")
    if counter_attempt:
        flags.append("COUNTER_LEG")
    if reversal:
        flags.append("REVERSAL")
    if breakout:
        flags.append("BREAKOUT")

    flat = abs(net) <= chop_max
    if name == "initial":
        if abs(net) >= impulse_min and efficiency >= float(thresholds["continuation_efficiency_min"]):
            primary = "IMPULSE"
        elif consolidation:
            primary = "CONSOLIDATION"
        elif flat:
            primary = "FLAT"
        else:
            primary = "MIXED"
    elif name == "response":
        if rejection:
            primary = "REJECTION"
        elif continuation:
            primary = "CONTINUATION"
        elif consolidation:
            primary = "CONSOLIDATION"
        elif flat:
            primary = "FLAT"
        else:
            primary = "MIXED"
    elif name == "follow":
        if reversal:
            primary = "REVERSAL"
        elif acceleration:
            primary = "ACCELERATION"
        elif continuation:
            primary = "CONTINUATION"
        elif counter_attempt:
            primary = "COUNTER_LEG"
        elif consolidation:
            primary = "CONSOLIDATION"
        elif flat:
            primary = "FLAT"
        else:
            primary = "MIXED"
    elif name == "counter":
        if reversal:
            primary = "REVERSAL"
        elif counter_attempt:
            primary = "COUNTER_LEG"
        elif acceleration:
            primary = "ACCELERATION"
        elif continuation:
            primary = "CONTINUATION"
        elif consolidation:
            primary = "CONSOLIDATION"
        elif flat:
            primary = "FLAT"
        else:
            primary = "MIXED"
    elif name in {"bridge", "late"}:
        if breakout:
            primary = "BREAKOUT"
        elif reversal:
            primary = "REVERSAL"
        elif acceleration:
            primary = "ACCELERATION"
        elif continuation:
            primary = "CONTINUATION"
        elif counter_attempt:
            primary = "COUNTER_LEG"
        elif consolidation:
            primary = "CONSOLIDATION"
        elif flat:
            primary = "FLAT"
        else:
            primary = "MIXED"
    else:
        primary = "MIXED"

    clear_labels = {"IMPULSE", "REJECTION", "CONTINUATION", "REVERSAL", "CONSOLIDATION", "ACCELERATION", "COUNTER_LEG", "BREAKOUT"}
    confidence = "HIGH" if primary in clear_labels and len(flags) <= 2 else ("PARTIAL" if primary != "NO_DATA" else "NONE")
    detected_metrics: dict[str, Any] | None = None
    if primary == "CONSOLIDATION" and band is not None:
        detected_metrics = span_for_timestamps(rows, band["start_utc"], band["end_utc"], bar_seconds)
    elif primary == "BREAKOUT":
        detected_metrics = breakout_span(rows, prior_band, prior_sign, bar_seconds)
    elif primary == "REJECTION" and rejection_bars:
        rejection_indices = [index for index, bar in enumerate(bars) if bar in rejection_bars]
        detected_metrics = span_for_indices(rows, rejection_indices, bar_seconds)
    elif primary == "ACCELERATION" and large_bars:
        acceleration_indices = [index for index, bar in enumerate(bars) if bar in large_bars]
        detected_metrics = span_for_indices(rows, acceleration_indices, bar_seconds)
    elif primary in {"IMPULSE", "CONTINUATION"}:
        target_sign = sign_of(net)
        detected_metrics = best_directional_span(
            rows,
            target_sign,
            impulse_min,
            float(thresholds["continuation_efficiency_min"]),
            bar_seconds,
        )
    elif primary == "COUNTER_LEG":
        detected_metrics = best_directional_span(
            rows,
            -prior_sign,
            impulse_min,
            0.0,
            bar_seconds,
        )
    elif primary == "REVERSAL":
        detected_metrics = best_directional_span(
            rows,
            -prior_sign,
            1.0,
            0.0,
            bar_seconds,
        )

    detected = detected_metrics or {}
    return {
        "name": name,
        "start_utc": metrics["start_utc"],
        "end_utc": metrics["end_utc"],
        "detected_start_utc": detected.get("start_utc"),
        "detected_end_utc": detected.get("end_utc"),
        "primary": primary,
        "direction": direction_name(net, chop_max),
        "metrics": metrics,
        "detected_metrics": detected_metrics,
        "duration_bars": detected.get("duration_bars"),
        "duration_min": detected.get("duration_min"),
        "anchor_duration_bars": metrics["duration_bars"],
        "anchor_duration_min": metrics["duration_min"],
        "flags": flags,
        "band": band,
        "confidence": confidence,
        "large_bar_count": len(large_bars),
        "rejection_bar_count": len(rejection_bars),
    }


def classify_scenario(constructs: list[dict[str, Any]], thresholds: dict[str, Any]) -> dict[str, Any]:
    by_name = {item["name"]: item for item in constructs}
    initial = by_name["initial"]
    response = by_name["response"]
    follow = by_name["follow"]
    counter = by_name["counter"]
    bridge = by_name["bridge"]
    late = by_name["late"]
    impulse_min = float(thresholds["impulse_net_min_ticks"])

    def net(name: str) -> float:
        metrics = by_name[name].get("metrics") or {}
        return float(metrics.get("net_ticks") or 0.0)

    initial_sign = sign_of(net("initial"))
    counter_attempt = counter["primary"] in {"COUNTER_LEG", "REVERSAL", "REJECTION"} or (
        initial_sign and net("counter") * initial_sign <= -impulse_min
    )
    resumed_initial = bool(
        initial_sign
        and (
            net("bridge") * initial_sign >= impulse_min
            or net("late") * initial_sign >= impulse_min
        )
    )
    counter_success = bool(
        counter["primary"] == "REVERSAL"
        or (
            counter_attempt
            and initial_sign
            and net("late") * initial_sign <= -impulse_min
            and abs(net("late")) >= impulse_min
        )
    )
    acceleration = any("ACCELERATION" in item["flags"] for item in constructs)
    consolidation_after = bridge["primary"] == "CONSOLIDATION" or late["primary"] == "CONSOLIDATION"
    late_breakout = bridge["primary"] == "CONSOLIDATION" and late["primary"] == "BREAKOUT"
    no_clear_leg = initial["primary"] not in {"IMPULSE", "REVERSAL"} and sum(
        item["primary"] in {"FLAT", "CONSOLIDATION", "MIXED"} for item in constructs[1:]
    ) >= 3

    candidates = []
    if initial["primary"] == "IMPULSE" and follow["primary"] == "CONTINUATION" and not counter_attempt:
        candidates.append("STRONG_CONTINUATION")
    if initial["primary"] == "IMPULSE" and counter_attempt and resumed_initial and not counter_success:
        candidates.append("CONTINUATION_WITH_COUNTER")
    if counter_success:
        candidates.append("COUNTER_REVERSAL")
    if acceleration and consolidation_after:
        candidates.append("ACCELERATION_THEN_CONSOLIDATION")
    if late_breakout:
        candidates.append("LATE_BREAKOUT")
    if no_clear_leg:
        candidates.append("CHOPPY_NO_CLEAR_LEG")
    if not candidates:
        candidates.append("MIXED")

    late_direction = direction_name(net("late"), float(thresholds["chop_net_max_ticks"]))
    if late_direction == "FLAT":
        late_direction = direction_name(net("follow"), float(thresholds["chop_net_max_ticks"]))
    return {
        "primary": candidates[0],
        "candidates": candidates,
        "direction": late_direction,
        "evidence": {
            "initial_impulse": initial["primary"] == "IMPULSE",
            "counter_attempt": counter_attempt,
            "counter_success": counter_success,
            "resumed_initial": resumed_initial,
            "acceleration": acceleration,
            "consolidation_after": consolidation_after,
            "late_breakout": late_breakout,
            "no_clear_leg": no_clear_leg,
        },
    }


def derive_base_thresholds(rows_by_date: dict[str, list[tuple[Any, ...]]]) -> dict[str, Any]:
    initial_abs: list[float] = []
    response_ranges: list[float] = []
    core_bar_ranges: list[float] = []
    for rows in rows_by_date.values():
        initial = slice_rows(rows, time(9, 50), time(9, 55))
        response = slice_rows(rows, time(9, 55), time(9, 56))
        core = slice_rows(rows, CORE_START, CORE_END)
        if initial:
            initial_abs.append(abs((float(initial[-1][4]) - float(initial[0][1])) / TICK))
        if response:
            response_ranges.append((float(response[0][2]) - float(response[0][3])) / TICK)
        core_bar_ranges.extend((float(row[2]) - float(row[3])) / TICK for row in core)

    p25_initial = quantile(initial_abs, 0.25) or 20.0
    median_bar_range = statistics.median(core_bar_ranges) if core_bar_ranges else 44.0
    p25_response_range = quantile(response_ranges, 0.25) or 28.0
    return {
        "source": "robust 1-minute calibration sample",
        "sample_sessions": len(rows_by_date),
        "impulse_net_min_ticks": round(max(20.0, p25_initial), 1),
        "chop_net_max_ticks": round(min(15.0, max(10.0, (p25_initial or 20.0) * 0.5)), 1),
        "large_bar_range_ticks": round(max(60.0, 2.0 * median_bar_range), 1),
        "rejection_wick_min_ticks": round(max(8.0, (p25_response_range or 28.0) * 0.25), 1),
        "consolidation_band_max_ticks": 60.0,
        "consolidation_band_max_points": 15.0,
        "retracement_min_ratio": 0.5,
        "continuation_efficiency_min": 0.25,
        "volume_spike_ratio": 1.3,
        "min_consolidation_bars": 3,
        "calibration_diagnostics": {
            "initial_abs_net_p25_ticks": round_value(p25_initial),
            "core_bar_range_median_ticks": round_value(statistics.median(core_bar_ranges) if core_bar_ranges else None),
            "core_bar_range_p75_ticks": round_value(quantile(core_bar_ranges, 0.75)),
            "response_range_p25_ticks": round_value(p25_response_range),
        },
    }


def effective_thresholds(base: dict[str, Any], resolution: str) -> dict[str, Any]:
    thresholds = dict(base)
    if resolution == "15sec":
        thresholds.update(
            {
                "large_bar_range_ticks": round(max(20.0, float(base["large_bar_range_ticks"]) * 0.45), 1),
                "rejection_wick_min_ticks": round(max(4.0, float(base["rejection_wick_min_ticks"]) * 0.5), 1),
                "min_consolidation_bars": 12,
                "resolution_overlay": "15-second duration/range mapping from stabilized 1-minute definitions",
            }
        )
    else:
        thresholds["resolution_overlay"] = "stabilized 1-minute definitions"
    thresholds["bar_seconds"] = RESOLUTIONS[resolution]["bar_seconds"]
    return thresholds


def load_resolution_data(conn: duckdb.DuckDBPyConnection, resolution: str) -> dict[str, Any]:
    config = RESOLUTIONS[resolution]
    table = config["table"]
    # Population is owned by shared/population.py -- never a local DB-coverage
    # derivation. It returns (sessions, meta); the rollover days are not
    # missing, they are not sessions (meta["excluded_rollover"]).
    dates, population = usable_sessions(conn, table=table)
    rollover = set(population["excluded_rollover"])
    valid_rows: dict[str, list[tuple[Any, ...]]] = {}
    excluded: list[dict[str, Any]] = []
    expected = int(config["expected_bars"])
    step = timedelta(seconds=int(config["bar_seconds"]))
    for date_string in sorted(set(dates) | rollover):
        if date_string in rollover:
            # Keep the historical excluded_sessions record byte-for-byte:
            # 3 entries, same order, same reason and observed_bars.
            excluded.append({"date": date_string, "reason": "no bars in context window", "observed_bars": 0})
            continue
        rows = fetch_bars(conn, resolution, date_string)
        if not rows:
            excluded.append({"date": date_string, "reason": "no bars in context window", "observed_bars": 0})
            continue
        timestamps = [row[0] for row in rows]
        reasons = []
        if len(rows) != expected:
            reasons.append(f"expected {expected} bars, observed {len(rows)}")
        if any((right - left) != step for left, right in zip(timestamps, timestamps[1:])):
            reasons.append("non-contiguous timestamps")
        if len(set(timestamps)) != len(timestamps):
            reasons.append("duplicate timestamps")
        if reasons:
            excluded.append({"date": date_string, "reason": "; ".join(reasons), "observed_bars": len(rows)})
        else:
            valid_rows[date_string] = rows
    return {
        "resolution": resolution,
        "table": table,
        "expected_bars": expected,
        "valid_dates": sorted(valid_rows),
        "valid_rows": valid_rows,
        "excluded": excluded,
    }


def fetch_bars(conn: duckdb.DuckDBPyConnection, resolution: str, date_string: str) -> list[tuple[Any, ...]]:
    config = RESOLUTIONS[resolution]
    start = datetime.combine(date.fromisoformat(date_string), CONTEXT_START)
    end = datetime.combine(date.fromisoformat(date_string), CONTEXT_END)
    return [
        row
        for row in conn.execute(
            f"SELECT bucket, open, high, low, close, volume FROM {config['table']} "
            "WHERE instrument = ? AND bucket >= ? AND bucket < ? ORDER BY bucket",
            [INSTRUMENT, start, end],
        ).fetchall()
    ]


def analyze_session(
    date_string: str,
    rows: list[tuple[Any, ...]],
    resolution: str,
    thresholds: dict[str, Any],
    include_details: bool,
) -> dict[str, Any]:
    bar_seconds = int(RESOLUTIONS[resolution]["bar_seconds"])
    constructs: list[dict[str, Any]] = []
    prior_direction = "UNKNOWN"
    prior_metrics: dict[str, Any] | None = None
    prior_band: dict[str, Any] | None = None
    for name, start, end in ANCHORS:
        anchor_rows = slice_rows(rows, start, end)
        construct = classify_anchor(
            name,
            anchor_rows,
            bar_seconds,
            prior_direction,
            prior_metrics,
            prior_band,
            thresholds,
        )
        constructs.append(construct)
        if construct["primary"] not in {"NO_DATA", "FLAT", "MIXED"}:
            prior_direction = construct["direction"]
        if construct["metrics"]:
            prior_metrics = construct["metrics"]
        if construct["band"]:
            prior_band = construct["band"]
        elif name in {"bridge", "late"}:
            prior_band = None

    scenario = classify_scenario(constructs, thresholds)
    compact_constructs = [
        {
            "name": item["name"],
            "primary": item["primary"],
            "direction": item["direction"],
            "net_ticks": item["metrics"]["net_ticks"] if item["metrics"] else None,
            "range_ticks": item["metrics"]["range_ticks"] if item["metrics"] else None,
            "duration_bars": item["duration_bars"],
            "duration_min": item["duration_min"],
            "anchor_duration_bars": item["anchor_duration_bars"],
            "anchor_duration_min": item["anchor_duration_min"],
            "detected_start_utc": item["detected_start_utc"],
            "detected_end_utc": item["detected_end_utc"],
            "flags": item["flags"],
            "confidence": item["confidence"],
        }
        for item in constructs
    ]
    result = {
        "date": date_string,
        "resolution": resolution,
        "scenario": scenario,
        "constructs": compact_constructs,
        "volume": volume_metrics(rows),
    }
    if include_details:
        result["anchor_constructs"] = constructs
        result["bars"] = [bar_dict(row) for row in rows]
    return result


def compact_metric_values(constructs: list[dict[str, Any]], key: str) -> list[float]:
    values = []
    for construct in constructs:
        metrics = construct.get("metrics") or {}
        value = metrics.get(key)
        if value is not None:
            values.append(float(value))
    return values


def aggregate_construct_frequencies(session_results: list[dict[str, Any]]) -> dict[str, Any]:
    counts: Counter[str] = Counter()
    durations: defaultdict[str, list[float]] = defaultdict(list)
    directions: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for result in session_results:
        seen: set[str] = set()
        for construct in result["constructs"]:
            labels = {construct["primary"]} | set(construct["flags"])
            for label in labels:
                if label in {"NO_DATA", "FLAT", "MIXED"}:
                    continue
                if label not in seen:
                    seen.add(label)
                    counts[label] += 1
                    if construct.get("duration_min") is not None:
                        durations[label].append(float(construct["duration_min"]))
                    directions[label][construct["direction"]] += 1
    total = len(session_results)
    output = {}
    for label in sorted(counts):
        output[label] = {
            "sessions": counts[label],
            "pct_of_sessions": round(counts[label] / total * 100.0, 1) if total else 0.0,
            "avg_duration_min": round(statistics.fmean(durations[label]), 2) if durations[label] else None,
            "direction": dict(sorted(directions[label].items())),
        }
    return output


def aggregate_anchor_metrics(session_results: list[dict[str, Any]]) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for name, _, _ in ANCHORS:
        # Compact session results always retain the metrics needed for aggregation.
        values_by_key: defaultdict[str, list[float]] = defaultdict(list)
        direction_counts: Counter[str] = Counter()
        for result in session_results:
            construct = next((item for item in result["constructs"] if item["name"] == name), None)
            if construct is None:
                continue
            for key in ("net_ticks", "range_ticks", "duration_min"):
                if construct.get(key) is not None:
                    values_by_key[key].append(float(construct[key]))
            direction_counts[construct["direction"]] += 1
        output[name] = {
            "sessions": len(values_by_key.get("net_ticks", [])),
            "net_ticks": metric_summary(values_by_key.get("net_ticks", [])),
            "range_ticks": metric_summary(values_by_key.get("range_ticks", [])),
            "duration_min": metric_summary(values_by_key.get("duration_min", [])),
            "direction": dict(sorted(direction_counts.items())),
        }
    return output


def aggregate_volume(session_results: list[dict[str, Any]]) -> dict[str, Any]:
    keys = ("pre_core_avg", "core_avg", "post_core_avg", "core_to_pre_ratio", "post_to_pre_ratio")
    output: dict[str, Any] = {}
    for key in keys:
        values = []
        for result in session_results:
            value = (result.get("volume") or {}).get(key)
            if value is not None:
                values.append(float(value))
        output[key] = metric_summary(values)
    return output


def aggregate_report(
    resolution: str,
    session_results: list[dict[str, Any]],
    validity: dict[str, Any],
    base_thresholds: dict[str, Any],
    thresholds: dict[str, Any],
    requested_dates: list[str] | None,
    include_details: bool,
) -> dict[str, Any]:
    scenarios = Counter(result["scenario"]["primary"] for result in session_results)
    total = len(session_results)
    scenario_distribution = {
        name: {"sessions": count, "pct_of_sessions": round(count / total * 100.0, 1) if total else 0.0}
        for name, count in sorted(scenarios.items())
    }
    data_block = {
        "valid_sessions": total,
        "valid_dates": [result["date"] for result in session_results],
        "excluded_sessions": validity["excluded"],
        "requested_dates": requested_dates or [],
        "expected_bars_per_session": RESOLUTIONS[resolution]["expected_bars"],
    }
    if total == 0:
        # V1/R8: an empty context window must announce itself, not ship a green
        # artifact. Only added when empty, so a populated artifact is unchanged.
        data_block["status"] = "INSUFFICIENT_DATA"
    report = {
        "schema_version": "1.0",
        "generated_utc": utc_now(),
        "window": {
            "core": "09:50:00-10:20:00 UTC",
            "context": "09:45:00-10:25:00 UTC",
            "core_is_half_open": True,
        },
        "resolution": resolution,
        "instrument": INSTRUMENT,
        "database": DB_PATH,
        "data": data_block,
        "calibration": {
            "base_resolution": "1min",
            "base_thresholds": base_thresholds,
            "effective_thresholds": thresholds,
        },
        "scenario_distribution": scenario_distribution,
        "construct_frequencies": aggregate_construct_frequencies(session_results),
        "anchor_metrics": aggregate_anchor_metrics(session_results),
        "volume": aggregate_volume(session_results),
        "sessions": session_results,
    }
    if not include_details:
        # Keep the default artifact compact while retaining all classification labels.
        for result in report["sessions"]:
            result.pop("anchor_constructs", None)
            result.pop("bars", None)
    return report


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# NQ 09:50-10:20 UTC movement-shape scan",
        "",
        f"- Resolution: {report['resolution']}",
        f"- Valid sessions: {report['data']['valid_sessions']}",
        f"- Excluded sessions: {len(report['data']['excluded_sessions'])}",
        f"- Core: {report['window']['core']}",
        f"- Context: {report['window']['context']}",
        "",
        "## Scenario distribution",
        "",
        "| Scenario | Sessions | Percent |",
        "|---|---:|---:|",
    ]
    for name, values in report["scenario_distribution"].items():
        lines.append(f"| {name} | {values['sessions']} | {values['pct_of_sessions']:.1f}% |")
    lines.extend(["", "## Construct frequencies", "", "| Construct | Sessions | Percent | Avg duration (min) |", "|---|---:|---:|---:|"])
    for name, values in report["construct_frequencies"].items():
        duration = values["avg_duration_min"]
        lines.append(f"| {name} | {values['sessions']} | {values['pct_of_sessions']:.1f}% | {duration if duration is not None else '-'} |")
    lines.extend(["", "## Anchor metrics", ""])
    for name, values in report["anchor_metrics"].items():
        net = values["net_ticks"]
        range_values = values["range_ticks"]
        lines.append(
            f"- **{name}**: net avg {net['avg'] if net['avg'] is not None else '-'} ticks, "
            f"range avg {range_values['avg'] if range_values['avg'] is not None else '-'} ticks."
        )
    lines.extend(
        [
            "",
            "## Definitions",
            "",
            "- `IMPULSE`: sustained one-sided displacement meeting the calibrated net and efficiency floor.",
            "- `REJECTION`: opposing probe with a small body and a meaningful opposing wick.",
            "- `CONTINUATION`: follow-through in the prior direction with sufficient net excursion.",
            "- `REVERSAL`: opposing displacement that clears the configured retracement condition.",
            "- `CONSOLIDATION`: bounded overlap within the configured price band.",
            "- `ACCELERATION`: bar expansion above the resolution-specific large-bar threshold.",
            "- `COUNTER_LEG`: opposing leg that has not yet proven a reversal.",
            "- `BREAKOUT`: exit from a detected consolidation band with follow-through.",
            "",
            "Direction is secondary; frequencies use the session denominator and include no-fire/ambiguous sessions.",
            "",
        ]
    )
    return "\n".join(lines)


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(json_safe(payload), handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def write_markdown(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def run_resolution(
    conn: duckdb.DuckDBPyConnection,
    resolution: str,
    requested_dates: list[str] | None,
    base_thresholds: dict[str, Any],
    include_details: bool,
) -> tuple[dict[str, Any], dict[str, Any]]:
    validity = load_resolution_data(conn, resolution)
    valid_rows = validity["valid_rows"]
    thresholds = effective_thresholds(base_thresholds, resolution)
    selected_dates = [date_string for date_string in validity["valid_dates"] if not requested_dates or date_string in requested_dates]
    session_results = [
        analyze_session(date_string, valid_rows[date_string], resolution, thresholds, include_details)
        for date_string in selected_dates
    ]
    report = aggregate_report(
        resolution,
        session_results,
        validity,
        base_thresholds,
        thresholds,
        requested_dates,
        include_details,
    )
    return report, validity


def main() -> int:
    parser = argparse.ArgumentParser(description="Direction-neutral NQ 09:50-10:20 UTC shape scanner")
    parser.add_argument("--date", help="YYYY-MM-DD session date")
    parser.add_argument("--all-dates", action="store_true", help="scan every date with valid context coverage")
    parser.add_argument("--resolution", choices=("1min", "15sec", "both"), default="1min")
    parser.add_argument("--include-details", action="store_true", help="include raw bars and full anchor objects")
    parser.add_argument("--json", action="store_true", help="write JSON output")
    parser.add_argument("--markdown", action="store_true", help="write Markdown output")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    args = parser.parse_args()

    if args.date and args.all_dates:
        parser.error("--date and --all-dates are mutually exclusive")
    if not args.date and not args.all_dates:
        parser.error("choose --date or --all-dates")

    requested_dates = [args.date] if args.date else None
    output_dir = Path(args.output_dir)
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        data_1m = load_resolution_data(conn, "1min")
        base_thresholds = derive_base_thresholds(data_1m["valid_rows"])
        if args.resolution == "both":
            data_15s = load_resolution_data(conn, "15sec")
            paired_dates = sorted(set(data_1m["valid_dates"]) & set(data_15s["valid_dates"]))
            if requested_dates:
                paired_dates = [value for value in paired_dates if value in requested_dates]
            report_1m, _ = run_resolution(conn, "1min", paired_dates, base_thresholds, args.include_details)
            report_15s, _ = run_resolution(conn, "15sec", paired_dates, base_thresholds, args.include_details)
            payload = {
                "schema_version": "1.0",
                "generated_utc": utc_now(),
                "window": report_1m["window"],
                "instrument": INSTRUMENT,
                "database": DB_PATH,
                "paired_session_count": len(paired_dates),
                "resolutions": {"1min": report_1m, "15sec": report_15s},
                "paired_comparison": {
                    "scenario_agreement_sessions": sum(
                        a["scenario"]["primary"] == b["scenario"]["primary"]
                        for a, b in zip(report_1m["sessions"], report_15s["sessions"])
                    ),
                    "scenario_agreement_pct": round(
                        sum(
                            a["scenario"]["primary"] == b["scenario"]["primary"]
                            for a, b in zip(report_1m["sessions"], report_15s["sessions"])
                        )
                        / len(paired_dates)
                        * 100.0,
                        1,
                    ) if paired_dates else 0.0,
                },
            }
            suffix = "both_all" if args.all_dates else f"both_{args.date}"
        else:
            report, _ = run_resolution(conn, args.resolution, requested_dates, base_thresholds, args.include_details)
            payload = report
            suffix = f"{args.resolution}_all" if args.all_dates else f"{args.resolution}_{args.date}"

        if args.json:
            write_json(output_dir / f"shape_0950_1020_{suffix}.json", payload)
        if args.markdown:
            if args.resolution == "both":
                markdown = "# NQ 09:50-10:20 UTC shape scan\n\n" + "\n\n".join(
                    render_markdown(payload["resolutions"][resolution]) for resolution in ("1min", "15sec")
                )
            else:
                markdown = render_markdown(payload)
            write_markdown(output_dir / f"shape_0950_1020_{suffix}.md", markdown)
    finally:
        conn.close()

    # Print a compact, machine-readable execution summary even when files were requested.
    if args.resolution == "both":
        summary = {
            "paired_session_count": payload["paired_session_count"],
            "scenario_agreement_pct": payload["paired_comparison"]["scenario_agreement_pct"],
            "json": args.json,
            "markdown": args.markdown,
            "output_dir": str(output_dir),
        }
    else:
        summary = {
            "resolution": payload["resolution"],
            "valid_sessions": payload["data"]["valid_sessions"],
            "scenario_distribution": payload["scenario_distribution"],
            "json": args.json,
            "markdown": args.markdown,
            "output_dir": str(output_dir),
        }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
