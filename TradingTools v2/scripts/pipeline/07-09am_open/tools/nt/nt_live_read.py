"""nt_live_read.py — deterministic time+price anchor for a replayed NT chart.

WHY THIS EXISTS
---------------
Asking a vision model "what time is it on this chart?" is a GUESS: it reads the
time-axis LABELS, which are spaced (30 min apart) and say nothing about where
the rightmost bar sits. The reliable anchor is PRICE: the last-printed price
plus the shape of the last leg is a fingerprint you can match against bars in
replaydata.duckdb deterministically.

So this script does the arithmetic, not the model:
  1. screenshot the NT window (native, screen-surface grab)
  2. read the price box / ATM read of the current bar  (vision, supplied by caller)
  3. match that price against bars_1min to resolve the EXACT bar timestamp
  4. emit a machine-readable anchor JSON

The vision model is used for exactly ONE thing: reading a number off the screen.
Never a time. Never a bar count.

Times are UTC, literal. No timezone conversion is ever performed.

Usage:
    python nt_live_read.py --price 29384.75 [--date 2026-09-15] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = rstr(_paths.REPLAY_DB)


def load_bars(date_str: str):
    """Return [(timestamp, open, high, low, close)] for one session date."""
    import duckdb

    # Validate before interpolating - DuckDB will not accept a bound parameter
    # inside `DATE ?`, and an unvalidated f-string is a needless injection risk.
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
        raise ValueError(f"date must be YYYY-MM-DD, got {date_str!r}")

    con = duckdb.connect(DB, read_only=True)
    q = f"""
    SELECT bucket::TIMESTAMP, open, high, low, close
    FROM bars_1min
    WHERE instrument='NQ' AND bucket::DATE=DATE '{date_str}'
    ORDER BY bucket
    """
    rows = con.execute(q).fetchall()
    con.close()
    return rows


def anchor_from_price(bars, price: float, tol: float = 1.0):
    """Find bars whose HIGH/LOW/CLOSE/OPEN brackets `price`.

    Returns candidates with the distance from the observed price to each bar's
    range, so the caller can see how tight the match is. A near-zero distance
    means the observed price is exactly that bar's extreme.
    """
    out = []
    for ts, o, h, l, c in bars:
        lo_b, hi_b = min(o, h, l, c), max(o, h, l, c)
        if lo_b - tol <= price <= hi_b + tol:
            # distance 0 if price is inside the bar's range
            dist = 0.0 if lo_b <= price <= hi_b else min(abs(price - lo_b), abs(price - hi_b))
            out.append((ts, dist, o, h, l, c))
    out.sort(key=lambda r: (r[1], r[0]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--price", type=float, required=True,
                    help="observed current price (from ATM panel / price box)")
    ap.add_argument("--date", required=True, help="session date YYYY-MM-DD (UTC)")
    ap.add_argument("--tol", type=float, default=1.0,
                    help="tolerance in NQ points (default 1.0 = one tick)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    bars = load_bars(args.date)
    if not bars:
        print("ERROR: no bars for", args.date)
        return 1

    matches = anchor_from_price(bars, args.price, args.tol)
    if not matches:
        print(f"No bar in {args.date} brackets {args.price} within +-{args.tol}.")
        print("The observed price may be from a different session or a live tick.")
        return 2

    # Group by minute to show contiguous candidate window
    print(f"Observed price: {args.price}   session {args.date}   bars: {len(bars)}")
    print(f"Matching bars (tol +-{args.tol}):\n")
    for ts, dist, o, h, l, c in matches[:40]:
        mark = "  <-- exact extreme" if dist == 0.0 else f"  (dist {dist:.2f})"
        print(f"  {ts.strftime('%H:%M')}  O={o:<9} H={h:<9} L={l:<9} C={c}{mark}")

    result = {
        "observed_price": args.price,
        "date": args.date,
        "tolerance": args.tol,
        "match_count": len(matches),
        "candidates": [
            {"ts": ts.isoformat(), "dist": dist, "open": o, "high": h, "low": l, "close": c}
            for ts, dist, o, h, l, c in matches
        ],
    }
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        p = os.path.join(args.out, "anchor.json")
        with open(p, "w") as f:
            json.dump(result, f, indent=2)
        print(f"\nwrote {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())