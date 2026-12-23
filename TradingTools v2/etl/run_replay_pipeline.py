"""
Replay Pipeline Orchestrator — v2-native (THE data → DB entry point)
====================================================================

Master script: NinjaTrader replay CSV → replaydata.duckdb.

Drop the day's export at ``<RAW_ROOT>/<YYYYMMDD>.csv`` and run:

    .venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --date 20261130

Pipeline:
  1. csv_to_parquet.py    — NinjaTrader CSV → 4 Parquet streams
                            (l1, l2, l1_trades, l1_cumvol) under
                            <PARQUET_ROOT>/replay/
  2. build_l1_1sec.py     — L1 Parquet → bars_1sec_raw (full schema)
  3. build_l2_1sec.py     — L2 Parquet → l2_snapshots_1sec_raw
  4. build_trades.py      — side-2/5 Parquet → trades_raw + cumvol_raw
  5. rollup_l1_mtf.py     — bars_1sec_raw → bars_5sec/15sec/1min_raw
  6. build_obv_mfi.py     — bars_1min → obv_mfi_1min
  7. add_null_safe_views.py — (once) bars_* / l2 / trades / cumvol VIEWs

Port of v1 ``TradingTools/etl/run_replay_pipeline.py``. v2 changes:
  * every path from ``_paths.py`` / ``etl.config``;
  * ``--csv-dir`` defaults to ``_paths.RAW_ROOT`` (the raw drop zone);
  * idempotent: every builder deletes-then-inserts the date's rows.

Usage:
  python etl/run_replay_pipeline.py --date 20261130
  python etl/run_replay_pipeline.py --date 20261130 --skip-csv   # parquet exists
  python etl/run_replay_pipeline.py --all                        # every raw/<date>.csv
"""

import sys
import argparse
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))          # v2/etl
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))      # v2 root
from config import REPLAY_DB, RAW_ROOT, DEFAULT_INSTRUMENT


def parse_args():
    parser = argparse.ArgumentParser(description="Run the replay data → DB pipeline")
    parser.add_argument("--date", help="Session date (YYYYMMDD)")
    parser.add_argument("--all", action="store_true",
                        help="run every <RAW_ROOT>/<YYYYMMDD>.csv present (ignores --date)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--skip-csv", action="store_true", help="Skip CSV→Parquet step (parquet already exists)")
    parser.add_argument("--skip-views", action="store_true", help="Skip the add_null_safe_views step")
    parser.add_argument("--csv-dir", default=str(RAW_ROOT),
                        help="Directory holding <YYYYMMDD>.csv raw exports (default <RAW_ROOT>)")
    return parser.parse_args()


def run_step(step_name: str, cmd: list) -> bool:
    print(f"\n{'='*60}")
    print(f"  STEP: {step_name}")
    print(f"  CMD:  {' '.join(cmd)}")
    print(f"{'='*60}")

    result = subprocess.run(cmd, capture_output=False)

    if result.returncode != 0:
        print(f"\n  FAILED: {step_name} (exit code {result.returncode})")
        return False
    print(f"\n  PASSED: {step_name}")
    return True


def run_one(date: str, instrument: str, csv_dir: str, skip_csv: bool, skip_views: bool) -> None:
    etl_dir = str(Path(__file__).resolve().parent)

    print(f"\n{'#'*60}")
    print(f"#  REPLAY PIPELINE: {instrument} {date}")
    print(f"#  DB: {REPLAY_DB}")
    print(f"{'#'*60}")

    steps = []

    # Step 1: CSV → Parquet (unless skipped)
    if not skip_csv:
        csv_path = str(Path(csv_dir) / f"{date}.csv")
        steps.append((
            "CSV → Parquet (L1 + L2 + trades + cumvol)",
            [sys.executable, f"{etl_dir}/csv_to_parquet.py",
             "--csv", csv_path, "--date", date]
        ))

    # Step 2: Build 1-second bars
    steps.append((
        "Build 1-second bars (L1 Parquet → bars_1sec_raw)",
        [sys.executable, f"{etl_dir}/build_l1_1sec.py",
         "--date", date, "--instrument", instrument]
    ))

    # Step 3: Build L2 snapshots
    steps.append((
        "Build L2 snapshots (L2 Parquet → l2_snapshots_1sec_raw)",
        [sys.executable, f"{etl_dir}/build_l2_1sec.py",
         "--date", date, "--instrument", instrument]
    ))

    # Step 4: Trade tape + cumulative volume
    steps.append((
        "Build trade tape (side 2/5 Parquet → trades_raw, cumvol_raw)",
        [sys.executable, f"{etl_dir}/build_trades.py",
         "--date", date, "--instrument", instrument]
    ))

    # Step 5: Rollup to 5sec/15sec/1min
    steps.append((
        "Rollup to 5sec/15sec/1min",
        [sys.executable, f"{etl_dir}/rollup_l1_mtf.py",
         "--date", date, "--instrument", instrument,
         "--db", str(REPLAY_DB), "--source", "replay"]
    ))

    # Step 6: OBV + MFI(14) from bars_1min
    steps.append((
        "Build OBV/MFI (bars_1min → obv_mfi_1min)",
        [sys.executable, f"{etl_dir}/build_obv_mfi.py",
         "--date", date, "--instrument", instrument]
    ))

    # Step 7: NULL-safe views (idempotent; no-op when already VIEWs)
    if not skip_views:
        steps.append((
            "Ensure NULL-safe VIEWs (bars_*, l2_snapshots_1sec, trades, cumvol)",
            [sys.executable, f"{etl_dir}/add_null_safe_views.py"]
        ))

    failed_at = None
    for name, cmd in steps:
        if not run_step(name, cmd):
            failed_at = name
            break

    print(f"\n{'='*60}")
    if failed_at:
        print(f"  PIPELINE FAILED at: {failed_at}")
        raise SystemExit(1)

    print(f"  PIPELINE COMPLETE — {date}")
    print(f"  Output: {REPLAY_DB}")
    print("  Tables: bars_1sec_raw, bars_5sec_raw, bars_15sec_raw, bars_1min_raw,")
    print("          l2_snapshots_1sec_raw, trades_raw, cumvol_raw, obv_mfi_1min")

    # Quick verification
    import duckdb
    conn = duckdb.connect(str(REPLAY_DB))
    date_fmt = f"{date[:4]}-{date[4:6]}-{date[6:8]}"
    for tf in ["bars_1sec_raw", "bars_5sec_raw", "bars_15sec_raw", "bars_1min_raw"]:
        cnt = conn.execute(
            f"SELECT COUNT(*) FROM {tf} WHERE instrument = '{instrument}' AND bucket >= '{date_fmt}'::DATE "
            f"AND bucket < ('{date_fmt}'::DATE + INTERVAL 1 DAY)"
        ).fetchone()[0]
        print(f"    {tf}: {cnt:,} rows")
    conn.close()


def main():
    args = parse_args()

    if args.all:
        dates = sorted(p.stem for p in Path(args.csv_dir).glob("*.csv") if p.stem.isdigit())
    elif args.date:
        dates = [args.date]
    else:
        raise SystemExit("need --date YYYYMMDD or --all")

    for d in dates:
        run_one(d, args.instrument, args.csv_dir, args.skip_csv, args.skip_views)
        print(f"  [{d}] done")


if __name__ == "__main__":
    main()
