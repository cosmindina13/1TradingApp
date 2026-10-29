"""phase_vs_30min.py — score a Pre-London PHASE group against the 30-min map.

Answers: for every session in a phase group, what did the 30-minute tool
measure, and is that day ordinary or an outlier against the 17-session baseline?

Sources (read-only):
  07-09am_open/findings/07-09am_tools_study.json   -> per-session phase labels
  30min_map_prototype/findings/30min_map.json       -> per-session 30-min blocks
  30min_map_prototype/findings/section_baseline.json-> population medians
  replaydata.duckdb                                 -> path (recomputed)

Run:
    python phase_vs_30min.py --phase COORDINATED_SELL
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timedelta

import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))            # .../2026-10-01/scripts
SESSION_DIR = os.path.dirname(HERE)                          # .../2026-10-01
SECTION = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))   # 07_09am_open
MAP = os.path.abspath(os.path.join(SECTION, "..", "30min_map_prototype"))
DB = r"E:/1TradingApp/TradingTools/data/replaydata.duckdb"

PHASES = json.load(open(os.path.join(SECTION, "findings", "07-09am_tools_study.json"),
                        encoding="utf-8"))["tools"]["pre_london"]["per_session"]
MAPJ = json.load(open(os.path.join(MAP, "findings", "30min_map.json"),
                      encoding="utf-8"))["sessions"]
BASE = json.load(open(os.path.join(MAP, "findings", "section_baseline.json"),
                      encoding="utf-8"))["blocks"]

BLOCKS = ["06:30", "07:00", "07:30", "08:00", "08:30"]
# section_baseline starts at 07:00 - 06:30 has no population ruler
HAS_BASE = [b for b in BLOCKS if b in BASE]


def win(con, date, blk):
    h, mi = map(int, blk.split(":"))
    s = datetime(2000, 1, 1, h, mi)
    e = s + timedelta(minutes=30)
    return con.execute(f"""
        SELECT strftime(bucket,'%H:%M') hm, close FROM bars_1min
        WHERE instrument='NQ' AND bucket::DATE=DATE '{date}'
          AND bucket::TIME >= TIME '{s:%H:%M}:00' AND bucket::TIME < TIME '{e:%H:%M}:00'
        ORDER BY bucket""").fetchall()


def path_of(rows):
    return sum(abs(rows[i][1] - rows[i - 1][1]) for i in range(1, len(rows))) if len(rows) > 1 else 0.0


def sub_scores(rows):
    out = []
    for i in range(3):
        ch = rows[i * 10:(i + 1) * 10]
        out.append(ch[-1][1] - ch[0][1] if len(ch) >= 2 else None)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="COORDINATED_SELL")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    days = sorted([d for d, v in PHASES.items() if v.get("phase") == a.phase])
    L = []
    L.append(f"# {a.phase} vs the 30-minute map\n")
    L.append(f"**Sessions: {len(days)}** of17 · **Times UTC literal** · **Prices points**\n")
    L.append("\n> Group taken from `event_french_market_v4.py` per-session labels. "
             "30-min values from `30min_map.json`; population medians from "
             "`section_baseline.json`. Path recomputed from `replaydata.duckdb`.\n")

    L.append("\n## The sessions\n")
    L.append("| date | peak | buildup t | phase | conf | resist | sell bar |")
    L.append("|---|---|---:|---|---|---:|---|")
    for d in days:
        v = PHASES[d]
        L.append(f"| {d} | {v.get('peak_utc') or '—'} | {v.get('buildup_ticks', 0):.0f} "
                 f"| `{v.get('phase')}` | {v.get('confidence')} "
                 f"| {'yes' if v.get('resistance_detected') else 'no'} "
                 f"| {v.get('sell_bar_utc') or '—'} |")

    con = duckdb.connect(DB, read_only=True)

    # ---- Table 1: direction and activity per block
    L.append("\n## 1. Direction and activity, per block\n")
    L.append("| date | block | dir | net pts | range pts | efficiency | volume |")
    L.append("|---|---|---|---:|---:|---:|---:|")
    for d in days:
        for blk in BLOCKS:
            v = MAPJ.get(d, {}).get(blk)
            if not v:
                continue
            L.append(f"| {d} | {blk} | {v['direction']} | {v['net_points']:+.1f} "
                     f"| {v['range_points']:.1f} | {v['efficiency']:.2f} | {v['volume_total']:,.0f} |")

    # ---- Table 2: against the population
    L.append("\n## 2. Against the 17-session baseline — is the day ordinary?\n")
    L.append("Outlier rungs: **1.5×** elevated · **2.0×** outlier.\n")
    L.append("| date | block | dir | net | pop med net | range | pop med range | rng × | path | pop med path | path × | verdict |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    tallies = {"ordinary": 0, "elevated 1.5x+": 0, "OUTLIER 2.0x+": 0, "no baseline": 0}
    for d in days:
        for blk in BLOCKS:
            v = MAPJ.get(d, {}).get(blk)
            if not v:
                continue
            if blk not in BASE:
                tallies["no baseline"] += 1
                L.append(f"| {d} | {blk} | {v['direction']} | {v['net_points']:+.1f} "
                         f"| — | {v['range_points']:.1f} | — | — | — | — | — | *no baseline (pre-section)* |")
                continue
            raw = BASE[blk]["raw"]
            pr, pp, pn = raw["range"]["median"], raw["path"]["median"], raw["net"]["median"]
            p = path_of(win(con, d, blk))
            rx, px = v["range_points"] / pr, p / pp
            mx = max(rx, px)
            verdict = ("OUTLIER 2.0x+" if mx >= 2.0 else
                       "elevated 1.5x+" if mx >= 1.5 else "ordinary")
            tallies[verdict] = tallies.get(verdict, 0) + 1
            L.append(f"| {d} | {blk} | {v['direction']} | {v['net_points']:+.1f} | {pn:+.1f} "
                     f"| {v['range_points']:.1f} | {pr:.1f} | **{rx:.2f}** | {p:.1f} "
                     f"| {pp:.1f} | **{px:.2f}** | {verdict} |")

    # ---- Table 3: internal shape
    L.append("\n## 3. Internal shape — 10-minute sub-scores\n")
    L.append("| date | block | sub1 | sub2 | sub3 | block net | shape | pop flip |")
    L.append("|---|---|---:|---:|---:|---:|---|---:|")
    flips = 0
    tot = 0
    for d in days:
        for blk in BLOCKS:
            rows = win(con, d, blk)
            if len(rows) < 20:
                continue
            s = sub_scores(rows)
            net = rows[-1][1] - rows[0][1]
            tot += 1
            if (s[0] > 0) != (s[2] > 0):
                shape = "FLIP up→dn" if s[0] > 0 else "FLIP dn→up"
                flips += 1
            else:
                shape = "up" if net > 0 else "down"
            pf = f"{BASE[blk]['shape']['sign_flip_rate_pct']:.0f}%" if blk in BASE else "—"
            L.append(f"| {d} | {blk} | {s[0]:+.1f} | {s[1]:+.1f} | {s[2]:+.1f} | {net:+.1f} "
                     f"| {shape} | {pf} |")

    L.append(f"\n**Internal sign flip: {flips}/{tot} blocks** in this phase, against a "
             f"population that flips in 41–76% depending on block.\n")

    # ---- group summary
    L.append("\n## 4. What the group has in common\n")
    dirs_up = sum(1 for d in days for blk in HAS_BASE
                  if MAPJ[d][blk]["direction"] == "UP")
    n = len(days) * len(HAS_BASE)
    eff = [MAPJ[d][blk]["efficiency"] for d in days for blk in HAS_BASE]
    rng = [MAPJ[d][blk]["range_points"] for d in days for blk in HAS_BASE]
    L.append(f"| | |")
    L.append("|---|---|")
    L.append(f"| sessions | **{len(days)}/17** |")
    L.append(f"| 30-min blocks UP | {dirs_up}/{n} ({100*dirs_up/n:.0f}%) |")
    L.append(f"| median efficiency | **{sorted(eff)[len(eff)//2]:.2f}** (ordinary ≈ 0.3) |")
    L.append(f"| median range | **{sorted(rng)[len(rng)//2]:.1f} pt** |")
    L.append(f"| outliers (2.0×) | **{tallies['OUTLIER 2.0x+']}/{n}** blocks |")
    L.append(f"| elevated (1.5×) | {tallies['elevated 1.5x+']}/{n} blocks |")
    L.append(f"| ordinary | {tallies['ordinary']}/{n} blocks |")

    peaks = [PHASES[d].get("peak_utc") for d in days if PHASES[d].get("peak_utc")]
    pmin = sorted(int(p[:2]) * 60 + int(p[3:]) for p in peaks)
    L.append(f"\n**Peak times:** {', '.join(peaks)}")
    L.append(f"median **{pmin[len(pmin)//2]//60:02d}:{pmin[len(pmin)//2]%60:02d} UTC** · "
             f"range {pmin[0]//60:02d}:{pmin[0]%60:02d} → {pmin[-1]//60:02d}:{pmin[-1]%60:02d}\n")

    L.append("\n---\n")
    L.append(f"*Generated by `scripts/phase_vs_30min.py --phase {a.phase}`. "
             "Re-run rather than hand-edit.*")

    con.close()
    out = a.out or os.path.join(HERE, f"phase_{a.phase.lower()}_vs_30min.md")
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print(f"wrote {out}")
    print(f"  sessions: {len(days)}  blocks/block-day: {n}")
    print(f"  outliers 2.0x+: {tallies['OUTLIER 2.0x+']}  elevated: {tallies['elevated 1.5x+']}  ordinary: {tallies['ordinary']}")
    print(f"  internal sign flips: {flips}/{tot}")


if __name__ == "__main__":
    main()