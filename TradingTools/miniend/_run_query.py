#!/usr/bin/env python
"""
_run_query.py — Unified query runner for TradingTools.

Routes CLI commands to the correct function, captures the result,
saves it to the miniend cache, and prints to console.

Usage:
    python _run_query.py session_metrics
    python _run_query.py session_metrics --session "07-23 2 NQ"
    python _run_query.py instruments
    python _run_query.py trade_time_distribution
    python _run_query.py time_region --instrument CL --timeframe 1min --regions "07:00-08:00:Morning"
    python _run_query.py perf_time_region
    python _run_query.py spike --db "data/historicaldata.duckdb"
    python _run_query.py refine --input miniend/perf/session_metrics.json --filter "total_pnl > 1000"
"""
import argparse
import json
import os
import sys

# Now that _run_query.py lives in miniend/, PROJECT_DIR is the parent (TradingTools/)
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERF_DB = os.path.join(PROJECT_DIR, 'data', 'perf.db')
MARKET_DB = os.path.join(PROJECT_DIR, 'data', 'historicaldata.duckdb')
MINIEND_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Utils ────────────────────────────────────────────────────────────────

def ensure_cache_dir(zone):
    """Create cache directory if it doesn't exist."""
    cache_dir = os.path.join(MINIEND_DIR, zone)
    os.makedirs(cache_dir, exist_ok=True)
    return cache_dir

def save_and_print(data, cache_path, query_name=None, params=None, schema=None, charts=None):
    """Save data to JSON cache file with schema+hints wrapper and print to console.

    If schema and charts are provided, wraps data in the standard JSON format:
    {
        "query": "query_name",
        "params": {...},
        "executed_at": "ISO timestamp",
        "schema": [...],
        "charts": [...],
        "data": [...]
    }

    If no schema/charts provided, saves raw data (backward compatible).
    """
    from datetime import datetime

    if schema is not None or charts is not None:
        # Wrap in standard JSON format with schema+hints
        result = {
            "query": query_name,
            "params": params or {},
            "executed_at": datetime.now().isoformat(),
            "schema": schema or [],
            "charts": charts or [],
            "data": data
        }
    else:
        result = data

    with open(cache_path, 'w') as f:
        json.dump(result, f, indent=2, default=str)
    print(json.dumps(result, indent=2, default=str))
    # Use ASCII-safe emoji to avoid cp1252 encoding errors on Windows
    print(f"\n[OK] Cached to: {cache_path}")

def write_pending_query(query_name, params):
    """Write query params to pending_query.json for UI pickup.

    This is the signal mechanism — the Streamlit UI polls this file
    to detect when the AI has run a new query.
    """
    from datetime import datetime
    pending_path = os.path.join(MINIEND_DIR, 'pending_query.json')
    pending = {
        "query": query_name,
        "params": params,
        "timestamp": datetime.now().isoformat(),
        "status": "pending"
    }
    with open(pending_path, 'w') as f:
        json.dump(pending, f, indent=2, default=str)
    print(f"[AI] Pending query written: {pending_path}")

def print_error(msg):
    """Print error message to stderr."""
    print(f"❌ {msg}", file=sys.stderr)

def parse_regions(regions_str):
    """Parse 'HH:MM-HH:MM:Name,HH:MM-HH:MM:Name' into list of tuples."""
    if not regions_str:
        return None
    regions = []
    for part in regions_str.split(','):
        part = part.strip()
        if not part:
            continue
        # Format: HH:MM-HH:MM:Name
        # Split on '-' to get start and rest
        start, rest = part.split('-', 1)
        end, name = rest.rsplit(':', 1)
        regions.append((start, end, name))
    return regions

# ── Query Handlers ───────────────────────────────────────────────────────

