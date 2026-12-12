"""scan_start_of_hour.py — run the shared start-of-hour engine and STORE the data.

Stage 1 of the three-stage pipeline:  scan -> JSON snapshot -> render report.

WHY THE JSON IS DELIBERATELY FAT
--------------------------------
The user asked for one: "add a .json with all the data for idea 1 in case i
come up with another filter that we probably have the data." A summary
snapshot would force a rescan for every new filter idea. So this stores the
MEASURED FIELDS *and* the raw bars around each anchor, because the next
filter is almost certainly a re-slice of those bars, not a re-derivation.

Stored per anchor per session:
    - the full ladder result (tolerance 0/2/4)
    - the flat measurement at the base rung
    - `bars`: every 1-min bar from pre_lo to resolution_hi, with the
      columns a future filter is most likely to want (volume, delta, cvd,
      book imbalance, liquidity, spread, trade_count)
    - `spikes`: the session's spike clusters inside the window

Denominator discipline: a session that produced no event is stored with
status NO_EVENT and is NEVER silently dropped -- a smaller denominator must
be explainable, not mysterious.

USAGE:
    python scan_start_of_hour.py                     # all eight anchors (07:00-14:00)
    python scan_start_of_hour.py --anchor 09:00
    python scan_start_of_hour.py --all-anchors
    python scan_start_of_hour.py --no-bars          # summary snapshot only
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import duckdb

from shared.anchors import ANCHORS, TOLERANCE_LADDER, anchor_for
from shared import spike_recurrence as SR
from shared import start_of_hour as SOH
from shared.event_zigzag import ZigzagConfig, detect_zigzag
from shared.population import ROLLOVER_SESSIONS
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
INSTRUMENT = "NQ"
HERE = Path(__file__).resolve().parent
#: The default output is the ALL-ANCHORS snapshot. It used to default to
#: start_of_hour.json (two anchors) -- a strict, byte-identical subset of this
#: file. Two scans of one measurement is how populations drift apart, so the
#: narrow file is gone and there is ONE default. A section narrows at RENDER
#: time (render_start_of_hour_report.py filters to its own anchors), not here.
OUT = (HERE.parent / "findings") / "start_of_hour_all.json"

SCHEMA = "miniend.start_of_hour/1.0"

BAR_COLUMNS = ("bucket", "open", "high", "low", "close", "volume",
               "delta", "cvd", "book_imbalance_0_5",
               "liquidity_score_0_10", "spread", "trade_count")


def minute_of(ts: datetime) -> int:
    return ts.hour * 60 + ts.minute


def population(conn) -> list[str]:
    """The session list this scan actually measured, queried HERE -- so the
    report states the population it really used rather than inheriting
    somebody else's filter. The 06:00-13:30 bar-count filter is local (a
    different population question); only the rollover exclusion list is
    shared, from shared.population."""
    rows = conn.execute(
        "select distinct cast(bucket as date) from bars_1min "
        "where instrument = ? and cast(bucket as time) >= time '06:00' "
        "and cast(bucket as time) < time '13:30' order by 1",
        [INSTRUMENT]).fetchall()
    days = [r[0].isoformat() for r in rows]
    return [d for d in days if d not in ROLLOVER_SESSIONS]


def fetch(conn, day: str, lo_min: int, hi_min: int) -> list[tuple]:
    lo = time(lo_min // 60, lo_min % 60)
    hi = time(hi_min // 60, hi_min % 60)
    return conn.execute(
        f"select {', '.join(BAR_COLUMNS)} from bars_1min "
        "where instrument = ? and cast(bucket as date) = ? "
        "and cast(bucket as time) >= ? and cast(bucket as time) < ? "
        "order by bucket",
        [INSTRUMENT, day, lo, hi]).fetchall()


def bars_to_json(rows: list[tuple], lo_min: int, hi_min: int) -> list[dict]:
    """Flatten bars to plain JSON, keeping only the in-window span. The
    fetch deliberately starts before pre_lo so the trailing volume baseline
    and the left-hand zigzag pivots have real context."""
    out = []
    for r in rows:
        if not (lo_min <= minute_of(r[0]) < hi_min):
            continue
        out.append({
            "minute": minute_of(r[0]),
            "hhmm": r[0].strftime("%H:%M"),
            "open": r[1], "high": r[2], "low": r[3], "close": r[4],
            "volume": r[5], "delta": r[6], "cvd": r[7],
            "book_imbalance_0_5": r[8], "liquidity_score_0_10": r[9],
            "spread": r[10], "trade_count": r[11],
        })
    return out


def scan_session(conn, day: str, hhmm: str, keep_bars: bool) -> dict[str, Any]:
    cfg = anchor_for(hhmm)
    # fetch from 60 min before pre_lo: enough context for the 30-min
    # trailing volume baseline without dragging in the whole day
    lo, hi = cfg.pre_lo - 60, cfg.resolution_hi
    rows = fetch(conn, day, lo, hi)
    if not rows:
        return {"date": day, "anchor": hhmm, "status": SOH.ST_NO_BARS,
                "bars_fetched": 0, "cfg": cfg.as_dict()}

    ladder = SOH.measure_ladder(rows, cfg)
    base = SOH.measure(rows, cfg)
    spikes = SR.session_spikes(rows, SR.SpikeConfig(
        spike_ratio=cfg.spike_ratio, baseline_minutes=cfg.baseline_minutes))

    # Legs across the WHOLE span, so a future filter can ask about legs the
    # anchor-side measurement does not itself produce.
    zz = detect_zigzag(rows, ZigzagConfig(
        reversal_pts=cfg.reversal_pts, confirm_bars=cfg.confirm_bars,
        wick_max_frac=cfg.wick_max_frac, min_leg_pts=cfg.min_leg_pts,
        min_leg_bars=cfg.min_leg_bars))

    rec = {
        "date": day, "anchor": hhmm,
        "status": base["status"],
        "bars_fetched": len(rows),
        "window_bars": len(bars_to_json(rows, cfg.pre_lo, cfg.resolution_hi)),
        "cfg": cfg.as_dict(),
        "ladder": ladder["ladder"],
        "measurement": base,
        "window_legs": zz["legs"],
        "window_leg_count": zz["summary"]["leg_count"],
        "spikes": spikes,
    }
    if keep_bars:
        rec["bars"] = bars_to_json(rows, cfg.pre_lo, cfg.resolution_hi)
    return rec


def flag_outliers(records: list[dict]) -> list[dict]:
    """Events far outside the population's own spread.

    Not deleted -- a 121pt NQ move may be a real dislocation, and throwing
    it away is a judgement the data should make, not the report. It is
    FLAGGED so it cannot quietly dominate a mean."""
    sizes = sorted(r["measurement"]["event"]["move_pts"] for r in records
                   if r.get("status") == SOH.ST_COMPLETE)
    if len(sizes) < 5:
        return []
    med = statistics.median(sizes)
    out = []
    for r in records:
        if r.get("status") != SOH.ST_COMPLETE:
            continue
        s = r["measurement"]["event"]["move_pts"]
        if med > 0 and s > 4 * med:
            out.append({"date": r["date"], "anchor": r["anchor"],
                        "move_pts": s, "median_move_pts": med,
                        "ratio_to_median": round(s / med, 1),
                        "flag": "possible_bad_print_or_dislocation"})
    return out


def build(anchors: list[str], keep_bars: bool) -> dict[str, Any]:
    conn = duckdb.connect(DB, read_only=True)
    days = population(conn)
    records = [scan_session(conn, d, a, keep_bars)
               for a in anchors for d in days]

    per_anchor = {}
    for a in anchors:
        rs = [r for r in records if r["anchor"] == a]
        complete = [r for r in rs if r.get("status") == SOH.ST_COMPLETE]
        grades: dict[str, int] = {}
        flips: dict[str, int] = {}
        legs: dict[str, int] = {}
        for r in complete:
            g = r["measurement"]["aftermath"].get("consumption_grade")
            grades[g] = grades.get(g, 0) + 1
            f = r["measurement"]["coin_flip"].get("event_bar_sign")
            flips[f] = flips.get(f, 0) + 1
            n = r.get("window_leg_count")
            legs[str(n)] = legs.get(str(n), 0) + 1
        up = flips.get("UP", 0)
        per_anchor[a] = {
            "candidate_days": len(rs),
            "complete": len(complete),
            "no_event": len(rs) - len(complete),
            "valid_denominator": len(complete),
            "consumption_grades": grades,
            "event_bar_sign": flips,
            "coin_flip_up_pct": round(100.0 * up / len(complete), 1)
            if complete else None,
            "window_leg_count_distribution": legs,
        }

    return {
        "schema": SCHEMA,
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "instrument": INSTRUMENT,
        "bar_source": "bars_1min",
        "resolution": "1min",
        "anchors": anchors,
        "tolerance_ladder": list(TOLERANCE_LADDER),
        "population": {
            "query": "distinct cast(bucket as date) from bars_1min, "
                     "06:00-13:30, NQ",
            "excluded_rollover_sessions": sorted(ROLLOVER_SESSIONS),
            "sessions": days,
            "n_sessions": len(days),
        },
        "store_bars": keep_bars,
        "records": records,
        "summary": per_anchor,
        "outlier_flags": flag_outliers(records),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--anchor", default=None, action="append",
                    help="e.g. 09:00 (repeatable)")
    ap.add_argument("--all-anchors", action="store_true")
    ap.add_argument("--no-bars", action="store_true",
                    help="summary snapshot only, skip raw bars")
    ap.add_argument("--output", default=str(OUT))
    a = ap.parse_args()

    if a.all_anchors:
        anchors = sorted(ANCHORS)
    elif a.anchor:
        anchors = list(dict.fromkeys(a.anchor))
    else:
        anchors = ["07:00", "08:00"]

    print(f"anchors={anchors} all_anchors={a.all_anchors} "
          f"store_bars={not a.no_bars}")
    snap = build(anchors, keep_bars=not a.no_bars)

    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(snap, indent=2, default=str)
    out.write_text(text, encoding="utf-8")

    # ONE scan, every section: keep the shared copy in sync so all section
    # renderers read the same evidence. Multi-anchor runs only -- a single
    # anchor must never overwrite the wide snapshot with a narrow one.
    if len(snap.get("summary", {})) > 1:
        shared = HERE.parent.parent / "findings" / "start_of_hour_all.json"
        if shared.resolve() != out.resolve():
            shared.parent.mkdir(parents=True, exist_ok=True)
            shared.write_text(text, encoding="utf-8")
            print(f"synced shared -> {shared}")
    size_mb = out.stat().st_size / 1e6

    for an, s in snap["summary"].items():
        print(f"\n== {an}  complete {s['complete']}/{s['candidate_days']} "
              f"no_event {s['no_event']}")
        print(f"   grades {s['consumption_grades']}")
        print(f"   sign   {s['event_bar_sign']}  "
              f"UP {s['coin_flip_up_pct']}%")
        print(f"   legs   {s['window_leg_count_distribution']}")
    if snap["outlier_flags"]:
        print(f"\n!! OUTLIER FLAGS ({len(snap['outlier_flags'])}) -- "
              "not deleted, flagged so they cannot dominate a mean:")
        for f in snap["outlier_flags"]:
            print(f"   {f['date']} {f['anchor']} {f['move_pts']}pt "
                  f"({f['ratio_to_median']}x median)")
    print(f"\nwrote {out} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
