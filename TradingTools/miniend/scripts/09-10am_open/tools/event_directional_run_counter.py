"""event_directional_run_counter.py — Measure event durations and save JSON results.

Uses 1-min bars, 09:00-10:00 UTC window. Baseline = close at 09:00.
An "event" = sustained directional move (>=15 ticks from baseline, >=3 consecutive bars).
Event 1 = first surge. Event 2 = second surge after settling near baseline.
Capped at 10:00 UTC.

Saves per-session JSON to findings/ directory for filter building.

USAGE:
    python event_directional_run_counter.py --all-dates
    python event_directional_run_counter.py --date 2026-08-14
    python event_directional_run_counter.py --all-dates --json-only  (no console output)
"""

import argparse
import json
import os
import sys
from collections import Counter
from datetime import datetime, date

# Population is owned by shared/population.py -- do NOT inline a date
# range here. Eleven tools used to carry their own copy of
# 2026-07-30..2026-08-22, which silently returned the WRONG 17 dates
# (it swapped the three September sessions for three rollover days with
# zero bars). One query, one population, every section.
import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "shared" / "population.py").exists())))
from shared.population import usable_sessions  # noqa: E402
import duckdb

DB_PATH = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
OUTPUT_DIR = "E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/findings"
WINDOW_START, WINDOW_END = "09:00:00", "10:00:00"
TICK_THRESHOLD = 15      # >=15 ticks from baseline = event territory
TICK_SETTLE = 10         # <10 ticks = back near baseline
MIN_SURGE = 3            # min consecutive bars to count as event
CUTOFF_HOUR, CUTOFF_MIN = 10, 0


def detect_events(bars, baseline):
    """Find event 1 and event 2 start/end indices.
    Returns [(e1_start, e1_end, direction), ...]
    """
    n = len(bars)
    if n < MIN_SURGE:
        return []

    labels = []
    for i in range(n):
        diff = bars[i][3] - baseline  # close - baseline
        if diff >= TICK_THRESHOLD:
            labels.append("UP")
        elif diff <= -TICK_THRESHOLD:
            labels.append("DOWN")
        elif abs(diff) <= TICK_SETTLE:
            labels.append("FLAT")
        else:
            labels.append("TRANS")

    events = []
    i = 0
    while i < n:
        if labels[i] in ("UP", "DOWN"):
            j = i
            while j < n and labels[j] == labels[i]:
                j += 1
            if j - i >= MIN_SURGE:
                events.append((i, j - 1, labels[i]))
            i = j
        else:
            i += 1

    return events


def get_all_dates():
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _pop_prov = usable_sessions(conn, table="bars_1min")
        return days
    finally:
        conn.close()


