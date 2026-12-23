"""
Spike Analysis Tool - Reusable for any NQ session
==================================================
Analyzes 15-sec bars to answer: after a large buy spike, does price
hold, retrace, or get destroyed by sellers?

Supports two DB schemas:
  - Session DB: 'bars' table (from import_data.py) — legacy, for per-session SQLite
  - DuckDB: 'bars_15sec' table (from historicaldata.duckdb) — new central DB

Usage (CLI):
  python spike_analyzer.py <path-to-duckdb> [start_time] [end_time]
  python spike_analyzer.py <path-to-duckdb> --instrument NQ

Usage (Python import):
  from spike_analyzer import analyze_to_dict
  result = analyze_to_dict("data/historicaldata.duckdb")
  # result is a dict with: session_date, bar_count, spike_count,
  # analysis_2min, analysis_5min, summary

Examples:
  python spike_analyzer.py "data/historicaldata.duckdb"
  python spike_analyzer.py "data/historicaldata.duckdb" 08:00 12:00
  python spike_analyzer.py "data/historicaldata.duckdb" --instrument NQ
  python spike_analyzer.py "data/historicaldata.duckdb" --vol-multiplier 1.05

Note: All market data is now in `data/historicaldata.duckdb` (DuckDB).
Per-session .sqlite files are no longer used for market data.
"""

import duckdb
import statistics
import sys
import os
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# ─── Config ─────────────────────────────────────────────────────────

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_HISTORICAL_DB = PROJECT_DIR / "data" / "duckdb" / "historicaldata.duckdb"


