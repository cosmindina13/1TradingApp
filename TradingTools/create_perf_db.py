"""Create the central performance tracking database."""
import sqlite3, os

DB = os.path.join(os.path.dirname(__file__), 'data', 'perf.db')

conn = sqlite3.connect(DB)
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_name TEXT NOT NULL UNIQUE,
    session_date TEXT NOT NULL,
    instrument  TEXT NOT NULL DEFAULT 'NQ',
    total_trades INTEGER NOT NULL,
    session_duration TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS metrics (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  INTEGER NOT NULL UNIQUE REFERENCES sessions(id),

    -- Overall
    total_pnl       REAL,
    win_rate        REAL,
    gross_wins      REAL,
    gross_losses    REAL,
    avg_win         REAL,
    avg_loss        REAL,
    profit_factor   REAL,
    max_drawdown    REAL,
    largest_winner  REAL,
    largest_loser   REAL,

    -- Direction
    long_count      INTEGER,
    long_wr         REAL,
    long_pnl        REAL,
    long_mfe_mae    REAL,
    short_count     INTEGER,
    short_wr        REAL,
    short_pnl       REAL,
    short_mfe_mae   REAL,

    -- Exit breakdown
    target1_count   INTEGER,
    target1_pnl     REAL,
    target1_wr      REAL,
    stop1_count     INTEGER,
    stop1_pnl       REAL,
    stop1_wr        REAL,
    close_count     INTEGER,
    close_pnl       REAL,
    close_wr        REAL,

    -- Common mistakes
    manual_close_rate    REAL,
    manual_close_bleed   REAL,
    revenge_clusters     INTEGER,
    revenge_cluster_loss REAL,
    big_losers_500       INTEGER,
    fast_trades_30s      INTEGER,
    fast_trades_pnl      REAL,
    swing_capture_rate   REAL,

    -- Duration
    median_etd      REAL,
    avg_etd         REAL,

    -- Tier 1: Risk-adjusted returns
    sharpe_ratio    REAL,
    sortino_ratio   REAL,

    -- Tier 3: Calmar & Recovery (total_pnl / max_drawdown)
    calmar_ratio    REAL,
    recovery_factor REAL,

    -- Tier 1: Expectancy
    expectancy_dollar REAL,
    expectancy_r    REAL,

    -- Tier 1: Streaks
    max_win_streak  INTEGER,
    max_loss_streak INTEGER,
    win_loss_streaks TEXT,

    -- Tier 1: Time-based analysis
    pnl_by_time_bucket TEXT,
    equity_curve    TEXT,

    -- Tier 1: Trade quality rules
    profit_target_hit_rate REAL,
    mae_blowout_count INTEGER,
    mae_blowout_cost REAL,

    -- Tier 1: Direction breakdown (extended)
    long_avg_win    REAL,
    long_avg_loss   REAL,
    long_profit_factor REAL,
    short_avg_win   REAL,
    short_avg_loss  REAL,
    short_profit_factor REAL,

    -- Tier 2: Exit type distribution (JSON)
    exit_type_dist  TEXT,

    -- Tier 2: P&L distribution histogram (JSON)
    pnl_histogram   TEXT,

    -- Tier 2: First hour P&L
    first_hour_pnl  REAL,
    first_hour_trades INTEGER,

    -- Tier 2: Revenge trade detection
    revenge_trades_count INTEGER,
    revenge_trades_pnl REAL,

    -- All trade data as JSON for the HTML report detail
    trades_json     TEXT,

    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_metrics_session ON metrics(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_date  ON sessions(session_date);
""")

conn.commit()
conn.close()
print(f"✅ Created perf.db at {DB}")
