"""
Create/migrate the trades, rule_violations, trade_patterns, and sessions tables
in perf.db. Safe to run multiple times — uses CREATE TABLE IF NOT EXISTS and
ALTER TABLE for new columns.

Usage:
    python create_trades_schema.py
"""
import sqlite3
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402

# P1.2: three dirname() hops from etl/trades_report landed on 'TradingTools v2'
# and then appended 'data' -> a dead perf.db path. Derive from _paths.py instead.
import sys as _sys
import pathlib as _pl
_V2_ROOT = _pl.Path(__file__).resolve().parents[2]
if str(_V2_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_V2_ROOT))
from _paths import PERF_DB as _PERF_DB      # noqa: E402
PROJECT_DIR = str(_V2_ROOT)
PERF_DB = str(_PERF_DB)


def create_schema(conn):
    """Create all tables for the new trades pipeline."""
    cur = conn.cursor()

    # ── 1. TRADES TABLE ──────────────────────────────────────────────────────
    # Check if trades table already exists with different schema (from import_session.py)
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='trades'")
    existing_trades = cur.fetchone()

    if existing_trades:
        # Check if it has our new schema (session_id column)
        cur.execute("PRAGMA table_info(trades)")
        columns = [row[1] for row in cur.fetchall()]
        if 'session_id' not in columns:
            # Old schema from import_session.py — drop and recreate
            print("⚠️  Existing 'trades' table has old schema (from import_session.py). Dropping and recreating.")
            cur.execute("DROP TABLE trades")
            cur.execute("DROP TABLE IF EXISTS rule_violations")
            cur.execute("DROP TABLE IF EXISTS trade_patterns")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            trade_num INTEGER NOT NULL,
            entry_time TEXT NOT NULL,
            exit_time TEXT NOT NULL,
            direction TEXT NOT NULL CHECK (direction IN ('Long', 'Short')),
            entry_price REAL NOT NULL,
            exit_price REAL NOT NULL,
            qty INTEGER DEFAULT 1,
            ticks REAL,
            pnl_usd REAL,
            commission_usd REAL DEFAULT 5.16,
            exit_type TEXT CHECK (exit_type IN ('Target1', 'Stop1', 'Close', 'Stop', 'Entry')),
            duration_sec INTEGER,
            mae_usd REAL,
            mfe_usd REAL,
            grade TEXT CHECK (grade IN ('', 'A+', 'A', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F')),
            rules_followed TEXT,
            rules_violated TEXT,
            pattern_tags TEXT,
            notes TEXT,
            potential_ticks_2min REAL,
            potential_pnl_2min REAL,
            max_adverse_2min REAL,
            exit_timing_quality TEXT CHECK (exit_timing_quality IN ('early', 'just_right', 'late', 'choppy', 'neutral')),
            confidence REAL,
            created_at TEXT DEFAULT (datetime('now')),
            UNIQUE(session_id, trade_num)
        )
    """)

    # ── 2. RULE VIOLATIONS ───────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rule_violations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trade_id INTEGER NOT NULL REFERENCES trades(id),
            rule_id TEXT NOT NULL,
            severity TEXT CHECK (severity IN ('critical', 'major', 'minor')),
            cost_usd REAL,
            context TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # ── 3. TRADE PATTERNS ────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS trade_patterns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trade_id INTEGER NOT NULL REFERENCES trades(id),
            pattern_name TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # ── 4. SESSIONS TABLE (extended) ─────────────────────────────────────────
    # Check if sessions table already exists (from create_perf_db.py)
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
    existing = cur.fetchone()

    if existing:
        # Add new columns if they don't exist
        cur.execute("PRAGMA table_info(sessions)")
        columns = [row[1] for row in cur.fetchall()]

        # SQLite ALTER TABLE doesn't support non-constant defaults like datetime('now')
        # So we use plain TEXT without default for updated_at, and handle it in code
        new_columns = {
            'session_date': 'TEXT',
            'instrument': 'TEXT',
            'total_trades': 'INTEGER DEFAULT 0',
            'wins': 'INTEGER DEFAULT 0',
            'losses': 'INTEGER DEFAULT 0',
            'win_rate': 'REAL',
            'net_pnl': 'REAL',
            'gross_profit': 'REAL',
            'gross_loss': 'REAL',
            'profit_factor': 'REAL',
            'avg_win': 'REAL',
            'avg_loss': 'REAL',
            'largest_win': 'REAL',
            'largest_loss': 'REAL',
            'total_violations': 'INTEGER DEFAULT 0',
            'total_violation_cost': 'REAL DEFAULT 0',
            'avg_exit_timing_quality': 'TEXT',
            'grade_distribution': 'TEXT',
            'violation_summary': 'TEXT',
            'pattern_summary': 'TEXT',
            'phase_breakdown': 'TEXT',
            'presession_text': 'TEXT',
            'lessons_text': 'TEXT',
            'updated_at': 'TEXT',
        }

        for col_name, col_type in new_columns.items():
            if col_name not in columns:
                cur.execute(f"ALTER TABLE sessions ADD COLUMN {col_name} {col_type}")
    else:
        # Create fresh sessions table — shape MUST match commit_trades writer
        # (session_name UNIQUE + extended cols, as in live perf.db; BUILD_LOG 39
        # fixed the old session_id-PK shape that commit could never insert into).
        cur.execute("""
            CREATE TABLE sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_name TEXT UNIQUE,
                session_date TEXT,
                instrument TEXT,
                total_trades INTEGER DEFAULT 0,
                session_duration TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                win_rate REAL,
                net_pnl REAL,
                gross_profit REAL,
                gross_loss REAL,
                profit_factor REAL,
                avg_win REAL,
                avg_loss REAL,
                largest_win REAL,
                largest_loss REAL,
                total_violations INTEGER DEFAULT 0,
                total_violation_cost REAL DEFAULT 0,
                avg_exit_timing_quality TEXT,
                grade_distribution TEXT,
                violation_summary TEXT,
                pattern_summary TEXT,
                phase_breakdown TEXT,
                presession_text TEXT,
                lessons_text TEXT,
                updated_at TEXT
            )
        """)

    # ── INDEXES ──────────────────────────────────────────────────────────────
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trades_session ON trades(session_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trades_entry_time ON trades(entry_time)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trades_direction ON trades(direction)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trades_grade ON trades(grade)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_rule_violations_trade ON rule_violations(trade_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_rule_violations_rule ON rule_violations(rule_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trade_patterns_trade ON trade_patterns(trade_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trade_patterns_pattern ON trade_patterns(pattern_name)")

    # Only create sessions index if session_date column exists
    cur.execute("PRAGMA table_info(sessions)")
    cols = [row[1] for row in cur.fetchall()]
    if 'session_date' in cols:
        cur.execute("CREATE INDEX IF NOT EXISTS idx_sessions_date ON sessions(session_date)")

    # Step 9 zones (session_blocks/lessons/unclassified_blocks) — DDL lives in leaf
    _here = Path(__file__).resolve().parent
    if str(_here) not in sys.path:
        sys.path.insert(0, str(_here))
    import commit_trades as _block_leaf  # noqa: E402
    _block_leaf.create_block_schema(conn)

    conn.commit()
    print(f"✅ Schema created/updated in {PERF_DB}")


def main():
    os.makedirs(os.path.dirname(PERF_DB), exist_ok=True)
    conn = sqlite3.connect(PERF_DB)
    create_schema(conn)
    conn.close()


if __name__ == '__main__':
    main()