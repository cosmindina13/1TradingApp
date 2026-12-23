"""
Build L2 Snapshots (1-second) — v2-native
=========================================

Reads L2 parquet (book updates) and builds 1-second snapshots with
top-of-book, depth, spread stats, OFI and large-level detection.

L2 Parquet columns: ts_ns, side (0=ask, 1=bid), depth, level_index, price, size, nanos

Output: replaydata.duckdb.l2_snapshots_1sec_raw (bare l2_snapshots_1sec is the
NULL-safe VIEW over it).

Port of v1 ``TradingTools/etl/build_l2_1sec.py`` — SQL unchanged; paths from v2.

Usage:
  python etl/build_l2_1sec.py --date 20261130
  python etl/build_l2_1sec.py --date 20261130 --instrument NQ
"""

import sys
import argparse
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))          # v2/etl
from config import (
    REPLAY_DB, RAW_REPLAY_L2, DEFAULT_INSTRUMENT,
    get_bars_create_sql, bucket_1sec_expr,
)


def parse_args():
    parser = argparse.ArgumentParser(description="Build L2 1-second snapshots")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--db", default=str(REPLAY_DB), help="Path to replaydata.duckdb")
    parser.add_argument("--l2-dir", default=str(RAW_REPLAY_L2), help="Directory containing L2 parquet files")
    return parser.parse_args()


L2_CREATE_SQL = """
    CREATE TABLE IF NOT EXISTS l2_snapshots_1sec_raw (
        instrument TEXT,
        bucket TIMESTAMP,
        bid_price_0 FLOAT,
        bid_size_0 INTEGER,
        ask_price_0 FLOAT,
        ask_size_0 INTEGER,
        spread FLOAT,
        spread_bps FLOAT,
        weighted_mid FLOAT,
        bid_depth_0_5 INTEGER,
        ask_depth_0_5 INTEGER,
        total_depth_0_5 INTEGER,
        book_imbalance_0_5 FLOAT,
        bid_depth_0_10 INTEGER,
        ask_depth_0_10 INTEGER,
        liquidity_score_0_10 INTEGER,
        spread_min FLOAT,
        spread_avg FLOAT,
        spread_max FLOAT,
        bid_depth_change INTEGER,
        ask_depth_change INTEGER,
        ofi INTEGER,
        large_bid_level_flag BOOLEAN,
        large_ask_level_flag BOOLEAN,
        large_level_price FLOAT,
        large_level_side TEXT,
        large_level_size INTEGER,
        PRIMARY KEY (instrument, bucket)
    )
"""


