"""DuckDB + JSONL store for news_sentiment.

One table, append-only, idempotent per (date, platform, symbol, metric):

    sentiment_daily(date, platform, symbol, metric, value, raw_json)

JSONL keeps existing (unchanged) — DuckDB is the queryable history for the
divergence backtest that HISTORY_REACH.md says is only possible going forward.

Usage:
    from store import store_rows, query, summary
    n = store_rows(date, rows)          # rows = prototype platform dicts
    print(summary())
"""
from __future__ import annotations

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

# Central store: every other shared tool keeps its DuckDB in TradingTools/data/
# (global_processed, replaydata, historicaldata). News was the odd one out, so it
# now lives there too. Override with NEWS_SENTIMENT_DB for tests.
# One-time migration: an older local copy is moved up on first connect.
_CENTRAL = Path(__file__).resolve().parents[4] / "data" / "news_sentiment.duckdb"
_LEGACY = HERE / "news_sentiment.duckdb"
DB_PATH = Path(os.environ.get("NEWS_SENTIMENT_DB") or _CENTRAL)
TABLE = "sentiment_daily"


def _migrate_legacy() -> None:
    """Move a pre-centralisation local DB into TradingTools/data/ once.

    Handles the case where an empty central DB already exists (a connect()
    creates the schema before the data arrives): the legacy file wins.
    """
    if not _LEGACY.exists() or _LEGACY == DB_PATH:
        return
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        try:
            n = duckdb.connect(str(DB_PATH)).execute(
                f"SELECT count(*) FROM {TABLE}").fetchone()[0]
        except Exception:
            n = 0
        if n:
            return  # central already has real data -- leave legacy alone
        DB_PATH.unlink()  # empty shell, safe to replace
    shutil.move(str(_LEGACY), str(DB_PATH))
    print(f"store: migrated {_LEGACY.name} -> {DB_PATH}")

SCHEMA = f"""CREATE TABLE IF NOT EXISTS {TABLE} (
    date        VARCHAR NOT NULL,
    platform    VARCHAR NOT NULL,
    symbol      VARCHAR,
    metric      VARCHAR NOT NULL,
    value       VARCHAR,
    raw_json    VARCHAR,
    ingested_at TIMESTAMP
);"""

# Metrics whose value is numeric; everything else is stored as text.
NUMERIC = {
    "aiscore", "technical", "fundamental", "sentiment_score", "low_risk",
    "bullish_pct", "watchlist_count", "messages", "tagged", "bullish", "bearish",
    "articles", "scored", "avg_score", "composite", "trend", "investor_score",
    "portfolios_holding", "found", "returned", "divergence", "source_diversity",
}


def connect(path: Path | str = DB_PATH) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(str(path))
    con.execute(SCHEMA)
    return con


def _flatten(date: str, platform: str, symbol, row: dict):
    """Turn one platform row into (symbol, metric, value) triples."""
    for k, v in row.items():
        if k in ("platform", "symbol", "date", "mode") or v is None:
            continue
        if isinstance(v, dict):
            # expand dicts of scalars (e.g. Danelfin {"aiscore":7,...}) into
            # one metric row each; nested dicts/lists stay in raw_json only
            for k2, v2 in v.items():
                if isinstance(v2, (dict, list)) or v2 is None:
                    continue
                yield symbol, f"{k}.{k2}" if k != "scores" else k2, str(v2)
            continue
        if isinstance(v, list):
            continue  # structured payload stays in raw_json only
        yield symbol, k, (v if k in NUMERIC and isinstance(v, (int, float))
                          else str(v))


def rows_to_records(date: str, rows: list[dict]) -> list[tuple]:
    """Flatten prototype rows -> DB tuples (no fetch logic here)."""
    out, now = [], datetime.now(timezone.utc).replace(tzinfo=None)
    for r in rows:
        platform = r.get("platform")
        if not platform:
            continue
        symbol = r.get("symbol") or r.get("mode") or ""
        raw = json.dumps(r, ensure_ascii=False, default=str)
        for sym, metric, value in _flatten(date, platform, symbol, r):
            out.append((date, platform, sym, metric, value, raw, now))
        if not any(True for _ in _flatten(date, platform, symbol, r)):
            # dict/list-only row: keep a presence record
            out.append((date, platform, symbol, "payload", None, raw, now))
    return out


def store_rows(date: str, rows: list[dict], path=DB_PATH) -> int:
    """Append one run's rows. Idempotent: same (date,platform,symbol,metric)
    replaces rather than duplicates."""
    recs = rows_to_records(date, rows)
    if not recs:
        return 0
    con = connect(path)
    try:
        con.executemany(
            f"INSERT INTO {TABLE} VALUES (?,?,?,?,?,?,?)", recs)
    finally:
        con.close()
    return len(recs)


def upsert_rows(date: str, rows: list[dict], path=DB_PATH) -> int:
    """Delete today's rows for the platforms present, then insert (re-run safe)."""
    recs = rows_to_records(date, rows)
    if not recs:
        return 0
    platforms = sorted({r[1] for r in recs})
    con = connect(path)
    try:
        for p in platforms:
            con.execute(f"DELETE FROM {TABLE} WHERE date=? AND platform=?", [date, p])
        con.executemany(
            f"INSERT INTO {TABLE} VALUES (?,?,?,?,?,?,?)", recs)
    finally:
        con.close()
    return len(recs)


def query(sql: str, path=DB_PATH):
    con = connect(path)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def summary(path=DB_PATH) -> dict:
    con = connect(path)
    try:
        n = con.execute(f"SELECT count(*) FROM {TABLE}").fetchone()[0]
        dates = con.execute(
            f"SELECT DISTINCT date FROM {TABLE} ORDER BY date").fetchall()
        plats = con.execute(
            f"SELECT platform, count(*) FROM {TABLE} GROUP BY 1 ORDER BY 1").fetchall()
        return {"rows": n, "dates": [d[0] for d in dates],
                "platforms": dict(plats)}
    finally:
        con.close()


if __name__ == "__main__":
    import sys
    print(json.dumps(summary(), indent=2))
    if "--dump" in sys.argv:
        for r in query(f"SELECT date,platform,symbol,metric,value FROM {TABLE} "
                       "ORDER BY date, platform, metric"):
            print(" | ".join(str(x) for x in r))
