#!/usr/bin/env python3
"""Compute OBV + MFI(14) on 15-sec bars using the SAME formula as etl/build_obv_mfi.py.

No obv_mfi_15sec table exists in replaydata.duckdb — this reconstructs it on demand.

Usage:
  python tools/obv_mfi_15sec.py --date 2026-11-26 --from 08:00 --to 08:15 --instrument NQ
  python tools/obv_mfi_15sec.py --date 2026-11-26 --from 08:00 --to 08:15 --at 08:09:30

Warm-up: query starts --from (use ~10+ min before the point of interest so the
14-bar MFI window is primed). Prints 1-min value alongside for comparison.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, r'E:/1TradingApp/TradingTools/etl')
from build_obv_mfi import compute
import duckdb
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(rstr(_paths.REPLAY_DB))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--date', required=True)
    p.add_argument('--from', dest='t0', required=True, help='HH:MM — include warm-up before target')
    p.add_argument('--to', dest='t1', required=True, help='HH:MM')
    p.add_argument('--instrument', default='NQ')
    p.add_argument('--at', default=None, help='HH:MM:SS — print this bar and its 1-min counterpart')
    a = p.parse_args()

    con = duckdb.connect(str(DB), read_only=True)
    rows = con.execute("""
        SELECT bucket, high, low, close, volume FROM bars_15sec
        WHERE instrument=? AND bucket>=? AND bucket<?
        ORDER BY bucket
    """, [a.instrument, f'{a.date} {a.t0}:00', f'{a.date} {a.t1}:00']).fetchall()
    if not rows:
        print('no 15sec bars in range')
        return
    comp = compute(rows)
    d = {str(b)[:19]: (c, v, o, m) for b, c, v, o, m in comp}

    if a.at:
        ts = f'{a.date} {a.at}'
        if ts not in d:
            print(f'{ts} not found; available {min(d)} .. {max(d)}')
            return
        c, v, o, m = d[ts]
        minute = ts[:16] + ':00'
        r1 = con.execute("SELECT close,volume,obv,mfi_14 FROM obv_mfi_1min WHERE instrument=? AND bucket=?",
                         [a.instrument, minute]).fetchone()
        print(f'15sec {ts}: close={c} vol={v} obv={o} mfi14={None if m is None else round(m,2)}')
        if r1:
            print(f'1min  {minute}: close={r1[0]} vol={r1[1]} obv={r1[2]} '
                  f'mfi14={None if r1[3] is None else round(r1[3],2)}')
        return

    for b, c, v, o, m in comp:
        if a.at is None:
            print(f'{str(b)[:19]} close={c} vol={v} obv={o} mfi14={None if m is None else round(m,2)}')
    con.close()


if __name__ == '__main__':
    main()
