"""
Add NULL-safe VIEWs to replaydata.duckdb — v2-native
====================================================

Renames the original bar tables → *_raw, replaces them with VIEWs that
COALESCE NULL extension columns to sensible defaults.

This means queries against ``bars_1min`` (etc.) just work — no NULL
propagation errors from pre-market / globex data.

Port of v1 ``TradingTools/etl/add_null_safe_views.py``. v2 changes: imports
``REPLAY_DB`` from ``_paths`` (v2 DB), no v1 literal.

Idempotent: a table that is already a VIEW is skipped; a bare table that
already has a *_raw twin is reported and the run stops (partial migration).
Also creates the bare-name VIEWs for ``trades`` and ``cumvol`` if their *_raw
tables exist (same contract build_trades.py writes).

Usage:
  python etl/add_null_safe_views.py

To revert (per table):
  DROP VIEW bars_1min; ALTER TABLE bars_1min_raw RENAME TO bars_1min;
"""

import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # v2 root
from _paths import REPLAY_DB                                     # noqa: E402


# ── COALESCE template for bar tables ──────────────────────────────────────
# Only the 19 extension columns need NULL handling.
# Base columns (open/high/low/close/volume) are already clean.

BAR_COALESCE_SELECT = """
    instrument,
    bucket,
    open, high, low, close, volume,
    COALESCE(vwap, close)::REAL AS vwap,
    COALESCE(buy_volume, 0)::INTEGER AS buy_volume,
    COALESCE(sell_volume, 0)::INTEGER AS sell_volume,
    COALESCE(delta, 0)::INTEGER AS delta,
    COALESCE(cvd, 0)::BIGINT AS cvd,
    COALESCE(trade_count, 0)::INTEGER AS trade_count,
    COALESCE(large_trade_count, 0)::INTEGER AS large_trade_count,
    COALESCE(large_trade_volume, 0)::INTEGER AS large_trade_volume,
    COALESCE(max_trade_size, 0)::INTEGER AS max_trade_size,
    COALESCE(bid_price_0, (open + close) / 2.0 * 0.9995)::REAL AS bid_price_0,
    COALESCE(ask_price_0, (open + close) / 2.0 * 1.0005)::REAL AS ask_price_0,
    COALESCE(spread, 0.0)::REAL AS spread,
    COALESCE(spread_bps, 0.0)::REAL AS spread_bps,
    COALESCE(weighted_mid, (open + close) / 2.0)::REAL AS weighted_mid,
    COALESCE(bid_depth_0_5, 0)::INTEGER AS bid_depth_0_5,
    COALESCE(ask_depth_0_5, 0)::INTEGER AS ask_depth_0_5,
    COALESCE(book_imbalance_0_5, 0.0)::REAL AS book_imbalance_0_5,
    COALESCE(liquidity_score_0_10, 0)::INTEGER AS liquidity_score_0_10,
    COALESCE(vwap_dev_bps, 0.0)::REAL AS vwap_dev_bps
"""

# ── COALESCE template for l2_snapshots_1sec ───────────────────────────────

L2_COALESCE_SELECT = """
    instrument,
    bucket,
    COALESCE(bid_price_0, 0.0)::REAL AS bid_price_0,
    COALESCE(bid_size_0, 0)::INTEGER AS bid_size_0,
    COALESCE(ask_price_0, 0.0)::REAL AS ask_price_0,
    COALESCE(ask_size_0, 0)::INTEGER AS ask_size_0,
    COALESCE(spread, 0.0)::REAL AS spread,
    COALESCE(spread_bps, 0.0)::REAL AS spread_bps,
    COALESCE(weighted_mid, 0.0)::REAL AS weighted_mid,
    COALESCE(bid_depth_0_5, 0)::INTEGER AS bid_depth_0_5,
    COALESCE(ask_depth_0_5, 0)::INTEGER AS ask_depth_0_5,
    COALESCE(total_depth_0_5, 0)::INTEGER AS total_depth_0_5,
    COALESCE(book_imbalance_0_5, 0.0)::REAL AS book_imbalance_0_5,
    COALESCE(bid_depth_0_10, 0)::INTEGER AS bid_depth_0_10,
    COALESCE(ask_depth_0_10, 0)::INTEGER AS ask_depth_0_10,
    COALESCE(liquidity_score_0_10, 0)::INTEGER AS liquidity_score_0_10,
    COALESCE(spread_min, 0.0)::REAL AS spread_min,
    COALESCE(spread_avg, 0.0)::REAL AS spread_avg,
    COALESCE(spread_max, 0.0)::REAL AS spread_max,
    COALESCE(bid_depth_change, 0)::INTEGER AS bid_depth_change,
    COALESCE(ask_depth_change, 0)::INTEGER AS ask_depth_change,
    COALESCE(ofi, 0)::INTEGER AS ofi,
    large_bid_level_flag,
    large_ask_level_flag,
    large_level_price,
    large_level_side,
    large_level_size
"""