def query_session_metrics(args):
    """Get session metrics from perf.db."""
    import sqlite3
    conn = sqlite3.connect(PERF_DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if args.session:
        cur.execute("""
            SELECT s.session_name, s.session_date, s.instrument, s.total_trades,
                   m.total_pnl, m.win_rate, m.profit_factor, m.sharpe_ratio,
                   m.expectancy_dollar, m.max_drawdown
            FROM sessions s
            LEFT JOIN metrics m ON m.session_id = s.id
            WHERE s.session_name = ?
        """, (args.session,))
    else:
        cur.execute("""
            SELECT s.session_name, s.session_date, s.instrument, s.total_trades,
                   m.total_pnl, m.win_rate, m.profit_factor, m.sharpe_ratio,
                   m.expectancy_dollar, m.max_drawdown
            FROM sessions s
            LEFT JOIN metrics m ON m.session_id = s.id
        """)

    results = [dict(r) for r in cur.fetchall()]
    conn.close()

    if not results:
        print_error("No sessions found in perf.db. Run: python import_session.py")
        sys.exit(1)

    # Write pending query signal BEFORE saving cache
    write_pending_query('session_metrics', {'session': args.session} if args.session else {})

    # Schema and chart hints for generic renderer
    schema = [
        {"field": "session_name", "label": "Session", "type": "string"},
        {"field": "session_date", "label": "Date", "type": "string"},
        {"field": "instrument", "label": "Instrument", "type": "string"},
        {"field": "total_trades", "label": "Trades", "type": "integer"},
        {"field": "total_pnl", "label": "Total P&L", "type": "currency", "format": "%.2f"},
        {"field": "win_rate", "label": "Win Rate", "type": "percent", "format": "%.1f"},
        {"field": "profit_factor", "label": "Profit Factor", "type": "float", "format": "%.2f"},
        {"field": "sharpe_ratio", "label": "Sharpe Ratio", "type": "float", "format": "%.2f"},
        {"field": "expectancy_dollar", "label": "Expectancy ($)", "type": "currency", "format": "%.2f"},
        {"field": "max_drawdown", "label": "Max Drawdown", "type": "currency", "format": "%.2f"},
    ]
    charts = [
        {"type": "bar", "x": "session_name", "y": "total_pnl", "title": "P&L by Session"},
    ]

    cache_dir = ensure_cache_dir('perf')
    cache_path = os.path.join(cache_dir, 'session_metrics.json')
    save_and_print(results, cache_path,
                   query_name='session_metrics',
                   params={'session': args.session} if args.session else {},
                   schema=schema, charts=charts)

def query_instruments(args):
    """List available instruments from both databases."""
    import duckdb
    import sqlite3

    result = {'market_data': [], 'perf': []}

    # historicaldata.duckdb (DuckDB)
    if os.path.exists(MARKET_DB):
        conn = duckdb.connect(str(MARKET_DB))
        # Query all bars_* tables for distinct instruments
        tables = conn.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_name LIKE 'bars_%'"
        ).fetchall()

        for (table_name,) in tables:
            timeframe = table_name.replace('bars_', '')
            rows = conn.execute(
                f"SELECT DISTINCT instrument FROM {table_name}"
            ).fetchall()
            for (inst,) in rows:
                result['market_data'].append({'instrument': inst, 'timeframe': timeframe})
        conn.close()
        # Sort by instrument then timeframe
        result['market_data'] = sorted(result['market_data'], key=lambda x: (x['instrument'], x['timeframe']))
    else:
        result['market_data'] = {'error': f'historicaldata.duckdb not found at {MARKET_DB}'}

    # perf.db (SQLite)
    if os.path.exists(PERF_DB):
        conn = sqlite3.connect(PERF_DB)
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT instrument FROM sessions")
        result['perf'] = [r[0] for r in cur.fetchall()]
        conn.close()
    else:
        result['perf'] = {'error': f'perf.db not found at {PERF_DB}'}

    # Schema and chart hints for generic renderer
    schema = [
        {"field": "instrument", "label": "Instrument", "type": "string"},
        {"field": "timeframe", "label": "Timeframe", "type": "string"},
    ]
    charts = []

    cache_dir = ensure_cache_dir('data')
    cache_path = os.path.join(cache_dir, 'available_instruments.json')
    save_and_print(result, cache_path,
                   query_name='instruments',
                   params={},
                   schema=schema, charts=charts)

