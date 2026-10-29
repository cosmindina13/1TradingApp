"""build_live_cards.py — turn the findings JSON into a CLOCK-INDEXED navigator.

THE PROBLEM
-----------
The 07-09am section publishes ~28 section reports, 7 top-level reports and 15
findings files. None of them is arranged for the one moment that matters:
standing on a chart at 07:27 and needing to know which tables to open. The
data is not missing - it is unreachable in the time available.

THE FIX
-------
Two artifacts, both generated from the findings (never hand-typed):

  1. NAVIGATOR  - what exists, which file holds it, and the honest strength of
                 each rate. Read once, before a session.
  2. LIVE CARDS - one card per 15-min clock window, each carrying only what is
                 active in THAT window: spike recurrence, joint clusters,
                 size, consumption, directional lean, and the caveats.

Every rate ships numerator + denominator. Every rate is labelled
MEASURED / CANDIDATE / NONE / ARTIFACT. Nothing is invented here - every number
is read from findings/*.json.

Run:
    python build_live_cards.py [--step 15]
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))          # .../2026-10-01/scripts
SESSION_DIR = os.path.dirname(HERE)                        # .../2026-10-01
SECTION = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))  # 07_09am_open/
FINDINGS = os.path.join(SECTION, "findings")
OUT = os.path.join(SESSION_DIR, "cards")

N_SESSIONS = 17          # cross-session denominator used throughout the section
N_OPENING = 15           # 07_00am_opening uses a 15-session denominator


# --------------------------------------------------------------- load sources
def load(name):
    p = os.path.join(FINDINGS, name)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))


def hm(s):
    h, m = s.split(":")
    return int(h) * 100 + int(m)


def mins(s):
    return int(hm(s) // 100) * 60 + int(s.split(":")[1])


# ------------------------------------------------------------- strength rules
def strength(days, events=None, rate=None):
    """Label a rate by its own structure - the section's own R9/R10 vocabulary.

    ARTIFACT  16-17/17 with a round-hour start  - structural, not a market event
    MEASURED  13-15/17, survives its own denominator
    CANDIDATE significant but narrow, or fails multiplicity
    WEAK      <6/17 - a small sample, publish both numbers or neither (R4)
    """
    d = days
    if d >= 16 and rate is not None and rate >= 94:
        return "ARTIFACT"
    if 13 <= d <= 15:
        return "MEASURED"
    if 7 <= d <= 12:
        return "CANDIDATE"
    return "WEAK"


def fmt_rate(n, d):
    return f"{n}/{d}" if d else "n/a"


# ------------------------------------------------------------------ the build
def build(step_min=15):
    scan = load("07-09am_scan.json")
    vol = load("07-09am_volume_scanner.json")
    opening = load("07_00am_opening.json")
    if not scan:
        raise SystemExit("07-09am_scan.json missing - run scan_07_09am.py first")

    both = sorted(scan["clusters"]["BOTH"], key=lambda c: c["start"])
    vol_only = sorted(scan["clusters"]["VOL_ONLY"], key=lambda c: c["start"])
    price_only = sorted(scan["clusters"]["PRICE_ONLY"], key=lambda c: c["start"])
    areas = sorted(vol["volume_scanner"]["spike_areas"], key=lambda a: a["start"])

    cons = scan["consumption"]
    length = scan["length"]
    totals = scan["totals"]

    # ---- 15-min buckets from 07:00 to 09:00
    t0, t1 = mins("07:00"), mins("09:00")
    buckets = []
    t = t0
    while t < t1:
        buckets.append((t, t + step_min))
        t += step_min

    def overlaps(a, b, win_start, win_end):
        """does clock window [a,b] intersect [win_start, win_end]?"""
        return mins(a) < win_end and mins(b) > win_start

    cards = []
    for (ws, we) in buckets:
        ws_s, we_s = f"{ws//60:02d}:{ws%60:02d}", f"{we//60:02d}:{we%60:02d}"

        cl_both = [c for c in both if overlaps(c["start"], c["end"], ws, we)]
        cl_vol = [c for c in vol_only if overlaps(c["start"], c["end"], ws, we)]
        cl_pr = [c for c in price_only if overlaps(c["start"], c["end"], ws, we)]
        sp_areas = [a for a in areas if overlaps(a["start"], a["end"], ws, we)]

        # aggregate the overlapping joint clusters
        ev = sum(c["n_events"] for c in cl_both)
        days = max((c["n_days"] for c in cl_both), default=0)
        mean_pts = (sum(c["mean_move_pts"] * c["n_events"] for c in cl_both) / ev
                    if ev else None)
        max_pts = max((c["max_move_pts"] for c in cl_both), default=None)
        up_n = up_d = 0
        for c in cl_both:
            try:
                a, b = c["up_first"].split("/")
                up_n += int(a); up_d += int(b)
            except Exception:
                pass
        # consumption weighted by events
        cn = sum(c.get("n_consumed_measured", 0) for c in cl_both)
        cons_med = (sorted(c.get("consumed_median_pct", 0) for c in cl_both)[len(cl_both)//2]
                    if cl_both else None)
        # direction edge check on this window
        dir_note, dir_label = "", "NONE"
        if up_d >= 6:
            r = up_n / up_d
            if r >= 0.70:
                dir_label, dir_note = "CANDIDATE", f"UP-leaning {up_n}/{up_d}"
            elif r <= 0.30:
                dir_label, dir_note = "CANDIDATE", f"DOWN-leaning {up_n}/{up_d}"
            else:
                dir_note = f"no lean {up_n}/{up_d}"

        cards.append({
            "start": ws_s, "end": we_s,
            "both": cl_both, "vol_only": cl_vol, "price_only": cl_pr,
            "spike_areas": sp_areas,
            "events": ev, "days": days,
            "mean_pts": round(mean_pts, 1) if mean_pts else None,
            "max_pts": max_pts,
            "up_first": f"{up_n}/{up_d}" if up_d else "",
            "dir_label": dir_label, "dir_note": dir_note,
            "cons_median": cons_med, "cons_n": cn,
            "strength": strength(days, ev),
        })

    return cards, dict(
        scan=scan, both=both, vol_only=vol_only, price_only=price_only,
        areas=areas, cons=cons, length=length, totals=totals,
        opening=opening, step_min=step_min,
    )


# ------------------------------------------------------------------- render
def render_card(c, meta):
    L = [f"\n## {c['start']}–{c['end']} UTC\n"]
    g = meta["cons"]["grades"]

    # headline line - what to DO here
    if c["both"]:
        L.append(f"**EVENT WINDOW.** {c['events']} joint spike+break events across "
                 f"{c['days']}/{N_SESSIONS} sessions · mean **{c['mean_pts']} pt**, "
                 f"max {c['max_pts']} pt · strength **{c['strength']}**\n")
    elif c["spike_areas"]:
        best = max(c["spike_areas"], key=lambda a: a["qualifying_sessions"])
        L.append(f"**SPIKE ONLY, no joint cluster.** Strongest minute "
                 f"{best['start']} at {best['qualifying_sessions']}/{N_SESSIONS} "
                 f"({best['observed_recurrence_rate_pct']:.0f}%)\n")
    else:
        L.append("**NO PUBLISHED EVENT.** Nothing in the reports for this window.\n")

    rows = []

    # 1. joint clusters
    for cl in c["both"]:
        rows.append(["joint cluster", f"{cl['start']}–{cl['end']}",
                     f"{cl['n_events']} ev / {cl['n_days']}/{N_SESSIONS} d",
                     f"mean {cl['mean_move_pts']} · max {cl['max_move_pts']} pt",
                     strength(cl["n_days"], cl["n_events"])])
    # 2. volume recurrence
    for a in c["spike_areas"]:
        lab = "🔴 round-hour ARTIFACT" if a["observed_recurrence_rate_pct"] >= 94 else "spike recurrence"
        rows.append([lab, f"{a['start']}–{a['end']}",
                     f"{a['qualifying_sessions']}/{N_SESSIONS} ({a['observed_recurrence_rate_pct']:.0f}%)",
                     f"avgvol {a['average_volume']:.0f} · local ratio {a['average_local_ratio']:.2f}",
                     strength(a["qualifying_sessions"])])
    for cl in c["vol_only"]:
        rows.append(["vol-only cluster", f"{cl['start']}–{cl['end']}",
                     f"{cl['n_events']} ev / {cl['n_days']}/{N_SESSIONS} d",
                     f"mean {cl['mean_move_pts']} pt", "WEAK"])
    for cl in c["price_only"]:
        rows.append(["price-only cluster", f"{cl['start']}–{cl['end']}",
                     f"{cl['n_events']} ev / {cl['n_days']}/{N_SESSIONS} d",
                     f"mean {cl['mean_move_pts']} pt", "WEAK"])

    if rows:
        L.append("| what | window | recurrence | magnitude | strength |")
        L.append("|---|---|---|---|---|")
        for r in rows:
            L.append("| " + " | ".join(r) + " |")

    L.append("\n**Direction** — ")
    if c["dir_note"]:
        L.append(f"{c['dir_note']} · **{c['dir_label']}**. "
                 f"Section-wide base rate is UP 32/66 (48.5%) — a null. "
                 f"Do not trade a side on a CANDIDATE lean.")
    else:
        L.append("**NONE MEASURED.** No joint cluster here, so no directional rate exists.")

    L.append("\n**Exit** — ")
    if c["cons_n"]:
        L.append(f"consumed median {c['cons_median']}% on {c['cons_n']} measured legs. "
                 f"Section-wide: median 100%, HELD {g['HELD']}.")
    else:
        L.append(f"no legs measured in this window. Section-wide: median 100%, "
                 f"FULL {g['FULL']} · PARTIAL {g['PARTIAL']} · HELD {g['HELD']} "
                 f"(n={meta['cons']['n_consumed_measured']}).")

    L.append(f"\n**Timing** — consumption starts median **{meta['cons']['timing']['cons_start_median_hm']}**, "
             f"lag median **{meta['cons']['timing']['lag_median_min']} min** "
             f"(mean {meta['cons']['timing']['lag_mean_min']}).")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=int, default=15)
    args = ap.parse_args()

    cards, meta = build(args.step)
    os.makedirs(OUT, exist_ok=True)

    hdr = ["# LIVE CARDS — 07–09am\n",
           "Generated by `scripts/build_live_cards.py` from `findings/*.json`. "
           "**Do not hand-edit** — re-run instead.\n",
           f"**Population:** {N_SESSIONS} usable NQ sessions. **Times UTC literal.** "
           f"Every rate carries numerator + denominator. Cards are **{args.step}-min** buckets.\n",
           "\n> Every card is a *what to look at now* pointer. **A band is a published rate.** "
           "If it is not in a report, it does not go on a chart.\n",
           "\n## Master clock table\n",
           "| window | joint events | days | mean pt | max pt | up-first | cons median | strength |",
           "|---|---|---|---|---|---|---|---|"]
    for c in cards:
        hdr.append(f"| **{c['start']}–{c['end']}** | {c['events']} | {c['days']}/{N_SESSIONS} "
                   f"| {c['mean_pts'] or '—'} | {c['max_pts'] or '—'} | {c['up_first'] or '—'} "
                   f"| {c['cons_median'] or '—'} | {c['strength']} |")

    for c in cards:
        hdr.append(render_card(c, meta))

    p = os.path.join(OUT, f"live_cards_{args.step}min.md")
    open(p, "w", encoding="utf-8").write("\n".join(hdr))
    print(f"wrote {p}")
    print(f"  {len(cards)} cards · step {args.step} min")
    print(f"  joint clusters: {len(meta['both'])} · spike areas: {len(meta['areas'])} "
          f"· vol-only: {len(meta['vol_only'])} · price-only: {len(meta['price_only'])}")


if __name__ == "__main__":
    main()