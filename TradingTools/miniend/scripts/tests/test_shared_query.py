import importlib.util
from datetime import date, datetime
from pathlib import Path

import duckdb

MODULE_PATH = Path(__file__).resolve().parents[1] / "shared" / "query.py"
SPEC = importlib.util.spec_from_file_location("shared_query", MODULE_PATH)
assert SPEC and SPEC.loader
shared_query = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(shared_query)


def test_period_range_uses_calendar_days_including_anchor():
    assert shared_query.resolve_period(date(2026, 8, 10), 1) == (date(2026, 8, 10), date(2026, 8, 10))
    assert shared_query.resolve_period(date(2026, 8, 10), 2) == (date(2026, 8, 9), date(2026, 8, 10))
    assert shared_query.resolve_period(date(2026, 8, 10), 30) == (date(2026, 7, 12), date(2026, 8, 10))


def test_query_returns_only_available_dates_inside_requested_range():
    conn = duckdb.connect(":memory:")
    conn.execute("CREATE TABLE market_features_30m(instrument VARCHAR, session_date DATE, window_start_utc TIMESTAMP)")
    conn.execute(
        "INSERT INTO market_features_30m VALUES (?, ?, ?), (?, ?, ?), (?, ?, ?)",
        [
            "NQ", date(2026, 8, 9), datetime(2026, 8, 9, 9),
            "NQ", date(2026, 8, 10), datetime(2026, 8, 10, 9),
            "NQ", date(2026, 8, 12), datetime(2026, 8, 12, 9),
        ],
    )
    rows = shared_query.query_feature_rows(conn, start_day=date(2026, 8, 8), end_day=date(2026, 8, 10))
    dates = [row[1] for row in rows]
    assert dates == [date(2026, 8, 9), date(2026, 8, 10)]
    prior_rows = shared_query.query_prior_session_rows(conn, session_date=date(2026, 8, 10), start_day=date(2026, 8, 8), end_day=date(2026, 8, 12))
    assert [row[1] for row in prior_rows] == [date(2026, 8, 9)]
    conn.close()


def test_period_rejects_non_positive_days():
    try:
        shared_query.resolve_period(date(2026, 8, 10), 0)
    except ValueError as exc:
        assert "positive" in str(exc)
    else:
        raise AssertionError("zero-day period should be rejected")
