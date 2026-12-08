"""
Raccoon Query Template — reusable replay data queries.

Usage:
    # 🔒 LIVE COACHING — lock the clock, no future data
    python _raccoon_query.py --date 2026-08-03 --from 07:50 --lock 07:55

    # 📖 POST-SESSION REVIEW — full range, see everything
    python _raccoon_query.py --date 2026-08-03 --from 07:50 --to 08:10

    # 📊 WHOLE SESSION
    python _raccoon_query.py --date 2026-08-03 --from 07:00 --to 08:10

    # Custom levels + compact live mode
    python _raccoon_query.py --date 2026-08-03 --from 07:50 --lock 07:55 --levels 28621,28600 --compact

    # 🍽️ Digestion zone check
    python _raccoon_query.py --date 2026-08-03 --digestion

    # 📊 Hourly OHLC breakdown
    python _raccoon_query.py --date 2026-08-03 --hourly

    # 🏗️ Mid-setup analysis (pre-entry + structural context)
    python _raccoon_query.py --date 2026-08-03 --mid-setup

All times UTC. --lock enforces the no-future-data rule (bars > lock are excluded).
No per-trade script edits — just change the flags.
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime, timedelta

# DB path comes from miniend/_paths.py (canonical root, read in place) — 3 up.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from _paths import REPLAY_DB  # noqa: E402


def parse_args():
    p = argparse.ArgumentParser(description="Raccoon replay query — lock-safe bar analysis")
    p.add_argument("--date", help="Session date YYYY-MM-DD")
    p.add_argument("--from", dest="from_time", default="00:00", help="Start time HH:MM (UTC)")
    p.add_argument("--lock", default=None, help="Lock time HH:MM — exclude bars AFTER this (live coaching)")
    p.add_argument("--to", default=None, help="End time HH:MM — override --lock for post-session review")
    p.add_argument("--instrument", default="NQ", help="Instrument symbol")
    p.add_argument("--levels", default="28621,28600", help="Comma-separated price levels to test")
    p.add_argument("--compact", action="store_true", help="Compact output — hide level tests (live coaching)")
    p.add_argument("--digestion", action="store_true", help="Digestion zone check")
    p.add_argument("--hourly", action="store_true", help="Hourly OHLC breakdown")
    p.add_argument("--mid-setup", action="store_true", help="Mid-setup analysis (pre-entry + structural context)")
    return p.parse_args()


def get_db():
    import duckdb
    con = duckdb.connect(str(REPLAY_DB), read_only=True)
    con.execute("SET TIMEZONE = 'UTC'")
    return con


def print_bar_table(rows):
    """Print bar table with OHLCV + range."""
    print(f"{'':>6} {'Time':>16} {'Open':>10} {'High':>10} {'Low':>10} {'Close':>10} {'Vol':>8} {'Range':>8}")
    for r in rows:
        ts = r[0].strftime('%H:%M')
        rng = r[2] - r[3]
        d = "🟢" if r[4] > r[1] else "🔴"
        print(f"{d} {ts:>14} {r[1]:>10.2f} {r[2]:>10.2f} {r[3]:>10.2f} {r[4]:>10.2f} {r[5]:>8} {rng:>8.2f}")


def query_bars(con, date, instrument, from_time, to_time):
    """Query bars in range."""
    rows = con.execute(f"""
        SELECT bucket, open, high, low, close, volume
        FROM bars_1min
        WHERE date(bucket) = '{date}'
          AND instrument = '{instrument}'
          AND bucket >= TIMESTAMP '{date} {from_time}:00'
          AND bucket <= TIMESTAMP '{date} {to_time}:59'
        ORDER BY bucket
    """).fetchall()
    return rows


def query_bars_raw(con, date, instrument, from_time, to_time, extra_cols=""):
    """Query bars with optional extra columns."""
    cols = "bucket, open, high, low, close, volume" + (f", {extra_cols}" if extra_cols else "")
    rows = con.execute(f"""
        SELECT {cols}
        FROM bars_1min
        WHERE date(bucket) = '{date}'
          AND instrument = '{instrument}'
          AND bucket >= TIMESTAMP '{date} {from_time}:00'
          AND bucket <= TIMESTAMP '{date} {to_time}:59'
        ORDER BY bucket
    """).fetchall()
    return rows


def query_hourly(con, date, instrument, from_hour, to_hour):
    """Query hourly OHLC aggregates."""
    rows = con.execute(f"""
        SELECT
            strftime('%H:00', bucket) as hour,
            MIN(low) as low,
            MAX(high) as high,
            SUM(volume) as vol,
            AVG(delta) as avg_delta
        FROM bars_1min
        WHERE date(bucket) = '{date}' AND instrument = '{instrument}'
          AND bucket >= TIMESTAMP '{date} {from_hour}:00:00'
          AND bucket < TIMESTAMP '{date} {to_hour}:00:00'
        GROUP BY strftime('%H:00', bucket)
        ORDER BY hour
    """).fetchall()
    return rows


def query_vwap_at(con, date, instrument, time_str):
    """Get VWAP at a specific timestamp."""
    row = con.execute(f"""
        SELECT vwap FROM bars_1min
        WHERE date(bucket) = '{date}' AND instrument = '{instrument}'
          AND bucket = TIMESTAMP '{date} {time_str}'
    """).fetchone()
    return row[0] if row else None


def query_latest_vwap(con, date, instrument, time_str):
    """Get latest VWAP at or before a timestamp."""
    row = con.execute(f"""
        SELECT vwap FROM bars_1min
        WHERE date(bucket) = '{date}' AND instrument = '{instrument}'
          AND bucket <= TIMESTAMP '{date} {time_str}:59'
        ORDER BY bucket DESC LIMIT 1
    """).fetchone()
    return row[0] if row else None


def query_overnight_hl(con, date, instrument):
    """Get overnight high/low (before 07:00)."""
    row = con.execute(f"""
        SELECT MAX(high), MIN(low) FROM bars_1min
        WHERE date(bucket) = '{date}' AND instrument = '{instrument}'
          AND bucket < TIMESTAMP '{date} 07:00:00'
    """).fetchone()
    return row


def query_yesterday_hl(con, date, instrument):
    """Get yesterday's high/low."""
    from datetime import datetime, timedelta
    yesterday = (datetime.strptime(date, '%Y-%m-%d') - timedelta(days=1)).strftime('%Y-%m-%d')
    row = con.execute(f"""
        SELECT MAX(high), MIN(low) FROM bars_1min
        WHERE date(bucket) = '{yesterday}' AND instrument = '{instrument}'
    """).fetchone()
    return row


