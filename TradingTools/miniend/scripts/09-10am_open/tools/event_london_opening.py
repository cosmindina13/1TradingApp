"""event_london_opening.py — London Open (09:00 UTC) event measurement engine.

Runs the 09:00 UTC event analysis across multiple bar resolutions (5, 15, 1 min).
Gracefully skips days with missing data. Outputs per-day and aggregate results.

USAGE:
    python event_london_opening.py --date 2026-08-12
    python event_london_opening.py --date 2026-08-12 --bars 5sec,15sec,1min
    python event_london_opening.py --all-dates
    python event_london_opening.py --all-dates --bars 15sec --aggregate
    python event_london_opening.py --all-dates --bars 15sec --normalized --min-range 14

RESOLUTION STRATEGY:
    Default: 15-sec (optimal for most events). Falls back to whatever's available.
    5-sec:   For explosive sub-2-min events.
    1-min:   Coarse overview, faster queries.

NORMALIZED MODE (--normalized):
    08:58 close = 0% baseline. Peak = 100%. Drop = % of event range erased.
    --min-range: Minimum event range in ticks (default 14; <14t = noisy day).
"""

import argparse
import json
import sys
import statistics
from datetime import datetime, timedelta
from pathlib import Path

# Population is owned by shared/population.py -- do NOT inline a date
# range here. Eleven tools used to carry their own copy of
# 2026-07-30..2026-08-22, which silently returned the WRONG 17 dates
# (it swapped the three September sessions for three rollover days with
# zero bars). One query, one population, every section.
import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "shared" / "population.py").exists())))
from shared.population import usable_sessions  # noqa: E402
from shared.price_normalizer import normalize_surge  # noqa: E402
import duckdb

DB_PATH = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
TICK = 0.25
WINDOW_START = "08:45:00"
WINDOW_END = "09:15:00"

# Sell re-target window: the post-peak fade often starts after 09:15 on
# late-peaking surge days, so the sell scan runs longer than the peak window.
# Peak & buildup stay anchored to the opening WINDOW_END; only the sell scan
# walks SELL_WINDOW_END so late fades are not truncated.
SELL_WINDOW_END = "09:35:00"

# Sell-scan calibration (15-sec default). Baseline is TRAILING (SELL_TRAIL_BARS
# bars immediately before the candidate), not the whole buildup, so a bar is
# judged against its immediate context. Range/volume ratios relaxed from the
# old 2x/2x (which suppressed sell detection on most days).
SELL_TRAIL_BARS = 10
SELL_RNG_RATIO = 1.5
SELL_VOL_RATIO = 2.0
SELL_MIN_DROP_TICKS = 10
SELL_CONTINUE_WINDOW_SEC = 360  # wall-clock continuation step (6 minutes)

# sell_pct_of_buildup divides a REVERSAL size by a BUILDUP (impulse) size, so a
# flat open makes the denominator near zero and the ratio explode (e.g. 1.5-pt
# buildup vs 23-pt fade = 1533%). Two guards, mirroring the normalized-timeline
# noise floor + cap: below SELL_PCT_MIN_BUILDUP_TICKS the ratio is meaningless
# and is emitted as null; above the floor it is clamped to +/-SELL_PCT_CAP_PCT.
SELL_PCT_MIN_BUILDUP_TICKS = 14
SELL_PCT_CAP_PCT = 250

# Resolution settings
RES_CONFIG = {
    "5sec": {"table": "bars_5sec", "factor": 0.05, "label": "5-sec"},
    "15sec": {"table": "bars_15sec", "factor": 0.25, "label": "15-sec"},
    "1min": {"table": "bars_1min", "factor": 1.0, "label": "1-min"},
}

# Thresholds calibrated per resolution
# Base = event_defaults (15-sec calibrated). Finer bars need lower tick thresholds.
RES_THRESHOLDS = {
    "1min": {"resistance_wick_min_ticks": 8, "momentum_range_min_ticks": 40},
    "15sec": {},
    "5sec": {"resistance_wick_min_ticks": 2, "momentum_range_min_ticks": 8},
}


