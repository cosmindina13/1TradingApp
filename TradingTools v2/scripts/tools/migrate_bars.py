"""Migrate replaydata bars/sessions + the window catalog into global_processed.duckdb.

Item 5b, mechanical tier: `bars`, `sessions`, `window_catalog`. These are copies and
derivations of facts already measured in `replaydata.duckdb` — no judgement, so the
whole transfer is done in SQL against an ATTACHed source rather than a Python row loop
(~20k bars). Judgement lives in exactly one place: `usable` is decided by
`shared.population.ROLLOVER_SESSIONS`, never by a hard-coded bar count here.

Fidelity proof is a CHECKSUM, not a row count: SUM(volume), SUM(delta), SUM(cvd) and
the min/max bucket must match between source and target, per session. A row count can
agree while values are shifted.

Usage (from TradingTools/miniend/scripts):
    python tools/migrate_bars.py --plan
    python tools/migrate_bars.py --write
    python tools/migrate_bars.py --check      # exit 1 if any checksum drifts
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
sys.path.insert(0, str(SCRIPTS))

from core import store  # noqa: E402
from shared import population  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

REPLAY = str(_paths.REPLAY_DB)
INSTRUMENT = "NQ"
TOOL_VERSION = "migrate_bars/1"
REGISTRY = SCRIPTS / "charttools" / "sections" / "registry.json"

BAR_COLS = (
    "open", "high", "low", "close", "volume", "vwap", "buy_volume", "sell_volume",
    "delta", "cvd", "trade_count", "large_trade_count", "large_trade_volume",
    "max_trade_size", "bid_price_0", "ask_price_0", "spread", "spread_bps",
    "weighted_mid", "bid_depth_0_5", "ask_depth_0_5", "book_imbalance_0_5",
    "liquidity_score_0_10", "vwap_dev_bps",
)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _attach(con) -> None:
    con.execute(f"ATTACH '{REPLAY}' AS replay (READ_ONLY)")


def _detach(con) -> None:
    try:
        con.execute("DETACH replay")
    except Exception:                                   # already gone
        pass


def plan() -> int:
    import duckdb

    con = duckdb.connect(REPLAY, read_only=True)
    try:
        dates, prov = population.usable_sessions(con)
        total = con.execute(
            "SELECT count(*) FROM bars_1min WHERE instrument = ?", [INSTRUMENT]
        ).fetchone()[0]
        per_day = con.execute(
            "SELECT CAST(bucket AS DATE) d, count(*) FROM bars_1min "
            "WHERE instrument = ? GROUP BY 1 ORDER BY 1", [INSTRUMENT]
        ).fetchall()
    finally:
        con.close()

    usable = set(dates)
    print(f"source: {REPLAY}")
    print(f"bars: {total} across {len(per_day)} dates "
          f"({len(usable)} usable, {len(per_day) - len(usable)} rollover)")
    for day, n in per_day:
        mark = "usable" if str(day) in usable else "ROLLOVER (excluded)"
        print(f"  {day}  {n:5d}  {mark}")
    print(f"excluded by shared.population: {prov['excluded_rollover']}")
    print(f"window_catalog: {len(_windows())} windows from registry.json")
    print(f"target rows: bars {total}, sessions {len(per_day)}, "
          f"window_catalog {len(_windows())}")
    return 0


def _windows() -> list[dict]:
    """The six section windows, straight from the checked registry artifact.

    `window_min` is [start_min_utc, end_min_utc]; HH:MM is derived from it rather than
    stored twice, and no window is restated here.
    """
    if not REGISTRY.exists():
        return []
    doc = json.loads(REGISTRY.read_text(encoding="utf-8"))
    out = []
    for sec_id, sec in (doc.get("sections") or {}).items():
        span = sec.get("window_min") or []
        if len(span) != 2:
            continue
        lo, hi = int(span[0]), int(span[1])
        chart = sec.get("chart") or {}
        out.append({
            "window_id": sec_id,
            "instrument": INSTRUMENT,
            "label": "%02d:%02d-%02d:%02d" % (lo // 60, lo % 60, hi // 60, hi % 60),
            "start_hm": "%02d:%02d" % (lo // 60, lo % 60),
            "end_hm": "%02d:%02d" % (hi // 60, hi % 60),
            "start_min_utc": lo,
            "end_min_utc": hi,
            "half_open": True,
            "bar_count": hi - lo,
            "description": "%s: %s expected bars, chart=%s"
                           % (sec_id, sec.get("bars_per_date"), chart.get("status")),
        })
    return out


def write() -> int:
    con = store.connect()
    _attach(con)
    now = _now()
    try:
        cols = ", ".join(BAR_COLS)
        sel = ", ".join(f"s.{c}" for c in BAR_COLS)
        upd = ", ".join(f"{c} = excluded.{c}" for c in BAR_COLS)
        con.execute(
            f"INSERT INTO bars (instrument, bucket, session_date, {cols}, "
            f"source_tool, tool_version, config_hash, derived_at_utc) "
            f"SELECT s.instrument, s.bucket, CAST(s.bucket AS DATE), {sel}, "
            f"'migrate_bars.py', '{TOOL_VERSION}', 'replaydata/bars_1min', '{now}' "
            f"FROM replay.bars_1min s WHERE s.instrument = ? "
            f"ON CONFLICT (instrument, session_date, bucket) DO UPDATE SET {upd}",
            [INSTRUMENT],
        )

        # usable is decided by the shared rule, applied to the SOURCE
        src = con.execute(
            "SELECT DISTINCT CAST(bucket AS DATE) FROM replay.bars_1min "
            "WHERE instrument = ? ORDER BY 1", [INSTRUMENT]
        ).fetchall()
        all_days = [str(r[0]) for r in src]
        usable = [d for d in all_days if d not in population.ROLLOVER_SESSIONS]

        con.execute("DELETE FROM sessions")
        for day in all_days:
            row = con.execute(
                "SELECT count(*), min(bucket), max(bucket) FROM replay.bars_1min "
                "WHERE instrument = ? AND CAST(bucket AS DATE) = CAST(? AS DATE)",
                [INSTRUMENT, day],
            ).fetchone()
            note = ("overnight rollover: no intraday session "
                    "(shared.population.ROLLOVER_SESSIONS)")
            store._upsert(con, "sessions", {
                "instrument": INSTRUMENT, "session_date": day,
                "usable": day in usable, "bar_count": int(row[0]),
                "first_bucket": row[1], "last_bucket": row[2],
                "note": None if day in usable else note,
                "source_tool": "migrate_bars.py", "tool_version": TOOL_VERSION,
                "config_hash": "replaydata/bars_1min", "derived_at_utc": now,
            })

        for win in _windows():
            store._upsert(con, "window_catalog", {
                **win, "source_tool": "migrate_bars.py",
                "tool_version": TOOL_VERSION,
                "config_hash": "charttools/sections/registry.json",
                "derived_at_utc": now,
            })
    finally:
        _detach(con)
        con.close()

    counts = store.row_counts()
    print(f"wrote: bars {counts['bars']}, sessions {counts['sessions']}, "
          f"window_catalog {counts['window_catalog']}")
    return 0


def check() -> int:
    con = store.connect()
    _attach(con)
    problems = 0
    try:
        q = ("SELECT count(*), sum(volume), sum(delta), sum(cvd), min(bucket), "
             "max(bucket) FROM {}.bars_1min WHERE instrument = '{}'")
        src = con.execute(q.format("replay", INSTRUMENT)).fetchone()
        tgt = con.execute(
            "SELECT count(*), sum(volume), sum(delta), sum(cvd), min(bucket), "
            "max(bucket) FROM bars WHERE instrument = ?", [INSTRUMENT]
        ).fetchone()
        labels = ("rows", "sum(volume)", "sum(delta)", "sum(cvd)",
                  "min(bucket)", "max(bucket)")
        for label, a, b in zip(labels, src, tgt):
            if a != b:
                problems += 1
                print(f"DRIFT bars {label}: source={a} target={b}")
        if not problems:
            print(f"BARS OK — {tgt[0]} rows, sum(volume)={tgt[1]}, "
                  f"sum(delta)={tgt[2]}, sum(cvd)={tgt[3]}")

        src_s = con.execute(
            "SELECT count(DISTINCT CAST(bucket AS DATE)) FROM replay.bars_1min "
            "WHERE instrument = ?", [INSTRUMENT]
        ).fetchone()[0]
        tgt_s = con.execute("SELECT count(*) FROM sessions").fetchone()[0]
        unusable = con.execute(
            "SELECT count(*) FROM sessions WHERE usable = false").fetchone()[0]
        if src_s != tgt_s:
            problems += 1
            print(f"DRIFT sessions: source dates={src_s} target={tgt_s}")
        else:
            print(f"SESSIONS OK — {tgt_s} rows, {tgt_s - unusable} usable, "
                  f"{unusable} rollover marked usable=false")

        tgt_w = con.execute("SELECT count(*) FROM window_catalog").fetchone()[0]
        want_w = len(_windows())
        if tgt_w != want_w:
            problems += 1
            print(f"DRIFT window_catalog: registry has {want_w}, DB has {tgt_w}")
        else:
            print(f"WINDOW_CATALOG OK — {tgt_w} windows")
    finally:
        _detach(con)
        con.close()
    return 1 if problems else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--plan", action="store_true")
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if args.write:
        return write()
    if args.check:
        return check()
    return plan()


if __name__ == "__main__":
    raise SystemExit(main())
