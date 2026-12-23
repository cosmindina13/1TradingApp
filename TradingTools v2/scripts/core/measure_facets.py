#!/usr/bin/env python3
"""Read-only CLI: measure facets A1..B4 for one trading session.

Reads perf.db (trades) and replaydata.duckdb (bars_1min, obv_mfi_1min) only.
Stdlib + sqlite3 + duckdb. Never writes to a DB; the only output is stdout and
the optional --out CSV.

Spec: .opencode/team/runs/20261219-0235-loop-p2p4/spec.md (Pinned design
decisions section) — every formula below is pinned exactly as stated there.
"""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

import duckdb

# Bootstrap the v2 root so `_paths` resolves (script lives at <root>/scripts/core/).
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _paths import PERF_DB, REPLAY_DB  # noqa: E402

TICK = 0.25  # NQ tick = 0.25 points -> ticks = points / 0.25 = points * 4

# Registry literals — copied verbatim from facet_query.py (the P1 source of
# truth). Do not "improve" or "fix" them: the spec mandates the exact literals,
# including A1.late which is always 1.
A1_WINDOW_CASE = (
    "CASE WHEN substr(entry_time,12,5) BETWEEN '07:00' AND '08:59' THEN '7-9am' "
    "WHEN substr(entry_time,12,5) BETWEEN '09:00' AND '09:59' THEN '9-10am' "
    "WHEN substr(entry_time,12,5) BETWEEN '10:00' AND '10:59' THEN '10-11am' "
    "WHEN substr(entry_time,12,5) BETWEEN '11:00' AND '11:59' THEN '11-12am' "
    "WHEN substr(entry_time,12,5) BETWEEN '12:00' AND '12:59' THEN '12-1pm' "
    "ELSE '13:00-14:30' END"
)
A1_LATE_CASE = (
    "CASE WHEN substr(entry_time,12,5) >= '00:30' OR substr(entry_time,12,5) < '14:30' "
    "THEN 1 ELSE 0 END"
)

# The pure functions below implement the same logic as A1_WINDOW_CASE /
# A1_LATE_CASE (BETWEEN is inclusive on both ends; string comparison on HH:MM).


def a1_window(hhmm: str) -> str:
    """A1.window: entry-time window label. Mirrors A1_WINDOW_CASE exactly."""
    if "07:00" <= hhmm <= "08:59":
        return "7-9am"
    if "09:00" <= hhmm <= "09:59":
        return "9-10am"
    if "10:00" <= hhmm <= "10:59":
        return "10-11am"
    if "11:00" <= hhmm <= "11:59":
        return "11-12am"
    if "12:00" <= hhmm <= "12:59":
        return "12-1pm"
    return "13:00-14:30"


def a1_late(hhmm: str) -> int:
    """A1.late: registry literal, preserved verbatim (always 1 — never "fixed").

    CASE WHEN substr(entry_time,12,5) >= '00:30' OR substr(entry_time,12,5) < '14:30'
    THEN 1 ELSE 0 END
    """
    if hhmm >= "00:30" or hhmm < "14:30":
        return 1
    return 0


def _sign(x) -> int:
    if x is None:
        return 0
    return (x > 0) - (x < 0)


def compute_a2(bars5: list[dict]) -> str:
    """A2.tempo over the 5-bar window (ascending).

    dir_i = sign(close_i - open_i); same_dir_count = max(#up, #down);
    avg_range_ticks = mean((high_i - low_i) * 4).
    chop if avg_range_ticks < 30; else trend-up / trend-down if
    same_dir_count >= 3 (direction = dominant); else mixed.
    < 5 bars -> '?'.
    """
    if len(bars5) < 5:
        return "?"
    up = sum(1 for b in bars5 if b["close"] > b["open"])
    down = sum(1 for b in bars5 if b["close"] < b["open"])
    same_dir_count = max(up, down)
    avg_range_ticks = sum((b["high"] - b["low"]) * 4 for b in bars5) / len(bars5)
    if avg_range_ticks < 30:
        return "chop"
    if same_dir_count >= 3:
        return "trend-up" if up > down else "trend-down"
    return "mixed"


