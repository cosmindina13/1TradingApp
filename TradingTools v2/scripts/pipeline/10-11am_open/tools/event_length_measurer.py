"""event_length_measurer.py — Measure event durations and save JSON results.

Uses 1-min bars, 10:00-11:00 UTC window. Baseline = close at 10:00.
An "event" = sustained directional move (>=15 ticks from baseline, >=3 consecutive bars).
Event 1 = first surge. Event 2 = second surge after settling near baseline.
Capped at 11:00 UTC.

The window and the baseline bar are CLI PARAMETERS (Phase 2B-1):
`--window-start` (default 10:00), `--window-end` (default 11:00),
`--baseline-time` (default 10:00). The defaults are the section literals, so the
published numbers reflect the 10-11am window. A session with no bars in the window
is recorded with `status: INSUFFICIENT_DATA` and the sweep continues.

Population: `shared.population.usable_sessions` -- 17 sessions (07-31 / 08-05 /
08-11 are overnight-rollover days: excluded, never "missing").
Authority: `run_section.py` stage `length`.

Saves per-session JSON to findings/ directory for filter building.

USAGE:
    python event_length_measurer.py --all-dates
    python event_length_measurer.py --date 2026-08-14
    python event_length_measurer.py --all-dates --json-only  (no console output)
    python event_length_measurer.py --all-dates --window-start 10:05 --window-end 10:55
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
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[2]))
from shared.population import usable_sessions  # noqa: E402
import duckdb
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)
OUTPUT_DIR = str(_pl.Path(__file__).resolve().parents[1] / "findings")

# The clock is a PARAMETER (Phase 2B-1, V2 verdict R2). These three are only
# argparse defaults -- they equal the values that were buried in the SQL string
# (`09:00:00`/`10:00:00`) and in `baseline = bars[0][3]`, so the published
# numbers cannot move while the defaults are unchanged.
DEFAULT_WINDOW_START = "10:00:00"
DEFAULT_WINDOW_END = "11:00:00"
DEFAULT_BASELINE_TIME = "10:00:00"

TICK_THRESHOLD = 15      # >=15 ticks from baseline = event territory
TICK_SETTLE = 10         # <10 ticks = back near baseline
MIN_SURGE = 3            # min consecutive bars to count as event


def clock_of(value: str) -> str:
    """Normalise `HH:MM` / `HH:MM:SS` to a DB-comparable `HH:MM:SS`."""
    parts = value.strip().split(":")
    if len(parts) == 2:
        return f"{parts[0]}:{parts[1]}:00"
    if len(parts) == 3:
        return value.strip()
    raise ValueError(f"clock must be HH:MM or HH:MM:SS, got {value!r}")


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


def measure_session(date_str, window_start=DEFAULT_WINDOW_START,
                    window_end=DEFAULT_WINDOW_END,
                    baseline_time=DEFAULT_BASELINE_TIME):
    """Measure events for a single session. Returns dict with all metrics.

    Every clock is a parameter (Phase 2B-1). The defaults reproduce the historic
    hardcoded 09:00-10:00 window with a 09:00 baseline, so a default run emits
    the same numbers it always did.
    """
    ws, we = clock_of(window_start), clock_of(window_end)
    bt = clock_of(baseline_time)
    end_hour, end_min = (int(x) for x in we.split(":")[:2])
    import duckdb
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        bars = conn.execute(
            "SELECT bucket, high, low, close, volume FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} {ws}", f"{date_str} {we}"]
        ).fetchall()
    finally:
        conn.close()

    if not bars:
        # Explicit absence (V2 verdict R8). A section that measured zero bars
        # must not look like a session that simply had no event.
        return {
            "date": date_str,
            "has_data": False,
            "status": "INSUFFICIENT_DATA",
            "window": {"start": ws, "end": we, "baseline": bt},
            "note": "no bars in the measurement window",
        }

    # Baseline close: the first bar at/after --baseline-time; with the default
    # (baseline == window start) this is bars[0], exactly as before.
    baseline_bar = next(
        (b for b in bars if b[0].strftime("%H:%M:%S") >= bt), bars[0])
    baseline = baseline_bar[3]  # close of the baseline bar
    baseline_high = baseline_bar[1]
    events = detect_events(bars, baseline)

    # Find absolute peak for classification
    abs_peak = max(bars, key=lambda b: b[1])
    abs_peak_time = abs_peak[0].strftime('%H:%M')
    abs_peak_high = abs_peak[1]

    # Classify by peak timing
    if "10:00" <= abs_peak_time <= "10:15":
        phase = "CLEAR_1000"
    elif abs_peak_time > "10:35":
        phase = "LATE_BUILD"
    elif abs_peak_time < "10:00":
        phase = "PRE_EVENT"
    else:
        phase = "BUILDING"

    result = {
        "date": date_str,
        "has_data": True,
        "status": "OK",
        "window": {"start": ws, "end": we, "baseline": bt},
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
        # Cap event 2 end at the window end (11:00 by default).
        if bars[e2][0].hour >= end_hour and bars[e2][0].minute >= end_min:
            result["event2"]["capped_at_11am"] = True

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
        # Explicit absence, not a vacuous green (V2 verdict R8).
        return {
            "total_sessions": 0,
            "status": "INSUFFICIENT_DATA",
            "note": "no session in the population produced bars in the window",
        }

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


def _contract_writer():
    """Import the shared contract writer without assuming `architecture/` is on sys.path."""
    for parent in _pl.Path(__file__).resolve().parents:
        tools = parent / "architecture" / "tools"
        if (tools / "contract_writer.py").is_file():
            if str(tools) not in sys.path:
                sys.path.insert(0, str(tools))
            import contract_writer  # noqa: PLC0415
            return contract_writer
    raise ImportError(f"architecture/tools/contract_writer.py not found above {_pl.Path(__file__)}")


def write_json(path, payload):
    """Write exactly the bytes `architecture/tools/contract_writer.py` writes.

    `contract_writer.dumps` is `json.dumps(clean(payload), indent=2, allow_nan=False,
    ensure_ascii=True) + "\\n"`, and `Path.write_text` performs the same newline
    translation as the writer's temp file, so a rebuild through this helper reproduces
    the shared writer byte for byte. It is deliberately NOT `write_artifact`, which
    injects `generated_at_utc` - a key this family does not carry.

    Before this helper existed the writes were `json.dump(result, f, indent=2)`, which
    omitted the trailing newline (the evidence on disk predates the fix and is left as
    is; only the next build changes).
    """
    _pl.Path(path).write_text(_contract_writer().dumps(payload), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Measure event durations, save JSON")
    parser.add_argument("--date", help="YYYY-MM-DD (single day)")
    parser.add_argument("--all-dates", action="store_true", help="All available dates")
    parser.add_argument("--json-only", action="store_true", help="Suppress console output")
    parser.add_argument("--window-start", default=DEFAULT_WINDOW_START,
                        help=f"measurement window start, HH:MM[:SS] (default {DEFAULT_WINDOW_START})")
    parser.add_argument("--window-end", default=DEFAULT_WINDOW_END,
                        help=f"measurement window end, HH:MM[:SS] (default {DEFAULT_WINDOW_END})")
    parser.add_argument("--baseline-time", default=DEFAULT_BASELINE_TIME,
                        help=f"bar whose close is the baseline, HH:MM[:SS] (default {DEFAULT_BASELINE_TIME})")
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
        result = measure_session(d, window_start=args.window_start,
                                 window_end=args.window_end,
                                 baseline_time=args.baseline_time)
        all_results.append(result)

        # Per-session JSON
        if result["has_data"]:
            json_path = os.path.join(OUTPUT_DIR, f"{d}_event_data.json")
            write_json(json_path, result)
        else:
            print(f"  SKIP {d}: {result.get('status', 'NO_DATA')} "
                  f"({result.get('note', 'no bars')})", file=sys.stderr)

    # Aggregate JSON
    agg = build_aggregate(all_results)
    agg_path = os.path.join(OUTPUT_DIR, "aggregate_event_data.json")
    write_json(agg_path, agg)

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
