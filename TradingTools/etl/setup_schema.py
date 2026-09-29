"""
Setup Database Schema
=====================
Creates replaydata.duckdb and historicaldata.duckdb with all required tables.
Run this once before running any ETL scripts.

Usage:
  python setup_schema.py
"""

import sys
import duckdb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import REPLAY_DB, HISTORICAL_DB, get_bars_create_sql


def create_replay_schema(conn):
    """Create all tables in replaydata.duckdb."""

    tables = {
        "bars_1sec": """
            CREATE TABLE IF NOT EXISTS bars_1sec (
                instrument TEXT,
                bucket TIMESTAMP_NS,
                open REAL, high REAL, low REAL, close REAL, volume INTEGER,
                vwap REAL, buy_volume INTEGER, sell_volume INTEGER, delta INTEGER,
                cvd BIGINT, trade_count INTEGER, large_trade_count INTEGER,
                large_trade_volume INTEGER, max_trade_size INTEGER,
                bid_price_0 REAL, ask_price_0 REAL, spread REAL, spread_bps REAL,
                weighted_mid REAL, bid_depth_0_5 INTEGER, ask_depth_0_5 INTEGER,
                book_imbalance_0_5 REAL, liquidity_score_0_10 INTEGER, vwap_dev_bps REAL,
                PRIMARY KEY (instrument, bucket)
            )
        """,
        "bars_5sec": """
            CREATE TABLE IF NOT EXISTS bars_5sec (
                instrument TEXT,
                bucket TIMESTAMP_NS,
                open REAL, high REAL, low REAL, close REAL, volume INTEGER,
                vwap REAL, buy_volume INTEGER, sell_volume INTEGER, delta INTEGER,
                cvd BIGINT, trade_count INTEGER, large_trade_count INTEGER,
                large_trade_volume INTEGER, max_trade_size INTEGER,
                bid_price_0 REAL, ask_price_0 REAL, spread REAL, spread_bps REAL,
                weighted_mid REAL, bid_depth_0_5 INTEGER, ask_depth_0_5 INTEGER,
                book_imbalance_0_5 REAL, liquidity_score_0_10 INTEGER, vwap_dev_bps REAL,
                PRIMARY KEY (instrument, bucket)
            )
        """,
        "bars_15sec": """
            CREATE TABLE IF NOT EXISTS bars_15sec (
                instrument TEXT,
                bucket TIMESTAMP_NS,
                open REAL, high REAL, low REAL, close REAL, volume INTEGER,
                vwap REAL, buy_volume INTEGER, sell_volume INTEGER, delta INTEGER,
                cvd BIGINT, trade_count INTEGER, large_trade_count INTEGER,
                large_trade_volume INTEGER, max_trade_size INTEGER,
                bid_price_0 REAL, ask_price_0 REAL, spread REAL, spread_bps REAL,
                weighted_mid REAL, bid_depth_0_5 INTEGER, ask_depth_0_5 INTEGER,
                book_imbalance_0_5 REAL, liquidity_score_0_10 INTEGER, vwap_dev_bps REAL,
                PRIMARY KEY (instrument, bucket)
            )
        """,
        "bars_1min": """
            CREATE TABLE IF NOT EXISTS bars_1min (
                instrument TEXT,
                bucket TIMESTAMP_NS,
                open REAL, high REAL, low REAL, close REAL, volume INTEGER,
                vwap REAL, buy_volume INTEGER, sell_volume INTEGER, delta INTEGER,
                cvd BIGINT, trade_count INTEGER, large_trade_count INTEGER,
                large_trade_volume INTEGER, max_trade_size INTEGER,
                bid_price_0 REAL, ask_price_0 REAL, spread REAL, spread_bps REAL,
                weighted_mid REAL, bid_depth_0_5 INTEGER, ask_depth_0_5 INTEGER,
                book_imbalance_0_5 REAL, liquidity_score_0_10 INTEGER, vwap_dev_bps REAL,
                PRIMARY KEY (instrument, bucket)
            )
        """,
        "l2_snapshots_1sec": """
            CREATE TABLE IF NOT EXISTS l2_snapshots_1sec (
                instrument TEXT,
                bucket TIMESTAMP_NS,
                bid_price_0 REAL, bid_size_0 INTEGER,
                ask_price_0 REAL, ask_size_0 INTEGER,
                spread REAL, spread_bps REAL, weighted_mid REAL,
                bid_depth_0_5 INTEGER, ask_depth_0_5 INTEGER, total_depth_0_5 INTEGER,
                book_imbalance_0_5 REAL,
                bid_depth_0_10 INTEGER, ask_depth_0_10 INTEGER, liquidity_score_0_10 INTEGER,
                spread_min REAL, spread_avg REAL, spread_max REAL,
                bid_depth_change INTEGER, ask_depth_change INTEGER, ofi INTEGER,
                large_bid_level_flag BOOLEAN, large_ask_level_flag BOOLEAN,
                large_level_price REAL, large_level_side TEXT, large_level_size INTEGER,
                PRIMARY KEY (instrument, bucket)
            )
        """,
        "volume_profile_1min": """
            CREATE TABLE IF NOT EXISTS volume_profile_1min (
                instrument TEXT,
                bucket TIMESTAMP_NS,
                poc REAL, vah REAL, val REAL,
                total_volume INTEGER, total_buy_volume INTEGER, total_sell_volume INTEGER,
                delta INTEGER, profile_json TEXT,
                PRIMARY KEY (instrument, bucket)
            )
        """,
        "session_metadata": """
            CREATE TABLE IF NOT EXISTS session_metadata (
                session_date DATE PRIMARY KEY,
                instrument TEXT,
                session_start TIMESTAMP_NS,
                session_end TIMESTAMP_NS,
                total_seconds INTEGER,
                active_seconds INTEGER,
                total_trades INTEGER,
                total_volume INTEGER
            )
        """,
    }

    for name, ddl in tables.items():
        conn.execute(ddl)
        print(f"  Created table: {name}")


def create_historical_schema(conn):
    """Create unified-schema tables in historicaldata.duckdb (same 26 columns as replay DB)."""

    for tf in ["1sec", "5sec", "15sec", "1min"]:
        conn.execute(get_bars_create_sql(f"bars_{tf}"))
        print(f"  Created table: bars_{tf}")


def main():
    print("Setting up replaydata.duckdb schema...")
    conn = duckdb.connect(str(REPLAY_DB))
    create_replay_schema(conn)
    conn.close()
    print(f"  Done: {REPLAY_DB}")

    print("\nSetting up historicaldata.duckdb schema...")
    conn = duckdb.connect(str(HISTORICAL_DB))
    create_historical_schema(conn)
    conn.close()
    print(f"  Done: {HISTORICAL_DB}")


if __name__ == "__main__":
    main()