# ---------------------------------------------------------------------------
# EVENT DEFAULTS
# ---------------------------------------------------------------------------
def event_defaults():
    return {
        "BUILDUP_MIN_TICKS": 40,
        "BUILDUP_AVGVOL_MAX": 4000,
        "PEAK_BODY_PCT_OF_RANGE": 0.30,
        "PEAK_VOL_RATIO_MIN": 1.5,
        "PEAK_RANGE_RATIO_MIN": 2.0,
        "SELL_BAR_VOL_RATIO_MIN": 2.0,
        "SELL_BAR_ERASE_PCT_MIN": 0.80,
        "RECOVERY_MIN_PCT_OF_BUILDUP": 0.20,
    }


# ---------------------------------------------------------------------------
# BAR FETCH (graceful: returns empty list if table missing or no data)
# ---------------------------------------------------------------------------
def fetch_bars(conn, table, date_str, start="08:45:00", end="09:15:00"):
    """Fetch bars for a date. Returns empty list if no data or table missing."""
    try:
        # Check table exists
        tables = [r[0] for r in conn.execute("SHOW TABLES").fetchall()]
        if table not in tables:
            return []
        start_ts = f"{date_str} {start}"
        end_ts = f"{date_str} {end}"
        rows = conn.execute(
            f"SELECT bucket, open, high, low, close, volume FROM {table} "
            "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            ["NQ", start_ts, end_ts],
        ).fetchall()
        return rows
    except Exception as e:
        print(f"  WARN: fetch_bars failed for {table} on {date_str}: {e}", file=sys.stderr)
        return []


# ---------------------------------------------------------------------------
# ANALYSIS STAGES
# ---------------------------------------------------------------------------
def find_peak(bars):
    """Return (peak_idx, peak_high) over the whole window, or (None, None)."""
    if len(bars) < 2:
        return None, None
    peak_idx, peak_high = 0, 0.0
    for i, b in enumerate(bars):
        if b[2] > peak_high:
            peak_high = b[2]
            peak_idx = i
    if peak_idx == 0:
        return None, None
    return peak_idx, peak_high


def find_peak_after(bars, event_clock="09:00"):
    """Return (peak_idx, peak_high) for the first bar at/after `event_clock`.

    The London event must be measured on the post-open move. Searching the
    whole 08:45-09:15 window lets a pre-open high win, which previously caused
    silent "no peak found" results on every session.
    """
    hour, minute = (int(part) for part in event_clock.split(":"))
    candidates = [
        (index, bar) for index, bar in enumerate(bars)
        if (bar[0].hour, bar[0].minute) >= (hour, minute)
    ]
    if not candidates:
        return None, None
    peak_idx, peak_bar = max(candidates, key=lambda item: item[1][2])
    if peak_idx == 0:
        # The first post-event bar cannot itself be treated as a completed peak.
        return None, None
    return peak_idx, peak_bar[2]


