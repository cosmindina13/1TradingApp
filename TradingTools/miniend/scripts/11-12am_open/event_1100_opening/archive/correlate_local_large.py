"""Stage 1 + Stage 2 precursor measurement, and local-vs-large correlation.

Stage 1 (from what_i_noticed.md): segment the pre-event period 10:40-11:00 into
its directional legs, so a script can describe "DOWN, then UP, then the event"
rather than one net number. FLAT must be an option: the user noted the market is
frequently flat there.

Stage 2: measure time-avg / typical duration of each precursor leg, and count
low-participation days (everything reads FLAT) and over-eratic days (very wide
range in a short window) — the two failure modes the user named.

Stage 3 is deliberately NOT implemented. Percent-of-movement and volume-share
arithmetic needs a validated stage 1/2 first, per the user's instruction.

    python correlate_local_large.py
    python correlate_local_large.py --instrument NQ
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

from shared.trend import TrendConfig, measure_hours, persistence, rollup  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
FETCH_LO, FETCH_HI = "05:00:00", "13:00:00"
TARGET_HOUR = 11
PRECURSOR_LO, PRECURSOR_HI = 640, 660      # 10:40 - 11:00


def fetch(con, date: str, instrument: str) -> list[tuple]:
    return con.execute(
        f"""SELECT bucket, open, high, low, close, volume FROM bars_1min
            WHERE instrument = '{instrument}'
              AND CAST(bucket AS DATE) = DATE '{date}'
              AND bucket >= CAST('{date} {FETCH_LO}' AS TIMESTAMP)
              AND bucket <  CAST('{date} {FETCH_HI}' AS TIMESTAMP)
            ORDER BY bucket"""
    ).fetchall()


def _m(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def window(bars: Sequence[tuple], lo: int, hi: int) -> list[tuple]:
    return [b for b in bars if lo <= _m(b[0]) < hi]


# ---------------------------------------------------------------------------
# Stage 1 - precursor segmentation
# ---------------------------------------------------------------------------
def stage1_precursor(bars: Sequence[tuple], flat_pts: float = 10.0,
                     min_leg_pts: float = 10.0,
                     min_seg_minutes: int = 2) -> dict[str, Any]:
    """Split 10:40-11:00 into alternating directional segments.

    A flat stretch (|net| under `flat_pts`) is labelled FLAT rather than being
    forced up or down, because the user explicitly asked for FLAT as an option:
    "from 10:50 price was mostly flat".

    Two guards stop the window shattering into a dozen micro-segments, which is
    what a naive threshold produced (Aug-18 gave 11 segments against a human
    reading of 3):

      min_seg_minutes  a segment shorter than this is merged into its neighbour,
                       so a 1-minute wiggle does not become its own "move".
      min_leg_pts      sub-threshold excursions are absorbed rather than
                       recorded, and only segments surviving both guards are
                       returned.

    The window is 20 minutes, so a typical human reading of "two or three moves"
    implies segments of roughly 5-10 minutes. 2 minutes is the floor below which
    a segment is noise, not structure.
    """
    seg = window(bars, PRECURSOR_LO, PRECURSOR_HI)
    if len(seg) < 5:
        return {"status": "INSUFFICIENT_DATA", "segments": [], "denominator": 0}

    raw: list[dict[str, Any]] = []
    anchor = seg[0][4]
    anchor_t = seg[0][0]
    direction = 0
    for b in seg[1:]:
        d = b[4] - anchor
        new_dir = 0 if abs(d) <= flat_pts else (1 if d > 0 else -1)
        if new_dir != direction:
            raw.append({
                "start": anchor_t.strftime("%H:%M"),
                "end": b[0].strftime("%H:%M"),
                "start_min": _m(anchor_t),
                "end_min": _m(b[0]),
                "direction": {1: "UP", -1: "DOWN", 0: "FLAT"}[direction],
                "net_pts": round(d, 2),
            })
            anchor, anchor_t = b[4], b[0]
            direction = new_dir
    last = seg[-1]
    raw.append({
        "start": anchor_t.strftime("%H:%M"),
        "end": last[0].strftime("%H:%M"),
        "start_min": _m(anchor_t),
        "end_min": _m(last[0]),
        "direction": {1: "UP", -1: "DOWN", 0: "FLAT"}[direction],
        "net_pts": round(last[4] - anchor, 2),
    })

    # Merge away micro-segments: fold any run shorter than min_seg_minutes into
    # the following segment, keeping the larger absolute move's direction.
    merged: list[dict[str, Any]] = []
    i = 0
    while i < len(raw):
        cur = raw[i]
        j = i
        while j + 1 < len(raw) and _seg_dur(raw, j) < min_seg_minutes:
            j += 1
        if j > i:
            nxt = raw[j]
            keep = nxt if abs(nxt["net_pts"]) >= abs(cur["net_pts"]) else cur
            merged.append({
                "start": cur["start"], "end": nxt["end"],
                "start_min": cur["start_min"], "end_min": nxt["end_min"],
                "direction": keep["direction"],
                "net_pts": round(cur["net_pts"] + nxt["net_pts"], 2),
            })
            i = j + 1
        else:
            merged.append(cur)
            i += 1

    # Drop segments too small to be a move, keeping FLAT as a valid state.
    kept = [s for s in merged
            if s["direction"] == "FLAT" or abs(s["net_pts"]) >= min_leg_pts]
    if not kept:
        kept = [max(merged, key=lambda s: abs(s["net_pts"]))] if merged else []

    net = seg[-1][4] - seg[0][4]
    # Direction is the SIGN OF THE NET MOVE, not the first segment's direction.
    # Taking the first segment made Aug-18 report DOWN while the net was +15.8pt.
    net_dir = "FLAT" if abs(net) <= flat_pts else ("UP" if net > 0 else "DOWN")
    return {
        "status": "OK",
        "segments": [{k: v for k, v in s.items()
                      if k not in ("start_min", "end_min")} for s in kept],
        "net_direction": net_dir,
        "net_pts": round(net, 2),
        "segment_count": len(kept),
        "raw_segment_count": len(raw),
        "denominator": len(seg),
        "cfg": {"flat_pts": flat_pts, "min_leg_pts": min_leg_pts,
                "min_seg_minutes": min_seg_minutes, "status": "unvalidated"},
    }


def _seg_dur(segs: Sequence[dict[str, Any]], j: int) -> int:
    """Duration in minutes of segment j, using the next segment's start."""
    if j + 1 < len(segs):
        return segs[j + 1]["start_min"] - segs[j]["start_min"]
    return 0


