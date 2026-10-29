"""PRELIMINARY PROBE -- per-block calibration vs global points calibration.

Scratch analysis. Not an artifact, not a report. Answers ONE question:

    should "high" and "low" be a fixed POINTS number shared by every block,
    or each block's OWN median swing across days?

A per-block median needs more than one day by definition, so this runs on
the full 17-session grid. The per-day trajectory question (does the score
move INSIDE a block) is a separate, finer-grained probe.

All arithmetic is scripted; nothing here is inferred.
"""
from __future__ import annotations

import statistics as st

import duckdb

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
START_MIN, END_MIN = 6 * 60, 13 * 60 + 30


def lbl(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def main() -> None:
    conn = duckdb.connect(DB, read_only=True)
    rows = conn.execute(
        "select session_date, window_start_utc, net_points, range_points "
        "from market_features_30m where instrument='NQ' "
        "order by session_date, window_start_utc").fetchall()

    days = sorted({str(r[0]) for r in rows})
    blocks = [lbl(START_MIN + 30 * i)
              for i in range((END_MIN - START_MIN) // 30)]
    grid: dict[str, dict[str, float]] = {d: {} for d in days}
    for d, ws, net, rng in rows:
        grid[str(d)][lbl(ws.hour * 60 + ws.minute)] = {"net": net, "range": rng}

    nets = {b: [grid[d][b]["net"] for d in days] for b in blocks}
    rngs = {b: [grid[d][b]["range"] for d in days] for b in blocks}

    # ---- 1. does typical swing size actually DIFFER between blocks? -----
    print("=" * 78)
    print("1. PER-BLOCK TYPICAL SWING (across 17 sessions)")
    print("=" * 78)
    print(f"{'block':>6} {'med|net|':>9} {'mednet':>8} {'medRANGE':>9} "
          f"{'IQRange':>8} {'ratio':>6}")
    med_abs = {}
    for b in blocks:
        a = sorted(abs(x) for x in nets[b])
        med_abs[b] = st.median(a)
        iqr = a[int(0.75 * len(a))] - a[int(0.25 * len(a))]
        lo, hi = st.median(a), st.median(rngs[b])
        print(f"{b:>6} {st.median(a):>9.1f} {st.median(nets[b]):>8.1f} "
              f"{hi:>9.1f} {iqr:>8.1f} {hi / (lo or 1):>6.1f}")
    lo_b = min(med_abs, key=med_abs.get)
    hi_b = max(med_abs, key=med_abs.get)
    print(f"\n  calmest typical block : {lo_b} med|net|={med_abs[lo_b]:.1f}")
    print(f"  liveliest typical block: {hi_b} med|net|={med_abs[hi_b]:.1f}")
    print(f"  ratio liveliest/calmest = {med_abs[hi_b] / med_abs[lo_b]:.2f}x")
    print("  -> if this ratio is near 1, a shared POINTS scale is fair and")
    print("     per-block calibration buys nothing but noise.")

    # ---- 2. SATURATION: how many blocks hit the top rung under each? -----
    print()
    print("=" * 78)
    print("2. SATURATION -- grade counts per block under BOTH scales")
    print("=" * 78)
    print("  GLOBAL = fixed points, shared by every block.")
    print("  PERBLK = each block's own median |net| across the 17 sessions,")
    print("           so 'high' means 'high FOR THIS BLOCK'.")
    print()
    for label, cut in (("GLOBAL 25pt", 25.0), ("GLOBAL 40pt", 40.0)):
        sat = sum(1 for b in blocks
                  if sum(1 for i in range(len(days))
                         if abs(nets[b][i]) >= cut) >= 14)
        print(f"  {label}: blocks at/above cut on >=14/17 days = {sat}/15")
    for mult in (1.0, 1.5, 2.0):
        hit = [b for b in blocks
               if sum(1 for i, d in enumerate(days)
                      if abs(nets[b][i]) >= mult * med_abs[b]) >= 14]
        print(f"  PERBLK x{mult}: blocks at/above own median on >=14/17 days "
              f"= {len(hit)}/15  {hit}")

    # ---- 3. does per-block grading change the ORDER of the blocks? ------
    print()
    print("=" * 78)
    print("3. RANK STABILITY -- does calibrating per block reshuffle ranks?")
    print("=" * 78)
    raw_rank = sorted(blocks, key=lambda b: -med_abs[b])
    rel_rank = sorted(blocks, key=lambda b: -st.median(
        [abs(nets[b][i]) / med_abs[b] for i in range(len(days))]))
    print(f"  {'raw (points) rank':<22} {'per-block (relative) rank'}")
    for i, (a, b) in enumerate(zip(raw_rank, rel_rank), 1):
        shift = raw_rank.index(b) + 1 - i
        mark = f"  <-- moves {abs(shift)}" if shift else ""
        print(f"  {i:>2}. {a:<19} {b}{mark}")

    # ---- 4. SIGN: is per-block net medians biased anywhere? --------------
    print()
    print("=" * 78)
    print("4. DIRECTION per block (median net, 17 sessions)")
    print("=" * 78)
    for b in blocks:
        mn = st.median(nets[b])
        ups = sum(1 for x in nets[b] if x > 0)
        bar = "#" * round(abs(mn))
        print(f"  {b}  mednet {mn:>7.1f}  up {ups:>2}/17  {bar}")
    print()
    conn.close()


if __name__ == "__main__":
    main()