def measure_session(date_str):
    """Measure events for a single session. Returns dict with all metrics."""
    import duckdb
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        bars = conn.execute(
            "SELECT bucket, high, low, close, volume FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} 09:00:00", f"{date_str} 10:00:00"]
        ).fetchall()
    finally:
        conn.close()

    if not bars:
        return {"date": date_str, "has_data": False}

    baseline = bars[0][3]  # close at 09:00
    baseline_high = bars[0][1]
    events = detect_events(bars, baseline)

    # Find absolute peak for classification
    abs_peak = max(bars, key=lambda b: b[1])
    abs_peak_time = abs_peak[0].strftime('%H:%M')
    abs_peak_high = abs_peak[1]

    # Classify by peak timing
    if "09:00" <= abs_peak_time <= "09:15":
        phase = "CLEAR_0900"
    elif abs_peak_time > "09:35":
        phase = "LATE_BUILD"
    elif abs_peak_time < "09:00":
        phase = "PRE_EVENT"
    else:
        phase = "BUILDING"

    result = {
        "date": date_str,
        "has_data": True,
        "baseline": round(baseline, 2),
        "abs_peak_high": round(abs_peak_high, 2),
        "abs_peak_time": abs_peak_time,
        "phase": phase,
        "total_bars": len(bars),
    }

    # Event 1 metrics
    if len(events) >= 1:
        s1, e1, dir1 = events[0]
        ev1_start_bucket = bars[s1][0]
        ev1_end_bucket = bars[e1][0]
        ev1_start_idx = s1
        ev1_end_idx = e1
        ev1_len = e1 - s1 + 1
        # Peak during event 1
        ev1_peak = max(bars[s1:e1+1], key=lambda b: b[1])
        # Trough after event 1
        post_e1 = bars[min(e1+1, len(bars)-1):]
        ev1_trough = min(post_e1, key=lambda b: b[2]) if post_e1 else ev1_peak
        # Event 1 stats
        result["event1"] = {
            "start_time": ev1_start_bucket.strftime('%H:%M'),
            "end_time": ev1_end_bucket.strftime('%H:%M'),
            "start_index": ev1_start_idx,
            "end_index": ev1_end_idx,
            "length_bars": ev1_len,
            "length_minutes": ev1_len * 1,  # 1-min bars
            "direction": dir1,
            "peak_high": round(ev1_peak[1], 2),
            "peak_time": ev1_peak[0].strftime('%H:%M'),
            "peak_ticks_above_baseline": round(ev1_peak[1] - baseline, 2),
            "trough_after_high": round(ev1_trough[2], 2),
            "trough_time": ev1_trough[0].strftime('%H:%M'),
            "drop_from_peak_ticks": round(ev1_peak[1] - ev1_trough[2], 2),
            "volume_at_peak": ev1_peak[4],
        }

    # Event 2 metrics
    if len(events) >= 2:
        s2, e2, dir2 = events[1]
        ev2_start_bucket = bars[s2][0]
        ev2_end_bucket = bars[e2][0]
        ev2_len = e2 - s2 + 1
        ev2_peak = max(bars[s2:e2+1], key=lambda b: b[1])
        result["event2"] = {
            "start_time": ev2_start_bucket.strftime('%H:%M'),
            "end_time": ev2_end_bucket.strftime('%H:%M'),
            "start_index": s2,
            "end_index": e2,
            "length_bars": ev2_len,
            "length_minutes": ev2_len,
            "direction": dir2,
            "peak_high": round(ev2_peak[1], 2),
            "peak_time": ev2_peak[0].strftime('%H:%M'),
            "peak_ticks_above_baseline": round(ev2_peak[1] - baseline, 2),
            "volume_at_peak": ev2_peak[4],
        }
        # Cap event 2 end at 10:00
        if bars[e2][0].hour >= CUTOFF_HOUR and bars[e2][0].minute >= CUTOFF_MIN:
            result["event2"]["capped_at_10am"] = True

    # No events detected
    if len(events) == 0:
        result["event1"] = None
        result["event2"] = None
        result["note"] = "No sustained event detected (all bars within +/-15 ticks of baseline)"

    # No event 2
    if len(events) == 1:
        result["event2"] = None
        result["note"] = "Single event detected (no second surge)"

    # Volume stats
    all_vol = [b[4] for b in bars]
    result["avg_volume"] = round(sum(all_vol) / len(all_vol))
    result["max_volume"] = max(all_vol)
    result["volume_ratio_peak_to_avg"] = round(max(all_vol) / (sum(all_vol)/len(all_vol)), 2) if all_vol else 0

    return result


