"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402
Session Queries — Database query functions for session and trade data.

All queries against perf.db for loading sessions, trades, and computing
session-level aggregations (grade distribution, rule violations, patterns).

Usage:
    from etl.trades_report.session_queries import load_sessions, load_session_trades
    
    sessions = load_sessions(db_path)
    trades = load_session_trades(db_path, session_id)
"""

import sqlite3
import pandas as pd
import json
from pathlib import Path
from typing import Optional, List, Dict, Any


# P1.2: parent.parent.parent from etl/trades_report lands on 'TradingTools v2'
# and then appends 'data' -> TradingTools v2/data/perf.db (DEAD: real DB is
# data/duckdb/perf.db). Derived from _paths.py instead.
import sys as _sys
_V2_ROOT = Path(__file__).resolve().parents[2]
if str(_V2_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_V2_ROOT))
from _paths import PERF_DB as _PERF_DB      # noqa: E402
PERF_DB = _PERF_DB


def get_connection():
    """Get a SQLite connection with row factory."""
    conn = sqlite3.connect(str(PERF_DB))
    conn.row_factory = sqlite3.Row
    return conn


# ── Session Loading ────────────────────────────────────────────────────────

def load_sessions(db_path: str = None, instrument_filter: str = "") -> pd.DataFrame:
    """
    Load sessions from perf.db with all metrics.
    
    Joins sessions table with metrics table for complete data.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    query = """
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
            -- Tier 1 metrics (from metrics table)
            m.sharpe_ratio, m.sortino_ratio, m.calmar_ratio, m.recovery_factor,
            m.expectancy_dollar, m.expectancy_r,
            m.max_win_streak, m.max_loss_streak, m.win_loss_streaks,
            m.pnl_by_time_bucket, m.equity_curve,
            m.profit_target_hit_rate, m.mae_blowout_count, m.mae_blowout_cost,
            m.long_avg_win, m.long_avg_loss, m.long_profit_factor,
            m.short_avg_win, m.short_avg_loss, m.short_profit_factor,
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
    """
    params = []

    if instrument_filter:
        query += " WHERE s.instrument = ?"
        params.append(instrument_filter)

    query += " ORDER BY s.session_date DESC, s.session_name DESC"

    sessions = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return sessions


def load_session_trades(db_path: str = None, session_id: str = None) -> pd.DataFrame:
    """
    Load all trades for a specific session from the trades table.
    
    Returns DataFrame with all trade columns.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    if session_id is None:
        return pd.DataFrame()
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    query = """
        SELECT * FROM trades 
        WHERE session_id = ? 
        ORDER BY trade_num ASC
    """
    
    trades = pd.read_sql_query(query, conn, params=[session_id])
    conn.close()
    return trades


def load_session_trades_by_name(db_path: str = None, session_name: str = None) -> pd.DataFrame:
    """Load trades for a session by session_name (e.g., '2026-07-27_NQ_0815')."""
    return load_session_trades(db_path, session_name)


# ── Aggregation Queries ────────────────────────────────────────────────────

def get_grade_distribution(db_path: str = None, session_id: str = None) -> Dict[str, int]:
    """
    Get grade distribution for a session.
    
    Returns dict like {'A+': 2, 'A': 3, 'B+': 1, ...}
    """
    if db_path is None:
        db_path = str(PERF_DB)
    if session_id is None:
        return {}
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    cur.execute("""
        SELECT grade, COUNT(*) as count
        FROM trades
        WHERE session_id = ?
        GROUP BY grade
    """, (session_id,))
    
    result = {row[0]: row[1] for row in cur.fetchall()}
    conn.close()
    return result


def get_rule_violation_summary(db_path: str = None, session_id: str = None) -> List[Dict[str, Any]]:
    """
    Get rule violation summary for a session.
    
    Returns list of dicts with rule_id, count, total_cost_usd.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    if session_id is None:
        return []
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    cur.execute("""
        SELECT rv.rule_id, COUNT(*) as violations, SUM(rv.cost_usd) as total_cost
        FROM rule_violations rv
        JOIN trades t ON rv.trade_id = t.id
        WHERE t.session_id = ?
        GROUP BY rv.rule_id
        ORDER BY total_cost DESC
    """, (session_id,))
    
    result = [
        {'rule_id': row[0], 'violations': row[1], 'total_cost_usd': round(row[2], 2)}
        for row in cur.fetchall()
    ]
    conn.close()
    return result


