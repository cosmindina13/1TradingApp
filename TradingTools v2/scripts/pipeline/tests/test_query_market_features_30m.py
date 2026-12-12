"""Tests for ``shared/query_market_features_30m.py``."""
import importlib.util
from datetime import date, datetime
from pathlib import Path

import duckdb
import pytest

MODULE_PATH = Path(__file__).resolve().parents[1] / "shared" / "query_market_features_30m.py"
SPEC = importlib.util.spec_from_file_location("query_market_features_30m", MODULE_PATH)
assert SPEC and SPEC.loader
qmf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(qmf)


def make_conn():
    conn = duckdb.connect(":memory:")
    conn.execute(
        "CREATE TABLE market_features_30m(instrument VARCHAR, session_date DATE, window_start_utc TIMESTAMP)"
    )
    conn.execute(
        "INSERT INTO market_features_30m VALUES (?, ?, ?), (?, ?, ?), (?, ?, ?)",
        [
            "NQ", date(2026, 8, 9), datetime(2026, 8, 9, 9),
            "NQ", date(2026, 8, 10), datetime(2026, 8, 10, 9),
            "NQ", date(2026, 8, 12), datetime(2026, 8, 12, 9),
        ],
    )
    return conn


def test_query_returns_only_available_dates_inside_requested_range():
    conn = make_conn()
    rows = qmf.query_feature_rows(conn, start_day=date(2026, 8, 8), end_day=date(2026, 8, 10))
    dates = [row[1] for row in rows]
    assert dates == [date(2026, 8, 9), date(2026, 8, 10)]
    prior_rows = qmf.query_prior_session_rows(
        conn, session_date=date(2026, 8, 10), start_day=date(2026, 8, 8), end_day=date(2026, 8, 12)
    )
    assert [row[1] for row in prior_rows] == [date(2026, 8, 9)]
    conn.close()


def test_utc_bounds_are_half_open():
    conn = duckdb.connect(":memory:")
    conn.execute(
        "CREATE TABLE market_features_30m(instrument VARCHAR, session_date DATE, window_start_utc TIMESTAMP)"
    )
    conn.execute(
        "INSERT INTO market_features_30m VALUES (?, ?, ?), (?, ?, ?)",
        [
            "NQ", date(2026, 8, 10), datetime(2026, 8, 10, 6, 0),
            "NQ", date(2026, 8, 10), datetime(2026, 8, 10, 13, 30),
        ],
    )
    rows = qmf.query_feature_rows(
        conn,
        start_day=date(2026, 8, 10),
        end_day=date(2026, 8, 10),
        start_utc="2026-08-10 06:00:00",
        end_utc="2026-08-10 13:30:00",
    )
    assert [row[2] for row in rows] == [datetime(2026, 8, 10, 6, 0)]
    conn.close()


def test_non_whitelisted_table_is_rejected():
    conn = make_conn()
    with pytest.raises(ValueError):
        qmf.query_prior_session_rows(
            conn,
            session_date=date(2026, 8, 10),
            start_day=date(2026, 8, 8),
            end_day=date(2026, 8, 12),
            table="bars_1min",
        )
    conn.close()


def test_reversed_date_range_is_rejected():
    conn = make_conn()
    with pytest.raises(ValueError):
        qmf.query_feature_rows(conn, start_day=date(2026, 8, 10), end_day=date(2026, 8, 8))
    conn.close()


def test_interval_default_filters_to_30m_and_none_returns_every_interval():
    conn = duckdb.connect(":memory:")
    conn.execute(
        "CREATE TABLE market_features(instrument VARCHAR, session_date DATE, "
        "interval VARCHAR, window_start_utc TIMESTAMP)"
    )
    conn.execute(
        "INSERT INTO market_features VALUES "
        "(?, ?, ?, ?), (?, ?, ?, ?), (?, ?, ?, ?), (?, ?, ?, ?)",
        [
            "NQ", date(2026, 8, 9), "30m", datetime(2026, 8, 9, 9, 0),
            "NQ", date(2026, 8, 9), "1h", datetime(2026, 8, 9, 9, 0),
            "NQ", date(2026, 8, 10), "30m", datetime(2026, 8, 10, 9, 0),
            "NQ", date(2026, 8, 10), "1h", datetime(2026, 8, 10, 9, 0),
        ],
    )
    # ``SELECT *`` column order is the declared one:
    # instrument, session_date, interval, window_start_utc -> interval is row[2].
    default_rows = qmf.query_feature_rows(
        conn, start_day=date(2026, 8, 9), end_day=date(2026, 8, 10)
    )
    assert len(default_rows) == 2
    assert all(row[2] == "30m" for row in default_rows)
    unfiltered_rows = qmf.query_feature_rows(
        conn, start_day=date(2026, 8, 9), end_day=date(2026, 8, 10), interval=None
    )
    assert len(unfiltered_rows) == 4
    assert {row[2] for row in unfiltered_rows} == {"30m", "1h"}
    conn.close()
