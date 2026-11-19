"""30min map PROTOTYPE — market-wide, not owned by any section.

WHAT THIS IS
------------
The user's idea 2: map every 30-minute block from 06:00 to 13:30, give each
one a direction and a strength, then ask whether one block predicts the
next. The hypothesis is that the market has a "tempo" that some blocks align
with more than others.

WHAT THIS IS NOT
----------------
Not a section study. It claims no section, feeds no section, and is
referenced by no section's report. It is a general prototype. **It does not
get linked to a section until a correlation here survives the null model** --
that rule is the reason the folder is named `_prototype`.

THE "ADJUSTED" BLOCK IS NOT A NEW FEATURE
-----------------------------------------
The user described taking e.g. 9:30 as an "adjusted" part of 10:00-11:30.
That is a ONE-BLOCK LAG of the same 30-minute grid, so no new feature table
is required -- it is a transition from block i to block i+1. This is a
read, not a build.

DIRECTION AND STRENGTH ARE DAY-RELATIVE, ON PURPOSE
----------------------------------------------------
Strength = |net| / (that session's own total 06:00-13:30 absolute net sum).
A fixed POINTS threshold would partition the sample into buzzy days and
dead days -- a quiet-day bias -- and would let one violent session define
what counts as a strong block everywhere else. The ladder is published at
several cut points rather than choosing one.

THE NULL IS BUILT IN, NOT ADDED LATER
--------------------------------------
15 blocks x 17 days is a 15x15 transition matrix from 17 observations per
cell. Searching that many cells guarantees a winner. So the null rotates
each day's block DIRECTION sequence by k positions, which preserves
within-day autocorrelation and the day's overall trend while destroying the
block-to-block alignment. A real lead/lag must beat that.

    python scan_30min_map.py
"""
from __future__ import annotations

import argparse
import json
import statistics
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

DB = "E:/1TradingApp/TradingTools/data/global_processed.duckdb"
HERE = Path(__file__).resolve().parent
OUT = HERE / "findings" / "30min_map.json"
SCHEMA = "miniend.30min_map/1.0"

#: 06:00 -> 13:30, the extent of market_features_30m as built. The user's
#: brief said "to 2:30pm"; 13:30-14:30 is NOT in the table and this prototype
#: does not extend the closed 09-10am artifact to reach it.
GRID_START_MIN = 6 * 60
GRID_END_MIN = 13 * 60 + 30

#: strength cut points, published as a ladder. 0.10/0.20/0.35 are NOT
#: calibrated values -- they are rungs to show whether the answer moves.
STRENGTH_LADDER = (0.0, 0.10, 0.20, 0.35)

N_TRIALS = 5000


def block_label(start_min: int) -> str:
    return f"{start_min // 60:02d}:{start_min % 60:02d}"


