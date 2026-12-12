"""
Configuration for TradingTools ETL Pipeline
============================================
Centralized paths, constants, and schema definitions.

P1.2: every path is now derived from ``_paths.py`` (the single reader for the
v2 tree). No absolute literals live in this file — see ``_paths.py`` for the
only two allowed of them.

Final DBs:  <REPO_ROOT>/data/duckdb/replaydata.duckdb
            <REPO_ROOT>/data/duckdb/historicaldata.duckdb
Structure:  <REPO_ROOT>/data/parquet/{replay,historical}/...
where REPO_ROOT = E:/1TradingApp/TradingTools v2.
"""

from pathlib import Path

# ── P1.2 path sweep ──────────────────────────────────────────────────────────
# This module now derives every path from _paths.py, the single reader for the
# v2 tree. The two absolute literals below are the ONLY ones allowed outside
# _paths.py and they live inside _paths.py itself.
#
# WHY: this file used to do `Path(__file__).parent.parent.parent` and then
# append "TradingTools" — counting hops from `TradingTools v2/etl/` lands on
# `1TradingApp`, so TRADINGTOOLS_DATA silently resolved to the *v1* tree and
# DATA_ROOT resolved to the 12,288-byte FORBIDDEN decoy (E:/1TradingApp/data).
# Neither raised: a wrong path returns an empty glob / opens nothing.
_HERE = Path(__file__).resolve()
import sys as _sys                                    # noqa: E402
_sys.path.insert(0, str(_HERE.parents[1]))            # v2 root -> import _paths
try:
    from _paths import REPO_ROOT, DATA_ROOT as V2_DATA_ROOT, DUCKDB_ROOT  # noqa: E402
except ImportError:                                   # pragma: no cover
    REPO_ROOT = _HERE.parents[1]
    V2_DATA_ROOT = REPO_ROOT / "data"
    DUCKDB_ROOT = V2_DATA_ROOT / "duckdb"

# Project root = the v2 tree itself (NOT 1TradingApp).
PROJECT_ROOT = REPO_ROOT

# All pipeline intermediates live INSIDE v2 (owner ruling 2026-12-08).
DATA_ROOT = V2_DATA_ROOT                       # TradingTools v2/data
RAW_ROOT = DATA_ROOT / "raw"
PROCESSING_DIR = DATA_ROOT / "parquet" / "features"   # TradingTools v2/data/parquet/features

# Final DBs: v2 owns the copies under data/duckdb/.
TRADINGTOOLS_DATA = DUCKDB_ROOT
FINAL_DATA_DIR = TRADINGTOOLS_DATA
REPLAY_DB = FINAL_DATA_DIR / "replaydata.duckdb"
HISTORICAL_DB = FINAL_DATA_DIR / "historicaldata.duckdb"

# Raw parquet inputs, mirrored as structure inside v2 (parquet/replay, parquet/historical).
PARQUET_ROOT = DATA_ROOT / "parquet"
RAW_REPLAY_L1 = PARQUET_ROOT / "replay" / "l1"
RAW_REPLAY_L2 = PARQUET_ROOT / "replay" / "l2"
RAW_HISTORICAL_TICK_BID = PARQUET_ROOT / "historical" / "tick" / "bid"
RAW_HISTORICAL_TICK_ASK = PARQUET_ROOT / "historical" / "tick" / "ask"
RAW_HISTORICAL_TICK_LAST = PARQUET_ROOT / "historical" / "tick" / "last"
RAW_HISTORICAL_BARS_1MIN = PARQUET_ROOT / "historical" / "bars" / "1min"
RAW_HISTORICAL_BARS_15SEC = PARQUET_ROOT / "historical" / "bars" / "15sec"
RAW_HISTORICAL_BARS_5SEC = PARQUET_ROOT / "historical" / "bars" / "5sec"

# Legacy DB paths (for migration/reference)
PERF_DB = TRADINGTOOLS_DATA / "perf.db"
MARKET_DATA_DB = DUCKDB_ROOT / "market_data.db"

# NinjaTrader data source — outside the repo, so APP_ROOT is the only sane anchor.
# Derived from _paths.APP_ROOT rather than spelled out again.
try:
    from _paths import APP_ROOT as _APP_ROOT          # noqa: E402
except ImportError:                                   # pragma: no cover
    _APP_ROOT = REPO_ROOT.parent
NINJA_REPLAY_DIR = _APP_ROOT / "NinjaTrader Data" / "NQ Replay data"
NINJA_HISTORICAL_DIR = _APP_ROOT / "NinjaTrader Data" / "NQ 07-29"

# Processing constants
DEFAULT_COMPRESSION = "ZSTD"
DEFAULT_INSTRUMENT = "NQ"
SESSION_TZ = "America/New_York"

# Large trade threshold (contracts)
LARGE_TRADE_SIZE = 50

# Book depth levels to track
BOOK_DEPTH_LEVELS = 10
TOP_DEPTH_LEVELS = 5

# Timeframe configurations
TIMEFRAMES = {
    "1sec": 1,
    "5sec": 5,
    "15sec": 15,
    "1min": 60,
}

# ============================================================
# Unified Bar Schema (shared by replaydata.duckdb + historicaldata.duckdb)
# ============================================================
# Both DBs use IDENTICAL column definitions for all bar tables.
# Replay DB: extension columns populated with real data.
# Historical DB: extension columns set to NULL (columns exist for query compatibility).

BARS_BASE_COLUMNS = [
    ("instrument", "TEXT"),
    ("bucket", "TIMESTAMP"),
    ("open", "REAL"),
    ("high", "REAL"),
    ("low", "REAL"),
    ("close", "REAL"),
    ("volume", "INTEGER"),
]

