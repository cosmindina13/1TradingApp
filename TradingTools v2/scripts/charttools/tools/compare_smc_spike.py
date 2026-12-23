"""Compare SMC structure locations against volume-spike locations, 07-09am.

WHY THIS EXISTS
---------------
The chart shows spikes as dots. SMC structure is a second, independent
measurement of "something happened here". Before adding a second dot layer (or
bloating the hover), we need to know whether the two actually land in the same
places. If they do, one dot layer + a richer hover beats two overlapping ones.

WHAT IT COMPUTES
----------------
Per session, both measurements are reduced to a START TIME inside the buffered
window 06:45-09:15. Then, across the population:

    mean / median start minute   for each measurement
    nearest-neighbour distance   spike -> nearest SMC leg, per session
    binned co-occurrence         do they fall in the same 6-minute bin

The 6-minute bin is the one the existing spike report already uses, so the
answer is directly comparable to `07-09am_spike_measurements.md` §1.

HONESTY
-------
- A spike with no SMC leg nearby is a RESULT, not missing data.
- n is printed everywhere; no rate without its denominator.
- This describes LOCATION agreement only. It says nothing about which came
  first, and nothing about tradeability.

Usage:
    python tools/compare_smc_spike.py
    python tools/compare_smc_spike.py --json
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent
sys.path.insert(0, str(SCRIPTS))

import duckdb  # noqa: E402

from shared import population as population  # noqa: E402
from shared import smc_events as smc  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))
SCAN = SCRIPTS / "07-09am_open" / "findings" / "07-09am_scan.json"

WINDOW_START_MIN = 6 * 60 + 45   # 06:45
WINDOW_END_MIN = 9 * 60 + 15     # 09:15
BIN_MIN = 6                      # matches the existing spike report's bins

SQL_BARS = (
    "SELECT bucket, open, high, low, close, volume FROM bars_1min "
    "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
    "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket"
)


def _minute(ts) -> int:
    return ts.hour * 60 + ts.minute


def _hm(m) -> str:
    """Minute-of-day -> 'HH:MM'. Accepts floats (means/medians) by truncation."""
    m = int(m)
    return f"{m // 60:02d}:{m % 60:02d}"


def smc_starts(con, day: str) -> list[int]:
    """Start minute of every NAMED SMC structure in the buffered window."""
    rows = con.execute(SQL_BARS, [day, "06:45:00", "09:15:00"]).fetchall()
    if not rows:
        return []
    out = []
    for s in smc.analyse(rows, window=2).get("structures", []):
        leg = s.get("leg") or {}
        # Only NAMED structures are the ones the report counts; sub-floor legs
        # are still legs but are not published as structure.
        if not leg.get("named"):
            continue
        ts = leg.get("start_time")
        if ts is None:
            continue
        m = _minute(ts)
        if WINDOW_START_MIN <= m < WINDOW_END_MIN:
            out.append(m)
    return out


def spike_starts() -> dict[str, list[int]]:
    """Per-date spike start minutes, from the stored scan clusters.

    The scan stores CLUSTERS (start/end/n_days/dates), not per-spike rows, so a
    date's spikes are recovered by taking every cluster whose date list contains
    it and using that cluster's start minute.
    """
    doc = json.loads(SCAN.read_text(encoding="utf-8"))
    clusters = doc.get("clusters") or {}
    out: dict[str, list[int]] = {}
    for group in ("BOTH", "VOL_ONLY", "PRICE_ONLY"):
        for c in clusters.get(group) or []:
            start = c.get("start")
            if not start:
                continue
            m = _minute(__import__("datetime").time.fromisoformat(start + ":00"))
            for d in c.get("dates") or []:
                out.setdefault(d, []).append(m)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    spikes = spike_starts()
    con = duckdb.connect(str(DB), read_only=True)
    try:
        days, prov = population.usable_sessions(con, table="bars_1min")
        rows = []
        for d in days:
            sm = smc_starts(con, d)
            sp = spikes.get(d, [])
            rows.append({"date": d, "smc": sm, "spike": sp})
    finally:
        con.close()

    # --- nearest-neighbour distance, spike -> nearest SMC leg -------------
    dists, both_present = [], 0
    for r in rows:
        if not r["smc"] or not r["spike"]:
            continue
        both_present += 1
        for s in r["spike"]:
            dists.append(min(abs(s - m) for m in r["smc"]))

    # --- binned co-occurrence --------------------------------------------
    bins = Counter()
    for r in rows:
        sb = {_minute(__import__("datetime").time.fromisoformat("00:00")) // BIN_MIN for _ in ()}
        sb = {m // BIN_MIN for m in r["smc"]}
        pb = {m // BIN_MIN for m in r["spike"]}
        for b in sb & pb:
            bins[_hm(b * BIN_MIN)] += 1

    all_sm = [m for r in rows for m in r["smc"]]
    all_sp = [m for r in rows for m in r["spike"]]

    def _stats(v):
        if not v:
            return {}
        return {"n": len(v), "mean": round(statistics.mean(v), 1),
                "median": statistics.median(v),
                "min": min(v), "max": max(v)}

    res = {
        "population": {"n_sessions": len(rows), "source": prov.get("source", "shared.population")},
        "window": "06:45-09:15 UTC",
        "bin_minutes": BIN_MIN,
        "smc": _stats(all_sm),
        "spike": _stats(all_sp),
        "sessions_with_both": both_present,
        "nearest_neighbour_minutes": _stats(dists),
        "within_6min": sum(1 for d in dists if d <= BIN_MIN),
        "within_12min": sum(1 for d in dists if d <= 2 * BIN_MIN),
        "shared_bins": dict(bins.most_common()),
        "per_session": rows,
    }

    if a.json:
        print(json.dumps(res, indent=1))
        return 0

    p = res["population"]
    print(f"smc vs spike — {p['n_sessions']} sessions, {res['window']}, "
          f"{BIN_MIN}-min bins\n")
    print(f"{'measurement':12} {'n':>5} {'mean':>7} {'median':>7} {'min':>6} {'max':>6}")
    for label, key in (("SMC leg", "smc"), ("spike", "spike")):
        s = res[key]
        if s:
            print(f"{label:12} {s['n']:>5} {_hm(s['mean']):>7} {_hm(s['median']):>7} "
                  f"{_hm(s['min']):>6} {_hm(s['max']):>6}")
    nn = res["nearest_neighbour_minutes"]
    print(f"\nnearest spike->SMC leg (n={nn.get('n', 0)} spikes, "
          f"{both_present} sessions with both):")
    if nn:
        print(f"  mean {nn['mean']} min · median {nn['median']} min · "
              f"max {nn['max']} min")
        print(f"  within {BIN_MIN} min: {res['within_6min']}/{nn['n']} "
              f"({res['within_6min']/nn['n']*100:.1f}%)")
        print(f"  within {2*BIN_MIN} min: {res['within_12min']}/{nn['n']} "
              f"({res['within_12min']/nn['n']*100:.1f}%)")
    print(f"\nshared {BIN_MIN}-min bins (both measurements present):")
    for b, n in res["shared_bins"].items():
        print(f"  {b}  {n} sessions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())