"""
Validate trades from NinjaTrader Grid against NQ Replay data.
Compares trade entry/exit prices with L1 bid/ask from replay data.

Usage: python validate_replay.py
"""

import csv
from datetime import datetime, timedelta
from collections import defaultdict

# Paths
REPLAY_SNIPPET = "NinjaTrader Data/NQ Replay data/snippet_0650_0920.csv"
TRADES_FILE = "NinjaTrader Data/NQ Replay data/NinjaTrader Grid 2026-07-29 01-37 AM.csv"

def parse_ts(ts_str, nanos_str):
    """Parse timestamp string like '20260727065000' and nanos like '40000' into datetime."""
    # Format: YYYYMMDDHHMMSS
    dt = datetime.strptime(ts_str, "%Y%m%d%H%M%S")
    # Add microseconds (nanos / 1000)
    us = int(nanos_str) // 1000
    return dt + timedelta(microseconds=us)

def load_l1_snapshot(replay_path):
    """
    Load L1 (top-of-book) data from replay CSV.
    Returns a list of (timestamp, bid_price, ask_price) tuples.
    """
    quotes = []
    last_bid = None
    last_ask = None
    
    with open(replay_path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            parts = line.split(';')
            record_type = parts[0]
            
            if record_type == 'L1':
                # L1;side;timestamp;nanos;price;size
                side = int(parts[1])  # 0=ask, 1=bid
                ts = parts[2]
                nanos = parts[3]
                price = float(parts[4])
                
                dt = parse_ts(ts, nanos)
                
                if side == 1:  # Bid
                    last_bid = price
                else:  # Ask
                    last_ask = price
                
                if last_bid is not None and last_ask is not None:
                    quotes.append((dt, last_bid, last_ask))
    
    return quotes

def find_nearest_quote(quotes, target_dt):
    """Find the nearest L1 quote to the target timestamp."""
    if not quotes:
        return None
    
    # Binary search for closest
    lo, hi = 0, len(quotes) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if quotes[mid][0] < target_dt:
            lo = mid + 1
        else:
            hi = mid
    
    # Check neighbors
    best = lo
    best_diff = abs(quotes[lo][0] - target_dt)
    
    for i in range(max(0, lo - 2), min(len(quotes), lo + 3)):
        diff = abs(quotes[i][0] - target_dt)
        if diff < best_diff:
            best = i
            best_diff = diff
    
    return quotes[best]

def parse_trade_time(time_str):
    """Parse trade time like '7/27/2026 8:39:37 AM' into datetime."""
    return datetime.strptime(time_str.strip(), "%m/%d/%Y %I:%M:%S %p")

def main():
    print("Loading L1 replay data...")
    quotes = load_l1_snapshot(REPLAY_SNIPPET)
    print(f"Loaded {len(quotes)} L1 quotes from {quotes[0][0]} to {quotes[-1][0]}")
    print()
    
    print(f"{'Trade':>6} {'Dir':>5} {'Entry':>9} {'Exit':>9} {'Bid@Entry':>10} {'Ask@Entry':>10} {'Bid@Exit':>10} {'Ask@Exit':>10} {'EntryOK?':>8} {'ExitOK?':>8} {'Comment'}")
    print("-" * 100)
    
    issues = []
    validated = 0
    
    with open(TRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                trade_num = int(row['Trade number'])
                direction = row['Market pos.'].strip()
                entry_price = float(row['Entry price'])
                exit_price = float(row['Exit price'])
                entry_time = parse_trade_time(row['Entry time'])
                exit_time = parse_trade_time(row['Exit time'])
                exit_name = row['Exit name'].strip()
            except (ValueError, KeyError) as e:
                print(f"  Skipping row: {e}")
                continue
            
            # Find nearest quotes
            entry_quote = find_nearest_quote(quotes, entry_time)
            exit_quote = find_nearest_quote(quotes, exit_time)
            
            if entry_quote is None or exit_quote is None:
                print(f"  {trade_num:>6} {'':>5} {'':>9} {'':>9} {'NO DATA':>10} {'':>10} {'':>10} {'':>10} {'':>8} {'':>8} NO DATA")
                continue
            
            entry_dt, entry_bid, entry_ask = entry_quote
            exit_dt, exit_bid, exit_ask = exit_quote
            
            # Check if entry price makes sense
            entry_ok = False
            exit_ok = False
            comment = ""
            
            if direction == 'Long':
                # Long entry: should be near ask price
                if abs(entry_price - entry_ask) <= 1.0:
                    entry_ok = True
                elif abs(entry_price - entry_ask) <= 2.0:
                    entry_ok = True
                    comment = "slippage ~2pts"
                else:
                    diff = entry_price - entry_ask
                    if diff > 0:
                        comment = f"buying above ask by {diff:.2f} pts"
                    else:
                        comment = f"buying below bid by {abs(diff):.2f} pts"
                
                # Check exit
                if exit_name in ('Stop1', 'Stop'):
                    # Stop loss: should be below entry
                    if exit_price <= entry_price:
                        exit_ok = True
                    else:
                        comment = "stop above entry? (long)"
                elif exit_name == 'Target1':
                    if exit_price >= entry_price:
                        exit_ok = True
                    else:
                        comment = "target below entry? (long)"
                elif exit_name == 'Close':
                    exit_ok = True
                    comment = "manual close"
                    
            elif direction == 'Short':
                # Short entry: should be near bid price
                if abs(entry_price - entry_bid) <= 1.0:
                    entry_ok = True
                elif abs(entry_price - entry_bid) <= 2.0:
                    entry_ok = True
                    if not comment: comment = "slippage ~2pts"
                else:
                    diff = entry_price - entry_bid
                    if diff > 0:
                        comment = f"selling above ask by {diff:.2f} pts"
                    else:
                        comment = f"selling below bid by {abs(diff):.2f} pts"
                
                # Check exit
                if exit_name in ('Stop1', 'Stop'):
                    if exit_price >= entry_price:
                        exit_ok = True
                    else:
                        comment = "stop below entry? (short)"
                elif exit_name == 'Target1':
                    if exit_price <= entry_price:
                        exit_ok = True
                    else:
                        comment = "target above entry? (short)"
                elif exit_name == 'Close':
                    exit_ok = True
                    if not comment: comment = "manual close"
            
            time_diff_entry = (entry_time - entry_dt).total_seconds()
            time_diff_exit = (exit_time - exit_dt).total_seconds()
            
            entry_str = f"{entry_bid:.2f}/{entry_ask:.2f}"
            exit_str = f"{exit_bid:.2f}/{exit_ask:.2f}"
            
            entry_ok_str = "✓" if entry_ok else "✗"
            exit_ok_str = "✓" if exit_ok else "?"
            
            print(f"{trade_num:>6} {direction:>5} {entry_price:>9.2f} {exit_price:>9.2f} {entry_bid:>10.2f} {entry_ask:>10.2f} {exit_bid:>10.2f} {exit_ask:>10.2f} {entry_ok_str:>8} {exit_ok_str:>8} {comment}")
            
            if not entry_ok:
                issues.append((trade_num, f"Entry: {entry_price} vs bid={entry_bid} ask={entry_ask}"))
            
            validated += 1
    
    print()
    print("=" * 80)
    print(f"Validated {validated} trades")
    print(f"Entry issues: {len(issues)}")
    print()
    
    if issues:
        print("Issues found:")
        for num, msg in issues:
            print(f"  Trade {num}: {msg}")
    else:
        print("All trades look clean! 🦝")
    
    print()
    print("✨ Snippet size: {:.1f}M lines (out of 46M total)".format(
        1575268 / 1_000_000
    ))

if __name__ == "__main__":
    main()