def scan_sell(bars, peak_idx, peak_high, first_open):
    """Progressive sell scan after peak. Returns dict or None.

    Gate is baseline-relative and trailing: the candidate bar must clear
    SELL_RNG_RATIO x the trailing range AND SELL_VOL_RATIO x the trailing
    volume of the SELL_TRAIL_BARS bars right before it (a genuine
    balance-of-power print), not the diluted whole-buildup mean.
    Continuation runs in wall-clock SELL_CONTINUE_WINDOW_SEC steps so the
    window is resolution-agnostic (6 minutes stays 6 minutes at 15-sec bars,
    not 1.5 minutes).
    """
    if peak_idx is None or peak_idx >= len(bars) - 1:
        return None

    sell_idx = None
    for i in range(peak_idx + 1, len(bars)):
        lo = max(0, i - SELL_TRAIL_BARS)
        base = bars[lo:i]
        trail_avgrng = max(
            sum((b[2] - b[3]) / TICK for b in base) / max(len(base), 1), 1)
        trail_avgvol = max(sum(b[5] for b in base) / max(len(base), 1), 1)
        rng = (bars[i][2] - bars[i][3]) / TICK
        if rng >= SELL_RNG_RATIO * trail_avgrng and bars[i][5] >= SELL_VOL_RATIO * trail_avgvol:
            sell_idx = i
            break
    if sell_idx is None:
        return {"event_ended": False, "end_reason": "no_sell_bar"}

    sell_low = bars[sell_idx][3]
    last_low = sell_low
    window_start = sell_idx + 1
    event_ended = False
    scan_windows = []

    while not event_ended and window_start < len(bars):
        window_end = window_start + 1
        deadline = bars[window_start][0] + timedelta(seconds=SELL_CONTINUE_WINDOW_SEC)
        while window_end < len(bars) and bars[window_end][0] < deadline:
            window_end += 1
        wb = bars[window_start:window_end]
        if not wb:
            break
        window_low = min(b[3] for b in wb)
        drop_ticks = (last_low - window_low) / TICK
        scan_windows.append({
            "window_start_utc": str(bars[window_start][0])[11:16],
            "window_end_utc": str(wb[-1][0])[11:16],
            "low": round(window_low, 2),
            "drop_ticks": round(drop_ticks, 1),
            "continued": drop_ticks >= SELL_MIN_DROP_TICKS,
        })
        if drop_ticks >= SELL_MIN_DROP_TICKS:
            last_low = window_low
            window_start = window_end
        else:
            event_ended = True

    # "not ended" must distinguish a fade that STOPPED from one still falling
    # when the extended window ran out. Without this the two cases are
    # indistinguishable in the evidence.
    end_reason = "stopped" if event_ended else "window_exhausted"

    buildup_ticks = (peak_high - first_open) / TICK
    if buildup_ticks < SELL_PCT_MIN_BUILDUP_TICKS:
        sell_pct = None  # near-zero/negative buildup: ratio is not meaningful
    else:
        raw_pct = (peak_high - sell_low) / TICK / buildup_ticks * 100
        sell_pct = round(max(-SELL_PCT_CAP_PCT, min(SELL_PCT_CAP_PCT, raw_pct)), 1)

    return {
        "bar_utc": str(bars[sell_idx][0]),
        "sell_range_ticks": round((bars[sell_idx][2] - bars[sell_idx][3]) / TICK, 1),
        "sell_vol_ratio": round(bars[sell_idx][5] / max(
            sum(b[5] for b in bars[max(0, sell_idx - SELL_TRAIL_BARS):sell_idx]) / max(SELL_TRAIL_BARS, 1), 1), 2),
        "sell_low": round(sell_low, 2),
        "buildup_ticks": round(buildup_ticks, 1),
        "sell_pct_of_buildup": sell_pct,
        "sell_pct_raw": round((peak_high - sell_low) / max(peak_high - first_open, TICK) * 100, 1),
        "sell_pct_capped": sell_pct is not None and abs((peak_high - sell_low) / TICK / buildup_ticks * 100) > SELL_PCT_CAP_PCT,
        "event_ended": event_ended,
        "end_reason": end_reason,
        "scan_windows": scan_windows,
        "final_low": round(last_low, 2),
    }


def detect_surge(bars, pre_bars_count=5):
    """Detect if any bar after 09:00 has volume > 2× the avg of prior bars."""
    pre_9 = [b for b in bars if b[0].hour < 9 or (b[0].hour == 9 and b[0].minute < 0)]
    if len(pre_9) < pre_bars_count:
        pre_9 = bars[:pre_bars_count] if len(bars) >= pre_bars_count else bars
    if not pre_9:
        return None, 0
    pre_avg_vol = sum(b[5] for b in pre_9) / len(pre_9)
    if pre_avg_vol == 0:
        return None, 0
    after_9 = [b for b in bars if b[0] >= datetime.strptime(f"{b[0].strftime('%Y-%m-%d')} 09:00:00", '%Y-%m-%d %H:%M:%S')]
    surges = [b for b in after_9 if b[5] > 2 * pre_avg_vol]
    if not surges:
        return None, pre_avg_vol
    max_surge = max(surges, key=lambda b: b[5])
    return max_surge, pre_avg_vol


