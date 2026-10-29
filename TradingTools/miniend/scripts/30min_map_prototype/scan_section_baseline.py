"""scan_section_baseline.py -- ALL-SESSIONS population baseline.

WHAT THIS IS
------------
`scan_grade_scale.py` scores individual sessions. This aggregates the
scores into a per-clock-block BASELINE -- the reference table a section
report reads before asking "is today ordinary, or out of the ordinary?"

WHY NOT ONE GLOBAL AVERAGE
---------------------------
Averaging all 30-min blocks together is the failure the user named in
round 1: the busiest block would define the scale and every quiet block
would read as a fraction of it. Each clock block therefore keeps its own
population statistics. 09:00 is compared to 09:00 across days; 11:00 to
11:00. Comparisons BETWEEN blocks are still published, but always as
ratios, never as a shared score.

WHAT IS PUBLISHED
-----------------
For every block, over every valid session:
  * raw distribution   median/mean/IQR/min/max of net, |net|, range, path
  * DIR distribution   counts from -3..+3, with denominator
  * ACT distribution   counts from 0..3, with denominator
  * POS distribution   counts from -3..+3, with denominator
  * shape              10-min sub-score start/end/mean distribution
  * outlier counts     sessions beyond 1.5x / 2.0x the block's own median

EVERY RATE CARRIES NUMERATOR AND DENOMINATOR. Every mean is accompanied
by its median, because a session with a 4x net will drag a mean somewhere
the median refuses to go -- and both numbers are wanted.

NOT PREDICTIVE, NOT A SIGNAL
---------------------------
This is a ruler. It says what is ordinary for each block. It does not say
what happens next, and no section may cite it as an edge until a claim
built on it survives a null model.

    python scan_section_baseline.py
"""
from __future__ import annotations

import argparse
import json
import statistics as st
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
GRADES = HERE / "findings" / "grade_scale.json"
OUT = HERE / "findings" / "section_baseline.json"
SCHEMA = "miniend.section_baseline/1.0"

#: outlier rungs as multiples of the block's OWN median. Published as a
#: ladder: these are not calibrated, they are where the sessions sit.
OUTLIER_RUNGS = (1.5, 2.0)


def q(vals: list[float], p: float) -> float:
    """Linear-interpolated quantile on an already-sorted-agnostic list."""
    if not vals:
        return 0.0
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def describe(vals: list[float]) -> dict[str, float]:
    if not vals:
        return {"n": 0}
    return {
        "n": len(vals),
        "mean": round(st.mean(vals), 2),
        "median": round(st.median(vals), 2),
        "q1": round(q(vals, 0.25), 2),
        "q3": round(q(vals, 0.75), 2),
        "iqr": round(q(vals, 0.75) - q(vals, 0.25), 2),
        "min": round(min(vals), 2),
        "max": round(max(vals), 2),
    }


