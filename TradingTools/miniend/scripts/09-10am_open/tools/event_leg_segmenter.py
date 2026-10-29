"""event_leg_segmenter.py — Segment 08:45-10:00 into legs and bucket by start time.

Scans the full window as ONE sequence, splits it into directional legs on genuine
3-opposite-bar reversals, then buckets each leg by WHERE IT STARTED (UTC,
1-min bars). The buckets are time zones, not stages of one event:

    EARLY_LEG = 09:00 - 09:24   leg started in the first half-hour
    LATE_LEG  = 09:25 - 09:59   leg started in the second half-hour
    OTHER     = a leg spanning the whole window, or starting outside the
                buckets above. Not force-bucketed.

The two zones are contiguous, so no third overlapping zone can be represented
as a bucket here; see classify_start().

A single session can hold several legs in the same bucket, so the bucket name
describes the leg's START POSITION - not an ordered stage.


QUALIFICATION (direction-blind magnitude, directional for structure):
  A price leg qualifies when it moves the SAME direction for more than
  START_TICKS (20 ticks = 5.0 points) cumulatively AND spans more than
  START_MIN_BARS (>3) 1-min bars in one direction.
  The leg ENDS when 3 consecutive 1-min bars move the OPPOSITE direction, or when
  the window / scan range ends. Direction reported as UP/DOWN for structure; the
  magnitude (ticks/points) is what qualifies it — a big DOWN leg qualifies just
  like a big UP leg.

Purpose: capture leg STRUCTURE (start / end / duration / direction / magnitude /
peak) per zone so we can build repeatable shapes.

USAGE:
    python event_leg_segmenter.py --date 2026-08-12
    python event_leg_segmenter.py --all-dates --aggregate --json
    python event_leg_segmenter.py --all-dates --aggregate --json --verbose
"""

import argparse
import json
import os
import sys
from collections import Counter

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

TICK = 0.25                 # NQ tick size -> 4 ticks per point
START_TICKS = 20            # a leg qualifies at >20 ticks = >5.0 points net
START_MIN_BARS = 3          # a leg qualifies at >3 same-direction 1-min bars
END_OPP_BARS = 3            # 3 consecutive opposite bars ends the leg
MIN_REPORT_PTS = 15.0       # only report legs with >= this net pts (filters noise slivers)

SCAN_LO, SCAN_HI = 525, 600           # scan 08:45 - 10:00 for full structure
# Start-time buckets (minutes-of-day, UTC)
EARLY_LO, EARLY_HI = 540, 564         # 09:00 - 09:24
LATE_LO, LATE_HI = 565, 599           # 09:25 - 09:59
WINDOWS = [
    ("EARLY_LEG",    EARLY_LO, EARLY_HI),
    ("LATE_LEG",     LATE_LO, LATE_HI),
]


