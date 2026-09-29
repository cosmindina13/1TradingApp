"""
Time Region Performance Integration
====================================
Correlates trade entry/exit times from perf.db with time-of-day region
profitability. This bridges the gap between the time-region analysis
(historicaldata.duckdb) and the trade performance tracking (perf.db).

Usage:
    from time_region_perf import analyze_perf_time_regions

    # Analyze which time regions are most profitable for trades
    results = analyze_perf_time_regions()
    # Returns a DataFrame with columns:
    #   region_name, start_time, end_time, total_pnl, trade_count,
    #   win_rate, avg_pnl, profit_factor
"""
import sqlite3
import json
import os
from pathlib import Path
from datetime import datetime
from collections import defaultdict

import pandas as pd

# ── Configuration ────────────────────────────────────────────────────

PROJECT_DIR = Path(__file__).resolve().parent.parent
PERF_DB = PROJECT_DIR / "data" / "perf.db"

# ── Default Time Regions ─────────────────────────────────────────────

DEFAULT_REGIONS = [
    ('07:00', '08:00', 'Morning Open'),
    ('08:00', '09:30', 'First Hour'),
    ('09:30', '10:30', 'Open Range'),
    ('10:30', '12:00', 'Mid Morning'),
    ('12:00', '13:00', 'Lunch'),
    ('13:00', '13:30', 'Early Afternoon'),
    ('13:30', '14:30', 'Afternoon'),
    ('14:30', '16:00', 'Close'),
]


def _parse_time(time_str):
    """Parse 'HH:MM' string to (hour, minute) tuple."""
    parts = time_str.split(':')
    return int(parts[0]), int(parts[1])


def _time_in_region(entry_time_str, region_start, region_end):
    """Check if a trade's entry time falls within a time region.

    Args:
        entry_time_str: e.g., '07/23/2026 08:45:30 AM'
        region_start: e.g., '08:00'
        region_end: e.g., '09:30'

    Returns True if entry_time is within [region_start, region_end).
    """
    try:
        entry = datetime.strptime(entry_time_str, '%m/%d/%Y %I:%M:%S %p')
        entry_minutes = entry.hour * 60 + entry.minute

        start_h, start_m = _parse_time(region_start)
        end_h, end_m = _parse_time(region_end)
        start_minutes = start_h * 60 + start_m
        end_minutes = end_h * 60 + end_m

        return start_minutes <= entry_minutes < end_minutes
    except Exception:
        return False


def load_perf_trades(db_path=None):
    """Load all trades from perf.db with session metadata.

    Returns a list of trade dicts, each with:
        session_name, session_date, instrument, profit, entry_time,
        exit_time, etd, mae, bars, market_position, exit_name
    """
    if db_path is None:
        db_path = str(PERF_DB)

    if not os.path.exists(db_path):
        print(f"perf.db not found at {db_path}")
        return []

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    query = """
        SELECT s.session_name, s.session_date, s.instrument,
               m.trades_json
        FROM sessions s
        LEFT JOIN metrics m ON m.session_id = s.id
        WHERE m.trades_json IS NOT NULL
    """
    rows = conn.execute(query).fetchall()
    conn.close()

    all_trades = []
    for row in rows:
        try:
            trades = json.loads(row['trades_json'])
        except (json.JSONDecodeError, TypeError):
            continue
        for t in trades:
            all_trades.append({
                'session_name': row['session_name'],
                'session_date': row['session_date'],
                'instrument': row['instrument'],
                'profit': t.get('profit', 0),
                'entry_time': t.get('entry_time', ''),
                'exit_time': t.get('exit_time', ''),
                'etd': t.get('etd', 0),
                'mae': t.get('mae', 0),
                'bars': t.get('bars', 0),
                'market_position': t.get('market_position', ''),
                'exit_name': t.get('exit_name', ''),
            })

    return all_trades


