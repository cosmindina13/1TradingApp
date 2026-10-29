"""PRELIMINARY PROBE #3 -- Sep 15, 07:00-13:00, volatile -> slow walk.

Answers the user's narrowed ask: on ONE day, does per-block median
calibration let us see the market change character between a volatile
section and a slow one, and does the score say so?

CALIBRATION IS LEAVE-ONE-DAY-OUT. Every median on the focus day is built
from the OTHER 16 sessions only. Sep 15 never contributes to its own
scale - otherwise the day being measured defines the ruler.

TWO AXES, NEVER FUSED:
  direction -3..+3  from net vs that block's own median |net|
  activity   0..3   from range vs that block's own median range
  efficiency raw    net/range, kept raw because fusing it destroys the
                    exact information it exists to carry (Sep 15 10:00:
                    415pt path, 2.2pt net, efficiency 0.04).

SUB-SCORE RESOLUTION: 5-minute buckets, 6 per 30-min block, each
calibrated against its own 5-min slot median across the other 16 days.
Minute-level scoring is noisier than the section question needs.
"""
from __future__ import annotations

import statistics as st

import duckdb

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
FOCUS_DAY = "2026-09-15"
W_START_MIN, W_END_MIN = 7 * 60, 13 * 60          # 07:00-13:00
#: direction rungs as multiples of the block's own median |net|.
#: top rung 1.5 not 2.0: probe #2 measured 2.0 unreachable (0/15 blocks).
RUNGS = ((0.33, 1), (1.0, 2), (1.5, 3))
#: activity rungs as multiples of the block's own median range.
ACT_RUNGS = ((0.8, 1), (1.3, 2), (1.8, 3))


