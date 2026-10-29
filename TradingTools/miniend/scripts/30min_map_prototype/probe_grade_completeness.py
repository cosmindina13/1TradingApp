"""probe_grade_completeness.py -- answers four questions about the grader.

  Q1  Is DIR 0 the modal grade for every block? (the user noticed a 0 column)
  Q2  What are the true bounds of the DIR mean? Is anything ever outside?
  Q3  In POINTS, what does small/medium/high actually mean per block?
  Q4  Is the rung set complete -- does every grade ever occur, anywhere?

Everything here is measured from findings/grade_scale.json. No prose claims.
"""
from __future__ import annotations

import json
import statistics as st
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
G = json.loads((HERE / "findings" / "grade_scale.json").read_text("utf-8"))
blocks, S = G["blocks"], G["sessions"]
days = sorted(S)
RUNGS = [tuple(x) for x in G["config"]["dir_rungs"]]
ACT = [tuple(x) for x in G["config"]["act_rungs"]]


def bucket(r: float, ladder) -> int:
    m = 0
    for cut, g in ladder:
        if abs(r) >= cut:
            m = g
    return m


print("=" * 92)
print("Q1.  IS DIR 0 THE MODAL GRADE? -- per block, with the whole tally")
print("=" * 92)
print(f"{'block':>6} {'mode':>6} {'mode_n':>7} {'zero_n':>7} "
      f"{'zero%':>6}   full tally -3..+3")
zero_is_mode = 0
for b in blocks:
    dirs = [S[d]["blocks"][b]["dir"] for d in days]
    c = Counter(dirs)
    mode, mode_n = c.most_common(1)[0]
    zn = c.get(0, 0)
    if mode == 0:
        zero_is_mode += 1
    tally = " ".join(f"{c.get(k, 0):>2}" for k in range(-3, 4))
    flag = "  <-- 0 is mode" if mode == 0 else ""
    print(f"{b:>6} {mode:>+6} {mode_n:>3}/{len(days)}  {zn:>3}/{len(days)} "
          f"{100 * zn / len(days):>5.0f}%   {tally}{flag}")
print(f"\n  blocks where 0 is the single most common grade: "
      f"{zero_is_mode}/12")
allv = [S[d]["blocks"][b]["dir"] for d in days for b in blocks]
print(f"  across ALL 204 block-days, grade 0 occurs "
      f"{allv.count(0)}/{len(allv)} = {100 * allv.count(0) / len(allv):.1f}%")
print(f"  expected if grades were uniform over 7 values: 14.3%")

print()
print("=" * 92)
print("Q2.  TRUE BOUNDS OF EACH AXIS -- is anything ever outside?")
print("=" * 92)
for axis, lo, hi in (("dir", -3, 3), ("act", 0, 3), ("pos", -3, 3)):
    vals = [S[d]["blocks"][b][axis] for d in days for b in blocks]
    means = [st.mean([S[d]["blocks"][b][axis] for b in blocks])
             for d in days]
    print(f"  {axis.upper():>4}: values {min(vals):+d}..{max(vals):+d} "
          f"(declared {lo:+d}..{hi:+d})  "
          f"per-day means {min(means):+.3f}..{max(means):+.3f}  "
          f"{'IN BOUNDS' if lo <= min(vals) and max(vals) <= hi else 'OUT OF BOUNDS'}")
print()
print("  the DIR MEAN is a mean of -3..+3 grades, so its own bound is")
print("  also -3..+3 -- NOT -1..+1. the +-1 figure the user saw is just the")
print("  typical magnitude; nothing clamps it and nothing should.")

print()
print("=" * 92)
print("Q3.  SMALL / MEDIUM / HIGH IN POINTS -- the rungs per block")
print("=" * 92)
print("  DIR is relative, so 'high' is a DIFFERENT number of points in every")
print("  block. this is the table that makes the grader readable in points.")
print()
print(f"{'block':>6} {'med':>7} | {'FLAT':>13} {'LOW':>13} {'MED':>13} "
      f"{'HIGH':>13}")
print(f"{'':>6} {'':>7} | {'0':>13} {'+-1':>13} {'+-2':>13} {'+-3':>13}")
print("  " + "-" * 86)
for b in blocks:
    med = st.median([abs(S[d]["blocks"][b]["net"]) for d in days])
    cells = []
    prev = 0.0
    for cut, g in RUNGS:
        cells.append(f"{prev:.1f}-{cut * med:.1f}pt")
        prev = cut * med
    cells.append(f">{prev * 1:.0f}pt")
    print(f"{b:>6} {med:>7.1f} | " + " ".join(f"{c:>13}" for c in cells))
print()
print("  ACT rungs, in points of RANGE:")
print(f"{'block':>6} {'medR':>7} | {'0':>13} {'1':>13} {'2':>13} {'3':>13}")
for b in blocks:
    mr = st.median([S[d]["blocks"][b]["range"] for d in days])
    cells, prev = [], 0.0
    for cut, g in ACT:
        cells.append(f"{prev:.1f}-{cut * mr:.1f}pt")
        prev = cut * mr
    cells.append(f">{prev:.0f}pt")
    print(f"{b:>6} {mr:>7.1f} | " + " ".join(f"{c:>13}" for c in cells))

print()
print("=" * 92)
print("Q4.  COMPLETENESS -- does every grade ever occur, and where?")
print("=" * 92)
for axis in ("dir", "act", "pos"):
    c = Counter(S[d]["blocks"][b][axis] for d in days for b in blocks)
    missing = [k for k in range(-3, 4) if k not in c]
    if axis == "act":
        c = Counter(S[d]["blocks"][b][axis] for d in days for b in blocks)
        missing = [k for k in range(0, 4) if k not in c]
    print(f"  {axis.upper():>4}: " +
          "  ".join(f"{k:+d}={c.get(k, 0)}" for k in sorted(c)) +
          f"   missing rungs: {missing if missing else 'NONE'}")
print()
print("  block-days whose ACT is 0 (reads as 'nothing happened'):")
z_act = [(d, b) for d in days for b in blocks if S[d]["blocks"][b]["act"] == 0]
print(f"    {len(z_act)}/204 = {100 * len(z_act) / 204:.1f}%")
big = [(d, b) for d, b in z_act
       if S[d]["blocks"][b]["range_ratio"] >= 1.3]
print(f"    of those, {len(big)} have range_ratio >= 1.3 (ACTIVE but graded 0)")
for d, b in big[:10]:
    r = S[d]["blocks"][b]
    print(f"      {d} {b}: range {r['range']:.1f}pt "
          f"({r['range_ratio']:.2f}x its median) ACT 0 DIR {r['dir']:+d} "
          f"path {r['path']:.0f}pt")