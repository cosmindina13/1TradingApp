"""
Data fetching layer for HTML report generation.
Extracted from generate_report.py — all SQL queries live here.

Updated to read from the `sessions` table directly (which now has full
session-level metrics from session_aggregator.py), with COALESCE fallback
to the legacy `metrics` table for backward compatibility.
"""
import sqlite3
import json
import os

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PERF_DB = os.path.join(PROJECT_DIR, 'data', 'perf.db')


def fetch_data():
    """
    Fetch all session + metrics data from perf.db.
    Returns a list of dicts (one per session).

    Reads from the `sessions` table (populated by session_aggregator.py)
    with COALESCE fallback to the legacy `metrics` table for fields
    that are only available there (long/short counts, exit type breakdowns, etc.).
    """
    conn = sqlite3.connect(PERF_DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT
            s.id as session_id,
            s.session_name,
            s.session_date,
            s.instrument,
            s.total_trades,
            s.session_duration,
            -- Core P&L metrics (from sessions table, fallback to metrics)
            COALESCE(s.net_pnl, m.total_pnl) as total_pnl,
            COALESCE(s.win_rate, m.win_rate) as win_rate,
            COALESCE(s.gross_profit, m.gross_wins) as gross_wins,
            COALESCE(s.gross_loss, m.gross_losses) as gross_losses,
            COALESCE(s.avg_win, m.avg_win) as avg_win,
            COALESCE(s.avg_loss, m.avg_loss) as avg_loss,
            COALESCE(s.profit_factor, m.profit_factor) as profit_factor,
            COALESCE(s.largest_win, m.largest_winner) as largest_winner,
            COALESCE(s.largest_loss, m.largest_loser) as largest_loser,
            -- Legacy metrics (only in metrics table)
            m.max_drawdown,
            m.long_count, m.long_wr, m.long_pnl, m.long_mfe_mae,
            m.short_count, m.short_wr, m.short_pnl, m.short_mfe_mae,
            m.target1_count, m.target1_pnl, m.target1_wr,
            m.stop1_count, m.stop1_pnl, m.stop1_wr,
            m.close_count, m.close_pnl, m.close_wr,
            m.manual_close_rate, m.manual_close_bleed,
            m.revenge_clusters, m.revenge_cluster_loss,
            m.big_losers_500, m.fast_trades_30s, m.fast_trades_pnl,
            m.swing_capture_rate, m.median_etd, m.avg_etd,
            m.trades_json,
            -- New session-level metrics (from sessions table)
            s.total_violations,
            s.total_violation_cost,
            s.avg_exit_timing_quality,
            s.grade_distribution,
            s.violation_summary,
            s.pattern_summary,
            s.phase_breakdown
        FROM sessions s
        LEFT JOIN metrics m ON m.session_id = s.id
        ORDER BY s.session_date DESC, s.session_name DESC
    """)
    sessions = [dict(r) for r in cur.fetchall()]

    # Parse trades_json for each session
    for s in sessions:
        if s['trades_json']:
            try:
                s['trades'] = json.loads(s['trades_json'])
            except:
                s['trades'] = []
        else:
            s['trades'] = []

        # Parse JSON fields from sessions table
        for field in ['grade_distribution', 'violation_summary', 'pattern_summary', 'phase_breakdown']:
            val = s.get(field)
            if val:
                try:
                    s[field] = json.loads(val)
                except (json.JSONDecodeError, TypeError):
                    s[field] = {}
            else:
                s[field] = {}

    conn.close()
    return sessions
