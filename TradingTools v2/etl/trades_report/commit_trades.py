"""
Commit reviewed trades to perf.db.

Reads a reviewed_trades.json file (produced by review_trades.py or
migrate_index_md.py) and writes trades, rule violations, patterns, and
session metadata into the SQLite performance database.

Usage:
    python commit_trades.py reviewed_trades.json
    python commit_trades.py reviewed_trades.json --replace  # overwrite existing session
"""
import json
import os
import sys
import sqlite3
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402

# ── Paths ────────────────────────────────────────────────────────────────────
# P1.2: hops from this directory (etl/trades_report) used to be counted with
# dirname(dirname(SCRIPT_DIR)) which lands on 'TradingTools v2' and then appended
# 'data' -> TradingTools v2/data/perf.db (DEAD: the DB lives in data/duckdb/).
# All paths now come from _paths.py, the single reader for the v2 tree.
import pathlib as _pl
_HERE = _pl.Path(__file__).resolve()
_V2_ROOT = _HERE.parents[2]          # etl/trades_report -> etl -> TradingTools v2
if str(_V2_ROOT) not in sys.path:
    sys.path.insert(0, str(_V2_ROOT))
from _paths import PERF_DB as _PERF_DB      # noqa: E402
PERF_DB = str(_PERF_DB)

# ── Violation severity lookup (from config.yaml) ─────────────────────────────
VIOLATION_SEVERITY = {
    # Critical
    'R-ENTRY-01': 'critical', 'R-ENTRY-03': 'critical', 'R-ENTRY-07': 'critical',
    'R-MISTAKE-02': 'critical', 'R-MISTAKE-03': 'critical',
    # Major
    'R-ENTRY-02': 'major', 'R-ENTRY-04': 'major', 'R-ENTRY-05': 'major',
    'R-ENTRY-06': 'major', 'R-MGMT-01': 'major', 'R-MGMT-03': 'major',
    'R-MGMT-04': 'major', 'R-MGMT-06': 'major',
    # Minor
    'R-MGMT-02': 'minor', 'R-MGMT-05': 'minor',
    'R-LIQ-01': 'minor', 'R-LIQ-02': 'minor', 'R-LIQ-03': 'minor',
    'R-LIQ-04': 'minor', 'R-LIQ-05': 'minor', 'R-LIQ-06': 'minor',
    'R-LIQ-07': 'minor',
    'R-SESSION-01': 'minor', 'R-SESSION-02': 'minor', 'R-SESSION-03': 'minor',
}

# Violation cost multipliers (from config.yaml)
VIOLATION_COST_MULTIPLIER = {
    'critical': 1.0,
    'major': 0.75,
    'minor': 0.5,
}


def get_severity(rule_id):
    """Look up severity for a rule ID, defaulting to 'minor'."""
    return VIOLATION_SEVERITY.get(rule_id, 'minor')


def calculate_violation_cost(trade, rule_id, severity):
    """Calculate attributed cost for a rule violation.

    Entry violations: cost = MAE * severity_multiplier
    Management violations: cost = |pnl| * severity_multiplier
    Mistake violations: cost = |pnl| * severity_multiplier
    """
    multiplier = VIOLATION_COST_MULTIPLIER.get(severity, 0.5)
    mae = abs(trade.get('mae_usd', 0))
    pnl = abs(trade.get('pnl_usd', 0))

    # Entry rules use MAE, management/mistake rules use P&L
    if rule_id.startswith('R-ENTRY'):
        return round(mae * multiplier, 2)
    else:
        return round(pnl * multiplier, 2)


def parse_json_list(val):
    """Parse a JSON array string or list into a Python list."""
    if val is None:
        return []
    if isinstance(val, list):
        return val
    if isinstance(val, str):
        try:
            parsed = json.loads(val)
            return parsed if isinstance(parsed, list) else [parsed]
        except (json.JSONDecodeError, ValueError):
            # Comma-separated fallback
            return [v.strip() for v in val.split(',') if v.strip()]
    return []