def _round1(x: float) -> float:
    return round(x, 1)


def _fmt_1dp(x: float) -> str:
    """Round to 1 dp; drop a trailing '.0' (fixture: -2.0 renders as '-2')."""
    s = f"{_round1(x):.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return s


def compute_a3(bars5: list[dict], session_low: float, session_high: float) -> str:
    """A3.location (levels not built -> level=?).

    vwap_ticks = (vwap_last - close_last) / 0.25 (rounded to 1 dp);
    range_pos_pct = (close_last - session_low) / (session_high - session_low) * 100
    (session = 11-26 bars, rounded 1 dp).
    Value: vwap_ticks=<n>;range_pos=<p>%;level=?  (vwap null -> '?').
    """
    last = bars5[-1]
    if last.get("vwap") is None:
        return "?"
    vwap_ticks = (last["vwap"] - last["close"]) / TICK
    range_pos_pct = (last["close"] - session_low) / (session_high - session_low) * 100
    return (
        f"vwap_ticks={_fmt_1dp(vwap_ticks)};range_pos={_round1(range_pos_pct):.1f}%;level=?"
    )


def compute_a4(bars5: list[dict]) -> str:
    """A4.legs.

    consec = trailing run length of same-sign(close-open) ending at last_bar
    (over window5). staircase: compare highs/lows of the last 3 bars — all
    rising -> HH/HL; all falling -> LH/LL; else mixed.
    HH/HL if consec >= 3 and staircase rising; LH/LL if consec >= 3 and falling;
    else mixed. < 3 bars -> '?'.
    """
    if len(bars5) < 3:
        return "?"
    signs = [(b["close"] - b["open"]) for b in bars5]
    last_sign = (signs[-1] > 0) - (signs[-1] < 0)
    consec = 0
    for s in reversed(signs):
        if (s > 0) - (s < 0) == last_sign:
            consec += 1
        else:
            break
    h0, h1, h2 = bars5[-3]["high"], bars5[-2]["high"], bars5[-1]["high"]
    l0, l1, l2 = bars5[-3]["low"], bars5[-2]["low"], bars5[-1]["low"]
    rising = h0 < h1 < h2 and l0 < l1 < l2
    falling = h0 > h1 > h2 and l0 > l1 > l2
    if consec >= 3 and rising:
        return "HH/HL"
    if consec >= 3 and falling:
        return "LH/LL"
    return "mixed"


def compute_b1(prev: dict, last: dict) -> str:
    """B1.agreement (1m; 15s component not available -> noted, not computed).

    s_price = sign(close_last - close_prev); s_obv = sign(obv_last - obv_prev);
    s_mfi = sign(mfi_last - mfi_prev); s_delta = sign(delta_last).
    agree if all four non-zero signs are equal; else diverge.
    Any obv/mfi null -> '?'.
    """
    if last.get("obv") is None or last.get("mfi_14") is None or prev.get("obv") is None or prev.get("mfi_14") is None:
        return "?"
    s_price = _sign(last["close"] - prev["close"])
    s_obv = _sign(last["obv"] - prev["obv"])
    s_mfi = _sign(last["mfi_14"] - prev["mfi_14"])
    s_delta = _sign(last["delta"])
    signs = [s for s in (s_price, s_obv, s_mfi, s_delta) if s != 0]
    return "agree" if all(s == signs[0] for s in signs) else "diverge"


