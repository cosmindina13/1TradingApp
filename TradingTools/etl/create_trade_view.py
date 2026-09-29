"""
Create Trade Integration View
==============================
Imports NinjaTrader Grid CSV trade records into perf.db as a `trades` table,
then creates a `my_trades_with_microstructure` VIEW in replaydata.duckdb
that joins trades with 1-second bar data.

The Grid CSV format (NinjaTrader Grid YYYY-MM-DD HH-MM AM.csv):
  Trade number, Instrument, Account, Strategy, Market pos., Qty, Entry price,
  Exit price, Entry time, Exit time, Entry name, Exit name, Profit,
  Cum. net profit, Commission, ..., MAE, MFE, ETD, Bars

Usage:
  python create_trade_view.py
  python create_trade_view.py --grid "E:/1TradingApp/NinjaTrader Data/NQ Replay data/NinjaTrader Grid 2026-07-29 01-37 AM.csv"
"""

import sys
import argparse
import sqlite3
from pathlib import Path
from datetime import datetime

import duckdb

sys.path.insert(0, str(Path(__file__).parent))
from config import PERF_DB, REPLAY_DB, NINJA_REPLAY_DIR, DEFAULT_INSTRUMENT


def parse_args():
    parser = argparse.ArgumentParser(description="Create trade integration view")
    parser.add_argument("--grid", default=None, help="Path to NinjaTrader Grid CSV (auto-detected if not provided)")
    parser.add_argument("--perf-db", default=str(PERF_DB), help="Path to perf.db")
    parser.add_argument("--replay-db", default=str(REPLAY_DB), help="Path to replaydata.duckdb")
    return parser.parse_args()


def find_grid_csv(source_dir: str, instrument: str = DEFAULT_INSTRUMENT):
    """Find the most recent NinjaTrader Grid CSV in the replay data directory."""
    source = Path(source_dir)
    grids = sorted(source.glob(f"NinjaTrader Grid *.csv"))
    if not grids:
        return None
    return grids[-1]  # Most recent


def import_trades_to_perf(grid_csv: str, perf_db: str):
    """Import NinjaTrader Grid CSV into perf.db as a `trades` table."""

    print(f"[create_trade_view] Importing trades from: {grid_csv}")
    print(f"  Target: {perf_db} (table: trades)")

    conn = duckdb.connect()

    # Read the Grid CSV and create trades table in perf.db
    # DuckDB can write directly to SQLite via ATTACH
    conn.execute(f"ATTACH '{perf_db}' AS perf_db (TYPE sqlite)")

    # Drop existing trades table (idempotent)
    conn.execute("DROP TABLE IF EXISTS perf_db.trades")

    # Create trades table with clean column names
    conn.execute("""
        CREATE TABLE perf_db.trades (
            trade_number INTEGER,
            instrument TEXT,
            account TEXT,
            strategy TEXT,
            position TEXT,
            qty INTEGER,
            entry_price REAL,
            exit_price REAL,
            entry_time TIMESTAMP,
            exit_time TIMESTAMP,
            entry_signal TEXT,
            exit_signal TEXT,
            profit REAL,
            cum_net_profit REAL,
            commission REAL,
            mae REAL,
            mfe REAL,
            etd REAL,
            bars INTEGER
        )
    """)

    # Import from CSV with column mapping
    # The CSV has headers like: "Trade number", "Instrument", "Market pos.", etc.
    conn.execute(f"""
        INSERT INTO perf_db.trades
        SELECT
            CAST("Trade number" AS INTEGER) AS trade_number,
            Instrument AS instrument,
            Account AS account,
            Strategy AS strategy,
            "Market pos." AS position,
            CAST(Qty AS INTEGER) AS qty,
            CAST("Entry price" AS REAL) AS entry_price,
            CAST("Exit price" AS REAL) AS exit_price,
            CAST("Entry time" AS TIMESTAMP) AS entry_time,
            CAST("Exit time" AS TIMESTAMP) AS exit_time,
            "Entry name" AS entry_signal,
            "Exit name" AS exit_signal,
            CAST(REPLACE(REPLACE(REPLACE(Profit, '$', ''), '(', '-'), ')', '') AS REAL) AS profit,
            CAST(REPLACE(REPLACE(REPLACE("Cum. net profit", '$', ''), '(', '-'), ')', '') AS REAL) AS cum_net_profit,
            CAST(REPLACE(REPLACE(REPLACE(Commission, '$', ''), '(', '-'), ')', '') AS REAL) AS commission,
            CAST(REPLACE(REPLACE(REPLACE(MAE, '$', ''), '(', '-'), ')', '') AS REAL) AS mae,
            CAST(REPLACE(REPLACE(REPLACE(MFE, '$', ''), '(', '-'), ')', '') AS REAL) AS mfe,
            CAST(REPLACE(REPLACE(REPLACE(ETD, '$', ''), '(', '-'), ')', '') AS REAL) AS etd,
            CAST(Bars AS INTEGER) AS bars
        FROM read_csv_auto('{grid_csv}', header=true, delim=',')
    """)

    count = conn.execute("SELECT COUNT(*) FROM perf_db.trades").fetchone()[0]
    print(f"  Imported {count:,} trades")

    # Show sample
    sample = conn.execute("SELECT trade_number, instrument, position, entry_price, exit_price, entry_time, profit FROM perf_db.trades LIMIT 3").fetchall()
    print(f"  Sample: {sample}")

    conn.close()
    print(f"  Done importing trades to {perf_db}")


