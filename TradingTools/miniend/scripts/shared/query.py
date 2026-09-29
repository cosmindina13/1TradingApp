"""Shared read helpers for derived miniend feature tables.

The helpers return only the requested date range and preserve the actual
available feature rows. They do not invent missing sessions or choose a study
period for callers.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import duckdb


def resolve_period(anchor_day: date, days: int) -> tuple[date, date]:
    """Return an inclusive calendar-date range ending on anchor_day."""
    if days < 1:
        raise ValueError("days must be positive")
    return anchor_day - timedelta(days=days - 1), anchor_day


def query_feature_rows(
    conn: duckdb.DuckDBPyConnection,
    *,
    table: str = "market_features_30m",
    instrument: str = "NQ",
    start_day: date,
    end_day: date,
    start_utc: str | None = None,
    end_utc: str | None = None,
    feature_version: str | None = None,
) -> list[tuple[Any, ...]]:
    """Query feature rows using explicit UTC-inclusive date bounds.

    `start_utc` and `end_utc` are optional time filters applied to the feature
    table's UTC window columns. Date bounds are inclusive; the caller chooses
    whether a study uses one day, two days, seven days, or another period.
    """
    if end_day < start_day:
        raise ValueError("end_day precedes start_day")
    clauses = ["instrument = ?", "session_date >= ?", "session_date <= ?"]
    params: list[Any] = [instrument, start_day, end_day]
    if start_utc is not None:
        clauses.append("window_start_utc >= CAST(? AS TIMESTAMP)")
        params.append(start_utc)
    if end_utc is not None:
        clauses.append("window_start_utc < CAST(? AS TIMESTAMP)")
        params.append(end_utc)
    if feature_version is not None:
        clauses.append("feature_version = ?")
        params.append(feature_version)
    query = f"SELECT * FROM {table} WHERE {' AND '.join(clauses)} ORDER BY session_date, window_start_utc"
    return conn.execute(query, params).fetchall()


def query_period_rows(
    conn: duckdb.DuckDBPyConnection,
    anchor_day: date,
    days: int,
    **filters: Any,
) -> list[tuple[Any, ...]]:
    """Convenience wrapper for a caller-selected positive calendar-day period."""
    start_day, end_day = resolve_period(anchor_day, days)
    return query_feature_rows(conn, start_day=start_day, end_day=end_day, **filters)


def query_prior_session_rows(
    conn: duckdb.DuckDBPyConnection,
    *,
    session_date: date,
    start_day: date,
    end_day: date,
    table: str = "market_features_30m",
    instrument: str = "NQ",
    start_utc: str | None = None,
    end_utc: str | None = None,
    feature_version: str | None = None,
) -> list[tuple[Any, ...]]:
    """Query only feature rows strictly before the session being evaluated.

    This helper prevents a current or future session from entering its own
    causal baseline. The caller must still record the eligible sample count.
    """
    if end_day < start_day:
        raise ValueError("end_day precedes start_day")
    if end_day >= session_date:
        end_day = session_date - timedelta(days=1)
    if end_day < start_day:
        return []
    return query_feature_rows(
        conn,
        table=table,
        instrument=instrument,
        start_day=start_day,
        end_day=end_day,
        start_utc=start_utc,
        end_utc=end_utc,
        feature_version=feature_version,
    )