def query_peak_vol(con, date, instrument, start_hour, end_hour):
    """Get peak volume in a time window."""
    row = con.execute(f"""
        SELECT MAX(volume) FROM bars_1min
        WHERE date(bucket) = '{date}' AND instrument = '{instrument}'
          AND bucket >= TIMESTAMP '{date} {start_hour}:00:00'
          AND bucket < TIMESTAMP '{date} {end_hour}:00:00'
    """).fetchone()
    return row[0] if row else 0


def query_hourly_vol(con, date, instrument, hour):
    """Get total volume for a specific hour."""
    row = con.execute(f"""
        SELECT SUM(volume) FROM bars_1min
        WHERE date(bucket) = '{date}' AND instrument = '{instrument}'
          AND strftime('%H:00', bucket) = '{hour}'
    """).fetchone()
    return row[0] if row else 0


def run_bar_table(con, args, rows, to_time):
    """Run the standard bar table + position + level tests + volume + quick read."""
    if not rows:
        print("⚠️ No bars found in range")
        return

    print_bar_table(rows)

    # VWAP at lock/end
    vwap = query_latest_vwap(con, args.date, args.instrument, to_time)
    latest = rows[-1]
    print(f"\n=== POSITION @ {to_time} ===")
    print(f"  Price:  {latest[4]}")
    if vwap:
        print(f"  VWAP:   {latest[4] - vwap:+.2f} ticks")
    print(f"  Range:  {latest[2]} – {latest[3]}")

    # Level tests (skip in compact mode)
    if not args.compact:
        levels = [float(x.strip()) for x in args.levels.split(",") if x.strip()]
        print(f"\n=== LEVEL TESTS ===")
        for r in rows:
            ts = r[0].strftime('%H:%M')
            for lvl in levels:
                if r[3] <= lvl:
                    tag = "BROKE" if r[3] < lvl - 1 else "touched"
                    print(f"  {ts}: {tag} {lvl:.0f} — low={r[3]}")

    # Volume trend (last 5)
    print(f"\n=== VOLUME (last 5 bars) ===")
    for r in rows[-5:]:
        ts = r[0].strftime('%H:%M')
        print(f"  {ts}: Vol={r[5]} Close={r[4]}")

    # Green/red count
    greens = sum(1 for r in rows if r[4] > r[1])
    reds = sum(1 for r in rows if r[4] <= r[1])
    print(f"\n=== BARS: {greens} green / {reds} red ({len(rows)} total) ===")

    # Time-to-London-Open countdown
    if args.lock and not args.to:
        lock_h, lock_m = map(int, args.lock.split(":"))
        end_h, end_m = 8, 0
        remaining = (end_h * 60 + end_m) - (lock_h * 60 + lock_m)
        if remaining > 0:
            print(f"\n=== ⏱ {remaining} min to 08:00 London Open ===")

    # Quick summary for live mode
    if args.lock and not args.to:
        last = rows[-1]
        prev = rows[-2] if len(rows) >= 2 else None
        direction = "SELLING" if last[4] < (prev[4] if prev else last[1]) else "BUYING"
        print(f"\n=== 🦝 QUICK READ ===")
        print(f"  Last bar: {'🔴' if last[4] <= last[1] else '🟢'} close={last[4]} vol={last[5]}")
        print(f"  Trend: {direction}")
        if vwap:
            print(f"  vs VWAP: {last[4] - vwap:+.2f} ticks")


