from __future__ import annotations

import importlib.util
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import pytest


SCANNER_PATH = (
    Path(__file__).resolve().parents[2]
    / "TradingTools"
    / "miniend"
    / "scripts"
    / "10-11am_open"
    / "event_0950_1020_shape_scanner.py"
)
SPEC = importlib.util.spec_from_file_location("shape_scanner", SCANNER_PATH)
shape_scanner = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(shape_scanner)


def bar(
    ts: datetime,
    open_price: float,
    high: float,
    low: float,
    close: float,
    volume: int = 100,
) -> tuple:
    return (ts, open_price, high, low, close, volume)


def thresholds() -> dict:
    return {
        "impulse_net_min_ticks": 22.0,
        "chop_net_max_ticks": 11.0,
        "large_bar_range_ticks": 100.0,
        "rejection_wick_min_ticks": 100.0,
        "consolidation_band_max_ticks": 60.0,
        "consolidation_band_max_points": 15.0,
        "retracement_min_ratio": 0.5,
        "continuation_efficiency_min": 0.25,
        "volume_spike_ratio": 1.3,
        "min_consolidation_bars": 3,
    }


def test_window_boundaries_are_half_open():
    start = datetime(2026, 1, 1, 9, 45)
    end = datetime(2026, 1, 1, 10, 25)
    assert not shape_scanner.in_window(
        bar(start - timedelta(seconds=1), 100, 101, 99, 100),
        shape_scanner.CONTEXT_START,
        shape_scanner.CONTEXT_END,
    )
    assert shape_scanner.in_window(
        bar(start, 100, 101, 99, 100),
        shape_scanner.CONTEXT_START,
        shape_scanner.CONTEXT_END,
    )
    assert shape_scanner.in_window(
        bar(end - timedelta(seconds=1), 100, 101, 99, 100),
        shape_scanner.CONTEXT_START,
        shape_scanner.CONTEXT_END,
    )
    assert not shape_scanner.in_window(
        bar(end, 100, 101, 99, 100),
        shape_scanner.CONTEXT_START,
        shape_scanner.CONTEXT_END,
    )


def test_complete_coverage_is_required(tmp_path: Path):
    db_path = tmp_path / "coverage.duckdb"
    conn = duckdb.connect(str(db_path))
    conn.execute(
        "CREATE TABLE bars_1min ("
        "bucket TIMESTAMP, instrument VARCHAR, open DOUBLE, high DOUBLE, "
        "low DOUBLE, close DOUBLE, volume BIGINT)"
    )
    complete = [
        bar(datetime(2026, 1, 1, 9, 45) + timedelta(minutes=i), 100, 101, 99, 100)
        for i in range(40)
    ]
    incomplete = [
        bar(datetime(2026, 1, 2, 9, 45) + timedelta(minutes=i), 100, 101, 99, 100)
        for i in range(39)
    ]
    conn.executemany(
        "INSERT INTO bars_1min VALUES (?, 'NQ', ?, ?, ?, ?, ?)",
        [(row[0], *row[1:]) for row in complete + incomplete],
    )
    try:
        validity = shape_scanner.load_resolution_data(conn, "1min")
    finally:
        conn.close()

    assert validity["valid_dates"] == ["2026-01-01"]
    assert validity["excluded_dates"] if "excluded_dates" in validity else validity["excluded"][0]["date"] == "2026-01-02"


def test_direction_neutral_impulse_classification():
    up_rows = [
        bar(
            datetime(2026, 1, 1, 9, 50) + timedelta(minutes=i),
            100 + i,
            101 + i,
            100 + i,
            101 + i,
        )
        for i in range(6)
    ]
    down_rows = [
        bar(
            datetime(2026, 1, 1, 9, 50) + timedelta(minutes=i),
            100 - i,
            100 - i,
            99 - i,
            99 - i,
        )
        for i in range(6)
    ]
    up = shape_scanner.classify_anchor(
        "initial", up_rows, 60, "UNKNOWN", None, None, thresholds()
    )
    down = shape_scanner.classify_anchor(
        "initial", down_rows, 60, "UNKNOWN", None, None, thresholds()
    )

    assert up["primary"] == down["primary"] == "IMPULSE"
    assert up["direction"] == "UP"
    assert down["direction"] == "DOWN"


def test_15sec_threshold_mapping_uses_duration_aware_values():
    base = thresholds()
    mapped = shape_scanner.effective_thresholds(base, "15sec")

    assert mapped["large_bar_range_ticks"] == pytest.approx(45.0)
    assert mapped["rejection_wick_min_ticks"] == pytest.approx(50.0)
    assert mapped["min_consolidation_bars"] == 12
    assert mapped["bar_seconds"] == 15


def test_15sec_consolidation_requires_three_minutes():
    rows = [
        bar(
            datetime(2026, 1, 1, 9, 50) + timedelta(seconds=15 * i),
            100,
            101,
            100,
            100.5,
        )
        for i in range(12)
    ]

    assert shape_scanner.find_consolidation_band(rows, 11, 60, 11) is not None
    assert shape_scanner.find_consolidation_band(rows[:11], 12, 60, 11) is None


def test_duration_is_reported_for_detected_construct():
    rows = [
        bar(
            datetime(2026, 1, 1, 9, 50) + timedelta(minutes=i),
            100,
            102,
            100,
            102,
        )
        for i in range(3)
    ]

    result = shape_scanner.classify_anchor(
        "initial", rows, 60, "UNKNOWN", None, None, thresholds()
    )

    assert result["primary"] == "CONSOLIDATION"
    assert result["duration_bars"] == 3
    assert result["duration_min"] == 3.0
    assert result["anchor_duration_bars"] == 3


def test_aggregate_frequencies_use_session_denominator_and_deduplicate_flags():
    session_results = [
        {
            "constructs": [
                {
                    "name": "initial",
                    "primary": "IMPULSE",
                    "direction": "UP",
                    "duration_min": 3.0,
                    "flags": ["ACCELERATION", "REJECTION"],
                }
            ]
        },
        {
            "constructs": [
                {
                    "name": "initial",
                    "primary": "MIXED",
                    "direction": "FLAT",
                    "duration_min": 3.0,
                    "flags": [],
                }
            ]
        },
    ]

    result = shape_scanner.aggregate_construct_frequencies(session_results)

    assert result["IMPULSE"]["sessions"] == 1
    assert result["IMPULSE"]["pct_of_sessions"] == pytest.approx(50.0)
    assert result["IMPULSE"]["avg_duration_min"] == pytest.approx(3.0)
    assert result["ACCELERATION"]["sessions"] == 1
    assert result["REJECTION"]["sessions"] == 1