def build_aggregate(all_results):
    """Build aggregate statistics across all sessions."""
    valid = [r for r in all_results if r.get("has_data")]
    n = len(valid)
    if n == 0:
        return {"total_sessions": 0}

    # Phase distribution
    phases = Counter(r["phase"] for r in valid)

    # Event 1 stats
    ev1_lens = [r["event1"]["length_bars"] for r in valid if r.get("event1")]
    ev1_starts = [r["event1"]["start_time"] for r in valid if r.get("event1")]
    ev1_ends = [r["event1"]["end_time"] for r in valid if r.get("event1")]
    ev1_directions = [r["event1"]["direction"] for r in valid if r.get("event1")]
    ev1_ticks = [r["event1"]["peak_ticks_above_baseline"] for r in valid if r.get("event1")]
    ev1_drops = [r["event1"]["drop_from_peak_ticks"] for r in valid if r.get("event1")]

    # Event 2 stats
    ev2_lens = [r["event2"]["length_bars"] for r in valid if r.get("event2")]
    ev2_starts = [r["event2"]["start_time"] for r in valid if r.get("event2")]
    ev2_ends = [r["event2"]["end_time"] for r in valid if r.get("event2")]
    ev2_directions = [r["event2"]["direction"] for r in valid if r.get("event2")]
    ev2_ticks = [r["event2"]["peak_ticks_above_baseline"] for r in valid if r.get("event2")]

    agg = {
        "total_sessions": n,
        "date_range": f"{valid[0]['date']} to {valid[-1]['date']}",
        "phase_distribution": dict(phases),
        "event1": {
            "days_detected": len(ev1_lens),
            "avg_length_bars": round(sum(ev1_lens)/len(ev1_lens), 1) if ev1_lens else None,
            "avg_length_minutes": round(sum(ev1_lens)/len(ev1_lens)) if ev1_lens else None,
            "avg_start": Counter(ev1_starts).most_common(1)[0][0] if ev1_starts else None,
            "avg_end": Counter(ev1_ends).most_common(1)[0][0] if ev1_ends else None,
            "avg_peak_ticks": round(sum(ev1_ticks)/len(ev1_ticks), 1) if ev1_ticks else None,
            "avg_drop_ticks": round(sum(ev1_drops)/len(ev1_drops), 1) if ev1_drops else None,
            "directions": dict(Counter(ev1_directions)),
            "lengths": ev1_lens,
            "starts": ev1_starts,
            "ends": ev1_ends,
        },
        "event2": {
            "days_detected": len(ev2_lens),
            "avg_length_bars": round(sum(ev2_lens)/len(ev2_lens), 1) if ev2_lens else None,
            "avg_length_minutes": round(sum(ev2_lens)/len(ev2_lens)) if ev2_lens else None,
            "avg_start": Counter(ev2_starts).most_common(1)[0][0] if ev2_starts else None,
            "avg_end": Counter(ev2_ends).most_common(1)[0][0] if ev2_ends else None,
            "avg_peak_ticks": round(sum(ev2_ticks)/len(ev2_ticks), 1) if ev2_ticks else None,
            "directions": dict(Counter(ev2_directions)),
            "lengths": ev2_lens,
            "starts": ev2_starts,
            "ends": ev2_ends,
        },
    }
    return agg


def main():
    parser = argparse.ArgumentParser(description="Measure event durations, save JSON")
    parser.add_argument("--date", help="YYYY-MM-DD (single day)")
    parser.add_argument("--all-dates", action="store_true", help="All available dates")
    parser.add_argument("--json-only", action="store_true", help="Suppress console output")
    args = parser.parse_args()

    # Ensure output dir
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if args.all_dates:
        dates = get_all_dates()
    elif args.date:
        dates = [args.date]
    else:
        print("ERROR: --date or --all-dates required"); sys.exit(1)

    all_results = []
    for d in dates:
        result = measure_session(d)
        all_results.append(result)

        # Per-session JSON
        if result["has_data"]:
            json_path = os.path.join(OUTPUT_DIR, f"{d}_event_data.json")
            with open(json_path, 'w') as f:
                json.dump(result, f, indent=2)

    # Aggregate JSON
    agg = build_aggregate(all_results)
    agg_path = os.path.join(OUTPUT_DIR, "aggregate_event_data.json")
    with open(agg_path, 'w') as f:
        json.dump(agg, f, indent=2)

    if not args.json_only:
        # Console summary
        valid = [r for r in all_results if r.get("has_data")]
        n = len(valid)
        print(f"\n{'='*60}")
        print(f"Results saved to: {OUTPUT_DIR}/")
        print(f"Sessions: {n} | Aggregate: {agg_path}")
        print(f"{'='*60}")

        if n > 0:
            phases = Counter(r["phase"] for r in valid)
            print(f"\nPhase distribution:")
            for p, c in sorted(phases.items(), key=lambda x: -x[1]):
                print(f"  {p:12} ({c}/{n} = {c/n*100:.0f}%)")

            e1 = agg["event1"]
            if e1["days_detected"] > 0:
                print(f"\nEvent 1 (avg): {e1['avg_length_bars']} bars ({e1['avg_length_minutes']} min)")
                print(f"  Start: {e1['avg_start']} | End: {e1['avg_end']}")
                print(f"  Avg peak: +{e1['avg_peak_ticks']} ticks | Avg drop: {e1['avg_drop_ticks']} ticks")
                print(f"  Directions: {e1['directions']}")

            e2 = agg["event2"]
            if e2["days_detected"] > 0:
                print(f"\nEvent 2 (avg): {e2['avg_length_bars']} bars ({e2['avg_length_minutes']} min)")
                print(f"  Start: {e2['avg_start']} | End: {e2['avg_end']}")
                print(f"  Avg peak: +{e2['avg_peak_ticks']} ticks")
                print(f"  Directions: {e2['directions']}")

            print(f"\nPer-session JSON files: {len(valid)} files written")

        print(f"\nDone.")


if __name__ == "__main__":
    main()
