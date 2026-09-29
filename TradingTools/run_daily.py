"""
run_daily.py - Full-Pipeline Session Orchestrator
=================================================
Runs the entire session pipeline from start to finish:

  1. create_perf_db.py       - ensures perf.db schema exists
  2. etl/run_replay_pipeline.py  - replay CSV → replaydata.duckdb (if replay CSV exists)
  3. etl/run_historical_pipeline.py - historical .txt → historicaldata.duckdb (if historical .txt exists)
  4. import_session.py       - imports trades → perf.db (legacy)
  5. generate_report.py      - generates report.html
  6. spike_analyzer.py       - analyzes spikes (historicaldata.duckdb + replaydata.duckdb)

  Optional new pipeline (after step 4):
  7. commit_trades.py        - commits reviewed trades → perf.db (if reviewed_trades.json exists)
  8. session_aggregator.py   - computes session-level metrics → perf.db.sessions

Market data lives in:
  - data/historicaldata.duckdb (DuckDB) — historical tick data
  - data/replaydata.duckdb (DuckDB)     — replay data with full microstructure
  - data/perf.db (SQLite)               — trade performance

Usage:
   cd E:/1TradingApp/NinjaTrader Data
   python E:/1TradingApp/TradingTools/run_daily.py

Flags:
   --skip-spike    Skip spike analysis
   --skip-report   Skip HTML report generation
   --skip-perf     Skip performance import (perf.db)
   --skip-etl      Skip ETL pipeline (use existing DBs)
   --no-process    Skip session processing (use existing session folder)
   --session       Specific session folder name to use
   --skip-aggregate  Skip session aggregation (perf.db)
   --skip-commit     Skip trade commit (perf.db)
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path
from datetime import datetime

# ── Config ───────────────────────────────────────────────────────────────

TRADING_TOOLS = Path("E:/1TradingApp/TradingTools")
NINJA_DATA = Path("E:/1TradingApp/NinjaTrader Data")
NINJA_REPLAY_DIR = NINJA_DATA / "NQ Replay data"
NINJA_HISTORICAL_DIR = NINJA_DATA / "NQ 07-29"

# All scripts live in TradingTools/
SCRIPTS = {
    "create_perf_db": TRADING_TOOLS / "create_perf_db.py",
    "import_session": TRADING_TOOLS / "import_session.py",
    "generate_report": TRADING_TOOLS / "generate_report.py",
    "spike_analyzer": TRADING_TOOLS / "spike_analyzer.py",
    "run_replay_pipeline": TRADING_TOOLS / "etl" / "run_replay_pipeline.py",
    "run_historical_pipeline": TRADING_TOOLS / "etl" / "run_historical_pipeline.py",
    # New pipeline scripts
    "commit_trades": TRADING_TOOLS / "etl" / "trades_report" / "commit_trades.py",
    "session_aggregator": TRADING_TOOLS / "etl" / "trades_report" / "session_aggregator.py",
}

# Database paths
HISTORICAL_DB = TRADING_TOOLS / "data" / "historicaldata.duckdb"
REPLAY_DB = TRADING_TOOLS / "data" / "replaydata.duckdb"
PERF_DB = TRADING_TOOLS / "data" / "perf.db"
REPORT_HTML = TRADING_TOOLS / "report.html"

# Trades report directory
TRADES_REPORT_DIR = TRADING_TOOLS / "etl" / "trades_report"


# ── Helpers ────────────────────────────────────────────────────────────────

def run_step(name, cmd, cwd=None, timeout=600):
    """Run a subprocess step and print its output."""
    print(f"\n{'='*60}")
    print(f"  STEP: {name}")
    print(f"  CMD:  {' '.join(cmd)}")
    print(f"{'='*60}")

    try:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
            env=env,
            encoding="utf-8",
            errors="replace"
        )

        if result.stdout:
            for line in result.stdout.splitlines():
                print(f"  {line}")

        if result.returncode != 0:
            print(f"\n  FAILED: {name} (exit code {result.returncode})")
            if result.stderr:
                for line in result.stderr.splitlines():
                    print(f"  {line}")
            return False

        print(f"\n  OK: {name} completed successfully")
        return True

    except subprocess.TimeoutExpired:
        print(f"\n  FAILED: {name} timed out after {timeout}s")
        return False
    except FileNotFoundError:
        print(f"\n  FAILED: Script not found: {cmd[0]}")
        return False


def find_latest_session():
    """Find the most recently created session folder in NinjaTrader Data."""
    if not NINJA_DATA.exists():
        return None

    session_dirs = []
    for d in NINJA_DATA.iterdir():
        if d.is_dir() and d.name != "TempFolder":
            sqlites = list(d.glob("*.sqlite"))
            if sqlites:
                session_dirs.append((d, d.stat().st_mtime))

    if not session_dirs:
        return None

    session_dirs.sort(key=lambda x: x[1], reverse=True)
    return session_dirs[0][0]


def find_all_replay_csvs():
    """Find ALL replay CSVs in the NinjaTrader Replay data directory, sorted oldest first."""
    if not NINJA_REPLAY_DIR.exists():
        return []

    csvs = sorted(NINJA_REPLAY_DIR.glob("*.csv"))
    # Filter out Grid CSVs (those start with "NinjaTrader Grid")
    replay_csvs = [c for c in csvs if not c.name.startswith("NinjaTrader Grid")]
    return replay_csvs  # All CSVs, sorted oldest first


def find_all_historical_txts():
    """Find ALL historical tick .txt files in the NinjaTrader historical directory, sorted oldest first."""
    if not NINJA_HISTORICAL_DIR.exists():
        return []

    txt_files = sorted(NINJA_HISTORICAL_DIR.glob("*.txt"))
    # Only tick files (not bar files)
    tick_files = [f for f in txt_files if "tick." in f.name]
    return tick_files  # All tick files, sorted oldest first


def is_date_processed(db_path, date_str, instrument="NQ", table="bars_1sec"):
    """Check if a date already has data in the DB.

    Args:
        db_path: Path to the DuckDB file.
        date_str: Date string in YYYYMMDD format.
        instrument: Instrument symbol (default: NQ).
        table: Table to check (default: bars_1sec).

    Returns:
        True if the date has rows in the DB, False otherwise.
    """
    if not db_path.exists():
        return False
    import duckdb
    conn = duckdb.connect(str(db_path))
    try:
        # Format date as YYYY-MM-DD
        fmt_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
        cnt = conn.execute(
            f"SELECT COUNT(*) FROM {table} WHERE instrument = ? AND bucket::DATE = ?",
            [instrument, fmt_date]
        ).fetchone()[0]
        return cnt > 0
    except Exception:
        # Table might not exist yet
        return False
    finally:
        conn.close()


def extract_date_from_filename(filepath):
    """Extract YYYYMMDD from a filename like '20260727.csv' or 'NQ 09-26 tick.Last.txt'."""
    name = filepath.name
    # Try YYYYMMDD pattern
    import re
    m = re.search(r'(\d{8})', name)
    if m:
        return m.group(1)
    return None


def extract_session_name(session_dir):
    """Extract session name from folder name."""
    return session_dir.name


def find_session_db(session_dir):
    """Find the .sqlite file in a session folder."""
    sqlites = list(session_dir.glob("*.sqlite"))
    return sqlites[0] if sqlites else None


# ── Pipeline Steps ─────────────────────────────────────────────────────────

def step_create_perf_db():
    """Step 1: Ensure perf.db schema exists."""
    if not SCRIPTS["create_perf_db"].exists():
        print(f"\n  create_perf_db.py not found at {SCRIPTS['create_perf_db']}, skipping")
        return True  # Not critical — perf.db may already exist

    return run_step(
        "Create perf.db Schema",
        [sys.executable, str(SCRIPTS["create_perf_db"])],
        cwd=str(TRADING_TOOLS)
    )


def step_etl_replay(date_str):
    """Step 2: Run replay ETL pipeline (CSV → replaydata.duckdb)."""
    if not SCRIPTS["run_replay_pipeline"].exists():
        print(f"\n  run_replay_pipeline.py not found, skipping replay ETL")
        return True

    return run_step(
        "Replay ETL (CSV → replaydata.duckdb)",
        [sys.executable, str(SCRIPTS["run_replay_pipeline"]),
         "--date", date_str, "--instrument", "NQ"],
        cwd=str(TRADING_TOOLS / "etl")
    )


def step_etl_historical(date_str):
    """Step 3: Run historical ETL pipeline (.txt → historicaldata.duckdb)."""
    if not SCRIPTS["run_historical_pipeline"].exists():
        print(f"\n  run_historical_pipeline.py not found, skipping historical ETL")
        return True

    return run_step(
        "Historical ETL (.txt → historicaldata.duckdb)",
        [sys.executable, str(SCRIPTS["run_historical_pipeline"]),
         "--date", date_str, "--instrument", "NQ"],
        cwd=str(TRADING_TOOLS / "etl")
    )


def step_import_session(session_name):
    """Step 4: Import session trades into perf.db (legacy pipeline)."""
    if not SCRIPTS["import_session"].exists():
        print(f"\n  import_session.py not found, skipping")
        return False

    return run_step(
        "Import Session (Performance)",
        [sys.executable, str(SCRIPTS["import_session"]), session_name],
        cwd=str(TRADING_TOOLS)
    )


def step_commit_trades():
    """Step 7: Commit reviewed trades to perf.db (new pipeline).

    Looks for reviewed_trades.json in the trades_report directory.
    If found, commits trades, rule violations, and patterns to perf.db.
    """
    reviewed_json = TRADES_REPORT_DIR / "reviewed_trades.json"
    if not reviewed_json.exists():
        print(f"\n  No reviewed_trades.json found at {reviewed_json}, skipping commit")
        return True  # Not critical — may not have new trades to commit

    if not SCRIPTS["commit_trades"].exists():
        print(f"\n  commit_trades.py not found, skipping")
        return True

    return run_step(
        "Commit Trades (perf.db)",
        [sys.executable, str(SCRIPTS["commit_trades"]),
         str(reviewed_json), "--replace"],
        cwd=str(TRADES_REPORT_DIR)
    )


def step_session_aggregation():
    """Step 8: Aggregate session-level metrics in perf.db (new pipeline).

    Runs session_aggregator.py to compute win rate, profit factor,
    grade distribution, violation summary, pattern summary, etc.
    """
    if not SCRIPTS["session_aggregator"].exists():
        print(f"\n  session_aggregator.py not found, skipping")
        return True

    return run_step(
        "Session Aggregation (perf.db)",
        [sys.executable, str(SCRIPTS["session_aggregator"])],
        cwd=str(TRADES_REPORT_DIR)
    )


def step_generate_report():
    """Step 5: Generate HTML report from perf.db."""
    if not SCRIPTS["generate_report"].exists():
        print(f"\n  generate_report.py not found, skipping")
        return False

    return run_step(
        "Generate Report",
        [sys.executable, str(SCRIPTS["generate_report"])],
        cwd=str(TRADING_TOOLS)
    )


def step_spike_analysis():
    """Step 6: Run spike analysis on both historicaldata.duckdb and replaydata.duckdb."""
    if not SCRIPTS["spike_analyzer"].exists():
        print(f"\n  spike_analyzer.py not found, skipping")
        return False

    results = []

    # Spike analysis on historicaldata.duckdb
    if HISTORICAL_DB.exists():
        success = run_step(
            "Spike Analysis (historicaldata.duckdb)",
            [sys.executable, str(SCRIPTS["spike_analyzer"]),
             str(HISTORICAL_DB), "--instrument", "NQ"],
            cwd=str(TRADING_TOOLS)
        )
        results.append(("historicaldata.duckdb", success))
    else:
        print(f"\n  historicaldata.duckdb not found at {HISTORICAL_DB}, skipping spike analysis for it")
        results.append(("historicaldata.duckdb", False))

    # Spike analysis on replaydata.duckdb (if it exists and has bars_15sec)
    if REPLAY_DB.exists():
        success = run_step(
            "Spike Analysis (replaydata.duckdb)",
            [sys.executable, str(SCRIPTS["spike_analyzer"]),
             str(REPLAY_DB), "--instrument", "NQ"],
            cwd=str(TRADING_TOOLS)
        )
        results.append(("replaydata.duckdb", success))
    else:
        print(f"\n  replaydata.duckdb not found at {REPLAY_DB}, skipping spike analysis for it")
        results.append(("replaydata.duckdb", False))

    return all(r[1] for r in results if r[1] is not None)


# ── Main Pipeline ──────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Run the full trading session pipeline'
    )
    parser.add_argument('--skip-spike', action='store_true', help='Skip spike analysis')
    parser.add_argument('--skip-report', action='store_true', help='Skip HTML report generation')
    parser.add_argument('--skip-perf', action='store_true', help='Skip performance import (perf.db)')
    parser.add_argument('--skip-etl', action='store_true', help='Skip ETL pipeline (use existing DBs)')
    parser.add_argument('--no-process', action='store_true', help='Skip session processing (use existing session)')
    parser.add_argument('--session', type=str, default=None, help='Specific session folder name to use')
    parser.add_argument('--skip-aggregate', action='store_true', help='Skip session aggregation (perf.db)')
    parser.add_argument('--skip-commit', action='store_true', help='Skip trade commit (perf.db)')
    args = parser.parse_args()

    print("=" * 60)
    print("  RUN DAILY - Full Pipeline Orchestrator")
    print("=" * 60)
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  NinjaTrader Data: {NINJA_DATA}")
    print(f"  TradingTools: {TRADING_TOOLS}")

    # ── Step 1: Create perf.db schema ──────────────────────────────────
    print(f"\n{'='*60}")
    print("  STEP 1: Create perf.db Schema")
    print(f"{'='*60}")
    step_create_perf_db()

    # ── Step 2 & 3: ETL Pipeline (idempotent — skips dates already in DB) ──
    if not args.skip_etl:
        # ── Replay CSVs ──────────────────────────────────────────────
        replay_csvs = find_all_replay_csvs()
        if replay_csvs:
            print(f"\n  Found {len(replay_csvs)} replay CSV(s) to check")
            for replay_csv in replay_csvs:
                replay_date = extract_date_from_filename(replay_csv)
                if not replay_date:
                    print(f"  Could not extract date from {replay_csv.name}, skipping")
                    continue
                if is_date_processed(REPLAY_DB, replay_date, "NQ", "bars_1sec"):
                    print(f"  Skipping replay {replay_date} — already in DB")
                    continue
                print(f"\n  Processing replay CSV: {replay_csv.name} (date: {replay_date})")
                step_etl_replay(replay_date)
        else:
            print(f"\n  No replay CSVs found in {NINJA_REPLAY_DIR}, skipping replay ETL")

        # ── Historical .txt ──────────────────────────────────────────
        hist_txts = find_all_historical_txts()
        if hist_txts:
            print(f"\n  Found {len(hist_txts)} historical tick file(s) to check")
            for hist_txt in hist_txts:
                hist_date = extract_date_from_filename(hist_txt)
                if not hist_date:
                    print(f"  Could not extract date from {hist_txt.name}, skipping")
                    continue
                if is_date_processed(HISTORICAL_DB, hist_date, "NQ", "bars_1sec"):
                    print(f"  Skipping historical {hist_date} — already in DB")
                    continue
                print(f"\n  Processing historical tick file: {hist_txt.name} (date: {hist_date})")
                step_etl_historical(hist_date)
        else:
            print(f"\n  No historical tick .txt found in {NINJA_HISTORICAL_DIR}, skipping historical ETL")
    else:
        print("\n  Skipping ETL pipeline (--skip-etl)")

    # ── Find session folder ────────────────────────────────────────────
    if args.session:
        session_dir = NINJA_DATA / args.session
        if not session_dir.exists():
            print(f"\n  Session folder not found: {session_dir}")
            sys.exit(1)
    else:
        session_dir = find_latest_session()

    if not session_dir:
        print("\n  No session folder found. Run with --session <name> or ensure a session exists.")
        # Continue anyway — perf import and spike analysis can still run
        session_name = "unknown"
        session_db = None
    else:
        session_name = extract_session_name(session_dir)
        session_db = find_session_db(session_dir)

    print(f"\n  Session: {session_name}")
    print(f"  DB: {session_db.name if session_db else 'NOT FOUND'}")

    # ── Step 4: Import Session (Performance) ───────────────────────────
    if not args.skip_perf:
        if session_db:
            success = step_import_session(session_name)
            if not success:
                print(f"\n  Performance import failed, continuing...")
        else:
            print(f"\n  No .sqlite file found in session folder, skipping performance import")
    else:
        print("\n  Skipping performance import (--skip-perf)")

    # ── Step 7: Commit Reviewed Trades (new pipeline) ─────────────────
    if not args.skip_commit:
        step_commit_trades()
    else:
        print("\n  Skipping trade commit (--skip-commit)")

    # ── Step 8: Session Aggregation (new pipeline) ─────────────────────
    if not args.skip_aggregate:
        step_session_aggregation()
    else:
        print("\n  Skipping session aggregation (--skip-aggregate)")

    # ── Step 5: Generate Report ────────────────────────────────────────
    if not args.skip_report:
        success = step_generate_report()
        if not success:
            print(f"\n  Report generation failed, continuing...")
    else:
        print("\n  Skipping report generation (--skip-report)")

    # ── Step 6: Spike Analysis ─────────────────────────────────────────
    if not args.skip_spike:
        success = step_spike_analysis()
        if not success:
            print(f"\n  Spike analysis had issues, continuing...")
    else:
        print("\n  Skipping spike analysis (--skip-spike)")

    # ── Summary ────────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("  PIPELINE COMPLETE")
    print(f"{'='*60}")
    print(f"  Session: {session_name}")
    print(f"  Session DB: {session_db}")

    print(f"\n  Outputs:")
    print(f"    historicaldata.duckdb: {'OK' if HISTORICAL_DB.exists() else 'MISSING'} {HISTORICAL_DB}")
    print(f"    replaydata.duckdb:    {'OK' if REPLAY_DB.exists() else 'MISSING'} {REPLAY_DB}")
    print(f"    perf.db:              {'OK' if PERF_DB.exists() else 'MISSING'} {PERF_DB}")
    print(f"    report.html:          {'OK' if REPORT_HTML.exists() else 'MISSING'} {REPORT_HTML}")

    print(f"\n  Next steps:")
    print(f"    streamlit run src/dashboard.py")
    print(f"    open {REPORT_HTML}")


if __name__ == "__main__":
    main()
