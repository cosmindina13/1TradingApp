"""
Build OBV + MFI(14) 1-minute tables from bars_1min
==================================================
Reads bars_1min (close/high/low/volume) and writes, per instrument + session:

    obv_mfi_1min (instrument, bucket, close, volume, obv, mfi_14)

- OBV: cumulative signed volume, reset at each session's first bar
       (volume added on up-close, subtracted on down-close, unchanged on flat).
- MFI(14): Money Flow Index over 14 periods using typical price TP=(H+L+C)/3.
       raw_flow = TP * volume; positive/negative by TP vs prior TP.
       MFI = 100 - 100/(1 + pos14/neg14); 100 if neg14==0; NULL for first 14 bars.

Additive + idempotent: only the obv_mfi_1min table is written; bars are untouched.
Re-running for a date replaces that date's rows.

Usage:
  python build_obv_mfi.py --date 20261124
  python build_obv_mfi.py --date 20261124 --instrument NQ
  python build_obv_mfi.py --all
"""

import sys
import argparse
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # miniend/ (holds _paths.py)
from _paths import REPLAY_DB  # noqa: E402  (canonical DB, read in place)
from config import DEFAULT_INSTRUMENT  # noqa: E402

MFI_PERIOD = 14


def compute(rows):
    """rows: list of (bucket, high, low, close, volume) sorted by bucket.
    Returns list of (bucket, close, volume, obv, mfi_or_None)."""
    out = []
    obv = 0
    prev_close = None
    # for MFI we need rolling window of (tp, raw_flow, is_pos)
    window = []  # list of (raw_flow, positive_bool)
    for bucket, high, low, close, volume in rows:
        # OBV
        if prev_close is not None:
            if close > prev_close:
                obv += volume
            elif close < prev_close:
                obv -= volume
        prev_close = close
        # MFI
        tp = (high + low + close) / 3.0
        mfi = None
        if window or True:
            # need previous TP to classify; track via last tp
            pass
        out.append([bucket, close, volume, obv, None, tp])
    # second pass for MFI (needs prev TP)
    prev_tp = None
    win = []
    for rec in out:
        bucket, close, volume, obv, _, tp = rec
        if prev_tp is not None:
            raw = tp * volume
            if tp > prev_tp:
                win.append((raw, True))
            elif tp < prev_tp:
                win.append((raw, False))
            # if equal, no flow added
            if len(win) > MFI_PERIOD:
                win.pop(0)
        prev_tp = tp
        if len(win) == MFI_PERIOD:
            pos = sum(r for r, p in win if p)
            neg = sum(r for r, p in win if not p)
            if neg == 0:
                mfi = 100.0
            elif pos == 0:
                mfi = 0.0
            else:
                mfi = 100.0 - 100.0 / (1.0 + pos / neg)
        else:
            mfi = None
        rec[4] = mfi
    return [(r[0], r[1], r[2], r[3], r[4]) for r in out]


def build(date_str, instrument):
    con = duckdb.connect(str(REPLAY_DB))
    d = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"
    rows = con.execute(
        """select bucket, high, low, close, volume
           from bars_1min
           where instrument=? and cast(bucket as date)=?
           order by bucket""",
        [instrument, d],
    ).fetchall()
    if not rows:
        print(f"no bars_1min for {instrument} {d}")
        con.close()
        return 0
    computed = compute(rows)
    con.execute(
        """create table if not exists obv_mfi_1min (
            instrument varchar, bucket timestamp, close double,
            volume bigint, obv bigint, mfi_14 double)"""
    )
    con.execute(
        "delete from obv_mfi_1min where instrument=? and cast(bucket as date)=?",
        [instrument, d],
    )
    con.executemany(
        "insert into obv_mfi_1min values (?,?,?,?,?,?)",
        [(instrument, b, c, v, o, m) for (b, c, v, o, m) in computed],
    )
    n = con.execute(
        "select count(*), count(mfi_14) from obv_mfi_1min where instrument=? and cast(bucket as date)=?",
        [instrument, d],
    ).fetchone()
    print(f"{instrument} {d}: wrote {n[0]} rows ({n[1]} with mfi_14)")
    con.close()
    return n[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="YYYYMMDD")
    ap.add_argument("--instrument", default=DEFAULT_INSTRUMENT)
    ap.add_argument("--all", action="store_true", help="build every date present")
    a = ap.parse_args()
    if a.all:
        con = duckdb.connect(str(REPLAY_DB))
        dates = [r[0] for r in con.execute(
            "select distinct strftime(cast(bucket as date),'%Y%m%d') from bars_1min order by 1"
        ).fetchall()]
        con.close()
        for ds in dates:
            build(ds, a.instrument)
    elif a.date:
        build(a.date, a.instrument)
    else:
        ap.error("need --date or --all")


if __name__ == "__main__":
    main()