def query_trade_time_distribution(args):
    """Get trade time distribution from perf.db."""
    import sqlite3
    from collections import defaultdict
    from datetime import datetime

    conn = sqlite3.connect(PERF_DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT m.trades_json
        FROM sessions s
        LEFT JOIN metrics m ON m.session_id = s.id
        WHERE m.trades_json IS NOT NULL
    """)
    rows = cur.fetchall()
    conn.close()

    all_trades = []
    for row in rows:
        try:
            trades = json.loads(row['trades_json'])
            all_trades.extend(trades)
        except (json.JSONDecodeError, TypeError):
            continue

    if not all_trades:
        print_error("No trades found in perf.db. Run: python import_session.py")
        sys.exit(1)

    # Group by entry hour
    hour_data = defaultdict(lambda: {'pnl': 0, 'count': 0})
    for t in all_trades:
        entry_time = t.get('entry_time', '')
        if not entry_time:
            continue
        try:
            dt = datetime.strptime(entry_time, '%Y-%m-%d %H:%M:%S')
            hour_key = f"Hour {dt.hour:02d}"
            hour_data[hour_key]['pnl'] += t.get('profit', 0)
            hour_data[hour_key]['count'] += 1
        except Exception:
            continue

    results = []
    for hour_key in sorted(hour_data.keys()):
        d = hour_data[hour_key]
        results.append({
            'hour': hour_key,
            'pnl': round(d['pnl'], 2),
            'trades': d['count'],
        })

    # Schema and chart hints for generic renderer
    schema = [
        {"field": "hour", "label": "Hour", "type": "string"},
        {"field": "pnl", "label": "P&L", "type": "currency", "format": "%.2f"},
        {"field": "trades", "label": "Trades", "type": "integer"},
    ]
    charts = [
        {"type": "bar", "x": "hour", "y": "pnl", "title": "P&L by Entry Hour"},
    ]

    cache_dir = ensure_cache_dir('perf')
    cache_path = os.path.join(cache_dir, 'trade_time_distribution.json')
    save_and_print(results, cache_path,
                   query_name='trade_time_distribution',
                   params={},
                   schema=schema, charts=charts)

def query_time_region(args):
    """Run time region analysis on historicaldata.duckdb."""
    sys.path.insert(0, os.path.join(PROJECT_DIR, 'src'))
    from time_region_analysis import analyze_time_regions

    regions = parse_regions(args.regions)
    if not regions:
        # Use default regions
        from time_region_analysis import DEFAULT_REGIONS
        regions = DEFAULT_REGIONS

    results = analyze_time_regions(
        args.instrument, args.timeframe, regions,
        args.start_date, args.end_date
    )

    # Determine cache filename
    if args.start_date:
        date_str = args.start_date
    else:
        date_str = 'all'
    # Schema and chart hints for generic renderer
    # time_region results have varying structure depending on the analysis
    # We'll use a generic schema that covers the common fields
    schema = [
        {"field": "region_name", "label": "Region", "type": "string"},
        {"field": "start_time", "label": "Start", "type": "string"},
        {"field": "end_time", "label": "End", "type": "string"},
        {"field": "total_return", "label": "Total Return", "type": "float", "format": "%.2f"},
        {"field": "win_rate", "label": "Win Rate", "type": "percent", "format": "%.1f"},
        {"field": "volatility", "label": "Volatility", "type": "float", "format": "%.2f"},
        {"field": "total_volume", "label": "Volume", "type": "integer"},
    ]
    charts = [
        {"type": "bar", "x": "region_name", "y": "total_return", "title": "Return by Region"},
    ]

    cache_dir = ensure_cache_dir('time_region')
    cache_path = os.path.join(cache_dir, f'{args.instrument}_{date_str}.json')
    save_and_print(results, cache_path,
                   query_name='time_region',
                   params={
                       'instrument': args.instrument,
                       'timeframe': args.timeframe,
                       'regions': args.regions,
                       'start_date': args.start_date,
                       'end_date': args.end_date,
                   },
                   schema=schema, charts=charts)

def query_perf_time_region(args):
    """Run perf time region analysis on perf.db."""
    sys.path.insert(0, os.path.join(PROJECT_DIR, 'src'))
    from time_region_perf import analyze_perf_time_regions

    regions = parse_regions(args.regions)
    df = analyze_perf_time_regions(regions=regions)

    if df.empty:
        print_error("No trade data found in perf.db. Run: python import_session.py")
        sys.exit(1)

    results = df.to_dict(orient='records')

    # Write pending query signal BEFORE saving cache
    write_pending_query('perf_time_region', {'regions': args.regions} if args.regions else {})

    # Schema and chart hints for generic renderer
    schema = [
        {"field": "region_name", "label": "Region", "type": "string"},
        {"field": "start_time", "label": "Start", "type": "string"},
        {"field": "end_time", "label": "End", "type": "string"},
        {"field": "total_pnl", "label": "Total P&L", "type": "currency", "format": "%.2f"},
        {"field": "trade_count", "label": "Trades", "type": "integer"},
        {"field": "win_rate", "label": "Win Rate", "type": "percent", "format": "%.1f"},
        {"field": "avg_pnl", "label": "Avg P&L", "type": "currency", "format": "%.2f"},
        {"field": "profit_factor", "label": "Profit Factor", "type": "float", "format": "%.2f"},
        {"field": "avg_etd", "label": "Avg ETD", "type": "float", "format": "%.2f"},
        {"field": "avg_bars", "label": "Avg Bars", "type": "float", "format": "%.2f"},
    ]
    charts = [
        {"type": "bar", "x": "region_name", "y": "total_pnl", "title": "P&L by Time Region"},
    ]

    cache_dir = ensure_cache_dir('perf_time')
    cache_path = os.path.join(cache_dir, 'all_sessions.json')
    save_and_print(results, cache_path,
                   query_name='perf_time_region',
                   params={'regions': args.regions} if args.regions else {},
                   schema=schema, charts=charts)

def query_spike(args):
    """Run spike analysis on a DuckDB database."""
    sys.path.insert(0, PROJECT_DIR)
    from spike_analyzer import analyze_to_dict

    result = analyze_to_dict(
        args.db,
        start_time=args.start or "07:55",
        end_time=args.end or "12:00",
        vol_multiplier=args.vol_multiplier or 1.04,
        instrument=args.instrument,
    )

    if result is None:
        print_error(f"No data found in {args.db}")
        sys.exit(1)

    # Extract session name from DB path for cache filename
    session_name = os.path.basename(args.db).replace('.duckdb', '')

    # ── Restructure for the generic renderer ──────────────────────────
    # The raw result is a nested dict with summary stats + spike_details.
    # We flatten it so:
    #   - data = spike_details (flat list of dicts matching schema)
    #   - summary = all the scalar/nested summary stats
    #   - analysis_2min / analysis_5min = nested analysis dicts
    spike_details = result.get('analysis_5min', {}).get('spike_details', [])

    # Build the flat data array from spike_details
    data = []
    for s in spike_details:
        data.append({
            'ts': s['ts'],
            'open': s['open'],
            'close': s['close'],
            'spike_pts': s['spike_pts'],
            'volume': s['volume'],
            'outcome': s['outcome'],
            'consumption_pct': s['consumption_pct'],
        })

    # Summary stats (scalars + nested dicts)
    summary = {
        'session_date': result.get('session_date'),
        'start_time': result.get('start_time'),
        'end_time': result.get('end_time'),
        'bar_count': result.get('bar_count'),
        'volume_threshold': result.get('volume_threshold'),
        'avg_volume': result.get('avg_volume'),
        'std_volume': result.get('std_volume'),
        'spike_count': result.get('spike_count'),
        'analysis_2min': result.get('analysis_2min'),
        'analysis_5min': {
            k: v for k, v in result.get('analysis_5min', {}).items()
            if k != 'spike_details'
        },
        'summary': result.get('summary'),
    }

    # Schema for the spike_details table
    schema = [
        {"field": "ts", "label": "Timestamp", "type": "datetime"},
        {"field": "open", "label": "Open", "type": "float", "format": "%.2f"},
        {"field": "close", "label": "Close", "type": "float", "format": "%.2f"},
        {"field": "spike_pts", "label": "Spike Pts", "type": "float", "format": "%.2f"},
        {"field": "volume", "label": "Volume", "type": "integer"},
        {"field": "outcome", "label": "Outcome", "type": "string"},
        {"field": "consumption_pct", "label": "Consumption %", "type": "float", "format": "%.1f"},
    ]
    charts = [
        {"type": "line", "x": "ts", "y": "spike_pts", "title": "Spike Magnitude Over Time"},
    ]

    cache_dir = ensure_cache_dir('spike')
    cache_path = os.path.join(cache_dir, f'{session_name}.json')
    save_and_print(data, cache_path,
                   query_name='spike',
                   params={
                       'db': args.db,
                       'start': args.start,
                       'end': args.end,
                       'vol_multiplier': args.vol_multiplier,
                       'instrument': args.instrument,
                   },
                   schema=schema, charts=charts)

# ── Main ─────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Unified query runner for TradingTools miniend.',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # session_metrics
    sp_sm = subparsers.add_parser('session_metrics', help='Get session metrics from perf.db')
    sp_sm.add_argument('--session', type=str, default=None, help='Session name (optional, defaults to all)')

    # instruments
    subparsers.add_parser('instruments', help='List available instruments from both databases')

    # trade_time_distribution
    subparsers.add_parser('trade_time_distribution', help='Get P&L by entry hour-of-day from perf.db')

    # time_region
    sp_tr = subparsers.add_parser('time_region', help='Analyze price action by time-of-day windows')
    sp_tr.add_argument('--instrument', type=str, required=True, help='Instrument (CL, NQ, ES)')
    sp_tr.add_argument('--timeframe', type=str, default='1min', help='Timeframe (1min, 15sec)')
    sp_tr.add_argument('--regions', type=str, default=None,
                       help='Regions: "HH:MM-HH:MM:Name,HH:MM-HH:MM:Name"')
    sp_tr.add_argument('--start-date', type=str, default=None, help='Start date (YYYY-MM-DD)')
    sp_tr.add_argument('--end-date', type=str, default=None, help='End date (YYYY-MM-DD)')

    # perf_time_region
    sp_ptr = subparsers.add_parser('perf_time_region', help='Trade P&L grouped by entry time window')
    sp_ptr.add_argument('--regions', type=str, default=None,
                        help='Regions: "HH:MM-HH:MM:Name,HH:MM-HH:MM:Name"')

    # spike
    sp_sp = subparsers.add_parser('spike', help='Analyze price spikes in 15-sec bars')
    sp_sp.add_argument('--db', type=str, required=True, help='Path to DuckDB database (historicaldata.duckdb)')
    sp_sp.add_argument('--instrument', type=str, default=None, help='Instrument symbol (default: NQ)')
    sp_sp.add_argument('--start', type=str, default=None, help='Start time (HH:MM)')
    sp_sp.add_argument('--end', type=str, default=None, help='End time (HH:MM)')
    sp_sp.add_argument('--vol-multiplier', type=float, default=None, help='Volume threshold sigma multiplier')

    # refine (placeholder for Phase 3)
    sp_refine = subparsers.add_parser('refine', help='Refine cached JSON data')
    sp_refine.add_argument('--input', type=str, required=True, help='Input JSON file')
    sp_refine.add_argument('--filter', type=str, default=None, help='Filter expression (e.g. "total_pnl > 1000")')
    sp_refine.add_argument('--sort', type=str, default=None, help='Sort expression (e.g. "win_rate desc")')
    sp_refine.add_argument('--limit', type=int, default=None, help='Limit results')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == 'session_metrics':
        query_session_metrics(args)
    elif args.command == 'instruments':
        query_instruments(args)
    elif args.command == 'trade_time_distribution':
        query_trade_time_distribution(args)
    elif args.command == 'time_region':
        query_time_region(args)
    elif args.command == 'perf_time_region':
        query_perf_time_region(args)
    elif args.command == 'spike':
        query_spike(args)
    elif args.command == 'refine':
        print_error("refine subcommand not yet implemented (Phase 3)")
        sys.exit(1)
    else:
        print_error(f"Unknown command: {args.command}")
        sys.exit(1)

if __name__ == '__main__':
    main()