def compute_b2(bars: list[dict]) -> str:
    """B2.volume.

    avg = mean(volume of last min(10, available) bars ending at last_bar);
    ratio = round(volume_last / avg, 2).
    Value: <ratio>x + (climax) when ratio > 2.0. < 2 bars -> '?'.
    """
    if len(bars) < 2:
        return "?"
    window = bars[-min(10, len(bars)):]
    avg = sum(b["volume"] for b in window) / len(window)
    ratio = round(bars[-1]["volume"] / avg, 2)
    return f"{ratio}x(climax)" if ratio > 2.0 else f"{ratio}x"


def compute_b3(bars: list[dict], b2_ratio: float) -> str:
    """B3.exhaustion.

    cond = MFI<30 if mfi_last < 30; MFI>70 if mfi_last > 70; else none.
    climax = B2 ratio > 2.0. Value: <cond> + +climax when climax. mfi null -> '?'.
    """
    mfi = bars[-1].get("mfi_14")
    if mfi is None:
        return "?"
    if mfi < 30:
        cond = "MFI<30"
    elif mfi > 70:
        cond = "MFI>70"
    else:
        cond = "none"
    return f"{cond}+climax" if b2_ratio > 2.0 else cond


def compute_b4(bars_after: list[dict], direction: str, entry_price: float, close_last: float) -> str:
    """B4.stage.

    bars_after = bars strictly after last_bar up to exit_time.
    no bars after -> mid-bar; 0 follow-through bars in trade direction -> closed;
    1-2 follow-through -> 1-2 follow-through; >=3 -> 3-bar stabilized.
    chase = round(abs(entry_price - close_last) / 0.25) ticks.
    Value: <label>;chase=<n>t. No bars at all (close_last unknown) -> '?'.
    """
    if close_last is None:
        return "?"
    long = direction == "Long"
    follow = sum(1 for b in bars_after if (b["close"] > b["open"]) == long)
    if not bars_after:
        label = "mid-bar"
    elif follow == 0:
        label = "closed"
    elif follow <= 2:
        label = "1-2 follow-through"
    else:
        label = "3-bar stabilized"
    chase = round(abs(entry_price - close_last) / TICK)
    return f"{label};chase={chase}t"


def _bar_dict(bucket, open_, high, low, close, volume, delta, vwap, obv, mfi_14) -> dict:
    return {
        "bucket": bucket,
        "open": open_,
        "high": high,
        "low": low,
        "close": close,
        "volume": volume,
        "delta": delta,
        "vwap": vwap,
        "obv": obv,
        "mfi_14": mfi_14,
    }


def load_bars(replay_db: Path) -> dict[str, list[dict]]:
    """Load NQ bars_1min + obv_mfi_1min for the session date.

    Returns {date: [bar dict, ...]} sorted ascending by bucket, with obv/mfi_14
    joined on (instrument, bucket). Bucket is normalised to 'YYYY-MM-DDTHH:MM:SS'.
    """
    rows = duckdb.connect(str(replay_db), read_only=True).execute(
        """
        SELECT b.bucket, b.open, b.high, b.low, b.close, b.volume, b.delta, b.vwap,
               o.obv, o.mfi_14
        FROM bars_1min b
        LEFT JOIN obv_mfi_1min o
          ON o.instrument = b.instrument AND o.bucket = b.bucket
        WHERE b.instrument = 'NQ'
        """
    ).fetchall()
    by_date: dict[str, list[dict]] = {}
    for bucket, open_, high, low, close, volume, delta, vwap, obv, mfi_14 in rows:
        date = bucket.strftime("%Y-%m-%d")
        by_date.setdefault(date, []).append(
            _bar_dict(bucket.strftime("%Y-%m-%dT%H:%M:%S"), open_, high, low, close, volume, delta, vwap, obv, mfi_14)
        )
    for bars in by_date.values():
        bars.sort(key=lambda b: b["bucket"])
    return by_date


def _bars_up_to(bars: list[dict], ts: str) -> list[dict]:
    """Bars with bucket <= ts (ascending)."""
    return [b for b in bars if b["bucket"] <= ts]


