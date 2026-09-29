"""Post-event leg sequence for 11:00-11:27 — the basic UP/DOWN read.

The user can count bars on a chart even without timestamps, so the primary
output is deliberately crude: **the ordered sequence of UP and DOWN swings
after the event, with their durations.** Accuracy of that sequence is what gets
checked first; richer metrics are added only after it is confirmed.

GROUND TRUTH USED (Aug-18, read off the chart by the user):
    D(3) U(2) D(5) U(1) D(8-10) U(1) D(to 11:26)
i.e. the market alternates, each rally is rejected, and it keeps falling to
11:26. The pattern is the ALTERNATION and the fact that every counter-move
fails, not the exact bar counts -- the chart only labels every 10 minutes.

HOW A SWING IS MEASURED
-----------------------
A swing is a change in the direction of the running close-to-close extreme,
using the same pivot logic as `shared/zigzag.py` but with a much smaller
threshold, because a 3-bar move is the unit of interest here. The threshold is
expressed as a FRACTION OF THE PRE-11:00 RANGE, so it scales itself: a quiet
day and a volatile day get the same number of swings, not the same point count.
"""
from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path
from typing import Any, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from shared.event_phase import FLOW_LO, FLOW_HI, decompose  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
EVENT = 660        # 11:00
POST_LO = 661      # 11:01
POST_HI = 687      # 11:27 inclusive-ish; the user's reading ends at 11:26


