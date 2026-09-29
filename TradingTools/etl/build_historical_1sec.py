"""
Build Historical 1-Second Feature Bars
=======================================
Reads historical Last tick Parquet (from historical_txt_to_parquet.py) and builds
1-second bars with base OHLCV + VWAP in historicaldata.duckdb.bars_1sec.
Replay extension columns are set to NULL (unified schema with replay DB).

Usage:
  python build_historical_1sec.py --date 20260726
  python build_historical_1sec.py --date 20260726 --instrument NQ
"""

import sys
import argparse
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).parent))
from config import (
    HISTORICAL_DB, RAW_HISTORICAL_TICK_LAST, DEFAULT_INSTRUMENT,
    get_bars_create_sql, bucket_1sec_expr,
)


def parse_args():
    parser = argparse.ArgumentParser(description="Build historical 1-second bars")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--db", default=str(HISTORICAL_DB), help="Path to historicaldata.duckdb")
    parser.add_argument("--l1-dir", default=str(RAW_HISTORICAL_TICK_LAST), help="Directory containing Last tick parquet files")
    return parser.parse_args()


def build_historical_1sec(date: str, instrument: str, db_path: str, l1_dir: str):
    """Build 1-second bars from historical Last tick parquet.

    Uses the unified schema (same as replay bars_1sec).
    Replay extension columns are NULL (historical has no L2/side data).
    """

    # Convert YYYYMMDD -> YYYY-MM-DD
    if len(date) == 8 and date.isdigit():
        date_fmt = f"{date[:4]}-{date[4:6]}-{date[6:8]}"
    else:
        date_fmt = date

    l1_parquet = Path(l1_dir) / f"{date}.parquet"
    if not l1_parquet.exists():
        print(f"ERROR: Last tick parquet not found: {l1_parquet}")
        print(f"Run historical_txt_to_parquet.py first for date {date}")
        sys.exit(1)

    print(f"[build_historical_1sec] Building 1-sec bars for {instrument} on {date}")
    print(f"  Input: {l1_parquet}")
    print(f"  Output: {db_path} (table: bars_1sec)")

    conn = duckdb.connect(db_path)

    # Ensure table exists with unified schema (same as replay DB)
    conn.execute(get_bars_create_sql("bars_1sec"))

    # Delete existing rows for this instrument/date (idempotent)
    conn.execute("""
        DELETE FROM bars_1sec
        WHERE instrument = ? AND bucket >= ?::DATE
    """, [instrument, date_fmt])

    print("  Aggregating Last ticks to 1-second bars...")

    # Build 1-sec bars with base OHLCV + VWAP, NULL for all replay extensions
    conn.execute(f"""
        INSERT INTO bars_1sec
        WITH l1_data AS (
            SELECT
                date_trunc('second', {bucket_1sec_expr()}) AS bucket,
                                price, size
            FROM read_parquet('{l1_parquet}')
            WHERE ts_ns IS NOT NULL
        )
        SELECT
            '{instrument}' AS instrument,
            bucket,

            -- BASE COLUMNS
            FIRST(price) AS open,
            MAX(price) AS high,
            MIN(price) AS low,
            LAST(price) AS close,
            SUM(size) AS volume,

            -- VWAP (computed from Last ticks)
            SUM(price * size) / SUM(size) AS vwap,

            -- REPLAY EXTENSIONS: NULL (historical has no L2/side data)
            NULL::INTEGER AS buy_volume,
            NULL::INTEGER AS sell_volume,
            NULL::INTEGER AS delta,
            NULL::BIGINT AS cvd,
            NULL::INTEGER AS trade_count,
            NULL::INTEGER AS large_trade_count,
            NULL::INTEGER AS large_trade_volume,
            NULL::INTEGER AS max_trade_size,
            NULL::REAL AS bid_price_0,
            NULL::REAL AS ask_price_0,
            NULL::REAL AS spread,
            NULL::REAL AS spread_bps,
            NULL::REAL AS weighted_mid,
            NULL::INTEGER AS bid_depth_0_5,
            NULL::INTEGER AS ask_depth_0_5,
            NULL::REAL AS book_imbalance_0_5,
            NULL::INTEGER AS liquidity_score_0_10,
            NULL::REAL AS vwap_dev_bps

        FROM l1_data
        GROUP BY bucket
        ORDER BY bucket
    """)

    row_count = conn.execute("""
        SELECT COUNT(*) FROM bars_1sec WHERE instrument = ? AND bucket >= ?::DATE
    """, [instrument, date_fmt]).fetchone()[0]

    print(f"  Created {row_count:,} 1-second bars")

    # Verify
    sample = conn.execute("""
        SELECT bucket, open, high, low, close, volume, vwap, buy_volume, delta
        FROM bars_1sec
        WHERE instrument = ? AND bucket >= ?::DATE
        ORDER BY bucket LIMIT 3
    """, [instrument, date_fmt]).fetchall()
    print(f"  Sample: {sample}")

    conn.close()
    print(f"[build_historical_1sec] Done! -> {row_count:,} rows in bars_1sec")


if __name__ == "__main__":
    args = parse_args()
    build_historical_1sec(args.date, args.instrument, args.db, args.l1_dir)