# ---------------------------------------------------------------------------
# RESOLUTION-AWARE THRESHOLD MERGE
# ---------------------------------------------------------------------------
def get_eff_spec(resolution):
    """Return event defaults merged with resolution-specific overrides."""
    base = event_defaults()
    base.update(RES_THRESHOLDS.get(resolution, {}))
    return base


# ---------------------------------------------------------------------------
# MAIN ANALYSIS
# ---------------------------------------------------------------------------
def analyze_event_0900(date_str, resolution="15sec"):
    """Analyze the 09:00 UTC event for one day at one resolution.
    Returns dict with results or None if no data available.
    """
    cfg = RES_CONFIG[resolution]
    conn = None
    try:
        conn = duckdb.connect(DB_PATH, read_only=True)
        bars = fetch_bars(conn, cfg["table"], date_str)
        if not bars:
            return {"date": date_str, "resolution": resolution, "error": "no data"}

        eff_spec = get_eff_spec(resolution)
        first_open = bars[0][1]

        # Find the peak of the POST-open move. The pre-event window is
        # context only; including it in the peak search previously made every
        # session return "no peak found".
        post_open = [b for b in bars if (b[0].hour, b[0].minute) >= (9, 0)]
        first_open = post_open[0][1] if post_open else first_open
        peak_idx, peak_high = find_peak_after(bars, "09:00")
        if peak_idx is None:
            return {"date": date_str, "resolution": resolution, "status": "NO_PEAK",
                    "error": "no post-open peak found",
                    "bar_count": len(bars), "post_open_bars": len(post_open)}

        peak_ts = bars[peak_idx][0].strftime('%H:%M:%S')
        buildup_bars = peak_idx + 1
        buildup_min = buildup_bars * cfg["factor"]

        # Detect surge
        surge_bar, pre_avg_vol = detect_surge(bars)
        surge_info = None
        if surge_bar:
            surge_info = {
                "ts": surge_bar[0].strftime('%H:%M:%S'),
                "volume": surge_bar[5],
                "vol_ratio": round(surge_bar[5] / pre_avg_vol, 1),
            }

        # Normalized measurement over the same 08:58-09:15 opening window the
        # rest of the opening evidence uses. Additive evidence only: existing
        # keys, the peak engine and the sell scan are untouched.
        _ns_rows = [b for b in bars if (b[0].hour, b[0].minute) >= (8, 58) and len(b) >= 6]
        normalized_surge = normalize_surge(
            _ns_rows, start_utc="08:58", end_utc="09:15",
            baseline_utc="08:58", min_range_ticks=14.0, name="london_surge",
        )

        # Sell scan — re-target over an extended window so a fade that starts
        # after 09:15 (late-peak days) is not truncated. Peak/buildup stay
        # anchored to the opening window.
        sell_bars = fetch_bars(conn, cfg["table"], date_str, end=SELL_WINDOW_END) or bars
        sell = scan_sell(sell_bars, peak_idx, peak_high, first_open)

        # Direction: first move after 09:00
        after_9 = [b for b in bars if b[0] >= datetime.strptime(f"{b[0].strftime('%Y-%m-%d')} 09:00:00", '%Y-%m-%d %H:%M:%S')]
        first_move = None
        if after_9:
            first_up = next((b for b in after_9 if b[4] > b[1]), None)
            first_dn = next((b for b in after_9 if b[4] < b[1]), None)
            if first_up and first_dn:
                first_move = "UP" if first_up[0] < first_dn[0] else "DN"
            elif first_up:
                first_move = "UP"
            elif first_dn:
                first_move = "DN"

        # Duration
        total_min = len(bars) * cfg["factor"]

        # Count up/down bars in window
        n_up = sum(1 for b in bars if b[4] > b[1])
        n_dn = sum(1 for b in bars if b[4] < b[1])

        result = {
            "date": date_str,
            "resolution": resolution,
            "label": cfg["label"],
            "bar_count": len(bars),
            "peak_ts": peak_ts,
            "peak_high": round(peak_high, 2),
            "buildup_bars": buildup_bars,
            "buildup_min": round(buildup_min, 1),
            "first_move": first_move,
            "n_up": n_up,
            "n_dn": n_dn,
            "surge": surge_info,
            "normalized_surge": normalized_surge,
            "sell": sell,
            "total_min": round(total_min, 1),
        }
        return result

    except Exception as e:
        return {"date": date_str, "resolution": resolution, "error": str(e)}
    finally:
        if conn:
            conn.close()


