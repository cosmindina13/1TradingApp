"""Compare 1-minute and 15-second detection across every session.

    python compare_resolutions.py
    python compare_resolutions.py --date 2026-08-18
    python compare_resolutions.py --ladder-thresholds 4,6,8

The question this answers: **which bar size detects the structure best, so the
section can fix on one?**

Method notes, because these matter for the verdict:

- Price thresholds (points) are IDENTICAL across resolutions. A 10pt reversal is
  10pt whether measured on 1-minute or 15-second bars.
- BAR-COUNT parameters are NOT comparable and must be scaled, or the
  comparison is rigged. `confirm_bars=2` on 1-minute data is an 8-second hold on
  15-second data. This module scales by 4 and says so in the output.
- The only fair verdict available without a chart-side ground truth is
  STRUCTURAL: which resolution resolves more distinct turning points without
  inflating the count with noise. That is a proxy, not a verdict on accuracy.
  The chart review is still the arbiter.
"""
from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path
from typing import Any, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from detectors import (  # noqa: E402
    ConsumeConfig, MiddayConfig, SpikeGateConfig, VShapeConfig,
    detect_consumption, detect_midday_event, detect_spike_gate, detect_v_shape,
    measure_slots,
)
from shared.zigzag import ZigzagConfig, detect_zigzag  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
INSTRUMENT = "NQ"
FETCH_LO, FETCH_HI = "10:40:00", "12:30:00"

# 1 min -> 15 sec is a 4x change in bars per minute.
BAR_SCALE = {"1min": 1, "15sec": 4}


def fetch(con, date: str, table: str) -> list[tuple]:
    return con.execute(
        f"""SELECT bucket, open, high, low, close, volume FROM {table}
            WHERE instrument = '{INSTRUMENT}'
              AND CAST(bucket AS DATE) = DATE '{date}'
              AND bucket >= CAST('{date} {FETCH_LO}' AS TIMESTAMP)
              AND bucket <  CAST('{date} {FETCH_HI}' AS TIMESTAMP)
            ORDER BY bucket"""
    ).fetchall()