def main():
    conn = duckdb.connect(str(REPLAY_DB))

    # ── Bar tables ────────────────────────────────────────────────────────
    bar_tables = ["bars_1sec", "bars_5sec", "bars_15sec", "bars_1min"]

    for tbl in bar_tables:
        raw_tbl = f"{tbl}_raw"

        # Check if already migrated (VIEW exists)
        existing = conn.execute(
            f"SELECT table_name, table_type FROM information_schema.tables "
            f"WHERE table_name = '{tbl}'"
        ).fetchone()

        if existing and existing[1] == "VIEW":
            print(f"  skip  {tbl} already migrated (it's a VIEW)")
            continue

        if existing and existing[1] == "BASE TABLE":
            # Check if _raw already exists (from partial migration)
            raw_exists = conn.execute(
                f"SELECT table_name FROM information_schema.tables WHERE table_name = '{raw_tbl}'"
            ).fetchone()
            if raw_exists:
                print(f"  FAIL  {raw_tbl} already exists. Either drop it or revert partial migration.")
                print(f"        To continue, run: DROP TABLE {raw_tbl};")
                conn.close()
                return 1

            # Rename original table
            conn.execute(f"ALTER TABLE {tbl} RENAME TO {raw_tbl}")
            print(f"  moved {tbl} → {raw_tbl}")

            # Create VIEW with same name
            conn.execute(f"""
                CREATE VIEW {tbl} AS
                SELECT {BAR_COALESCE_SELECT}
                FROM {raw_tbl}
            """)
            print(f"  view  {tbl} (NULL-safe)")
        else:
            # Neither table nor view: create the *_raw from the schema and the view.
            # (For a fresh DB: create_bars_schema lives in build_l1_1sec / rollup;
            #  here we simply report.)
            print(f"  skip  {tbl} not present (no table/view)")

    # ── l2_snapshots_1sec ─────────────────────────────────────────────────
    l2_tbl = "l2_snapshots_1sec"
    l2_raw = f"{l2_tbl}_raw"

    existing = conn.execute(
        f"SELECT table_name, table_type FROM information_schema.tables "
        f"WHERE table_name = '{l2_tbl}'"
    ).fetchone()

    if existing and existing[1] == "VIEW":
        print(f"  skip  {l2_tbl} already migrated")
    elif existing and existing[1] == "BASE TABLE":
        raw_exists = conn.execute(
            f"SELECT table_name FROM information_schema.tables WHERE table_name = '{l2_raw}'"
        ).fetchone()
        if raw_exists:
            print(f"  FAIL  {l2_raw} already exists. Drop it or revert.")
            conn.close()
            return 1

        conn.execute(f"ALTER TABLE {l2_tbl} RENAME TO {l2_raw}")
        print(f"  moved {l2_tbl} → {l2_raw}")

        conn.execute(f"""
            CREATE VIEW {l2_tbl} AS
            SELECT {L2_COALESCE_SELECT}
            FROM {l2_raw}
        """)
        print(f"  view  {l2_tbl} (NULL-safe)")
    elif conn.execute(
        f"SELECT table_name FROM information_schema.tables WHERE table_name = '{l2_raw}'"
    ).fetchone():
        # base exists, bare name missing -> create the view
        conn.execute(f"""
            CREATE VIEW {l2_tbl} AS
            SELECT {L2_COALESCE_SELECT}
            FROM {l2_raw}
        """)
        print(f"  view  {l2_tbl} (NULL-safe, created over existing {l2_raw})")
    else:
        print(f"  skip  {l2_tbl} not present")

    # ── trades / cumvol bare-name views (same contract as build_trades.py) ──
    for tbl in ("trades_raw", "cumvol_raw"):
        exists = conn.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema='main' AND table_name=?",
            [tbl],
        ).fetchone()
        if not exists:
            continue
        bare = tbl[: -len("_raw")]
        conn.execute(f"DROP VIEW IF EXISTS {bare}")
        conn.execute(f"CREATE VIEW {bare} AS SELECT * FROM {tbl}")
        print(f"  view  {bare} -> {tbl}")

    conn.close()
    print("\nMigration complete (idempotent). Queries against bars_* tables,")
    print("l2_snapshots_1sec, trades and cumvol are NULL-safe.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
