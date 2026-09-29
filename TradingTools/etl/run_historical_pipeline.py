"""
Historical Pipeline Orchestrator
=================================
Master script: historical tick .txt → historicaldata.duckdb

Pipeline:
  1. historical_txt_to_parquet.py  — NinjaTrader .txt → tick Parquet
  2. build_historical_1sec.py      — tick Parquet → bars_1sec (full schema, NULL extensions)
  3. rollup_l1_mtf.py             — bars_1sec → bars_5sec/15sec/1min

Usage:
  python run_historical_pipeline.py --date 20260726
  python run_historical_pipeline.py --date 20260726 --instrument NQ
  python run_historical_pipeline.py --date 20260726 --skip-txt  # Skip TXT→Parquet (if parquet exists)
"""

import sys
import argparse
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import HISTORICAL_DB, NINJA_HISTORICAL_DIR, DEFAULT_INSTRUMENT


def parse_args():
    parser = argparse.ArgumentParser(description="Run full historical pipeline")
    parser.add_argument("--date", required=True, help="Session date (YYYYMMDD)")
    parser.add_argument("--instrument", default=DEFAULT_INSTRUMENT, help="Instrument symbol")
    parser.add_argument("--skip-txt", action="store_true", help="Skip TXT→Parquet step (if parquet already exists)")
    parser.add_argument("--source-dir", default=str(NINJA_HISTORICAL_DIR), help="NinjaTrader historical .txt directory")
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
    print(f"#  HISTORICAL PIPELINE: {args.instrument} {args.date}")
    print(f"#  DB: {HISTORICAL_DB}")
    print(f"{'#'*60}")

    etl_dir = str(Path(__file__).parent)
    steps = []

    # Step 1: TXT → Parquet (unless skipped)
    if not args.skip_txt:
        steps.append((
            "TXT → Parquet (ticks only)",
            [sys.executable, f"{etl_dir}/historical_txt_to_parquet.py",
             "--date", args.date, "--instrument", args.instrument,
             "--source-dir", args.source_dir]
        ))

    # Step 2: Build 1-second bars
    steps.append((
        "Build 1-second bars (tick Parquet → bars_1sec)",
        [sys.executable, f"{etl_dir}/build_historical_1sec.py",
         "--date", args.date, "--instrument", args.instrument]
    ))

    # Step 3: Rollup to 5sec/15sec/1min
    steps.append((
        "Rollup to 5sec/15sec/1min",
        [sys.executable, f"{etl_dir}/rollup_l1_mtf.py",
         "--date", args.date, "--instrument", args.instrument,
         "--db", str(HISTORICAL_DB), "--source", "historical"]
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
        print(f"  Output: {HISTORICAL_DB}")
        print(f"  Tables: bars_1sec, bars_5sec, bars_15sec, bars_1min")

        # Quick verification
        import duckdb
        conn = duckdb.connect(str(HISTORICAL_DB))
        for tf in ["bars_1sec", "bars_5sec", "bars_15sec", "bars_1min"]:
            cnt = conn.execute(f"SELECT COUNT(*) FROM {tf} WHERE instrument = '{args.instrument}'").fetchone()[0]
            print(f"    {tf}: {cnt:,} rows")
        conn.close()


if __name__ == "__main__":
    main()