def tally(vals: list[int], lo: int, hi: int) -> dict[str, int]:
    out = {str(v): 0 for v in range(lo, hi + 1)}
    for v in vals:
        out[str(v)] += 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default=str(GRADES))
    ap.add_argument("--output", default=str(OUT))
    a = ap.parse_args()

    g = json.loads(Path(a.input).read_text(encoding="utf-8"))
    blocks = g["blocks"]
    S = g["sessions"]
    days = sorted(S)
    n = len(days)
    sub_min = g["config"]["sub_score_minutes"]
    n_sub = 30 // sub_min

    per_block: dict[str, dict[str, Any]] = {}
    for b in blocks:
        rows = [S[d]["blocks"][b] for d in days]
        nets = [r["net"] for r in rows]
        absn = [abs(r["net"]) for r in rows]
        rngs = [r["range"] for r in rows]
        paths = [r["path"] for r in rows]
        dirs = [r["dir"] for r in rows]
        acts = [r["act"] for r in rows]
        poss = [r["pos"] for r in rows]
        effs = [r["efficiency"] for r in rows]
        peffs = [r["path_efficiency"] for r in rows]
        netr = [r["net_ratio"] for r in rows if r["net_ratio"] is not None]
        rngr = [r["range_ratio"] for r in rows if r["range_ratio"] is not None]

        med_abs = st.median(absn)
        out_counts = {}
        for rung in OUTLIER_RUNGS:
            out_counts[str(rung)] = {
                "up": sum(1 for x in absn if x >= rung * med_abs),
                "down": sum(1 for x in nets if -x >= rung * med_abs),
                "either": sum(1 for x in absn if x >= rung * med_abs),
                "denominator": n,
            }

        # 10-min shapes
        starts, ends, means, shapes = [], [], [], {}
        for d in days:
            seq = S[d].get("sub_scores", {}).get(b)
            if not seq:
                continue
            gs = [x["dir"] for x in seq]
            starts.append(gs[0])
            ends.append(gs[-1])
            means.append(round(st.mean(gs), 3))
            if gs[0] > 0 >= gs[-1] and gs[0] != gs[-1]:
                sh = "UP-THEN-DOWN"
            elif gs[0] < 0 <= gs[-1] and gs[0] != gs[-1]:
                sh = "DOWN-THEN-UP"
            elif st.mean(gs) == 0 and (gs[0] > 0) != (gs[-1] > 0):
                sh = "NET-CANCELS"
            else:
                sh = "STEADY"
            shapes[sh] = shapes.get(sh, 0) + 1
        flip = sum(1 for d in days
                   if S[d].get("sub_scores", {}).get(b)
                   and (S[d]["sub_scores"][b][0]["dir"] > 0)
                   != (S[d]["sub_scores"][b][-1]["dir"] > 0))

        per_block[b] = {
            "raw": {
                "net": describe(nets),
                "abs_net": describe(absn),
                "range": describe(rngs),
                "path": describe(paths),
                "efficiency": describe(effs),
                "path_efficiency": describe(peffs),
            },
            "ratios": {"net": describe(netr), "range": describe(rngr)},
            "grades": {
                "dir": tally(dirs, -3, 3),
                "act": tally(acts, 0, 3),
                "pos": tally(poss, -3, 3),
                "dir_mean": round(st.mean(dirs), 3),
                "act_mean": round(st.mean(acts), 3),
                "pos_mean": round(st.mean(poss), 3),
                "denominator": n,
                "dir_positive": sum(1 for x in dirs if x > 0),
                "dir_negative": sum(1 for x in dirs if x < 0),
                "dir_flat": sum(1 for x in dirs if x == 0),
            },
            "outliers": out_counts,
            "shape": {
                "counts": shapes,
                "start_mean": round(st.mean(starts), 3) if starts else None,
                "end_mean": round(st.mean(ends), 3) if ends else None,
                "sub_mean": round(st.mean(means), 3) if means else None,
                "sign_flipped_sessions": flip,
                "sign_flip_rate_pct": round(100.0 * flip / n, 1),
                "denominator": n,
            },
        }

    # ---- cross-block comparison, as RATIOS only -----------------------
    ref = max(per_block, key=lambda b: per_block[b]["raw"]["abs_net"]["median"])
    rank_net = sorted(blocks, key=lambda b: -per_block[b]["raw"]
                      ["abs_net"]["median"])
    rank_rng = sorted(blocks, key=lambda b: -per_block[b]["raw"]
                      ["range"]["median"])
    calmest = min(blocks, key=lambda b: per_block[b]["raw"]["abs_net"]["median"])

    snap = {
        "schema": SCHEMA,
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "ALL-SESSIONS population baseline. A ruler for 'is today "
                  "ordinary', not a signal and not a prediction.",
        "built_from": str(Path(a.input).name),
        "not_a_global_average": "Each clock block keeps its own population "
                                "statistics. A single cross-block average "
                                "would let the busiest block define the "
                                "scale and read every quiet block as a "
                                "fraction of it.",
        "population": {
            "sessions": n, "blocks": len(blocks),
            "block_days": n * len(blocks),
            "sub_score_minutes": sub_min, "sub_scores_per_block": n_sub,
            "ruler_days_per_session": g["population"]["ruler_days_per_session"],
            "skipped": g["population"]["skipped"],
        },
        "calibration": {
            "dir_rungs": g["config"]["dir_rungs"],
            "act_rungs": g["config"]["act_rungs"],
            "pos_rungs": g["config"]["pos_rungs"],
            "outlier_rungs": list(OUTLIER_RUNGS),
            "note": "rungs are a ladder, not calibrated truth; every grade "
                    "is leave-one-day-out per session",
        },
        "ranking": {
            "by_abs_net": rank_net,
            "by_range": rank_rng,
            "liveliest_block": ref,
            "calmest_block": calmest,
            "movement_ratio": round(
                per_block[ref]["raw"]["abs_net"]["median"]
                / max(per_block[calmest]["raw"]["abs_net"]["median"], 1e-9), 2),
        },
        "blocks": per_block,
    }

    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, indent=2, default=str), encoding="utf-8")

    print(f"baseline over {n} sessions x {len(blocks)} blocks = "
          f"{n * len(blocks)} block-days")
    print(f"\n{'block':>6} {'med|net|':>9} {'medRNG':>8} {'medPATH':>9} "
          f"{'DIRmean':>8} {'ACTmean':>8} {'POSmean':>8} {'flip%':>6}")
    for b in blocks:
        pb = per_block[b]
        print(f"{b:>6} {pb['raw']['abs_net']['median']:>9.1f} "
              f"{pb['raw']['range']['median']:>8.1f} "
              f"{pb['raw']['path']['median']:>9.1f} "
              f"{pb['grades']['dir_mean']:>+8.3f} "
              f"{pb['grades']['act_mean']:>8.3f} "
              f"{pb['grades']['pos_mean']:>+8.3f} "
              f"{pb['shape']['sign_flip_rate_pct']:>5.0f}%")
    print(f"\nliveliest {ref} / calmest {calmest} = "
          f"{snap['ranking']['movement_ratio']}x")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())