def _bars_between(bars: list[dict], after: str, until: str) -> list[dict]:
    """Bars with after < bucket <= until (ascending)."""
    return [b for b in bars if after < b["bucket"] <= until]


def measure_trade(trade: dict, bars: list[dict]) -> list[str]:
    """Compute A1..B4 for one trade dict against one day's bars (ascending)."""
    entry = trade["entry_time"]
    exit_t = trade["exit_time"]
    hhmm = entry[11:16]

    up_to = _bars_up_to(bars, entry)
    window5 = up_to[-5:]
    last = up_to[-1] if up_to else None
    prev = up_to[-2] if len(up_to) >= 2 else None

    a1 = a1_window(hhmm)
    a1late = a1_late(hhmm)
    a2 = compute_a2(window5)
    if last is not None and window5:
        session_low = min(b["low"] for b in bars)
        session_high = max(b["high"] for b in bars)
        a3 = compute_a3(window5, session_low, session_high)
    else:
        a3 = "?"
    a4 = compute_a4(window5)
    b1 = compute_b1(prev, last) if prev is not None and last is not None else "?"
    b2 = compute_b2(up_to)
    b2_ratio = None
    if b2 != "?":
        window = up_to[-min(10, len(up_to)):]
        b2_ratio = round(up_to[-1]["volume"] / (sum(b["volume"] for b in window) / len(window)), 2)
    b3 = compute_b3(up_to, b2_ratio) if b2_ratio is not None else "?"
    if last is not None:
        bars_after = _bars_between(bars, last["bucket"], exit_t)
        b4 = compute_b4(bars_after, trade["direction"], trade["entry_price"], last["close"])
    else:
        b4 = "?"
    return [a1, a1late, a2, a3, a4, b1, b2, b3, b4]


def load_trades(perf_db: Path, session: str) -> list[dict]:
    """Trades for one session (session_id = <date>_NQ), ordered by trade_num."""
    conn = sqlite3.connect(f"file:{perf_db}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            """
            SELECT trade_num, entry_time, exit_time, direction, entry_price
            FROM trades
            WHERE session_id = ?
            ORDER BY trade_num
            """,
            (f"{session}_NQ",),
        ).fetchall()
    finally:
        conn.close()
    return [
        {
            "trade_num": trade_num,
            "entry_time": entry_time,
            "exit_time": exit_time,
            "direction": direction,
            "entry_price": entry_price,
        }
        for trade_num, entry_time, exit_time, direction, entry_price in rows
    ]


def fmt(value) -> str:
    return "?" if value is None else str(value)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only facet measurement (A1..B4) for one trading session."
    )
    parser.add_argument("--session", metavar="DATE", required=True, help="bare date, e.g. 2026-11-26 (session_id = <date>_NQ)")
    parser.add_argument("--out", metavar="CSV", help="optionally write header + rows to this CSV")
    args = parser.parse_args(argv)

    session_id = f"{args.session}_NQ"
    trades = load_trades(PERF_DB, args.session)
    bars_by_date = load_bars(REPLAY_DB)
    date = args.session
    bars = bars_by_date.get(date, [])

    lines: list[tuple[int, str, list[str]]] = []
    for trade in trades:
        facets = measure_trade(trade, bars) if bars else [
            a1_window(trade["entry_time"][11:16]),
            a1_late(trade["entry_time"][11:16]),
            "?", "?", "?", "?", "?", "?", "?",
        ]
        lines.append((trade["trade_num"], trade["entry_time"], facets))

    out_rows = [
        (str(trade_num), entry_time, *[fmt(v) for v in facets])
        for trade_num, entry_time, facets in lines
    ]
    for row in out_rows:
        print(" | ".join(row))

    if args.out:
        with open(args.out, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["trade_num", "entry_time", "A1", "A1late", "A2", "A3", "A4", "B1", "B2", "B3", "B4"])
            for row in out_rows:
                writer.writerow(row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
