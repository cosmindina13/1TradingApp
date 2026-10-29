"""PRELIMINARY PROBE #2 -- can a grade scale be built, and does it move?

Answers three questions on 17 sessions + one detailed session (2026-09-15):

  Q1  Does a FIXED-POINTS grade starve some blocks and saturate others,
      and does each block's OWN median fix that?
  Q2  Does the score actually FLUCTUATE inside a 30-min block, or is a
      block's net a single number that hides the path?
  Q3  Does the user's worked example (9:30-10am: starts +, ends -, net ~0)
      hold on a day that actually exists?

Scored on SEP 15 because SEP 10 is absent from the dataset -- there is a
two-week gap in bars_1min between 2026-09-02 and 2026-09-15.
"""
from __future__ import annotations

import statistics as st

import duckdb

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
FOCUS_DAY = "2026-09-15"
START_MIN, END_MIN = 6 * 60, 13 * 60 + 30

#: grade rungs as multiples of a block's OWN median |net|. 0.33 chosen so
#: that |net| under a third of typical reads FLAT rather than LOW -- a
#: block that ends where it started is not "a small up", it is "no net".
#: TOP rung 1.5x, not 2.0x: probe #2 measured that 2.0x is UNREACHABLE --
#: 15/15 blocks never reached +/-3 at all, so the scale had no top.
RUNGS = ((0.33, 1), (1.0, 2), (1.5, 3))


