"""
CSV → Parquet Converter (v2-native)
===================================

Converts a NinjaTrader replay CSV export (L1 + L2 mixed, semicolon-delimited)
into the four per-date Parquet streams the bars builders read:

    <PARQUET_ROOT>/replay/l1/<YYYYMMDD>.parquet        quote rows  (side 0/1)
    <PARQUET_ROOT>/replay/l2/<YYYYMMDD>.parquet        book depth   (depth 0-9)
    <PARQUET_ROOT>/replay/l1_trades/<YYYYMMDD>.parquet trade prints (side 2)
    <PARQUET_ROOT>/replay/l1_cumvol/<YYYYMMDD>.parquet running total (side 5)

Input default: ``<RAW_ROOT>/<YYYYMMDD>.csv`` (the raw drop zone).
Output default: ``<PARQUET_ROOT>/replay`` — the same tree that already holds
the 11-27 day, so the mirror stays true.

Port of the v1 ``TradingTools/etl/csv_to_parquet.py``. v2 changes:
  * imports paths from ``_paths.py`` (no v1 literal anywhere);
  * ``--out-dir`` defaults to ``PARQUET_ROOT / "replay"``;
  * ``--csv`` defaults to ``RAW_ROOT / "<date>.csv"``.
The DuckDB SQL (9-col mixed + 6-col L1-only detection, side-2/side-5 extracts)
is carried over unchanged — it is the format contract.

Usage:
  python etl/csv_to_parquet.py --date 20261130
  python etl/csv_to_parquet.py --date 20261130 --csv <path>
"""

import sys
import argparse
import csv as csv_mod
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # v2 root
from _paths import RAW_ROOT, PARQUET_ROOT                        # noqa: E402


def detect_column_count(csv_path: str) -> int:
    """Detect the widest NinjaTrader row and whether the file is mixed L1/L2."""
    max_cols = 0
    saw_l1 = False
    saw_l2 = False
    with open(csv_path, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv_mod.reader(f, delimiter=';')
        for row in reader:
            if not row or not row[0].strip():
                continue
            max_cols = max(max_cols, len(row))
            record_type = row[0].strip()
            saw_l1 = saw_l1 or record_type == 'L1'
            saw_l2 = saw_l2 or record_type == 'L2'
            # Once both mixed record types and all nine L2 fields are seen, the
            # converter can safely use the padded nine-column schema.
            if saw_l1 and saw_l2 and max_cols >= 9:
                return 9
    return max_cols


def parse_args():
    parser = argparse.ArgumentParser(description="Convert NinjaTrader replay CSV to Parquet")
    parser.add_argument("--csv", default=None,
                        help="Path to input CSV file (default <RAW_ROOT>/<date>.csv)")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--out-dir", default=str(PARQUET_ROOT / "replay"),
                        help="Output base directory (default <PARQUET_ROOT>/replay)")
    parser.add_argument("--compression", default="ZSTD",
                        choices=["ZSTD", "SNAPPY", "GZIP", "NONE"], help="Parquet compression")
    return parser.parse_args()