# ---------------------------------------------------------------------------
# Stage 2 - durations, participation, volatility regime
# ---------------------------------------------------------------------------
def stage2_profile(bars: Sequence[tuple], st1: dict[str, Any]) -> dict[str, Any]:
    """Typical leg duration, participation level, and window volatility.

    The two failure modes the user named are measured explicitly rather than
    left to the reader:
      low participation  -> net so small everything is FLAT
      over-eratic       -> range far larger than the net, i.e. thrashing
    """
    seg = window(bars, PRECURSOR_LO, PRECURSOR_HI)
    if len(seg) < 5:
        return {"status": "INSUFFICIENT_DATA"}
    net = seg[-1][4] - seg[0][4]
    rng = max(b[2] for b in seg) - min(b[3] for b in seg)
    path = sum(b[2] - b[3] for b in seg)
    eff = abs(net) / rng if rng > 0 else 0.0

    durs = []
    segs = st1.get("segments", [])
    for a, b in zip(segs, segs[1:]):
        d = _mins(b["end"]) - _mins(a["start"])
        if d > 0:
            durs.append(d)

    bars_with_vol = sum(1 for b in seg if b[5] > 0)
    return {
        "status": "OK",
        "net_pts": round(net, 2),
        "range_pts": round(rng, 2),
        "path_pts": round(path, 2),
        "efficiency": round(eff, 3),
        "segment_count": len(segs),
        "typical_segment_min": statistics.median(durs) if durs else None,
        "segment_durations": durs,
        "participation": "LOW" if abs(net) < 5 else "NORMAL",
        "regime": ("THRASHING" if eff < 0.25 and rng > 0
                   else "TRENDING" if eff > 0.6 else "MIXED"),
        "bars_with_volume": bars_with_vol,
        "denominator": len(seg),
    }