def run_digestion_check(con, args):
    """Digestion zone check — compare hourly volume to London open peak."""
    date = args.date
    instrument = args.instrument

    # London open peak vol (08:00-09:00)
    peak_vol = query_peak_vol(con, date, instrument, "08", "09")
    print(f"London Open peak vol: {peak_vol}")
    print(f"40% threshold: {peak_vol * 0.4:.0f}")

    for hour in ['09:00', '10:00', '11:00', '12:00']:
        vol = query_hourly_vol(con, date, instrument, hour)
        pct = (vol / peak_vol) * 100 if peak_vol else 0
        status = "DIGESTION" if pct < 40 else "NOT DIGESTING"
        print(f"  {hour} UTC: Vol={vol} ({pct:.0f}% of peak) -> {status}")

    # Also show 12:50-13:10 bar table
    print("\n=== 12:50-13:10 UTC (current market) ===")
    rows = query_bars(con, date, instrument, "12:50", "13:10")
    print_bar_table(rows)


def run_hourly_check(con, args):
    """Full hourly OHLC breakdown for the session."""
    date = args.date
    instrument = args.instrument

    print("=== HOURLY OHLC (07:00-15:00 UTC) ===")
    rows = query_hourly(con, date, instrument, "07", "15")

    for r in rows:
        hour = r[0]
        first_ts = con.execute(
            "SELECT MIN(bucket) FROM bars_1min WHERE date(bucket) = ? AND instrument = ? AND strftime('%H:00', bucket) = ?",
            [date, instrument, hour]
        ).fetchone()
        last_ts = con.execute(
            "SELECT MAX(bucket) FROM bars_1min WHERE date(bucket) = ? AND instrument = ? AND strftime('%H:00', bucket) = ?",
            [date, instrument, hour]
        ).fetchone()
        o = con.execute("SELECT open FROM bars_1min WHERE bucket = ?", [first_ts[0]]).fetchone()
        c = con.execute("SELECT close FROM bars_1min WHERE bucket = ?", [last_ts[0]]).fetchone()
        h = con.execute(
            "SELECT MAX(high) FROM bars_1min WHERE date(bucket) = ? AND instrument = ? AND strftime('%H:00', bucket) = ?",
            [date, instrument, hour]
        ).fetchone()
        l = con.execute(
            "SELECT MIN(low) FROM bars_1min WHERE date(bucket) = ? AND instrument = ? AND strftime('%H:00', bucket) = ?",
            [date, instrument, hour]
        ).fetchone()
        print(f"  {hour}  O:{o[0]:>10.2f}  H:{h[0]:>10.2f}  L:{l[0]:>10.2f}  C:{c[0]:>10.2f}  Vol:{r[3]:>8}  d:{r[4]:>10.1f}")

    # 09:20-10:10 window
    print("\n=== 09:20-10:10 UTC (the 'massive boost' window) ===")
    rows = query_bars_raw(con, date, instrument, "09:20", "10:10")
    print_bar_table(rows)

    # 11:55-12:40
    print("\n=== 11:55-12:40 UTC (structural events) ===")
    rows = query_bars(con, date, instrument, "11:55", "12:40")
    print_bar_table(rows)

    # 13:25-14:00
    print("\n=== 13:25-14:00 UTC (US Open) ===")
    rows = query_bars(con, date, instrument, "13:25", "14:00")
    print_bar_table(rows)


