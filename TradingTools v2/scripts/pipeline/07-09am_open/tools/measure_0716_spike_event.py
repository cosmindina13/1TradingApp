"""MEASURE — the 07:16:07:19 spike event, inside its own perimeter.

WHAT THIS IS
------------
`event_french_market_v4.py` detects a 15-second "resistance tag" in the window
07:16:00-07:19:00 UTC (half-open, so 12 bars). A bar qualifies only when ALL
three hold:
    body_pct <= 0.40     small body = rejection, not continuation
    vol_ratio >= 1.30    louder than the 07:11-07:16 trailing baseline
    wick_up   >= 4.0t    an actual upper wick

This script measures the EVENT ITSELF and publishes nothing else.

WHY NOTHING OUTSIDE THE WINDOW
------------------------------
An earlier draft reported a "median 23 minute event". That was wrong: it
measured from the last tag hit to the next price extreme, which is the
AFTERMATH running up to 30 minutes past the tag. Calling that the event
implied a 23-minute event inside a 3-minute window. The number was real; the
label was a lie.

So this file measures ONLY:
    - hit count per session
    - event length  : first hit -> last hit, in SECONDS
    - event wick: high -> close on the last hit bar, in ticks
    - event range   : high -> low on the last hit bar, in ticks
    - the gate inputs, so a reader can see WHY a bar qualified or did not

Market direction, continuation, fade and aftermath are DELIBERATELY ABSENT.
They are separate questions that need their own definitions and their own
denominators; guessing them inside this file is what produced the 23-minute
error in the first place.

OUTPUT
------
findings/0716_spike_event.json — consumed by render_tools_report.py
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
OUT = (HERE.parent / "findings") / "0716_spike_event.json"

DB = str(_paths.REPLAY_DB)

#: mirrors event_french_market_v4.py. Kept here so the two cannot drift.
WIN_START = "07:16:00"
WIN_END = "07:19:00"
BODY_PCT_MAX = 0.40
VOL_RATIO_MIN = 1.30
WICK_MIN_TICKS = 4.0


def fetch_15s(conn, date: str, lo: str, hi: str) -> list[tuple]:
    """15-second bars in [lo, hi) for one UTC date. Half-open."""
    return conn.execute(
        "SELECT CAST(bucket AS VARCHAR) ts, open, high, low, close, volume "
        "FROM bars_15sec WHERE instrument = 'NQ' "
        "AND CAST(bucket AS DATE) = ? "
        "AND CAST(bucket AS VARCHAR) >= ? AND CAST(bucket AS VARCHAR) < ? "
        "ORDER BY bucket", [date, f"{date} {lo}", f"{date} {hi}"]).fetchall()


def seconds(ts: str) -> int:
    """'2026-09-15 07:18:30' -> seconds-of-day. Never a cross-date offset."""
    m = re.search(r"(\d{2}):(\d{2}):(\d{2})", str(ts))
    if not m:
        raise ValueError(f"unparseable timestamp: {ts!r}")
    h, mi, s = (int(g) for g in m.groups())
    return h * 3600 + mi * 60 + s


def qualifies(bar: tuple, base_vol: float) -> dict:
    """The detector's gate, re-applied here so the inputs are publishable."""
    _, o, h, l, c, v = bar
    rng = h - l
    body_pct = abs(c - o) / max(rng, 0.01)
    vol_ratio = v / max(base_vol, 1.0)
    wick_up = (h - max(o, c)) / 0.25
    ok = (body_pct <= BODY_PCT_MAX
          and vol_ratio >= VOL_RATIO_MIN
          and wick_up >= WICK_MIN_TICKS)
    return {"ts": bar[0], "body_pct": round(body_pct, 2),
            "vol_ratio": round(vol_ratio, 2), "wick_up_ticks": round(wick_up, 1),
            "range_ticks": round(rng / 0.25, 1), "qualifies": ok}


def measure() -> dict:
    import duckdb

    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    rows = snap["tools"]["pre_london"]["per_session"]

    conn = duckdb.connect(DB, read_only=True)
    try:
        per_session = []
        for date in sorted(rows):
            base = rows[date].get("resistance_base_vol")
            tag = fetch_15s(conn, date, WIN_START, WIN_END)
            if not tag or not base:
                continue
            bars = [qualifies(b, base) for b in tag]
            hits = [b for b in bars if b["qualifies"]]
            rec = {
                "date": date,
                "phase": rows[date].get("phase"),
                "base_vol": base,
                "bars_scanned": len(bars),
                "hits": len(hits),
                "tagged": bool(hits),
            }
            if hits:
                first, last = hits[0], hits[-1]
                # event length: first hit -> last hit. Cannot exceed the window.
                rec["event_length_s"] = seconds(last["ts"]) - seconds(first["ts"])
                rec["first_hit"] = first["ts"].split(" ")[1]
                rec["last_hit"] = last["ts"].split(" ")[1]
                # the rejection itself, on the last hit bar
                rec["event_wick_ticks"] = last["wick_up_ticks"]
                rec["event_range_ticks"] = last["range_ticks"]
                rec["event_vol_ratio"] = last["vol_ratio"]
                rec["event_body_pct"] = last["body_pct"]
            # publish the gate inputs for the loudest bar, hit or not, so a
            # silent session can be audited rather than taken on trust
            loud = max(bars, key=lambda b: b["vol_ratio"]) if bars else None
            if loud:
                rec["loudest"] = {k: loud[k] for k in
                                  ("ts", "body_pct", "vol_ratio", "wick_up_ticks",
                                   "range_ticks", "qualifies")}
            per_session.append(rec)
    finally:
        conn.close()

    tagged = [r for r in per_session if r["tagged"]]

    def dist(vals):
        if not vals:
            return None
        return {"n": len(vals), "min": min(vals), "max": max(vals),
                "median": round(st.median(vals), 2),
                "mean": round(st.mean(vals), 2)}

    return {
        "event": "07:16-07:19 spike event",
        "window_utc": f"{WIN_START}-{WIN_END}",
        "window_bars": 12,
        "definition": {
            "gate": "body_pct <= 0.40 AND vol_ratio >= 1.30 AND wick_up >= 4.0t",
            "body_pct_max": BODY_PCT_MAX,
            "vol_ratio_min": VOL_RATIO_MIN,
            "wick_min_ticks": WICK_MIN_TICKS,
            "baseline": "trailing average volume over 07:11-07:16",
        },
        "scope": "EVENT PERIMETER ONLY. Market direction, continuation, fade "
                 "and aftermath are deliberately not measured here.",
        "sessions_scanned": len(per_session),
        "sessions_tagged": len(tagged),
        "sessions_with_no_tag": len(per_session) - len(tagged),
        "hit_counts": dist([r["hits"] for r in tagged]),
        "event_length_seconds": dist([r["event_length_s"] for r in tagged]),
        "event_wick_ticks": dist([r["event_wick_ticks"] for r in tagged]),
        "event_range_ticks": dist([r["event_range_ticks"] for r in tagged]),
        "per_session": per_session,
    }


def main() -> int:
    data = measure()
    OUT.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tag = data["sessions_tagged"]
    el = data["event_length_seconds"]
    ew = data["event_wick_ticks"]
    print(f"wrote {OUT.name}")
    print(f"tagged {tag}/{data['sessions_scanned']} sessions")
    if el:
        print(f"event length  : median {el['median']}s "
              f"(min {el['min']}s, max {el['max']}s)")
        print(f"event wick: median {ew['median']}t "
              f"(min {ew['min']}t, max {ew['max']}t)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())