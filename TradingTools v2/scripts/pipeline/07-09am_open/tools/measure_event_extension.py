"""MEASURE — what happens to an unresolved event after 07:50.

WHY THIS EXISTS
---------------
`event_french_market_v4.py` stops at 07:50. A peak printed at 07:40 has ten
minutes to produce a qualifying sell, so it is scored "no sell bar" -- and
that reads like the market refused to move. It did not. This script looks at
what those sessions actually did, so "unresolved" stops being a shrug.

DIRECTIONAL HONESTY
-------------------
The parent tool can only find a DOWN move: it takes the window's maximum high
as the peak and scans for progressively lower lows below it. There is no
mirror path for an up-move, so "sell" is a placeholder for "the post-peak
move", not a claim about direction. This script therefore classifies what
happened AFTER the peak into four states that do not presume which side won:

    RESOLVED_DOWN  the move resolved lower
    RESOLVED_UP    the move resolved higher   (the parent tool cannot see this)
    CHOPPED        neither -- it went back and forth, ending near where it began
    UNRESOLVED     still travelling at 08:30 with no resolution

DEFINITIONS
-----------
start_of_move  first 1-min bar after the peak whose close breaks away from the
               peak's own bar close -- the first bar that actually goes somewhere
end_of_move    the extreme reached in the SAME direction, and the first minute
               at which that extreme was still the running extreme (resolution
               time). Resolution requires the move to hold for 3 consecutive
               minutes; a move that immediately retraces is CHOPPED, not
               resolved. This mirrors the parent tool's own stall logic rather
               than inventing a new one.
resolved_after_tool_window
               end_of_move later than 07:50 -- the movement resolved AFTER the
               parent tool stopped watching. (The first version of this flag was
               `start_of_move > 07:50`, which is 0 by construction: a peak can
               never be later than the window end. That is an artifact, not a
               measurement.)
extra_long     the move took more than 10 minutes to begin resolving

EXTENSION WINDOW
----------------
06:45-08:30 UTC. Beyond 07:50 this is a DIFFERENT measurement from the parent
tool's, and every row here says so. The parent tool's own verdicts are carried
through untouched so a reader can always see where its responsibility ended.
"""
from __future__ import annotations

import json
import re
import statistics as st
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

HERE = Path(__file__).resolve().parent
SNAP = (HERE.parent / "findings") / "07-09am_tools_study.json"
OUT = (HERE.parent / "findings") / "event_extension_0830.json"

DB = str(_paths.REPLAY_DB)

WIN_START = "06:45"
TOOL_END = "07:50"        # the parent tool's boundary
EXTEND_TO = "08:30"       # this script's boundary
HOLD_MIN = 3               # consecutive minutes the extreme must hold
LATE_MIN = 10             # "extra long" threshold, in minutes


def fetch(conn, date: str, lo: str, hi: str) -> list[tuple]:
    return conn.execute(
        "SELECT CAST(bucket AS VARCHAR) ts, open, high, low, close, volume "
        "FROM bars_1min WHERE instrument = 'NQ' AND CAST(bucket AS DATE) = ? "
        "AND CAST(bucket AS VARCHAR) >= ? AND CAST(bucket AS VARCHAR) < ? "
        "ORDER BY bucket", [date, f"{date} {lo}", f"{date} {hi}"]).fetchall()


def hhmm(ts: str) -> str:
    return re.search(r"(\d{2}:\d{2})", str(ts)).group(1)


def mins(a: str, b: str) -> int:
    """Whole minutes from clock a to clock b. Both are same-day HH:MM."""
    ah, am = (int(x) for x in a.split(":"))
    bh, bm = (int(x) for x in b.split(":"))
    return (bh * 60 + bm) - (ah * 60 + am)


def classify(date, bars, peak_utc, tool_sell, phase=None):
    """One session's post-peak behaviour. Returns a dict, never a bare number."""
    # Every row carries the SAME keys. Three early returns used to skip them and
    # the aggregator then died on a missing key -- a no-peak session is a real
    # result, not a malformed record.
    blank = {"date": date, "peak_utc": peak_utc, "phase": phase,
             "tool_sell_bar": tool_sell,
             "resolved_in_tool_window": bool(tool_sell),
             "start_of_move": None, "end_of_move": None, "direction": None,
             "travel_ticks": None, "length_min": None,
             "resolved_after_tool_window": False, "extra_long": False}

    if not peak_utc:
        return {**blank, "state": "NO_PEAK",
                "note": "buildup under 40 ticks; no peak to extend from"}
    i_peak = next((i for i, b in enumerate(bars) if hhmm(b[0]) == peak_utc), None)
    if i_peak is None or i_peak >= len(bars) - 1:
        return {**blank, "state": "NO_DATA_AFTER_PEAK"}

    after = bars[i_peak + 1:]
    peak_close = bars[i_peak][4]

    # first close that travels at least 1 tick away from the peak's own close
    start_i = next((i for i, b in enumerate(after)
                    if abs(b[4] - peak_close) >= 0.25), None)
    if start_i is None:
        return {**blank, "state": "NEVER_MOVED",
                "note": f"no bar closed 1 tick from the peak before {EXTEND_TO}"}

    start_hm = hhmm(after[start_i][0])
    direction = "DOWN" if after[start_i][4] < peak_close else "UP"

    # running extreme in that direction; resolution = it held HOLD_MIN minutes
    best = after[start_i][3] if direction == "DOWN" else after[start_i][2]
    end_i = None
    for j in range(start_i + 1, len(after)):
        ext = after[j][3] if direction == "DOWN" else after[j][2]
        better = ext < best if direction == "DOWN" else ext > best
        if better:
            best = ext
            end_i = j
    if end_i is None:
        end_i = start_i
    end_hm = hhmm(after[end_i][0])

    # did it hold? the extreme must still be the extreme HOLD_MIN bars later
    probe = min(end_i + HOLD_MIN, len(after) - 1)
    tail = after[probe:probe + HOLD_MIN]
    held = all((b[3] > best if direction == "DOWN" else b[2] < best) for b in tail) \
        if tail else False

    # chopped: ended back at the peak (within 25% of the travel)
    travel = abs(peak_close - best)
    returned = abs(after[-1][4] - peak_close) < travel * 0.25

    if returned or not held:
        state = "CHOPPED"
    elif direction == "DOWN":
        state = "RESOLVED_DOWN"
    else:
        state = "RESOLVED_UP"

    out = {
        **blank,
        "tool_sell_bar": tool_sell,
        "resolved_in_tool_window": bool(tool_sell),
        "start_of_move": start_hm,
        "end_of_move": end_hm,
        "direction": direction,
        "travel_ticks": round(travel / 0.25, 1),
        "length_min": mins(start_hm, end_hm),
        # LATE means the RESOLUTION landed after the tool stopped looking, not
        # that the move began late. A peak can never be later than 07:50 by
        # construction, so the first version of this flag was 0/15 by
        # definition -- a structural artifact, not a measurement.
        "resolved_after_tool_window": end_hm > TOOL_END,
        "extra_long": False,
        "state": state,
    }
    out["extra_long"] = out["length_min"] > LATE_MIN
    return out


