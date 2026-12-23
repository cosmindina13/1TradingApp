"""How many RECURRING structure spans would 7-9am actually need?

Ranks every 6-minute bin by how often a named structure starts there, keeps
only the bins that clear a rate threshold, then merges consecutive kept bins
into spans. That is the smallest honest set of spans to draw.

    python tools/recurring_spans.py
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent
sys.path.insert(0, str(SCRIPTS))

import duckdb  # noqa: E402
from shared import population as population  # noqa: E402
from shared import smc_events as smc  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
LO, HI = 6 * 60 + 45, 9 * 60 + 15
BIN = 6
SQL = ("SELECT bucket, open, high, low, close, volume FROM bars_1min "
       "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
       "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket")


def hm(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def main() -> int:
    con = duckdb.connect(DB, read_only=True)
    try:
        days, _ = population.usable_sessions(con, table="bars_1min")
        # bin -> set of dates with >=1 named structure of that kind
        seen: dict[str, dict[int, set]] = defaultdict(lambda: defaultdict(set))
        for d in days:
            rows = con.execute(SQL, [d, "06:45:00", "09:15:00"]).fetchall()
            for s in smc.analyse(rows, window=2).get("structures", []):
                leg = s.get("leg") or {}
                if not leg.get("named"):
                    continue
                t = leg["start_time"]
                m = t.hour * 60 + t.minute
                if not (LO <= m < HI):
                    continue
                b = LO + ((m - LO) // BIN) * BIN
                seen["ANY"][b].add(d)
                k = leg.get("structure")
                if k in (smc.BOX, smc.V, smc.LADDER_STEP):
                    seen[k][b].add(d)
    finally:
        con.close()

    n = len(days)
    bins = [LO + i * BIN for i in range((HI - LO) // BIN)]
    print(f"{n} sessions · {len(bins)} bins of {BIN} min · {hm(LO)}-{hm(HI)}\n")

    for threshold in (12, 10, 8):
        keep = [b for b in bins if len(seen["ANY"].get(b, ())) >= threshold]
        # merge consecutive bins into spans
        spans = []
        for b in keep:
            if spans and b - spans[-1][1] == BIN:
                spans[-1][1] = b
            else:
                spans.append([b, b])
        print(f"--- threshold >= {threshold}/{n} sessions "
              f"({threshold/n*100:.0f}%) ---")
        print(f"    bins kept: {len(keep)}  ->  spans: {len(spans)}")
        for lo, hi in spans:
            days_in = len(set().union(*(seen["ANY"].get(b, set())
                                        for b in range(lo, hi + BIN, BIN))))
            box = sum(len(seen[smc.BOX].get(b, ())) for b in range(lo, hi + BIN, BIN))
            v = sum(len(seen[smc.V].get(b, ())) for b in range(lo, hi + BIN, BIN))
            print(f"    {hm(lo)}-{hm(hi + BIN)}  width {hi + BIN - lo:>2} min  "
                  f"days {days_in:>2}/{n}  BOX {box:>3}  V {v:>3}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())