def fetch_bars(conn, date_str):
    try:
        return conn.execute(
            "SELECT bucket, open, high, low, close FROM bars_1min "
            "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            ["NQ", f"{date_str} 08:45:00", f"{date_str} 10:00:00"],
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


def detect_legs(bars):
    """Scan the FULL range, splitting into legs by genuine 3-opposite-bar reversals.

    Returns a list of qualifying event dicts (legs that clear >20 ticks AND >3
    same-direction bars). Legs are split only where the market actually reverses
    (3 consecutive opposite-direction bars), never at artificial window edges.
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
                if opp_streak >= END_OPP_BARS:
                    break                  # genuine reversal -> leg ends
                leg_idx.append(j)          # small wick keeps leg going
            j += 1
        if len(leg_idx) > 1:
            ev = build_event(bars, leg_idx)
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
    # started by 09:00 and still going past 09:45 => persistent whole-window move
    return ev["start_time"] <= "09:05" and m_end >= 585  # 09:45


def classify_session(bars):
    """Detect all legs over the full range, classify each, apply priority."""
    legs = detect_legs(bars)
    if not legs:
        return {"detected": [], "summary": [], "primary_fired": False}

    # persistent whole-window legs -> OTHER (don't force into a window bucket)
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


def build_event(bars, run):
    """Build one leg record from a contiguous run of bar indices.

    Bar rows are (bucket, open, high, low, close) as selected by fetch_bars.
    Index positions are therefore 1=open, 2=high, 3=low, 4=close.
    """
    first_open = bars[run[0]][1]
    last_close = bars[run[-1]][4]
    net = last_close - first_open
    rng = max(bars[k][2] for k in run) - min(bars[k][3] for k in run)
    start_t = bars[run[0]][0]
    end_t = bars[run[-1]][0]
    dur = (end_t - start_t).seconds // 60 if len(run) > 0 else len(run)
    net_pts = round(abs(net), 2)
    qualifies = (len(run) > START_MIN_BARS) and (abs(net) > START_TICKS * TICK)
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


def get_all_dates():
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _pop_prov = usable_sessions(conn, table="bars_1min")
        return days
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Per-window directional event detector")
    parser.add_argument("--date", help="YYYY-MM-DD")
    parser.add_argument("--all-dates", action="store_true")
    parser.add_argument("--aggregate", action="store_true")
    parser.add_argument("--json", action="store_true", help="Also write JSON to findings/")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if args.all_dates:
        dates = get_all_dates()
        print(f"Scanning {len(dates)} sessions...")
    elif args.date:
        dates = [args.date]
    else:
        print("ERROR: --date or --all-dates required"); sys.exit(1)

    all_results = {}
    for d in dates:
        conn = duckdb.connect(DB_PATH, read_only=True)
        bars = fetch_bars(conn, d)
        conn.close()
        if not bars:
            print(f"  SKIP {d}: no data"); continue
        res = classify_session(bars)
        all_results[d] = res
        if args.verbose:
            for ev in res["detected"]:
                flag = " [IGNORED-MIDDLE]" if ev.get("_ignored_by_priority") else ""
                print(f"    {ev['class']}: {ev['start_time']}-{ev['end_time']} {ev['direction']} "
                      f"{ev['net_pts']}pts/{ev['net_ticks']}t bars={ev['bars']} dur={ev['duration_min']}m{flag}")
        lab = ",".join(res["summary"]) if res["summary"] else "NONE"
        print(f"  {d}: {lab}")

    if args.json:
        for d, r in all_results.items():
            with open(os.path.join(OUTPUT_DIR, f"{d}_phase.json"), 'w') as f:
                json.dump(r, f, indent=2)
        agg = {
            "rules": {
                "qualify_start": f">{START_TICKS} ticks AND >{START_MIN_BARS} same-dir 1-min bars",
                "event_end": f"{END_OPP_BARS} opposite 1-min bars",
                "windows": {
                    "EARLY_LEG": "09:00-09:24",
                    "LATE_LEG": "09:25-09:59",
                },
            },
            "sessions": all_results,
        }
        with open(os.path.join(OUTPUT_DIR, "aggregate_phase.json"), 'w') as f:
            json.dump(agg, f, indent=2)
        print(f"  JSON written to {OUTPUT_DIR}/")

    if args.aggregate and all_results:
        fire = Counter()
        dirs = Counter()
        durs = []
        range_ticks = []
        for d, r in all_results.items():
            for ev in r["detected"]:
                if ev.get("_ignored_by_priority"):
                    continue
                c = ev["class"]
                fire[c] += 1
                dirs[ev["direction"]] += 1
                durs.append(ev["duration_min"])
                range_ticks.append(ev["range_ticks"])
        print(f"\n=== AGGREGATE ({len(all_results)} days) ===")
        print("Qualified legs by start-time bucket:")
        for name in ["EARLY_LEG", "LATE_LEG", "OTHER"]:
            print(f"  {name:8} {fire[name]}  ({fire[name]/max(len(all_results),1)*100:.0f}% of days)")
        print(f"\nDirection: UP={dirs['UP']}  DOWN={dirs['DOWN']}")
        if durs:
            durs.sort()
            print(f"Event duration(min): min={durs[0]} med={durs[len(durs)//2]} max={durs[-1]}  n={len(durs)}")
        if range_ticks:
            range_ticks.sort()
            print(f"Event range(ticks):  min={range_ticks[0]} med={range_ticks[len(range_ticks)//2]} max={range_ticks[-1]}")
        print()
        print("Definition of qualification:")
        print("  A leg qualifies when >20 ticks net AND >3 same-direction 1-min bars.")
        print("  Legs split only on genuine 3-opposite-bar reversals (full-range scan).")
        print("  Bucketed by START time: EARLY_LEG 09:00-09:24 | LATE_LEG 09:25-09:59.")
        print("  Persistent whole-window 09-10am legs => OTHER (not force-bucketed).")
        
    print(f"\nDone. {len(all_results)} sessions.")


if __name__ == "__main__":
    main()
