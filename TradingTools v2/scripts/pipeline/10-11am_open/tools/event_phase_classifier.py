"""event_phase_classifier.py — Detect events per fixed time window, direction-blind magnitude.

The user defines THREE candidate event windows (UTC, 1-min bars):
    EVENT_1   = 09:00 - 09:24   (first opening event)
    EVENT_2   = 09:25 - 09:59   (second event)
    MIDDLE    = 09:10 - 09:40   (middle lag event)
Priority rule: if an event qualifies in EVENT_1 and/or EVENT_2 window, the MIDDLE
window event for that session is IGNORED.


QUALIFICATION (direction-blind magnitude, directional for structure):
  A price leg qualifies as an event when it moves the SAME direction for
  more than START_TICKS (20 ticks = 5.0 points) cumulatively AND spans more than
  START_MIN_BARS (>3) 1-min bars in one direction.
  The leg ENDS when 3 consecutive 1-min bars move the OPPOSITE direction, or when
  the window / scan range ends. Direction reported as UP/DOWN for structure; the
  magnitude (ticks/points) is what qualifies it — a big DOWN event qualifies just
  like a big UP event.

Purpose: capture event STRUCTURE (start / end / duration / direction / magnitude /
peak) per window so we can build repeatable event categories and shapes.

POPULATION / AUTHORITY
  Population: `shared.population.usable_sessions` -- 17 sessions. 2026-07-31 /
  08-05 / 08-11 are overnight-rollover days with no intraday session: excluded,
  never "missing".
  Authority:  `run_section.py` stage `phase`. Run it through the section runner.
  Segmentation + bucketing: `shared/structure.py` (`detect_legs`, `_build_leg`,
  `bucket_by_start`) since Phase 2B-1. This file owns only the window literals
  and the 20/3/3 thresholds. Phase 2B-1 also corrected the reported range
  (it was max(open)-min(high), i.e. sometimes negative) -- see docs/KNOWN_ISSUES.md
  KI-1.

USAGE:
    python event_phase_classifier.py --date 2026-08-12
    python event_phase_classifier.py --all-dates --aggregate --json
    python event_phase_classifier.py --all-dates --aggregate --json --verbose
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
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[2]))
from shared.population import usable_sessions  # noqa: E402
# V3 REPLACE: the leg segmentation and the bucket rule are shared algorithms
# (shared/structure.py), not section code. The section keeps only its window
# literals and its thresholds. See docs/PHASE1_TOOL_VERDICTS.md §4 V3.
from shared.structure import (  # noqa: E402
    LegConfig,
    bucket_by_start,
    detect_legs as structure_detect_legs,
)
import duckdb
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)
OUTPUT_DIR = str(_pl.Path(__file__).resolve().parents[1] / "findings")

TICK = 0.25                 # NQ tick size -> 4 ticks per point
START_TICKS = 20            # a leg qualifies at >20 ticks = >5.0 points net
START_MIN_BARS = 3          # a leg qualifies at >3 same-direction 1-min bars
END_OPP_BARS = 3            # 3 consecutive opposite bars ends the leg
# MIN_REPORT_PTS = 15.0 was declared here and read by nothing (V3 verdict, §4:
# "gates nothing today; porting it would silently change output"). Dropped, not
# ported -- the shared LegConfig carries the field but does not apply it either.

SCAN_LO, SCAN_HI = 600, 660           # scan 10:00 - 11:00 for full structure
# The three windows (minutes-of-day, UTC)
EVENT1_LO, EVENT1_HI = 600, 624      # 10:00 - 10:24
EVENT2_LO, EVENT2_HI = 625, 659      # 10:25 - 10:59
MID_LO, MID_HI = 610, 640            # 10:10 - 10:40
WINDOWS = [
    ("EVENT_1",   EVENT1_LO, EVENT1_HI),
    ("EVENT_2",   EVENT2_LO, EVENT2_HI),
    ("MIDDLE",    MID_LO, MID_HI),
]

#: The thresholds this section has always used, handed to the shared detector.
#: Nothing here is a model change: start_ticks/start_min_bars/end_opp_bars keep
#: their published values (20 / 3 / 3), and the shared qualify test is the same
#: strict `>` comparison (`len(run) > start_min_bars and abs(net) > start_ticks*TICK`).
LEG_CONFIG = LegConfig(
    start_ticks=float(START_TICKS),
    start_min_bars=START_MIN_BARS,
    end_opp_bars=END_OPP_BARS,
)

#: EVENT_1/EVENT_2 are MUTUALLY EXCLUSIVE start-time zones; MIDDLE intersects
#: both by design, so it is passed as an `overlap` zone and suppressed whenever
#: an exclusive zone fired (shared/structure.bucket_by_start, :146).
BUCKET_ZONES = [("EVENT_1", EVENT1_LO, EVENT1_HI),
                ("EVENT_2", EVENT2_LO, EVENT2_HI)]
OVERLAP_ZONES = [("MIDDLE", MID_LO, MID_HI)]


def fetch_bars(conn, date_str):
    try:
        return conn.execute(
            "SELECT bucket, open, high, low, close FROM bars_1min "
            "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            ["NQ", f"{date_str} 10:00:00", f"{date_str} 11:00:00"],
        ).fetchall()
    except Exception as e:
        print(f"  WARN: {e}", file=sys.stderr)
        return []


def detect_legs(bars):
    """Delegate the full-range scan to the shared structural segmenter.

    The algorithm used to live here as a line-by-line copy of
    `shared/structure.detect_legs`; the copy is gone. What remains is this
    section's parameter set (`LEG_CONFIG`) and its bar slice upstream.

    The scan is over the FULL 08:45-10:00 range and splits only on genuine
    reversals -- never at artificial window edges. NOTE the shared builder
    measures `net` from the first bar's OPEN to the last bar's CLOSE (bar
    contract index 4); the retired local copy read index 3 (the last bar's
    LOW). That was an index slip in the copy, and correcting it is a measured
    change, itemised in the Phase 2B-1 comparison.
    """
    return structure_detect_legs(bars, LEG_CONFIG)


def classify_start(ev):
    """Classify a leg by its START minute, using the shared bucket rule.

    `bucket_by_start` first-match-wins over the exclusive zones, and the MIDDLE
    overlap zone only counts when no exclusive zone fired. Asking it about a
    single leg therefore returns exactly that leg's zone, so the class is not
    re-derived here -- there is one bucketing rule in the project, not two.
    """
    counts = bucket_by_start([ev], BUCKET_ZONES, overlap=OVERLAP_ZONES)
    hit = [name for name, count in counts.items() if count]
    return hit[0] if hit else "OTHER"


def is_persistent(ev):
    """True if a leg essentially spans the whole 10:00-11:00 event cadence."""
    m_end = int(ev["end_time"][:2]) * 60 + int(ev["end_time"][3:])
    # started by 10:05 and still going past 10:45 => persistent whole-window move
    return ev["start_time"] <= "10:05" and m_end >= 645  # 10:45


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

    # priority: EVENT_1/EVENT_2 block MIDDLE
    has_primary = any(e["class"] in ("EVENT_1", "EVENT_2") for e in tagged)
    if has_primary:
        for e in tagged:
            if e["class"] == "MIDDLE":
                e["_ignored_by_priority"] = True

    summary = [e["class"] for e in tagged if e["class"] in ("EVENT_1", "EVENT_2")]
    return {
        "detected": tagged,
        "summary": summary,
        "primary_fired": has_primary,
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
                    "EVENT_1": "10:00-10:24",
                    "EVENT_2": "10:25-10:59",
                    "MIDDLE": "10:10-10:40",
                },
                "priority": "EVENT_1/EVENT_2 block MIDDLE",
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
        print("Qualified events by classification (after MIDDLE-priority):")
        for name in ["EVENT_1", "EVENT_2", "MIDDLE", "OTHER"]:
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
        print("  Classified by START time: EVENT_1 10:00-10:24 | EVENT_2 10:25-10:59 | MIDDLE 10:10-10:40.")
        print("  Priority: EVENT_1/EVENT_2 fires => MIDDLE ignored.")
        print("  Persistent whole-window 10-11am legs => OTHER (not force-bucketed).")
        
    print(f"\nDone. {len(all_results)} sessions.")


if __name__ == "__main__":
    main()