def get_pattern_summary(db_path: str = None, session_id: str = None) -> List[Dict[str, Any]]:
    """
    Get pattern tag summary for a session.
    
    Returns list of dicts with pattern_name, count.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    if session_id is None:
        return []
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    cur.execute("""
        SELECT tp.pattern_name, COUNT(*) as count
        FROM trade_patterns tp
        JOIN trades t ON tp.trade_id = t.id
        WHERE t.session_id = ?
        GROUP BY tp.pattern_name
        ORDER BY count DESC
    """, (session_id,))
    
    result = [
        {'pattern_name': row[0], 'count': row[1]}
        for row in cur.fetchall()
    ]
    conn.close()
    return result


def get_exit_type_distribution(db_path: str = None, session_id: str = None) -> List[Dict[str, Any]]:
    """
    Get exit type distribution for a session.
    
    Returns list of dicts with exit_type, count, total_pnl, win_rate.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    if session_id is None:
        return []
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            exit_type,
            COUNT(*) as count,
            SUM(pnl_usd) as total_pnl,
            SUM(CASE WHEN pnl_usd > 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as win_rate
        FROM trades
        WHERE session_id = ?
        GROUP BY exit_type
        ORDER BY count DESC
    """, (session_id,))
    
    result = [
        {
            'exit_type': row[0],
            'count': row[1],
            'total_pnl': round(row[2], 2),
            'win_rate': round(row[3], 1)
        }
        for row in cur.fetchall()
    ]
    conn.close()
    return result


def get_session_summary_stats(db_path: str = None, session_id: str = None) -> Dict[str, Any]:
    """
    Get comprehensive summary stats for a single session.
    
    Returns dict with all key metrics.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    if session_id is None:
        return {}
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    # Basic stats
    cur.execute("""
        SELECT 
            COUNT(*) as total_trades,
            SUM(CASE WHEN pnl_usd > 0 THEN 1 ELSE 0 END) as wins,
            SUM(CASE WHEN pnl_usd <= 0 THEN 1 ELSE 0 END) as losses,
            SUM(pnl_usd) as net_pnl,
            SUM(CASE WHEN pnl_usd > 0 THEN pnl_usd ELSE 0 END) as gross_wins,
            SUM(CASE WHEN pnl_usd <= 0 THEN pnl_usd ELSE 0 END) as gross_losses,
            AVG(CASE WHEN pnl_usd > 0 THEN pnl_usd END) as avg_win,
            AVG(CASE WHEN pnl_usd <= 0 THEN pnl_usd END) as avg_loss,
            MAX(pnl_usd) as largest_winner,
            MIN(pnl_usd) as largest_loser,
            AVG(mae_usd) as avg_mae,
            AVG(mfe_usd) as avg_mfe,
            AVG(duration_sec) as avg_duration_sec,
            MIN(entry_time) as session_start,
            MAX(exit_time) as session_end
        FROM trades
        WHERE session_id = ?
    """, (session_id,))
    
    row = cur.fetchone()
    if not row or row[0] == 0:
        conn.close()
        return {}
    
    total, wins, losses, net_pnl, gross_wins, gross_losses, avg_win, avg_loss, largest_win, largest_loss, avg_mae, avg_mfe, avg_duration, session_start, session_end = row
    
    win_rate = (wins / total * 100) if total > 0 else 0
    profit_factor = abs(gross_wins / gross_losses) if gross_losses != 0 else 999
    
    # Direction breakdown
    cur.execute("""
        SELECT 
            direction,
            COUNT(*) as count,
            SUM(pnl_usd) as pnl,
            SUM(CASE WHEN pnl_usd > 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as wr,
            AVG(CASE WHEN pnl_usd > 0 THEN pnl_usd END) as avg_win,
            AVG(CASE WHEN pnl_usd <= 0 THEN pnl_usd END) as avg_loss
        FROM trades
        WHERE session_id = ?
        GROUP BY direction
    """, (session_id,))
    
    direction_stats = {}
    for drow in cur.fetchall():
        direction_stats[drow[0]] = {
            'count': drow[1],
            'pnl': round(drow[2], 2),
            'wr': round(drow[3], 1),
            'avg_win': round(drow[4], 2) if drow[4] else 0,
            'avg_loss': round(drow[5], 2) if drow[5] else 0,
        }
    
    conn.close()
    
    return {
        'total_trades': total,
        'wins': wins,
        'losses': losses,
        'win_rate': round(win_rate, 1),
        'net_pnl': round(net_pnl, 2),
        'gross_wins': round(gross_wins, 2),
        'gross_losses': round(gross_losses, 2),
        'avg_win': round(avg_win, 2) if avg_win else 0,
        'avg_loss': round(avg_loss, 2) if avg_loss else 0,
        'profit_factor': round(profit_factor, 2),
        'largest_winner': round(largest_win, 2) if largest_win else 0,
        'largest_loser': round(largest_loss, 2) if largest_loss else 0,
        'avg_mae': round(avg_mae, 2) if avg_mae else 0,
        'avg_mfe': round(avg_mfe, 2) if avg_mfe else 0,
        'avg_duration_sec': round(avg_duration, 1) if avg_duration else 0,
        'session_start': session_start,
        'session_end': session_end,
        'direction': direction_stats,
    }


def get_all_sessions_summary(db_path: str = None) -> pd.DataFrame:
    """
    Get summary stats for all sessions in one query.
    
    Returns DataFrame with one row per session.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    
    conn = sqlite3.connect(db_path)
    
    query = """
        SELECT 
            s.session_name,
            s.session_date,
            s.instrument,
            s.total_trades,
            s.net_pnl,
            s.win_rate,
            s.profit_factor,
            s.max_drawdown,
            s.sharpe_ratio,
            s.expectancy_dollar,
            s.session_duration,
            s.grade_distribution,
            s.violation_summary,
            s.pattern_summary,
            s.phase_breakdown
        FROM sessions s
        ORDER BY s.session_date DESC, s.session_name DESC
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# ── Trade-Level Queries ──────────────────────────────────────────────────

def get_trades_for_sessions(db_path: str = None, session_ids: List[str] = None) -> pd.DataFrame:
    """
    Load trades for multiple sessions.
    
    If session_ids is None, loads all trades.
    """
    if db_path is None:
        db_path = str(PERF_DB)
    
    conn = sqlite3.connect(db_path)
    
    if session_ids:
        placeholders = ','.join(['?' for _ in session_ids])
        query = f"SELECT * FROM trades WHERE session_id IN ({placeholders}) ORDER BY session_id, trade_num"
        df = pd.read_sql_query(query, conn, params=session_ids)
    else:
        query = "SELECT * FROM trades ORDER BY session_id, trade_num"
        df = pd.read_sql_query(query, conn)
    
    conn.close()
    return df


def parse_json_column(value):
    """Safely parse JSON column from database."""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, list) else [parsed]
        except (json.JSONDecodeError, ValueError):
            return [v.strip() for v in value.split(',') if v.strip()]
    return []


# ── Convenience Functions ──────────────────────────────────────────────────

def load_session_full(db_path: str = None, session_name: str = None) -> Dict[str, Any]:
    """
    Load complete session data including trades, aggregations, and metadata.
    
    Returns dict with keys: session, trades, grade_distribution, 
    rule_violations, patterns, exit_types, summary_stats
    """
    if db_path is None:
        db_path = str(PERF_DB)
    if session_name is None:
        return {}
    
    # Load session metadata
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM sessions WHERE session_name = ?", (session_name,))
    session_row = cur.fetchone()
    conn.close()
    
    if not session_row:
        return {}
    
    session = dict(session_row)
    
    # Load all related data
    trades = load_session_trades(db_path, session_name)
    grade_dist = get_grade_distribution(db_path, session_name)
    violations = get_rule_violation_summary(db_path, session_name)
    patterns = get_pattern_summary(db_path, session_name)
    exit_types = get_exit_type_distribution(db_path, session_name)
    summary = get_session_summary_stats(db_path, session_name)
    
    return {
        'session': session,
        'trades': trades,
        'grade_distribution': grade_dist,
        'rule_violations': violations,
        'patterns': patterns,
        'exit_types': exit_types,
        'summary': summary,
    }