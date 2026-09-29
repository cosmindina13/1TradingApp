"""
Historical TXT → Parquet Converter (Ticks Only)
================================================
Converts NinjaTrader historical tick .txt files to Parquet format.
Only processes tick files (Bid/Ask/Last). Bar files are derived from
ticks via build_historical_1sec.py + rollup_l1_mtf.py.

Reads from NinjaTrader Data/NQ 07-29/
Writes to data/raw/historical/tick/{bid,ask,last}/

Usage:
  python historical_txt_to_parquet.py --date 20260726
  python historical_txt_to_parquet.py --date 20260726 --instrument NQ
"""

import sys
import argparse
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).parent))
from config import (
    NINJA_HISTORICAL_DIR, DEFAULT_INSTRUMENT, DEFAULT_COMPRESSION,
    RAW_HISTORICAL_TICK_BID, RAW_HISTORICAL_TICK_ASK, RAW_HISTORICAL_TICK_LAST,
)


def parse_args():
    parser = argparse.ArgumentParser(description="Convert NinjaTrader historical tick .txt to Parquet")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--source-dir", default=str(NINJA_HISTORICAL_DIR), help="Directory containing historical .txt files")
    parser.add_argument("--compression", default=DEFAULT_COMPRESSION, choices=["ZSTD", "SNAPPY", "GZIP", "NONE"], help="Parquet compression")
    return parser.parse_args()


def convert_historical_txt(date: str, instrument: str, source_dir: str, compression: str = "ZSTD"):
    """Convert historical tick .txt files to Parquet.

    Only converts tick files (Bid/Ask/Last). Bar files are derived
    from ticks via build_historical_1sec.py + rollup_l1_mtf.py.
    """

    source = Path(source_dir)

    # Find all .txt files matching the instrument
    all_txt = sorted(source.glob(f"{instrument} *.txt"))
    print(f"[historical_txt_to_parquet] Converting historical ticks for {instrument} on {date}")
    print(f"  Source: {source}")
    print(f"  Found {len(all_txt)} .txt files")

    # Categorize: only tick files (not bar files)
    # Handle both "tick.Bid.txt" and "tick .Bid.txt" (with optional space)
    tick_bid_files = [f for f in all_txt if "tick.Bid.txt" in f.name.replace(" ", "")]
    tick_ask_files = [f for f in all_txt if "tick.Ask.txt" in f.name.replace(" ", "")]
    tick_last_files = [f for f in all_txt if "tick.Last.txt" in f.name.replace(" ", "")]

    # Warn about any bar files (should have been deleted)
    bar_files = [f for f in all_txt if "tick" not in f.name]
    if bar_files:
        print(f"  WARNING: {len(bar_files)} pre-aggregated bar files found (ignored):")
        for f in bar_files:
            print(f"    {f.name}")

    conn = duckdb.connect()

    # --- Tick files (5 columns: ts;price;bid;ask;size) ---
    # Timestamp format: "YYYYMMDD HHMMSS NNNNNNN" (23 chars with spaces)
    #   Year: pos 1-4, Month: pos 5-6, Day: pos 7-8
    #   Hour: pos 10-11, Minute: pos 12-13, Second: pos 14-15
    #   Nanos: pos 17-23
    tick_files = [
        (tick_bid_files, "bid", RAW_HISTORICAL_TICK_BID),
        (tick_ask_files, "ask", RAW_HISTORICAL_TICK_ASK),
        (tick_last_files, "last", RAW_HISTORICAL_TICK_LAST),
    ]

    for file_list, label, out_dir in tick_files:
        if not file_list:
            print(f"  No {label} tick files found, skipping")
            continue

        txt_path = file_list[0]
        out_path = Path(out_dir) / f"{date}.parquet"
        out_path.parent.mkdir(parents=True, exist_ok=True)

        print(f"  Converting {label} ticks: {txt_path.name} -> {out_path}")

        conn.execute(f"""
            COPY (
                SELECT
                    (epoch_ns(
                        make_timestamp(
                            CAST(SUBSTR(col0, 1, 4) AS INTEGER),
                            CAST(SUBSTR(col0, 5, 2) AS INTEGER),
                            CAST(SUBSTR(col0, 7, 2) AS INTEGER),
                            CAST(SUBSTR(col0, 10, 2) AS INTEGER),
                            CAST(SUBSTR(col0, 12, 2) AS INTEGER),
                            CAST(SUBSTR(col0, 14, 2) AS INTEGER)
                        )
                    ) + CAST(SUBSTR(col0, 17, 7) AS BIGINT)) AS ts_ns,
                    CAST(col1 AS REAL) AS price,
                    CAST(col2 AS REAL) AS bid,
                    CAST(col3 AS REAL) AS ask,
                    CAST(col4 AS INTEGER) AS size
                FROM read_csv_auto('{txt_path}',
                    delim=';',
                    header=false,
                    columns={{'col0': 'VARCHAR', 'col1': 'VARCHAR', 'col2': 'VARCHAR', 'col3': 'VARCHAR', 'col4': 'VARCHAR'}},
                    ignore_errors=true,
                    null_padding=true,
                    strict_mode=false
                )
                WHERE col0 IS NOT NULL AND col1 IS NOT NULL
                ORDER BY ts_ns
            ) TO '{out_path}' (FORMAT PARQUET, COMPRESSION {compression})
        """)

        count = conn.execute(f"SELECT COUNT(*) FROM read_parquet('{out_path}')").fetchone()[0]
        print(f"    {label} tick rows: {count:,}")

    # Verification
    print("\n  Verification:")
    for file_list, label, out_dir in tick_files:
        if not file_list:
            continue
        out_path = Path(out_dir) / f"{date}.parquet"
        sample = conn.execute(f"SELECT * FROM read_parquet('{out_path}') LIMIT 3").fetchall()
        print(f"  {label} tick sample: {sample}")

    conn.close()
    print("\nDone!")


if __name__ == "__main__":
    args = parse_args()
    convert_historical_txt(args.date, args.instrument, args.source_dir, args.compression)