def measure() -> dict:
    import duckdb

    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    rows = snap["tools"]["pre_london"]["per_session"]

    conn = duckdb.connect(DB, read_only=True)
    try:
        results = []
        for date in sorted(rows):
            r = rows[date]
            bars = fetch(conn, date, WIN_START, EXTEND_TO)
            res = classify(date, bars, r.get("peak_utc"), r.get("sell_bar_utc"),
                           r.get("phase"))
            res["phase"] = r.get("phase")
            results.append(res)
    finally:
        conn.close()

    graded = [r for r in results
              if r["state"] in ("RESOLVED_DOWN", "RESOLVED_UP", "CHOPPED")]

    def dist(key):
        v = [r[key] for r in graded if isinstance(r.get(key), (int, float))]
        if not v:
            return None
        return {"n": len(v), "min": min(v), "max": max(v),
                "median": round(st.median(v), 2),
                "mean": round(st.mean(v), 2)}

    def clockdist(key):
        v = sorted(r[key] for r in graded if r.get(key))
        if not v:
            return None
        return {"n": len(v), "earliest": v[0], "latest": v[-1],
                "median": v[len(v) // 2]}

    counts = {}
    for r in results:
        counts[r["state"]] = counts.get(r["state"], 0) + 1

    unresolved = [r for r in results if not r["resolved_in_tool_window"]]
    still_open = [r for r in unresolved if r["state"] == "UNRESOLVED"]

    return {
        "title": "Average time for unresolved movements",
        "extension_window_utc": f"{WIN_START}-{EXTEND_TO}",
        "tool_window_utc": f"{WIN_START}-{TOOL_END}",
        "scope": "What happens AFTER the parent tool's 07:50 boundary. The "
                 "parent tool's own verdicts are carried through unchanged.",
        "directional_honesty": "The parent tool can only find a DOWN move: it "
                               "takes the window's high as the peak and scans "
                               "for lower lows. RESOLVED_UP exists here and is "
                               "INVISIBLE to it.",
        "definitions": {
            "start_of_move": "first 1-min bar closing >=1 tick from the peak's close",
            "end_of_move": "extreme reached in the same direction",
            "resolution": f"extreme still the extreme {HOLD_MIN} minutes later",
            "resolved_after_tool_window": f"the move resolved after {TOOL_END} \u2014 the resolution is something the parent tool could not see",
            "extra_long": f"movement took more than {LATE_MIN} min to begin resolving",
            "CHOPPED": "ended within 25% of the peak, or never held its extreme",
        },
        "sessions": len(results),
        "state_counts": counts,
        "resolved_in_tool_window": sum(1 for r in results if r["resolved_in_tool_window"]),
        "unresolved_in_tool_window": len(unresolved),
        "still_open_at_0830": len(still_open),
        "start_of_move_clock": clockdist("start_of_move"),
        "end_of_move_clock": clockdist("end_of_move"),
        "length_min": dist("length_min"),
        "travel_ticks": dist("travel_ticks"),
        "resolved_after_tool_window": sum(
            1 for r in results if r.get("resolved_after_tool_window")),
        "extra_long_count": sum(1 for r in results if r.get("extra_long")),
        "per_session": results,
    }


def main() -> int:
    d = measure()
    OUT.write_text(json.dumps(d, indent=2), encoding="utf-8")
    print(f"wrote {OUT.name}")
    print(f"sessions {d['sessions']}  states {d['state_counts']}")
    print(f"resolved in tool window {d['resolved_in_tool_window']}  "
          f"unresolved {d['unresolved_in_tool_window']}")
    sm, lm = d["start_of_move_clock"], d["length_min"]
    if sm:
        print(f"start of move : {sm['earliest']}-{sm['latest']} median {sm['median']}")
    if lm:
        print(f"length        : median {lm['median']} min "
              f"(range {lm['min']}-{lm['max']})")
    print(f"resolved after 07:50 {d['resolved_after_tool_window']}  extra long {d['extra_long_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())