def lbl(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def grade_signed(net: float, med: float) -> int:
    """-3..+3 from net relative to the block's own typical movement."""
    if med <= 0:
        return 0
    r = net / med
    mag = 0
    for cut, g in RUNGS:
        if abs(r) >= cut:
            mag = g
    if mag == 0:
        return 0
    return mag if r > 0 else -mag


def grade_activity(rng: float, med: float) -> int:
    """0..3 from range relative to the block's own typical range."""
    if med <= 0:
        return 0
    r = rng / med
    g = 0
    for cut, a in ACT_RUNGS:
        if r >= cut:
            g = a
    return g


def transition(a: int, b: int) -> str:
    """What happened between two consecutive block scores.

    PROBE #2 BUG FIXED: equal scores must read UNCHANGED. Probe #2
    compared `abs(b) > abs(a)` only, so +3 -> +3 printed ACCEL.
    """
    if a == b:
        return "UNCHANGED"
    if a == 0:
        return "BUILD"
    if b == 0:
        return "DIE"
    if (a > 0) != (b > 0):
        return "REVERSAL"
    return "ACCEL" if abs(b) > abs(a) else "DECEL"


def main() -> None:
    conn = duckdb.connect(DB, read_only=True)

    # ---- pull 1-min bars for the whole population -----------------------
    bars = conn.execute(
        "select bucket::date, bucket, open, high, low, close "
        "from bars_1min where instrument='NQ' "
        "order by bucket::date, bucket").fetchall()
    days = sorted({str(d) for d, *_ in bars})
    print(f"population: {len(days)} sessions with 1-min bars, "
          f"{len(bars):,} bars")
    others = [d for d in days if d != FOCUS_DAY]
    print(f"calibration days (leave-one-out): {len(others)} "
          f"-- {FOCUS_DAY} excluded\n")

    # ---- 30-min blocks: net + range per block per day --------------------
    blk: dict[str, dict[str, dict]] = {}
    for d, ts, o, h, l, c in bars:
        m = ts.hour * 60 + ts.minute
        if not (W_START_MIN <= m < W_END_MIN):
            continue
        b = lbl(m - m % 30)
        cell = blk.setdefault(b, {}).setdefault(str(d), {
            "o": o, "h": h, "l": l, "net": 0.0, "range": 0.0})
        cell["h"] = max(cell["h"], h)
        cell["l"] = min(cell["l"], l)
        cell["net"] = c - cell["o"]                       # open of block
        cell["range"] = cell["h"] - cell["l"]
        cell["close"] = c

    blocks = [lbl(W_START_MIN + 30 * i)
              for i in range((W_END_MIN - W_START_MIN) // 30)]

    # ---- 5-min sub-buckets ----------------------------------------------
    sub: dict[str, dict[str, dict]] = {}
    for d, ts, o, h, l, c in bars:
        m = ts.hour * 60 + ts.minute
        if not (W_START_MIN <= m < W_END_MIN):
            continue
        s = lbl(m - m % 5)
        cell = sub.setdefault(s, {}).setdefault(str(d), {
            "o": o, "h": h, "l": l})
        cell["h"] = max(cell["h"], h)
        cell["l"] = min(cell["l"], l)
        cell["net"] = c - cell["o"]

    # ---- medians from the OTHER 16 days only ----------------------------
    def med(f, slot):
        vals = [abs(f(blk[slot][d])) for d in others if d in blk[slot]]
        return st.median(vals) if vals else 0.0

    med_net = {b: med(lambda x, d=d: x["net"], b) for b in blocks}
    med_rng = {b: med(lambda x: x["range"], b) for b in blocks}
    med_close = {b: st.median([blk[b][d]["close"] for d in others
                              if d in blk[b]]) for b in blocks}

    def submed(s):
        vals = [abs(sub[s][d]["net"]) for d in others if d in sub[s]]
        return st.median(vals) if vals else 0.0

    sub_med = {s: submed(s) for s in sorted(sub)}

    # ================= REPORT ============================================
    print("=" * 96)
    print(f"  SEP 15, {lbl(W_START_MIN)}-{lbl(W_END_MIN)} UTC  --  "
          f"per-block calibration from {len(others)} other sessions")
    print("=" * 96)
    print(f"\n  {'blk':>5} {'medCLOSE':>9} {'medNET':>8} {'medRANGE':>9} "
          f"| {'NET':>8} {'RANGE':>7} {'eff':>5} | {'DIR':>4} {'ACT':>4}")
    print("  " + "-" * 90)
    seq = []
    for b in blocks:
        day = blk[b][FOCUS_DAY]
        net, rng = day["net"], day["range"]
        eff = net / rng if rng else 0.0
        g = grade_signed(net, med_net[b])
        a = grade_activity(rng, med_rng[b])
        seq.append((b, g, a))
        netr = net / med_net[b] if med_net[b] else 0.0
        rngr = rng / med_rng[b] if med_rng[b] else 0.0
        print(f"  {b:>5} {med_close[b]:>9.2f} {med_net[b]:>8.1f} "
              f"{med_rng[b]:>9.1f} | {net:>+8.1f} {rng:>7.1f} "
              f"{eff:>+5.2f} | {g:>+4} {a:>4}   "
              f"(net {netr:+.2f}x, range {rngr:.2f}x its median)")

    print("\n  MEDIAN LEVEL vs MEDIAN MOVEMENT -- the distinction that matters:")
    lo_m = min(med_close, key=med_close.get)
    hi_m = max(med_close, key=med_close.get)
    lo_n = min(med_net, key=med_net.get)
    hi_n = max(med_net, key=med_net.get)
    print(f"    quietest PRICE level : {lo_m} med {med_close[lo_m]:.2f}")
    print(f"    busiest PRICE level : {hi_m} med {med_close[hi_m]:.2f}")
    print(f"    quietest MOVEMENT    : {lo_n} med|net| {med_net[lo_n]:.1f}pt")
    print(f"    busiest MOVEMENT    : {hi_n} med|net| {med_net[hi_n]:.1f}pt")
    print(f"    price spread across the window : "
          f"{med_close[hi_m] - med_close[lo_m]:+.2f} pt")
    print(f"    movement spread across window  : "
          f"{med_net[hi_n] / med_net[lo_n]:.2f}x")
    print("    -> price level barely moves; MOVEMENT varies 2-3x. That is")
    print("       why the scale must be calibrated on movement, not price.")

    # ---- intra-block trajectory ----------------------------------------
    print("\n" + "=" * 96)
    print("  INTRA-BLOCK 5-MIN SUB-SCORES  (the fluctuating score)")
    print("=" * 96)
    print(f"  {'blk':>5} {'DIR':>4} {'ACT':>4}  sub-scores        "
          f"{'start':>6} {'end':>5} {'mean':>6}  shape")
    for b in blocks:
        subs = [lbl(W_START_MIN + 30 * blocks.index(b) + 5 * k)
                for k in range(6)]
        subs = [s for s in subs if s in sub and FOCUS_DAY in sub[s]]
        if len(subs) < 4:
            continue
        gs = [grade_signed(sub[s][FOCUS_DAY]["net"], sub_med[s]) for s in subs]
        g = grade_signed(blk[b][FOCUS_DAY]["net"], med_net[b])
        a = grade_activity(blk[b][FOCUS_DAY]["range"], med_rng[b])
        cells = " ".join(f"{x:+d}" for x in gs)
        pos = sum(1 for x in gs if x > 0)
        neg = sum(1 for x in gs if x < 0)
        zer = sum(1 for x in gs if x == 0)
        if gs[0] > 0 >= gs[-1] and gs[0] != gs[-1]:
            shape = "UP-THEN-DOWN"
        elif gs[0] < 0 <= gs[-1] and gs[0] != gs[-1]:
            shape = "DOWN-THEN-UP"
        elif g == 0 and (pos or neg):
            shape = "NET-CANCELS"
        else:
            shape = "STEADY"
        print(f"  {b:>5} {g:>+4} {a:>4}  {cells:<18} "
              f"{gs[0]:>+6} {gs[-1]:>+5} "
              f"{st.mean(gs):>+6.2f}  {shape}"
              f"  [{pos}+/{neg}-/{zer}0]")

    # ---- transitions ----------------------------------------------------
    print("\n" + "=" * 96)
    print("  BLOCK-TO-BLOCK TRANSITION  (the relationship measure)")
    print("=" * 96)
    print(f"  {'from':>6} {'dir':>4} {'act':>4}   {'to':>6} {'dir':>4} "
          f"{'act':>4}   {'delta':>6}  transition")
    counts: dict[str, int] = {}
    for i in range(len(seq) - 1):
        (ba, ga, aa), (bb, gb, ab) = seq[i], seq[i + 1]
        t = transition(ga, gb)
        counts[t] = counts.get(t, 0) + 1
        print(f"  {ba:>6} {ga:>+4} {aa:>4}   {bb:>6} {gb:>+4} {ab:>4}   "
              f"{gb - ga:>+6}  {t}")
    print(f"\n  category counts over {len(seq) - 1} transitions: "
          + "  ".join(f"{k} {v}" for k, v in sorted(counts.items())))

    # ---- the volatile -> slow question ----------------------------------
    print("\n" + "=" * 96)
    print("  VOLATILE -> SLOW: does the calibration detect the change?")
    print("=" * 96)
    first = [s for s in seq[:6]]
    last = [s for s in seq[6:]]
    def summ(tag, group):
        nets = [blk[b][FOCUS_DAY]["net"] for b, _, _ in group]
        rngs = [blk[b][FOCUS_DAY]["range"] for b, _, _ in group]
        acts = [x[2] for x in group]
        print(f"    {tag}: mean net {st.mean(nets):>+7.1f}pt  "
              f"mean range {st.mean(rngs):>6.1f}pt  "
              f"mean activity grade {st.mean(acts):.2f}/3  "
              f"({[x[2] for x in group]})")
    print(f"    {lbl(W_START_MIN)}-{lbl(W_START_MIN + 30 * 5)} (first half):")
    summ("      ", first)
    print(f"    {lbl(W_START_MIN + 30 * 6)}-{lbl(W_END_MIN)} (second half):")
    summ("      ", last)
    print(f"\n    activity grade range: {min(x[2] for x in seq)}.."
          f"{max(x[2] for x in seq)}  "
          f"-> {'DETECTED' if max(x[2] for x in seq) - min(x[2] for x in seq) >= 1 else 'FLAT'}"
          f" a character change in activity")
    print("    direction grade range: "
          f"{min(x[1] for x in seq):+d}..{max(x[1] for x in seq):+d}  "
          f"-> {'DETECTED' if max(x[1] for x in seq) - min(x[1] for x in seq) >= 2 else 'WEAK'}"
          f" a character change in direction")

    # ---- activity vs direction disagreement -----------------------------
    print("\n  WHERE THE TWO AXES DISAGREE (activity high, direction ~0):")
    for b, g, a in seq:
        if a >= 2 and abs(g) <= 1:
            day = blk[b][FOCUS_DAY]
            print(f"    {b}: ACT {a}/3 but DIR {g:+d}  "
                  f"range {day['range']:.1f}pt vs net {day['net']:+.1f}pt "
                  f"-> big fight, no direction")
    print("    (a net-only grade reads these as 0 = 'nothing happened'. "
          "They are the opposite.)")
    conn.close()


if __name__ == "__main__":
    main()