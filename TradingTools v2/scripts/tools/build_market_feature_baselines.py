"""Build descriptive same-window baselines from market_features_30m.

Reads the market_features_30m view in global_processed.duckdb; --check verifies only.
Only complete feature rows for the identical UTC clock window are included.
The resulting baseline is descriptive; causal consumers must restrict the
sample to prior session dates when scoring a current session.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = Path(str(_paths.GLOBAL_DB))
INSTRUMENT = "NQ"
SOURCE_FEATURE_VERSION = "market_features_30m/1"
BASELINE_VERSION = "market_regime_baselines_30m/1"

# Stored/computed comparison order; `built_at_utc` is excluded on purpose.
COMPARE_COLUMNS = (
    "instrument", "window_start_utc", "window_end_utc", "parent_regime",
    "resolution", "source_feature_version", "baseline_version", "session_count",
    "sample_start_date", "sample_end_date", "mean_volume", "median_volume",
    "minimum_volume", "maximum_volume", "standard_deviation",
)


def _baseline_rows(
    conn: duckdb.DuckDBPyConnection,
    instrument: str,
    source_feature_version: str,
    baseline_version: str,
    built_at: datetime,
) -> list[tuple[Any, ...]]:
    """Compute the baseline rows without touching the target table."""
    return conn.execute(
        """
        SELECT instrument, CAST(window_start_utc AS TIME), CAST(window_end_utc AS TIME),
               parent_regime, '1min', feature_version, ?, COUNT(*), MIN(session_date), MAX(session_date),
               AVG(volume_average), MEDIAN(volume_average), MIN(volume_average),
               MAX(volume_average), STDDEV_POP(volume_average), ?
        FROM market_features_30m
        WHERE instrument = ? AND feature_version = ? AND coverage_status = 'COMPLETE'
          AND volume_average IS NOT NULL
        GROUP BY instrument, CAST(window_start_utc AS TIME), CAST(window_end_utc AS TIME), parent_regime, feature_version
        ORDER BY 2
        """,
        [baseline_version, built_at, instrument, source_feature_version],
    ).fetchall()


def _table_exists(conn: duckdb.DuckDBPyConnection, name: str) -> bool:
    return bool(
        conn.execute(
            "SELECT 1 FROM information_schema.tables WHERE table_name = ?", [name]
        ).fetchone()
    )


def _same_value(stored: Any, computed: Any) -> bool:
    if stored is None or computed is None:
        return stored is computed
    if isinstance(stored, float) and isinstance(computed, float):
        return abs(stored - computed) <= 1e-9 * max(1.0, abs(stored), abs(computed))
    return stored == computed


def check_baselines(
    conn: duckdb.DuckDBPyConnection,
    *,
    instrument: str = INSTRUMENT,
    source_feature_version: str = SOURCE_FEATURE_VERSION,
    baseline_version: str = BASELINE_VERSION,
) -> int:
    """Verify stored baselines against a fresh computation. Writes nothing."""
    built_at = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
    computed = _baseline_rows(
        conn, instrument, source_feature_version, baseline_version, built_at
    )
    if not _table_exists(conn, "market_regime_baselines_30m"):
        print(f"CHECK OK: no stored baselines ({len(computed)} rows computable)")
        return 0
    stored = conn.execute(
        f"SELECT {', '.join(COMPARE_COLUMNS)} FROM market_regime_baselines_30m "
        "WHERE instrument = ? AND baseline_version = ? ORDER BY window_start_utc",
        [instrument, baseline_version],
    ).fetchall()
    if len(stored) != len(computed):
        print(f"CHECK FAIL: row count stored={len(stored)} computed={len(computed)}")
        return 1
    for s_row, c_row in zip(stored, computed):
        key = f"{c_row[1]} {c_row[3]}"
        for idx, column in enumerate(COMPARE_COLUMNS):
            if not _same_value(s_row[idx], c_row[idx]):
                print(
                    f"CHECK FAIL: {key} column {column} "
                    f"stored={s_row[idx]!r} computed={c_row[idx]!r}"
                )
                return 1
    print(f"CHECK OK: {len(computed)} rows match")
    return 0


def build_baselines(
    conn: duckdb.DuckDBPyConnection,
    *,
    instrument: str = INSTRUMENT,
    source_feature_version: str = SOURCE_FEATURE_VERSION,
    baseline_version: str = BASELINE_VERSION,
) -> dict[str, Any]:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS market_regime_baselines_30m (
            instrument VARCHAR, window_start_utc TIME, window_end_utc TIME,
            parent_regime VARCHAR, resolution VARCHAR, source_feature_version VARCHAR,
            baseline_version VARCHAR, session_count INTEGER, sample_start_date DATE,
            sample_end_date DATE, mean_volume DOUBLE, median_volume DOUBLE,
            minimum_volume DOUBLE, maximum_volume DOUBLE, standard_deviation DOUBLE,
            built_at_utc TIMESTAMP
        )"""
    )
    # Table column is TIMESTAMP (UTC clock value without attached timezone).
    # Do not pass an aware datetime to DuckDB: that path requires unavailable pytz.
    built_at = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
    rows = _baseline_rows(
        conn, instrument, source_feature_version, baseline_version, built_at
    )
    conn.execute("BEGIN TRANSACTION")
    try:
        conn.execute(
            "DELETE FROM market_regime_baselines_30m WHERE instrument = ? AND baseline_version = ?",
            [instrument, baseline_version],
        )
        conn.executemany("INSERT INTO market_regime_baselines_30m VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return {
        "instrument": instrument,
        "source_feature_version": source_feature_version,
        "baseline_version": baseline_version,
        "inserted_rows": len(rows),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--instrument", default=INSTRUMENT)
    parser.add_argument("--source-feature-version", default=SOURCE_FEATURE_VERSION)
    parser.add_argument("--baseline-version", default=BASELINE_VERSION)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify stored baselines against a fresh computation; writes nothing",
    )
    args = parser.parse_args(argv)
    if args.check:
        conn = duckdb.connect(str(args.db), read_only=True)
        try:
            return check_baselines(
                conn,
                instrument=args.instrument,
                source_feature_version=args.source_feature_version,
                baseline_version=args.baseline_version,
            )
        finally:
            conn.close()
    conn = duckdb.connect(str(args.db))
    try:
        result = build_baselines(
            conn,
            instrument=args.instrument,
            source_feature_version=args.source_feature_version,
            baseline_version=args.baseline_version,
        )
    finally:
        conn.close()
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