def convert_csv_to_parquet(csv_path: str, date: str, out_dir: str, compression: str = "ZSTD"):
    """Convert mixed L1/L2 CSV to separate Parquet files."""
    ncols = detect_column_count(csv_path)
    print(f"  Detected {ncols} columns")

    l1_out = Path(out_dir) / "l1" / f"{date}.parquet"
    l2_out = Path(out_dir) / "l2" / f"{date}.parquet"

    l1_out.parent.mkdir(parents=True, exist_ok=True)
    l2_out.parent.mkdir(parents=True, exist_ok=True)

    print(f"Converting {csv_path}")
    print(f"  L1 -> {l1_out}")

    conn = duckdb.connect()

    print("  Reading and parsing CSV...")

    # Common timestamp/side/price/size columns shared by both formats
    ts_sql = """
        (epoch_ns(
            make_timestamp(
                CAST(SUBSTR(col2, 1, 4) AS INTEGER),
                CAST(SUBSTR(col2, 5, 2) AS INTEGER),
                CAST(SUBSTR(col2, 7, 2) AS INTEGER),
                CAST(SUBSTR(col2, 9, 2) AS INTEGER),
                CAST(SUBSTR(col2, 11, 2) AS INTEGER),
                CAST(SUBSTR(col2, 13, 2) AS INTEGER)
            )
        ) + CAST(col3 AS BIGINT)) AS ts_ns,
        CAST(col1 AS TINYINT) AS side,
        CAST(col4 AS REAL) AS price,
        CAST(col5 AS INTEGER) AS size,
        CAST(col3 AS INTEGER) AS nanos
    """

    if ncols == 6:
        # L1-only format: type | side | timestamp | nanos | price | size
        print("  L1-only format detected (6 cols)")
        print("  Extracting L1...")
        conn.execute(f"""
            COPY (
                SELECT {ts_sql}
                FROM read_csv_auto('{csv_path}',
                    delim=';',
                    header=false,
                    columns={{'col0': 'VARCHAR', 'col1': 'VARCHAR', 'col2': 'VARCHAR', 'col3': 'VARCHAR', 'col4': 'VARCHAR', 'col5': 'VARCHAR'}},
                    ignore_errors=true,
                    null_padding=true
                )
                WHERE col0 = 'L1' AND col1 IN ('0', '1')
                ORDER BY ts_ns
            ) TO '{l1_out}' (FORMAT PARQUET, COMPRESSION {compression});
        """)
        l2_count = 0
    else:
        # 9-col mixed format (default)
        print("  Extracting L1...")
        conn.execute(f"""
            COPY (
                SELECT {ts_sql}
                FROM read_csv_auto('{csv_path}',
                    delim=';',
                    header=false,
                    columns={{'col0': 'VARCHAR', 'col1': 'VARCHAR', 'col2': 'VARCHAR', 'col3': 'VARCHAR', 'col4': 'VARCHAR', 'col5': 'VARCHAR', 'col6': 'VARCHAR', 'col7': 'VARCHAR', 'col8': 'VARCHAR'}},
                    ignore_errors=true,
                    null_padding=true
                )
                WHERE col0 = 'L1' AND col1 IN ('0', '1')
                ORDER BY ts_ns
            ) TO '{l1_out}' (FORMAT PARQUET, COMPRESSION {compression});
        """)

        print("  Extracting L2...")
        conn.execute(f"""
            COPY (
                SELECT
                    (epoch_ns(
                        make_timestamp(
                            CAST(SUBSTR(col2, 1, 4) AS INTEGER),
                            CAST(SUBSTR(col2, 5, 2) AS INTEGER),
                            CAST(SUBSTR(col2, 7, 2) AS INTEGER),
                            CAST(SUBSTR(col2, 9, 2) AS INTEGER),
                            CAST(SUBSTR(col2, 11, 2) AS INTEGER),
                            CAST(SUBSTR(col2, 13, 2) AS INTEGER)
                        )
                    ) + CAST(col3 AS BIGINT)) AS ts_ns,
                    CAST(col1 AS TINYINT) AS side,
                    CAST(col4 AS TINYINT) AS depth,
                    CAST(col5 AS TINYINT) AS level_index,
                    CAST(col7 AS REAL) AS price,
                    CAST(col8 AS INTEGER) AS size,
                    CAST(col3 AS INTEGER) AS nanos
                FROM read_csv_auto('{csv_path}',
                    delim=';',
                    header=false,
                    columns={{'col0': 'VARCHAR', 'col1': 'VARCHAR', 'col2': 'VARCHAR', 'col3': 'VARCHAR', 'col4': 'VARCHAR', 'col5': 'VARCHAR', 'col6': 'VARCHAR', 'col7': 'VARCHAR', 'col8': 'VARCHAR'}},
                    ignore_errors=true,
                    null_padding=true
                )
                WHERE col0 = 'L2' AND col1 IN ('0', '1') AND col5 IS NOT NULL AND col5 != ''
                ORDER BY ts_ns, side, level_index
            ) TO '{l2_out}' (FORMAT PARQUET, COMPRESSION {compression});
        """)

        # Trade tape + cumulative volume: the L1 rows NinjaTrader writes with
        # side 2 (print) and side 5 (zero-price running total). Kept out of the
        # L1 quote file so the bars path stays bit-identical.
        l1_trades_out = Path(out_dir) / "l1_trades" / f"{date}.parquet"
        l1_cumvol_out = Path(out_dir) / "l1_cumvol" / f"{date}.parquet"
        l1_trades_out.parent.mkdir(parents=True, exist_ok=True)
        l1_cumvol_out.parent.mkdir(parents=True, exist_ok=True)

        print("  Extracting trade prints (side 2)...")
        conn.execute(f"""
            COPY (
                SELECT {ts_sql}
                FROM read_csv_auto('{csv_path}',
                    delim=';',
                    header=false,
                    columns={{'col0': 'VARCHAR', 'col1': 'VARCHAR', 'col2': 'VARCHAR', 'col3': 'VARCHAR', 'col4': 'VARCHAR', 'col5': 'VARCHAR', 'col6': 'VARCHAR', 'col7': 'VARCHAR', 'col8': 'VARCHAR'}},
                    ignore_errors=true,
                    null_padding=true
                )
                WHERE col0 = 'L1' AND col1 = '2'
                ORDER BY ts_ns
            ) TO '{l1_trades_out}' (FORMAT PARQUET, COMPRESSION {compression});
        """)

        print("  Extracting cumulative volume (side 5)...")
        conn.execute(f"""
            COPY (
                SELECT {ts_sql}, CAST(col5 AS BIGINT) AS cum_volume
                FROM read_csv_auto('{csv_path}',
                    delim=';',
                    header=false,
                    columns={{'col0': 'VARCHAR', 'col1': 'VARCHAR', 'col2': 'VARCHAR', 'col3': 'VARCHAR', 'col4': 'VARCHAR', 'col5': 'VARCHAR', 'col6': 'VARCHAR', 'col7': 'VARCHAR', 'col8': 'VARCHAR'}},
                    ignore_errors=true,
                    null_padding=true
                )
                WHERE col0 = 'L1' AND col1 = '5'
                ORDER BY ts_ns
            ) TO '{l1_cumvol_out}' (FORMAT PARQUET, COMPRESSION {compression});
        """)

    l1_count = conn.execute(f"SELECT COUNT(*) FROM read_parquet('{l1_out}')").fetchone()[0]
    print(f"  L1 rows: {l1_count:,}")

    if ncols == 6:
        l2_count = 0
    else:
        l2_count = conn.execute(f"SELECT COUNT(*) FROM read_parquet('{l2_out}')").fetchone()[0]
    print(f"  L2 rows: {l2_count:,}")

    # Verify
    print("\n  Verification:")
    l1_sample = conn.execute(f"SELECT * FROM read_parquet('{l1_out}') LIMIT 3").fetchall()
    print(f"  L1 sample: {l1_sample}")

    if l2_count > 0:
        l2_sample = conn.execute(f"SELECT * FROM read_parquet('{l2_out}') LIMIT 3").fetchall()
        print(f"  L2 sample: {l2_sample}")

    # File sizes
    l1_size = l1_out.stat().st_size / 1024 / 1024
    l2_size = l2_out.stat().st_size / 1024 / 1024 if l2_count > 0 else 0.0
    print(f"\n  L1 Parquet: {l1_size:.1f} MB")
    print(f"  L2 Parquet: {l2_size:.1f} MB")
    print(f"  Total: {l1_size + l2_size:.1f} MB")

    conn.close()
    print("\nDone!")


if __name__ == "__main__":
    args = parse_args()
    csv_path = args.csv or str(RAW_ROOT / f"{args.date}.csv")
    convert_csv_to_parquet(csv_path, args.date, args.out_dir, args.compression)
