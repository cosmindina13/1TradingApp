"""
Replay Pipeline Orchestrator
=============================
Master script: replay CSV → replaydata.duckdb

Pipeline:
  1. csv_to_parquet.py       — NinjaTrader CSV → L1/L2 Parquet
  2. build_l1_1sec.py        — L1 Parquet → bars_1sec (full schema with extensions)
  3. build_l2_1sec.py        — L2 Parquet → l2_snapshots_1sec (book snapshots)
  4. rollup_l1_mtf.py        — bars_1sec → bars_5sec/15sec/1min
  5. create_trade_view.py    — Import Grid CSV trades → my_trades_with_microstructure VIEW

Usage:
  python run_replay_pipeline.py --date 20260727
  python run_replay_pipeline.py --date 20260727 --no-trade-view  # Skip trade view creation
  python run_replay_pipeline.py --date 20260727 --skip-csv       # Skip CSV→Parquet (if parquet exists)
"""

import sys
import argparse
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import REPLAY_DB, NINJA_REPLAY_DIR, DEFAULT_INSTRUMENT


def parse_args():
    parser = argparse.ArgumentParser(description="Run full replay pipeline")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--skip-csv", action="store_true", help="Skip CSV→Parquet step (if parquet already exists)")
    parser.add_argument("--no-trade-view", action="store_true", help="Skip trade view creation")
    parser.add_argument("--source-dir", default=str(NINJA_REPLAY_DIR), help="NinjaTrader replay CSV directory")
    return parser.parse_args()


def run_step(step_name: str, cmd: list):
    """Run a pipeline step and report status."""
    print(f"\n{'='*60}")
    print(f"  STEP: {step_name}")
    print(f"  CMD:  {' '.join(cmd)}")
    print(f"{'='*60}")

    result = subprocess.run(cmd, capture_output=False)

    if result.returncode != 0:
        print(f"\n  ❌ FAILED: {step_name} (exit code {result.returncode})")
        return False
    else:
        print(f"\n  ✅ PASSED: {step_name}")
        return True


def main():
    args = parse_args()

    print(f"\n{'#'*60}")
    print(f"#  REPLAY PIPELINE: {args.instrument} {args.date}")
    print(f"#  DB: {REPLAY_DB}")
    print(f"{'#'*60}")

    etl_dir = str(Path(__file__).parent)
    steps = []

    # Step 1: CSV → Parquet (unless skipped)
    if not args.skip_csv:
        csv_path = str(Path(args.source_dir) / f"{args.date}.csv")
        steps.append((
            "CSV → Parquet (L1 + L2)",
            [sys.executable, f"{etl_dir}/csv_to_parquet.py",
             "--csv", csv_path, "--date", args.date]
        ))

    # Step 2: Build 1-second bars
    steps.append((
        "Build 1-second bars (L1 Parquet → bars_1sec)",
        [sys.executable, f"{etl_dir}/build_l1_1sec.py",
         "--date", args.date, "--instrument", args.instrument]
    ))

    # Step 3: Build L2 snapshots
    steps.append((
        "Build L2 snapshots (L2 Parquet → l2_snapshots_1sec)",
        [sys.executable, f"{etl_dir}/build_l2_1sec.py",
         "--date", args.date, "--instrument", args.instrument]
    ))

    # Step 3b: Trade tape + cumulative volume (additive, own tables)
    steps.append((
        "Build trade tape (side 2/5 Parquet → trades_raw, cumvol_raw)",
        [sys.executable, f"{etl_dir}/build_trades.py",
         "--date", args.date, "--instrument", args.instrument]
    ))

    # Step 4: Rollup to 5sec/15sec/1min
    steps.append((
        "Rollup to 5sec/15sec/1min",
        [sys.executable, f"{etl_dir}/rollup_l1_mtf.py",
         "--date", args.date, "--instrument", args.instrument,
         "--db", str(REPLAY_DB), "--source", "replay"]
    ))

    # Step 5: Create trade integration view (unless skipped)
    if not args.no_trade_view:
        steps.append((
            "Create trade integration view",
            [sys.executable, f"{etl_dir}/create_trade_view.py"]
        ))

    # Run all steps
    failed_at = None
    for i, (name, cmd) in enumerate(steps):
        success = run_step(name, cmd)
        if not success:
            failed_at = name
            break

    # Summary
    print(f"\n{'='*60}")
    if failed_at:
        print(f"  ❌ PIPELINE FAILED at: {failed_at}")
        print(f"  Completed {i} of {len(steps)} steps")
        sys.exit(1)
    else:
        print(f"  ✅ PIPELINE COMPLETE — all {len(steps)} steps passed")
        print(f"  Output: {REPLAY_DB}")
        print(f"  Tables: bars_1sec, bars_5sec, bars_15sec, bars_1min")

        # Quick verification
        import duckdb
        conn = duckdb.connect(str(REPLAY_DB))
        for tf in ["bars_1sec", "bars_5sec", "bars_15sec", "bars_1min"]:
            cnt = conn.execute(f"SELECT COUNT(*) FROM {tf} WHERE instrument = '{args.instrument}' AND bucket >= '{args.date[:4]}-{args.date[4:6]}-{args.date[6:8]}'::DATE").fetchone()[0]
            print(f"    {tf}: {cnt:,} rows")

        # Check if trade view exists
        try:
            vcnt = conn.execute("SELECT COUNT(*) FROM my_trades_with_microstructure").fetchone()[0]
            print(f"    my_trades_with_microstructure: {vcnt} rows")
        except Exception:
            pass
        conn.close()


if __name__ == "__main__":
    main()