def _load_bars(db_path, start_time="07:55", end_time="12:00", instrument=None):
    """Load 15-sec bars from a session SQLite DB or DuckDB historicaldata.duckdb.

    Supports two DB schemas:
      - Session DB: 'bars' table with columns (ts, open, high, low, close, volume, tick_count, bar_type)
      - DuckDB: 'bars_15sec' table with columns (instrument, bucket, open, high, low, close, volume, ...)

    Returns (rows, session_date) where rows is a list of tuples:
    (ts, open, high, low, close, volume, tick_count).
    Returns (None, None) if no data found.

    Handles sessions that span midnight by trying multiple dates.
    """
    if not os.path.exists(db_path):
        print(f"DB not found: {db_path}")
        return None, None

    # Detect if this is a DuckDB file or a SQLite file
    is_duckdb = db_path.endswith('.duckdb')

    if is_duckdb:
        conn = duckdb.connect(db_path)
    else:
        import sqlite3
        conn = sqlite3.connect(db_path)

    # Detect which schema we're working with
    if is_duckdb:
        tables = [r[0] for r in conn.execute(
            "SELECT table_name FROM information_schema.tables"
        ).fetchall()]
    else:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cur.fetchall()]

    if 'bars' in tables:
        # Session DB schema (legacy SQLite)
        if is_duckdb:
            min_ts, max_ts = conn.execute(
                "SELECT MIN(ts), MAX(ts) FROM bars WHERE bar_type='last_15sec'"
            ).fetchone()
        else:
            cur.execute("SELECT MIN(ts), MAX(ts) FROM bars WHERE bar_type='last_15sec'")
            min_ts, max_ts = cur.fetchone()

        if not min_ts:
            print("No 15-sec bars found in this DB")
            conn.close()
            return None, None

        session_date = str(min_ts)[:10]
        start_ts = f"{session_date} {start_time}:00"
        end_ts = f"{session_date} {end_time}:00"

        # Try the session date first
        if is_duckdb:
            rows = conn.execute("""
                SELECT ts, open, high, low, close, volume, tick_count
                FROM bars WHERE bar_type='last_15sec'
                  AND ts BETWEEN ? AND ?
                ORDER BY ts
            """, (start_ts, end_ts)).fetchall()
        else:
            cur.execute("""
                SELECT ts, open, high, low, close, volume, tick_count
                FROM bars WHERE bar_type='last_15sec'
                  AND ts BETWEEN ? AND ?
                ORDER BY ts
            """, (start_ts, end_ts))
            rows = cur.fetchall()

        # If no rows on session_date, try the next day (session spans midnight)
        if not rows:
            next_day = (datetime.strptime(session_date, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%d')
            start_ts = f"{next_day} {start_time}:00"
            end_ts = f"{next_day} {end_time}:00"
            if is_duckdb:
                rows = conn.execute("""
                    SELECT ts, open, high, low, close, volume, tick_count
                    FROM bars WHERE bar_type='last_15sec'
                      AND ts BETWEEN ? AND ?
                    ORDER BY ts
                """, (start_ts, end_ts)).fetchall()
            else:
                cur.execute("""
                    SELECT ts, open, high, low, close, volume, tick_count
                    FROM bars WHERE bar_type='last_15sec'
                      AND ts BETWEEN ? AND ?
                    ORDER BY ts
                """, (start_ts, end_ts))
                rows = cur.fetchall()

        # If still no rows, scan all dates and pick the one with the most bars
        if not rows:
            if is_duckdb:
                dates = [r[0] for r in conn.execute(
                    "SELECT DISTINCT substr(CAST(ts AS VARCHAR), 1, 10) as date FROM bars WHERE bar_type='last_15sec' ORDER BY date"
                ).fetchall()]
            else:
                cur.execute("""
                    SELECT DISTINCT substr(ts, 1, 10) as date
                    FROM bars WHERE bar_type='last_15sec'
                    ORDER BY date
                """)
                dates = [r[0] for r in cur.fetchall()]

            best_count = 0
            best_rows = None
            best_date = session_date

            for d in dates:
                start_ts = f"{d} {start_time}:00"
                end_ts = f"{d} {end_time}:00"
                if is_duckdb:
                    candidate_rows = conn.execute("""
                        SELECT ts, open, high, low, close, volume, tick_count
                        FROM bars WHERE bar_type='last_15sec'
                          AND ts BETWEEN ? AND ?
                        ORDER BY ts
                    """, (start_ts, end_ts)).fetchall()
                else:
                    cur.execute("""
                        SELECT ts, open, high, low, close, volume, tick_count
                        FROM bars WHERE bar_type='last_15sec'
                          AND ts BETWEEN ? AND ?
                        ORDER BY ts
                    """, (start_ts, end_ts))
                    candidate_rows = cur.fetchall()
                if len(candidate_rows) > best_count:
                    best_count = len(candidate_rows)
                    best_rows = candidate_rows
                    best_date = d

            rows = best_rows or []
            session_date = best_date

    elif 'bars_15sec' in tables:
        # DuckDB historicaldata.duckdb schema
        if instrument is None:
            instrument = 'NQ'

        min_ts, max_ts = conn.execute(
            "SELECT MIN(bucket), MAX(bucket) FROM bars_15sec WHERE instrument=?",
            (instrument,)
        ).fetchone()

        if not min_ts:
            print(f"No 15-sec bars found for {instrument} in this DB")
            conn.close()
            return None, None

        session_date = str(min_ts)[:10]
        start_ts = f"{session_date} {start_time}:00"
        end_ts = f"{session_date} {end_time}:00"

        # Try the session date first
        rows = conn.execute("""
            SELECT bucket, open, high, low, close, volume, 0
            FROM bars_15sec
            WHERE instrument=?
              AND bucket BETWEEN ? AND ?
            ORDER BY bucket
        """, (instrument, start_ts, end_ts)).fetchall()

        # If no rows on session_date, try the next day (session spans midnight)
        if not rows:
            next_day = (datetime.strptime(session_date, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%d')
            start_ts = f"{next_day} {start_time}:00"
            end_ts = f"{next_day} {end_time}:00"
            rows = conn.execute("""
                SELECT bucket, open, high, low, close, volume, 0
                FROM bars_15sec
                WHERE instrument=?
                  AND bucket BETWEEN ? AND ?
                ORDER BY bucket
            """, (instrument, start_ts, end_ts)).fetchall()

        # If still no rows, scan all dates and pick the one with the most bars
        if not rows:
            dates = [r[0] for r in conn.execute(
                "SELECT DISTINCT substr(CAST(bucket AS VARCHAR), 1, 10) as date FROM bars_15sec WHERE instrument=? ORDER BY date",
                (instrument,)
            ).fetchall()]

            best_count = 0
            best_rows = None
            best_date = session_date

            for d in dates:
                start_ts = f"{d} {start_time}:00"
                end_ts = f"{d} {end_time}:00"
                candidate_rows = conn.execute("""
                    SELECT bucket, open, high, low, close, volume, 0
                    FROM bars_15sec
                    WHERE instrument=?
                      AND bucket BETWEEN ? AND ?
                    ORDER BY bucket
                """, (instrument, start_ts, end_ts)).fetchall()
                if len(candidate_rows) > best_count:
                    best_count = len(candidate_rows)
                    best_rows = candidate_rows
                    best_date = d

            rows = best_rows or []
            session_date = best_date

    else:
        print(f"No 'bars' or 'bars_15sec' table found in {db_path}")
        conn.close()
        return None, None

    conn.close()

    return rows, session_date


def _find_spikes(rows, vol_multiplier=1.04, min_spike_size=1.0):
    """Find large buy spikes in bar data.

    A spike is a bar where:
      - volume >= avg_vol + vol_multiplier * std_vol
      - close > open
      - (high - low) > min_spike_size

    Returns a list of spike dicts.
    """
    if len(rows) < 20:
        return []

    opens = [r[1] for r in rows]
    highs = [r[2] for r in rows]
    lows = [r[3] for r in rows]
    closes = [r[4] for r in rows]
    volumes = [r[5] for r in rows]
    timestamps = [r[0] for r in rows]

    avg_vol = statistics.mean(volumes)
    std_vol = statistics.stdev(volumes)
    vol_threshold = avg_vol + vol_multiplier * std_vol

    spikes = []
    for i in range(len(rows)):
        if (volumes[i] >= vol_threshold and
                closes[i] > opens[i] and
                (highs[i] - lows[i]) > min_spike_size):
            spikes.append({
                'idx': i,
                'ts': timestamps[i],
                'open': opens[i],
                'high': highs[i],
                'low': lows[i],
                'close': closes[i],
                'volume': volumes[i],
                'spike_pts': closes[i] - opens[i],
            })

    return spikes


def analyze_to_dict(db_path, start_time="07:55", end_time="12:00",
                    vol_multiplier=1.04, min_spike_size=1.0, instrument=None):
    """Analyze spikes and return results as a structured dict.

    This is the core analysis function - the primary interface for
    Python imports. Other modules can call this directly to get
    spike analysis results as a dict (no JSON file needed).

    Returns a dict with keys:
        session_date, start_time, end_time, bar_count,
        volume_threshold, avg_volume, std_volume,
        spike_count, analysis_2min (dict), analysis_5min (dict),
        summary (dict with verdict, recommendation)
    Returns None if no data found.
    """
    rows, session_date = _load_bars(db_path, start_time, end_time, instrument=instrument)
    if not rows or len(rows) < 20:
        return None

    spikes = _find_spikes(rows, vol_multiplier, min_spike_size)

    # Extract arrays for analysis
    closes = [r[4] for r in rows]
    opens = [r[1] for r in rows]
    highs = [r[2] for r in rows]
    lows = [r[3] for r in rows]
    volumes = [r[5] for r in rows]

    avg_vol = statistics.mean(volumes)
    std_vol = statistics.stdev(volumes)
    vol_threshold = avg_vol + vol_multiplier * std_vol

    # -- Analysis 1: 2-min retracement
    results_2min = []
    for s in spikes:
        idx = s['idx']
        if idx + 8 >= len(rows):
            continue
        spike_up = s['close'] - s['open']
        if spike_up <= 0:
            continue
        min_close = min(closes[idx + 1:idx + 9])
        retrace_pct = ((s['close'] - min_close) / spike_up) * 100
        results_2min.append({
            'ts': s['ts'],
            'spike_pts': round(spike_up, 2),
            'retrace_pct': round(retrace_pct, 1),
            'fully_consumed': retrace_pct >= 100,
        })

    analysis_2min = {
        'spikes_analyzed': len(results_2min),
        'fully_consumed': sum(1 for r in results_2min if r['fully_consumed']),
        'consumed_pct': round(100 * sum(1 for r in results_2min if r['fully_consumed']) / len(results_2min), 1) if results_2min else 0,
        'median_retrace_pct': round(statistics.median([r['retrace_pct'] for r in results_2min]), 1) if results_2min else 0,
        'avg_retrace_pct': round(statistics.mean([r['retrace_pct'] for r in results_2min]), 1) if results_2min else 0,
    }

    # -- Analysis 2: 5-min outcome
    results_5min = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
    consumption_pcts = []
    spike_details = []

    for s in spikes:
        idx = s['idx']
        if idx + 20 >= len(rows):
            continue
        spike_up = s['close'] - s['open']
        if spike_up <= 0:
            continue

        pre_spike = s['open']
        window = closes[idx + 1:idx + 21]
        min_5 = min(window)
        final_5 = window[-1]

        drop = s['close'] - min_5
        cons = (drop / spike_up) * 100
        consumption_pcts.append(cons)

        fully_consumed = min_5 <= pre_spike

        if fully_consumed and final_5 > s['close']:
            results_5min['C'] += 1
            outcome = 'C'
        elif fully_consumed and final_5 <= pre_spike:
            results_5min['A'] += 1
            outcome = 'A'
        elif not fully_consumed and final_5 >= s['close']:
            results_5min['D'] += 1
            outcome = 'D'
        else:
            results_5min['B'] += 1
            outcome = 'B'

        spike_details.append({
            'ts': s['ts'],
            'open': round(s['open'], 2),
            'close': round(s['close'], 2),
            'spike_pts': round(spike_up, 2),
            'volume': s['volume'],
            'outcome': outcome,
            'consumption_pct': round(cons, 1),
        })

    total_5min = sum(results_5min.values())

    analysis_5min = {
        'total_analyzed': total_5min,
        'outcomes': dict(results_5min),
        'outcome_pcts': {
            k: round(100 * v / total_5min, 1) if total_5min else 0
            for k, v in results_5min.items()
        },
        'fully_consumed_count': results_5min['A'] + results_5min['C'],
        'fully_consumed_pct': round(100 * (results_5min['A'] + results_5min['C']) / total_5min, 1) if total_5min else 0,
        'median_consumption_pct': round(statistics.median(consumption_pcts), 1) if consumption_pcts else 0,
        'avg_consumption_pct': round(statistics.mean(consumption_pcts), 1) if consumption_pcts else 0,
        'spike_details': spike_details,
    }

    # -- Summary
    seller_ratio = 100 * results_5min['A'] // total_5min if total_5min else 0
    buyer_ratio = 100 * results_5min['D'] // total_5min if total_5min else 0

    if seller_ratio > 50:
        verdict = "SELLER_DOMINATED"
        recommendation = "Wait 2 min after a spike, then short the retracement."
    elif buyer_ratio > 40:
        verdict = "BUYER_DOMINATED"
        recommendation = "Enter on the first pullback after a spike."
    else:
        verdict = "MIXED"
        recommendation = "Neither side has strong control."

    summary = {
        'seller_ratio_pct': seller_ratio,
        'buyer_ratio_pct': buyer_ratio,
        'seller_to_buyer_ratio': round(seller_ratio / buyer_ratio, 1) if buyer_ratio > 0 else None,
        'verdict': verdict,
        'recommendation': recommendation,
    }

    return {
        'session_date': session_date,
        'start_time': start_time,
        'end_time': end_time,
        'bar_count': len(rows),
        'volume_threshold': round(vol_threshold, 0),
        'avg_volume': round(avg_vol, 0),
        'std_volume': round(std_vol, 0),
        'spike_count': len(spikes),
        'analysis_2min': analysis_2min,
        'analysis_5min': analysis_5min,
        'summary': summary,
    }


def analyze(db_path, start_time="07:55", end_time="12:00",
            vol_multiplier=1.04, min_spike_size=1.0, instrument=None):
    """Analyze spikes and print human-readable output (CLI mode).

    This is the CLI-facing function. It calls analyze_to_dict()
    internally and prints the results.
    """
    result = analyze_to_dict(db_path, start_time, end_time, vol_multiplier, min_spike_size, instrument)
    if result is None:
        print(f"No data found in {db_path}")
        return

    print(f"Session date detected: {result['session_date']}")
    print(f"Time range: {result['start_time']} - {result['end_time']}")
    print()

    print(f"Loaded {result['bar_count']} fifteen-second bars")
    print(f"Volume threshold for 'large spike': {result['volume_threshold']:.0f} "
          f"(avg={result['avg_volume']:.0f}, std={result['std_volume']:.0f})")
    print()

    print(f"Found {result['spike_count']} large buy spikes")
    print()

    if result['spike_count'] < 3:
        print("Too few spikes for meaningful analysis")
        return

    # -- Analysis 1
    a2 = result['analysis_2min']
    print("=" * 65)
    print("ANALYSIS 1: FIRST 2 MINUTES AFTER THE SPIKE")
    print("=" * 65)
    print(f"  Spikes fully consumed (price back to pre-spike): "
          f"{a2['fully_consumed']}/{a2['spikes_analyzed']} ({a2['consumed_pct']}%)")
    print(f"  Median retracement: {a2['median_retrace_pct']}% of the spike")
    print(f"  Avg retracement:    {a2['avg_retrace_pct']}%")
    print()

    # -- Analysis 2
    a5 = result['analysis_5min']
    outcomes_desc = {
        'A': 'Consumed -> kept selling BELOW pre-spike',
        'B': 'Partly consumed -> held above pre-spike',
        'C': 'Consumed -> recovered ABOVE spike close',
        'D': 'NOT consumed -> price went HIGHER',
    }

    print("=" * 65)
    print("ANALYSIS 2: 5-MINUTE OUTCOME")
    print("=" * 65)

    for cat in ['A', 'B', 'C', 'D']:
        count = a5['outcomes'][cat]
        pct = a5['outcome_pcts'][cat]
        print(f"  {cat}: {count}/{a5['total_analyzed']} ({pct}%) - {outcomes_desc[cat]}")

    print()
    print(f"  TOTAL fully consumed (price hit pre-spike): "
          f"{a5['fully_consumed_count']}/{a5['total_analyzed']} ({a5['fully_consumed_pct']}%)")
    print(f"  Median consumption % of spike: {a5['median_consumption_pct']}%")
    print(f"  Avg consumption %: {a5['avg_consumption_pct']}%")
    print(f"  Sellers WON (price below pre-spike @ 5min): "
          f"{a5['outcomes']['A']}/{a5['total_analyzed']} ({a5['outcome_pcts']['A']}%)")
    print(f"  Buyers WON (spike held, went higher): "
          f"{a5['outcomes']['D']}/{a5['total_analyzed']} ({a5['outcome_pcts']['D']}%)")
    print(f"  V-bottom recoveries (ate then bounced): "
          f"{a5['outcomes']['C']}/{a5['total_analyzed']} ({a5['outcome_pcts']['C']}%)")
    print()

    # -- Bottom Line
    s = result['summary']
    print("=" * 65)
    print("RACCOON BOTTOM LINE")
    print("=" * 65)
    if s['seller_to_buyer_ratio']:
        print(f"  Sellers are {s['seller_to_buyer_ratio']}x more likely to destroy "
              f"the spike than buyers are to hold it.")

    if s['verdict'] == "SELLER_DOMINATED":
        print(f"  This session is SELLER DOMINATED - buying spikes is a losing game.")
        print(f"     {s['recommendation']}")
    elif s['verdict'] == "BUYER_DOMINATED":
        print(f"  This session is BUYER DOMINATED - buying spikes has a real edge.")
        print(f"     {s['recommendation']}")
    else:
        print(f"  Mixed session - neither side has strong control.")

    print()


# -- CLI --

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Analyze price spikes in 15-sec bars',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument('db_path', help='Path to DuckDB database (historicaldata.duckdb) or session SQLite DB')
    parser.add_argument('start_time', nargs='?', default='07:55',
                        help='Start time (HH:MM), default: 07:55')
    parser.add_argument('end_time', nargs='?', default='12:00',
                        help='End time (HH:MM), default: 12:00')
    parser.add_argument('--instrument', '-i', type=str, default=None,
                        help='Instrument symbol (default: NQ for DuckDB, inferred for session DB)')
    parser.add_argument('--vol-multiplier', type=float, default=1.04,
                        help='Volume threshold sigma multiplier (default: 1.04)')
    parser.add_argument('--min-spike-size', type=float, default=1.0,
                        help='Minimum spike size in points (default: 1.0)')

    args = parser.parse_args()
    analyze(args.db_path, args.start_time, args.end_time,
            args.vol_multiplier, args.min_spike_size, args.instrument)