def commit_trades(trades, conn, replace=False):
    """Insert trades, violations, and patterns into perf.db.

    Args:
        trades: List of trade dicts (from reviewed_trades.json)
        conn: SQLite connection to perf.db
        replace: If True, delete existing trades for the same session_id first
    """
    cur = conn.cursor()

    # Collect all session_ids for batch session update
    session_ids = set()

    for trade in trades:
        session_id = trade['session_id']
        trade_num = trade['trade_num']
        session_ids.add(session_id)

        # Handle replace mode
        if replace:
            cur.execute("DELETE FROM trades WHERE session_id = ? AND trade_num = ?",
                        (session_id, trade_num))

        # ── Insert into trades table ──────────────────────────────────────
        cur.execute("""
            INSERT OR REPLACE INTO trades (
                session_id, trade_num, entry_time, exit_time, direction,
                entry_price, exit_price, qty, ticks, pnl_usd, commission_usd,
                exit_type, duration_sec, mae_usd, mfe_usd, grade,
                rules_followed, rules_violated, pattern_tags, notes,
                potential_ticks_2min, potential_pnl_2min, max_adverse_2min,
                exit_timing_quality, confidence, created_at
            ) VALUES (
                :session_id, :trade_num, :entry_time, :exit_time, :direction,
                :entry_price, :exit_price, :qty, :ticks, :pnl_usd, :commission_usd,
                :exit_type, :duration_sec, :mae_usd, :mfe_usd, :grade,
                :rules_followed, :rules_violated, :pattern_tags, :notes,
                :potential_ticks_2min, :potential_pnl_2min, :max_adverse_2min,
                :exit_timing_quality, :confidence, :created_at
            )
        """, {
            'session_id': session_id,
            'trade_num': trade_num,
            'entry_time': trade.get('entry_time', ''),
            'exit_time': trade.get('exit_time', ''),
            'direction': trade.get('direction', ''),
            'entry_price': trade.get('entry_price'),
            'exit_price': trade.get('exit_price'),
            'qty': trade.get('qty', 1),
            'ticks': trade.get('ticks'),
            'pnl_usd': trade.get('pnl_usd'),
            'commission_usd': trade.get('commission_usd', 5.16),
            'exit_type': trade.get('exit_type', ''),
            'duration_sec': trade.get('duration_sec'),
            'mae_usd': trade.get('mae_usd'),
            'mfe_usd': trade.get('mfe_usd'),
            'grade': trade.get('grade'),
            'rules_followed': json.dumps(parse_json_list(trade.get('rules_followed'))) if trade.get('rules_followed') else None,
            'rules_violated': json.dumps(parse_json_list(trade.get('rules_violated'))) if trade.get('rules_violated') else None,
            'pattern_tags': json.dumps(parse_json_list(trade.get('pattern_tags'))) if trade.get('pattern_tags') else None,
            'notes': trade.get('notes', ''),
            'potential_ticks_2min': trade.get('potential_ticks_2min'),
            'potential_pnl_2min': trade.get('potential_pnl_2min'),
            'max_adverse_2min': trade.get('max_adverse_2min'),
            'exit_timing_quality': trade.get('exit_timing_quality'),
            'confidence': trade.get('confidence'),
            'created_at': datetime.now().isoformat(),
        })

        trade_id = cur.lastrowid

        # ── Insert rule violations (normalized) ──────────────────────────
        rules_violated = parse_json_list(trade.get('rules_violated'))
        for rule_id in rules_violated:
            severity = get_severity(rule_id)
            cost = calculate_violation_cost(trade, rule_id, severity)
            context = json.dumps({
                'mae_usd': trade.get('mae_usd'),
                'mfe_usd': trade.get('mfe_usd'),
                'pnl_usd': trade.get('pnl_usd'),
                'exit_type': trade.get('exit_type'),
            })
            cur.execute("""
                INSERT INTO rule_violations (trade_id, rule_id, severity, cost_usd, context)
                VALUES (?, ?, ?, ?, ?)
            """, (trade_id, rule_id, severity, cost, context))

        # ── Insert trade patterns (normalized) ───────────────────────────
        pattern_tags = parse_json_list(trade.get('pattern_tags'))
        for pattern in pattern_tags:
            cur.execute("""
                INSERT INTO trade_patterns (trade_id, pattern_name)
                VALUES (?, ?)
            """, (trade_id, pattern))

    # ── Update sessions table (basic metadata) ───────────────────────────────
    for session_id in session_ids:
        session_trades = [t for t in trades if t['session_id'] == session_id]
        total = len(session_trades)
        wins = sum(1 for t in session_trades if t.get('pnl_usd', 0) > 0)
        losses = total - wins
        net_pnl = round(sum(t.get('pnl_usd', 0) for t in session_trades), 2)

        # Extract date and instrument from session_id
        parts = session_id.split('_')
        session_date = parts[0] if parts else ''
        instrument = parts[1] if len(parts) > 1 else 'NQ'

        # Delete existing session (if any) then insert fresh
        # (ON CONFLICT doesn't work without UNIQUE constraint on session_name)
        cur.execute("DELETE FROM sessions WHERE session_name = ?", (session_id,))
        cur.execute("""
            INSERT INTO sessions (
                session_name, session_date, instrument, total_trades,
                wins, losses, net_pnl, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id, session_date, instrument, total,
            wins, losses, net_pnl,
            datetime.now().isoformat(), datetime.now().isoformat()
        ))

    conn.commit()
    return len(trades)


def create_block_schema(conn):
    """Step 9 zones (owner 2026-12-12): unified blocks + future lessons/unclassified.

    Flexible by design: queried fields are columns, everything else rides in
    `payload` JSON (full source dict) with `schema_version`, so new features
    add payload keys without DDL. Safe to run repeatedly (IF NOT EXISTS).
    """
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS session_blocks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            block_seq INTEGER,
            claim_seq INTEGER,
            kind TEXT NOT NULL CHECK (kind IN ('prediction', 'observation')),
            status TEXT,
            status_note TEXT,
            lock_start TEXT,
            lock_end TEXT,
            window_section TEXT,
            window_label TEXT,
            prediction TEXT,
            user_read TEXT,
            locked_read TEXT,
            interpretation TEXT,
            rationale TEXT,
            key_levels TEXT,
            scenario TEXT,
            risk_plan TEXT,
            rules_checked TEXT,
            outcome TEXT,
            expected_count INTEGER,
            trade_ids TEXT,
            payload TEXT,
            schema_version INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            kind TEXT,
            rule_ids TEXT,
            text TEXT,
            source_block_seq INTEGER,
            payload TEXT,
            schema_version INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS unclassified_blocks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            fingerprint TEXT,
            heading TEXT,
            content TEXT,
            reason TEXT,
            payload TEXT,
            schema_version INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_blocks_session ON session_blocks(session_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_blocks_kind ON session_blocks(session_id, kind)")
    # Temp text-bundle columns on sessions (owner 2026-12-12): presession/lessons
    # have no producer/template yet — bundles of text ride here until the rules
    # re-organisation gives them structured homes. NULL until a producer lands.
    cols = [r[1] for r in cur.execute("PRAGMA table_info(sessions)")]
    if cols:
        for col in ("presession_text", "lessons_text"):
            if col not in cols:
                cur.execute("ALTER TABLE sessions ADD COLUMN %s TEXT" % col)
    conn.commit()


def commit_blocks(blocks, conn, session_id, replace=True):
    """Insert unified prediction/observation blocks for one session. Returns count.

    `blocks` are prepared dicts (see stages/commit.py): kind/status/lock/window
    section+label/text fields/trade_ids(list)/claim_seq/block_seq/payload(dict).
    Replace mode deletes the session's blocks first (idempotent recommit).
    """
    create_block_schema(conn)
    cur = conn.cursor()
    if replace:
        cur.execute("DELETE FROM session_blocks WHERE session_id = ?", (session_id,))
    for b in blocks:
        cur.execute("""
            INSERT INTO session_blocks (
                session_id, block_seq, claim_seq, kind, status, status_note,
                lock_start, lock_end, window_section, window_label,
                prediction, user_read, locked_read, interpretation, rationale,
                key_levels, scenario, risk_plan, rules_checked, outcome,
                expected_count, trade_ids, payload, schema_version
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, (
            session_id,
            b.get("block_seq"), b.get("claim_seq"), b.get("kind"),
            b.get("status"), b.get("status_note"),
            b.get("lock_start"), b.get("lock_end"),
            b.get("window_section"), b.get("window_label"),
            b.get("prediction"), b.get("user_read"), b.get("locked_read"),
            b.get("interpretation"), b.get("rationale"), b.get("key_levels"),
            b.get("scenario"), b.get("risk_plan"), b.get("rules_checked"),
            b.get("outcome"), b.get("expected_count"),
            json.dumps(b.get("trade_ids") or []) if b.get("trade_ids") is not None else None,
            json.dumps(b.get("payload") or {}, sort_keys=True, default=str),
        ))
    conn.commit()
    return len(blocks)


_METRICS_DDL = (
    "CREATE TABLE IF NOT EXISTS metrics ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER NOT NULL UNIQUE REFERENCES sessions(id), "
    "total_pnl REAL, win_rate REAL, gross_wins REAL, gross_losses REAL, avg_win REAL, avg_loss REAL, "
    "profit_factor REAL, max_drawdown REAL, largest_winner REAL, largest_loser REAL, "
    "long_count INTEGER, long_wr REAL, long_pnl REAL, long_mfe_mae REAL, "
    "short_count INTEGER, short_wr REAL, short_pnl REAL, short_mfe_mae REAL, "
    "target1_count INTEGER, target1_pnl REAL, target1_wr REAL, "
    "stop1_count INTEGER, stop1_pnl REAL, stop1_wr REAL, "
    "close_count INTEGER, close_pnl REAL, close_wr REAL, "
    "manual_close_rate REAL, manual_close_bleed REAL, revenge_clusters INTEGER, "
    "revenge_cluster_loss REAL, big_losers_500 INTEGER, fast_trades_30s INTEGER, "
    "fast_trades_pnl REAL, swing_capture_rate REAL, median_etd REAL, avg_etd REAL, "
    "sharpe_ratio REAL, sortino_ratio REAL, expectancy_dollar REAL, expectancy_r REAL, "
    "max_win_streak INTEGER, max_loss_streak INTEGER, win_loss_streaks TEXT, "
    "pnl_by_time_bucket TEXT, equity_curve TEXT, profit_target_hit_rate REAL, "
    "mae_blowout_count INTEGER, mae_blowout_cost REAL, "
    "long_avg_win REAL, long_avg_loss REAL, long_profit_factor REAL, "
    "short_avg_win REAL, short_avg_loss REAL, short_profit_factor REAL, "
    "exit_type_dist TEXT, pnl_histogram TEXT, first_hour_pnl REAL, first_hour_trades INTEGER, "
    "revenge_trades_count INTEGER, revenge_trades_pnl REAL, trades_json TEXT, "
    "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, calmar_ratio REAL, recovery_factor REAL)"
)
_DAILY_DDL = (
    "CREATE TABLE IF NOT EXISTS daily_sessions ("
    "session_date DATE PRIMARY KEY, instrument TEXT DEFAULT 'NQ', "
    "overnight_high REAL, overnight_low REAL, overnight_midpoint REAL, overnight_range_ticks REAL, "
    "prev_session_high REAL, prev_session_low REAL, vwap_at_open REAL, price_at_open REAL, "
    "ticks_from_midpoint REAL, regime_at_open TEXT, adx_at_open REAL, "
    "resistance_1 REAL, resistance_2 REAL, support_1 REAL, support_2 REAL, "
    "session_pnl REAL, win_rate REAL, long_pnl REAL, short_pnl REAL, "
    "mae_mfe_long REAL, mae_mfe_short REAL, biggest_mistake TEXT, keep_doing TEXT, fix_this TEXT, "
    "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
)


def create_metrics_schema(conn):
    """Step 9 metrics zones (BUILD_LOG 48): metrics + daily_sessions DDL (copied from live schema)."""
    cur = conn.cursor()
    cur.execute(_METRICS_DDL)
    cur.execute(_DAILY_DDL)
    conn.commit()


def commit_metrics(trades, conn, session_name, session_date, replace=True):
    """Compute + store session metrics/daily rows from canonical trade dicts. Returns (metrics, daily) counts.

    Uses session_aggregator.calculate_session_metrics (violations/patterns empty until
    review fields land). metrics.session_id is the INTEGER sessions.id FK — the sessions
    row must already exist (commit_trades ran first); missing row -> (0, 0), never invented.
    daily presession cols stay NULL until cluster A producers land.
    """
    from session_aggregator import calculate_session_metrics  # noqa: E402  (same dir, path anchored by stages)
    create_metrics_schema(conn)
    sid_row = conn.execute("SELECT id FROM sessions WHERE session_name = ?",
                           (session_name,)).fetchone()
    if sid_row is None:
        return (0, 0)
    sid = sid_row[0]
    m = calculate_session_metrics(trades, [], [])
    total = int(m.get("total_trades") or 0)
    net = float(m.get("net_pnl") or 0.0)
    if replace:
        conn.execute("DELETE FROM metrics WHERE session_id = ?", (sid,))
    conn.execute("""
        INSERT INTO metrics (session_id, total_pnl, win_rate, gross_wins, gross_losses,
            avg_win, avg_loss, profit_factor, largest_winner, largest_loser,
            sharpe_ratio, expectancy_dollar, median_etd, avg_etd, trades_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (sid, net, m.get("win_rate"), m.get("gross_profit"), m.get("gross_loss"),
          m.get("avg_win"), m.get("avg_loss"), m.get("profit_factor"),
          m.get("largest_win"), m.get("largest_loss"), m.get("sharpe_ratio"),
          (net / total) if total else None, m.get("median_duration_sec"),
          m.get("avg_duration_sec"), json.dumps(trades, sort_keys=True, default=str)))

    def _dir_pnl(d):
        return round(sum((t.get("pnl_usd") or 0.0) for t in trades if t.get("direction") == d), 2)

    def _dir_mm(d):
        ts = [t for t in trades if t.get("direction") == d]
        if not ts:
            return None
        return json.dumps({
            "mae": round(sum((t.get("mae_usd") or 0.0) for t in ts) / len(ts), 2),
            "mfe": round(sum((t.get("mfe_usd") or 0.0) for t in ts) / len(ts), 2),
        }, sort_keys=True)

    wins = sum(1 for t in trades if (t.get("pnl_usd") or 0.0) > 0)
    conn.execute("""
        INSERT OR REPLACE INTO daily_sessions
            (session_date, instrument, session_pnl, win_rate, long_pnl, short_pnl,
             mae_mfe_long, mae_mfe_short, updated_at)
        VALUES (?, 'NQ', ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (session_date, round(net, 2), (100.0 * wins / len(trades)) if trades else None,
          _dir_pnl("Long"), _dir_pnl("Short"), _dir_mm("Long"), _dir_mm("Short")))
    conn.commit()
    return (1, 1)


def commit_unclassified(rows, conn, session_id, replace=True):
    """Insert routed unclassified blocks (append-stubs etc.) for one session. Returns count.

    Rows are loader dicts: fingerprint/heading/content/reason/payload(dict).
    Replace mode deletes the session's unclassified rows first (idempotent).
    """
    create_block_schema(conn)
    cur = conn.cursor()
    if replace:
        cur.execute("DELETE FROM unclassified_blocks WHERE session_id = ?", (session_id,))
    for row in rows:
        payload = row.get("payload")
        if not isinstance(payload, dict):
            payload = {k: v for k, v in row.items()
                       if k not in ("fingerprint", "heading", "content", "reason")}
        cur.execute("""
            INSERT INTO unclassified_blocks (
                session_id, fingerprint, heading, content, reason, payload, schema_version
            ) VALUES (?, ?, ?, ?, ?, ?, 1)
        """, (
            session_id,
            row.get("fingerprint"),
            row.get("heading"),
            row.get("content"),
            row.get("reason"),
            json.dumps(payload, sort_keys=True, default=str),
        ))
    conn.commit()
    return len(rows)


def main():
    if len(sys.argv) < 2:
        print("Usage: python commit_trades.py <reviewed_trades.json> [--replace]")
        sys.exit(1)

    filepath = sys.argv[1]
    replace = '--replace' in sys.argv

    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        sys.exit(1)

    with open(filepath, 'r') as f:
        trades = json.load(f)

    print(f"📂 Loading {len(trades)} trades from {os.path.basename(filepath)}")

    conn = sqlite3.connect(PERF_DB)
    count = commit_trades(trades, conn, replace=replace)
    conn.close()

    print(f"✅ Committed {count} trades to perf.db")

    # Print summary
    sessions = set(t['session_id'] for t in trades)
    for sid in sorted(sessions):
        session_trades = [t for t in trades if t['session_id'] == sid]
        total = len(session_trades)
        wins = sum(1 for t in session_trades if t.get('pnl_usd', 0) > 0)
        net = sum(t.get('pnl_usd', 0) for t in session_trades)
        print(f"   {sid}: {total} trades, {wins}W/{total-wins}L, ${net:+,.2f}")


if __name__ == '__main__':
    main()