def _mins(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--instrument", default="NQ")
    ap.add_argument("--flat-pts", type=float, default=10.0)
    ap.add_argument("--min-leg-pts", type=float, default=10.0)
    ap.add_argument("--min-seg-minutes", type=int, default=2)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    con = duckdb.connect(DB, read_only=True)
    days = [str(r[0]) for r in con.execute(
        f"""SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min
            WHERE instrument = ? AND EXTRACT(hour FROM bucket) = ?
            ORDER BY 1""", [args.instrument, TARGET_HOUR]).fetchall()]

    rows: list[dict[str, Any]] = []
    for d in days:
        bars = fetch(con, d, args.instrument)
        if not bars:
            print(f"{d}: no data")
            continue
        s1 = stage1_precursor(bars, args.flat_pts, args.min_leg_pts,
                              args.min_seg_minutes)
        s2 = stage2_profile(bars, s1)
        hours = measure_hours(bars, TrendConfig(hours=tuple(range(6, 14))))
        hour11 = next((h for h in hours if h["hour"] == TARGET_HOUR), {})
        hour12 = next((h for h in hours if h["hour"] == TARGET_HOUR + 1), {})
        rows.append({
            "date": d, "s1": s1, "s2": s2, "hours": hours,
            "persistence": persistence(hours),
            "h11": hour11, "h12": hour12,
            "rollup": rollup(hours),
        })
    con.close()

    if not rows:
        print("no sessions")
        return 1
    n = len(rows)

    L: list[str] = []
    add = L.append
    add(f"# Local vs large correlation — stage 1 & 2 prototype")
    add("")
    add(f"**{args.instrument} · {n} sessions · precursor window 10:40–11:00 · "
        f"all times UTC**")
    add("")
    add("**Stage 3 is intentionally absent.** Percent-of-movement and volume-share "
        "arithmetic is deferred until stage 1/2 is validated, per instruction.")
    add("")
    add("All thresholds are first estimates (`status: unvalidated`).")
    add("")

    add("## A. Hourly trend — the reusable feature")
    add("")
    add("Instrument-agnostic. Bands: FLAT < 5 pt, LOW < 20, MEDIUM < 50, "
        "STRONG above. `scale_pts` in `TrendConfig` ports these to another "
        "instrument as a multiplier.")
    add("")
    add("| Date | 6-7 | 7-8 | 8-9 | 9-10 | 10-11 | **11-12** | 12-13 |")
    add("|---|---|---|---|---|---|---|---|")
    for r in rows:
        cells = []
        for h in range(6, 14):
            rec = next((x for x in r["hours"] if x["hour"] == h), {})
            lab = rec.get("label") or rec.get("strength") or "-"
            if h == TARGET_HOUR:
                lab = f"**{lab}**"
            cells.append(lab)
        add(f"| {r['date']} | " + " | ".join(cells) + " |")
    add("")

    allb: dict[str, int] = {}
    alld: dict[str, int] = {}
    for r in rows:
        for k, v in r["rollup"]["bands"].items():
            allb[k] = allb.get(k, 0) + v
        for k, v in r["rollup"]["directions"].items():
            alld[k] = alld.get(k, 0) + v
    tot = sum(allb.values())
    add("Hourly strength distribution across all measured hours:")
    add("")
    add("| Band | Count | Rate |")
    add("|---|---:|---:|")
    for k in ("STRONG", "MEDIUM", "LOW", "FLAT"):
        if allb.get(k):
            add(f"| {k} | {allb[k]} | {100 * allb[k] / tot:.0f}% |")
    add(f"| **total** | **{tot}** | |")
    add("")
    add(f"Hourly direction: " + ", ".join(
        f"{k} {v} ({100 * v / tot:.0f}%)" for k, v in sorted(alld.items())) + ".")
    add("")

    add("### Direction persistence — does momentum carry hour to hour?")
    add("")
    p = persistence([h for r in rows for h in r["hours"]])
    add(f"- Same direction in consecutive hours: **{p['same_direction']}/{p['pairs']} "
        f"= {p['rate_pct']}%**")
    add(f"- Denominator: {p['pairs']} consecutive pairs. {p['denominator_note']}.")
    add("")
    add("A rate near 50% means hours are independent and a trend label carries no "
        "information forward. Above 50% it does.")
    add("")

    add("## B. Correlation 1 — precursor direction vs the 11:00 hour")
    add("")
    add("The user's claim: the market's direction *before* 11:00 predicts the hour.")
    add("")
    rowsC = []
    for r in rows:
        s1 = r["s1"]
        h11 = r["h11"]
        if s1.get("status") != "OK" or h11.get("net_pts") is None:
            continue
        if s1["net_direction"] == "FLAT" or h11["direction"] == "FLAT":
            continue
        rowsC.append((r["date"], s1["net_direction"], h11["direction"],
                      s1["net_pts"], h11["net_pts"]))
    same = sum(1 for _, a, b, _, _ in rowsC if a == b)
    add("| Date | precursor 10:40-11:00 | hour 11:00-12:00 | match |")
    add("|---|---|---|---|")
    for d, a, b, pa, pb in rowsC:
        add(f"| {d} | {a} {pa:+.1f} | {b} {pb:+.1f} | "
            f"{'**yes**' if a == b else 'no'} |")
    add("")
    add(f"**Same direction: {same}/{len(rowsC)} = {100 * same / len(rowsC):.0f}%** "
        f"(chance 50%, FLAT days excluded, denominator shown).")
    add("")

    add("## C. Correlation 2 — 11:00 hour vs the 12:00 hour")
    add("")
    rowsD = []
    for r in rows:
        h11, h12 = r["h11"], r["h12"]
        if h11.get("direction") in (None, "FLAT") or h12.get("direction") in (None, "FLAT"):
            continue
        rowsD.append((r["date"], h11["direction"], h12["direction"],
                      h11["net_pts"], h12["net_pts"]))
    same2 = sum(1 for _, a, b, _, _ in rowsD if a == b)
    add("| Date | 11-12 | 12-13 | match |")
    add("|---|---|---|---|")
    for d, a, b, pa, pb in rowsD:
        add(f"| {d} | {a} {pa:+.1f} | {b} {pb:+.1f} | "
            f"{'**yes**' if a == b else 'no'} |")
    add("")
    add(f"**Same direction: {same2}/{len(rowsD)} = {100 * same2 / len(rowsD):.0f}%**")
    add("")

    add("## D. Stage 1 — precursor segments per day")
    add("")
    add("| Date | segments | (raw) | net dir | net pts | pattern |")
    add("|---|---:|---:|---|---:|---|")
    for r in rows:
        s1 = r["s1"]
        if s1.get("status") != "OK":
            add(f"| {r['date']} | - | - | - | - | {s1.get('status')} |")
            continue
        pat = " -> ".join(f"{x['direction'][:1]}" for x in s1["segments"])
        add(f"| {r['date']} | {s1['segment_count']} | {s1.get('raw_segment_count')} | "
            f"{s1['net_direction']} | {s1['net_pts']:+.1f} | {pat} |")
    add("")
    add("Pattern key: U=up, D=down, F=flat. The `(raw)` column is the count "
        "before micro-segments were merged, so the guard's effect is visible "
        "rather than hidden.")
    add("")
    add("The user's Aug-18 reading was D-U-D: 10:40-10:50 down, 10:50-11:00 up, "
        "11:00-11:05 down. Compare against that row.")
    add("")

    add("## E. Stage 2 — duration, participation, regime")
    add("")
    add("| Date | typical seg (min) | efficiency | participation | regime | range |")
    add("|---|---:|---:|---|---|---:|")
    for r in rows:
        s2 = r["s2"]
        if s2.get("status") != "OK":
            add(f"| {r['date']} | - | - | - | {s2.get('status')} | - |")
            continue
        add(f"| {r['date']} | {s2['typical_segment_min']} | {s2['efficiency']} | "
            f"{s2['participation']} | {s2['regime']} | {s2['range_pts']:.1f} |")
    add("")
    parts: dict[str, int] = {}
    regs: dict[str, int] = {}
    for r in rows:
        if r["s2"].get("status") == "OK":
            parts[r["s2"]["participation"]] = parts.get(r["s2"]["participation"], 0) + 1
            regs[r["s2"]["regime"]] = regs.get(r["s2"]["regime"], 0) + 1
    add(f"Participation: " + ", ".join(f"{k} {v}/{n}" for k, v in sorted(parts.items())) + ".")
    add("")
    add(f"Regime: " + ", ".join(f"{k} {v}/{n}" for k, v in sorted(regs.items())) + ".")
    add("")

    add("## F. What this prototype can and cannot say")
    add("")
    add("**Can:** describe each hour's direction and strength, carry that label "
        "into any other section or instrument, segment the pre-11:00 window, and "
        "test whether local events line up with the larger day.")
    add("")
    add("**Cannot:** predict anything. n is small, thresholds are unvalidated, and "
        "every rate here is descriptive. No percentage of expected movement is "
        "computed anywhere in this file by design.")
    add("")

    out = Path(args.out) if args.out else HERE / "reports" / "local_vs_large.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"written: {out}")
    print(f"sessions: {n}")
    print(f"persistence: {p['same_direction']}/{p['pairs']} = {p['rate_pct']}%")
    if rowsC:
        print(f"precursor->hour11: {same}/{len(rowsC)} = {100 * same / len(rowsC):.0f}%")
    if rowsD:
        print(f"hour11->hour12: {same2}/{len(rowsD)} = {100 * same2 / len(rowsD):.0f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