def _m(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def _win(bars, lo, hi):
    return [b for b in bars if lo <= _m(b[0]) < hi]


def swings(bars: Sequence[Sequence[Any]], thresh: float) -> list[dict[str, Any]]:
    """Ordered direction changes of the running close, minimum size `thresh`.

    Returns legs measured pivot-to-pivot, chronologically, where each leg's
    direction is the direction price travelled to reach its terminating pivot.
    """
    if len(bars) < 2:
        return []
    out: list[dict[str, Any]] = []
    direction = 1 if bars[-1][4] >= bars[0][4] else -1
    ext = bars[0][4]
    ext_i = 0
    for i in range(1, len(bars)):
        c = bars[i][4]
        if direction > 0:
            if c <= ext - thresh:
                out.append({"end": ext, "end_i": ext_i, "start_i": 0 if not out else out[-1]["end_i"],
                            "direction": "UP", "bars": ext_i - (0 if not out else out[-1]["end_i"])})
                direction, ext, ext_i = -1, c, i
                continue
            if c > ext:
                ext, ext_i = c, i
        else:
            if c >= ext + thresh:
                out.append({"end": ext, "end_i": ext_i, "start_i": 0 if not out else out[-1]["end_i"],
                            "direction": "DOWN", "bars": ext_i - (0 if not out else out[-1]["end_i"])})
                direction, ext, ext_i = 1, c, i
                continue
            if c < ext:
                ext, ext_i = c, i
    # final leg
    start = 0 if not out else out[-1]["end_i"]
    out.append({"end": ext, "end_i": ext_i, "start_i": start,
                "direction": "UP" if direction > 0 else "DOWN",
                "bars": ext_i - start, "is_last": True})
    return out


def sequence_for(bars: Sequence[Sequence[Any]], frac: float,
                 pre_range_pts: float) -> dict[str, Any]:
    """Build the UP/DOWN read for one session."""
    post = _win(bars, POST_LO, POST_HI)
    if len(post) < 3:
        return {"status": "INSUFFICIENT_DATA"}
    thresh = frac * pre_range_pts
    legs = swings(post, thresh)
    # Two guards, both needed -- the first version of this report emitted
    # zero-bar legs ("D0") and adjacent legs in the SAME direction ("D6 D4"),
    # neither of which is a swing.
    #
    #  1. drop zero-length legs
    #  2. merge adjacent same-direction legs -- a pivot walk that reverses and
    #     immediately re-reverses has produced one move described twice
    #  3. fold single-bar legs into their neighbour, since a 1-bar wiggle is not
    #     a push or a rejection
    cleaned = [l for l in legs if l["bars"] > 0]
    merged: list[dict[str, Any]] = []
    for leg in cleaned:
        if merged and merged[-1]["direction"] == leg["direction"]:
            merged[-1]["bars"] += leg["bars"]
            merged[-1]["end_i"] = leg["end_i"]
            continue
        merged.append(dict(leg))
    # Fold single-bar legs FORWARD into the following leg, never backward.
    # Folding backward merged a 1-bar UP into the DOWN before it, which then
    # collided with the next DOWN and manufactured a "D6 D4" pair. A 1-bar
    # wiggle is noise, and the swing that ends at it belongs to the move that
    # follows.
    out: list[dict[str, Any]] = []
    i = 0
    while i < len(merged):
        leg = merged[i]
        if leg["bars"] <= 1 and i + 1 < len(merged):
            nxt = dict(merged[i + 1])
            nxt["bars"] += leg["bars"]
            nxt["end_i"] = leg["end_i"] if False else nxt["end_i"]
            out.append(nxt)
            i += 2
            continue
        out.append(dict(leg))
        i += 1
    merged = out
    code = " ".join(
        f"{'U' if l['direction'] == 'UP' else 'D'}{l['bars']}" for l in merged)
    ups = [l for l in merged if l["direction"] == "UP"]
    dns = [l for l in merged if l["direction"] == "DOWN"]
    return {
        "status": "OK",
        "sequence": code,
        "legs": len(merged),
        "up_legs": len(ups),
        "down_legs": len(dns),
        "ends": merged[-1]["direction"] if merged else None,
        "longest_up": max((l["bars"] for l in ups), default=0),
        "longest_down": max((l["bars"] for l in dns), default=0),
        "down_excursion_pts": round(
            min(b[3] for b in post) - post[0][4], 2),
        "up_excursion_pts": round(
            max(b[2] for b in post) - post[0][4], 2),
        "net_pts": round(post[-1][4] - post[0][4], 2),
        "thresh_pts": round(thresh, 2),
        "denominator": len(post),
        "detail": [{"dir": l["direction"], "bars": l["bars"],
                    "end": _hhmm(post[l["end_i"]][0])} for l in merged],
    }


def _hhmm(ts: Any) -> str:
    return ts.strftime("%H:%M")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frac", type=float, default=0.12,
                    help="swing threshold as a fraction of the pre-11:00 range")
    ap.add_argument("--out", default=str(HERE / "reports" / "post_event_sequence.md"))
    args = ap.parse_args()

    con = duckdb.connect(DB, read_only=True)
    days = [str(r[0]) for r in con.execute(
        """SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min
           WHERE instrument='NQ' AND EXTRACT(hour FROM bucket)=11 ORDER BY 1""").fetchall()]

    rows = []
    for d in days:
        bars = con.execute(
            f"""SELECT bucket,open,high,low,close,volume FROM bars_1min
                WHERE instrument='NQ' AND CAST(bucket AS DATE)=DATE '{d}'
                  AND bucket>=CAST('{d} 10:40:00' AS TIMESTAMP)
                  AND bucket< CAST('{d} 12:00:00' AS TIMESTAMP)
                ORDER BY bucket""").fetchall()
        if not bars:
            continue
        ph = decompose(bars)
        if ph["status"] != "OK":
            rows.append({"date": d, "seq": {"status": ph["status"]}, "ph": ph})
            continue
        seq = sequence_for(bars, args.frac, ph["normalizer"]["value"])
        rows.append({"date": d, "seq": seq, "ph": ph})
    con.close()

    ok = [r for r in rows if r["seq"].get("status") == "OK"]
    L: list[str] = []
    add = L.append
    add("# Post-event UP/DOWN sequence — 11:01 to 11:27")
    add("")
    add(f"**{len(ok)} of {len(rows)} sessions · NQ · swing threshold "
        f"{args.frac:g} x the pre-11:00 range**")
    add("")
    add("This is the deliberately basic read: the ordered UP/DOWN swings after "
        "the 11:00 event, with bar counts. Check it against the chart first; "
        "richer metrics come only after this is confirmed.")
    add("")
    add("Notation: `D3 U2 D5 U1 D9` = 3 bars down, 2 up, 5 down, 1 up, 9 down.")
    add("")

    add("## The sequence per day")
    add("")
    add("| Date | Sequence | legs | U/D | ends | longest U | longest D | net |")
    add("|---|---|---:|---|---|---:|---:|---:|")
    for r in rows:
        s = r["seq"]
        if s.get("status") != "OK":
            add(f"| {r['date']} | _{s.get('status')}_ | | | | | | |")
            continue
        add(f"| {r['date']} | `{s['sequence']}` | {s['legs']} | "
            f"{s['up_legs']}/{s['down_legs']} | {s['ends']} | "
            f"{s['longest_up']} | {s['longest_down']} | {s['net_pts']:+.1f} |")
    add("")

    if ok:
        add("## Distribution")
        add("")
        legs = sorted(r["seq"]["legs"] for r in ok)
        ends: dict[str, int] = {}
        for r in ok:
            e = r["seq"]["ends"]
            ends[e] = ends.get(e, 0) + 1
        add(f"| Measure | Value |")
        add(f"|---|---|")
        add(f"| median legs/session | {statistics.median(legs):g} |")
        add(f"| min / max legs | {legs[0]} / {legs[-1]} |")
        add(f"| ends DOWN | {ends.get('DOWN', 0)}/{len(ok)} |")
        add(f"| ends UP | {ends.get('UP', 0)}/{len(ok)} |")
        alt = sum(1 for r in ok
                  if all(a["dir"] != b["dir"] for a, b in
                         zip(r["seq"]["detail"], r["seq"]["detail"][1:])))
        add(f"| fully alternating | {alt}/{len(ok)} |")
        add("")

    add("## Aug-18 detail — the ground truth")
    add("")
    add("You read, from the chart: **D(3) U(2) D(5) U(1) D(8-10) U(1) D(to 11:26)**")
    add("")
    add("The structural content of that reading is: alternates, every counter-move "
        "is rejected, and it keeps falling to 11:26. The exact bar counts cannot be "
        "checked because the chart only labels every 10 minutes.")
    add("")
    r18 = next((r for r in rows if r["date"] == "2026-08-18"), None)
    if r18 and r18["seq"].get("status") == "OK":
        s = r18["seq"]
        add(f"Detector says: `{s['sequence']}` — {s['legs']} legs, "
            f"ends {s['ends']}, {s['down_legs']} down vs {s['up_legs']} up.")
        add("")
        add("| leg | direction | bars | ends at |")
        add("|---:|---|---:|---|")
        for i, d in enumerate(s["detail"], 1):
            add(f"| {i} | {d['dir']} | {d['bars']} | {d['end']} |")
        add("")
        add(f"Net 11:01→11:27: {s['net_pts']:+.1f}pt. Down excursion "
            f"{s['down_excursion_pts']:+.1f}pt, up excursion "
            f"{s['up_excursion_pts']:+.1f}pt.")
        add("")
        add("**Read this against the chart and tell me if the alternation and the "
            "end direction are right.** The bar counts are expected to differ.")
    add("")

    add("## Threshold sensitivity")
    add("")
    add("The swing threshold is a fraction of the pre-11:00 range, so it scales "
        "with the day. Lower fractions find more, smaller swings.")
    add("")
    add("| frac | median legs | min | max |")
    add("|---:|---:|---:|---:|")
    con2 = duckdb.connect(DB, read_only=True)
    cache: dict[str, list] = {}
    for r in rows:
        if r["ph"].get("status") != "OK":
            continue
        bars = con2.execute(
            f"""SELECT bucket,open,high,low,close,volume FROM bars_1min
                WHERE instrument='NQ' AND CAST(bucket AS DATE)=DATE '{r['date']}'
                  AND bucket>=CAST('{r['date']} 11:00:00' AS TIMESTAMP)
                  AND bucket< CAST('{r['date']} 12:00:00' AS TIMESTAMP)
                ORDER BY bucket""").fetchall()
        if bars:
            cache[r["date"]] = (bars, r["ph"]["normalizer"]["value"])
    con2.close()
    for frac in (0.06, 0.09, 0.12, 0.18, 0.25):
        counts = []
        for bars, rng in cache.values():
            s = sequence_for(bars, frac, rng)
            if s.get("status") == "OK":
                counts.append(s["legs"])
        c = sorted(counts)
        if c:
            add(f"| {frac:g} | {statistics.median(c):g} | {c[0]} | {c[-1]} |")
    add("")

    add("## What to check")
    add("")
    add("1. Does the day-to-day sequence resemble what you see on the chart?")
    add("2. For Aug-18 specifically: does it alternate, and does it end DOWN at 11:26?")
    add("3. Are the swing boundaries in the right places, even if the counts differ?")
    add("4. Is the swing threshold producing too many tiny legs or too few big ones?")
    add("")

    out = Path(args.out)
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"written: {out}")
    print(f"sessions: {len(ok)}/{len(rows)}")
    for r in ok[:6]:
        print(f"  {r['date']}: {r['seq']['sequence']}  (ends {r['seq']['ends']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