def analyze_all_resolutions(date_str, resolutions=None):
    """Run analysis across all specified resolutions for one day."""
    if resolutions is None:
        resolutions = ["5sec", "15sec", "1min"]
    results = {}
    for res in resolutions:
        results[res] = analyze_event_0900(date_str, res)
    return results


def get_all_dates():
    """Get all dates with NQ data in the 08:45-09:15 window."""
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _pop_prov = usable_sessions(conn, table="bars_15sec")
        return days
    finally:
        conn.close()


def check_data_available(date_str):
    """Quick check: does this date have 15-sec data in the window?"""
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        n = conn.execute(
            "SELECT COUNT(*) FROM bars_15sec WHERE instrument='NQ' "
            f"AND bucket >= '{date_str} 08:45:00' AND bucket < '{date_str} 09:15:00'"
        ).fetchone()[0]
        return n > 0
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# AGGREGATE
# ---------------------------------------------------------------------------
def aggregate_results(all_results, resolution="15sec"):
    """Aggregate per-day results across all dates for one resolution."""
    valid = []
    for date_str, data in all_results.items():
        r = data.get(resolution)
        if r and "error" not in r:
            valid.append(r)

    if not valid:
        return {"error": "no valid results"}

    n = len(valid)
    avg_buildup = sum(r["buildup_min"] for r in valid) / n
    avg_sell = 0  # sell not always measured cleanly; approximate from total
    up_days = sum(1 for r in valid if r["first_move"] == "UP")
    dn_days = sum(1 for r in valid if r["first_move"] == "DN")
    surge_days = sum(1 for r in valid if r.get("surge"))

    return {
        "n_sessions": n,
        "first_move_UP": f"{up_days}/{n} = {up_days/n*100:.0f}%",
        "first_move_DN": f"{dn_days}/{n} = {dn_days/n*100:.0f}%",
        "days_with_surge": f"{surge_days}/{n} = {surge_days/n*100:.0f}%",
        "avg_buildup_min": round(avg_buildup, 1),
        "first_move_UP_details": [r["date"] for r in valid if r["first_move"] == "UP"],
        "first_move_DN_details": [r["date"] for r in valid if r["first_move"] == "DN"],
        "per_day": {r["date"]: r for r in valid},
    }


