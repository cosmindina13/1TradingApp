"""Read helpers for the derived market-feature tables only.

This module reads exactly ONE table at a time: ``market_features`` (the versioned
30m + 1h table in ``global_processed.duckdb``) when present, else the legacy
``market_features_30m`` table (the pre-merge 30-minute table, now a view of the
former). Both carry ``instrument``, ``session_date``, ``window_start_utc`` and
``feature_version``; only ``market_features`` has ``interval``, so the
``interval`` filter is applied when that column exists and skipped on a legacy
table, where every row is a 30m row by construction. It is **not** a general bar
loader -- it never touches ``bars_1min`` or ``bars_15sec``, and it deliberately
has no ``query_bars()``.

Extending it into a general query/bar hub was measured and **REJECTED
2026-11-17**: only 4 tables have a live reader while 6 have none, ~30 bar call
sites each carry their own predicate and column shape, and the real
duplication is the 75 files that re-declare the DB path -- a one-constant fix,
tracked separately. See
``Organising reports/PLAN_query_py_restructure_ON_HOLD.md`` section 1.

Renamed on 2026-11-17 from the old general-purpose ``query.py`` in this
package; ``resolve_period`` and ``query_period_rows`` were deleted with it
(zero callers).
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import duckdb

#: The only tables this module may read. Anything else is a programming error.
ALLOWED_TABLES: tuple[str, ...] = ("market_features", "market_features_30m")
FEATURE_TABLE = "market_features"

_LEGACY_ORDER_BY = "ORDER BY session_date, window_start_utc"
_ORDER_BY = "ORDER BY session_date, interval, window_start_utc"


def _assert_allowed_table(table: str) -> str:
    """Return *table* if it is whitelisted, else raise ``ValueError``."""
    if table not in ALLOWED_TABLES:
        raise ValueError(
            f"table {table!r} is not readable by this module; allowed: {ALLOWED_TABLES}"
        )
    return table


def _exists(conn: duckdb.DuckDBPyConnection, name: str) -> bool:
    """Return whether relation *name* exists in *conn*."""
    return bool(
        conn.execute(
            "SELECT 1 FROM information_schema.tables WHERE table_name = ? LIMIT 1",
            [name],
        ).fetchone()
    )


def _resolve_table(conn: duckdb.DuckDBPyConnection, interval: str | None = "30m") -> str:
    """Pick a whitelisted relation at call time (never caller input)."""
    present = [t for t in ALLOWED_TABLES if _exists(conn, t)]
    if not present:
        raise ValueError(f"none of {ALLOWED_TABLES} exists in this connection")
    if interval == "30m" and "market_features_30m" in present:
        return "market_features_30m"   # legacy 19-column 30m slice (view or table)
    if FEATURE_TABLE in present:
        return FEATURE_TABLE
    return "market_features_30m"


def _has_column(conn: duckdb.DuckDBPyConnection, table: str, column: str) -> bool:
    return bool(
        conn.execute(
            "SELECT 1 FROM information_schema.columns "
            "WHERE table_name = ? AND column_name = ? LIMIT 1",
            [table, column],
        ).fetchone()
    )


def query_feature_rows(
    conn: duckdb.DuckDBPyConnection,
    *,
    start_day: date,
    end_day: date,
    start_utc: str | None = None,
    end_utc: str | None = None,
    feature_version: str | None = None,
    instrument: str = "NQ",
    interval: str | None = "30m",
) -> list[tuple[Any, ...]]:
    """Query feature rows using explicit UTC-inclusive date bounds.

    Date bounds are inclusive. ``start_utc`` and ``end_utc`` are optional
    filters on ``window_start_utc`` and are applied half-open
    (``>= start_utc AND < end_utc``), both passed as bound parameters and cast
    to ``TIMESTAMP``. ``interval`` filters the ``interval`` column when the
    resolved table has one (``None`` = no filter); on a legacy table without
    that column the filter is skipped, so the call keeps its 30m-only meaning.
    The 30m default reads ``market_features_30m`` so callers keep the legacy
    column shape, while other intervals read ``market_features``.
    The caller chooses whether a study uses one day, two days, seven days, or
    another period; this helper does not invent missing sessions or pick a
    study period.
    """
    if end_day < start_day:
        raise ValueError("end_day precedes start_day")
    table = _resolve_table(conn, interval)
    has_interval = _has_column(conn, table, "interval")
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
    if interval is not None and has_interval:
        clauses.append("interval = ?")
        params.append(interval)
    # The table name is a literal chosen from ALLOWED_TABLES at call time,
    # never interpolated from caller input.
    order_by = _ORDER_BY if has_interval else _LEGACY_ORDER_BY
    query = f"SELECT * FROM {table} WHERE " + " AND ".join(clauses) + " " + order_by
    return conn.execute(query, params).fetchall()


def query_prior_session_rows(
    conn: duckdb.DuckDBPyConnection,
    *,
    session_date: date,
    start_day: date,
    end_day: date,
    **filters: Any,
) -> list[tuple[Any, ...]]:
    """Query only feature rows strictly before the session being evaluated.

    ``end_day`` is clamped to ``session_date - 1 day``, so a session can never
    enter its own causal baseline. The caller must still record the eligible
    sample count.

    **No live caller today** -- this helper is kept solely because that clamp
    is a good and rare rule worth preserving. A ``table=`` filter, if passed,
    is checked against :data:`ALLOWED_TABLES` and raises ``ValueError``
    otherwise; all other ``**filters`` go straight to
    :func:`query_feature_rows`.
    """
    if end_day < start_day:
        raise ValueError("end_day precedes start_day")
    _assert_allowed_table(filters.pop("table", FEATURE_TABLE))
    if end_day >= session_date:
        end_day = session_date - timedelta(days=1)
    if end_day < start_day:
        return []
    return query_feature_rows(
        conn,
        start_day=start_day,
        end_day=end_day,
        **filters,
    )
