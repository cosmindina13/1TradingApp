"""
Time Region Analysis Module

Analyzes price direction and metrics for specific time-based regions
(e.g., 07:00-08:00, 12:00-13:00, 13:30-14:30).

Uses DuckDB with historicaldata.duckdb (bars_1min table).
The timeframe is encoded in the table name, so bars_1min = 1-minute bars.

Usage:
    from time_region_analysis import analyze_time_regions, get_region_metrics

    # Analyze specific time regions
    regions = [
        ('07:00', '08:00'),
        ('12:00', '13:00'),
        ('13:30', '14:30'),
    ]
    results = analyze_time_regions('CL', '1min', regions)

    # Get detailed metrics for a region
    metrics = get_region_metrics('CL', '1min', '07:00', '08:00')
"""
import duckdb
from pathlib import Path
import pandas as pd
from datetime import datetime

# ── Configuration ────────────────────────────────────────────────────

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "historicaldata.duckdb"

# Map timeframe to DuckDB table name
TIMEFRAME_TABLE_MAP = {
    '1sec': 'bars_1sec',
    '5sec': 'bars_5sec',
    '15sec': 'bars_15sec',
    '1min': 'bars_1min',
}

# ── Default Time Regions ─────────────────────────────────────────────

DEFAULT_REGIONS = [
    ('07:00', '08:00', 'Morning Open'),
    ('12:00', '13:00', 'Lunch'),
    ('13:30', '14:30', 'Afternoon'),
    ('09:30', '10:30', 'Open Range'),
    ('15:00', '16:00', 'Close'),
]


# ── Database Query ───────────────────────────────────────────────────

def get_data(instrument, timeframe, start_time=None, end_time=None,
             start_date=None, end_date=None):
    """
    Fetch market data from the DuckDB database with optional filters.

    Args:
        instrument: e.g., 'CL'
        timeframe: e.g., '1min' (maps to bars_1min table)
        start_time: e.g., '07:00' (filter by time of day)
        end_time: e.g., '08:00'
        start_date: e.g., '2026-06-09'
        end_date: e.g., '2026-06-09'

    Returns:
        pandas DataFrame with columns: bucket, open, high, low, close, volume
    """
    table_name = TIMEFRAME_TABLE_MAP.get(timeframe, f'bars_{timeframe}')

    conn = duckdb.connect(str(DB_PATH))

    query = f"""
        SELECT bucket, open, high, low, close, volume
        FROM {table_name}
        WHERE instrument = ?
    """
    params = [instrument]

    if start_date:
        query += " AND bucket >= ?"
        params.append(f"{start_date} 00:00:00")
    if end_date:
        query += " AND bucket <= ?"
        params.append(f"{end_date} 23:59:59")

    query += " ORDER BY bucket ASC"

    df = conn.execute(query, params).fetchdf()
    conn.close()

    if df.empty:
        return df

    # Parse bucket column (DuckDB returns TIMESTAMP as datetime already)
    df['bucket'] = pd.to_datetime(df['bucket'])
    df['time'] = df['bucket'].dt.time

    # Filter by time of day if specified
    if start_time and end_time:
        start_t = datetime.strptime(start_time, '%H:%M').time()
        end_t = datetime.strptime(end_time, '%H:%M').time()
        df = df[(df['time'] >= start_t) & (df['time'] <= end_t)]

    return df


# ── Time Region Analysis ─────────────────────────────────────────────

def analyze_time_region(df, start_time, end_time, region_name=None):
    """
    Analyze a single time region from market data.

    Args:
        df: DataFrame with bucket, open, high, low, close, volume
        start_time: e.g., '07:00'
        end_time: e.g., '08:00'
        region_name: optional name for the region

    Returns:
        dict with analysis metrics
    """
    if df.empty:
        return {
            'region_name': region_name or f"{start_time}-{end_time}",
            'start_time': start_time,
            'end_time': end_time,
            'total_bars': 0,
            'date_range': 'N/A',
            'price_direction': 'N/A',
            'total_return': 0,
            'avg_price': 0,
            'high': 0,
            'low': 0,
            'volatility': 0,
            'total_volume': 0,
            'daily_metrics': [],
        }

    # Ensure datetime is parsed
    df = df.copy()
    df['bucket'] = pd.to_datetime(df['bucket'])

    # Calculate per-day metrics
    daily_metrics = []
    for date, day_df in df.groupby(df['bucket'].dt.date):
        if len(day_df) < 2:
            continue

        first_close = day_df['close'].iloc[0]
        last_close = day_df['close'].iloc[-1]
        daily_return = ((last_close - first_close) / first_close) * 100

        daily_metrics.append({
            'date': str(date),
            'start_price': round(first_close, 2),
            'end_price': round(last_close, 2),
            'high': round(day_df['high'].max(), 2),
            'low': round(day_df['low'].min(), 2),
            'return_pct': round(daily_return, 2),
            'direction': 'UP' if daily_return > 0 else 'DOWN' if daily_return < 0 else 'FLAT',
            'volume': int(day_df['volume'].sum()),
            'bar_count': len(day_df),
        })

    # Overall metrics
    first_price = df['close'].iloc[0]
    last_price = df['close'].iloc[-1]
    total_return = ((last_price - first_price) / first_price) * 100

    # Calculate volatility (standard deviation of returns)
    df_sorted = df.sort_values('bucket')
    returns = df_sorted['close'].pct_change().dropna()
    volatility = returns.std() * 100 if len(returns) > 1 else 0

    # Direction summary
    up_days = sum(1 for d in daily_metrics if d['direction'] == 'UP')
    down_days = sum(1 for d in daily_metrics if d['direction'] == 'DOWN')
    total_days = len(daily_metrics)

    if up_days > down_days * 1.5:
        price_direction = 'BULLISH'
    elif down_days > up_days * 1.5:
        price_direction = 'BEARISH'
    else:
        price_direction = 'NEUTRAL'

    return {
        'region_name': region_name or f"{start_time}-{end_time}",
        'start_time': start_time,
        'end_time': end_time,
        'total_bars': len(df),
        'date_range': f"{df['bucket'].min()} to {df['bucket'].max()}",
        'price_direction': price_direction,
        'total_return': round(total_return, 2),
        'avg_price': round(df['close'].mean(), 2),
        'high': round(df['high'].max(), 2),
        'low': round(df['low'].min(), 2),
        'volatility': round(volatility, 2),
        'total_volume': int(df['volume'].sum()),
        'up_days': up_days,
        'down_days': down_days,
        'total_days': total_days,
        'win_rate': round(up_days / total_days * 100, 1) if total_days else 0,
        'daily_metrics': daily_metrics,
    }


