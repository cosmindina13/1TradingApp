
"""Build the high-probability leg-event layer for the spike chart.

WHAT THIS IS
------------
The spike chart's vertical lines were published windows (tool/signal/both/decay).
This is a DIFFERENT set: the 6-minute bins where a named SMC structure starts in
at least THRESHOLD of usable sessions. Those are the "most likely leg events".

Measured 2026-11-26 over 17 sessions, 06:45-09:15 (25 bins):
    88.2% -> 3 bins      82.4% -> 7      76.5% -> 13      70.6% -> 20
The distribution is bimodal (rates cluster at 12/13/14/15 of 17), so the
threshold is a choice of CLUSTER, not a fine dial. 75% is the chosen cut.

Output: charttools/state/leg_events.json
"""
from __future__ import annotations

import argparse
import json
import statistics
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
OUT = HERE.parent / "state" / "leg_events.json"

LO, HI = 6 * 60 + 45, 9 * 60 + 15     # 06:45-09:15, the buffered window
BIN = 6
THRESHOLD = 0.75
#: a shape must clear this share of sessions to name the line. Below it the
#: line is labelled ANY -- "structure happened, no single grammar dominated".
LABEL_MIN = 0.50

#: 3 colours, chosen to stand apart from the green/red event dots.
#: line colour = the event's PRICE SIZE (mean absolute move), 3 tiers.
#: Deliberately NOT the shape -- the label carries the shape, the colour carries
#: how big the move was.
SIZE_COLOUR = {"large": "#7a5af8", "medium": "#5b8cff", "small": "#06b6d4"}
#: Fixed point thresholds put 10 of 13 bins in "medium" -- a colour that fires
#: on 77% of its own population carries no information. Tiers are therefore
#: RANK-based thirds over the events actually present.

SQL = ("SELECT bucket, open, high, low, close, volume FROM bars_1min "
       "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
       "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket")


