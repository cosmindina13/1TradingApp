"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402
Aggregate session-level metrics from individual trades in perf.db.

Reads all trades from perf.db, groups by session_id, and calculates
comprehensive session-level metrics: P&L breakdown, win rate, profit
factor, violation costs, pattern distribution, grade distribution,
exit timing quality, and phase breakdown.

Usage:
    python session_aggregator.py                    # aggregate all sessions
    python session_aggregator.py --session 2026-08-04  # single session
"""
import json
import os
import sys
import sqlite3
from datetime import datetime
from collections import Counter, defaultdict

# ── Paths ────────────────────────────────────────────────────────────────────
# P1.2: dirname(dirname(SCRIPT_DIR)) from TradingTools v2/etl/trades_report
# resolves to 'TradingTools v2', so 'TradingTools v2/data/perf.db' is DEAD
# (the real DB is data/duckdb/perf.db). Derived from _paths.py instead.
import pathlib as _pl
_HERE = _pl.Path(__file__).resolve()
_V2_ROOT = _HERE.parents[2]
if str(_V2_ROOT) not in sys.path:
    sys.path.insert(0, str(_V2_ROOT))
from _paths import PERF_DB as _PERF_DB      # noqa: E402
SCRIPT_DIR = str(_HERE.parent)
PERF_DB = str(_PERF_DB)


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
            return [v.strip() for v in val.split(',') if v.strip()]
    return []


def calculate_session_metrics(trades, violations, patterns):
    """Calculate comprehensive session-level metrics from trade data.

    Args:
        trades: List of trade dicts with keys: pnl_usd, grade, exit_timing_quality,
                exit_type, direction, mae_usd, mfe_usd, duration_sec, rules_violated,
                pattern_tags
        violations: List of violation dicts with keys: rule_id, severity, cost_usd
        patterns: List of pattern names (strings)

    Returns:
        Dict of session metrics
    """
    total = len(trades)
    if total == 0:
        return {}

    # ── P&L metrics ──────────────────────────────────────────────────────
    pnls = [t['pnl_usd'] for t in trades if t['pnl_usd'] is not None]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]

    gross_profit = round(sum(wins), 2)
    gross_loss = round(abs(sum(losses)), 2)
    net_pnl = round(sum(pnls), 2)
    win_rate = round(len(wins) / total * 100, 1) if total > 0 else 0
    profit_factor = round(gross_profit / gross_loss, 2) if gross_loss > 0 else float('inf')
    avg_win = round(gross_profit / len(wins), 2) if wins else 0
    avg_loss = round(gross_loss / len(losses), 2) if losses else 0
    largest_win = round(max(wins), 2) if wins else 0
    largest_loss = round(min(losses), 2) if losses else 0

    # ── Violation metrics ────────────────────────────────────────────────
    total_violations = len(violations)
    total_violation_cost = round(sum(v['cost_usd'] for v in violations if v['cost_usd']), 2)

    # Violation summary: rule_id -> count
    violation_counter = Counter(v['rule_id'] for v in violations)
    violation_summary = dict(violation_counter)

    # ── Pattern metrics ──────────────────────────────────────────────────
    pattern_counter = Counter(patterns)
    pattern_summary = dict(pattern_counter)

    # ── Grade distribution ───────────────────────────────────────────────
    grade_counter = Counter(t['grade'] for t in trades if t.get('grade'))
    grade_distribution = dict(grade_counter)

    # ── Exit timing quality ──────────────────────────────────────────────
    timing_counter = Counter(t['exit_timing_quality'] for t in trades if t.get('exit_timing_quality'))
    avg_exit_timing_quality = timing_counter.most_common(1)[0][0] if timing_counter else 'unknown'

    # ── Phase breakdown (exit type distribution) ─────────────────────────
    exit_type_counter = Counter(t['exit_type'] for t in trades if t.get('exit_type'))
    phase_breakdown = dict(exit_type_counter)

    # ── Direction breakdown ──────────────────────────────────────────────
    direction_counter = Counter(t['direction'] for t in trades if t.get('direction'))

    # ── Duration metrics ─────────────────────────────────────────────────
    durations = [t['duration_sec'] for t in trades if t.get('duration_sec')]
    avg_duration = round(sum(durations) / len(durations), 1) if durations else 0
    median_duration = sorted(durations)[len(durations) // 2] if durations else 0

    # ── MAE/MFE metrics ──────────────────────────────────────────────────
    maes = [t['mae_usd'] for t in trades if t.get('mae_usd') is not None]
    mfes = [t['mfe_usd'] for t in trades if t.get('mfe_usd') is not None]
    avg_mae = round(sum(maes) / len(maes), 2) if maes else 0
    avg_mfe = round(sum(mfes) / len(mfes), 2) if mfes else 0

    # ── Sharpe ratio (simplified: mean/std of P&L) ───────────────────────
    if len(pnls) > 1:
        mean_pnl = sum(pnls) / len(pnls)
        variance = sum((p - mean_pnl) ** 2 for p in pnls) / len(pnls)
        std_pnl = variance ** 0.5
        sharpe_ratio = round(mean_pnl / std_pnl, 2) if std_pnl > 0 else 0
    else:
        sharpe_ratio = 0

    return {
        'total_trades': total,
        'wins': len(wins),
        'losses': len(losses),
        'win_rate': win_rate,
        'net_pnl': net_pnl,
        'gross_profit': gross_profit,
        'gross_loss': gross_loss,
        'profit_factor': profit_factor,
        'avg_win': avg_win,
        'avg_loss': avg_loss,
        'largest_win': largest_win,
        'largest_loss': largest_loss,
        'total_violations': total_violations,
        'total_violation_cost': total_violation_cost,
        'avg_exit_timing_quality': avg_exit_timing_quality,
        'grade_distribution': json.dumps(grade_distribution),
        'violation_summary': json.dumps(violation_summary),
        'pattern_summary': json.dumps(pattern_summary),
        'phase_breakdown': json.dumps(phase_breakdown),
        'direction_breakdown': json.dumps(dict(direction_counter)),
        'avg_duration_sec': avg_duration,
        'median_duration_sec': median_duration,
        'avg_mae_usd': avg_mae,
        'avg_mfe_usd': avg_mfe,
        'sharpe_ratio': sharpe_ratio,
        'updated_at': datetime.now().isoformat(),
    }


def aggregate_sessions(conn, session_filter=None):
    """Aggregate metrics for all sessions (or a single session) and update perf.db.

    Args:
        conn: SQLite connection to perf.db
        session_filter: If provided, only aggregate this session_id
    """
    cur = conn.cursor()

    # Get all session_ids
    if session_filter:
        cur.execute("SELECT DISTINCT session_id FROM trades WHERE session_id = ?", (session_filter,))
    else:
        cur.execute("SELECT DISTINCT session_id FROM trades")
    session_ids = [r[0] for r in cur.fetchall()]

    if not session_ids:
        print("⚠️  No trades found in perf.db")
        return 0

    updated = 0
    for session_id in session_ids:
        # Get all trades for this session
        cur.execute("""
            SELECT trade_num, pnl_usd, grade, exit_timing_quality, exit_type,
                   direction, mae_usd, mfe_usd, duration_sec, rules_violated,
                   pattern_tags
            FROM trades WHERE session_id = ?
            ORDER BY trade_num
        """, (session_id,))
        trade_rows = cur.fetchall()

        trades = []
        for row in trade_rows:
            trades.append({
                'trade_num': row[0],
                'pnl_usd': row[1],
                'grade': row[2],
                'exit_timing_quality': row[3],
                'exit_type': row[4],
                'direction': row[5],
                'mae_usd': row[6],
                'mfe_usd': row[7],
                'duration_sec': row[8],
                'rules_violated': parse_json_list(row[9]),
                'pattern_tags': parse_json_list(row[10]),
            })

        # Get violations for this session's trades
        cur.execute("""
            SELECT rv.rule_id, rv.severity, rv.cost_usd
            FROM rule_violations rv
            JOIN trades t ON rv.trade_id = t.id
            WHERE t.session_id = ?
        """, (session_id,))
        violations = [{'rule_id': r[0], 'severity': r[1], 'cost_usd': r[2]} for r in cur.fetchall()]

        # Get patterns for this session's trades
        cur.execute("""
            SELECT tp.pattern_name
            FROM trade_patterns tp
            JOIN trades t ON tp.trade_id = t.id
            WHERE t.session_id = ?
        """, (session_id,))
        patterns = [r[0] for r in cur.fetchall()]

        # Calculate metrics
        metrics = calculate_session_metrics(trades, violations, patterns)
        if not metrics:
            continue

        # Extract date and instrument from session_id
        parts = session_id.split('_')
        session_date = parts[0] if parts else ''
        instrument = parts[1] if len(parts) > 1 else 'NQ'

        # Update sessions table
        cur.execute("""
            UPDATE sessions SET
                session_date = ?,
                instrument = ?,
                total_trades = ?,
                wins = ?,
                losses = ?,
                win_rate = ?,
                net_pnl = ?,
                gross_profit = ?,
                gross_loss = ?,
                profit_factor = ?,
                avg_win = ?,
                avg_loss = ?,
                largest_win = ?,
                largest_loss = ?,
                total_violations = ?,
                total_violation_cost = ?,
                avg_exit_timing_quality = ?,
                grade_distribution = ?,
                violation_summary = ?,
                pattern_summary = ?,
                phase_breakdown = ?,
                updated_at = ?
            WHERE session_name = ?
        """, (
            session_date, instrument,
            metrics['total_trades'], metrics['wins'], metrics['losses'],
            metrics['win_rate'], metrics['net_pnl'],
            metrics['gross_profit'], metrics['gross_loss'],
            metrics['profit_factor'], metrics['avg_win'], metrics['avg_loss'],
            metrics['largest_win'], metrics['largest_loss'],
            metrics['total_violations'], metrics['total_violation_cost'],
            metrics['avg_exit_timing_quality'],
            metrics['grade_distribution'], metrics['violation_summary'],
            metrics['pattern_summary'], metrics['phase_breakdown'],
            metrics['updated_at'],
            session_id
        ))

        # If no row was updated, insert a new session
        if cur.rowcount == 0:
            cur.execute("""
                INSERT INTO sessions (
                    session_name, session_date, instrument, total_trades,
                    wins, losses, win_rate, net_pnl, gross_profit, gross_loss,
                    profit_factor, avg_win, avg_loss, largest_win, largest_loss,
                    total_violations, total_violation_cost, avg_exit_timing_quality,
                    grade_distribution, violation_summary, pattern_summary,
                    phase_breakdown, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, session_date, instrument,
                metrics['total_trades'], metrics['wins'], metrics['losses'],
                metrics['win_rate'], metrics['net_pnl'],
                metrics['gross_profit'], metrics['gross_loss'],
                metrics['profit_factor'], metrics['avg_win'], metrics['avg_loss'],
                metrics['largest_win'], metrics['largest_loss'],
                metrics['total_violations'], metrics['total_violation_cost'],
                metrics['avg_exit_timing_quality'],
                metrics['grade_distribution'], metrics['violation_summary'],
                metrics['pattern_summary'], metrics['phase_breakdown'],
                datetime.now().isoformat(), datetime.now().isoformat()
            ))

        updated += 1
        print(f"  ✅ {session_id}: {metrics['total_trades']} trades, "
              f"{metrics['wins']}W/{metrics['losses']}L, "
              f"WR={metrics['win_rate']}%, "
              f"P&L=${metrics['net_pnl']:+,.2f}, "
              f"PF={metrics['profit_factor']}, "
              f"Violations={metrics['total_violations']}, "
              f"Sharpe={metrics['sharpe_ratio']}")

    conn.commit()
    return updated


def main():
    session_filter = None
    if '--session' in sys.argv:
        idx = sys.argv.index('--session')
        if idx + 1 < len(sys.argv):
            session_filter = sys.argv[idx + 1]

    conn = sqlite3.connect(PERF_DB)

    if session_filter:
        print(f"📊 Aggregating session: {session_filter}")
    else:
        print(f"📊 Aggregating all sessions from perf.db...")

    count = aggregate_sessions(conn, session_filter)
    conn.close()

    print(f"\n✅ Updated {count} session(s) in perf.db")


if __name__ == '__main__':
    main()
