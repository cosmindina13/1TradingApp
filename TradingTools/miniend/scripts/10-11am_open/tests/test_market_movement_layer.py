from __future__ import annotations

import importlib.util
import json
from datetime import date, datetime, time, timedelta
from pathlib import Path

import duckdb


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "tools" / "market_movement_layer.py"
SPEC = importlib.util.spec_from_file_location("market_movement_layer", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
movement = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(movement)


def full_session_rows(day: date, net_points: float = 10.0) -> list[tuple[datetime, float, float, float, float, int]]:
    rows = []
    for minute in range(40):
        step = net_points / 40
        opening = 100 + minute * step
        closing = opening + step
        rows.append(bar(minute, opening, closing, high=closing, low=opening, day=day))
    return rows


def bar(
    minute: int,
    open_price: float,
    close: float,
    *,
    high: float | None = None,
    low: float | None = None,
    volume: int = 1000,
    day: date = date(2026, 8, 4),
) -> tuple[datetime, float, float, float, float, int]:
    ts = datetime.combine(day, time(9, 50)) + timedelta(minutes=minute)
    return (
        ts,
        open_price,
        high if high is not None else max(open_price, close),
        low if low is not None else min(open_price, close),
        close,
        volume,
    )



def scanner_fixture() -> dict:
    def session(day: str, scenario: str, direction: str) -> dict:
        return {
            "date": day,
            "resolution": "1min",
            "scenario": {
                "primary": scenario,
                "candidates": [scenario],
                "direction": direction,
                "evidence": {},
            },
            "constructs": [
                {
                    "name": "initial",
                    "primary": "IMPULSE" if direction == "UP" else "REVERSAL",
                    "direction": direction,
                    "net_ticks": 40.0,
                    "range_ticks": 80.0,
                    "duration_min": 5.0,
                }
            ],
            "volume": {"core_to_pre_ratio": 1.0},
        }

    first = session("2026-08-03", "MIXED", "DOWN")
    first["resolution"] = "15sec"
    second_1min = session("2026-08-04", "CONTINUATION_WITH_COUNTER", "UP")
    second_15sec = dict(first)
    second_15sec["date"] = "2026-08-04"
    return {
        "schema_version": "1.0",
        "instrument": "NQ",
        "resolutions": {
            "1min": {"sessions": [second_1min]},
            "15sec": {"sessions": [first, second_15sec]},
        },
    }


def test_slice_segments_uses_half_open_utc_boundaries() -> None:
    rows = [
        bar(-1, 99, 100),
        bar(0, 100, 101),
        bar(9, 109, 110),
        bar(10, 110, 111),
        bar(39, 149, 150),
        bar(40, 150, 151),
    ]

    first = movement.slice_rows(
        rows,
        movement.WINDOW_SPECS["first_move"]["start"],
        movement.WINDOW_SPECS["first_move"]["end"],
    )
    middle = movement.slice_rows(
        rows,
        movement.WINDOW_SPECS["middle_move"]["start"],
        movement.WINDOW_SPECS["middle_move"]["end"],
    )
    aftermath = movement.slice_rows(
        rows,
        movement.WINDOW_SPECS["aftermath"]["start"],
        movement.WINDOW_SPECS["aftermath"]["end"],
    )

    assert [row[0].minute for row in first] == [50, 59]
    assert [row[0].minute for row in middle][0] == 0
    assert [row[0].minute for row in aftermath][-1] == 29


def test_measure_movement_reports_points_coverage_and_relative_labels() -> None:
    rows = full_session_rows(date(2026, 8, 4), 10.0)

    metrics = movement.measure_segment(rows, "full_movement", date(2026, 8, 4))

    assert metrics is not None
    assert metrics["segment"] == "full_movement"
    assert metrics["bars"] == 40
    assert metrics["duration_min"] == 40.0
    assert metrics["first_open"] == 100.0
    assert metrics["last_close"] == 110.0
    assert metrics["net_points"] == 10.0
    assert metrics["range_points"] == 10.0
    assert metrics["direction"] == "UP"
    assert metrics["strength"] == "STRONG"
    assert metrics["coverage"]["complete"] is True
    assert metrics["coverage"]["expected_bars"] == 40


def test_session_movement_measures_each_ten_minute_segment_independently() -> None:
    day = date(2026, 8, 4)
    rows = full_session_rows(day, 10.0)

    result = movement.build_session_movement(
        {day: rows},
        day,
        flat_points=0.25,
        flat_efficiency=0.05,
        moderate_efficiency=0.40,
        strong_efficiency=0.60,
    )

    assert result is not None
    assert list(result["segments"]) == list(movement.WINDOW_SPECS)
    for name in movement.SEGMENT_NAMES:
        assert result["segments"][name]["bars"] == 10
        assert result["segments"][name]["coverage"]["complete"] is True
    assert result["segments"]["first_move"]["first_open"] == 100.0
    assert result["segments"]["first_move"]["last_close"] == 102.5
    assert result["segments"]["middle_move"]["first_open"] == 102.5
    assert result["segments"]["middle_move"]["last_close"] == 105.0
    assert result["segments"]["target_core"]["first_open"] == 105.0
    assert result["segments"]["target_core"]["last_close"] == 107.5
    assert result["segments"]["aftermath"]["first_open"] == 107.5
    assert result["segments"]["aftermath"]["last_close"] == 110.0


def test_coverage_rejects_missing_timestamps() -> None:
    rows = full_session_rows(date(2026, 8, 4), 10.0)
    incomplete = [row for row in rows if row[0].minute != 15]

    coverage = movement.coverage_for_rows(incomplete, "full_movement", date(2026, 8, 4))

    assert coverage["complete"] is False
    assert coverage["observed_bars"] == 39
    assert coverage["missing_bars"] == 1
    assert coverage["missing_timestamps"] == ["2026-08-04T10:15:00"]


def test_previous_available_date_skips_calendar_days_without_coverage() -> None:
    available = {date(2026, 8, 1), date(2026, 8, 3), date(2026, 8, 4)}

    assert movement.previous_available_date(date(2026, 8, 4), available) == date(2026, 8, 3)
    assert movement.previous_available_date(date(2026, 8, 3), available) == date(2026, 8, 1)
    assert movement.previous_available_date(date(2026, 8, 1), available) is None


def test_direction_and_strength_are_scale_relative() -> None:
    assert movement.direction_label(0.4, 10.0) == "FLAT"
    assert movement.direction_label(3.0, 10.0) == "UP"
    assert movement.direction_label(-3.0, 10.0) == "DOWN"
    assert movement.strength_label(-3.0, 10.0) == "WEAK"
    assert movement.strength_label(-4.0, 10.0) == "MODERATE"
    assert movement.strength_label(-6.0, 10.0) == "STRONG"


def comparison_fixture(direction_change: str, strength_change: str) -> dict:
    return {
        "segments": {
            name: {
                "direction_change": direction_change,
                "strength_change": strength_change,
            }
            for name in movement.WINDOW_SPECS
        },
        "full_movement": {
            "direction_change": direction_change,
            "strength_change": strength_change,
        },
    }


def test_analyze_joins_duckdb_movement_to_both_frozen_scanner_labels(tmp_path: Path) -> None:
    db_path = tmp_path / "replay.duckdb"
    conn = duckdb.connect(str(db_path))
    conn.execute(
        "CREATE TABLE bars_1min ("
        "instrument VARCHAR, bucket TIMESTAMP, open DOUBLE, high DOUBLE, "
        "low DOUBLE, close DOUBLE, volume INTEGER)"
    )
    for session_date, net in ((date(2026, 8, 3), -8.0), (date(2026, 8, 4), 12.0)):
        conn.executemany(
            "INSERT INTO bars_1min VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    "NQ",
                    row[0],
                    row[1],
                    row[2],
                    row[3],
                    row[4],
                    row[5],
                )
                for row in full_session_rows(session_date, net)
            ],
        )
    conn.commit()
    scanner_path = tmp_path / "scanner.json"
    scanner_path.write_text(json.dumps(scanner_fixture()), encoding="utf-8")
    scanner_data = json.loads(scanner_path.read_text(encoding="utf-8"))

    result = movement.analyze(conn, scanner_data, "NQ")

    assert result["summary"]["scanner_sessions"] == 1
    assert result["summary"]["valid_paired_sessions"] == 1
    assert result["summary"]["missing_previous_sessions"] == 0
    rows = result["sessions"]
    assert [row["status"] for row in rows] == ["COMPLETE"]
    current = rows[0]
    assert current["date"] == "2026-08-04"
    assert current["previous_date"] == "2026-08-03"
    assert current["current"]["full_movement"]["direction"] == "UP"
    assert current["previous"]["full_movement"]["direction"] == "DOWN"
    assert current["comparison"]["full_movement"]["direction_change"] == "FLIPPED"
    assert current["scanner_1min"]["scenario_primary"] == "CONTINUATION_WITH_COUNTER"
    assert current["scanner_1min"]["scenario_direction"] == "UP"
    assert current["scanner_15sec"]["scenario_primary"] == "MIXED"
    assert current["scanner_15sec"]["scenario_direction"] == "DOWN"
    assert result["summary"]["resolution_agreement"]["sessions"] == 0

    conn.close()


