"""event_box_pattern_scanner.py — Detect the BOX / FLAG pattern in 09:15-10:00 UTC.

Also known (academically) as the FLAG pattern (or consolidation rectangle):
  - The "flagpole" = a directional move (here: a DROP into the level)
  - The "flag"    = a tight, horizontal, rangebound consolidation (the BOX)
  - The "break"   = continuation out of the box (here: a RECOVERY up)

We scan the whole 09:15-10:00 window per session and report every box found,
plus running aggregates (frequency, timing distribution, and AVERAGE DURATION).

--- BOX DEFINITION (3 phases, band-based) ---
  PHASE 1 DROP    : cumulative close-change >= DROP_TICKS down (over 1-3 bars)
  PHASE 2 BOX     : at least CHOP_MIN_BARS churn in a horizontal band.
                     Box total height (highs AND lows, incl. wicks) <= BOX_BAND_PT.
                     Stops at the FIRST bar that breaks the band.
  PHASE 3 RECOVER : cumulative close-change >= RECOVER_TICKS up, in the
                     RECOVER_WINDOW bars after the box body ends.

Direction-blind: magnitudes only (ticks/pt), same philosophy as the other
event_*_pattern scripts.

USAGE:
    python event_box_pattern_scanner.py --all-dates
    python event_box_pattern_scanner.py --date 2026-08-14
    python event_box_pattern_scanner.py --all-dates --json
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

# ---- BOX detection parameters (tuned on 14 NQ sessions) ----
DROP_TICKS = -20        # phase 1: drop of at least -20t (5 pts) into the box
BOX_BAND_PT = 15.0      # phase 2: full box (high-low incl wicks) <= 15 pts tall
CHOP_MIN_BARS = 3       # phase 2: at least 3 bars of box body
RECOVER_TICKS = 20      # phase 3: recovery lifts close >= +20t above the box
RECOVER_WINDOW = 5      # phase 3: recovery must happen within 5 bars after box
BOX_MAX_BARS = 15       # absolute cap on box body length
TICK = 0.25             # NQ tick size

# ---- Scan window ----
SCAN_START = "09:15"
SCAN_END = "10:00"


def get_all_dates():
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        days, _pop_prov = usable_sessions(conn, table="bars_1min")
        return days
    finally:
        conn.close()


def fetch_bars(date_str, after=False):
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        end = "10:10" if after else "10:00"
        return conn.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_1min "
            "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [f"{date_str} {SCAN_START}:00", f"{date_str} {end}:59"],
        ).fetchall()
    finally:
        conn.close()


def find_boxes(rows):
    """Detect BOX/flag patterns. Returns list of box dicts. rows = OHLCV bars."""
    boxes = []
    n = len(rows)
    i = 0
    while i < n:
        # ---- PHASE 1: DROP ----
        drop_net = 0.0
        drop_start = i
        drop_end = None
        prev_close = rows[i][1]
        for s in range(i, min(i + 3, n)):
            drop_net += (rows[s][4] - prev_close) / TICK
            prev_close = rows[s][4]
            if drop_net <= DROP_TICKS:
                drop_end = s
                break
        if drop_end is None:
            i += 1
            continue

        # floor/ceiling so far (use low/high to capture wicks = box thickness)
        bbox_min = min(rows[t][3] for t in range(drop_start, drop_end + 1))
        bbox_max = max(rows[t][2] for t in range(drop_start, drop_end + 1))

        # ---- PHASE 2: BOX body ----
        j = drop_end + 1
        body = []
        while j < n and (j - (drop_end + 1)) < BOX_MAX_BARS:
            hi, lo = rows[j][2], rows[j][3]
            bbox_max = max(bbox_max, hi)
            bbox_min = min(bbox_min, lo)
            if (bbox_max - bbox_min) > BOX_BAND_PT:
                bbox_max, bbox_min = max(bbox_max, hi), min(bbox_min, lo)  # noop rollback
                break
            body.append((rows[j][0], rows[j][2], rows[j][3], rows[j][4]))
            j += 1

        if len(body) < CHOP_MIN_BARS:
            i = drop_end + 1
            continue

        # ---- PHASE 3: RECOVER ----
        k = j
        rec_total = 0.0
        while k < n and (k - j) < RECOVER_WINDOW:
            rec_total += (rows[k][4] - rows[k][1]) / TICK
            if rec_total > RECOVER_TICKS:
                break
            k += 1

        if rec_total > RECOVER_TICKS and k < n:
            boxes.append({
                "drop_start": drop_start,
                "drop_end": drop_end,
                "body_start": drop_end + 1,
                "body_end": j - 1,
                "recover_end": k,
                "drop_net": round(drop_net, 1),
                "num_body": len(body),
                "box_height_pt": round((bbox_max - bbox_min), 1),
                "recover_net": round(rec_total, 1),
                "drop_t": rows[drop_start][0].strftime('%H:%M'),
                "body_start_t": rows[drop_end + 1][0].strftime('%H:%M'),
                "body_end_t": rows[j - 1][0].strftime('%H:%M'),
                "rec_t": rows[k][0].strftime('%H:%M'),
                "box_floor": round(bbox_min, 2),
                "box_top": round(bbox_max, 2),
                # Duration = total bars: drop + body (recovery is the exit marker)
                "total_bars": (j - drop_start),
                "body_bars": len(body),
            })
            i = k + 1
        else:
            i = drop_end + 1
    return boxes


def build_aggregate(all_boxes):
    n_sessions = len({b["date"] for b in all_boxes})  # sessions with >=1 box
    n_total = len(all_boxes)
    if n_total == 0:
        return {"total_boxes": 0}

    # Timing distribution — where boxes START
    start_times = Counter(b["drop_t"] for b in all_boxes)

    # Duration stats (in MINUTES = number of bars)
    durations = [b["total_bars"] for b in all_boxes]
    body_durations = [b["body_bars"] for b in all_boxes]

    # Height
    heights = [b["box_height_pt"] for b in all_boxes]

    return {
        "total_boxes": n_total,
        "sessions_with_box": n_sessions,
        "box_start_timing": {k: v for k, v in sorted(start_times.items())},
        "duration_minutes": {
            "avg": round(sum(durations) / len(durations), 1),
            "min": min(durations),
            "max": max(durations),
        },
        "body_bars": {
            "avg": round(sum(body_durations) / len(body_durations), 1),
            "min": min(body_durations),
            "max": max(body_durations),
        },
        "box_height_pt": {
            "avg": round(sum(heights) / len(heights), 1),
            "min": min(heights),
            "max": max(heights),
        },
    }


def classify_followup(post):
    """Classify the 10-min window AFTER a box's recover point."""
    if len(post) < 8:
        return None
    T_local = TICK
    total = (post[-1][4] - post[0][1]) / T_local
    up_bars = sum(1 for p in post if (p[4] - p[1]) / T_local > 5)
    dn_bars = sum(1 for p in post if (p[4] - p[1]) / T_local < -5)

    # flat run at start (|net| < 10t consecutive)
    flat_run = 0
    for p in post:
        if abs((p[4] - p[1]) / T_local) < 10:
            flat_run += 1
        else:
            break

    # max cumulative drawdown from post-open
    cum, min_cum, prev_close = 0.0, 0.0, post[0][1]
    for p in post:
        cum += (p[4] - prev_close) / T_local
        min_cum = min(min_cum, cum)
        prev_close = p[4]

    if flat_run >= 3 and min_cum < -25:
        return "FLAT_THEN_DOWN"
    if total > 20 and up_bars > dn_bars:
        return "UP_RESUME"
    if min_cum < -40:
        return "DOWN_MOMENTUM"
    return "CHOPPY_MIXED"


