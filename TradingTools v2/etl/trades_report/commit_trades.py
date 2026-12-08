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

# ── Paths ────────────────────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# DB path comes from miniend/_paths.py (canonical root, read in place) — 2 up.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _paths import PERF_DB as _PERF_DB  # noqa: E402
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
