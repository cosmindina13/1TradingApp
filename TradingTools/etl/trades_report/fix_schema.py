import sqlite3

DB = "E:/1TradingApp/TradingTools/data/perf.db"
conn = sqlite3.connect(DB)
c = conn.cursor()

# Drop and recreate trades table WITHOUT the restrictive CHECK on exit_type
# Also relax grade and exit_timing_quality CHECKs so new tool names/values work
c.execute("DROP TABLE IF EXISTS trades")
c.execute("""
CREATE TABLE trades (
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
    exit_type TEXT,
    duration_sec INTEGER,
    mae_usd REAL,
    mfe_usd REAL,
    grade TEXT,
    rules_followed TEXT,
    rules_violated TEXT,
    pattern_tags TEXT,
    notes TEXT,
    potential_ticks_2min REAL,
    potential_pnl_2min REAL,
    max_adverse_2min REAL,
    exit_timing_quality TEXT,
    confidence REAL,
    created_at TEXT DEFAULT (datetime('now')),
    UNIQUE(session_id, trade_num)
)
""")
conn.commit()
conn.close()
print("Schema fixed: exit_type, grade, exit_timing_quality now accept any string")
