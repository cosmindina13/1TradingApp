"""event_0915_1000_patterns.py — Classify 09:15-10:00 UTC event patterns.

5-min windows from 09:15 to 10:00. Early trend = 09:00-09:10 full net direction.
CHOP = |net| < 15 ticks (3.75 pts) in a 5-min window.

Classifies each session into:
  A_TREND_CONTINUATION  — full 09:15-10:00 continues early direction
  B_CHOP_RECOVERY_DROP  — chop → recovery → chop → drop (reverses early trend)

Also reports:
  - Final drop window (last significant window moving against early trend)
  - Chop count per session

OBSERVED (from 14 sessions):
  - Exactly 50/50 split between A and B
  - Final drop lands most often at 09:50 (10 of 14), then 09:45 (3), then 09:55 (1)
  - Chop count alone doesn't cleanly separate A from B
  - Direction of full window matters, not chop count

USAGE:
    python event_0915_1000_patterns.py --all-dates
    python event_0915_1000_patterns.py --date 2026-08-12
    python event_0915_1000_patterns.py --all-dates --json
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
# C3: the net arithmetic comes from the ONE leg owner (tools/legs.py -> shared/measurements),
# so this classifier never re-derives close-open inline. It does NOT re-segment: the 09:15-10:00
# grammar is 5-minute windows bucketed by clock, a different reading from legs.py's leg list.
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from legs import net_points  # noqa: E402
import duckdb
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)
OUTPUT_DIR = "E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/findings"

CHOP_THRESHOLD_TICKS = 15   # |net| < 15 ticks = chop
TICK = 0.25                 # NQ tick size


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
            "SELECT bucket, open, high, low, close FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} 09:00:00", f"{date_str} 10:00:00"],
        ).fetchall()
    finally:
        conn.close()


def classify_session(bars):
    """Classify the 09:15-10:00 window into pattern categories."""
    if len(bars) < 45:
        return None

    # ---- Early trend (09:00-09:10) ----
    early_bars = bars[:10]  # bars 0-9 (09:00-09:09)
    early_net = net_points(early_bars)   # legs.py -> shared/measurements
    early_dir = "UP" if early_net > 0 else ("DOWN" if early_net < 0 else "FLAT")
    early_ticks = early_net / TICK

    # ---- 5-min windows (09:15-10:00) ----
    # Each window = 5 bars. Windows are bars 5-9, 10-14, 15-19, etc.
    windows = []
    for start in range(5, len(bars), 5):
        end = min(start + 4, len(bars) - 1)
        if end > start:
            w_net = net_points(bars[start:end + 1])   # legs.py -> shared/measurements
            w_ticks = w_net / TICK
            w_dir = "UP" if w_net > 0 else ("DOWN" if w_net < 0 else "FLAT")
            chop = abs(w_ticks) < CHOP_THRESHOLD_TICKS
            label = bars[start][0].strftime('%H:%M')
            windows.append({
                "label": label,
                "dir": w_dir,
                "net_ticks": round(w_ticks, 1),
                "chop": chop,
            })

    # ---- Classification ----
    chop_count = sum(1 for w in windows if w["chop"])
    continues_early = (windows[-1]["dir"] == early_dir) if windows else False

    if chop_count == 0 and continues_early:
        pattern = "C_STRONG_TREND"
    elif chop_count == 0 and not continues_early:
        pattern = "D_REVERSAL"
    elif continues_early:
        pattern = "A_TREND_CONTINUATION"
    else:
        pattern = "B_CHOP_RECOVERY_DROP"

    # ---- Find final drop (last significant window vs early trend) ----
    final_drop = None
    recovery = None
    for i in range(len(windows) - 1, -1, -1):
        if windows[i]["dir"] != early_dir and not windows[i]["chop"]:
            final_drop = windows[i]["label"]
            # Look for recovery before final drop
            for j in range(i - 1, -1, -1):
                if windows[j]["dir"] == early_dir and not windows[j]["chop"]:
                    recovery = windows[j]["label"]
                    break
            break

    return {
        "date": bars[0][0].strftime('%Y-%m-%d'),
        "early_dir": early_dir,
        "early_net_pts": round(early_net, 2),
        "early_net_ticks": round(early_ticks, 1),
        "chop_count": chop_count,
        "pattern": pattern,
        "continues_early": continues_early,
        "final_drop": final_drop,
        "recovery": recovery,
        "windows": windows,
    }


def build_aggregate(results):
    valid = [r for r in results if r is not None]
    n = len(valid)
    if n == 0:
        return {"total_sessions": 0}

    patterns = Counter(r["pattern"] for r in valid)
    final_drop_times = Counter()
    for r in valid:
        if r["final_drop"]:
            final_drop_times[r["final_drop"]] += 1

    pattern_details = {}
    for p in patterns:
        pattern_details[p] = [r for r in valid if r["pattern"] == p]

    return {
        "total_sessions": n,
        "pattern_distribution": {p: {"count": c, "pct": round(c / n * 100, 1)}
                                    for p, c in patterns.items()},
        "final_drop_timing": dict(final_drop_times),
        "pattern_details": pattern_details,
    }


def main():
    parser = argparse.ArgumentParser(description="Classify 09:15-10:00 event patterns")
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
            chop_str = f"chops={r['chop_count']}"
            drop_str = f"final_drop={r['final_drop']}" if r['final_drop'] else "final_drop=N/A"
            print(f"  {d}: {r['pattern']:24} early={r['early_dir']}({r['early_net_ticks']:+.0f}t) "
                  f"{chop_str} | {drop_str}")

    agg = build_aggregate(results)

    if args.json:
        with open(os.path.join(OUTPUT_DIR, "aggregate_0915_1000.json"), 'w') as f:
            json.dump(agg, f, indent=2)
        for r in results:
            with open(os.path.join(OUTPUT_DIR, f"{r['date']}_0915_1000.json"), 'w') as f:
                json.dump(r, f, indent=2)
        print(f"\nJSON written to {OUTPUT_DIR}/")

    print(f"\n{'='*60}")
    print(f"09:15-10:00 PATTERN ANALYSIS ({len(results)} sessions)")
    print(f"{'='*60}")
    print(f"\nPattern Distribution:")
    for p, c in sorted(agg["pattern_distribution"].items(), key=lambda x: -x[1]["count"]):
        print(f"  {p:24} {c['count']:2} ({c['pct']:5.1f}%)")

    print(f"\nFinal Drop Timing:")
    for t, cnt in sorted(agg["final_drop_timing"].items(), key=lambda x: -x[1]):
        print(f"  {t}: {cnt}")

    print(f"\n{'='*60}")
    print(f"PATTERN DETAILS")
    print(f"{'='*60}")
    for p in ["A_TREND_CONTINUATION", "B_CHOP_RECOVERY_DROP", "C_STRONG_TREND", "D_REVERSAL"]:
        if p not in agg["pattern_details"]:
            continue
        print(f"\n--- {p} ---")
        for r in agg["pattern_details"][p]:
            win_str = ' '.join(f"{w['label']}:{w['dir']}({w['net_ticks']:+.0f}t)"
                               for w in r['windows'])
            print(f"  {r['date']}: early={r['early_dir']}({r['early_net_ticks']:+.0f}t) "
                  f"chops={r['chop_count']} final_drop={r['final_drop']}")
            print(f"    {win_str}")

    print(f"\nDone. {len(results)} sessions.")


if __name__ == "__main__":
    main()
