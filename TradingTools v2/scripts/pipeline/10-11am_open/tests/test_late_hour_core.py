from __future__ import annotations

import importlib.util
from datetime import date, datetime, time, timedelta
from pathlib import Path

import duckdb


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "late_hour_windows.py"
SPEC = importlib.util.spec_from_file_location("late_hour_core", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
core = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(core)


def bar(
    minute: int,
    open_price: float,
    close: float,
    *,
    high: float | None = None,
    low: float | None = None,
    volume: int = 1000,
    day: date = date(2026, 8, 10),
) -> tuple[datetime, float, float, float, float, int]:
    timestamp = datetime.combine(day, time(10, 0)) + timedelta(minutes=minute)
    return (
        timestamp,
        open_price,
        high if high is not None else max(open_price, close),
        low if low is not None else min(open_price, close),
        close,
        volume,
    )


def test_half_open_windows_and_coverage() -> None:
    rows = [bar(minute, 100 + minute, 101 + minute) for minute in range(-10, 80)]
    discovery = core.slice_rows(rows, time(10, 15), time(11, 15))
    prior = core.slice_rows(rows, time(9, 50), time(10, 20))
    follow = core.slice_rows(rows, time(11, 0), time(11, 15))

    assert [row[0].hour * 60 + row[0].minute for row in discovery] == [minute % 1440 for minute in range(615, 675)]
    assert [row[0].minute for row in prior] == list(range(50, 60)) + list(range(0, 20))
    assert [row[0].minute for row in follow] == list(range(0, 15))

    coverage = core.coverage_for_rows(discovery, "discovery", date(2026, 8, 10))
    assert coverage["complete"] is True
    assert coverage["expected_bars"] == 60
    assert coverage["observed_bars"] == 60
    incomplete = discovery[:-1]
    assert core.coverage_for_rows(incomplete, "discovery", date(2026, 8, 10))["complete"] is False


def test_segment_metrics_include_price_and_both_volume_baselines() -> None:
    rows = [bar(minute, 100 + minute * 0.2, 100.4 + minute * 0.2, volume=1000) for minute in range(15, 22)]
    metric = core.measure_segment(
        rows,
        "early_turn",
        date(2026, 8, 10),
        baseline_average_volume=2000,
        local_baseline_average=500,
    )

    assert metric is not None
    assert metric["bars"] == 7
    assert metric["net_points"] == 1.6
    assert metric["direction"] == "UP"
    assert metric["volume"]["session_ratio"] == 0.5
    assert metric["volume"]["local_ratio"] == 2.0
    assert metric["volume"]["local_spike"] is True


def test_v_and_reverse_v_candidates_are_direction_neutral() -> None:
    v_rows = [
        bar(20, 100, 99),
        bar(21, 99, 98),
        bar(22, 98, 97),
        bar(23, 97, 98),
        bar(24, 98, 99),
        bar(25, 99, 100),
    ]
    reverse_rows = [
        bar(20, 100, 101),
        bar(21, 101, 102),
        bar(22, 102, 103),
        bar(23, 103, 102),
        bar(24, 102, 101),
        bar(25, 101, 100),
    ]

    v = core.detect_v_shape(v_rows)
    reverse_v = core.detect_v_shape(reverse_rows)

    assert v["shape"] == "V"
    assert v["left_direction"] == "DOWN"
    assert v["right_direction"] == "UP"
    assert v["turn_timestamp_utc"].endswith("10:22:00")
    assert reverse_v["shape"] == "REVERSE_V"
    assert reverse_v["left_direction"] == "UP"
    assert reverse_v["right_direction"] == "DOWN"


def test_no_clear_turn_is_preserved_instead_of_forced() -> None:
    rows = [bar(minute, 100 + minute * 0.1, 100.1 + minute * 0.1) for minute in range(20, 28)]
    result = core.detect_v_shape(rows)
    assert result["shape"] == "NONE"
    assert result["confidence"] == "NONE"


def test_contest_proxy_requires_volume_low_efficiency_and_no_breakout() -> None:
    prior = [bar(minute, 100, 100.2, volume=500) for minute in range(38, 48)]
    contest = [bar(minute, 100.2, 100.1, high=100.18, low=100.02, volume=1000) for minute in range(48, 55)]
    result = core.measure_contest(contest, prior, date(2026, 8, 10), baseline_average_volume=800)

    assert result["efficiency"] <= 0.4
    assert result["volume"]["local_ratio"] >= 1.3
    assert result["boundary_failure"] is True
    assert result["contest_proxy"] is True

    breakout = [bar(minute, 100.2, 100.8, volume=1000) for minute in range(48, 55)]
    assert core.measure_contest(breakout, prior, date(2026, 8, 10))["contest_proxy"] is False


def test_aggregate_reports_recurrence_without_future_likelihood() -> None:
    sessions = [
        {"status": "COMPLETE", "shape": {"shape": "V"}, "contest": {"contest_proxy": True}},
        {"status": "COMPLETE", "shape": {"shape": "NONE"}, "contest": {"contest_proxy": False}},
        {"status": "INCOMPLETE", "shape": {"shape": "REVERSE_V"}, "contest": {"contest_proxy": False}},
    ]
    summary = core.aggregate_results(sessions)

    assert summary["valid_sessions"] == 2
    assert summary["shape_observed_recurrence"]["V"] == {
        "count": 1,
        "denominator": 2,
        "rate": 50.0,
    }
    assert summary["contest_observed_recurrence"] == {
        "count": 1,
        "denominator": 2,
        "rate": 50.0,
    }
    assert summary["future_likelihood_eligible"] is False
    assert "future_likelihood_rate" not in summary