def create_trade_view(replay_db: str, perf_db: str):
    """Create my_trades_with_microstructure VIEW in replaydata.duckdb."""

    print(f"[create_trade_view] Creating VIEW in: {replay_db}")
    print(f"  Joins with: {perf_db} (trades table)")

    conn = duckdb.connect(replay_db)

    # Drop existing view (idempotent)
    conn.execute("DROP VIEW IF EXISTS my_trades_with_microstructure")

    # Create the view - attaches perf.db as SQLite and joins with bars_1sec
    perf_path = Path(perf_db).as_posix()
    conn.execute(f"""
        CREATE VIEW my_trades_with_microstructure AS
        SELECT
            t.trade_number,
            t.instrument,
            t.position,
            t.qty,
            t.entry_price,
            t.exit_price,
            t.entry_time,
            t.exit_time,
            t.entry_signal,
            t.exit_signal,
            t.profit,
            t.mae,
            t.mfe,
            t.etd,
            t.bars,
            r.vwap,
            r.delta,
            r.book_imbalance_0_5,
            r.spread,
            r.vwap_dev_bps,
            t.entry_price - r.vwap AS slippage_ticks,
            t.profit - (r.vwap_dev_bps / 10000.0 * t.entry_price) AS adjusted_profit
        FROM sqlite_scan('{perf_path}', 'trades') t
        LEFT JOIN bars_1sec r
            ON DATE_TRUNC('second', CAST(t.entry_time AS TIMESTAMP)) = r.bucket
            AND SPLIT_PART(t.instrument, ' ', 1) = r.instrument
    """)

    # Verify
    count = conn.execute("SELECT COUNT(*) FROM my_trades_with_microstructure").fetchone()[0]
    print(f"  View created with {count:,} rows")

    sample = conn.execute("""
        SELECT trade_number, instrument, position, entry_price, exit_price,
               profit, vwap, delta, slippage_ticks
        FROM my_trades_with_microstructure
        ORDER BY trade_number LIMIT 3
    """).fetchall()
    print(f"  Sample: {sample}")

    conn.close()
    print(f"  Done creating view")


if __name__ == "__main__":
    args = parse_args()

    # Find Grid CSV if not provided
    grid_csv = args.grid
    if not grid_csv:
        grid_csv = find_grid_csv(str(NINJA_REPLAY_DIR))
        if not grid_csv:
            print("ERROR: No NinjaTrader Grid CSV found in", NINJA_REPLAY_DIR)
            print("  Place a 'NinjaTrader Grid YYYY-MM-DD HH-MM AM/PM.csv' file there")
            sys.exit(1)

    # Step 1: Import trades to perf.db
    import_trades_to_perf(grid_csv, args.perf_db)

    # Step 2: Create view in replaydata.duckdb
    create_trade_view(args.replay_db, args.perf_db)

    print("\nDone! The my_trades_with_microstructure view is ready.")
    print("  Query with: SELECT * FROM my_trades_with_microstructure")
    print("  In: replaydata.duckdb")
