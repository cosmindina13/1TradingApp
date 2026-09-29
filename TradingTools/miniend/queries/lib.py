"""
Query Library - Reusable helpers for trading queries.
==========================================
Import these in your query scripts:
    from lib import get_session_trades, get_losing_trades, ...

Available helpers:
    get_session_trades(session_name, time_range_hours=None)
    get_losing_trades(trades)
    get_winning_trades(trades)
    add_time_spent_open(trades)
    get_consecutive_losses(trades)
    get_trade_summary(trades)
"""
import sqlite3
import json
import os
from datetime import datetime, timedelta

# PERF_DB is injected by the Query Lab at runtime
# Fallback to default path if not set
try:
    PERF_DB
except NameError:
    PERF_DB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                           'database', 'perf.db')


def get_session_trades(session_name, time_range_hours=None):
    """Get trades from a session, optionally filtered by time range.

    Args:
        session_name: Session name (e.g. 'NQ 07-24')
        time_range_hours: If set, only return trades from the last N hours

    Returns:
        List of trade dicts from the session's trades_json
    """
    conn = sqlite3.connect(PERF_DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("SELECT id FROM sessions WHERE session_name = ?", (session_name,))
    session = cur.fetchone()
    if not session:
        conn.close()
        return []

    cur.execute("SELECT trades_json FROM metrics WHERE session_id = ?", (session['id'],))
    row = cur.fetchone()
    conn.close()

    if not row or not row['trades_json']:
        return []

    trades = json.loads(row['trades_json'])

    if time_range_hours:
        entry_times = [datetime.strptime(t['entry_time'], '%Y-%m-%d %H:%M:%S')
                       for t in trades if t.get('entry_time')]
        if entry_times:
            cutoff = max(entry_times) - timedelta(hours=time_range_hours)
            trades = [t for t in trades
                      if datetime.strptime(t['entry_time'], '%Y-%m-%d %H:%M:%S') >= cutoff]

    return trades


def get_losing_trades(trades):
    """Filter to only losing trades (profit < 0)."""
    return [t for t in trades if t.get('profit', 0) < 0]


def get_winning_trades(trades):
    """Filter to only winning trades (profit > 0)."""
    return [t for t in trades if t.get('profit', 0) > 0]


def add_time_spent_open(trades):
    """Add time_spent_open (in seconds) to each trade."""
    for t in trades:
        entry_time = t.get('entry_time', '')
        exit_time = t.get('exit_time', '')
        t['time_spent_open'] = 0
        if entry_time and exit_time:
            try:
                entry_dt = datetime.strptime(entry_time, '%Y-%m-%d %H:%M:%S')
                exit_dt = datetime.strptime(exit_time, '%Y-%m-%d %H:%M:%S')
                t['time_spent_open'] = int((exit_dt - entry_dt).total_seconds())
            except Exception:
                pass
    return trades


def get_consecutive_losses(trades):
    """Find consecutive losing trade streaks.

    Returns:
        List of dicts: [{'streak_start': str, 'streak_length': int, 'total_loss': float, 'trade_indices': [int]}]
    """
    streaks = []
    current_streak = []

    for i, t in enumerate(trades):
        if t.get('profit', 0) < 0:
            current_streak.append(i)
        else:
            if len(current_streak) >= 2:  # Only count streaks of 2+ losses
                streaks.append({
                    'streak_start': trades[current_streak[0]].get('entry_time', ''),
                    'streak_length': len(current_streak),
                    'total_loss': sum(trades[j].get('profit', 0) for j in current_streak),
                    'trade_indices': current_streak,
                })
            current_streak = []

    # Handle streak at end of list
    if len(current_streak) >= 2:
        streaks.append({
            'streak_start': trades[current_streak[0]].get('entry_time', ''),
            'streak_length': len(current_streak),
            'total_loss': sum(trades[j].get('profit', 0) for j in current_streak),
            'trade_indices': current_streak,
        })

    return streaks


def get_trade_summary(trades):
    """Get summary statistics for a list of trades."""
    if not trades:
        return {'total_trades': 0, 'total_pnl': 0, 'win_rate': 0, 'avg_profit': 0}

    profits = [t.get('profit', 0) for t in trades]
    wins = [p for p in profits if p > 0]

    return {
        'total_trades': len(trades),
        'total_pnl': round(sum(profits), 2),
        'win_rate': round(len(wins) / len(trades) * 100, 1),
        'avg_profit': round(sum(profits) / len(trades), 2),
        'max_win': round(max(profits), 2) if profits else 0,
        'max_loss': round(min(profits), 2) if profits else 0,
    }