# ---------------------------------------------------------------------------
# NORMALIZED TIMELINE ANALYSIS
# 0% = 08:58 baseline close. Peak = 100%. Drop = % of event range erased.
# ---------------------------------------------------------------------------
def normalized_analysis(resolution="15sec", min_range_ticks=14):
    """Compute normalized timeline metrics across all dates."""
    conn = None
    try:
        conn = duckdb.connect(DB_PATH, read_only=True)
        # Get all valid dates
        table = RES_CONFIG[resolution]["table"]
        factor = RES_CONFIG[resolution]["factor"]
        candidate_days, _pop_prov = usable_sessions(conn, table=table)
        valid_days = []
        for d_str in candidate_days:
            # Quick check: does this date have bars at 08:58?
            n = conn.execute(f"""
                SELECT COUNT(*) FROM {table} WHERE instrument='NQ'
                AND bucket >= '{d_str} 08:58:00' AND bucket < '{d_str} 09:15:00'
            """).fetchone()[0]
            if n > 0:
                valid_days.append(d_str)
        print(f"Sessions: {len(valid_days)}")
        print()

        results = []
        for d_str in valid_days:
            bars = conn.execute(f"""
                SELECT bucket, open, high, low, close, volume
                FROM {table} WHERE instrument='NQ'
                  AND bucket >= '{d_str} 08:58:00' AND bucket < '{d_str} 09:15:00'
                ORDER BY bucket
            """).fetchall()
            if len(bars) < 5:
                continue

            baseline = bars[0][4]  # close at 08:58

            # Find peak AFTER 08:58 (search by index, not string compare)
            idx_0858 = 0
            for i, b in enumerate(bars):
                if (b[0].hour == 8 and b[0].minute >= 58) or b[0].hour >= 9:
                    idx_0858 = i
                    break
            post_baseline = bars[idx_0858:]
            if not post_baseline:
                continue

            peak_idx_in_post = max(range(len(post_baseline)), key=lambda i: post_baseline[i][2])
            peak_high = post_baseline[peak_idx_in_post][2]
            peak_ts = post_baseline[peak_idx_in_post][0].strftime('%H:%M:%S')

            event_range = peak_high - baseline
            event_range_ticks = event_range / TICK
            if event_range_ticks < min_range_ticks:
                continue

            # Floor peak at 40 ticks so % doesn't balloon on tiny events
            floor_peak = None
            if event_range_ticks < 40:
                floor_peak = baseline + 40 * TICK
                peak_high = floor_peak
                event_range = peak_high - baseline
                event_range_ticks = event_range / TICK

            minutes_to_peak = (datetime.strptime(f'{d_str} {peak_ts}', '%Y-%m-%d %H:%M:%S') -
                               datetime.strptime(f'{d_str} 08:58:00', '%Y-%m-%d %H:%M:%S')).total_seconds() / 60

            # Lowest point after peak
            post_peak = post_baseline[peak_idx_in_post:]
            trough_idx = min(range(len(post_peak)), key=lambda i: post_peak[i][3])
            trough_low = post_peak[trough_idx][3]
            trough_ts = post_peak[trough_idx][0].strftime('%H:%M:%S')

            drop_pct = (peak_high - trough_low) / event_range * 100 if event_range > 0 else 0
            last_close = bars[-1][4]
            last_ts = bars[-1][0].strftime('%H:%M:%S')
            last_drop_pct = (peak_high - last_close) / event_range * 100 if event_range > 0 else 0
            drop_amount = peak_high - trough_low
            recovery_pct = (last_close - trough_low) / drop_amount * 100 if drop_amount > 0 else 0

            # Cap % for tiny events (50-40 tick range) so they don't distort averages
            if event_range_ticks < 50 and event_range_ticks >= 40:
                drop_pct = max(-200.0, min(200.0, drop_pct))
                last_drop_pct = max(-200.0, min(200.0, last_drop_pct))
                recovery_pct = max(0.0, min(100.0, recovery_pct))

            results.append({
                'date': d_str, 'baseline': round(baseline, 2),
                'peak_ts': peak_ts, 'peak_high': round(peak_high, 2),
                'event_range_ticks': round(event_range / factor, 1),
                'minutes_to_peak': round(minutes_to_peak, 1),
                'trough_ts': trough_ts, 'trough_low': round(trough_low, 2),
                'drop_pct_of_event': round(drop_pct, 1),
                'last_close': round(last_close, 2), 'last_ts': last_ts,
                'last_drop_pct': round(last_drop_pct, 1),
                'recovery_pct': round(recovery_pct, 1),
            })

        # Print table
        print(f"{'date':12} {'base':>10} {'peak':>10} {'rng':>6} {'min':>5} {'trough':>10} {'drop%':>7} {'last':>10} {'drop%':>7} {'recov':>6}")
        print(f"{'':12} {'08:58':>10} {'HIGH':>10} {'tk':>6} {'to':>5} {'low':>10} {'of_ev':>7} {'close':>10} {'of_ev':>7} {'drop':>6}")
        print("-" * 105)
        for r in results:
            print(f"{r['date']:12} {r['baseline']:>10.2f} {r['peak_high']:>10.2f} {r['event_range_ticks']:>6.1f} {r['minutes_to_peak']:>5.1f} {r['trough_low']:>10.2f} {r['drop_pct_of_event']:>7.1f} {r['last_close']:>10.2f} {r['last_drop_pct']:>7.1f} {r['recovery_pct']:>6.1f}")

        n = len(results)
        if n == 0:
            print("No valid sessions passed the filter.")
            return
        avg_drop = statistics.mean(r['drop_pct_of_event'] for r in results)
        avg_last = statistics.mean(r['last_drop_pct'] for r in results)
        recov_vals = [r['recovery_pct'] for r in results if r['recovery_pct'] > 0]
        avg_recov = statistics.mean(recov_vals) if recov_vals else 0
        avg_min = statistics.mean(r['minutes_to_peak'] for r in results)
        avg_range = statistics.mean(r['event_range_ticks'] for r in results)

        print(f"\n=== AVERAGES ({n} sessions) ===")
        print(f"Avg event range (baseline->peak): {avg_range:.1f} ticks ({avg_min:.1f} min to peak)")
        print(f"Avg peak->trough drop:    {avg_drop:.1f}% of event range")
        print(f"Avg peak->last close:     {avg_last:.1f}% of event range")
        print(f"Avg recovery from trough: {avg_recov:.1f}% of the drop")
        print()
        print("=== INTERPRETATION ===")
        print("0% = at peak (100% of the surge achieved)")
        print("50% = halfway back to baseline (half the surge erased)")
        print("100% = fully erased back to 08:58 baseline")
        print(">100% = dropped below the 08:58 baseline")
        print("Recovery % = what fraction of the drop was recovered by end of window")
        print()
        print("=== PATTERN SUMMARY ===")
        print(f"1. Average event range: {avg_range:.1f} ticks in {avg_min:.1f} min")
        print(f"2. Average drop from peak to trough: {avg_drop:.1f}% of the event range")
        print(f"3. Average last position: {avg_last:.1f}% of the event range below peak")
        print(f"4. Average recovery from trough: {avg_recov:.1f}% of the drop recovered")
        print(f"5. The market surges {avg_range:.1f}t then gives back {avg_drop:.1f}% of it")

        c = conn
        c.close()

    except Exception as e:
        print(f"ERROR in normalized_analysis: {e}")
        if conn:
            conn.close()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args():
    p = argparse.ArgumentParser(
        description="London Open (09:00 UTC) event measurement engine")
    p.add_argument("--date", help="YYYY-MM-DD (single day)")
    p.add_argument("--all-dates", action="store_true", help="Run all available dates")
    p.add_argument("--bars", default="5sec,15sec,1min",
                   help="Comma-separated resolutions (default: 5sec,15sec,1min)")
    p.add_argument("--aggregate", action="store_true",
                   help="Aggregate across all dates (needs --all-dates)")
    p.add_argument("--instrument", default="NQ")
    p.add_argument("--normalized", action="store_true",
                   help="Show normalized timeline (0 pct baseline, peak 100, drop/recovery pct)")
    p.add_argument("--min-range", type=int, default=14,
                   help="Min event range in ticks to include")
    return p.parse_args()


