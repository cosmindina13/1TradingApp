"""
Multi-Timeframe Rollup from 1-Second Bars — v2-native
=====================================================

Rolls up bars_1sec → bars_5sec, bars_15sec, bars_1min (the *_raw base tables;
the bare names are the NULL-safe VIEWs over them). Works for BOTH
replaydata.duckdb and historicaldata.duckdb.

Rollup logic:
- OHLC: FIRST(open), MAX(high), MIN(low), LAST(close)
- Volume: SUM(volume)
- VWAP: volume-weighted (SUM(vwap*volume) / SUM(volume))
- Delta: SUM(delta) — NULL for historical, sum of NULLs is NULL
- CVD: LAST(cvd) — carried forward
- All other extensions: SUM (NULLs propagate naturally)

Port of v1 ``TradingTools/etl/rollup_l1_mtf.py``. v2 changes:
  * paths from ``_paths.py`` / ``etl.config`` (v2 only);
  * default ``--db`` is ``_paths.REPLAY_DB``.

Usage:
  python etl/rollup_l1_mtf.py --date 20261130
  python etl/rollup_l1_mtf.py --date 20261130 --db <DB> --source historical
"""

import sys
import argparse
import datetime
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))          # v2/etl
from config import REPLAY_DB, HISTORICAL_DB, DEFAULT_INSTRUMENT, get_bars_create_sql, rollup_bucket_expr


def parse_args():
    parser = argparse.ArgumentParser(description="Rollup 1-sec bars to 5sec/15sec/1min")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--db", default=str(REPLAY_DB), help="Path to duckdb file")
    parser.add_argument("--source", default="replay", choices=["replay", "historical"], help="Data source type")
    return parser.parse_args()


def rollup_l1_mtf(date: str, instrument: str, db_path: str, source: str = "replay"):
    """Rollup 1-second bars to 5sec, 15sec, 1min timeframes."""

    # Convert YYYYMMDD -> YYYY-MM-DD
    if len(date) == 8 and date.isdigit():
        date_fmt = f"{date[:4]}-{date[4:6]}-{date[6:8]}"
    else:
        date_fmt = date
    next_date = (datetime.date.fromisoformat(date_fmt) + datetime.timedelta(days=1)).isoformat()

    print(f"[rollup_l1_mtf] Rolling up 1sec -> 5sec/15sec/1min for {instrument} on {date}")
    print(f"  Source: {source}")
    print(f"  DB: {db_path}")

    conn = duckdb.connect(db_path)
    conn.execute("SET TIMEZONE = 'UTC'")

    # Ensure target tables exist with unified schema
    for tf in ["bars_5sec_raw", "bars_15sec_raw", "bars_1min_raw"]:
        conn.execute(get_bars_create_sql(tf))

    # Delete existing rows for this instrument/date (idempotent)
    for tf in ["bars_5sec_raw", "bars_15sec_raw", "bars_1min_raw"]:
        conn.execute(f"""
            DELETE FROM {tf}
            WHERE instrument = ? AND bucket >= ?::DATE AND bucket < ?::DATE
        """, [instrument, date_fmt, next_date])

    timeframes = [
        ("bars_5sec_raw", 5),
        ("bars_15sec_raw", 15),
        ("bars_1min_raw", 60),
    ]

    for table_name, seconds in timeframes:
        print(f"  Building {table_name} ({seconds}s bars)...")

        # Use date_trunc with interval to bucket into N-second windows
        conn.execute(f"""
            INSERT INTO {table_name}
            SELECT
                instrument,
                {rollup_bucket_expr(seconds)} AS bucket,

                -- BASE COLUMNS
                FIRST(open) AS open,
                MAX(high) AS high,
                MIN(low) AS low,
                LAST(close) AS close,
                SUM(volume) AS volume,

                -- VWAP (volume-weighted across the rollup window)
                SUM(COALESCE(vwap, 0) * volume) / SUM(volume) AS vwap,

                -- Buy/Sell Volume & Delta (NULLs propagate for historical)
                SUM(buy_volume) AS buy_volume,
                SUM(sell_volume) AS sell_volume,
                SUM(delta) AS delta,

                -- CVD (carried forward - LAST value in window)
                LAST(cvd) AS cvd,

                -- Trade stats
                SUM(trade_count) AS trade_count,
                SUM(large_trade_count) AS large_trade_count,
                SUM(large_trade_volume) AS large_trade_volume,
                MAX(max_trade_size) AS max_trade_size,

                -- Top-of-book (LAST value in window, NULL for historical)
                LAST(bid_price_0) AS bid_price_0,
                LAST(ask_price_0) AS ask_price_0,
                LAST(spread) AS spread,
                LAST(spread_bps) AS spread_bps,
                LAST(weighted_mid) AS weighted_mid,

                -- Book depth (LAST value in window, NULL for historical)
                LAST(bid_depth_0_5) AS bid_depth_0_5,
                LAST(ask_depth_0_5) AS ask_depth_0_5,
                LAST(book_imbalance_0_5) AS book_imbalance_0_5,
                LAST(liquidity_score_0_10) AS liquidity_score_0_10,

                -- VWAP deviation (computed from rolled-up values)
                (LAST(close) - (SUM(COALESCE(vwap, 0) * volume) / SUM(volume))) / (SUM(COALESCE(vwap, 0) * volume) / SUM(volume)) * 10000.0 AS vwap_dev_bps

            FROM bars_1sec_raw
            WHERE instrument = ? AND bucket >= ?::DATE AND bucket < ?::DATE
            GROUP BY instrument,
                            {rollup_bucket_expr(seconds)}
            ORDER BY bucket
        """, [instrument, date_fmt, next_date])

        row_count = conn.execute(f"""
            SELECT COUNT(*) FROM {table_name}
            WHERE instrument = ? AND bucket >= ?::DATE AND bucket < ?::DATE
        """, [instrument, date_fmt, next_date]).fetchone()[0]

        print(f"    Created {row_count:,} {table_name} rows")

    # Verify
    sample = conn.execute("""
        SELECT bucket, open, high, low, close, volume, vwap, delta, cvd
        FROM bars_1min
        WHERE instrument = ? AND bucket >= ?::DATE AND bucket < ?::DATE
        ORDER BY bucket LIMIT 3
    """, [instrument, date_fmt, next_date]).fetchall()
    print(f"  Sample (bars_1min): {sample}")

    conn.close()
    print("[rollup_l1_mtf] Done! -> 5sec, 15sec, 1min bars created")


if __name__ == "__main__":
    args = parse_args()
    rollup_l1_mtf(args.date, args.instrument, args.db, args.source)
