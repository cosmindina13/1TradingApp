"""Build descriptive same-window baselines from market_features_30m.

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

DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
INSTRUMENT = "NQ"
SOURCE_FEATURE_VERSION = "market_features_30m/1"
BASELINE_VERSION = "market_regime_baselines_30m/1"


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
    rows = conn.execute(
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
    args = parser.parse_args(argv)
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
