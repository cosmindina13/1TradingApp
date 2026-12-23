#!/usr/bin/env python3
"""
Session Startup Script
======================
Gathers pre-session market data from replaydata.duckdb, writes daily-checks markdown.

Usage:
    python session_startup.py --date 2026-07-29
    python session_startup.py --date 2026-07-29 --instrument NQ
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime, timedelta

# Add project root to path
# Script is at: TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py
# Project root is E:/1TradingApp (absolute path)
PROJECT_ROOT = Path("E:/1TradingApp")
sys.path.insert(0, str(PROJECT_ROOT))

import duckdb


def parse_args():
    parser = argparse.ArgumentParser(description="Session startup - gather market context")
    parser.add_argument("--date", required=True, help="Session date (YYYY-MM-DD or YYYYMMDD)")
    parser.add_argument("--instrument", default="NQ", help="Instrument symbol")
    parser.add_argument("--replay-db", default=str(PROJECT_ROOT / "TradingTools" / "data" / "replaydata.duckdb"))
    parser.add_argument("--daily-checks-dir",
                        default=str(PROJECT_ROOT / "TradingTools v2" / "miniend" / "trading_sessions"))
    return parser.parse_args()


def normalize_date(date_str: str) -> str:
    """Convert YYYYMMDD or YYYY-MM-DD to YYYY-MM-DD"""
    if len(date_str) == 8 and date_str.isdigit():
        return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
    return date_str


def get_previous_session_date(date_str: str) -> str:
    """Get previous trading day (simple -1 day, could be enhanced for weekends)"""
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    prev = dt - timedelta(days=1)
    # Skip weekends (Saturday=5, Sunday=6)
    while prev.weekday() >= 5:
        prev -= timedelta(days=1)
    return prev.strftime("%Y-%m-%d")


def query_market_data(replay_db: str, session_date: str, prev_date: str, instrument: str) -> dict:
    """Query all needed market data from replaydata.duckdb"""
    conn = duckdb.connect(replay_db)
    conn.execute("SET TIMEZONE = 'UTC'")
    
    data = {}
    
    # 1. Overnight range (previous session high/low)
    result = conn.execute(f"""
        SELECT 
            MAX(high) as overnight_high,
            MIN(low) as overnight_low,
            MAX(high) - MIN(low) as overnight_range
        FROM bars_1min
        WHERE date(bucket) = '{prev_date}' AND instrument = '{instrument}'
    """).fetchone()
    
    if result and result[0] is not None:
        data['overnight_high'] = result[0]
        data['overnight_low'] = result[1]
        data['overnight_range'] = result[2]
        data['overnight_midpoint'] = (result[0] + result[1]) / 2
    else:
        data['overnight_high'] = data['overnight_low'] = data['overnight_range'] = data['overnight_midpoint'] = None
    
    # 2. Previous session high/low (same as overnight for now)
    data['prev_session_high'] = data['overnight_high']
    data['prev_session_low'] = data['overnight_low']
    
    # 3. Current session first bar (VWAP, price, volume)
    result = conn.execute(f"""
        SELECT bucket, open, high, low, close, volume, vwap
        FROM bars_1min
        WHERE date(bucket) = '{session_date}' AND instrument = '{instrument}'
        ORDER BY bucket
        LIMIT 1
    """).fetchone()
    
    if result:
        data['session_open_time'] = result[0]
        data['price_at_open'] = result[4]  # close of first bar
        data['vwap_at_open'] = result[6]
        data['volume_at_open'] = result[5]
        
        # Ticks from overnight midpoint
        if data['overnight_midpoint']:
            data['ticks_from_midpoint'] = round(data['price_at_open'] - data['overnight_midpoint'], 2)
        else:
            data['ticks_from_midpoint'] = None
    else:
        data['session_open_time'] = data['price_at_open'] = data['vwap_at_open'] = data['volume_at_open'] = data['ticks_from_midpoint'] = None
    
    # 4. ADX calculation (simplified - using first 20 bars)
    closes = conn.execute(f"""
        SELECT close FROM bars_1min
        WHERE date(bucket) = '{session_date}' AND instrument = '{instrument}'
        ORDER BY bucket
        LIMIT 20
    """).fetchall()
    
    if len(closes) >= 14:
        # Simple ADX approximation using price changes
        close_vals = [c[0] for c in closes]
        # True Range approximation
        tr_sum = 0
        dm_plus_sum = 0
        dm_minus_sum = 0
        for i in range(1, min(14, len(close_vals))):
            tr = abs(close_vals[i] - close_vals[i-1])
            tr_sum += tr
            dm_plus = max(close_vals[i] - close_vals[i-1], 0)
            dm_minus = max(close_vals[i-1] - close_vals[i], 0)
            dm_plus_sum += dm_plus
            dm_minus_sum += dm_minus
        
        atr = tr_sum / 14 if tr_sum > 0 else 1
        di_plus = (dm_plus_sum / 14) / atr * 100 if atr > 0 else 0
        di_minus = (dm_minus_sum / 14) / atr * 100 if atr > 0 else 0
        dx = abs(di_plus - di_minus) / (di_plus + di_minus) * 100 if (di_plus + di_minus) > 0 else 0
        data['adx_at_open'] = round(dx, 1)
    else:
        data['adx_at_open'] = None
    
    # 5. Regime classification
    if data['adx_at_open'] is not None:
        if data['adx_at_open'] > 25:
            data['regime_at_open'] = 'Trending'
        elif data['adx_at_open'] < 20:
            data['regime_at_open'] = 'Ranging'
        else:
            data['regime_at_open'] = 'Transition'
    else:
        data['regime_at_open'] = 'Unknown'
    
    # 6. Key levels (round numbers near current price)
    if data['price_at_open']:
        price = data['price_at_open']
        # Find nearest round numbers (100-tick intervals)
        base = round(price / 100) * 100
        data['resistance_1'] = base + 100
        data['resistance_2'] = base + 200
        data['support_1'] = base - 100
        data['support_2'] = base - 200
    else:
        data['resistance_1'] = data['resistance_2'] = data['support_1'] = data['support_2'] = None
    
    conn.close()
    return data


def write_daily_checks_markdown(data: dict, session_date: str, instrument: str, daily_checks_dir: str) -> str:
    """Write daily-checks markdown file"""
    Path(daily_checks_dir).mkdir(parents=True, exist_ok=True)
    filepath = Path(daily_checks_dir) / f"{session_date}.md"
    
    # Format values
    def fmt(val, suffix=""):
        if val is None:
            return "N/A"
        return f"{val:,.2f}{suffix}" if isinstance(val, float) else f"{val}{suffix}"
    
    overnight_mid = data.get('overnight_midpoint')
    price_open = data.get('price_at_open')
    ticks_from_mid = data.get('ticks_from_midpoint')
    
    if overnight_mid and price_open:
        position = "above" if ticks_from_mid > 0 else "below"
        mid_line = f"- Current price: {fmt(price_open)} ({abs(ticks_from_mid):.0f} ticks {position} overnight midpoint {fmt(overnight_mid)})"
    else:
        mid_line = "- Current price: N/A"
    
    content = f"""# {session_date} {instrument} Session

