"""Build the versioned 30-minute derived feature table in replaydata.duckdb.

This tool reads authoritative bars_1min rows, writes only neutral measurements
to market_features_30m, and never modifies raw bars or writes event labels.
"""
from __future__ import annotations

import argparse
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

import duckdb

SCRIPTS_ROOT = Path(__file__).resolve().parents[1]
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))
from shared.volume import DEFAULT_WINDOWS_30M

DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
INSTRUMENT = "NQ"
FEATURE_VERSION = "market_features_30m/1"
SCOPE_START = time(6, 0)
SCOPE_END = time(13, 30)


def _minute(value: str) -> int:
    return int(value[:2]) * 60 + int(value[3:])


def _in_window(stamp: datetime, window: dict[str, str]) -> bool:
    current = stamp.hour * 60 + stamp.minute
    return _minute(window["start"]) <= current < _minute(window["end"])


def _rows_for_day(conn: duckdb.DuckDBPyConnection, instrument: str, day: date) -> list[tuple[Any, ...]]:
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume "
        "FROM bars_1min WHERE instrument = ? AND CAST(bucket AS DATE) = ? "
        "AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [instrument, day, datetime.combine(day, SCOPE_START), datetime.combine(day, SCOPE_END)],
    ).fetchall()


def _available_days(conn: duckdb.DuckDBPyConnection, instrument: str) -> list[date]:
    rows = conn.execute(
        "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min "
        "WHERE instrument = ? AND CAST(bucket AS TIME) >= ? AND CAST(bucket AS TIME) < ? ORDER BY 1",
        [instrument, SCOPE_START, SCOPE_END],
    ).fetchall()
    return [row[0] for row in rows]


def _metrics(instrument: str, day: date, window: dict[str, str], rows: list[tuple[Any, ...]], feature_version: str, built_at: str) -> tuple[Any, ...]:
    selected = [row for row in rows if _in_window(row[0], window)]
    unique = len({row[0] for row in selected})
    expected = _minute(window["end"]) - _minute(window["start"])
    status = "COMPLETE" if len(selected) == expected and unique == expected else "MISSING" if not selected else "PARTIAL"
    volumes = [float(row[5]) for row in selected]
    net = float(selected[-1][4] - selected[0][1]) if selected else None
    span = max(float(row[2]) for row in selected) - min(float(row[3]) for row in selected) if selected else None
    path = sum(float(row[2] - row[3]) for row in selected) if selected else None
    efficiency = abs(net) / span if selected and span else (0.0 if selected else None)
    return (
        instrument, day, datetime.combine(day, time.fromisoformat(window["start"])),
        datetime.combine(day, time.fromisoformat(window["end"])), "1min", window["parent_regime"],
        sum(volumes) if volumes else None, (sum(volumes) / len(volumes)) if volumes else None,
        len(selected), expected, max(0, expected - len(selected)), len(selected) - unique, status,
        round(net, 2) if net is not None else None, round(span, 2) if span is not None else None,
        round(path, 2) if path is not None else None, round(efficiency, 4) if efficiency is not None else None,
        feature_version, built_at,
    )


def build_features(conn: duckdb.DuckDBPyConnection, *, instrument: str = INSTRUMENT, feature_version: str = FEATURE_VERSION) -> dict[str, Any]:
    """Build all currently available 06:00-13:30 rows for one instrument."""
    conn.execute(
        """CREATE TABLE IF NOT EXISTS market_features_30m (
            instrument VARCHAR, session_date DATE, window_start_utc TIMESTAMP, window_end_utc TIMESTAMP,
            resolution VARCHAR, parent_regime VARCHAR, volume_total DOUBLE, volume_average DOUBLE,
            bar_count INTEGER, expected_bars INTEGER, missing_bars INTEGER, duplicate_bars INTEGER,
            coverage_status VARCHAR, net_points DOUBLE, range_points DOUBLE, path_points DOUBLE,
            efficiency DOUBLE, feature_version VARCHAR, built_at_utc TIMESTAMP
        )"""
    )
    days = _available_days(conn, instrument)
    built_at = datetime.now(timezone.utc).replace(microsecond=0)
    values = []
    for day in days:
        rows = _rows_for_day(conn, instrument, day)
        for window in DEFAULT_WINDOWS_30M:
            values.append(_metrics(instrument, day, window, rows, feature_version, built_at))
    conn.execute("BEGIN TRANSACTION")
    try:
        conn.execute("DELETE FROM market_features_30m WHERE instrument = ? AND feature_version = ?", [instrument, feature_version])
        conn.executemany(
            """INSERT INTO market_features_30m VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            values,
        )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return {"instrument": instrument, "feature_version": feature_version, "dates": len(days), "inserted_rows": len(values)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--instrument", default=INSTRUMENT)
    parser.add_argument("--feature-version", default=FEATURE_VERSION)
    args = parser.parse_args(argv)
    conn = duckdb.connect(str(args.db))
    try:
        result = build_features(conn, instrument=args.instrument, feature_version=args.feature_version)
    finally:
        conn.close()
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