def minute(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def hour_bars(bars: Sequence[tuple]) -> list[tuple]:
    return [b for b in bars if 660 <= minute(b[0]) < 720]


def legs_at(bars: Sequence[tuple], res: str, reversal: float,
            confirm_1min: int) -> tuple[int, int, int]:
    """Return (leg_count, pivot_count, zero_size_legs) at this resolution.

    confirm_bars is scaled so the HOLD WINDOW is comparable across resolutions.
    """
    scale = BAR_SCALE[res]
    cfg = ZigzagConfig(
        reversal_pts=reversal,
        confirm_bars=max(1, confirm_1min * scale),
        wick_max_frac=0.5,
        min_leg_pts=reversal / 2,
        pause_pts=3.0,
        buckets=(("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719)),
    )
    r = detect_zigzag(hour_bars(bars), cfg)
    legs = r["legs"]
    zero = sum(1 for l in legs if l["net_pts"] <= 0)
    return r["summary"]["leg_count"], r["summary"]["pivot_count"], zero


def ladder_like(bars: Sequence[tuple], res: str, reversal: float,
                confirm_1min: int) -> int:
    """Count legs whose interior contains a counter-move >= 50% of leg size.

    This is a PROXY for "did the detector resolve the steps inside this leg?"
    Since confirmed legs always alternate, a ladder can only show up as
    internal sub-structure, and this measures exactly that.
    """
    scale = BAR_SCALE[res]
    cfg = ZigzagConfig(reversal_pts=reversal, confirm_bars=max(1, confirm_1min * scale),
                       wick_max_frac=0.5, min_leg_pts=reversal / 2, pause_pts=3.0,
                       buckets=(("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719)))
    hb = hour_bars(bars)
    index = {b[0]: i for i, b in enumerate(hb)}
    n = 0
    for leg in detect_zigzag(hb, cfg)["legs"]:
        a, b = index.get(_ts(leg["start_time"])), index.get(_ts(leg["end_time"]))
        if a is None or b is None or b - a < 2:
            continue
        seg = hb[a + 1:b]
        if not seg:
            continue
        if leg["direction"] == "UP":
            adv = min(x[3] for x in seg)
        else:
            adv = max(x[2] for x in seg)
        if leg["net_pts"] > 0 and (leg["end_price"] - adv) >= leg["net_pts"] * 0.5:
            n += 1
    return n


def _ts(hhmm: str) -> str:
    return f"1900-01-01 {hhmm}:00"


def med(xs: Sequence[float]) -> float:
    return statistics.median(xs) if xs else 0.0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", help="single day instead of all")
    ap.add_argument("--reversal", type=float, default=10.0)
    ap.add_argument("--confirm", type=int, default=2, help="in 1-MINUTE bars")
    ap.add_argument("--out", default=str(HERE / "reports" / "resolution_comparison.md"))
    args = ap.parse_args()

    con = duckdb.connect(DB, read_only=True)
    if args.date:
        days = [args.date]
    else:
        days = [str(r[0]) for r in con.execute(
            f"""SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min
                WHERE instrument = '{INSTRUMENT}' AND EXTRACT(hour FROM bucket) = 11
                ORDER BY 1""").fetchall()]

    rows: list[dict[str, Any]] = []
    for d in days:
        b1 = fetch(con, d, "bars_1min")
        b15 = fetch(con, d, "bars_15sec")
        if not b1 or not b15:
            print(f"{d}: SKIP (1min={len(b1)} 15sec={len(b15)})")
            continue
        r1, p1, z1 = legs_at(b1, "1min", args.reversal, args.confirm)
        r15, p15, z15 = legs_at(b15, "15sec", args.reversal, args.confirm)
        rows.append({
            "date": d,
            "bars_1min": len(hour_bars(b1)), "bars_15sec": len(hour_bars(b15)),
            "legs_1min": r1, "legs_15sec": r15,
            "pivots_1min": p1, "pivots_15sec": p15,
            "zero_1min": z1, "zero_15sec": z15,
            "ladder_1min": ladder_like(b1, "1min", args.reversal, args.confirm),
            "ladder_15sec": ladder_like(b15, "15sec", args.reversal, args.confirm),
            "spike": detect_spike_gate(b1),
            "midday": detect_midday_event(b1),
            "vshape": detect_v_shape(b1),
            "consume": detect_consumption(b1),
        })
    con.close()

    if not rows:
        print("no sessions with both resolutions")
        return 1

    n = len(rows)
    L: list[str] = []
    add = L.append
    add("# Resolution comparison — 1 minute vs 15 seconds")
    add("")
    add(f"**{n} sessions · NQ · reversal {args.reversal:g} pt · "
        f"confirm {args.confirm} 1-min bar(s), scaled to "
        f"{args.confirm * 4} on 15s**")
    add("")
    add("Price thresholds are identical across resolutions. Bar-count parameters "
        "are scaled 4x so the *hold window* is comparable; without that the "
        "comparison would be rigged in favour of whichever bar size had the "
        "stricter confirmation.")
    add("")
    add("All values are `status: unvalidated` first estimates.")
    add("")

    add("## Verdict inputs — the headline table")
    add("")
    add("| Metric | 1 min | 15 sec | Which resolves more? |")
    add("|---|---:|---:|---|")
    for key, lab, better in [
        ("legs", "Legs per session (median)", "more"),
        ("pivots", "Pivots per session (median)", "more"),
        ("zero", "Zero-size legs (total)", "fewer"),
        ("ladder", "Legs with internal counter-move (total)", "more"),
    ]:
        a = [r[f"{key}_1min"] for r in rows]
        b = [r[f"{key}_15sec"] for r in rows]
        ma, mb = med(a), med(b)
        if better == "more":
            w = "15 sec" if mb > ma else ("1 min" if ma > mb else "tie")
        else:
            w = "1 min" if ma < mb else ("15 sec" if mb < ma else "tie")
        add(f"| {lab} | {ma:g} | {mb:g} | **{w}** |")
    add("")

    add("## Per-session legs")
    add("")
    add("| Date | 1min legs | 15s legs | 1min pivots | 15s pivots | ladder 1min | ladder 15s |")
    add("|---|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        add(f"| {r['date']} | {r['legs_1min']} | {r['legs_15sec']} | "
            f"{r['pivots_1min']} | {r['pivots_15sec']} | "
            f"{r['ladder_1min']} | {r['ladder_15sec']} |")
    add("")

    add("## Does 15s add structure or just noise?")
    add("")
    add("A resolution that only adds noise shows more legs of the SAME length. "
        "One that resolves real structure shows more legs that are SHORTER. "
        "Median duration is the discriminator.")
    add("")
    add("| Resolution | Median leg duration (min) | Median legs/session |")
    add("|---|---:|---:|")
    con2 = duckdb.connect(DB, read_only=True)
    for res in ("1min", "15sec"):
        table = "bars_1min" if res == "1min" else "bars_15sec"
        durs: list[float] = []
        for r in rows:
            b = fetch(con2, r["date"], table)
            cfg = ZigzagConfig(reversal_pts=args.reversal,
                               confirm_bars=max(1, args.confirm * BAR_SCALE[res]),
                               wick_max_frac=0.5, min_leg_pts=args.reversal / 2,
                               pause_pts=3.0,
                               buckets=(("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719)))
            for leg in detect_zigzag(hour_bars(b), cfg)["legs"]:
                durs.append(leg["duration_min"])
        add(f"| {res} | {med(durs):g} | {med([r[f'legs_{res}'] for r in rows]):g} |")
    con2.close()
    add("")

    add("## Threshold ladder at both resolutions")
    add("")
    con3 = duckdb.connect(DB, read_only=True)
    cache = {r["date"]: (fetch(con3, r["date"], "bars_1min"),
                         fetch(con3, r["date"], "bars_15sec")) for r in rows}
    con3.close()
    add("| reversal | 1min legs | 15s legs | delta |")
    add("|---:|---:|---:|---:|")
    for rev in (4.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0):
        a = [legs_at(c[0], "1min", rev, args.confirm)[0] for c in cache.values()]
        b = [legs_at(c[1], "15sec", rev, args.confirm)[0] for c in cache.values()]
        ma, mb = med(a), med(b)
        add(f"| {rev:g} pt | {ma:g} | {mb:g} | {mb - ma:+g} |")
    add("")

    add("## Volume-based tools (1 min only, and why that is correct)")
    add("")
    spike = sum(1 for r in rows if r["spike"].get("fired"))
    mid = sum(1 for r in rows if r["midday"].get("fired"))
    elig = sum(1 for r in rows if r["consume"].get("eligible"))
    vs: dict[str, int] = {}
    for r in rows:
        vs[r["vshape"].get("label", "?")] = vs.get(r["vshape"].get("label", "?"), 0) + 1
    add(f"| Tool | Fired | Denominator | Rate |")
    add(f"|---|---:|---:|---:|")
    add(f"| T2 11:00 spike | {spike} | {n} | {100 * spike / n:.0f}% |")
    add(f"| T4 12:00 event | {mid} | {n} | {100 * mid / n:.0f}% |")
    add(f"| T3 consumption eligible | {elig} | {n} | {100 * elig / n:.0f}% |")
    add("")
    add(f"T6 V-shape labels: " + ", ".join(f"{k} {v}" for k, v in sorted(vs.items())) +
        f" (n={n}).")
    add("")
    add("**These are volume/price-scalar tools, not structural ones.** T2 and T4 "
        "compare a *mean* over a window, so finer bars change the mean very "
        "little and add no information. T3 and T6 measure net displacement across "
        "a fixed window, which is also resolution-independent. Running them at "
        "15s would produce near-identical numbers plus four times the rows. "
        "**They are correct at 1 minute and should stay there.**")
    add("")

    add("## Recommendation logic")
    add("")
    more_legs_15 = med([r["legs_15sec"] for r in rows]) > med([r["legs_1min"] for r in rows])
    more_ladder_15 = (sum(r["ladder_15sec"] for r in rows) >
                      sum(r["ladder_1min"] for r in rows))
    add(f"- 15s produces **more legs**: {more_legs_15}")
    add(f"- 15s finds **more internal counter-moves (ladder proxy)**: {more_ladder_15}")
    add("")
    add("Read the recommendation from those two, then confirm on the charts. "
        "Structural resolution is necessary but not sufficient: a detector that "
        "finds more pivots is only better if the pivots are the ones a trader "
        "would draw. **That check is yours, on the day reports.**")
    add("")

    out = Path(args.out)
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"written: {out}")
    print(f"sessions: {n}")
    for r in rows[:5]:
        print(f"  {r['date']}: 1min legs={r['legs_1min']} 15s legs={r['legs_15sec']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
