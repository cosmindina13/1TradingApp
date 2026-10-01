"""parity_legacy_london.py — shared core vs the maintained legacy tool.

WHY FIELD-BY-FIELD AND NOT ALL-OR-NOTHING
-----------------------------------------
The two tools do not answer the same question, so "do they match" is not a
single yes/no. Each row below states WHICH question is being compared, and
rows that legitimately measure different things are marked NON-COMPARABLE
rather than scored as a failure.

    legacy find_peak_after  = highest HIGH at/after the anchor
    core  locate_event      = largest qualifying DIRECTIONAL RUN
        -> different definitions. The core's run may END at a price the
           legacy never records as a peak (a down-leg extreme), and the
           legacy's peak may be a wick the core's run rejects. Compared as
           agreement with a stated tolerance, NOT as equality.

    legacy first_move       = which comes first after the anchor, an up-bar
                              or a down bar -- a RACE
    core  event_bar_sign    = the sign of the event's FIRST bar
        -> close but not identical: the race looks forward until the first
           flat bar resolves, the sign reads one bar.

Run:  python parity_legacy_london.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import duckdb

from shared.anchors import anchor_for
from shared import start_of_hour as SOH

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
LEGACY = HERE.parent / "09-10am_open" / "event_london_opening.py"
OUT = HERE / "findings" / "parity_legacy_london.json"

#: the legacy tool's own window, 08:45-09:15
LEG_LO, LEG_HI = time(8, 45), time(9, 15)
DATES = ["2026-07-30", "2026-08-03", "2026-08-04", "2026-08-06", "2026-08-07",
         "2026-08-10", "2026-08-12", "2026-08-13", "2026-08-14", "2026-08-17",
         "2026-08-18", "2026-08-19", "2026-08-20", "2026-08-21",
         "2026-09-01", "2026-09-02", "2026-09-15"]


def load_legacy():
    import importlib.util
    spec = importlib.util.spec_from_file_location("legacy_london", LEGACY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fetch_1min(conn, day, lo, hi):
    return conn.execute(
        "select bucket, open, high, low, close, volume from bars_1min "
        "where instrument='NQ' and cast(bucket as date)=? "
        "and cast(bucket as time)>=? and cast(bucket as time)<? order by bucket",
        [day, lo, hi]).fetchall()


def legacy_peak(bars, mod):
    peak_idx, peak_high = mod.find_peak_after(bars, "09:00")
    if peak_idx is None:
        return None
    return {"peak_idx": peak_idx,
            "peak_time": bars[peak_idx][0].strftime("%H:%M"),
            "peak_high": peak_high}


def legacy_first_move(bars):
    """Reimplementation of the legacy race, read from its source so the
    comparison is against the real semantics, not a paraphrase."""
    after = [b for b in bars
             if (b[0].hour, b[0].minute) >= (9, 0)]
    first_up = next((b for b in after if b[4] > b[1]), None)
    first_dn = next((b for b in after if b[4] < b[1]), None)
    if first_up and first_dn:
        return "UP" if first_up[0] < first_dn[0] else "DN"
    if first_up:
        return "UP"
    if first_dn:
        return "DN"
    return None


def main() -> int:
    mod = load_legacy()
    conn = duckdb.connect(DB, read_only=True)
    cfg = anchor_for("09:00")
    rows = []
    agree_peak = agree_dir = 0
    peak_gap_pts: list[float] = []
    dir_conflicts = []

    for day in DATES:
        # the core needs context before pre_lo; legacy gets exactly its own
        core_bars = fetch_1min(conn, day, time(8, 0), time(10, 0))
        leg_bars = [b for b in core_bars
                    if LEG_LO <= b[0].time() < LEG_HI]

        leg_peak = legacy_peak(leg_bars, mod)
        leg_move = legacy_first_move(leg_bars)

        res = SOH.measure(core_bars, cfg)
        if res["status"] != SOH.ST_COMPLETE:
            rows.append({"date": day, "status": res["status"],
                         "legacy_peak": leg_peak, "legacy_first_move": leg_move})
            continue

        ev = res["event"]
        core_move = "UP" if res["coin_flip"]["event_bar_sign"] == "UP" else (
            "DN" if res["coin_flip"]["event_bar_sign"] == "DOWN" else None)

        # PEAK COMPARISON, DONE HONESTLY.
        #
        # The legacy peak is ALWAYS a HIGH (it takes the maximum of `high`
        # over post-anchor bars). The core's extreme is a LOW when the event
        # is a DOWN run. Comparing those two prices is meaningless -- an
        # earlier version auto-passed DOWN rows, which inflated the result
        # to a fake 17/17 with a median gap of 0.0.
        #
        # So DOWN rows are compared on the MIRRORED quantity: the highest
        # high the core run REACHED, versus the legacy highest high. Only
        # then are they the same kind of object and a gap is meaningful.
        if leg_peak:
            if ev["direction"] == "UP":
                core_ref = ev["peak_price"]
            else:
                # the highest high within the core's own run
                run_hi = [core_bars[i][2] for i in
                          range(ev["start_idx"], ev["end_idx"] + 1)]
                core_ref = max(run_hi) if run_hi else None
            gap = (abs(leg_peak["peak_high"] - core_ref)
                   if core_ref is not None else None)
            # THE REAL FAILURE MODE, found 2026-09-30. find_peak_after
            # maximises `high` and can ONLY ever return a high. On a
            # down-open day the highest high of the whole window is the
            # FIRST post-anchor bar, so the legacy returns 09:00 as "the
            # peak" -- a degenerate answer, not a disagreement with the
            # core. Counting that as agreement (or as a gap of 0.0) would
            # have flattered both tools. It is scored LEGACY_DEGENERATE and
            # excluded from the agreement denominator.
            if ev["direction"] == "DOWN" and leg_peak["peak_time"] == "09:00":
                verdict = "LEGACY_DEGENERATE"
                ok = False
            else:
                verdict = ("AGREE" if gap is not None
                           and gap <= 0.5 * cfg.reversal_pts else "DISAGREE")
                ok = verdict == "AGREE"
            if gap is not None and verdict != "LEGACY_DEGENERATE":
                peak_gap_pts.append(gap)
        else:
            core_ref, gap, ok = None, None, False
        agree_peak += 1 if ok else 0

        dmatch = (leg_move == core_move)
        agree_dir += 1 if dmatch else 0
        if not dmatch:
            dir_conflicts.append({"date": day, "legacy": leg_move,
                                  "core": core_move,
                                  "core_event_start": str(ev["start_time"])[-8:-3],
                                  "core_dir": ev["direction"]})

        rows.append({
            "date": day, "status": "COMPARED",
            "legacy_peak": leg_peak, "legacy_first_move": leg_move,
            "core_peak_time": str(ev["peak_time"])[-8:-3],
            "core_peak_price": ev["peak_price"],
            "core_direction": ev["direction"],
            "core_move_pts": ev["move_pts"],
            "core_first_move": core_move,
            "peak_agrees": ok, "direction_agrees": dmatch,
        })

    compared = [r for r in rows if r.get("status") == "COMPARED"]
    n = len(compared)
    snap = {
        "schema": "miniend.parity/1.0",
        "built_at_utc": datetime.utcnow().isoformat() + "Z",
        "legacy_tool": str(LEGACY),
        "core": "shared/start_of_hour.py",
        "anchor": "09:00",
        "population": {"dates": DATES, "n": len(DATES)},
        "field_map": {
            "peak": "NON-COMPARABLE-EXACT: legacy = highest high at/after "
                    "anchor; core = extreme of the largest directional run. "
                    "Compared directionally with a tolerance.",
            "first_move": "CLOSE: legacy = race between first up-bar and "
                          "first down bar after the anchor; core = sign of "
                          "the event's first bar.",
        },
        "rows": rows,
        "summary": {
            "compared": n,
            "peak_agrees": agree_peak,
            "peak_agrees_pct": round(100 * agree_peak / n, 1) if n else None,
            "peak_gap_pts_max": max(peak_gap_pts) if peak_gap_pts else None,
            "peak_gap_pts_median": (sorted(peak_gap_pts)[len(peak_gap_pts)//2]
                                    if peak_gap_pts else None),
            "first_move_agrees": agree_dir,
            "first_move_agrees_pct": round(100 * agree_dir / n, 1) if n else None,
            "direction_conflicts": dir_conflicts,
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, indent=2, default=str), encoding="utf-8")

    s = snap["summary"]
    print(f"compared {s['compared']}/{len(DATES)}")
    print(f"peak agrees   {s['peak_agrees']}/{n}  "
          f"gap median {s['peak_gap_pts_median']} max {s['peak_gap_pts_max']}")
    print(f"first_move agrees {s['first_move_agrees']}/{n} "
          f"= {s['first_move_agrees_pct']}%")
    print("\nDIRECTION CONFLICTS (legacy race vs core event-bar sign):")
    for c in dir_conflicts:
        print(f"  {c['date']}  legacy={c['legacy']:>3} core={c['core']:>3} "
              f"event_start={c['core_event_start']} core_dir={c['core_dir']}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
