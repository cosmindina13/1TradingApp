"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402
Parse NinjaTrader Grid CSV export and enrich with bar data context.

Reads a NinjaTrader Grid CSV file, converts BST timestamps to UTC,
calculates derived metrics, and fetches 15-sec bar context for exit scanning.

Usage:
    python parse_grid_csv.py "NinjaTrader Grid 2026-08-04 11-37 PM.csv"
    python parse_grid_csv.py --latest  # auto-find latest CSV
    python parse_grid_csv.py --latest --output enriched_trades.json
"""
import csv
import json
import os
import sys
import glob
import re
from datetime import datetime, timedelta

# ── Paths ────────────────────────────────────────────────────────────────────
# P1.2: the "2 levels up = TradingTools" comment was written for the v1 tree.
# From TradingTools v2/etl/trades_report/ those hops reach 'TradingTools v2',
# so 'TradingTools v2/miniend/TradingWorkflow/Trading sessons' and
# 'TradingTools v2/data/perf.db' are both DEAD (CSV corpus is under
# data/raw/TradingWorkflow, DBs under data/duckdb/). Use _paths.py instead.
import pathlib as _pl
_HERE = _pl.Path(__file__).resolve()
_V2_ROOT = _HERE.parents[2]
if str(_V2_ROOT) not in sys.path:
    sys.path.insert(0, str(_V2_ROOT))
from _paths import (                                  # noqa: E402
    PERF_DB as _PERF_DB,
    REPLAY_DB as _REPLAY_DB,
    V2_TRADING_WORKFLOW_ROOT as _V2_TRADING_WORKFLOW_ROOT,
    V2_TRADING_SESSONS as _V2_TRADING_SESSONS,
    GRID_CSV_DIR as _GRID_CSV_DIR,
)
SCRIPT_DIR = str(_HERE.parent)
# CSV_DIR must point at a directory that ACTUALLY CONTAINS Grid CSVs.
# GRID_CSV_DIR is populated (Old TradingSessons, 6 CSVs); V2_TRADING_SESSONS is empty.
CSV_DIR = str(_GRID_CSV_DIR) if os.path.isdir(str(_GRID_CSV_DIR)) \
    else str(_V2_TRADING_SESSIONS) if os.path.isdir(str(_V2_TRADING_SESSIONS)) \
    else str(_V2_TRADING_WORKFLOW_ROOT)
PERF_DB = str(_PERF_DB)
REPLAY_DB = str(_REPLAY_DB)

# ── Config ───────────────────────────────────────────────────────────────────
UTC_OFFSET_HOURS = -1  # BST (UTC+1) → UTC
EXIT_SCAN_BARS = 8  # 2 minutes of 15-sec bars
TICKS_PER_POINT = 4  # NQ: 0.25 tick = 1 point, so 4 ticks per point


def clean_money(val):
    """Strip $ and commas from a money string and convert to float.
    Handles negative values in parentheses like '(615.16)'."""
    if val is None:
        return 0.0
    s = str(val).replace('$', '').replace(',', '').strip()
    # Handle negative values in parentheses: (615.16) → -615.16
    if s.startswith('(') and s.endswith(')'):
        s = '-' + s[1:-1]
    return float(s)


def parse_timestamp(ts_str):
    """Parse NinjaTrader timestamp like '7/28/2026 9:02:00 AM' and convert to UTC."""
    dt = datetime.strptime(ts_str.strip(), '%m/%d/%Y %I:%M:%S %p')
    # Convert BST to UTC (subtract 1 hour)
    dt_utc = dt + timedelta(hours=UTC_OFFSET_HOURS)
    return dt_utc


def extract_session_id(filename):
    """Extract session_id from filename like 'NinjaTrader Grid 2026-08-04 11-37 PM.csv'."""
    # Try to find date pattern YYYY-MM-DD
    m = re.search(r'(\d{4}-\d{2}-\d{2})', filename)
    if m:
        date_str = m.group(1)
        # Extract instrument from filename or default to NQ
        if 'NQ' in filename.upper():
            return f"{date_str}_NQ"
        return date_str
    return "unknown"


def parse_csv(filepath):
    """Parse a NinjaTrader Grid CSV file into a list of trade dicts."""
    trades = []
    filename = os.path.basename(filepath)
    session_id = extract_session_id(filename)

    with open(filepath, 'r', newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            trade = {
                'session_id': session_id,
                'trade_num': int(row['Trade number']),
                'instrument': row['Instrument'].split()[0],  # "NQ SEP26" → "NQ"
                'direction': row['Market pos.'].strip(),
                'qty': int(row['Qty']),
                'entry_price': float(row['Entry price']),
                'exit_price': float(row['Exit price']),
                'entry_time_bst': row['Entry time'],
                'exit_time_bst': row['Exit time'],
                'entry_name': row['Entry name'],
                'exit_name': row['Exit name'],
                'profit': clean_money(row['Profit']),
                'cum_net_profit': clean_money(row['Cum. net profit']),
                'commission': clean_money(row['Commission']),
                'clearing_fee': clean_money(row.get('Clearing Fee', '0')),
                'exchange_fee': clean_money(row.get('Exchange Fee', '0')),
                'ip_fee': clean_money(row.get('IP Fee', '0')),
                'nfa_fee': clean_money(row.get('NFA Fee', '0')),
                'mae': clean_money(row['MAE']),
                'mfe': clean_money(row['MFE']),
                'etd': clean_money(row['ETD']),
                'bars': int(row['Bars']),
            }

            # Convert timestamps to UTC
            trade['entry_time'] = parse_timestamp(trade['entry_time_bst']).isoformat()
            trade['exit_time'] = parse_timestamp(trade['exit_time_bst']).isoformat()

            # Calculate derived metrics
            direction = trade['direction']
            entry = trade['entry_price']
            exit_p = trade['exit_price']

            if direction == 'Long':
                trade['ticks'] = (exit_p - entry) * TICKS_PER_POINT
            else:
                trade['ticks'] = (entry - exit_p) * TICKS_PER_POINT

            trade['duration_sec'] = int(trade['etd'])
            trade['pnl_usd'] = trade['profit']
            trade['commission_usd'] = trade['commission']
            trade['exit_type'] = trade['exit_name']

            # MAE/MFE in dollars (already in $ from CSV)
            trade['mae_usd'] = trade['mae']
            trade['mfe_usd'] = trade['mfe']

            trades.append(trade)

    return trades


def fetch_bar_context(trade, conn):
    """Fetch 15-sec bar data around entry and post-exit for exit scan."""
    entry_time = trade['entry_time']
    exit_time = trade['exit_time']

    # Fetch bar at entry time
    entry_bar = conn.execute("""
        SELECT bucket, open, high, low, close, volume, delta, vwap
        FROM main.bars_15sec
        WHERE bucket <= ?
        ORDER BY bucket DESC
        LIMIT 1
    """, (entry_time,)).fetchone()

    if entry_bar:
        trade['entry_bar_bucket'] = entry_bar[0]
        trade['entry_bar_open'] = entry_bar[1]
        trade['entry_bar_high'] = entry_bar[2]
        trade['entry_bar_low'] = entry_bar[3]
        trade['entry_bar_close'] = entry_bar[4]
        trade['entry_bar_volume'] = entry_bar[5]
        trade['entry_bar_delta'] = entry_bar[6]
        trade['entry_bar_vwap'] = entry_bar[7]

    # Fetch bars for 2 minutes post-exit (8 × 15-sec bars)
    post_exit_bars = conn.execute("""
        SELECT bucket, open, high, low, close, volume, delta, vwap
        FROM main.bars_15sec
        WHERE bucket > ?
        ORDER BY bucket ASC
        LIMIT ?
    """, (exit_time, EXIT_SCAN_BARS)).fetchall()

    if post_exit_bars:
        # Calculate potential profit if held longer
        direction = trade['direction']
        exit_price = trade['exit_price']

        max_favorable = 0
        max_adverse = 0

        for bar in post_exit_bars:
            high = bar[2]
            low = bar[3]

            if direction == 'Long':
                favorable = high - exit_price
                adverse = exit_price - low
            else:
                favorable = exit_price - low
                adverse = high - exit_price

            max_favorable = max(max_favorable, favorable)
            max_adverse = max(max_adverse, adverse)

        trade['potential_ticks_2min'] = max_favorable * TICKS_PER_POINT
        trade['potential_pnl_2min'] = max_favorable * trade['qty'] * 5  # NQ: $5 per tick
        trade['max_adverse_2min'] = max_adverse * trade['qty'] * 5

        # Exit timing quality
        actual_ticks = abs(trade['ticks'])
        if max_favorable > 0:
            if actual_ticks >= max_favorable * 0.8:
                trade['exit_timing_quality'] = 'just_right'
            elif actual_ticks < max_favorable * 0.5:
                trade['exit_timing_quality'] = 'early'
            else:
                trade['exit_timing_quality'] = 'late'
        else:
            trade['exit_timing_quality'] = 'neutral'
    else:
        trade['potential_ticks_2min'] = 0
        trade['potential_pnl_2min'] = 0
        trade['max_adverse_2min'] = 0
        trade['exit_timing_quality'] = 'neutral'

    return trade


def find_latest_csv():
    """Find the latest NinjaTrader Grid CSV in the Trading sessons folder."""
    pattern = os.path.join(CSV_DIR, 'NinjaTrader Grid *.csv')
    files = glob.glob(pattern)
    if not files:
        # Also check Old TradingSessons
        old_pattern = os.path.join(CSV_DIR, '..', 'Old TradingSessons', 'NinjaTrader Grid *.csv')
        files = glob.glob(old_pattern)
    if not files:
        return None
    return max(files, key=os.path.getmtime)


def main():
    if len(sys.argv) > 1 and sys.argv[1] != '--latest':
        filepath = sys.argv[1]
    else:
        filepath = find_latest_csv()
        if not filepath:
            print("❌ No NinjaTrader Grid CSV found")
            print(f"   Looked in: {CSV_DIR}")
            sys.exit(1)

    print(f"📂 Parsing: {os.path.basename(filepath)}")

    # Parse CSV
    trades = parse_csv(filepath)
    print(f"📊 Parsed {len(trades)} trades")

    # Enrich with bar data
    try:
        import duckdb
        conn = duckdb.connect(REPLAY_DB)
        for trade in trades:
            fetch_bar_context(trade, conn)
        conn.close()
        print(f"📈 Enriched with 15-sec bar context")
    except Exception as e:
        print(f"⚠️  Bar data enrichment skipped: {e}")
        for trade in trades:
            trade['potential_ticks_2min'] = 0
            trade['potential_pnl_2min'] = 0
            trade['max_adverse_2min'] = 0
            trade['exit_timing_quality'] = 'neutral'

    # Output
    output_file = os.path.join(SCRIPT_DIR, 'enriched_trades.json')
    if '--output' in sys.argv:
        idx = sys.argv.index('--output')
        output_file = sys.argv[idx + 1]

    with open(output_file, 'w') as f:
        json.dump(trades, f, indent=2, default=str)

    print(f"✅ Enriched trades written to {output_file}")

    # Print summary
    total_pnl = sum(t['pnl_usd'] for t in trades)
    wins = sum(1 for t in trades if t['pnl_usd'] > 0)
    losses = sum(1 for t in trades if t['pnl_usd'] <= 0)
    print(f"\n📈 Session Summary:")
    print(f"   Total Trades: {len(trades)}")
    print(f"   Wins/Losses: {wins}/{losses}")
    print(f"   Win Rate: {wins/len(trades)*100:.1f}%")
    print(f"   Net P&L: ${total_pnl:+,.2f}")


if __name__ == '__main__':
    main()
