"""
Build trade-tape tables from the L1 side-2 / side-5 Parquet extracts (v2-native)
===============================================================================

Reads the two extra Parquet files written by csv_to_parquet.py and loads them
into replaydata.duckdb as:

    trades_raw   (ts_ns, side, price, size, nanos)      <- side 2, real prints
    cumvol_raw   (ts_ns, cum_volume, nanos)              <- side 5, running total

Both are additive: no existing table is read or modified, so the bars path is
untouched. The bare names are NULL-safe VIEWs over the *_raw tables, matching
the rest of the replay schema.

Port of v1 ``TradingTools/etl/build_trades.py``. v2 changes:
  * default trade/cumvol dirs are ``<PARQUET_ROOT>/replay/l1_trades`` and
    ``.../l1_cumvol`` (derived from config, no E:/ literal);
  * ``--db`` defaults to ``_paths.REPLAY_DB``.

Usage:
  python etl/build_trades.py --date 20261130
  python etl/build_trades.py --date 20261130 --instrument NQ
"""

import sys
import argparse
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))          # v2/etl
from config import REPLAY_DB, PARQUET_ROOT, DEFAULT_INSTRUMENT

DEFAULT_TRADE_DIR = PARQUET_ROOT / "replay" / "l1_trades"
DEFAULT_CUMVOL_DIR = PARQUET_ROOT / "replay" / "l1_cumvol"


def parse_args():
    parser = argparse.ArgumentParser(description="Build trade-tape tables")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--db", default=str(REPLAY_DB), help="Path to replaydata.duckdb")
    parser.add_argument("--trades-dir", default=str(DEFAULT_TRADE_DIR))
    parser.add_argument("--cumvol-dir", default=str(DEFAULT_CUMVOL_DIR))
    return parser.parse_args()


def build(date: str, instrument: str, db_path: str, trades_dir: str, cumvol_dir: str) -> int:
    trades = Path(trades_dir) / f"{date}.parquet"
    cumvol = Path(cumvol_dir) / f"{date}.parquet"
    if not trades.exists() and not cumvol.exists():
        print(f"ERROR: neither {trades} nor {cumvol} exists")
        print("Run csv_to_parquet.py first for this date")
        return 1

    date_fmt = f"{date[:4]}-{date[4:6]}-{date[6:8]}" if len(date) == 8 and date.isdigit() else date
    con = duckdb.connect(db_path)

    if trades.exists():
        con.execute("""
            CREATE TABLE IF NOT EXISTS trades_raw (
                instrument VARCHAR,
                session_date DATE,
                ts_ns      BIGINT,
                side       TINYINT,
                price      DOUBLE,
                size       BIGINT,
                nanos      INTEGER
            )
        """)
        con.execute(f"DELETE FROM trades_raw WHERE session_date = DATE '{date_fmt}'")
        con.execute(f"""
            INSERT INTO trades_raw
            SELECT '{instrument}', DATE '{date_fmt}', ts_ns, side, price, size, nanos
            FROM read_parquet('{trades}')
        """)
        n = con.execute(f"SELECT COUNT(*) FROM trades_raw WHERE session_date = DATE '{date_fmt}'").fetchone()[0]
        print(f"  trades_raw: {n:,} rows for {date_fmt}")
    else:
        n = 0
        print("  trades_raw: no side-2 parquet, skipped")

    if cumvol.exists():
        con.execute("""
            CREATE TABLE IF NOT EXISTS cumvol_raw (
                instrument  VARCHAR,
                session_date DATE,
                ts_ns       BIGINT,
                cum_volume  BIGINT,
                nanos       INTEGER
            )
        """)
        con.execute(f"DELETE FROM cumvol_raw WHERE session_date = DATE '{date_fmt}'")
        con.execute(f"""
            INSERT INTO cumvol_raw
            SELECT '{instrument}', DATE '{date_fmt}', ts_ns, cum_volume, nanos
            FROM read_parquet('{cumvol}')
        """)
        c = con.execute(f"SELECT COUNT(*) FROM cumvol_raw WHERE session_date = DATE '{date_fmt}'").fetchone()[0]
        print(f"  cumvol_raw: {c:,} rows for {date_fmt}")
    else:
        c = 0
        print("  cumvol_raw: no side-5 parquet, skipped")

    # NULL-safe bare-name views over the *_raw base tables, same contract as the
    # bar tables (bare name = view, *_raw = base).
    for tbl in ("trades_raw", "cumvol_raw"):
        exists = con.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema='main' AND table_name=?", [tbl]
        ).fetchone()
        if not exists:
            continue
        bare = tbl[: -len("_raw")]
        con.execute(f"DROP VIEW IF EXISTS {bare}")
        con.execute(f"CREATE VIEW {bare} AS SELECT * FROM {tbl}")
        print(f"  view {bare} -> {tbl}")

    con.close()
    print("Done!")
    return 0


if __name__ == "__main__":
    args = parse_args()
    sys.exit(build(args.date, args.instrument, args.db, args.trades_dir, args.cumvol_dir))