def analyze_perf_time_regions(db_path=None, regions=None):
    """Analyze trade performance by time-of-day region.

    Reads trades from perf.db, groups them by time region based on
    entry time, and calculates performance metrics for each region.

    Args:
        db_path: Path to perf.db (defaults to data/perf.db)
        regions: List of (start, end, name) tuples. Defaults to DEFAULT_REGIONS.

    Returns:
        pandas DataFrame with columns:
            region_name, start_time, end_time, total_pnl, trade_count,
            win_rate, avg_pnl, profit_factor, avg_etd, avg_bars
    """
    if regions is None:
        regions = DEFAULT_REGIONS

    trades = load_perf_trades(db_path)
    if not trades:
        return pd.DataFrame()

    # Group trades by region
    region_trades = defaultdict(list)
    for t in trades:
        entry_time = t.get('entry_time', '')
        if not entry_time:
            continue
        for start, end, name in regions:
            if _time_in_region(entry_time, start, end):
                region_trades[name].append(t)
                break  # A trade can only be in one region

    # Calculate metrics per region
    results = []
    for start, end, name in regions:
        region_trade_list = region_trades.get(name, [])
        count = len(region_trade_list)

        if count == 0:
            results.append({
                'region_name': name,
                'start_time': start,
                'end_time': end,
                'total_pnl': 0,
                'trade_count': 0,
                'win_rate': 0,
                'avg_pnl': 0,
                'profit_factor': 0,
                'avg_etd': 0,
                'avg_bars': 0,
            })
            continue

        profits = [t['profit'] for t in region_trade_list]
        wins = [p for p in profits if p > 0]
        losses = [p for p in profits if p <= 0]
        gross_wins = sum(wins)
        gross_losses = abs(sum(losses))

        results.append({
            'region_name': name,
            'start_time': start,
            'end_time': end,
            'total_pnl': round(sum(profits), 2),
            'trade_count': count,
            'win_rate': round(len(wins) / count * 100, 1) if count else 0,
            'avg_pnl': round(sum(profits) / count, 2) if count else 0,
            'profit_factor': round(gross_wins / gross_losses, 2) if gross_losses > 0 else 999,
            'avg_etd': round(sum(t['etd'] for t in region_trade_list) / count, 1) if count else 0,
            'avg_bars': round(sum(t['bars'] for t in region_trade_list) / count, 1) if count else 0,
        })

    return pd.DataFrame(results)


def get_best_trading_regions(db_path=None, regions=None, min_trades=3):
    """Get the most profitable time regions, filtered by minimum trade count.

    Returns a DataFrame sorted by total_pnl descending, filtered to
    regions with at least min_trades trades.
    """
    df = analyze_perf_time_regions(db_path, regions)
    if df.empty:
        return df
    return df[df['trade_count'] >= min_trades].sort_values('total_pnl', ascending=False)


# ─── CLI ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(
        description='Analyze trade performance by time-of-day region (from perf.db)'
    )
    parser.add_argument('--db', default=None, help='Path to perf.db')
    parser.add_argument('--min-trades', type=int, default=1,
                        help='Minimum trades per region to include (default: 1)')
    args = parser.parse_args()

    df = analyze_perf_time_regions(args.db)
    if df.empty:
        print("No trade data found in perf.db")
        print("   Run `python create_perf_db.py` and `python import_session.py` first.")
        exit(1)

    # Filter by min trades
    df = df[df['trade_count'] >= args.min_trades]

    print(f"\n{'='*70}")
    print("Time Region Performance (from perf.db)")
    print('='*70)

    # Format for display
    display_df = df[['region_name', 'start_time', 'end_time',
                     'total_pnl', 'trade_count', 'win_rate', 'avg_pnl',
                     'profit_factor', 'avg_etd', 'avg_bars']].copy()

    print(display_df.to_string(index=False, float_format=lambda x: f'{x:.2f}' if isinstance(x, float) else x))

    print(f"\n{'='*70}")
    print("Best Regions (by total P&L, min 3 trades)")
    print('='*70)

    best = get_best_trading_regions(args.db, min_trades=3)
    if not best.empty:
        print(best[['region_name', 'total_pnl', 'trade_count', 'win_rate', 'avg_pnl']].to_string(index=False))
    else:
        print("  No regions with 3+ trades found.")
