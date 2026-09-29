"""
Import a session's trade data into the central performance DB.

Usage:
    python import_session.py "07-23 2 NQ"
    python import_session.py "path/to/session/Database.sqlite" --name "07-24 NQ"
 
"""
import sqlite3, os, sys, json
from collections import Counter, defaultdict
from statistics import mean, median

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
PERF_DB = os.path.join(PROJECT_DIR, 'data', 'perf.db')
DATA_DIR = "E:/1TradingApp/NinjaTrader Data"

# ── Helpers ──────────────────────────────────────────────────────────

def parse_args():
    if len(sys.argv) < 2:
        print("Usage: python import_session.py <session_name> [--name <override>]")
        print("  e.g. python import_session.py '07-23 2 NQ'")
        sys.exit(1)
    session_name = sys.argv[1]
    override_name = None
    if '--name' in sys.argv:
        idx = sys.argv.index('--name')
        override_name = sys.argv[idx+1]
    return session_name, override_name

def find_db(session_name):
    """Find the trade DB — first check database/ folder, then session folder."""
    db_name = session_name.strip().replace(' ', '_') + '.sqlite'
    db_dir = os.path.join(PROJECT_DIR, 'database')
    db_path = os.path.join(db_dir, db_name)
    if os.path.exists(db_path):
        print(f"📂 Using DB: {db_path}")
        return db_path
    # Fallback: check in the session folder under DATA_DIR
    session_path = os.path.join(DATA_DIR, session_name)
    if os.path.isdir(session_path):
        candidates = [f for f in os.listdir(session_path) if f.endswith('.sqlite')]
        if candidates:
            if 'NinjaTrades_Temp.sqlite' in candidates:
                db_path = os.path.join(session_path, 'NinjaTrades_Temp.sqlite')
            else:
                db_path = os.path.join(session_path, max(candidates, key=lambda f: os.path.getsize(os.path.join(session_path, f))))
            print(f"📂 Using DB: {db_path}")
            return db_path
    print(f"❌ No .sqlite found for session '{session_name}'")
    print(f"   Looked in: {db_path}")
    print(f"   Also looked in: {os.path.join(DATA_DIR, session_name)}")
    sys.exit(1)

def extract_date(session_name):
    """Extract YYYY-MM-DD from session name like '07-23 2 NQ'."""
    import re
    m = re.search(r'(\d{1,2})-(\d{1,2})', session_name)
    if m:
        month, day = m.groups()
        return f"2026-{int(month):02d}-{int(day):02d}"
    return "2026-01-01"

def extract_instrument(session_name):
    parts = session_name.split()
    for p in parts:
        if p.upper() in ('NQ', 'CL', 'ES', 'YM', 'RTY'):
            return p.upper()
    return 'NQ'

# ── Metrics Calculator ───────────────────────────────────────────────

