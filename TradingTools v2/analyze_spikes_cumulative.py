#!/usr/bin/env python3
"""
Cumulative spike analyzer for detecting sustained directional moves
Analyzes 15-sec bars for cumulative spikes in both directions
"""

import duckdb
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path

def analyze_cumulative_spikes(db_path, date_str, start_time, end_time):
    """
    Analyze cumulative spikes in 15-sec bars using the user's requested method:
    - Track consecutive bars where each new bar opens in same direction as previous bar's open
    - When trend breaks, measure from first bar's open to extreme (low for downtrend, high for uptrend)
    - Categorize by tick sizes: 40, 80, 200, +200
    """
    conn = duckdb.connect(db_path)
    
    # Build timestamps
    start_ts = f"{date_str} {start_time}:00"
    end_ts = f"{date_str} {end_time}:00"
    
    # Query 15-second bars for NQ instrument
    query = """
        SELECT bucket, open, high, low, close
        FROM bars_15sec
        WHERE instrument = 'NQ'
          AND bucket BETWEEN ? AND ?
        ORDER BY bucket
    """
    
    rows = conn.execute(query, (start_ts, end_ts)).fetchall()
    conn.close()
    
    if len(rows) < 2:
        print(f"Insufficient data: {len(rows)} bars found")
        return None
    
    # Extract arrays
    timestamps = [r[0] for r in rows]
    opens = [r[1] for r in rows]
    highs = [r[2] for r in rows]
    lows = [r[3] for r in rows]
    closes = [r[4] for r in rows]
    
    print(f"Analyzing {len(rows)} 15-second bars from {start_ts} to {end_ts}")
    print()
    
    # Categories in ticks (convert to points: 1 tick = 0.25 points)
    categories = [40, 80, 200]  # We'll handle >200 separately
    category_points = [tick * 0.25 for tick in categories]  # Convert to points
    
    # Initialize counters
    buy_counts = [0] * len(categories)  # For uptrend sequences
    sell_counts = [0] * len(categories)  # For downtrend sequences
    buy_counts_over_200 = 0
    sell_counts_over_200 = 0
    
    # Track individual spikes for max calculation
    buy_spikes = []  # Each element: (size_ticks, timestamp)
    sell_spikes = []  # Each element: (size_ticks, timestamp)
    
    i = 0
    while i < len(rows):
        # Start of a potential sequence
        start_idx = i
        start_open = opens[i]
        
        # Determine initial direction based on first two bars (if available)
        if i + 1 < len(rows):
            if opens[i+1] > opens[i]:
                # Potential uptrend sequence
                direction = 'up'
                extreme_high = highs[i]  # Track highest high in sequence
                extreme_low = lows[i]    # Track lowest low (for reference)
                
                # Continue while each new bar opens higher than previous bar's open
                j = i + 1
                while j < len(rows) and opens[j] > opens[j-1]:
                    extreme_high = max(extreme_high, highs[j])
                    extreme_low = min(extreme_low, lows[j])
                    j += 1
                
                # Calculate the move: from start open to highest high
                move_points = extreme_high - start_open
                move_ticks = move_points * 4  # Convert points to ticks
                
                # Only count if it's a meaningful move (at least 1 tick)
                if move_ticks >= 1:
                    # Categorize the spike
                    categorized = False
                    for idx, cat_ticks in enumerate(categories):
                        if move_ticks <= cat_ticks:
                            buy_counts[idx] += 1
                            buy_spikes.append((move_ticks, timestamps[start_idx]))
                            categorized = True
                            break
                    if not categorized and move_ticks > categories[-1]:
                        buy_counts_over_200 += 1
                        buy_spikes.append((move_ticks, timestamps[start_idx]))
                
                # Move index to the end of this sequence
                i = j
                
            elif opens[i+1] < opens[i]:
                # Potential downtrend sequence
                direction = 'down'
                extreme_low = lows[i]   # Track lowest low in sequence
                extreme_high = highs[i] # Track highest high (for reference)
                
                # Continue while each new bar opens lower than previous bar's open
                j = i + 1
                while j < len(rows) and opens[j] < opens[j-1]:
                    extreme_low = min(extreme_low, lows[j])
                    extreme_high = max(extreme_high, highs[j])
                    j += 1
                
                # Calculate the move: from start open to lowest low
                move_points = start_open - extreme_low
                move_ticks = move_points * 4  # Convert points to ticks
                
                # Only count if it's a meaningful move (at least 1 tick)
                if move_ticks >= 1:
                    # Categorize the spike
                    categorized = False
                    for idx, cat_ticks in enumerate(categories):
                        if move_ticks <= cat_ticks:
                            sell_counts[idx] += 1
                            sell_spikes.append((move_ticks, timestamps[start_idx]))
                            categorized = True
                            break
                    if not categorized and move_ticks > categories[-1]:
                        sell_counts_over_200 += 1
                        sell_spikes.append((move_ticks, timestamps[start_idx]))
                
                # Move index to the end of this sequence
                i = j
                
            else:
                # Equal opens - treat as no trend, move to next bar
                i += 1
        else:
            # Last bar - can't form a sequence
            i += 1
    
    # Print results
    print("CUMULATIVE SPIKE ANALYSIS RESULTS:")
    print("=" * 50)
    print()
    
    print("UPTREND SPIKES (buying pressure):")
    print("-" * 30)
    total_buy = sum(buy_counts) + buy_counts_over_200
    for idx, cat_ticks in enumerate(categories):
        print(f"> {cat_ticks:3d} ticks: {buy_counts[idx]:2d} spikes")
    print(f"> {categories[-1]:3d} ticks: {buy_counts_over_200:2d} spikes")
    print(f"TOTAL UPTREND SPIKES: {total_buy:2d}")
    
    if buy_spikes:
        max_buy = max(buy_spikes, key=lambda x: x[0])
        print(f"MAX UPTREND SPIKE: {max_buy[0]:.1f} ticks at {max_buy[1]}")
    print()
    
    print("DOWNTREND SPIKES (selling pressure):")
    print("-" * 30)
    total_sell = sum(sell_counts) + sell_counts_over_200
    for idx, cat_ticks in enumerate(categories):
        print(f"> {cat_ticks:3d} ticks: {sell_counts[idx]:2d} spikes")
    print(f"> {categories[-1]:3d} ticks: {sell_counts_over_200:2d} spikes")
    print(f"TOTAL DOWNTREND SPIKES: {total_sell:2d}")
    
    if sell_spikes:
        max_sell = max(sell_spikes, key=lambda x: x[0])
        print(f"MAX DOWNTREND SPIKE: {max_sell[0]:.1f} ticks at {max_sell[1]}")
    print()
    
    # Overall largest spike
    all_spikes = buy_spikes + sell_spikes
    if all_spikes:
        largest = max(all_spikes, key=lambda x: x[0])
        direction = "UP" if largest in buy_spikes else "DOWN"
        print(f"OVERALLEST SPIKE: {largest[0]:.1f} ticks {direction} at {largest[1]}")
    
    print()
    print(f"Total sequences analyzed: {len([s for s in buy_spikes]) + len([s for s in sell_spikes])}")
    
    return {
        'buy_counts': buy_counts,
        'buy_counts_over_200': buy_counts_over_200,
        'sell_counts': sell_counts,
        'sell_counts_over_200': sell_counts_over_200,
        'buy_spikes': buy_spikes,
        'sell_spikes': sell_spikes,
        'total_bars': len(rows)
    }

if __name__ == "__main__":
    # Default to most recent date with 2-4PM data
    db_path = "TradingTools v2/data/duckdb/historicaldata.duckdb"
    date_str = "2026-07-27"  # Most recent date from our check
    start_time = "14:00"
    end_time = "16:00"
    
    if len(sys.argv) > 1:
        date_str = sys.argv[1]
    if len(sys.argv) > 2:
        start_time = sys.argv[2]
    if len(sys.argv) > 3:
        end_time = sys.argv[3]
    
    result = analyze_cumulative_spikes(db_path, date_str, start_time, end_time)