BARS_REPLAY_EXTENSIONS = [
    ("vwap", "REAL"),
    ("buy_volume", "INTEGER"),
    ("sell_volume", "INTEGER"),
    ("delta", "INTEGER"),
    ("cvd", "BIGINT"),
    ("trade_count", "INTEGER"),
    ("large_trade_count", "INTEGER"),
    ("large_trade_volume", "INTEGER"),
    ("max_trade_size", "INTEGER"),
    ("bid_price_0", "REAL"),
    ("ask_price_0", "REAL"),
    ("spread", "REAL"),
    ("spread_bps", "REAL"),
    ("weighted_mid", "REAL"),
    ("bid_depth_0_5", "INTEGER"),
    ("ask_depth_0_5", "INTEGER"),
    ("book_imbalance_0_5", "REAL"),
    ("liquidity_score_0_10", "INTEGER"),
    ("vwap_dev_bps", "REAL"),
]

# Full column list for CREATE TABLE statements (base + extensions)
BARS_ALL_COLUMNS = BARS_BASE_COLUMNS + BARS_REPLAY_EXTENSIONS


def get_bars_create_sql(table_name: str = "bars_1sec") -> str:
    """Generate CREATE TABLE SQL for a bars table with unified schema.

    Both replay and historical DBs use this same schema.
    Historical data inserts NULL for all replay extension columns.
    """
    cols = ", ".join(f"    {name} {dtype}" for name, dtype in BARS_ALL_COLUMNS)
    return f"""CREATE TABLE IF NOT EXISTS {table_name} (
{cols},
    PRIMARY KEY (instrument, bucket)
)"""


def get_bars_insert_sql(table_name: str = "bars_1sec", full: bool = True) -> str:
    """Generate INSERT INTO ... SELECT for building bars.

    Args:
        table_name: Target table name.
        full: If True, include replay extension columns (for replay DB).
              If False, insert NULL for all extension columns (for historical DB).
    """
    base_cols = ", ".join(name for name, _ in BARS_BASE_COLUMNS)
    if full:
        ext_cols = ", ".join(name for name, _ in BARS_REPLAY_EXTENSIONS)
        all_cols = ", ".join(name for name, _ in BARS_ALL_COLUMNS)
        return f"INSERT INTO {table_name} ({all_cols})"
    else:
        nulls = ", ".join(["NULL"] * len(BARS_REPLAY_EXTENSIONS))
        return f"INSERT INTO {table_name} ({base_cols}, {nulls})"


def bucket_1sec_expr(ts_col: str = "ts_ns") -> str:
    """UTC-safe 1-second bucket expression for a parquet epoch-nanosecond column.

    Explicit UTC epoch arithmetic via make_timestamp (no to_timestamp/pytz, which is
    timezone-laden and fails without pytz under SET TIMEZONE). ts_ns//1000 = epoch
    microseconds, interpreted as UTC. Fixes the 5-hour L1 bucket shift on stale builds.
    """
    return f"date_trunc('second', make_timestamp({ts_col} // 1000))"


def rollup_bucket_expr(seconds: int) -> str:
    """UTC-safe N-second rollup bucket expression over an already-UTC bucket column.

    pytz-free; uses make_timestamp instead of to_timestamp so it works without pytz.
    Floor-division of epoch seconds reproduces the same window grid as FLOOR().
    """
    return f"make_timestamp(CAST(EXTRACT(EPOCH FROM bucket) AS BIGINT) // {seconds} * {seconds} * 1000000)"


def get_db_paths():
    """Return dict of all DB paths for easy importing."""
    return {
        "replay": REPLAY_DB,
        "historical": HISTORICAL_DB,
        "perf": PERF_DB,
        "market_data_legacy": MARKET_DATA_DB,
    }


def get_raw_paths():
    """Return dict of all raw data paths."""
    return {
        "replay_l1": RAW_REPLAY_L1,
        "replay_l2": RAW_REPLAY_L2,
        "historical_tick_bid": RAW_HISTORICAL_TICK_BID,
        "historical_tick_ask": RAW_HISTORICAL_TICK_ASK,
        "historical_tick_last": RAW_HISTORICAL_TICK_LAST,
        "historical_bars_1min": RAW_HISTORICAL_BARS_1MIN,
        "historical_bars_15sec": RAW_HISTORICAL_BARS_15SEC,
        "historical_bars_5sec": RAW_HISTORICAL_BARS_5SEC,
    }


def ensure_directories():
    """Create all required directories."""
    dirs = [
        RAW_REPLAY_L1, RAW_REPLAY_L2,
        RAW_HISTORICAL_TICK_BID, RAW_HISTORICAL_TICK_ASK, RAW_HISTORICAL_TICK_LAST,
        RAW_HISTORICAL_BARS_1MIN, RAW_HISTORICAL_BARS_15SEC, RAW_HISTORICAL_BARS_5SEC,
        FINAL_DATA_DIR
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    ensure_directories()
    print("Directories configured:")
    print(f"  Replay DB (final): {REPLAY_DB}")
    print(f"  Historical DB (final): {HISTORICAL_DB}")
    print(f"  Perf DB: {PERF_DB}")
    print(f"  Raw L1: {RAW_REPLAY_L1}")
    print(f"  Raw L2: {RAW_REPLAY_L2}")
    print(f"\n  Bars schema: {len(BARS_ALL_COLUMNS)} columns ({len(BARS_BASE_COLUMNS)} base + {len(BARS_REPLAY_EXTENSIONS)} extensions)")
    print(f"  CREATE TABLE example:\n{get_bars_create_sql()}")
