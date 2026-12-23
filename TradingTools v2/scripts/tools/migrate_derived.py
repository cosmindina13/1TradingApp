"""Derived tier of item 5b: run the shared measurement modules over every usable
session and store their output as rows.

Why this is a SEPARATE tool from migrate_bars.py: `bars`/`sessions`/`window_catalog`
are copies of measured facts, so they transfer in SQL. These tables are *outputs of a
measurement*, so each one needs an adapter that names its module, its config, and its
primary key. That mapping is judgement, and it is written down here rather than
guessed at call time.

TWO adapter scopes:
  * ``per_session``  — fn(bars) -> rows for one date. PK carries session_date.
  * ``cross_session`` — fn(bars_by_session) -> rows. The measurement itself needs the
    whole population (recurrence only exists across days), and its PK has no
    session_date at all, so it cannot be forced into the per-date loop.

Adapter output is the module's own record, untouched. The tool adds only PK columns
and provenance. A module's field names are never renamed.

Tables with NO adapter are reported by name with the reason. They are not silently
skipped: an empty table that nobody mentions looks identical to a measured zero.

Usage (from TradingTools/miniend/scripts):
    python tools/migrate_derived.py --plan
    python tools/migrate_derived.py --write
    python tools/migrate_derived.py --write --table spike_recurrence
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
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

REPLAY = str(_paths.REPLAY_DB)
INSTRUMENT = population.INSTRUMENT
TOOL_VERSION = "migrate_derived/2"

#: Columns the shared modules expect: (bucket, open, high, low, close, volume).
BAR_SQL = ("SELECT bucket, open, high, low, close, volume FROM bars_1min "
           "WHERE instrument = ? AND CAST(bucket AS DATE) = CAST(? AS DATE) "
           "ORDER BY bucket")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _prov(source: str) -> dict:
    return {"source_tool": "migrate_derived.py", "tool_version": TOOL_VERSION,
            "config_hash": source, "derived_at_utc": _now()}


def _minute_of(hm: str) -> int:
    """"HH:MM" -> minute of day. Recurrence windows are published as clock strings."""
    hh, mm = str(hm).split(":")[:2]
    return int(hh) * 60 + int(mm)


# --------------------------------------------------------------------------- adapters
#: The trend adapter is RETIRED (2026-11-18). Hour measurement folded into
#: shared_features/features.py (interval="1h"), which writes global_processed
#: .market_features with the full record payload -- exactly the grain the old
#: `trend` table held (instrument, session_date, hour). Re-populating a second
#: 320-row `trend` table from the same 1h rows would duplicate a number with no
#: reader, so it is deliberately not wired. See the merge run review
#: (.opencode/team/runs/20261118-1631-market-features-volume-retire/review.md).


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


def _spike_recurrence(bars_by_session):
    """shared.spike_recurrence -> spike_recurrence table (CROSS-SESSION).

    Grain: one row per (recurring window, session it actually fired on).
      window_id  = "HH:MM-HH:MM"  the cluster's measured span
      episode_id = "<date>@<HH:MM>"  that session's peak minute inside the span

    The episode is looked up in `session_spikes()` output, never synthesised: a date
    the module lists but whose peak falls outside the published span contributes no
    row (and the count of those is printed, so a silent drop is impossible).
    """
    from shared.spike_recurrence import SpikeConfig, find_recurring_windows, session_spikes
    cfg = SpikeConfig()
    per_session = {d: session_spikes(bars, cfg)
                   for d, bars in bars_by_session.items()}
    windows = find_recurring_windows(per_session, cfg)
    cfg_doc = {"baseline_minutes": cfg.baseline_minutes,
               "spike_ratio": cfg.spike_ratio,
               "tolerance_minutes": cfg.tolerance_minutes,
               "min_sessions": cfg.min_sessions}
    out = []
    unmatched = 0
    for win in windows:
        lo = _minute_of(win["window_start_utc"])
        hi = _minute_of(win["window_end_utc"])
        for date in win["dates"]:
            hits = [s for s in per_session.get(date, [])
                    if lo <= s["peak_minute"] <= hi]
            if not hits:
                unmatched += 1
                continue
            spike = hits[0]
            out.append({
                "window_id": "%s-%s" % (win["window_start_utc"], win["window_end_utc"]),
                "episode_id": "%s@%s" % (date, spike["peak_utc"]),
                "payload": {"date": date, "window": win, "spike": spike,
                            "config": cfg_doc},
            })
    if unmatched:
        print("  note: %d published date(s) had no spike inside their own window span"
              % unmatched)
    return out


#: table -> (adapter, pk keys supplied by the adapter, source module)
#: The `trend` entry was REMOVED 2026-11-18: hour measurement now lives in
#: shared_features/features.py (interval="1h") -> global_processed.market_features,
#: so the old 320-row trend table is not re-populated (see _trend note above).
PER_SESSION = {
    "structure": (_structure, ("leg_id",), "shared/structure.py:detect_legs"),
}

CROSS_SESSION = {
    "spike_recurrence": (_spike_recurrence, ("window_id", "episode_id"),
                         "shared/spike_recurrence.py:find_recurring_windows"),
}

#: Tables the plan names that still have no adapter. The reason is REQUIRED — it is
#: the difference between "deliberately deferred" and "we forgot".
NO_ADAPTER = {
    "spike_events": "needs the spike builder's per-spike geometry, not just minutes; "
                    "the payloads store only spike_mask minutes",
    "consumption": "shared/consumption.detect_event7() needs a scan/search window per "
                   "event; the choice of window is a per-section judgement",
    "returns": "shared/returns.py exposes no single build() entry point to wire",
    "volume_baseline": "the live baseline is the SQL in tools/build_market_feature_baselines.py "
                       "(AVG/MEDIAN/MIN/MAX/STDDEV_POP over volume_average, COMPLETE rows only; "
                       "prior-session clamp preserved) — shared/volume.py is retired",
}


def sessions() -> list[str]:
    con = duckdb.connect(REPLAY, read_only=True)
    try:
        dates, _doc = population.usable_sessions(con)
    finally:
        con.close()
    return dates


def bars_for(date: str) -> list[tuple]:
    con = duckdb.connect(REPLAY, read_only=True)
    try:
        return con.execute(BAR_SQL, [INSTRUMENT, date]).fetchall()
    finally:
        con.close()


def all_bars(dates: list[str]) -> dict[str, list[tuple]]:
    """One connection for the whole population (cross-session adapters need it)."""
    con = duckdb.connect(REPLAY, read_only=True)
    try:
        return {d: con.execute(BAR_SQL, [INSTRUMENT, d]).fetchall() for d in dates}
    finally:
        con.close()


def plan() -> int:
    dates = sessions()
    print(f"usable sessions: {len(dates)}")
    total = 0
    for table, (adapter, _pk, source) in PER_SESSION.items():
        per = 0
        sample = None
        for date in dates:
            rows = adapter(bars_for(date))
            per += len(rows)
            if sample is None and rows:
                sample = (date, rows[0])
        total += per
        print(f"  {table:18s} {per:5d} rows  <- {source}  [per_session]")
        if sample:
            print(f"      sample {sample[0]}: {list(sample[1])}")
    if CROSS_SESSION:
        population_bars = all_bars(dates)
        for table, (adapter, _pk, source) in CROSS_SESSION.items():
            rows = adapter(population_bars)
            total += len(rows)
            print(f"  {table:18s} {len(rows):5d} rows  <- {source}  [cross_session]")
            if rows:
                print(f"      sample: {rows[0]['window_id']} / {rows[0]['episode_id']}")
    print(f"total adapters: {total} rows")
    if NO_ADAPTER:
        print(f"\nNO ADAPTER ({len(NO_ADAPTER)}) — deferred, not forgotten:")
        for table, why in NO_ADAPTER.items():
            print(f"  {table:18s} {why}")
    return 0


def write(tables: list[str] | None = None) -> int:
    dates = sessions()
    wanted = tables or (list(PER_SESSION) + list(CROSS_SESSION))
    written: dict[str, int] = {}

    for table in wanted:
        if table in PER_SESSION:
            adapter, pk_keys, source = PER_SESSION[table]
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
            written[table] = n
        elif table in CROSS_SESSION:
            adapter, pk_keys, source = CROSS_SESSION[table]
            rows = adapter(all_bars(dates))
            for row in rows:
                record = {"instrument": INSTRUMENT}
                for key in pk_keys:
                    record[key] = row[key]
                record["payload"] = row["payload"]
                record.update(_prov(source))
                store.write_row(table, record)
            written[table] = len(rows)
        else:
            print(f"SKIP {table}: no adapter ({NO_ADAPTER.get(table, 'unknown')})",
                  file=sys.stderr)

    for table, n in written.items():
        print(f"{table}: {n} rows")
    counts = store.row_counts()
    print("counts:", {t: counts[t] for t in written})
    return 0


def check() -> int:
    dates = sessions()
    counts = store.row_counts()
    population_bars = None
    problems = 0
    for table, (adapter, _pk, _source) in PER_SESSION.items():
        want = sum(len(adapter(bars_for(d))) for d in dates)
        have = counts.get(table, 0)
        if want != have:
            problems += 1
            print(f"DRIFT {table}: adapter produces {want}, DB has {have}")
        else:
            print(f"{table.upper()} OK — {have} rows")
    for table, (adapter, _pk, _source) in CROSS_SESSION.items():
        population_bars = population_bars or all_bars(dates)
        want = len(adapter(population_bars))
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
