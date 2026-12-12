"""event_0900_0910_patterns.py — Classify 09:00-09:10 UTC event patterns + volume/resistance/flow.

RETIRED 2026-11-27 — moved out of `09-10am_open/tools/` into `09-10am_open/.retired/`.
    Reason: SUPERSEDED. The 09:00-09:10 shape now comes from
    `shared/opening_shape.py`, and `pipelines/build_event_data.py:SCANNERS` keeps
    the `0900_0910` label only so old records still resolve. Kept for the audit
    trail; not imported by any live module.

Splits the 10-minute window at the 5-minute mark (the "halfway" point).
Classifies each session into:
  CONTINUATION  — FH and SH same direction (momentum keeps going)
  V_SHAPE       — FH down, SH up (reset and reverse)
  REV_V_SHAPE   — FH up, SH down (rally then sell-off)
  FLAT          — no significant move in either half

Key additions (2026-09-10, user-driven):
  VOLUME  — SH/FH average-volume ratio gate.
  RESISTANCE (stress) — the SH bar with the LARGEST range that moves
      OPPOSITE to the FH direction. This is where the market fights back
      against the fresh opening move. Clusters at 09:06-09:09.
  FLOW — the SH bar with the LARGEST range that moves WITH the FH
      direction. This is where the market accepts the fresh move.

OBSERVED (from 17 sessions):
  - The stress/flow bar clusters in the 09:06-09:09 zone.
  - 09:09 acts as the "response to the build-up" (almost always resisting
      the early trend). 09:06 is more ambiguous — sometimes goes with flow,
      sometimes fights. See the .md for the open question about what
      disambiguates the two.

USAGE:
    python event_0900_0910_patterns.py --all-dates
    python event_0900_0910_patterns.py --date 2026-08-12
    python event_0900_0910_patterns.py --all-dates --json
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
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)
OUTPUT_DIR = "E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/findings"

FLAT_THRESHOLD_TICKS = 10    # <10 ticks net = flat/no-event
TICK = 0.25                  # NQ tick size


def get_all_dates():
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _pop_prov = usable_sessions(conn, table="bars_1min")
        return days
    finally:
        conn.close()


def fetch_bars(date_str):
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        return conn.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} 09:00:00", f"{date_str} 09:09:00"],
        ).fetchall()
    finally:
        conn.close()


def classify_session(bars):
    """Classify the 09:00-09:10 window into pattern categories."""
    if len(bars) < 10:
        return None

    # ---- Net moves (points) ----
    fh_open = bars[0][1]
    fh_close = bars[4][4]
    fh_net = fh_close - fh_open
    fh_dir_sign = 1 if fh_net > 0 else (-1 if fh_net < 0 else 0)
    fh_net_ticks = fh_net / TICK

    sh_open = bars[5][1]
    sh_close = bars[9][4]
    sh_net = sh_close - sh_open
    sh_net_ticks = sh_net / TICK

    full_net = bars[9][4] - bars[0][1]
    full_net_ticks = full_net / TICK

    # ---- Volume ----
    fh_vols = [r[5] for r in bars[:5]]
    sh_vols = [r[5] for r in bars[5:]]
    fh_vol_avg = sum(fh_vols) / len(fh_vols)
    sh_vol_avg = sum(sh_vols) / len(sh_vols)
    vol_ratio = sh_vol_avg / fh_vol_avg if fh_vol_avg > 0 else 0

    # ---- RESISTANCE (stress): max-range SH bar opposing FH ----
    resistance = None
    max_opp_range = 0
    for i in range(5, 10):
        net = bars[i][4] - bars[i][1]
        rng = bars[i][2] - bars[i][3]
        bar_dir = 1 if net > 0 else (-1 if net < 0 else 0)
        if fh_dir_sign != 0 and bar_dir * fh_dir_sign < 0 and rng > max_opp_range:
            max_opp_range = rng
            resistance = {
                "time": bars[i][0].strftime('%H:%M'),
                "range_ticks": round(rng / TICK, 1),
                "net_ticks": round(net / TICK, 1),
                "volume": bars[i][5],
            }

    # ---- FLOW: max-range SH bar following FH ----
    flow = None
    max_follow_range = 0
    for i in range(5, 10):
        net = bars[i][4] - bars[i][1]
        rng = bars[i][2] - bars[i][3]
        bar_dir = 1 if net > 0 else (-1 if net < 0 else 0)
        if fh_dir_sign != 0 and bar_dir * fh_dir_sign > 0 and rng > max_follow_range:
            max_follow_range = rng
            flow = {
                "time": bars[i][0].strftime('%H:%M'),
                "range_ticks": round(rng / TICK, 1),
                "net_ticks": round(net / TICK, 1),
                "volume": bars[i][5],
            }

    # ---- Pattern classification ----
    fh_flat = abs(fh_net_ticks) < FLAT_THRESHOLD_TICKS
    sh_flat = abs(sh_net_ticks) < FLAT_THRESHOLD_TICKS

    if fh_flat and sh_flat:
        pattern = "FLAT"
    elif not fh_flat and not sh_flat:
        if (fh_net > 0) == (sh_net > 0):
            pattern = "CONTINUATION"
        elif fh_net < 0 and sh_net > 0:
            pattern = "V_SHAPE"
        else:
            pattern = "REV_V_SHAPE"
    elif fh_flat:
        pattern = "FH_FLAT_SH_MOVE"
    else:
        pattern = "FH_MOVE_SH_FLAT"

    return {
        "date": bars[0][0].strftime('%Y-%m-%d'),
        "fh_net_pts": round(fh_net, 2),
        "fh_net_ticks": round(fh_net_ticks, 1),
        "fh_dir": "UP" if fh_net > 0 else ("DOWN" if fh_net < 0 else "FLAT"),
        "sh_net_pts": round(sh_net, 2),
        "sh_net_ticks": round(sh_net_ticks, 1),
        "sh_dir": "UP" if sh_net > 0 else ("DOWN" if sh_net < 0 else "FLAT"),
        "full_net_pts": round(full_net, 2),
        "full_net_ticks": round(full_net_ticks, 1),
        "pattern": pattern,
        "fh_vol_avg": round(fh_vol_avg, 0),
        "sh_vol_avg": round(sh_vol_avg, 0),
        "vol_ratio": round(vol_ratio, 2),
        "resistance": resistance,
        "flow": flow,
    }


def build_aggregate(results):
    valid = [r for r in results if r is not None]
    n = len(valid)
    if n == 0:
        return {"total_sessions": 0}

    patterns = Counter(r["pattern"] for r in valid)
    fh_dirs = Counter(r["fh_dir"] for r in valid)

    pattern_details = {}
    for p in patterns:
        pattern_details[p] = [r for r in valid if r["pattern"] == p]

    # Resistance timing distribution + high-range count
    res_times = Counter()
    res_high = 0
    for r in valid:
        if r["resistance"]:
            res_times[r["resistance"]["time"]] += 1
            if r["resistance"]["range_ticks"] > 20:
                res_high += 1

    # Flow timing distribution + high-range count
    flow_times = Counter()
    flow_high = 0
    for r in valid:
        if r["flow"]:
            flow_times[r["flow"]["time"]] += 1
            if r["flow"]["range_ticks"] > 20:
                flow_high += 1

    vol_ratios = [r["vol_ratio"] for r in valid]

    return {
        "total_sessions": n,
        "pattern_distribution": {p: {"count": c, "pct": round(c / n * 100, 1)}
                                  for p, c in patterns.items()},
        "fh_direction": dict(fh_dirs),
        "resistance_timing": dict(res_times),
        "resistance_high_range_count": res_high,
        "flow_timing": dict(flow_times),
        "flow_high_range_count": flow_high,
        "avg_vol_ratio": round(sum(vol_ratios) / len(vol_ratios), 2),
        "pattern_details": pattern_details,
    }


def main():
    parser = argparse.ArgumentParser(description="Classify 09:00-09:10 event patterns")
    parser.add_argument("--date", help="YYYY-MM-DD")
    parser.add_argument("--all-dates", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if args.all_dates:
        dates = get_all_dates()
    elif args.date:
        dates = [args.date]
    else:
        print("ERROR: --date or --all-dates required")
        sys.exit(1)

    results = []
    for d in dates:
        bars = fetch_bars(d)
        if not bars:
            print(f"  SKIP {d}: no data")
            continue
        r = classify_session(bars)
        if r:
            results.append(r)
            res = f"res={r['resistance']['time']}({r['resistance']['range_ticks']}t)" if r['resistance'] else "res=N/A"
            flow = f"flow={r['flow']['time']}({r['flow']['range_ticks']}t)" if r['flow'] else "flow=N/A"
            print(f"  {d}: {r['pattern']:16} FH={r['fh_net_pts']:+7.1f} "
                  f"SH={r['sh_net_pts']:+7.1f} FULL={r['full_net_pts']:+7.1f} "
                  f"vol={r['vol_ratio']:.2f} | {res} | {flow}")

    agg = build_aggregate(results)

    if args.json:
        with open(os.path.join(OUTPUT_DIR, "aggregate_0900_0910.json"), 'w') as f:
            json.dump(agg, f, indent=2)
        for r in results:
            with open(os.path.join(OUTPUT_DIR, f"{r['date']}_0900_0910.json"), 'w') as f:
                json.dump(r, f, indent=2)
        print(f"\nJSON written to {OUTPUT_DIR}/")

    print(f"\n{'='*60}")
    print(f"09:00-09:10 PATTERN ANALYSIS ({len(results)} sessions)")
    print(f"{'='*60}")
    print(f"\nPattern Distribution:")
    for p, c in sorted(agg["pattern_distribution"].items(), key=lambda x: -x[1]["count"]):
        print(f"  {p:16} {c['count']:2} ({c['pct']:5.1f}%)")

    print(f"\nFH Direction: {agg['fh_direction']}")
    print(f"Avg SH/FH Volume Ratio: {agg['avg_vol_ratio']:.2f}")
    print(f"Resistance Timing: {agg['resistance_timing']}")
    print(f"  High-range (>20t) resistance events: {agg['resistance_high_range_count']}/{len(results)}")
    print(f"Flow Timing: {agg['flow_timing']}")
    print(f"  High-range (>20t) flow events: {agg['flow_high_range_count']}/{len(results)}")

    print(f"\n{'='*60}")
    print(f"PATTERN DETAILS")
    print(f"{'='*60}")
    for p in ["CONTINUATION", "V_SHAPE", "REV_V_SHAPE", "FLAT",
              "FH_FLAT_SH_MOVE", "FH_MOVE_SH_FLAT"]:
        if p not in agg["pattern_details"]:
            continue
        print(f"\n--- {p} ---")
        for r in agg["pattern_details"][p]:
            res = f"res={r['resistance']['time']}({r['resistance']['range_ticks']}t,v={r['resistance']['volume']})" if r['resistance'] else "res=N/A"
            flow = f"flow={r['flow']['time']}({r['flow']['range_ticks']}t,v={r['flow']['volume']})" if r['flow'] else "flow=N/A"
            print(f"  {r['date']}: FH={r['fh_net_pts']:+7.1f} SH={r['sh_net_pts']:+7.1f} "
                  f"FULL={r['full_net_pts']:+7.1f} vol={r['vol_ratio']:.2f} "
                  f"| {res} | {flow}")

    print(f"\nDone. {len(results)} sessions.")


if __name__ == "__main__":
    main()