def analyze_time_regions(instrument, timeframe, regions, start_date=None, end_date=None):
    """
    Analyze multiple time regions.

    Args:
        instrument: e.g., 'CL'
        timeframe: e.g., '1min' (maps to bars_1min table)
        regions: list of (start_time, end_time, name) tuples
        start_date: optional date filter
        end_date: optional date filter

    Returns:
        list of analysis result dicts
    """
    results = []

    for region in regions:
        if len(region) == 3:
            start_time, end_time, name = region
        else:
            start_time, end_time = region
            name = f"{start_time}-{end_time}"

        print(f"Analyzing region: {start_time}-{end_time} ({name})")

        df = get_data(instrument, timeframe, start_time, end_time, start_date, end_date)
        metrics = analyze_time_region(df, start_time, end_time, name)
        results.append(metrics)

        print(f"   Bars: {metrics['total_bars']} | Direction: {metrics['price_direction']} | "
              f"Return: {metrics['total_return']}% | Win Rate: {metrics['win_rate']}%")

    return results


def get_region_metrics(instrument, timeframe, start_time, end_time,
                       start_date=None, end_date=None):
    """
    Get detailed metrics for a single time region.

    Returns the full analysis dict including daily breakdowns.
    """
    df = get_data(instrument, timeframe, start_time, end_time, start_date, end_date)
    return analyze_time_region(df, start_time, end_time)


def compare_regions(results):
    """
    Create a comparison summary of multiple region analyses.

    Returns a DataFrame suitable for display.
    """
    rows = []
    for r in results:
        rows.append({
            'Region': r['region_name'],
            'Time': f"{r['start_time']}-{r['end_time']}",
            'Bars': r['total_bars'],
            'Direction': r['price_direction'],
            'Return %': r['total_return'],
            'Win Rate %': r['win_rate'],
            'Avg Price': r['avg_price'],
            'High': r['high'],
            'Low': r['low'],
            'Volatility %': r['volatility'],
            'Total Volume': r['total_volume'],
            'Up Days': r['up_days'],
            'Down Days': r['down_days'],
        })

    return pd.DataFrame(rows)


# ── CLI ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Analyze time regions in market data')
    parser.add_argument('--instrument', '-i', default='CL', help='Instrument symbol')
    parser.add_argument('--timeframe', '-t', default='1min', help='Timeframe')
    parser.add_argument('--start-date', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', help='End date (YYYY-MM-DD)')
    parser.add_argument('--regions', nargs='*', default=None,
                        help='Custom regions as "HH:MM-HH:MM Name" (space-separated)')

    args = parser.parse_args()

    if args.regions:
        regions = []
        for r in args.regions:
            parts = r.split(' ', 1)
            time_part = parts[0]
            name = parts[1] if len(parts) > 1 else None
            start, end = time_part.split('-')
            regions.append((start, end, name))
    else:
        regions = DEFAULT_REGIONS

    results = analyze_time_regions(
        args.instrument, args.timeframe, regions,
        args.start_date, args.end_date
    )

    print(f"\n{'='*60}")
    print("Time Region Comparison")
    print('='*60)

    df = compare_regions(results)
    print(df.to_string(index=False))

    print(f"\n{'='*60}")
    print("Detailed Daily Metrics")
    print('='*60)

    for r in results:
        print(f"\n--- {r['region_name']} ({r['start_time']}-{r['end_time']}) ---")
        print(f"   Direction: {r['price_direction']} | Return: {r['total_return']}% | "
              f"Win Rate: {r['win_rate']}% | Volatility: {r['volatility']}%")
        for d in r['daily_metrics']:
            print(f"   {d['date']}: {d['start_price']} → {d['end_price']} "
                  f"({d['return_pct']}%) [{d['direction']}] Vol: {d['volume']}")
