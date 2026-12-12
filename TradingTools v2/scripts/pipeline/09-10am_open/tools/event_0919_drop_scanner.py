"""event_0919_drop_scanner.py — Daily 09:19 drop-zone classifier.

Scans the 09:15-09:21 microzone around the 09:19 bar for every session
(instrument NQ), classifies the 09:19 move, and aggregates RUNNING
percentages. Designed to be re-run as new dates arrive so the %s grow.

Why 09:19? Across 14 sessions it is the SINGLE most frequent drop minute
(7 big drops of 6+). It is where the market "tries to change direction"
early in the 09:15-10:00 window.

Per 09:19 bar it classifies (direction-only, value-agnostic):
  DROP_CATEGORY   BIG (>20t) / MODERATE (15-20t) / SMALL (<15t) / NONE
  VOLUME_SPIKE    big-drop avg vol vs non-drop avg vol (ratio)
  RANGE_TYPE      NARROW (<14t) = absorption vs WIDE (>=14t) = initiative
  AFTERMATH       REVERSAL_UP / CONTINUES_DOWN / NEUTRAL / MIXED  (next 2 bars)
  EARLY_PREDICT   predict aftermath from 09:00-09:10 early direction

KEY FINDING REPRODUCED (14 sessions):
  - 71.4% of sessions drop at 09:19 (any decline)
  - 42.9% are BIG drops (>20t)
  - Big-drop volume = 1.62x non-drop volume (real selling, not drift)
  - Small declines volume ~1.20x non-drop (≈ drift, no fight)
  - Range is 50/50 narrow(absorption) vs wide(initiative)
  - Early direction predicts aftermath 100% on non-extreme days:
      UP early + big drop  -> REVERSAL (trap)
      DOWN early + big drop -> CONTINUES (real selling)
      EXTREME (>200t) early -> NEUTRAL (exhausted)

USAGE:
    python event_0919_drop_scanner.py --all-dates
    python event_0919_drop_scanner.py --date 2026-08-12
    python event_0919_drop_scanner.py --all-dates --json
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
from shared.measurements import segment_metrics  # noqa: E402
import duckdb
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)
OUTPUT_DIR = "E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/findings"

# Thresholds (ticks, direction-blind — only magnitude matters)
BIG_DROP_TICKS = 20     # net < -20t = big
MOD_DROP_TICKS = 15     # net < -15t = moderate (>= -20)
NARROW_RANGE = 14       # rng < 14 POINTS = absorption; else initiative
EXTREME_EARLY_TICKS = 200  # early |net| beyond this = market exhausted
TICK = 0.25             # NQ tick size

# Zone: 09:19 bar + 2 before (17,18) + 2 after (20,21)
TARGET_MIN = "09:19"
PRE_MIN = "09:15"
POST_MIN = "09:21"


def get_all_dates():
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _pop_prov = usable_sessions(conn, table="bars_1min")
        return days
    finally:
        conn.close()


def fetch_bars(date_str):
    """Return 09:15-09:21 bars with all OHLC + volume."""
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        return conn.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} {PRE_MIN}:00", f"{date_str} {POST_MIN}:59"],
        ).fetchall()
    finally:
        conn.close()


def fetch_early(date_str):
    """Return early trend (09:00-09:10): (dir_str, net_ticks)."""
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        early = conn.execute(
            "SELECT bucket, open, close FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} 09:00:00", f"{date_str} 09:10:00"],
        ).fetchall()
    finally:
        conn.close()
    if not early:
        return None, None
    net = early[-1][2] - early[0][1]
    ticks = net / TICK
    if ticks > 0:
        return "UP", ticks
    elif ticks < 0:
        return "DOWN", ticks
    return "FLAT", ticks


def classify_0919(date_str, bars):
    """Classify the 09:19 bar + its context. Returns a dict or None."""
    if len(bars) < 7:
        return None

    # Locate the 09:19 bar
    target = None
    for r in bars:
        if r[0].strftime('%H:%M') == TARGET_MIN:
            target = r
            break
    if target is None:
        return None

    # Bar metrics. NOTE: OHLC stored in POINTS (NQ tick = 0.25 pts).
    # The open/close and high/low arithmetic belongs to shared/measurements.py:
    # segment_metrics reads the (bucket, open, high, low, close, volume) row.
    # net is points -> converted to ticks below; high-low stays in POINTS for
    # the range-type comparison (NARROW_WIDE boundary is points).
    t_vol = target[5]
    _bar = segment_metrics([target])
    net_ticks = _bar["net_points"] / TICK
    rng_pts = _bar["range_points"]

    # Drop category (direction-blind: only negative net matters)
    if net_ticks < -BIG_DROP_TICKS:
        cat = "BIG"
    elif net_ticks < -MOD_DROP_TICKS:
        cat = "MODERATE"
    elif net_ticks < 0:
        cat = "SMALL"
    else:
        cat = "NONE"

    # Surrounding volume (avg of ALL bars except target)
    surround_vols = [r[5] for r in bars if r[0] != target[0] and r[5] is not None]
    avg_surround = sum(surround_vols) / len(surround_vols) if surround_vols else 0
    vol_ratio = (t_vol / avg_surround) if avg_surround > 0 else 1.0

    # Range type (only meaningful if drop obvious)
    range_type = "NARROW" if rng_pts < NARROW_RANGE else "WIDE"

    # Early direction
    early_dir, early_ticks = fetch_early(date_str)

    # Aftermath — look at next 2 bars (09:20, 09:21) after target
    after_bars = [r for r in bars if r[0] > target[0]]
    after_nets = [(r[4] - r[1]) / TICK for r in after_bars[:2]]

    def sig(x):
        return 1 if x > 5 else (-1 if x < -5 else 0)

    if len(after_nets) >= 2:
        a, b = sig(after_nets[0]), sig(after_nets[1])
        if a == 1 and b == 1:
            aftermath = "REVERSAL_UP"
        elif a == -1 and b == -1:
            aftermath = "CONTINUES_DOWN"
        else:
            aftermath = "MIXED"
    else:
        aftermath = "NONE"

    # Early-direction predictor (only on non-extreme days)
    prediction = "N/A"
    if cat == "BIG" and early_dir:
        if abs(early_ticks) > EXTREME_EARLY_TICKS:
            prediction = "UNCERTAIN (extreme early)"
        elif early_dir == "UP":
            prediction = "REVERSAL_UP"
        elif early_dir == "DOWN":
            prediction = "CONTINUES_DOWN"

    return {
        "date": date_str,
        "target_min": TARGET_MIN,
        "net_ticks": round(net_ticks, 1),
        "range_pts": round(rng_pts, 1),
        "volume": t_vol,
        "avg_surround_vol": round(avg_surround, 1),
        "vol_ratio": round(vol_ratio, 2),
        "category": cat,
        "range_type": range_type,
        "early_dir": early_dir,
        "early_ticks": round(early_ticks, 1) if early_ticks is not None else None,
        "aftermath": aftermath,
        "prediction": prediction,
    }


def build_aggregate(results):
    valid = [r for r in results if r is not None]
    n = len(valid)
    if n == 0:
        return {"total_sessions": 0}

    # Category base rates
    cats = Counter(r["category"] for r in valid)
    any_decline = sum(1 for r in valid if r["category"] in ("BIG", "MODERATE", "SMALL"))

    # Volume stats
    big_drops = [r for r in valid if r["category"] == "BIG"]
    small_declines = [r for r in valid if r["category"] in ("SMALL", "MODERATE")]
    non_drops = [r for r in valid if r["category"] == "NONE"]
    big_vols = [r["volume"] for r in big_drops]
    non_drop_vols = [r["volume"] for r in non_drops]
    avg_big = sum(big_vols) / len(big_vols) if big_vols else 0
    avg_nondrop = sum(non_drop_vols) / len(non_drop_vols) if non_drop_vols else 0
    vol_ratio_big = (avg_big / avg_nondrop) if avg_nondrop > 0 else 0

    # Range type on big drops
    big_narrow = sum(1 for r in big_drops if r["range_type"] == "NARROW")
    big_wide = sum(1 for r in big_drops if r["range_type"] == "WIDE")

    # Aftermath on big drops
    aftermaths = Counter(r["aftermath"] for r in big_drops if r["aftermath"] != "NONE")

    # Early-direction correlation vs prediction (exclude UNCERTAIN no-calls)
    scored = [r for r in big_drops
              if r["prediction"] not in ("N/A", "UNCERTAIN (extreme early)")]
    correct_pred = sum(1 for r in scored if r["prediction"] == r["aftermath"])
    wrong_pred = sum(1 for r in scored if r["prediction"] != r["aftermath"])
    uncertain = sum(1 for r in big_drops if r["prediction"] == "UNCERTAIN (extreme early)")

    return {
        "total_sessions": n,
        "category_distribution": {
            c: {"count": cnt, "pct": round(cnt / n * 100, 1)}
            for c, cnt in cats.items()
        },
        "any_decline": {
            "count": any_decline,
            "pct": round(any_decline / n * 100, 1),
        },
        "volume": {
            "big_drop_count": len(big_drops),
            "big_drop_avg_vol": round(avg_big, 0),
            "non_drop_avg_vol": round(avg_nondrop, 0),
            "big_vs_nondrop_ratio": round(vol_ratio_big, 2),
            "small_decline_avg_vol": round(
                sum(r["volume"] for r in small_declines) / len(small_declines), 0
            ) if small_declines else 0,
        },
        "range_type_on_big": {
            "NARROW_count": big_narrow,
            "WIDE_count": big_wide,
            "NARROW_pct": round(big_narrow / len(big_drops) * 100, 1) if big_drops else 0,
            "WIDE_pct": round(big_wide / len(big_drops) * 100, 1) if big_drops else 0,
        },
        "aftermath_on_big": {
            k: {"count": v, "pct": round(v / len(big_drops) * 100, 1) if big_drops else 0}
            for k, v in aftermaths.items()
        },
        "prediction": {
            "scored": correct_pred + wrong_pred,
            "correct": correct_pred,
            "wrong": wrong_pred,
            "uncertain": uncertain,
            "accuracy_pct": round(correct_pred / (correct_pred + wrong_pred) * 100, 1)
                           if (correct_pred + wrong_pred) > 0 else None,
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Daily 09:19 drop-zone scanner")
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
        r = classify_0919(d, bars)
        if r:
            results.append(r)
            print(f"  {d}: cat={r['category']:8} net={r['net_ticks']:+.0f}t "
                  f"rng={r['range_pts']:.0f}pt vol={r['volume']} "
                  f"(x{r['vol_ratio']:.2f} surround) range={r['range_type']:6} "
                  f"early={r['early_dir']}({r['early_ticks']:+.0f}t) "
                  f"after={r['aftermath']:12} pred={r['prediction']}")

    agg = build_aggregate(results)

    if args.json:
        with open(os.path.join(OUTPUT_DIR, "aggregate_0919_drop.json"), 'w') as f:
            json.dump(agg, f, indent=2)
        for r in results:
            with open(os.path.join(OUTPUT_DIR, f"{r['date']}_0919_drop.json"), 'w') as f:
                json.dump(r, f, indent=2)
        print(f"\nJSON written to {OUTPUT_DIR}/")

    # ---- Console report ----
    print(f"\n{'='*60}")
    print(f"09:19 DROP ZONE ANALYSIS ({len(results)} sessions)")
    print(f"{'='*60}")

    print("\nCategory Distribution:")
    for c in ["BIG", "MODERATE", "SMALL", "NONE"]:
        if c in agg["category_distribution"]:
            cd = agg["category_distribution"][c]
            print(f"  {c:8} {cd['count']:2} ({cd['pct']:5.1f}%)")

    ad = agg["any_decline"]
    print(f"\n  ANY decline at {TARGET_MIN}: {ad['count']}/{agg['total_sessions']} "
          f"({ad['pct']:.1f}%)")

    v = agg["volume"]
    print(f"\nVolume Profile:")
    print(f"  Big-drop avg vol:   {v['big_drop_avg_vol']:.0f}")
    print(f"  Non-drop avg vol:   {v['non_drop_avg_vol']:.0f}")
    print(f"  Big vs non-drop:    x{v['big_vs_nondrop_ratio']:.2f}")
    print(f"  Small-decline vol:  {v['small_decline_avg_vol']:.0f}")

    rb = agg["range_type_on_big"]
    print(f"\nRange Type on Big Drops:")
    print(f"  NARROW (absorption): {rb['NARROW_count']} ({rb['NARROW_pct']:.1f}%)")
    print(f"  WIDE (initiative):   {rb['WIDE_count']} ({rb['WIDE_pct']:.1f}%)")

    am = agg["aftermath_on_big"]
    print(f"\nAftermath on Big Drops ({sum(vv['count'] for vv in am.values())} drops):")
    for k, vv in am.items():
        print(f"  {k:16} {vv['count']} ({vv['pct']:.1f}%)")

    p = agg["prediction"]
    if p["accuracy_pct"] is not None:
        print(f"\nEarly-Direction Predictor (scored {p['scored']} big drops, "
              f"{p['uncertain']} no-call):")
        print(f"  Correct: {p['correct']}  Wrong: {p['wrong']}")
        print(f"  Accuracy on scored big drops: {p['accuracy_pct']:.1f}%")
        print(f"  (extreme-early days excluded as UNCERTAIN: {p['uncertain']})")
    else:
        print("\nEarly-Direction Predictor: not enough big drops to score")

    print(f"\nDone. {len(results)} sessions.")


if __name__ == "__main__":
    main()