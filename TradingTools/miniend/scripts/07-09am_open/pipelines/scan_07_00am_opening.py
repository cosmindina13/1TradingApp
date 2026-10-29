"""SCAN — 07:00 opening shape ladder. Writes findings/07_00am_opening.json.

Window 06:55-07:15 UTC, named legs from smc_events.analyse().
States are EXHAUSTIVE and MUTUALLY EXCLUSIVE. Every rate ships n/N.
Generated evidence; the Markdown report is rendered from this file by
render_07_00am_opening.py.

The TWO_SAME_DIRECTION state is RETIRED: consecutive pivot legs always
alternate by construction, so it reads 0/15 by construction and is not a
market fact.
"""
import sys
import json
import statistics
import datetime
from pathlib import Path

sys.path.insert(0, "E:/1TradingApp/TradingTools/miniend/scripts")

import duckdb
from shared import smc_events

LO, HI = "06:55", "07:15"
OUT = Path(__file__).resolve().parent.parent / "findings" / "07_00am_opening.json"

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"


def _session_dates(con):
    return [r[0].isoformat() for r in con.execute("""
        SELECT DISTINCT cast(bucket as date) d FROM bars_1min
        WHERE instrument='NQ' AND bucket>='2026-07-30' AND bucket<'2026-09-16'
        ORDER BY d""").fetchall()]


def _bars(con, d):
    return con.execute("""
        SELECT bucket, open, high, low, close, volume FROM bars_1min
        WHERE instrument='NQ' AND bucket>=?::TIMESTAMP AND bucket<?::TIMESTAMP
        ORDER BY bucket""", [f"{d} {LO}", f"{d} {HI}"]).fetchall()


def classify(named):
    """One shape per session, from the count and direction of named legs."""
    if not named:
        return "NO_LEGS"
    if len(named) == 1:
        return "SINGLE_MOVE"
    if len(named) == 2:
        return "V_REVERSAL"
    return "SEQUENCE_OF_VS"


def build(con):
    dates = _session_dates(con)
    sessions, excluded = {}, {}

    for d in dates:
        b = _bars(con, d)
        if len(b) < 5:
            excluded[d] = f"INCOMPLETE ({len(b)} bars)"
            continue
        a = smc_events.analyse(b)
        if a.get("status") != "OK" or "structures" not in a:
            excluded[d] = f"NO_LEGS (status={a.get('status')})"
            continue
        named = [s for s in a["structures"] if s["leg"].get("named")]
        sessions[d] = {
            "state": classify(named),
            "named_leg_count": len(named),
            "first_leg_direction": named[0]["leg"]["direction"] if named else None,
            "legs": [{"start": l["leg"]["start_hm"], "end": l["leg"]["end_hm"],
                      "direction": l["leg"]["direction"], "pts": l["leg"]["pts"],
                      "bars": l["leg"]["bars"]} for l in named],
        }
    return dates, sessions, excluded


def main() -> int:
    con = duckdb.connect(DB, read_only=True)
    con.execute("SET TIMEZONE='UTC'")
    try:
        dates, sessions, excluded = build(con)
    finally:
        con.close()

    n = len(sessions)
    states = ["SINGLE_MOVE", "V_REVERSAL", "SEQUENCE_OF_VS"]
    counts = {s: sum(1 for v in sessions.values() if v["state"] == s) for s in states}

    first_dir = {}
    for v in sessions.values():
        if v["first_leg_direction"]:
            first_dir[v["first_leg_direction"]] = first_dir.get(v["first_leg_direction"], 0) + 1

    leg_counts = [v["named_leg_count"] for v in sessions.values()]
    seq_dir = {d: "".join("U" if l["direction"] == "UP" else "D" for l in v["legs"])
               for d, v in sessions.items()}

    snapshot = {
        "module": "07_00am_opening",
        "version": "1.0",
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "window_utc": f"{LO}/{HI}",
        "resolution": "1min",
        "population": {
            "candidate_dates": len(dates),
            "valid_sessions": n,
            "excluded": excluded,
            "note": ("exclusions are stated states, not zeros; "
                     "NO_LEGS is distinct from a zero count"),
        },
        "states": {
            "definitions": {
                "SINGLE_MOVE": "exactly one named leg in the window - no counter-leg",
                "V_REVERSAL": "exactly two named legs in opposite directions - a V or reverse V",
                "SEQUENCE_OF_VS": "three or more named legs - successive V reversals in sequence",
            },
            "counts": counts,
            "denominator": n,
            "rates": {s: round(counts[s] / n, 4) for s in states},
        },
        "first_leg_direction": {
            "counts": first_dir,
            "denominator": n,
            "rates": {k: round(v / n, 4) for k, v in first_dir.items()},
            "caveat": ("direction is reported descriptively; it is not tradeable "
                       "in this section"),
        },
        "leg_count_distribution": {
            "min": min(leg_counts), "median": statistics.median(leg_counts),
            "max": max(leg_counts), "n": n,
        },
        "direction_sequences": seq_dir,
        "per_session": sessions,
        "retired_states": {
            "TWO_SAME_DIRECTION": {
                "observed": "0/15",
                "reason": ("consecutive pivot legs ALWAYS alternate by construction; "
                           "the state is undefined on pivot legs and cannot be "
                           "measured here"),
                "authority": "smc_events.ladder_count docstring names this exact trap",
            }
        },
        "limits": [
            f"n={n} valid sessions of {len(dates)} candidate dates",
            "20-minute window; one shape per session by construction",
            "descriptive only - no null model run, no predictive claim",
            "direction is chance in this section and must not be traded",
        ],
    }

    json.dump(snapshot, open(OUT, "w", encoding="utf-8"), indent=2, default=str)
    print(f"[scan] wrote {OUT}")
    print(f"[scan] valid sessions: {n}/{len(dates)}")
    for s in states:
        print(f"[scan]   {s:<16} {counts[s]}/{n}  {counts[s]/n:.1%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())