def _size_classes(values: list[float]) -> list[str]:
    """Rank the events into 3 equal tiers: small / medium / large."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = ["medium"] * len(values)
    n = len(order)
    for rank, i in enumerate(order):
        out[i] = "small" if rank < n / 3 else ("large" if rank >= 2 * n / 3 else "medium")
    return out


def hm(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the leg-event layer for the spike chart.")
    parser.add_argument("--lo", type=int, default=6 * 60 + 45,
                        help="minute-of-day start of the window (default: 525 = 06:45)")
    parser.add_argument("--hi", type=int, default=9 * 60 + 15,
                        help="minute-of-day end of the window (default: 555 = 09:15)")
    parser.add_argument("--out", type=Path, default=HERE.parent / "state" / "leg_events.json",
                        help="output JSON path (default: state/leg_events.json)")
    parser.add_argument("--check", action="store_true",
                        help="print effective lo/hi/out and event count; write nothing")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    LO, HI, OUT = args.lo, args.hi, args.out

    if args.check:
        con = duckdb.connect(DB, read_only=True)
        try:
            days, prov = population.usable_sessions(con, table="bars_1min")
            bins: dict[int, dict] = defaultdict(lambda: {
                "days": set(), "dur": [], "BOX": 0, "V": 0, "LADDER": 0,
                "dBOX": set(), "dV": set(), "dLAD": set(), "moves": [], "durs_all": []})
            for d in days:
                rows = con.execute(
                    SQL, [d, f"{hm(LO)}:00", f"{hm(HI)}:00"]).fetchall()
                for s in smc.analyse(rows, window=2).get("structures", []):
                    leg = s.get("leg") or {}
                    if not leg.get("named"):
                        continue
                    t = leg["start_time"]
                    m = t.hour * 60 + t.minute
                    if not (LO <= m < HI):
                        continue
                    b = LO + ((m - LO) // BIN) * BIN
                    e = bins[b]
                    e["days"].add(d)
        finally:
            con.close()

        events = []
        n = len(days)
        for b in sorted(bins):
            e = bins[b]
            rate = len(e["days"]) / n
            if rate < THRESHOLD:
                continue
            events.append({"minute": b})

        print(f"lo={LO} hi={HI} out={OUT}")
        print(f"window: {hm(LO)}-{hm(HI)} UTC  ({len(events)} events)")
        return 0

    con = duckdb.connect(DB, read_only=True)
    try:
        days, prov = population.usable_sessions(con, table="bars_1min")
        bins: dict[int, dict] = defaultdict(lambda: {"days": set(), "dur": [],
                                                     "BOX": 0, "V": 0, "LADDER": 0,
                                                     "dBOX": set(), "dV": set(), "dLAD": set(),
                                                     "moves": [], "durs_all": []})
        for d in days:
            rows = con.execute(SQL, [d, f"{hm(LO)}:00", f"{hm(HI)}:00"]).fetchall()
            for s in smc.analyse(rows, window=2).get("structures", []):
                leg = s.get("leg") or {}
                if not leg.get("named"):
                    continue
                t = leg["start_time"]
                m = t.hour * 60 + t.minute
                if not (LO <= m < HI):
                    continue
                b = LO + ((m - LO) // BIN) * BIN
                e = bins[b]
                e["days"].add(d)
                e["dur"].append(leg.get("duration_min", 0) or 0)
                e["durs_all"].append(leg.get("duration_min", 0) or 0)
                e["moves"].append(abs(leg.get("net_pts", 0) or 0))
                k = leg.get("structure")
                if k in ("BOX", "V", "LADDER"):
                    e[k] += 1
                    e[{"BOX": "dBOX", "V": "dV", "LADDER": "dLAD"}[k]].add(d)
    finally:
        con.close()

    n = len(days)
    events = []
    for b in sorted(bins):
        e = bins[b]
        rate = len(e["days"]) / n
        if rate < THRESHOLD:
            continue
        # dominant structure decides the colour; ties go to BOX (accepted move)
        kind = max(("BOX", "V", "LADDER"), key=lambda k: (e[k], k == "BOX"))
        # ANY wins every event if you rank by raw count, so the LABEL is the
        # highest shape that clears LABEL_MIN; otherwise it is ANY.
        avg_move = statistics.mean(e["moves"]) if e["moves"] else 0.0
        _daysets = {"BOX": e["dBOX"], "V": e["dV"], "LADDER": e["dLAD"]}
        _pcts = {k: len(v) / n for k, v in _daysets.items()}
        _top = max(_pcts, key=lambda k: _pcts[k])
        label = _top if _pcts[_top] >= LABEL_MIN else "ANY"
        events.append({
            "minute": b,
            "start": hm(b),
            "end": hm(min(b + BIN, HI)),
            "days": len(e["days"]),
            "n_sessions": n,
            "rate": round(rate, 4),
            "avg_len_min": round(statistics.mean(e["dur"]), 1) if e["dur"] else None,
            "median_len_min": round(statistics.median(e["dur"]), 1) if e["dur"] else None,
            "box": e["BOX"], "v": e["V"], "ladder": e["LADDER"],
            "kind": kind,
            "label": label,
            # colour = price size tier; the label still carries the shape.
            "avg_move_pts": round(statistics.mean(e["moves"]), 1) if e["moves"] else None,
            "max_move_pts": round(max(e["moves"]), 1) if e["moves"] else None,
            "max_len_min": round(max(e["durs_all"]), 1) if e["durs_all"] else None,
            "shape_pct": {k: round(v * 100, 1) for k, v in _pcts.items()},
        })

    # assign the size tier by rank, then colour from it
    _tiers = _size_classes([e["avg_move_pts"] or 0.0 for e in events])
    for e, t in zip(events, _tiers):
        e["size_class"] = t
        e["colour"] = SIZE_COLOUR[t]

    doc = {"threshold": THRESHOLD, "bin_minutes": BIN,
           "population": {"n_sessions": n, "source": prov.get("source", "shared.population")},
           "window": f"{hm(LO)}-{hm(HI)} UTC", "events": events}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"leg_events -> {OUT}  ({len(events)} events at >= {THRESHOLD:.0%})")
    for e in events:
        print(f"  {e['start']}  {e['days']}/{n} {e['rate']*100:.1f}%  "
              f"avg {e['avg_len_min']}m  {e['avg_move_pts']}pts  {e['size_class']:<6} label={e['label']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
