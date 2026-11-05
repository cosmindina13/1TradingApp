"""legs.py — the 09–10am leg owner (merged from two tools, V2 Phase C2).

ONE segmenter, TWO threshold sets, both CALLER-SUPPLIED. They are not the same
measurement and they must never be collapsed into one number:

  1. **Sustained leg (15-tick set)** — `measure_session()`.
     Baseline = the 09:00 close. A bar is UP/DOWN once it is >= `threshold_ticks`
     (default 15) from that baseline, FLAT within `settle_ticks` (default 10), else
     TRANSITION. A run of >= `min_bars` (default 3) same-label bars is event 1;
     the next such run is event 2. Window 09:00–10:00, 1-min bars, capped at 10:00.
     (was `event_directional_run_counter.py`)

  2. **Phase leg (20-tick set)** — `classify_session()`.
     Scans 08:45–10:00 as ONE sequence, splits it on genuine `end_opp_bars`
     (default 3) opposite-direction bars, keeps legs whose signed net exceeds
     `start_ticks` (default 20) over more than `start_min_bars` (default 3) bars,
     then buckets each leg by its START zone: EARLY_LEG 09:00–09:24,
     LATE_LEG 09:25–09:59, OTHER (persistent whole-window legs are forced to OTHER).
     (was `event_leg_segmenter.py`)

Why the two sets stay separate: the 15-tick set is BASELINE-RELATIVE (how far from
the 09:00 close a bar has travelled) and describes how a session is built; the
20-tick set is LEG-RELATIVE (how far one continuous run travelled) and describes
the structure a reader sees. Changing either value changes every published `/17`
rate, so they are parameters passed by the caller (`pipelines/build_event_data.py`),
not module-level switches.

Net / range / path arithmetic comes from `shared/measurements.py::segment_metrics`;
this module owns windows, thresholds and labels, not the HOW.

USAGE
    python legs.py --date 2026-08-12                 # both sets, printed
    python legs.py --all-dates --aggregate --json    # phase legs + aggregate
    python legs.py --all-dates --mode sustained      # 15-tick set only
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter

# Population is owned by shared/population.py -- do NOT inline a date range here.
import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "shared" / "population.py").exists())))
from shared.population import usable_sessions  # noqa: E402
from shared.measurements import segment_metrics  # noqa: E402
import duckdb

DB_PATH = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
OUTPUT_DIR = "E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/findings"
TICK = 0.25                 # NQ tick size -> 4 ticks per point

# ---------------------------------------------------------------------------
# The two threshold sets. DEFAULTS ONLY — every caller passes them explicitly.
# ---------------------------------------------------------------------------
#: Set 1 — sustained leg, baseline-relative (was event_directional_run_counter).
SUSTAINED_DEFAULTS = {
    "threshold_ticks": 15,   # >=15 ticks from baseline = event territory
    "settle_ticks": 10,      # <10 ticks = back near baseline
    "min_bars": 3,           # min consecutive bars to count as an event
}
WINDOW_START, WINDOW_END = "09:00:00", "10:00:00"
CUTOFF_HOUR, CUTOFF_MIN = 10, 0

#: Set 2 — phase leg, leg-relative (was event_leg_segmenter).
PHASE_DEFAULTS = {
    "start_ticks": 20,       # a leg qualifies at >20 ticks = >5.0 points net
    "start_min_bars": 3,     # ... over more than 3 same-direction 1-min bars
    "end_opp_bars": 3,       # 3 consecutive opposite bars ends the leg
}
MIN_REPORT_PTS = 15.0        # only report legs with >= this net pts (filters slivers)
SCAN_LO, SCAN_HI = 525, 600          # scan 08:45 - 10:00 for full structure
EARLY_LO, EARLY_HI = 540, 564        # 09:00 - 09:24
LATE_LO, LATE_HI = 565, 599          # 09:25 - 09:59
WINDOWS = [
    ("EARLY_LEG", EARLY_LO, EARLY_HI),
    ("LATE_LEG", LATE_LO, LATE_HI),
]


def get_all_dates():
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _pop_prov = usable_sessions(conn, table="bars_1min")
        return days
    finally:
        conn.close()


def net_points(rows):
    """Signed close-open over a contiguous block, via the shared primitive.

    Exposed so a window-based classifier (e.g. the 09:15-10:00 pattern tool)
    reads its net from the leg owner instead of re-deriving close-open inline.
    """
    return segment_metrics(rows)["net_points"]


# ===========================================================================
# SET 1 — sustained leg (15-tick, baseline-relative). 09:00-10:00, 1-min bars.
# ===========================================================================
def detect_events(bars, baseline, threshold_ticks=15, settle_ticks=10, min_bars=3):
    """Find event 1 and event 2 start/end indices. Returns [(start, end, dir), ...]."""
    n = len(bars)
    if n < min_bars:
        return []

    labels = []
    for i in range(n):
        diff = bars[i][3] - baseline  # close - baseline
        if diff >= threshold_ticks:
            labels.append("UP")
        elif diff <= -threshold_ticks:
            labels.append("DOWN")
        elif abs(diff) <= settle_ticks:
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
            if j - i >= min_bars:
                events.append((i, j - 1, labels[i]))
            i = j
        else:
            i += 1

    return events


def measure_session(date_str, threshold_ticks=15, settle_ticks=10, min_bars=3):
    """Measure sustained events for one session (the 15-tick set).

    Bar rows are (bucket, high, low, close, volume).
    """
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        bars = conn.execute(
            "SELECT bucket, high, low, close, volume FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} {WINDOW_START}", f"{date_str} {WINDOW_END}"]
        ).fetchall()
    finally:
        conn.close()

    if not bars:
        return {"date": date_str, "has_data": False}

    baseline = bars[0][3]  # close at 09:00
    events = detect_events(bars, baseline, threshold_ticks=threshold_ticks,
                           settle_ticks=settle_ticks, min_bars=min_bars)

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
            "start_index": s1,
            "end_index": e1,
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
    """Aggregate the sustained-leg (15-tick) results across sessions."""
    valid = [r for r in all_results if r.get("has_data")]
    n = len(valid)
    if n == 0:
        return {"total_sessions": 0}

    phases = Counter(r["phase"] for r in valid)

    ev1_lens = [r["event1"]["length_bars"] for r in valid if r.get("event1")]
    ev1_starts = [r["event1"]["start_time"] for r in valid if r.get("event1")]
    ev1_ends = [r["event1"]["end_time"] for r in valid if r.get("event1")]
    ev1_directions = [r["event1"]["direction"] for r in valid if r.get("event1")]
    ev1_ticks = [r["event1"]["peak_ticks_above_baseline"] for r in valid if r.get("event1")]
    ev1_drops = [r["event1"]["drop_from_peak_ticks"] for r in valid if r.get("event1")]

    ev2_lens = [r["event2"]["length_bars"] for r in valid if r.get("event2")]
    ev2_starts = [r["event2"]["start_time"] for r in valid if r.get("event2")]
    ev2_ends = [r["event2"]["end_time"] for r in valid if r.get("event2")]
    ev2_directions = [r["event2"]["direction"] for r in valid if r.get("event2")]
    ev2_ticks = [r["event2"]["peak_ticks_above_baseline"] for r in valid if r.get("event2")]

    return {
        "total_sessions": n,
        "date_range": f"{valid[0]['date']} to {valid[-1]['date']}",
        "phase_distribution": dict(phases),
        "thresholds": dict(SUSTAINED_DEFAULTS),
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


# ===========================================================================
# SET 2 — phase leg (20-tick, leg-relative). 08:45-10:00, 1-min bars.
# ===========================================================================
def fetch_bars(conn, date_str, lo="08:45:00", hi="10:00:00"):
    try:
        return conn.execute(
            "SELECT bucket, open, high, low, close FROM bars_1min "
            "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            ["NQ", f"{date_str} {lo}", f"{date_str} {hi}"],
        ).fetchall()
    except Exception as e:
        print(f"  WARN: {e}", file=sys.stderr)
        return []


def bar_sign(b):
    """+1 / -1 / 0 from open->close (real market direction)."""
    d = b[4] - b[1]       # close - open
    if d > 0:
        return 1
    if d < 0:
        return -1
    return 0


def build_event(bars, run, start_ticks=20, start_min_bars=3):
    """Build one leg record from a contiguous run of bar indices.

    Bar rows are (bucket, open, high, low, close) as selected by fetch_bars.
    Index positions are therefore 1=open, 2=high, 3=low, 4=close.
    """
    metrics = segment_metrics([bars[k] for k in run])
    net = metrics["net_points"]      # signed; drives direction and qualification
    rng = metrics["range_points"]
    start_t = bars[run[0]][0]
    end_t = bars[run[-1]][0]
    dur = (end_t - start_t).seconds // 60 if len(run) > 0 else len(run)
    net_pts = round(abs(net), 2)
    qualifies = (len(run) > start_min_bars) and (abs(net) > start_ticks * TICK)
    return {
        "start_time": start_t.strftime('%H:%M'),
        "end_time": end_t.strftime('%H:%M'),
        "duration_min": dur if dur > 0 else len(run),
        "bars": len(run),
        "direction": "UP" if net > 0 else "DOWN",
        "net_pts": net_pts,
        "net_ticks": round(net_pts / TICK, 1),
        "range_pts": round(rng, 2),
        "range_ticks": round(rng / TICK, 1),
        "qualifies": qualifies,
    }


def detect_legs(bars, start_ticks=20, start_min_bars=3, end_opp_bars=3):
    """Scan the FULL range, splitting into legs by genuine opposite-bar reversals.

    Returns a list of qualifying event dicts (legs that clear `start_ticks` AND
    more than `start_min_bars` same-direction bars). Legs are split only where the
    market actually reverses (`end_opp_bars` consecutive opposite bars), never at
    artificial window edges.
    """
    if not bars or len(bars) < 5:
        return []
    legs = []
    n = len(bars)
    i = 0
    while i < n:
        if bar_sign(bars[i]) == 0:
            i += 1
            continue
        sig = bar_sign(bars[i])
        leg_idx = [i]
        opp_streak = 0
        j = i + 1
        while j < n:
            s = bar_sign(bars[j])
            if s == 0:
                leg_idx.append(j)          # flat bar keeps leg alive
            elif (s > 0) == (sig > 0):
                leg_idx.append(j); opp_streak = 0
            else:
                opp_streak += 1
                if opp_streak >= end_opp_bars:
                    break                  # genuine reversal -> leg ends
                leg_idx.append(j)          # small wick keeps leg going
            j += 1
        if len(leg_idx) > 1:
            ev = build_event(bars, leg_idx, start_ticks=start_ticks,
                             start_min_bars=start_min_bars)
            if ev["qualifies"]:
                legs.append(ev)
        # next candidate leg starts at the first bar of the reversal
        i = (leg_idx[-1] + 1) if leg_idx else i + 1
    return legs


def classify_start(ev):
    """Bucket a leg by its START minute -> EARLY_LEG / LATE_LEG / OTHER.

    The two zones are contiguous (09:00-09:24 and 09:25-09:59), so a third
    OVERLAP_ZONE spanning 09:10-09:40 is unreachable: counted unconditionally it
    double-counts legs that already have a bucket, and as a fallback it can never
    fire because no minute lies inside the overlap yet outside both zones. It was
    removed on 2026-09-25. Reintroduce it as a boolean field on each leg if a
    mid-hour-crossing attribute is ever needed.
    """
    m = int(ev["start_time"][:2]) * 60 + int(ev["start_time"][3:])
    if EARLY_LO <= m <= EARLY_HI:
        return "EARLY_LEG"
    if LATE_LO <= m <= LATE_HI:
        return "LATE_LEG"
    return "OTHER"


def is_persistent(ev):
    """True if a leg essentially spans the whole 09:00-10:00 event cadence."""
    m_end = int(ev["end_time"][:2]) * 60 + int(ev["end_time"][3:])
    return ev["start_time"] <= "09:05" and m_end >= 585  # 09:45


def classify_session(bars, start_ticks=20, start_min_bars=3, end_opp_bars=3):
    """Detect all legs over the full range, classify each, apply priority."""
    legs = detect_legs(bars, start_ticks=start_ticks,
                       start_min_bars=start_min_bars,
                       end_opp_bars=end_opp_bars)
    if not legs:
        return {"detected": [], "summary": [], "primary_fired": False}

    tagged = []
    for ev in legs:
        if is_persistent(ev):
            ev["class"] = "OTHER"
            ev["reason"] = "persistent_whole_window"
        else:
            ev["class"] = classify_start(ev)
        tagged.append(ev)

    has_primary = any(e["class"] in ("EARLY_LEG", "LATE_LEG") for e in tagged)
    summary = [e["class"] for e in tagged if e["class"] in ("EARLY_LEG", "LATE_LEG")]
    return {
        "detected": tagged,
        "summary": summary,
        "primary_fired": has_primary,
    }


# ===========================================================================
# CLI
# ===========================================================================
def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--date", help="YYYY-MM-DD")
    parser.add_argument("--all-dates", action="store_true")
    parser.add_argument("--mode", choices=("both", "sustained", "phase"), default="both")
    parser.add_argument("--aggregate", action="store_true")
    parser.add_argument("--json", action="store_true", help="Also write JSON to findings/")
    parser.add_argument("--json-only", action="store_true", help="Suppress console output")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--threshold-ticks", type=int, default=SUSTAINED_DEFAULTS["threshold_ticks"])
    parser.add_argument("--settle-ticks", type=int, default=SUSTAINED_DEFAULTS["settle_ticks"])
    parser.add_argument("--min-bars", type=int, default=SUSTAINED_DEFAULTS["min_bars"])
    parser.add_argument("--start-ticks", type=int, default=PHASE_DEFAULTS["start_ticks"])
    parser.add_argument("--start-min-bars", type=int, default=PHASE_DEFAULTS["start_min_bars"])
    parser.add_argument("--end-opp-bars", type=int, default=PHASE_DEFAULTS["end_opp_bars"])
    args = parser.parse_args()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if args.all_dates:
        dates = get_all_dates()
    elif args.date:
        dates = [args.date]
    else:
        print("ERROR: --date or --all-dates required")
        sys.exit(1)

    if args.mode in ("both", "sustained"):
        all_results = []
        for d in dates:
            result = measure_session(d, threshold_ticks=args.threshold_ticks,
                                     settle_ticks=args.settle_ticks,
                                     min_bars=args.min_bars)
            all_results.append(result)
            if result["has_data"]:
                with open(os.path.join(OUTPUT_DIR, f"{d}_event_data.json"), 'w') as f:
                    json.dump(result, f, indent=2)
        agg = build_aggregate(all_results)
        with open(os.path.join(OUTPUT_DIR, "aggregate_event_data.json"), 'w') as f:
            json.dump(agg, f, indent=2)
        if not args.json_only:
            valid = [r for r in all_results if r.get("has_data")]
            print(f"\n[set 1 — sustained leg, {args.threshold_ticks}-tick] "
                  f"sessions {len(valid)} | aggregate {OUTPUT_DIR}/aggregate_event_data.json")
            for d, r in zip(dates, all_results):
                if r.get("has_data"):
                    print(f"  {d}: {r['phase']:12} e1={'yes' if r.get('event1') else 'no'}"
                          f" e2={'yes' if r.get('event2') else 'no'}")

    if args.mode in ("both", "phase"):
        results = {}
        for d in dates:
            conn = duckdb.connect(DB_PATH, read_only=True)
            bars = fetch_bars(conn, d)
            conn.close()
            if not bars:
                print(f"  SKIP {d}: no data")
                continue
            results[d] = classify_session(bars, start_ticks=args.start_ticks,
                                          start_min_bars=args.start_min_bars,
                                          end_opp_bars=args.end_opp_bars)
            if args.verbose:
                for ev in results[d]["detected"]:
                    print(f"    {ev['class']}: {ev['start_time']}-{ev['end_time']} "
                          f"{ev['direction']} {ev['net_pts']}pts/{ev['net_ticks']}t "
                          f"bars={ev['bars']} dur={ev['duration_min']}m")
            print(f"  {d}: {','.join(results[d]['summary']) if results[d]['summary'] else 'NONE'}")

        if args.json:
            for d, r in results.items():
                with open(os.path.join(OUTPUT_DIR, f"{d}_phase.json"), 'w') as f:
                    json.dump(r, f, indent=2)
            agg = {
                "rules": {
                    "qualify_start": f">{args.start_ticks} ticks AND >{args.start_min_bars} same-dir 1-min bars",
                    "event_end": f"{args.end_opp_bars} opposite 1-min bars",
                    "windows": {"EARLY_LEG": "09:00-09:24", "LATE_LEG": "09:25-09:59"},
                },
                "sessions": results,
            }
            with open(os.path.join(OUTPUT_DIR, "aggregate_phase.json"), 'w') as f:
                json.dump(agg, f, indent=2)
            print(f"  JSON written to {OUTPUT_DIR}/")

        if args.aggregate and results:
            fire = Counter()
            dirs = Counter()
            durs = []
            range_ticks = []
            for _d, r in results.items():
                for ev in r["detected"]:
                    if ev.get("_ignored_by_priority"):
                        continue
                    fire[ev["class"]] += 1
                    dirs[ev["direction"]] += 1
                    durs.append(ev["duration_min"])
                    range_ticks.append(ev["range_ticks"])
            print(f"\n=== AGGREGATE ({len(results)} days) — {args.start_ticks}-tick set ===")
            for name in ["EARLY_LEG", "LATE_LEG", "OTHER"]:
                print(f"  {name:8} {fire[name]}  ({fire[name]/max(len(results),1)*100:.0f}% of days)")
            print(f"\nDirection: UP={dirs['UP']}  DOWN={dirs['DOWN']}")
            if durs:
                durs.sort()
                print(f"Event duration(min): min={durs[0]} med={durs[len(durs)//2]} max={durs[-1]}  n={len(durs)}")
            if range_ticks:
                range_ticks.sort()
                print(f"Event range(ticks):  min={range_ticks[0]} med={range_ticks[len(range_ticks)//2]} max={range_ticks[-1]}")

    print(f"\nDone. {len(dates)} sessions.")


if __name__ == "__main__":
    main()