def build_l2_1sec(date: str, instrument: str, db_path: str, l2_dir: str):
    """Build 1-second L2 snapshots from L2 parquet data."""

    if len(date) == 8 and date.isdigit():
        date_fmt = f"{date[:4]}-{date[4:6]}-{date[6:8]}"
    else:
        date_fmt = date

    l2_parquet = Path(l2_dir) / f"{date}.parquet"
    if not l2_parquet.exists():
        print(f"WARNING: L2 parquet not found: {l2_parquet}")
        print(f"  This date has no L2 book data (L1-only export). Skipping L2 snapshots.")
        print(f"  bars_1sec and rollups will still be built from L1 data.")
        sys.exit(0)

    print(f"[build_l2_1sec] Building 1-sec L2 snapshots for {instrument} on {date}")
    print(f"  Input: {l2_parquet}")
    print(f"  Output: {db_path} (table: l2_snapshots_1sec_raw)")

    conn = duckdb.connect(db_path)
    conn.execute("SET TIMEZONE = 'UTC'")

    # Ensure table exists
    conn.execute(L2_CREATE_SQL)

    # Delete existing rows for this instrument/date (idempotent)
    conn.execute("""
        DELETE FROM l2_snapshots_1sec_raw
        WHERE instrument = ? AND bucket >= ?::DATE
    """, [instrument, date_fmt])

    print("  Processing L2 book updates...")

    # Build 1-second snapshots
    # Approach:
    # 1. Get last state of each (side, depth) per bucket → book snapshot
    # 2. Compute spread stats from updates within each bucket
    # 3. Compute OFI from size changes at depth=0
    conn.execute(f"""
        INSERT INTO l2_snapshots_1sec_raw
        WITH l2_data AS (
            SELECT
                            date_trunc('second', {bucket_1sec_expr()}) AS bucket,
                            side,
                            depth,
                            price,
                            size,
                            ts_ns
            FROM read_parquet('{l2_parquet}')
            WHERE ts_ns IS NOT NULL
        ),

        -- Last state of each (side, depth) per bucket
        last_state AS (
            SELECT DISTINCT ON (bucket, side, depth)
                bucket, side, depth, price, size
            FROM l2_data
            ORDER BY bucket, side, depth, ts_ns DESC
        ),

        -- Pivot to get book state at each depth level
        book_state AS (
            SELECT
                bucket,
                -- Top of book (depth 0)
                MAX(CASE WHEN side=1 AND depth=0 THEN price END) AS bid_price_0,
                MAX(CASE WHEN side=1 AND depth=0 THEN size END) AS bid_size_0,
                MIN(CASE WHEN side=0 AND depth=0 THEN price END) AS ask_price_0,
                MAX(CASE WHEN side=0 AND depth=0 THEN size END) AS ask_size_0,
                -- Depth 1-4 (for depth_0_5)
                MAX(CASE WHEN side=1 AND depth=1 THEN size END) AS bid_size_1,
                MAX(CASE WHEN side=1 AND depth=2 THEN size END) AS bid_size_2,
                MAX(CASE WHEN side=1 AND depth=3 THEN size END) AS bid_size_3,
                MAX(CASE WHEN side=1 AND depth=4 THEN size END) AS bid_size_4,
                MAX(CASE WHEN side=0 AND depth=1 THEN size END) AS ask_size_1,
                MAX(CASE WHEN side=0 AND depth=2 THEN size END) AS ask_size_2,
                MAX(CASE WHEN side=0 AND depth=3 THEN size END) AS ask_size_3,
                MAX(CASE WHEN side=0 AND depth=4 THEN size END) AS ask_size_4,
                -- Depth 5-9 (for depth_0_10)
                MAX(CASE WHEN side=1 AND depth=5 THEN size END) AS bid_size_5,
                MAX(CASE WHEN side=1 AND depth=6 THEN size END) AS bid_size_6,
                MAX(CASE WHEN side=1 AND depth=7 THEN size END) AS bid_size_7,
                MAX(CASE WHEN side=1 AND depth=8 THEN size END) AS bid_size_8,
                MAX(CASE WHEN side=1 AND depth=9 THEN size END) AS bid_size_9,
                MAX(CASE WHEN side=0 AND depth=5 THEN size END) AS ask_size_5,
                MAX(CASE WHEN side=0 AND depth=6 THEN size END) AS ask_size_6,
                MAX(CASE WHEN side=0 AND depth=7 THEN size END) AS ask_size_7,
                MAX(CASE WHEN side=0 AND depth=8 THEN size END) AS ask_size_8,
                MAX(CASE WHEN side=0 AND depth=9 THEN size END) AS ask_size_9
            FROM last_state
            GROUP BY bucket
        ),

        -- Spread stats: compute spread at each update within bucket
        -- For each update, get the current best bid and ask
        spread_updates AS (
            SELECT
                d.bucket,
                d.ts_ns,
                d.side,
                d.depth,
                d.price,
                d.size,
                -- Get last known best bid price at this timestamp
                (SELECT MAX(price) FROM l2_data d2
                 WHERE d2.bucket = d.bucket AND d2.side = 1 AND d2.depth = 0
                 AND d2.ts_ns <= d.ts_ns) AS cur_bid_price,
                -- Get last known best ask price at this timestamp
                (SELECT MIN(price) FROM l2_data d2
                 WHERE d2.bucket = d.bucket AND d2.side = 0 AND d2.depth = 0
                 AND d2.ts_ns <= d.ts_ns) AS cur_ask_price
            FROM l2_data d
            WHERE d.depth = 0
        ),
        spread_stats AS (
            SELECT
                bucket,
                MIN(cur_ask_price - cur_bid_price) AS spread_min,
                AVG(cur_ask_price - cur_bid_price) AS spread_avg,
                MAX(cur_ask_price - cur_bid_price) AS spread_max
            FROM spread_updates
            WHERE cur_bid_price IS NOT NULL AND cur_ask_price IS NOT NULL
            GROUP BY bucket
        ),

        -- OFI: compute size changes at depth=0, then aggregate
        -- Step 1: compute LAG for each (bucket, side)
        ofi_raw AS (
            SELECT
                bucket, side, size,
                LAG(size) OVER (PARTITION BY bucket, side ORDER BY ts_ns) AS prev_size
            FROM l2_data
            WHERE depth = 0
        ),
        -- Step 2: aggregate size changes
        ofi_calc AS (
            SELECT
                bucket,
                SUM(
                    CASE
                        WHEN side = 1 THEN (size - prev_size)
                        WHEN side = 0 THEN -(size - prev_size)
                        ELSE 0
                    END
                ) AS ofi
            FROM ofi_raw
            WHERE prev_size IS NOT NULL
            GROUP BY bucket
        ),

        -- Depth changes at top of book
        depth_raw AS (
            SELECT
                bucket, side, size,
                LAG(size) OVER (PARTITION BY bucket, side ORDER BY ts_ns) AS prev_size
            FROM l2_data
            WHERE depth = 0
        ),
        depth_changes AS (
            SELECT
                bucket,
                SUM(CASE WHEN side = 1 THEN (size - prev_size) ELSE 0 END) AS bid_depth_change,
                SUM(CASE WHEN side = 0 THEN (size - prev_size) ELSE 0 END) AS ask_depth_change
            FROM depth_raw
            WHERE prev_size IS NOT NULL
            GROUP BY bucket
        ),

        -- Large level detection (size > 500 at any level)
        large_levels AS (
            SELECT
                bucket,
                ANY_VALUE(CASE WHEN side = 1 AND size > 500 THEN TRUE ELSE FALSE END) AS large_bid_level_flag,
                ANY_VALUE(CASE WHEN side = 0 AND size > 500 THEN TRUE ELSE FALSE END) AS large_ask_level_flag,
                ANY_VALUE(CASE WHEN size > 500 THEN price END) AS large_level_price,
                ANY_VALUE(CASE WHEN size > 500 THEN CASE WHEN side = 1 THEN 'Bid' WHEN side = 0 THEN 'Ask' END END) AS large_level_side,
                ANY_VALUE(CASE WHEN size > 500 THEN size END) AS large_level_size
            FROM l2_data
            WHERE size > 500
            GROUP BY bucket
        )

        SELECT
            '{instrument}' AS instrument,
            b.bucket,

            -- Top of book
            b.bid_price_0,
            b.bid_size_0,
            b.ask_price_0,
            b.ask_size_0,

            -- Spread metrics
            b.ask_price_0 - b.bid_price_0 AS spread,
            (b.ask_price_0 - b.bid_price_0) / b.bid_price_0 * 10000.0 AS spread_bps,
            (b.bid_price_0 * b.bid_size_0 + b.ask_price_0 * b.ask_size_0) /
                (b.bid_size_0 + b.ask_size_0) AS weighted_mid,

            -- Depth 0-5 (levels 0-4)
            COALESCE(b.bid_size_0, 0) + COALESCE(b.bid_size_1, 0) + COALESCE(b.bid_size_2, 0) +
                COALESCE(b.bid_size_3, 0) + COALESCE(b.bid_size_4, 0) AS bid_depth_0_5,
            COALESCE(b.ask_size_0, 0) + COALESCE(b.ask_size_1, 0) + COALESCE(b.ask_size_2, 0) +
                COALESCE(b.ask_size_3, 0) + COALESCE(b.ask_size_4, 0) AS ask_depth_0_5,
            COALESCE(b.bid_size_0, 0) + COALESCE(b.bid_size_1, 0) + COALESCE(b.bid_size_2, 0) +
                COALESCE(b.bid_size_3, 0) + COALESCE(b.bid_size_4, 0) +
                COALESCE(b.ask_size_0, 0) + COALESCE(b.ask_size_1, 0) + COALESCE(b.ask_size_2, 0) +
                COALESCE(b.ask_size_3, 0) + COALESCE(b.ask_size_4, 0) AS total_depth_0_5,

            -- Book imbalance (bid_depth - ask_depth) / (bid_depth + ask_depth)
            (COALESCE(b.bid_size_0, 0) + COALESCE(b.bid_size_1, 0) + COALESCE(b.bid_size_2, 0) +
                COALESCE(b.bid_size_3, 0) + COALESCE(b.bid_size_4, 0) -
                COALESCE(b.ask_size_0, 0) - COALESCE(b.ask_size_1, 0) - COALESCE(b.ask_size_2, 0) -
                COALESCE(b.ask_size_3, 0) - COALESCE(b.ask_size_4, 0)) * 1.0 /
                NULLIF(COALESCE(b.bid_size_0, 0) + COALESCE(b.bid_size_1, 0) + COALESCE(b.bid_size_2, 0) +
                COALESCE(b.bid_size_3, 0) + COALESCE(b.bid_size_4, 0) +
                COALESCE(b.ask_size_0, 0) + COALESCE(b.ask_size_1, 0) + COALESCE(b.ask_size_2, 0) +
                COALESCE(b.ask_size_3, 0) + COALESCE(b.ask_size_4, 0), 0) AS book_imbalance_0_5,

            -- Depth 0-10 (levels 0-9)
            COALESCE(b.bid_size_0, 0) + COALESCE(b.bid_size_1, 0) + COALESCE(b.bid_size_2, 0) +
                COALESCE(b.bid_size_3, 0) + COALESCE(b.bid_size_4, 0) + COALESCE(b.bid_size_5, 0) +
                COALESCE(b.bid_size_6, 0) + COALESCE(b.bid_size_7, 0) + COALESCE(b.bid_size_8, 0) +
                COALESCE(b.bid_size_9, 0) AS bid_depth_0_10,
            COALESCE(b.ask_size_0, 0) + COALESCE(b.ask_size_1, 0) + COALESCE(b.ask_size_2, 0) +
                COALESCE(b.ask_size_3, 0) + COALESCE(b.ask_size_4, 0) + COALESCE(b.ask_size_5, 0) +
                COALESCE(b.ask_size_6, 0) + COALESCE(b.ask_size_7, 0) + COALESCE(b.ask_size_8, 0) +
                COALESCE(b.ask_size_9, 0) AS ask_depth_0_10,

            -- Liquidity score: total depth / 10 (simple metric)
            (COALESCE(b.bid_size_0, 0) + COALESCE(b.bid_size_1, 0) + COALESCE(b.bid_size_2, 0) +
                COALESCE(b.bid_size_3, 0) + COALESCE(b.bid_size_4, 0) + COALESCE(b.bid_size_5, 0) +
                COALESCE(b.bid_size_6, 0) + COALESCE(b.bid_size_7, 0) + COALESCE(b.bid_size_8, 0) +
                COALESCE(b.bid_size_9, 0) +
                COALESCE(b.ask_size_0, 0) + COALESCE(b.ask_size_1, 0) + COALESCE(b.ask_size_2, 0) +
                COALESCE(b.ask_size_3, 0) + COALESCE(b.ask_size_4, 0) + COALESCE(b.ask_size_5, 0) +
                COALESCE(b.ask_size_6, 0) + COALESCE(b.ask_size_7, 0) + COALESCE(b.ask_size_8, 0) +
                COALESCE(b.ask_size_9, 0)) / 10 AS liquidity_score_0_10,

            -- Spread stats
            s.spread_min,
            s.spread_avg,
            s.spread_max,

            -- Depth changes
            COALESCE(d.bid_depth_change, 0) AS bid_depth_change,
            COALESCE(d.ask_depth_change, 0) AS ask_depth_change,

            -- OFI
            COALESCE(o.ofi, 0) AS ofi,

            -- Large level flags
            COALESCE(l.large_bid_level_flag, FALSE) AS large_bid_level_flag,
            COALESCE(l.large_ask_level_flag, FALSE) AS large_ask_level_flag,
            l.large_level_price,
            l.large_level_side,
            l.large_level_size

        FROM book_state b
        LEFT JOIN spread_stats s ON b.bucket = s.bucket
        LEFT JOIN depth_changes d ON b.bucket = d.bucket
        LEFT JOIN ofi_calc o ON b.bucket = o.bucket
        LEFT JOIN large_levels l ON b.bucket = l.bucket
    """)

    row_count = conn.execute("""
        SELECT COUNT(*) FROM l2_snapshots_1sec_raw
        WHERE instrument = ? AND bucket >= ?::DATE
    """, [instrument, date_fmt]).fetchone()[0]

    print(f"  Created {row_count:,} L2 snapshots")

    # Verify
    sample = conn.execute("""
        SELECT bucket, bid_price_0, bid_size_0, ask_price_0, ask_size_0,
               spread, spread_bps, weighted_mid, book_imbalance_0_5, ofi
        FROM l2_snapshots_1sec_raw
        WHERE instrument = ? AND bucket >= ?::DATE
        ORDER BY bucket LIMIT 3
    """, [instrument, date_fmt]).fetchall()
    print(f"  Sample: {sample}")

    conn.close()
    print(f"[build_l2_1sec] Done! -> {row_count:,} rows in l2_snapshots_1sec_raw")


if __name__ == "__main__":
    args = parse_args()
    build_l2_1sec(args.date, args.instrument, args.db, args.l2_dir)
