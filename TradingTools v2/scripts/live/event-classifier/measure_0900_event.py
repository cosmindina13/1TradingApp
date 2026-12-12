"""Full 09:00 UTC event analysis: per-day direction, surge, timing."""
import duckdb
from datetime import datetime
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)

def main():
    c = duckdb.connect(DB, read_only=True)
    valid_days = [r[0] for r in c.execute("""
        SELECT DISTINCT CAST(bucket AS DATE) as d FROM bars_15sec
        WHERE instrument='NQ' AND bucket >= '2026-07-30' AND bucket < '2026-08-22'
        ORDER BY d
    """).fetchall()]

    print("=== 09:00 UTC Event — Per-Day Summary (15-sec bars, 08:45-09:15) ===")
    print(f"{'date':12} {'dir':>4} {'first_up':>9} {'first_dn':>9} {'vol_surge':>9} {'peak_ts':>9} {'move>10t':>9}")

    directions = []
    surge_info = []
    all_surges = []

    for d in valid_days:
        d_str = d.isoformat()
        bars = c.execute(f"""
            SELECT bucket, open, high, low, close, volume
            FROM bars_15sec WHERE instrument='NQ'
              AND bucket >= '{d_str} 08:55:00' AND bucket < '{d_str} 09:15:00'
            ORDER BY bucket
        """).fetchall()
        if len(bars) < 10:
            continue

        after_9 = [b for b in bars if b[0] >= datetime.strptime(f'{d_str} 09:00:00', '%Y-%m-%d %H:%M:%S')]
        if not after_9:
            continue

        first_up = next((b for b in after_9 if b[4] > b[1]), None)
        first_dn = next((b for b in after_9 if b[4] < b[1]), None)

        # Vol surge detection
        pre_9 = [b for b in bars if b[0] < datetime.strptime(f'{d_str} 09:00:00', '%Y-%m-%d %H:%M:%S')]
        pre_avg_vol = sum(b[5] for b in pre_9) / max(len(pre_9), 1)
        surge_bars = [b for b in after_9 if b[5] > 2 * pre_avg_vol]
        has_surge = len(surge_bars) > 0

        # Move > 10 ticks from 08:58 to 09:02
        p0858 = next((b for b in bars if b[0] >= datetime.strptime(f'{d_str} 08:58:00', '%Y-%m-%d %H:%M:%S')), None)
        p0902 = next((b for b in bars if b[0] >= datetime.strptime(f'{d_str} 09:02:00', '%Y-%m-%d %H:%M:%S')), None)
        has_move = False
        if p0858 and p0902:
            chg = abs(p0902[4] - p0858[4]) / 0.25
            has_move = chg > 10

        peak_bar = max(bars, key=lambda b: b[2])
        peak_ts = peak_bar[0].strftime('%H:%M')

        if first_up and first_dn:
            dlabel = 'UP' if first_up[0] < first_dn[0] else 'DN'
        elif first_up:
            dlabel = 'UP'
        elif first_dn:
            dlabel = 'DN'
        else:
            dlabel = 'FLAT'
        directions.append(dlabel)

        if has_surge:
            max_surge = max(surge_bars, key=lambda b: b[5])
            surge_info.append(f"  {d_str}: surge at {max_surge[0].strftime('%H:%M:%S')}, vol {max_surge[5]:.0f} ({max_surge[5]/pre_avg_vol:.1f}x avg)")
            all_surges.append({
                'date': d_str,
                'ts': max_surge[0].strftime('%H:%M:%S'),
                'vol': max_surge[5],
                'vol_ratio': max_surge[5] / pre_avg_vol,
                'close': max_surge[4],
                'open': max_surge[1],
            })

        print(f"{d_str:12} {dlabel:>4} {first_up[0].strftime('%H:%M:%S') if first_up else '-':>9} {first_dn[0].strftime('%H:%M:%S') if first_dn else '-':>9} {'YES' if has_surge else 'no':>9} {peak_ts:>9} {'YES' if has_move else 'no':>9}")

    n = len(directions)
    up_count = directions.count('UP')
    dn_count = directions.count('DN')
    flat_count = directions.count('FLAT')
    print(f"\n=== DIRECTION SUMMARY ({n} sessions) ===")
    print(f"First move UP:  {up_count}/{n} = {up_count/n*100:.0f}%")
    print(f"First move DN:  {dn_count}/{n} = {dn_count/n*100:.0f}%")
    print(f"First move FLAT: {flat_count}/{n} = {flat_count/n*100:.0f}%")

    print(f"\n=== VOLUME SURGE ({len(surge_info)}/{n} days) ===")
    for info in surge_info:
        print(info)

    print(f"\n=== SURGE BAR DETAILS ===")
    for s in all_surges:
        print(f"  {s['date']}: {s['ts']} — vol {s['vol']:.0f} ({s['vol_ratio']:.1f}x), O={s['open']:.2f} C={s['close']:.2f}")

    c.close()

if __name__ == "__main__":
    main()