## Pre-Session
- Overnight range: {fmt(data.get('overnight_low'))} - {fmt(data.get('overnight_high'))} ({fmt(data.get('overnight_range'))} ticks)
{mid_line}
- VWAP: {fmt(data.get('vwap_at_open'))}
- S/R: Support {fmt(data.get('support_1'))} / Resistance {fmt(data.get('resistance_1'))}
- Regime: {data.get('regime_at_open', 'Unknown')} (ADX: {fmt(data.get('adx_at_open'))})

## Key Levels
- Overnight High: {fmt(data.get('overnight_high'))}
- Overnight Low: {fmt(data.get('overnight_low'))}
- Overnight Midpoint: {fmt(data.get('overnight_midpoint'))}
- Yesterday's High: {fmt(data.get('prev_session_high'))}
- Yesterday's Low: {fmt(data.get('prev_session_low'))}
- Round numbers: {fmt(data.get('support_2'))}, {fmt(data.get('support_1'))}, {fmt(data.get('resistance_1'))}, {fmt(data.get('resistance_2'))}

## Session Phase Schedule (UTC)
- **Pre-London (07:00-08:00):** Range-fade only, tight stops (5-8 ticks)
- **London Open (08:00-08:15):** Regime change, wait for 08:00-08:05 confirmation
- **Digestion Zone (09:30-13:30):** NO ENTRIES - wait for structural event
- **12:00 UTC Structural:** Wait for bar close, trade delta direction
- **12:30 UTC Data:** Trade trend continuation
- **13:30 UTC US Open:** Primary session

## Post-Session
- P&L: 
- Win rate: 
- Direction: Long $ / Short $
- MAE/MFE: Long  / Short 
- Biggest mistake: 
- Keep: 
- Fix: 
"""
    
    filepath.write_text(content)
    return str(filepath)


def print_dashboard(data: dict, session_date: str, instrument: str, daily_checks_dir: str):
    """Print formatted dashboard to console"""
    def fmt(val, suffix=""):
        if val is None:
            return "N/A"
        return f"{val:,.2f}{suffix}" if isinstance(val, float) else f"{val}{suffix}"
    
    overnight_mid = data.get('overnight_midpoint')
    price_open = data.get('price_at_open')
    ticks_from_mid = data.get('ticks_from_midpoint')
    
    if overnight_mid and price_open:
        position = "above" if ticks_from_mid > 0 else "below"
        mid_str = f"{fmt(price_open)} ({abs(ticks_from_mid):.0f} ticks {position} midpoint {fmt(overnight_mid)})"
    else:
        mid_str = "N/A"
    
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║           🦝 SESSION STARTUP — {session_date} {instrument}           ║
╠══════════════════════════════════════════════════════════════╣
║  Overnight Range:  {fmt(data.get('overnight_low'))} - {fmt(data.get('overnight_high'))} ({fmt(data.get('overnight_range'))} ticks)
║  Current Price:    {mid_str}
║  VWAP at Open:     {fmt(data.get('vwap_at_open'))}
║  Regime:           {data.get('regime_at_open', 'Unknown')} (ADX: {fmt(data.get('adx_at_open'))})
║  Key Levels:       S: {fmt(data.get('support_1'))} / R: {fmt(data.get('resistance_1'))}
║  Session Phases:   Pre-London 07:00 | London 08:00 | 12:00 Structural | 13:30 US Open
╚══════════════════════════════════════════════════════════════╝

📝 Daily check written to: {daily_checks_dir}/{session_date}.md

🦝 Clock locked. Playbooks loaded. Ready to coach.
""")


def main():
    args = parse_args()
    session_date = normalize_date(args.date)
    prev_date = get_previous_session_date(session_date)
    
    print(f"🦝 Session startup for {session_date} {args.instrument}")
    print(f"   Previous session: {prev_date}")
    
    # Query market data
    data = query_market_data(args.replay_db, session_date, prev_date, args.instrument)
    
    # Write markdown
    md_path = write_daily_checks_markdown(data, session_date, args.instrument, args.daily_checks_dir)

    # Print dashboard
    print_dashboard(data, session_date, args.instrument, args.daily_checks_dir)

    print(f"✅ Done! Markdown: {md_path}")


if __name__ == "__main__":
    main()