def lbl(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def grade(net: float, med_abs: float) -> int:
    """Signed -3..+3 from net relative to the block's own typical swing."""
    if med_abs <= 0:
        return 0
    r = net / med_abs
    mag = 0
    for cut, g in RUNGS:
        if abs(r) >= cut:
            mag = g
    if mag == 0:
        return 0
    return mag if r > 0 else -mag


def load_grid(conn):
    rows = conn.execute(
        "select session_date, window_start_utc, net_points, range_points, "
        "       path_points, efficiency "
        "from market_features_30m where instrument='NQ' "
        "order by session_date, window_start_utc").fetchall()
    days = sorted({str(r[0]) for r in rows})
    blocks = [lbl(START_MIN + 30 * i)
              for i in range((END_MIN - START_MIN) // 30)]
    grid = {d: {} for d in days}
    for d, ws, net, rng, path, eff in rows:
        grid[str(d)][lbl(ws.hour * 60 + ws.minute)] = {
            "net": net, "range": rng, "path": path, "eff": eff}
    return days, blocks, grid


def main() -> None:
    conn = duckdb.connect(DB, read_only=True)
    days, blocks, grid = load_grid(conn)
    med_abs = {b: st.median([abs(grid[d][b]["net"]) for d in days])
               for b in blocks}

    # ---- Q1: which scale actually spreads grades across the blocks? ----
    print("=" * 78)
    print("Q1.  GRADE SPREAD -- does a fixed cut starve/saturate blocks?")
    print("=" * 78)

    def population(get_ratio, cut):
        """count of (block,day) observations at/above `cut` on the ratio."""
        return sum(1 for b in blocks for d in days
                   if abs(get_ratio(b, d)) >= cut)

    fixed = population(lambda b, d: grid[d][b]["net"], 25.0)
    rel = population(lambda b, d: grid[d][b]["net"] / med_abs[b], 1.0)
    print(f"  observations total           = {len(blocks) * len(days)}")
    print(f"  GLOBAL  |net| >= 25pt        = {fixed:>3}  "
          f"({100 * fixed / (len(blocks) * len(days)):.0f}%)")
    print(f"  PERBLK  |net| >= own median  = {rel:>3}  "
          f"({100 * rel / (len(blocks) * len(days)):.0f}%)")
    print()
    print("  per-block grade histogram (17 days each), PERBLK scheme:")
    print(f"  {'block':>6} {'med|net|':>9} " + " ".join(
        f"{f'{g:+}d':>4}" for g in (-3, -2, -1, 0, 1, 2, 3)))
    starve = []
    for b in blocks:
        h = {g: 0 for g in range(-3, 4)}
        for d in days:
            h[grade(grid[d][b]["net"], med_abs[b])] += 1
        row = " ".join(f"{h[g]:>4}" for g in (-3, -2, -1, 0, 1, 2, 3))
        extremes = h[3] + h[-3]
        if extremes == 0:
            starve.append(b)
        print(f"  {b:>6} {med_abs[b]:>9.1f} {row}")
    print(f"\n  blocks NEVER reaching +/-3 under PERBLK: "
          f"{len(starve)}/15 {starve}")

    print()
    print("  same histogram under a FIXED 25pt cut (shared by all blocks):")
    sat = []
    for b in blocks:
        h = {g: 0 for g in range(-3, 4)}
        for d in days:
            n = grid[d][b]["net"]
            r = n / 25.0
            m = 3 if abs(r) >= 1.5 else 2 if abs(r) >= 1.0 else \
                1 if abs(r) >= 0.33 else 0
            h[m if r > 0 else -m if m else 0] += 1
        row = " ".join(f"{h[g]:>4}" for g in (-3, -2, -1, 0, 1, 2, 3))
        if h[3] + h[-3] >= 14:
            sat.append(b)
        print(f"  {b:>6} {'-':>9} {row}")
    print(f"\n  blocks PINNED at +/-3 on >=14/17 days under FIXED: "
          f"{len(sat)}/15 {sat}")

    # ---- the REAL question: does a fixed cut mean the same to all? -----
    # If 25pt is "high" for 06:00 but only "medium" for 09:00, the scale
    # is not shared and per-block calibration is required. Measure the
    # spread of each block's own fixed-cut frequency.
    print()
    print("  IS A FIXED CUT COMPARABLE ACROSS BLOCKS?")
    print("  (share of each block's 17 days that clear the same 25pt cut)")
    print(f"  {'block':>6} {'med|net|':>9} {'%days >=25pt':>13} "
          f"{'own grade of that cut':>22}")
    rates = {}
    for b in blocks:
        r = sum(1 for d in days if abs(grid[d][b]["net"]) >= 25.0) / len(days)
        rates[b] = r
        og = grade(25.0, med_abs[b])
        print(f"  {b:>6} {med_abs[b]:>9.1f} {100 * r:>12.0f}% "
              f"{('+' if og > 0 else '') + str(og):>22}")
    lo_b = min(rates, key=rates.get)
    hi_b = max(rates, key=rates.get)
    print(f"\n  least generous block : {lo_b} clears 25pt on "
          f"{100 * rates[lo_b]:.0f}% of days")
    print(f"  most generous block  : {hi_b} clears 25pt on "
          f"{100 * rates[hi_b]:.0f}% of days")
    print(f"  spread = {rates[hi_b] / (rates[lo_b] or 1e-9):.1f}x "
          f"-> a FIXED cut does NOT mean the same thing to every block."
          if rates[hi_b] / rates[lo_b] > 2 else
          f"  spread = {rates[hi_b] / (rates[lo_b] or 1e-9):.1f}x "
          f"-> roughly comparable.")

    # ---- Q2/Q3: does the score move INSIDE a block? --------------------
    print()
    print("=" * 78)
    print(f"Q2/Q3.  INTRA-BLOCK PATH on {FOCUS_DAY}")
    print("=" * 78)
    bars = conn.execute(
        "select bucket, open, high, low, close from bars_1min "
        "where instrument='NQ' and bucket::date = date '" + FOCUS_DAY + "' "
        "order by bucket").fetchall()
    by_min = {str(b)[11:16]: (b, o, h, l, c) for b, o, h, l, c in bars}
    print(f"  1-min bars available: {len(bars)}")

    print()
    print(f"  {'block':>6} {'grade':>6} {'net':>7} {'range':>7} "
          f"{'path':>7} {'eff':>5}  trajectory (cumulative net vs block open)")
    seq = []
    for b in blocks:
        mins = [f"{(START_MIN + 30 * blocks.index(b) + k) // 60:02d}:"
                f"{(START_MIN + 30 * blocks.index(b) + k) % 60:02d}"
                for k in range(30)]
        mins = [m for m in mins if m in by_min]
        if len(mins) < 20:
            continue
        base = by_min[mins[0]][1]
        g = grade(grid[FOCUS_DAY][b]["net"], med_abs[b])
        seq.append(g)
        cells, peak_i = [], 0.0
        for m in mins:
            c = by_min[m][4] - base
            peak_i = max(peak_i, c)
            cells.append(f"{c:+.0f}")
        cell = ("".join(cells))[:30]
        print(f"  {b:>6} {g:>+6} {grid[FOCUS_DAY][b]['net']:>7.1f} "
              f"{grid[FOCUS_DAY][b]['range']:>7.1f} "
              f"{grid[FOCUS_DAY][b]['path']:>7.1f} "
              f"{grid[FOCUS_DAY][b]['eff']:>5.2f}  {cell}")

    print()
    print("  consecutive-block DELTA (the relationship measure):")
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        d = b - a
        # PROBE BUG FIXED: the first version compared SIGNED values, so a
        # -1 -> +2 flip printed as DECEL. Magnitude decides within a sign,
        # and a sign change is its own category entirely.
        if a == 0 and b == 0:
            word = "flat"
        elif a == 0:
            word = "BUILD"
        elif b == 0:
            word = "DIE"
        elif (a > 0) != (b > 0):
            word = "REVERSAL"
        elif abs(b) < abs(a):
            word = "DECEL"
        else:
            word = "ACCEL"
        print(f"    {blocks[i]} {a:+d} -> {blocks[i + 1]} "
              f"{b:+d}   delta {d:+d}  {word}")

    # the user's worked example, on a day that exists
    print()
    print("  USER'S EXAMPLE, retested on 09:30-10:00 of the focus day:")
    mins = [f"{(9 * 60 + 30 + k) // 60:02d}:{(9 * 60 + 30 + k) % 60:02d}"
            for k in range(30)]
    mins = [m for m in mins if m in by_min]
    base = by_min[mins[0]][1]
    up = max(by_min[m][4] - base for m in mins)
    dn = min(by_min[m][4] - base for m in mins)
    net = by_min[mins[-1]][4] - base
    hi = max(by_min[m][2] for m in mins) - base
    lo = min(by_min[m][3] for m in mins) - base
    print(f"    open {base:.2f}  close {by_min[mins[-1]][4]:.2f}")
    print(f"    net {net:+.2f}pt   max excursion UP {up:+.2f}   "
          f"DOWN {dn:+.2f}")
    print(f"    high {hi:+.2f}   low {lo:+.2f}")
    print(f"    path {hi - lo:.2f}pt consumed by a {abs(net):.2f}pt net "
          f"-> efficiency {abs(net) / (hi - lo):.2f}")
    print(f"    VERDICT: the 'starts +3, ends -3, nets ~0' shape holds if "
          f"excursions >> net.")
    conn.close()


if __name__ == "__main__":
    main()