def load_grid(conn) -> tuple[list[str], dict[str, dict[str, Any]], dict]:
    rows = conn.execute(
        "select session_date, window_start_utc, net_points, range_points, "
        "       path_points, efficiency, volume_total, volume_average, "
        "       bar_count, expected_bars, missing_bars, coverage_status "
        "from market_features_30m where instrument = 'NQ' "
        "order by session_date, window_start_utc").fetchall()

    # session_date comes back as a datetime.date, which has no .isoformat()
    days = sorted({str(r[0]) for r in rows})
    grid: dict[str, dict[str, Any]] = {d: {} for d in days}
    for (d, ws, net, rng, path, eff, vol, vavg, bc, eb, mb, cs) in rows:
        m = ws.hour * 60 + ws.minute
        grid[str(d)][block_label(m)] = {
            "net_points": net, "range_points": rng, "path_points": path,
            "efficiency": eff, "volume_total": vol, "volume_average": vavg,
            "bar_count": bc, "expected_bars": eb, "missing_bars": mb,
            "coverage_status": cs,
        }

    blocks = [block_label(GRID_START_MIN + 30 * i)
              for i in range((GRID_END_MIN - GRID_START_MIN) // 30)]

    prov = {
        "source_table": "market_features_30m",
        "query": "all NQ rows ordered by session_date, window_start_utc",
        "grid": f"{block_label(GRID_START_MIN)}-{block_label(GRID_END_MIN)}",
        "blocks_per_day": len(blocks),
        "note": "13:30-14:30 is NOT in the feature table; this prototype does "
                "not extend it. Blocks are contiguous 30-min windows, half-open.",
    }
    return blocks, grid, prov


def derive(blocks: list[str], grid: dict, day: str) -> dict[str, Any] | None:
    """Direction and DAY-RELATIVE strength for one session.

    Strength is |net| over the sum of |net| across that same session, so a
    strong block means 'this block did most of this day's net work', which
    is comparable across a quiet day and a violent one.
    """
    g = grid.get(day, {})
    if any(b not in g for b in blocks):
        return None
    nets = [g[b]["net_points"] for b in blocks]
    denom = sum(abs(x) for x in nets) or 0.0
    if denom <= 0:
        return None
    out = {}
    for b, net in zip(blocks, nets):
        out[b] = {
            "direction": "UP" if net > 0 else "DOWN" if net < 0 else "FLAT",
            "net_points": net,
            "strength": round(abs(net) / denom, 4),
            "range_points": g[b]["range_points"],
            "efficiency": g[b]["efficiency"],
            "volume_total": g[b]["volume_total"],
            "coverage_status": g[b]["coverage_status"],
        }
    return out


def strength_class(strength: float, cut: float) -> str:
    if cut <= 0:
        return "ANY"
    if strength >= cut:
        return "STRONG"
    if strength >= cut / 2:
        return "MEDIUM"
    return "WEAK"


def transition_matrix(dirs: dict[str, list[int]], blocks: list[str], k: int
                      ) -> dict[str, Any]:
    """Agreement of block i and block i+k across sessions. 50% = no link."""
    pairs = [(i, i + k) for i in range(len(blocks) - k)]
    cells = []
    agree = tot = 0
    for i, j in pairs:
        u = n = 0
        for day, seq in dirs.items():
            a, b = seq[i], seq[j]
            if a == 0 or b == 0:
                continue
            n += 1
            u += 1 if a == b else 0
        if n:
            cells.append({"from": blocks[i], "to": blocks[j],
                          "same": u, "n": n,
                          "rate": round(100.0 * u / n, 1)})
            agree += u
            tot += n
    return {"lag": k, "cells": cells,
            "overall_agree": agree, "overall_n": tot,
            "overall_rate": round(100.0 * agree / tot, 1) if tot else None}


def shift_null(dirs: dict[str, list[int]], k: int, seed: int = 11
               ) -> dict[str, Any]:
    """Rotate each day's block sequence by r positions, r != 0.

    Preserves within-day autocorrelation and the day's net direction while
    destroying the block-to-block alignment. If real lead/lag exists it must
    beat this.
    """
    import random
    rng = random.Random(seed)
    nb = len(next(iter(dirs.values())))
    rates = []
    for _ in range(N_TRIALS):
        a = t = 0
        for seq in dirs.values():
            r = rng.randrange(1, nb)
            rot = seq[r:] + seq[:r]
            for i in range(nb - k):
                x, y = seq[i], rot[i]
                if x == 0 or y == 0:
                    continue
                t += 1
                a += 1 if x == y else 0
        if t:
            rates.append(100.0 * a / t)
    rates.sort()
    return {
        "trials": N_TRIALS,
        "median": round(rates[len(rates) // 2], 1),
        "p95": round(rates[int(0.95 * len(rates))], 1),
        "max": round(rates[-1], 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", default=str(OUT))
    a = ap.parse_args()

    conn = duckdb.connect(DB, read_only=True)
    blocks, grid, prov = load_grid(conn)
    days = sorted(grid)

    derived, skipped = {}, []
    for d in days:
        row = derive(blocks, grid, d)
        if row is None:
            skipped.append(d)
        else:
            derived[d] = row
    if skipped:
        print(f"!! {len(skipped)} session(s) skipped, recorded as missing: "
              f"{skipped}")

    dirs = {d: [1 if derived[d][b]["direction"] == "UP"
                else -1 if derived[d][b]["direction"] == "DOWN" else 0
                for b in blocks] for d in derived}

    transitions, nulls = {}, {}
    for k in (1, 2, 3):
        transitions[str(k)] = transition_matrix(dirs, blocks, k)
        nulls[str(k)] = shift_null(dirs, k)

    # strength-conditioned, at each ladder rung
    strength_rows = []
    for cut in STRENGTH_LADDER:
        u = t = 0
        for d, row in derived.items():
            seq = dirs[d]
            for i in range(len(blocks) - 1):
                if strength_class(row[blocks[i]]["strength"], cut) != "STRONG":
                    continue
                if seq[i] == 0 or seq[i + 1] == 0:
                    continue
                t += 1
                u += 1 if seq[i] == seq[i + 1] else 0
        strength_rows.append({
            "cut": cut,
            "label": strength_class(0.5, cut),
            "strong_blocks": t,
            "same_direction_next": u,
            "rate_pct": round(100.0 * u / t, 1) if t else None,
        })

    # per-block direction balance -- is any block directionally biased?
    balance = []
    for i, b in enumerate(blocks):
        ups = sum(1 for d in derived if dirs[d][i] == 1)
        dns = sum(1 for d in derived if dirs[d][i] == -1)
        fls = sum(1 for d in derived if dirs[d][i] == 0)
        balance.append({"block": b, "up": ups, "down": dns, "flat": fls,
                        "up_pct": round(100.0 * ups / len(derived), 1)})

    snap = {
        "schema": SCHEMA,
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PROTOTYPE -- not owned by any section, referenced by none",
        "link_rule": "no section may cite this until a correlation here "
                     "survives shift_null; linking before that would make a "
                     "coincidence permanent",
        "provenance": prov,
        "population": {
            "sessions": days, "n_sessions": len(days),
            "skipped_missing": skipped,
            "valid_denominator": len(derived),
        },
        "config": {
            "strength_ladder": list(STRENGTH_LADDER),
            "strength_basis": "|net| / sum(|net|) over that session's own "
                               "06:00-13:30 grid -- day-relative, not points",
            "null_trials": N_TRIALS,
        },
        "blocks": blocks,
        "sessions": derived,
        "block_balance": balance,
        "transitions": transitions,
        "shift_null": nulls,
        "strength_conditioned": strength_rows,
    }

    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, indent=2, default=str), encoding="utf-8")

    print(f"blocks={len(blocks)} sessions={len(derived)} "
          f"skipped={len(skipped)}")
    print(f"\n{'lag':>4} {'observed':>9} {'null med':>9} {'null p95':>9} {'verdict':>22}")
    for k in ("1", "2", "3"):
        tr, nl = transitions[k], nulls[k]
        obs = tr["overall_rate"]
        if obs is None:
            print(f"{k:>4} {'n/a':>9}")
            continue
        beats = obs > nl["p95"]
        print(f"{k:>4} {obs:>8.1f}% {nl['median']:>8.1f}% {nl['p95']:>8.1f}% "
              f"{'BEATS null' if beats else 'within noise':>22}")
    print("\nSTRONG -> next block same direction:")
    for r in strength_rows:
        print(f"  cut {r['cut']:.2f}: {r['same_direction_next']}/"
              f"{r['strong_blocks']} = {r['rate_pct']}%")
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