def main():
    args = parse_args()
    resolutions = [r.strip() for r in args.bars.split(",")]
    valid_res = [r for r in resolutions if r in RES_CONFIG]
    if not valid_res:
        print(f"ERROR: no valid resolutions. Choose from: {list(RES_CONFIG.keys())}")
        sys.exit(1)

    if args.all_dates:
        dates = get_all_dates()
        print(f"Running {len(dates)} sessions at {', '.join(valid_res)}...")
    elif args.date:
        dates = [args.date]
    else:
        print("ERROR: --date or --all-dates required")
        sys.exit(1)

    all_results = {}
    for d in dates:
        # Quick data check
        if not check_data_available(d):
            print(f"  SKIP {d}: no data in window")
            continue
        print(f"  ANALYZING {d} at {', '.join(valid_res)}...")
        result = analyze_all_resolutions(d, valid_res)
        all_results[d] = result

    if args.normalized:
        normalized_analysis(resolution=valid_res[0], min_range_ticks=args.min_range)
    elif args.aggregate:
        for res in valid_res:
            agg = aggregate_results(all_results, res)
            print(f"\n=== AGGREGATE ({res}) ===")
            print(json.dumps(agg, indent=2, default=str))
    else:
        print("\n=== RESULTS ===")
        print(json.dumps(all_results, indent=2, default=str))

    # Summary line
    print(f"\nDone. {len(all_results)} sessions processed.")


if __name__ == "__main__":
    main()
