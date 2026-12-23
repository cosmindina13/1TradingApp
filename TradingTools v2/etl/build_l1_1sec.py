"""
Build L1 1-Second Feature Bars (v2-native)
==========================================

Reads the L1 Parquet (written by csv_to_parquet.py) and builds 1-second bars
with the full microstructure feature set in replaydata.duckdb.bars_1sec_raw.

Port of v1 ``TradingTools/etl/build_l1_1sec.py``. v2 changes:
  * imports from ``_paths.py`` / ``etl.config`` (v2 only);
  * ``--db`` defaults to ``_paths.REPLAY_DB``;
  * ``--l1-dir`` defaults to ``etl.config.RAW_REPLAY_L1`` (which is
    ``<PARQUET_ROOT>/replay/l1``).

Usage:
  python etl/build_l1_1sec.py --date 20261130
  python etl/build_l1_1sec.py --date 20261130 --instrument NQ
"""

import sys
import argparse
import datetime
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))          # v2/etl
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))      # v2 root
from config import REPLAY_DB, RAW_REPLAY_L1, DEFAULT_INSTRUMENT, LARGE_TRADE_SIZE, bucket_1sec_expr  # noqa: E402


def parse_args():
    parser = argparse.ArgumentParser(description="Build L1 1-second feature bars")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--db", default=str(REPLAY_DB), help="Path to replaydata.duckdb")
    parser.add_argument("--l1-dir", default=str(RAW_REPLAY_L1), help="Directory containing L1 parquet files")
    return parser.parse_args()


def build_l1_1sec(date: str, instrument: str, db_path: str, l1_dir: str):
    """Build 1-second L1 bars with full microstructure features."""

    # Convert YYYYMMDD -> YYYY-MM-DD for DuckDB date parsing
    if len(date) == 8 and date.isdigit():
        date_fmt = f"{date[:4]}-{date[4:6]}-{date[6:8]}"
    else:
        date_fmt = date

    l1_parquet = Path(l1_dir) / f"{date}.parquet"
    if not l1_parquet.exists():
        print(f"ERROR: L1 parquet not found: {l1_parquet}")
        print(f"Run csv_to_parquet.py first for date {date}")
        sys.exit(1)

    print(f"[build_l1_1sec] Building 1-sec bars for {instrument} on {date}")
    print(f"  Input: {l1_parquet}")
    print(f"  Output: {db_path} (table: bars_1sec_raw)")

    conn = duckdb.connect(db_path)
    conn.execute("SET TIMEZONE = 'UTC'")

    # Delete existing rows for this instrument/date (idempotent)
    # Use actual parquet timestamp range to avoid wiping future dates
    # and to handle overnight data that spills into the next calendar day
    ts_range = conn.execute(f"""
        SELECT MIN(ts_ns), MAX(ts_ns) FROM read_parquet('{l1_parquet}')
    """).fetchone()
    # Parquet ranges can start at 05:00 (replay session start). Prior buggy builds also
    # wrote ghost buckets 5h EARLIER (00:00). Widen the delete window below the source
    # min by 6h so both correct rows AND stale ghost rows are purged before rebuilding.
    min_bucket = datetime.datetime.utcfromtimestamp(ts_range[0] / 1e9 - 6 * 3600).isoformat()
    max_bucket = datetime.datetime.utcfromtimestamp(ts_range[1] / 1e9 + 1).isoformat()
    conn.execute("""
        DELETE FROM bars_1sec_raw
        WHERE instrument = ? AND bucket >= ?::TIMESTAMP AND bucket < ?::TIMESTAMP
    """, [instrument, min_bucket, max_bucket])

    print("  Aggregating L1 ticks to 1-second bars...")

    # Step 1: Aggregate to 1-sec bars (without CVD)
    conn.execute(f"""
        INSERT INTO bars_1sec_raw
        WITH l1_data AS (
            SELECT
                            date_trunc('second', {bucket_1sec_expr()}) AS bucket,
                            side, price, size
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

            -- REPLAY EXTENSIONS
            -- VWAP
            SUM(price * size) / SUM(size) AS vwap,

            -- Buy/Sell Volume & Delta
            SUM(CASE WHEN side = 0 THEN size ELSE 0 END) AS buy_volume,
            SUM(CASE WHEN side = 1 THEN size ELSE 0 END) AS sell_volume,
            SUM(CASE WHEN side = 0 THEN size ELSE 0 END) - SUM(CASE WHEN side = 1 THEN size ELSE 0 END) AS delta,

            -- CVD (computed in Step 2 via UPDATE)
            NULL::BIGINT AS cvd,

            -- Trade stats
            COUNT(*) AS trade_count,
            SUM(CASE WHEN size >= {LARGE_TRADE_SIZE} THEN 1 ELSE 0 END) AS large_trade_count,
            SUM(CASE WHEN size >= {LARGE_TRADE_SIZE} THEN size ELSE 0 END) AS large_trade_volume,
            MAX(size) AS max_trade_size,

            -- Top-of-book (will be NULL for L1-only; populated by L2 builder)
            NULL::REAL AS bid_price_0,
            NULL::REAL AS ask_price_0,
            NULL::REAL AS spread,
            NULL::REAL AS spread_bps,
            NULL::REAL AS weighted_mid,

            -- Book depth (will be NULL for L1-only; populated by L2 builder)
            NULL::INTEGER AS bid_depth_0_5,
            NULL::INTEGER AS ask_depth_0_5,
            NULL::REAL AS book_imbalance_0_5,
            NULL::INTEGER AS liquidity_score_0_10,

            -- VWAP deviation
            (LAST(price) - (SUM(price * size) / SUM(size))) / (SUM(price * size) / SUM(size)) * 10000.0 AS vwap_dev_bps

        FROM l1_data
        GROUP BY bucket
        ORDER BY bucket
    """)

    row_count = conn.execute("""
        SELECT COUNT(*) FROM bars_1sec_raw WHERE instrument = ? AND bucket >= ?::DATE
    """, [instrument, date_fmt]).fetchone()[0]

    print(f"  Created {row_count:,} 1-second bars (step 1: aggregation)")

    # Step 2: Compute CVD (cumulative delta) as running sum
    print("  Computing CVD (cumulative volume delta)...")
    conn.execute(f"""
        UPDATE bars_1sec_raw
        SET cvd = (
            SELECT SUM(delta) OVER (
                ORDER BY bucket
                ROWS UNBOUNDED PRECEDING
            )
            FROM bars_1sec_raw b2
            WHERE b2.instrument = bars_1sec_raw.instrument
              AND b2.bucket = bars_1sec_raw.bucket
        )
        WHERE instrument = '{instrument}'
        AND bucket >= '{date_fmt}'::DATE
    """)

    print(f"  CVD computed for {row_count:,} rows (step 2: CVD)")

    # Verify
    sample = conn.execute("""
        SELECT bucket, open, high, low, close, volume, vwap, delta, cvd, buy_volume, sell_volume
        FROM bars_1sec_raw
        WHERE instrument = ? AND bucket >= ?::DATE
        ORDER BY bucket LIMIT 3
    """, [instrument, date_fmt]).fetchall()
    print(f"  Sample: {sample}")

    conn.close()
    print(f"[build_l1_1sec] Done! -> {row_count:,} rows in bars_1sec_raw")


if __name__ == "__main__":
    args = parse_args()
    build_l1_1sec(args.date, args.instrument, args.db, args.l1_dir)
