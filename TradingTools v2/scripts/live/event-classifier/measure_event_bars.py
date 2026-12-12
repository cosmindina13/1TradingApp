"""Measure average buildup/sell durations for the 09:00 UTC event across all NQ sessions.
Compares 1-min and 15-sec bar resolutions to determine optimal bar size for the 09:00 event.
"""
import duckdb
from datetime import datetime
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
TICK = 0.25
WINDOW_START = "08:45:00"
WINDOW_END = "09:15:00"

def get_valid_days(c):
    days = c.execute("""
        SELECT DISTINCT CAST(bucket AS DATE) as d FROM bars_15sec
        WHERE instrument='NQ' AND bucket >= '2026-07-30' AND bucket < '2026-08-22'
        ORDER BY d
    """).fetchall()
    valid = []
    for d in days:
        n = c.execute(f"""
            SELECT COUNT(*) FROM bars_15sec WHERE instrument='NQ'
              AND bucket >= '{d[0]} 08:45:00' AND bucket < '{d[0]} 09:15:00'
        """).fetchone()
        if n[0] > 0:
            valid.append(d[0].isoformat())
    return valid

def analyze_bars(c, resolution, table, date_str):
    """Returns (buildup_minutes, sell_minutes, total_minutes, peak_ts, bars_detail) or None."""
    factor = {"1min": 1.0, "15sec": 0.25, "5sec": 0.05}[resolution]
    bars = c.execute(f"""
        SELECT bucket, open, high, low, close, volume
        FROM {table} WHERE instrument='NQ'
          AND bucket >= '{date_str} {WINDOW_START}' AND bucket < '{date_str} {WINDOW_END}'
        ORDER BY bucket
    """).fetchall()
    if len(bars) < 10:
        return None

    # Find peak (highest high) — the local high before/at the 09:00 surge
    peak_idx = 0
    peak_high = 0.0
    for i, b in enumerate(bars):
        if b[2] > peak_high:
            peak_high = b[2]
            peak_idx = i
    if peak_idx == 0:
        return None

    peak_ts = bars[peak_idx][0].strftime('%H:%M:%S')
    buildup_bars = peak_idx + 1
    buildup_min = buildup_bars * factor

    # Find first significant sell bar after peak
    buildup_avgvol = max(sum(b[5] for b in bars[:peak_idx+1]) / max(peak_idx+1, 1), 1)
    buildup_avgrange = max(
        sum((bars[i][2]-bars[i][3])/TICK for i in range(peak_idx+1)) / max(peak_idx+1, 1), 1)

    sell_idx = None
    for i in range(peak_idx+1, len(bars)):
        rng = (bars[i][2]-bars[i][3])/TICK
        if rng >= 1.5 * buildup_avgrange and bars[i][5] >= 1.5 * buildup_avgvol:
            sell_idx = i
            break

    # Progressive scan for the fade
    MIN_DROP_TICKS = 10
    WINDOW_BARS = int(round(6 / factor))  # 6-min window in bars

    if sell_idx is None:
        sell_bars = len(bars) - peak_idx - 1
        total_bars = len(bars)
    else:
        last_low = bars[sell_idx][3]
        ws = sell_idx + 1
        sell_bars = 0
        ended = False
        while not ended and ws < len(bars):
            we = min(ws + WINDOW_BARS, len(bars))
            wb = bars[ws:we]
            if not wb: break
            wl = min(b[3] for b in wb)
            dt = (last_low - wl) / TICK
            sell_bars += we - ws
            if dt >= MIN_DROP_TICKS:
                last_low = wl
                ws = we
            else:
                ended = True
        total_bars = ws

    sell_min = sell_bars * factor
    total_min = total_bars * factor

    return {
        'buildup_min': buildup_min, 'sell_min': sell_min, 'total_min': total_min,
        'peak_ts': peak_ts, 'buildup_bars': buildup_bars, 'sell_bars': sell_bars,
        'n_bars_total': total_bars,
    }