def run_mid_setup(con, args):
    """Mid-setup analysis — pre-entry bars + VWAP + overnight/yesterday + structural context."""
    date = args.date
    instrument = args.instrument

    # Pre-entry bars (11:20-11:36)
    print("=== 11:20-11:36 UTC (setup before entry) ===")
    rows = query_bars_raw(con, date, instrument, "11:20", "11:36", "vwap")
    print_bar_table(rows)

    # VWAP at 11:36
    vwap = query_vwap_at(con, date, instrument, "11:36")
    print(f"\nVWAP at 11:36: {vwap if vwap else 'N/A'}")

    # Overnight H/L
    overnight = query_overnight_hl(con, date, instrument)
    print(f"Overnight H/L: {overnight[0]} / {overnight[1]}")

    # Yesterday H/L
    yesterday = query_yesterday_hl(con, date, instrument)
    print(f"Yesterday H/L: {yesterday[0] if yesterday[0] else 'N/A'} / {yesterday[1] if yesterday[1] else 'N/A'}")

    # Structural event context from previous days
    print("\n=== 12:00 UTC Structural Event Context (previous days) ===")
    from datetime import datetime, timedelta
    for d in ['2026-07-27', '2026-07-28', '2026-07-29']:
        try:
            rows = con.execute(f"""
                SELECT bucket, open, high, low, close, volume, delta
                FROM bars_1min
                WHERE date(bucket) = '{d}' AND instrument = '{instrument}'
                  AND bucket >= TIMESTAMP '{d} 11:58:00'
                  AND bucket <= TIMESTAMP '{d} 12:05:00'
                ORDER BY bucket
            """).fetchall()
            if rows:
                print(f"\n  {d}:")
                for r in rows:
                    rng = r[2] - r[3]
                    d2 = "GREEN" if r[4] > r[1] else "RED"
                    print(f"    {r[0].strftime('%H:%M')} {d2:>5} O:{r[1]:>10.2f} C:{r[4]:>10.2f} Vol:{r[5]:>7} d:{r[6]:>8}")
        except Exception:
            pass


def main():
    args = parse_args()

    if not args.date:
        print("❌ Need --date")
        sys.exit(1)

    date = args.date
    instrument = args.instrument
    from_time = args.from_time
    lock_time = args.lock
    to_time = args.to or lock_time

    # ── Mode-specific runs ──
    if args.digestion:
        con = get_db()
        print(f"=== 🍽️ DIGESTION CHECK | {date} | {instrument} ===")
        run_digestion_check(con, args)
        con.close()
        return

    if args.hourly:
        con = get_db()
        print(f"=== 📊 HOURLY OHLC | {date} | {instrument} ===")
        run_hourly_check(con, args)
        con.close()
        return

    if args.mid_setup:
        con = get_db()
        print(f"=== 🏗️ MID-SETUP | {date} | {instrument} ===")
        run_mid_setup(con, args)
        con.close()
        return

    # ── Standard bar-table mode ──
    if not to_time:
        print("❌ Need --lock or --to")
        sys.exit(1)

    mode = "🔒 LIVE (locked)" if args.lock and not args.to else "📖 REVIEW (full range)"
    print(f"=== {mode} | {date} {from_time} → {to_time} | {instrument} ===")

    con = get_db()
    rows = query_bars(con, date, instrument, from_time, to_time)
    run_bar_table(con, args, rows, to_time)
    con.close()


if __name__ == "__main__":
    main()
