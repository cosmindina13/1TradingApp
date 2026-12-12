"""Live check of shared/start_of_hour.py against real DuckDB bars.

Not a synthetic fixture: the real sample is where the None-handling and the
index arithmetic actually get exercised. Prints every raw row on the first
run, because counts hide anchor mistakes that per-event rows expose.
"""
import sys
from datetime import date, datetime, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import duckdb

from shared.anchors import anchor_for
from shared import start_of_hour as SOH
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
DATES = ["2026-07-30", "2026-08-03", "2026-08-12"]


def fetch(conn, day, lo, hi):
    return conn.execute(
        "select bucket, open, high, low, close, volume, delta, cvd, "
        "       book_imbalance_0_5, liquidity_score_0_10, spread, trade_count "
        "from bars_1min where instrument = 'NQ' and cast(bucket as date) = ? "
        "and cast(bucket as time) >= ? and cast(bucket as time) < ? "
        "order by bucket",
        [day, lo, hi]).fetchall()


def main():
    conn = duckdb.connect(DB, read_only=True)
    cfg = anchor_for("09:00")
    # fetch from well before the pre-window so the trailing volume baseline
    # has real context and zigzag has left-hand pivots
    lo, hi = time(8, 0), time(10, 0)
    rows = 0
    for day in DATES:
        bars = fetch(conn, day, lo, hi)
        res = SOH.measure(bars, cfg)
        print(f"\n=== {day}  bars={len(bars)}  status={res['status']}")
        if res["status"] == SOH.ST_COMPLETE:
            ev, pad, cf, af = (res["event"], res["padding"],
                               res["coin_flip"], res["aftermath"])
            print(f"  event   {ev['start_time']} -> {ev['peak_time']} "
                  f"{ev['direction']} {ev['move_pts']}pt "
                  f"({ev['minutes']}min)  origin={ev['origin_price']} "
                  f"peak={ev['peak_price']}")
            print(f"  padding {pad['pre_direction']} net={pad['pre_net_pts']}pt "
                  f"({pad['pre_net_frac_of_range']:+.2f} of range) "
                  f"loaded={pad['pre_loaded']} "
                  f"agrees={pad['pre_direction_agrees_with_event']}")
            print(f"  flip    {cf['event_bar_sign']} "
                  f"body={cf['event_bar_body_pts']}pt "
                  f"volratio={cf['pre_volume_ratio']} "
                  f"tercile={cf['volume_tercile']}")
            print(f"  after   wipe={af['wipe_pct']}% grade={af['consumption_grade']} "
                  f"legs={af['post_leg_count']} resume={af['resume_pct_of_event']}%")
        else:
            print("  ", {k: v for k, v in res.items()
                         if k in ("reason", "event", "padding")})
        rows += 1
    print(f"\nrows={rows}")


if __name__ == "__main__":
    main()