def main():
    c = duckdb.connect(DB, read_only=True)
    valid_days = get_valid_days(c)
    print(f"Valid sessions with 08:45-09:15 data: {len(valid_days)}")
    print(f"Dates: {', '.join(valid_days[:5])}...{valid_days[-1]}")
    print()

    results_15sec = []
    results_1min = []

    for d in valid_days:
        r15 = analyze_bars(c, "15sec", "bars_15sec", d)
        r1 = analyze_bars(c, "1min", "bars_1min", d)
        if r15:
            results_15sec.append((d, r15))
        if r1:
            results_1min.append((d, r1))

    def stats(results, label):
        n = len(results)
        if n == 0:
            print(f"{label}: NO DATA"); return
        avg_b = sum(r[1]['buildup_min'] for r in results) / n
        avg_s = sum(r[1]['sell_min'] for r in results) / n
        avg_t = sum(r[1]['total_min'] for r in results) / n
        avg_bb = sum(r[1]['buildup_bars'] for r in results) / n
        avg_sb = sum(r[1]['sell_bars'] for r in results) / n
        print(f"=== {label} ({n} sessions) ===")
        print(f"  Avg buildup:  {avg_b:.1f} min ({avg_bb:.0f} bars)")
        print(f"  Avg sell:     {avg_s:.1f} min ({avg_sb:.0f} bars)")
        print(f"  Avg total:    {avg_t:.1f} min")
        mn_b = min(r[1]['buildup_min'] for r in results)
        mx_b = max(r[1]['buildup_min'] for r in results)
        mn_s = min(r[1]['sell_min'] for r in results)
        mx_s = max(r[1]['sell_min'] for r in results)
        print(f"  Buildup range: {mn_b:.1f}-{mx_b:.1f} min")
        print(f"  Sell range:    {mn_s:.1f}-{mx_s:.1f} min")
        print(f"  {'date':12} {'peak':>8} {'buil_m':>7} {'sell_m':>7} {'total_m':>8}")
        for date_str, r in results:
            print(f"  {date_str:12} {r['peak_ts']:>8} {r['buildup_min']:7.1f} {r['sell_min']:7.1f} {r['total_min']:8.1f}")
        print()

    stats(results_15sec, "15-sec bars (09:00 event)")
    stats(results_1min, "1-min bars (09:00 event)")

    # 5-sec comparison on a few representative days
    print("=== 5-sec bars (spot check on 2026-08-12) ===")
    r5 = analyze_bars(c, "5sec", "bars_5sec", "2026-08-12")
    if r5:
        print(f"  2026-08-12: buildup={r5['buildup_min']:.1f} min ({r5['buildup_bars']} bars), "
              f"sell={r5['sell_min']:.1f} min ({r5['sell_bars']} bars), "
              f"total={r5['total_min']:.1f} min ({r5['n_bars_total']} bars)")

    print("=== RESOLUTION RECOMMENDATION FOR 09:00 EVENT ===")
    if results_15sec:
        avg_b = sum(r[1]['buildup_min'] for r in results_15sec) / len(results_15sec)
        avg_s = sum(r[1]['sell_min'] for r in results_15sec) / len(results_15sec)
        avg_t = avg_b + avg_s
        print(f"Average event duration: {avg_t:.1f} min (buildup {avg_b:.1f} + sell {avg_s:.1f})")
        print()
        print("Bar-size guidance:")
        print(f"  15-sec: {avg_b*4:.0f} buildup bars, {avg_s*4:.0f} sell bars — OPTIMAL for most analysis")
        print(f"  1-min:  {avg_b:.0f} buildup bars, {avg_s:.0f} sell bars — coarse, misses fine detail")
        print(f"  5-sec:  {avg_b*12:.0f} buildup bars, {avg_s*12:.0f} sell bars — overkill for avg events")
        print(f"  USE 15-sec as default; switch to 5-sec when buildup < 2 min or sell < 1 min")

    c.close()

if __name__ == "__main__":
    main()
