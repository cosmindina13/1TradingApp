"""Derived tier of item 5b: run the shared measurement modules over every usable
session and store their output as rows.

Why this is a SEPARATE tool from migrate_bars.py: `bars`/`sessions`/`window_catalog`
are copies of measured facts, so they transfer in SQL. These tables are *outputs of a
measurement*, so each one needs an adapter that names its module, its config, and its
primary key. That mapping is judgement, and it is written down here rather than
guessed at call time.

Adapter contract: ``adapter(bars) -> list[dict]`` where each dict is the module's own
record, untouched. The tool adds only the PK columns and provenance. A module's field
names are never renamed — if a table's PK needs a key the module does not emit, the
adapter derives it from module fields and says how.

Tables with NO adapter are reported by name with the reason. They are not silently
skipped: an empty table that nobody mentions looks identical to a measured zero.

Usage (from TradingTools/miniend/scripts):
    python tools/migrate_derived.py --plan
    python tools/migrate_derived.py --write            # all implemented adapters
    python tools/migrate_derived.py --write --table trend
    python tools/migrate_derived.py --check
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
sys.path.insert(0, str(SCRIPTS))

import duckdb  # noqa: E402

from core import store  # noqa: E402
from shared import population  # noqa: E402

REPLAY = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
INSTRUMENT = population.INSTRUMENT
TOOL_VERSION = "migrate_derived/1"

#: Columns the shared modules expect, in this order: (ts, open, high, low, close, volume).
BAR_SQL = ("SELECT bucket, open, high, low, close, volume FROM bars_1min "
           "WHERE instrument = ? AND CAST(bucket AS DATE) = CAST(? AS DATE) "
           "ORDER BY bucket")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _prov(source: str) -> dict:
    return {"source_tool": "migrate_derived.py", "tool_version": TOOL_VERSION,
            "config_hash": source, "derived_at_utc": _now()}


# --------------------------------------------------------------------------- adapters
def _trend(bars):
    """shared.trend.measure_hours -> trend table. PK hour comes from the record."""
    from shared.trend import measure_hours
    return [{"hour": int(rec["hour"]), "payload": rec} for rec in measure_hours(bars)]


def _structure(bars):
    """shared.structure.detect_legs -> structure table.

    The module emits no id, so ``leg_id`` is the leg's ordinal plus its start minute
    ("03_1130"): stable for a given session and traceable back to the leg.
    """
    from shared.structure import LegConfig, detect_legs
    out = []
    for i, leg in enumerate(detect_legs(bars, LegConfig())):
        leg_id = "%02d_%s" % (i, str(leg.get("start_time", "")).replace(":", ""))
        out.append({"leg_id": leg_id, "payload": leg})
    return out


#: table -> (adapter, pk key(s) the adapter supplies, source module)
ADAPTERS = {
    "trend": (_trend, ("hour",), "shared/trend.py:measure_hours"),
    "structure": (_structure, ("leg_id",), "shared/structure.py:detect_legs"),
}

#: Tables the plan names that still have no adapter. The reason is REQUIRED — it is
#: the difference between "deliberately deferred" and "we forgot".
NO_ADAPTER = {
    "spike_events": "needs the spike builder's per-spike geometry, not just minutes; "
                    "the payloads store only spike_mask minutes",
    "spike_recurrence": "shared/spike_recurrence.build() returns a cross-session "
                        "summary keyed by window, not by session_date — needs a PK "
                        "decision (window_id+episode_id) before it can be written",
    "consumption": "shared/consumption.detect_event7() needs a scan/search window per "
                   "event; the choice of window is a per-section judgement",
    "returns": "shared/returns.py exposes no single build() entry point to wire",
    "volume_baseline": "shared.volume.build_prior_session_baselines() needs a baseline "
                       "name policy (which hours, which lookback) per consumer",
}


def sessions() -> list[str]:
    con = duckdb.connect(REPLAY, read_only=True)
    try:
        dates, _prov_doc = population.usable_sessions(con)
    finally:
        con.close()
    return dates


def bars_for(date: str) -> list[tuple]:
    con = duckdb.connect(REPLAY, read_only=True)
    try:
        return con.execute(BAR_SQL, [INSTRUMENT, date]).fetchall()
    finally:
        con.close()


def plan() -> int:
    dates = sessions()
    print(f"usable sessions: {len(dates)}")
    import shared.trend as _t  # noqa: F401  (import check only)

    total = 0
    for table, (adapter, _pk, source) in ADAPTERS.items():
        per = 0
        sample = None
        for date in dates:
            rows = adapter(bars_for(date))
            per += len(rows)
            sample = sample or (date, rows[0] if rows else None)
        total += per
        print(f"  {table:14s} {per:5d} rows  <- {source}")
        if sample and sample[1] is not None:
            print(f"      sample {sample[0]}: {list(sample[1])}")
    print(f"total adapters: {total} rows")
    if NO_ADAPTER:
        print(f"\nNO ADAPTER ({len(NO_ADAPTER)}) — deferred, not forgotten:")
        for table, why in NO_ADAPTER.items():
            print(f"  {table:18s} {why}")
    return 0


def write(tables: list[str] | None = None) -> int:
    dates = sessions()
    wanted = tables or list(ADAPTERS)
    for table in wanted:
        if table not in ADAPTERS:
            print(f"SKIP {table}: no adapter ({NO_ADAPTER.get(table, 'unknown')})",
                  file=sys.stderr)
            continue
        adapter, pk_keys, source = ADAPTERS[table]
        n = 0
        for date in dates:
            for row in adapter(bars_for(date)):
                record = {"instrument": INSTRUMENT, "session_date": date}
                for key in pk_keys:
                    record[key] = row[key]
                record["payload"] = row["payload"]
                record.update(_prov(source))
                store.write_row(table, record)
                n += 1
        print(f"{table}: {n} rows")
    print("counts:", {t: store.row_counts()[t] for t in wanted if t in ADAPTERS})
    return 0


def check() -> int:
    dates = sessions()
    counts = store.row_counts()
    problems = 0
    for table, (adapter, _pk, _source) in ADAPTERS.items():
        want = sum(len(adapter(bars_for(d))) for d in dates)
        have = counts.get(table, 0)
        if want != have:
            problems += 1
            print(f"DRIFT {table}: adapter produces {want}, DB has {have}")
        else:
            print(f"{table.upper()} OK — {have} rows")
    return 1 if problems else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--plan", action="store_true")
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--table", action="append", default=None,
                    help="limit --write to one table (repeatable)")
    args = ap.parse_args(argv)
    if args.write:
        return write(args.table)
    if args.check:
        return check()
    return plan()


if __name__ == "__main__":
    raise SystemExit(main())