def build_after_aggregate(counts):
    n = sum(counts.values())
    if n == 0:
        return {"total": 0}
    return {
        "total": n,
        "distribution": {k: {"count": v, "pct": round(v / n * 100, 1)}
                         for k, v in counts.items()},
    }


def main():
    parser = argparse.ArgumentParser(description="Detect BOX/flag pattern in 09:15-10:00")
    parser.add_argument("--date", help="YYYY-MM-DD")
    parser.add_argument("--all-dates", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--after", action="store_true",
                        help="Also classify the 10-min FOLLOW-UP after each box's recover")
    args = parser.parse_args()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if args.all_dates:
        dates = get_all_dates()
    elif args.date:
        dates = [args.date]
    else:
        print("ERROR: --date or --all-dates required")
        sys.exit(1)

    all_boxes = []
    after_counts = Counter()
    for d in dates:
        rows = fetch_bars(d, after=args.after)
        if not rows:
            print(f"  SKIP {d}: no data")
            continue
        boxes = find_boxes(rows)
        for b in boxes:
            b["date"] = d
            all_boxes.append(b)
            if args.after:
                rec = b["recover_end"]
                post = rows[rec + 1: rec + 11]
                follow = classify_followup(post) if post else None
                b["followup"] = follow
                if follow:
                    after_counts[follow] += 1
        if boxes:
            print(f"  {d}: {len(boxes)} box(es)")
            for b in boxes:
                fu = f"  follow={b.get('followup','-')}" if args.after else ""
                print(f"    DROP@{b['drop_t']} ({b['drop_net']:+.0f}t) -> BOX {b['body_start_t']}-{b['body_end_t']} "
                      f"[{b['body_bars']} bars H={b['box_height_pt']:.0f}pt floor={b['box_floor']:.0f}] "
                      f"-> REC@{b['rec_t']} ({b['recover_net']:+.0f}t) dur={b['total_bars']}min{fu}")
        else:
            print(f"  {d}: no box")

    agg = build_aggregate(all_boxes)
    after_agg = build_after_aggregate(after_counts) if args.after else None

    if args.json:
        with open(os.path.join(OUTPUT_DIR, "aggregate_box_pattern.json"), 'w') as f:
            json.dump(agg, f, indent=2)
        for b in all_boxes:
            with open(os.path.join(OUTPUT_DIR, f"{b['date']}_box_pattern.json"), 'w') as f:
                json.dump(b, f, indent=2)
        print(f"\nJSON written to {OUTPUT_DIR}/")

    print(f"\n{'='*60}")
    print(f"BOX / FLAG PATTERN ANALYSIS ({len(all_boxes)} boxes)")
    print(f"{'='*60}")

    if agg.get("total_boxes", 0) == 0:
        print("\nNo boxes found in the scanned window.")
        return

    print(f"\nTotal boxes: {agg['total_boxes']}")
    print(f"Sessions with >=1 box: {agg['sessions_with_box']}")

    print(f"\nBox start timing:")
    for t, c in sorted(agg["box_start_timing"].items()):
        print(f"  {t}: {c}")

    d = agg["duration_minutes"]
    print(f"\nAverage box DURATION (drop+body, minutes):")
    print(f"  avg={d['avg']}  min={d['min']}  max={d['max']}")

    b = agg["body_bars"]
    print(f"\nBox BODY length (bars):")
    print(f"  avg={b['avg']}  min={b['min']}  max={b['max']}")

    h = agg["box_height_pt"]
    print(f"\nBox height (points):")
    print(f"  avg={h['avg']}  min={h['min']}  max={h['max']}")

    n_sessions = agg["sessions_with_box"]
    print(f"\nDone. {aggregate_sessions_total()} total sessions scanned.")


def aggregate_sessions_total():
    return len(get_all_dates())


if __name__ == "__main__":
    main()