def calc_metrics(trades, session_name):
    """Calculate all metrics from a list of trade dicts."""
    m = {}
    trades_json = json.dumps(trades, default=str)

    total = len(trades)
    wins = [t for t in trades if t['profit'] > 0]
    losses = [t for t in trades if t['profit'] <= 0]
    m['total_trades'] = total
    m['total_pnl'] = round(sum(t['profit'] for t in trades), 2)
    m['win_rate'] = round(len(wins)/total*100, 1) if total else 0
    m['gross_wins'] = round(sum(t['profit'] for t in wins), 2)
    m['gross_losses'] = round(sum(t['profit'] for t in losses), 2)
    m['avg_win'] = round(mean(t['profit'] for t in wins), 2) if wins else 0
    m['avg_loss'] = round(mean(t['profit'] for t in losses), 2) if losses else 0
    m['profit_factor'] = round(abs(m['gross_wins']/m['gross_losses']), 2) if m['gross_losses'] else 999
    m['largest_winner'] = round(max(t['profit'] for t in trades), 2) if trades else 0
    m['largest_loser'] = round(min(t['profit'] for t in trades), 2) if trades else 0

    # Running P&L to find max drawdown
    cum = 0
    max_cum = 0
    dd = 0
    for t in trades:
        cum += t['profit']
        max_cum = max(max_cum, cum)
        dd = max(dd, max_cum - cum)
    m['max_drawdown'] = round(dd, 2)

    # Direction
    for d, label in [('Long', 'long'), ('Short', 'short')]:
        td = [t for t in trades if t['market_position'] == d]
        cnt = len(td)
        m[f'{label}_count'] = cnt
        if cnt:
            m[f'{label}_pnl'] = round(sum(t['profit'] for t in td), 2)
            m[f'{label}_wr'] = round(sum(1 for t in td if t['profit'] > 0)/cnt*100, 1)
            avg_mae = mean(t['mae'] for t in td) if td else 0
            avg_mfe = mean(t['mfe'] for t in td) if td else 0
            m[f'{label}_mfe_mae'] = round(avg_mfe/avg_mae, 2) if avg_mae else 0
        else:
            m[f'{label}_pnl'] = 0
            m[f'{label}_wr'] = 0
            m[f'{label}_mfe_mae'] = 0

    # Exit breakdown
    for en in ['Target1', 'Stop1', 'Close']:
        td = [t for t in trades if t['exit_name'] == en]
        cnt = len(td)
        key = en.lower()
        m[f'{key}_count'] = cnt
        if cnt:
            m[f'{key}_pnl'] = round(sum(t['profit'] for t in td), 2)
            m[f'{key}_wr'] = round(sum(1 for t in td if t['profit'] > 0)/cnt*100, 1)
        else:
            m[f'{key}_pnl'] = 0
            m[f'{key}_wr'] = 0

    # Manual close bleed
    close_trades = [t for t in trades if t['exit_name'] == 'Close']
    close_losses = [t for t in close_trades if t['profit'] <= 0]
    m['manual_close_rate'] = round(len(close_trades)/total*100, 1) if total else 0
    m['manual_close_bleed'] = round(sum(t['profit'] for t in close_losses), 2)

    # Revenge clusters (3+ consecutive losses)
    clusters = []
    current = []
    for t in trades:
        if t['profit'] <= 0:
            current.append(t)
        else:
            if len(current) >= 3:
                clusters.append(list(current))
            current = []
    if len(current) >= 3:
        clusters.append(list(current))
    m['revenge_clusters'] = len(clusters)
    m['revenge_cluster_loss'] = round(sum(t['profit'] for ct in clusters for t in ct), 2)

    # Big losers (>$500)
    m['big_losers_500'] = len([t for t in losses if abs(t['profit']) > 500])

    # Fast trades (<30s)
    fast = [t for t in trades if t['etd'] < 30]
    m['fast_trades_30s'] = len(fast)
    m['fast_trades_pnl'] = round(sum(t['profit'] for t in fast), 2)

    # Swing capture (20+ tick MFE, $100+)
    big_swings = [t for t in trades if t['mfe'] >= 100]
    if big_swings:
        captured = len([t for t in big_swings if t['profit'] > 0])
        m['swing_capture_rate'] = round(captured/len(big_swings)*100, 1)
    else:
        m['swing_capture_rate'] = 0

    # Duration
    etds = [t['etd'] for t in trades]
    m['median_etd'] = round(median(etds), 0) if etds else 0
    m['avg_etd'] = round(mean(etds), 0) if etds else 0

    # ── Tier 1: Risk-adjusted returns ──────────────────────────────
    pnls = [t['profit'] for t in trades]
    avg_pnl = mean(pnls) if pnls else 0
    std_pnl = (sum((x - avg_pnl) ** 2 for x in pnls) / len(pnls)) ** 0.5 if len(pnls) > 1 else 0
    m['sharpe_ratio'] = round(avg_pnl / std_pnl, 2) if std_pnl > 0 else 0

    # Sortino: downside deviation only (std of negative returns)
    losses_pnl = [p for p in pnls if p < 0]
    if losses_pnl:
        avg_loss_pnl = mean(losses_pnl)
        downside_std = (sum((x - avg_loss_pnl) ** 2 for x in losses_pnl) / len(losses_pnl)) ** 0.5
        m['sortino_ratio'] = round(avg_pnl / downside_std, 2) if downside_std > 0 else 0
    else:
        m['sortino_ratio'] = 0

    # ── Tier 3: Calmar Ratio & Recovery Factor ─────────────────────────
    # Calmar Ratio = total_pnl / abs(max_drawdown)
    # (annualized return / max DD; for single session, total P&L ≈ annualized)
    # Recovery Factor = total_pnl / abs(max_drawdown)
    dd = m['max_drawdown']
    if dd > 0:
        m['calmar_ratio'] = round(m['total_pnl'] / dd, 2)
        m['recovery_factor'] = round(m['total_pnl'] / dd, 2)
    else:
        m['calmar_ratio'] = 0
        m['recovery_factor'] = 0

    # ── Tier 1: Expectancy ─────────────────────────────────────────
    win_rate_dec = len(wins) / total if total else 0
    loss_rate_dec = len(losses) / total if total else 0
    m['expectancy_dollar'] = round(win_rate_dec * m['avg_win'] - loss_rate_dec * abs(m['avg_loss']), 2)
    m['expectancy_r'] = round(m['expectancy_dollar'] / abs(m['avg_loss']), 2) if m['avg_loss'] else 0

    # ── Tier 1: Streaks ────────────────────────────────────────────
    streaks = []
    current_streak = 0
    current_type = None
    max_win_streak = 0
    max_loss_streak = 0
    for t in trades:
        is_win = t['profit'] > 0
        if is_win:
            if current_type == 'win':
                current_streak += 1
            else:
                if current_type == 'loss' and current_streak >= 1:
                    streaks.append({'type': 'loss', 'count': current_streak})
                current_type = 'win'
                current_streak = 1
            max_win_streak = max(max_win_streak, current_streak)
        else:
            if current_type == 'loss':
                current_streak += 1
            else:
                if current_type == 'win' and current_streak >= 1:
                    streaks.append({'type': 'win', 'count': current_streak})
                current_type = 'loss'
                current_streak = 1
            max_loss_streak = max(max_loss_streak, current_streak)
    # Don't forget the last streak
    if current_type and current_streak >= 1:
        streaks.append({'type': current_type, 'count': current_streak})

    m['max_win_streak'] = max_win_streak
    m['max_loss_streak'] = max_loss_streak
    m['win_loss_streaks'] = json.dumps(streaks)

    # ── Tier 1: Equity Curve ───────────────────────────────────────
    equity_curve = []
    cum = 0
    for t in trades:
        cum += t['profit']
        equity_curve.append({'trade_number': t['trade_number'], 'cum_pnl': round(cum, 2)})
    m['equity_curve'] = json.dumps(equity_curve)

    # ── Tier 1: P&L by 30-min time bucket ──────────────────────────
    from datetime import datetime as dt
    buckets = {}
    for t in trades:
        try:
            entry_time = dt.strptime(t['entry_time'], '%m/%d/%Y %I:%M:%S %p')
            bucket_hour = entry_time.hour
            bucket_min = (entry_time.minute // 30) * 30
            bucket_key = f"{bucket_hour:02d}:{bucket_min:02d}"
            if bucket_key not in buckets:
                buckets[bucket_key] = {'pnl': 0, 'count': 0}
            buckets[bucket_key]['pnl'] += t['profit']
            buckets[bucket_key]['count'] += 1
        except Exception:
            pass
    time_bucket_data = [{'bucket': k, 'pnl': round(v['pnl'], 2), 'count': v['count']}
                        for k, v in sorted(buckets.items())]
    m['pnl_by_time_bucket'] = json.dumps(time_bucket_data)

    # ── Tier 1: Profit Target Hit Rate ──────────────────────────────
    # A trade "hit T1 before reversing" if MFE >= |entry_price - target1|
    # We approximate: if MFE is positive and significant relative to avg win
    # More precise: check if exit_name == 'Target1' (already counted)
    # Additional: trades where MFE > avg_win but didn't exit at target
    target1_trades = [t for t in trades if t['exit_name'] == 'Target1']
    m['profit_target_hit_rate'] = round(len(target1_trades) / total * 100, 1) if total else 0

    # ── Tier 1: MAE Blowout (>2x median MAE) ──────────────────────
    maes = [abs(t['mae']) for t in trades if t['mae']]
    median_mae = median(maes) if maes else 0
    blowout_trades = [t for t in trades if abs(t['mae']) > 2 * median_mae and median_mae > 0]
    m['mae_blowout_count'] = len(blowout_trades)
    m['mae_blowout_cost'] = round(sum(t['profit'] for t in blowout_trades), 2)

    # ── Tier 1: Direction breakdown (extended) ─────────────────────
    for d, label in [('Long', 'long'), ('Short', 'short')]:
        td = [t for t in trades if t['market_position'] == d]
        cnt = len(td)
        td_wins = [t for t in td if t['profit'] > 0]
        td_losses = [t for t in td if t['profit'] <= 0]
        if td_wins:
            m[f'{label}_avg_win'] = round(mean(t['profit'] for t in td_wins), 2)
        else:
            m[f'{label}_avg_win'] = 0
        if td_losses:
            m[f'{label}_avg_loss'] = round(mean(t['profit'] for t in td_losses), 2)
        else:
            m[f'{label}_avg_loss'] = 0
        gw = sum(t['profit'] for t in td_wins) if td_wins else 0
        gl = abs(sum(t['profit'] for t in td_losses)) if td_losses else 0
        m[f'{label}_profit_factor'] = round(gw / gl, 2) if gl > 0 else 999

    m['trades_json'] = trades_json

    # ── Tier 2: Exit Type Distribution ─────────────────────────────────
    exit_types = {}
    for t in trades:
        et = t['exit_name']
        if et not in exit_types:
            exit_types[et] = {'count': 0, 'pnl': 0}
        exit_types[et]['count'] += 1
        exit_types[et]['pnl'] += t['profit']
    exit_dist = []
    for et, data in exit_types.items():
        exit_dist.append({
            'type': et,
            'count': data['count'],
            'pnl': round(data['pnl'], 2),
            'pct': round(data['count'] / total * 100, 1) if total else 0
        })
    m['exit_type_dist'] = json.dumps(exit_dist)

    # ── Tier 2: P&L Distribution Histogram ─────────────────────────────
    profits = [t['profit'] for t in trades]
    if profits:
        min_pnl = min(profits)
        max_pnl = max(profits)
        # Create 10 buckets
        bucket_size = (max_pnl - min_pnl) / 10 if max_pnl > min_pnl else 1
        buckets = {}
        for p in profits:
            bucket_idx = int((p - min_pnl) / bucket_size) if bucket_size > 0 else 0
            bucket_idx = min(bucket_idx, 9)  # cap at 9
            bucket_key = f"{round(min_pnl + bucket_idx * bucket_size, 2):.0f}"
            if bucket_key not in buckets:
                buckets[bucket_key] = 0
            buckets[bucket_key] += 1
        hist = [{'bucket': k, 'count': v} for k, v in sorted(buckets.items(), key=lambda x: float(x[0]))]
    else:
        hist = []
    m['pnl_histogram'] = json.dumps(hist)

    # ── Tier 2: First Hour P&L ─────────────────────────────────────────
    from datetime import datetime
    try:
        first_hour_trades = []
        for t in trades:
            entry = datetime.strptime(t['entry_time'], '%m/%d/%Y %I:%M:%S %p')
            hour = entry.hour
            # Define first hour as 08:00-09:00 for futures (NQ), 09:30-10:30 for equities
            if hour == 8 or (hour == 9 and entry.minute < 30):
                first_hour_trades.append(t)
        m['first_hour_pnl'] = round(sum(t['profit'] for t in first_hour_trades), 2)
        m['first_hour_trades'] = len(first_hour_trades)
    except Exception:
        m['first_hour_pnl'] = 0
        m['first_hour_trades'] = 0

    # ── Tier 2: Revenge Trade Detection ────────────────────────────────
    try:
        revenge_count = 0
        revenge_pnl = 0
        prev_exit = None
        prev_was_loss = False
        for t in trades:
            entry = datetime.strptime(t['entry_time'], '%m/%d/%Y %I:%M:%S %p')
            if prev_exit is not None and prev_was_loss:
                gap = (entry - prev_exit).total_seconds()
                if gap < 300:  # < 5 minutes
                    revenge_count += 1
                    revenge_pnl += t['profit']
            exit_time = datetime.strptime(t['exit_time'], '%m/%d/%Y %I:%M:%S %p')
            prev_exit = exit_time
            prev_was_loss = t['profit'] <= 0
        m['revenge_trades_count'] = revenge_count
        m['revenge_trades_pnl'] = round(revenge_pnl, 2)
    except Exception:
        m['revenge_trades_count'] = 0
        m['revenge_trades_pnl'] = 0

    # Session duration (first entry → last exit)
    try:
        entries = [datetime.strptime(t['entry_time'], '%m/%d/%Y %I:%M:%S %p') for t in trades]
        exits = [datetime.strptime(t['exit_time'], '%m/%d/%Y %I:%M:%S %p') for t in trades]
        start = min(entries)
        end = max(exits)
        delta = end - start
        hours = int(delta.total_seconds() // 3600)
        minutes = int((delta.total_seconds() % 3600) // 60)
        m['session_duration'] = f"{hours}h {minutes}m" if hours else f"{minutes}m"
    except Exception:
        m['session_duration'] = "N/A"

    return m


# ── Main ─────────────────────────────────────────────────────────────

def main():
    session_name, override_name = parse_args()

    if override_name:
        session_name = override_name

    db_path = find_db(session_name)

    # Connect to session trade DB
    sess_conn = sqlite3.connect(db_path)
    sess_conn.row_factory = sqlite3.Row
    cur = sess_conn.cursor()

    # Check format
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]

    if 'trades' in tables:
        cur.execute("SELECT * FROM trades ORDER BY trade_number ASC")
        trades = [dict(r) for r in cur.fetchall()]

    else:
        print(f"❌ No 'trades' table found in {db_path}. Tables: {tables}")
        sys.exit(1)

    print(f"📊 Found {len(trades)} trades")
    if not trades:
        print("❌ No trades to import")
        sys.exit(1)

    # Calculate metrics
    metrics = calc_metrics(trades, session_name)

    # Connect to perf DB
    perf_conn = sqlite3.connect(PERF_DB)
    perf_cur = perf_conn.cursor()

    # Insert or update session
    session_date = extract_date(session_name)
    instrument = extract_instrument(session_name)

    perf_cur.execute("""
        INSERT INTO sessions (session_name, session_date, instrument, total_trades, session_duration)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(session_name) DO UPDATE SET
            session_date=excluded.session_date,
            instrument=excluded.instrument,
            total_trades=excluded.total_trades,
            session_duration=excluded.session_duration
    """, (session_name, session_date, instrument, metrics['total_trades'], metrics['session_duration']))

    session_id = perf_cur.lastrowid
    if session_id is None:
        perf_cur.execute("SELECT id FROM sessions WHERE session_name=?", (session_name,))
        session_id = perf_cur.fetchone()[0]

    # Insert or update metrics
    col_names = [
        'session_id', 'total_pnl', 'win_rate', 'gross_wins', 'gross_losses',
        'avg_win', 'avg_loss', 'profit_factor', 'max_drawdown', 'largest_winner', 'largest_loser',
        'long_count', 'long_wr', 'long_pnl', 'long_mfe_mae',
        'short_count', 'short_wr', 'short_pnl', 'short_mfe_mae',
        'target1_count', 'target1_pnl', 'target1_wr',
        'stop1_count', 'stop1_pnl', 'stop1_wr',
        'close_count', 'close_pnl', 'close_wr',
        'manual_close_rate', 'manual_close_bleed',
        'revenge_clusters', 'revenge_cluster_loss',
        'big_losers_500', 'fast_trades_30s', 'fast_trades_pnl',
        'swing_capture_rate', 'median_etd', 'avg_etd',
        # Tier 1 new metrics
        'sharpe_ratio', 'sortino_ratio',
        'calmar_ratio', 'recovery_factor',
        'expectancy_dollar', 'expectancy_r',
        'max_win_streak', 'max_loss_streak', 'win_loss_streaks',
        'pnl_by_time_bucket', 'equity_curve',
        'profit_target_hit_rate', 'mae_blowout_count', 'mae_blowout_cost',
        'long_avg_win', 'long_avg_loss', 'long_profit_factor',
        'short_avg_win', 'short_avg_loss', 'short_profit_factor',
        'exit_type_dist', 'pnl_histogram',
        'first_hour_pnl', 'first_hour_trades',
        'revenge_trades_count', 'revenge_trades_pnl',
        'trades_json'
    ]



    values = [session_id] + [metrics.get(c) for c in col_names[1:]]

    placeholders = ','.join(['?' for _ in col_names])
    updates = ','.join([f'{c}=excluded.{c}' for c in col_names[1:]])

    perf_cur.execute(f"""
        INSERT INTO metrics ({','.join(col_names)})
        VALUES ({placeholders})
        ON CONFLICT(session_id) DO UPDATE SET {updates}
    """, values)

    # Fallback: ensure calmar_ratio and recovery_factor are always updated
    # (handles cases where columns were added via ALTER TABLE after initial creation)
    perf_cur.execute("""
        UPDATE metrics
        SET calmar_ratio = ?, recovery_factor = ?
        WHERE session_id = ?
    """, (metrics.get('calmar_ratio', 0), metrics.get('recovery_factor', 0), session_id))

    perf_conn.commit()
    perf_conn.close()
    sess_conn.close()

    print(f"\n✅ Imported '{session_name}' into perf.db")
    print(f"   P&L: ${metrics['total_pnl']:+,.2f}")
    print(f"   Win Rate: {metrics['win_rate']}%")
    print(f"   Trades: {metrics['total_trades']}")
    print(f"   Revenge Clusters: {metrics['revenge_clusters']}")

if __name__ == '__main__':
    main()