def test_summary_percentages_include_counts_and_denominators() -> None:
    rows = [
        {
            "status": "COMPLETE",
            "current": {"full_movement": {"direction": "UP", "strength": "STRONG"}},
            "scanner_1min": {"scenario_primary": "MIXED"},
            "scanner_15sec": {"scenario_primary": "MIXED"},
            "comparison": comparison_fixture("SAME_UP", "SIMILAR"),
            "characteristics": {"reversal_count": 1, "alignment_count": 3},
        },
        {
            "status": "COMPLETE",
            "current": {"full_movement": {"direction": "DOWN", "strength": "WEAK"}},
            "scanner_1min": {"scenario_primary": "COUNTER_REVERSAL"},
            "scanner_15sec": {"scenario_primary": "MIXED"},
            "comparison": comparison_fixture("FLIPPED", "WEAKER"),
            "characteristics": {"reversal_count": 2, "alignment_count": 2},
        },
    ]

    summary = movement.build_summary(rows)

    up = next(item for item in summary["current_direction"] if item["direction"] == "UP")
    assert up == {"direction": "UP", "sessions": 1, "pct": 50.0, "denominator": 2}
    same = next(
        item
        for item in summary["direction_transitions"]
        if item["transition"] == "SAME_UP"
    )
    assert same == {"transition": "SAME_UP", "sessions": 1, "pct": 50.0, "denominator": 2}
    assert summary["resolution_agreement"] == {
        "sessions": 1,
        "pct": 50.0,
        "denominator": 2,
    }
