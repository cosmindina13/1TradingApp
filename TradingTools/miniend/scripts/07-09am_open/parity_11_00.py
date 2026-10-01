"""parity_11_00.py — shared core vs the 11-12am four-phase tool.

THE LAST PARITY TARGET
======================
`11-12am_open/event_1100_opening/measure_four_directions.py` produces real
numbers, so unlike `event_phase_classifier.py` (which emits only a class
label) it can actually be diffed field by field.

WHAT IS COMPARABLE, AND WHAT IS NOT
------------------------------------
    four_directions SPIKE.pts   vs   core event.move_pts
        COMPARABLE. Both are the absolute size of the impulse at the anchor,
        in POINTS. Neither is normalized, so a like-for-like gap is meaningful.

    four_directions SPIKE.pct    vs   core (nothing)
        NOT COMPARABLE. The four-phase tool normalizes by the whole
        10:40-11:27 event range; the core normalizes nothing by default.
        A pct gap here is a denominator difference, not a defect.

    four_directions FLOW+PRIMING vs core padding
        DEFINITIONAL SPLIT. The legacy splits the pre-anchor move into TWO
        named phases (FLOW = dominant excursion, PRIMING = counter-move into
        11:00). The core reports ONE padding number. These answer different
        questions and are NOT forced into agreement -- doing so would break a
        working tool to make a test pass.

    four_directions POST        vs   core aftermath
        DEFINITIONAL. POST is a phase of the same event range; aftermath is
        consumption measured against the event's OWN move. Different
        denominators, reported separately.

    event RANGE                 vs   core
        THE REAL FINDING. The legacy derives its denominator from a FIXED
        10:40-11:27 window. A move that starts after 11:27 is not measured
        at all, and the user already found this class of problem -- the
        section previously normalized against the 10:40-11:00 range and POST
        could exceed 100%. If the core's event extends past 11:27 the two
        tools are measuring different events, and THAT is the difference worth
        reporting.

    python parity_11_00.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, time, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import duckdb

from shared.anchors import anchor_for
from shared import start_of_hour as SOH

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
LEGACY = HERE.parent / "11-12am_open" / "event_1100_opening" / \
    "measure_four_directions.py"
OUT = HERE / "findings" / "parity_11_00.json"

TOL = 0.5   # half of the core's 10.0pt reversal threshold


def load_legacy():
    spec = importlib.util.spec_from_file_location("four_directions", LEGACY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fetch(conn, day, lo, hi):
    return conn.execute(
        "select bucket, open, high, low, close, volume from bars_1min "
        "where instrument='NQ' and cast(bucket as date)=? "
        "and cast(bucket as time)>=? and cast(bucket as time)<? "
        "order by bucket", [day, lo, hi]).fetchall()


def main() -> int:
    mod = load_legacy()
    conn = duckdb.connect(DB, read_only=True)
    cfg = anchor_for("11:00")
    days, prov = __import__("shared.population", fromlist=["x"]) \
        .usable_sessions(conn, "bars_1min")

    rows, agree, gaps = [], 0, []
    for d in days:
        bars = fetch(conn, d, time(9, 30), time(12, 30))
        if not bars:
            rows.append({"date": d, "status": "NO_BARS"})
            continue
        leg = mod.four_directions(bars)
        res = SOH.measure(bars, cfg)
        # `status` is "OK" on success, so testing truthiness skipped all 17
        # sessions while both tools were working perfectly. A sentinel CHECK,
        # not a truthiness test.
        leg_bad = leg.get("status") not in (None, "OK")
        if leg_bad or res["status"] != SOH.ST_COMPLETE:
            rows.append({"date": d, "status": "SKIPPED",
                         "legacy_status": leg.get("status"),
                         "core_status": res["status"]})
            continue

        # four_directions returns the phases as TOP-LEVEL keys (FLOW,
        # PRIMING, SPIKE, POST), not nested under "phases", and SPIKE["pts"]
        # is SIGNED. A first version guessed `leg["phases"]["SPIKE"]` and
        # compared 0/17 sessions -- silently, because the branch just took
        # the SHAPE_UNKNOWN path. Read the real shape.
        spike = leg.get("SPIKE")
        if not spike or "pts" not in spike:
            rows.append({"date": d, "status": "SHAPE_UNKNOWN",
                         "legacy_keys": sorted(leg)})
            continue

        # core move_pts is a MAGNITUDE; legacy pts is signed. Compare sizes.
        core_pts = res["event"]["move_pts"]
        gap = abs(abs(spike["pts"]) - core_pts)
        ok = gap <= TOL
        agree += 1 if ok else 0
        gaps.append(gap)

        # does the core's event end INSIDE the legacy's fixed 10:40-11:27?
        core_end_min = res["event"]["end_idx"]
        end_time = bars[core_end_min][0]
        end_min = end_time.hour * 60 + end_time.minute
        rows.append({
            "date": d, "status": "COMPARED",
            "legacy_spike_pts_signed": spike["pts"],
            "legacy_spike_pts": abs(spike["pts"]),
            "legacy_spike_dir": spike["direction"],
            "legacy_spike_pct": spike["pct"],
            "legacy_event_range_pts": leg.get("event_range_pts"),
            "core_move_pts": core_pts,
            "core_direction": res["event"]["direction"],
            "core_end_time": end_time.strftime("%H:%M"),
            "core_ends_past_1127": end_min > 667,
            "gap_pts": round(gap, 2),
            "agrees": ok,
        })

    compared = [r for r in rows if r.get("status") == "COMPARED"]
    beyond = [r for r in compared if r["core_ends_past_1127"]]
    snap = {
        "schema": "miniend.parity/1.0",
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "legacy_tool": str(LEGACY),
        "core": "shared/start_of_hour.py",
        "anchor": "11:00",
        "population": prov,
        "field_map": {
            "SPIKE.pts vs event.move_pts": "COMPARABLE (both absolute points)",
            "SPIKE.pct": "NOT COMPARABLE (legacy normalizes by the fixed "
                         "10:40-11:27 event range; the core does not)",
            "FLOW+PRIMING vs padding": "DEFINITIONAL SPLIT - two named phases "
                                       "versus one number; not forced",
            "POST vs aftermath": "DEFINITIONAL - different denominators",
            "event window": "THE REAL FINDING - legacy's denominator is a "
                            "fixed 10:40-11:27; an event extending past 11:27 "
                            "is not measured by the legacy at all",
        },
        "rows": rows,
        "summary": {
            "compared": len(compared),
            "spike_agrees": agree,
            "spike_agrees_pct": round(100 * agree / len(compared), 1)
            if compared else None,
            "gap_pts_max": max(gaps) if gaps else None,
            "gap_pts_median": sorted(gaps)[len(gaps) // 2] if gaps else None,
            "core_events_ending_past_1127": len(beyond),
            "beyond_dates": [r["date"] for r in beyond],
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, indent=2, default=str), encoding="utf-8")

    s = snap["summary"]
    print(f"compared {s['compared']}/{len(days)}")
    print(f"SPIKE pts agree {s['spike_agrees']}/{s['compared']}"
          f"  gap median {s['gap_pts_median']} max {s['gap_pts_median'] and s['gap_pts_max']}")
    print(f"core events ending after 11:27: {s['core_events_ending_past_1127']}"
          f" -> {s['beyond_dates']}")
    for r in compared[:6]:
        print(f"  {r['date']} legacy={r['legacy_spike_pts']:>7} "
              f"core={r['core_move_pts']:>7} gap={r['gap_pts']:>6} "
              f"{'OK' if r['agrees'] else 'DIFF'}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
