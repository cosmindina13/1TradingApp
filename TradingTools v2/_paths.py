"""
Canonical path resolver for the TradingTools v2 tree.
=====================================================

Anchors
-------
* ``REPO_ROOT``      -> ``.../TradingTools v2``   (this file sits at the v2 root)
* ``CANONICAL_DATA`` -> ``.../TradingTools v2/data/duckdb`` (the ONLY allowed DB root)
* ``FORBIDDEN_DATA`` -> ``.../1TradingApp/data``  (12,288-byte decoy DB root)

v2 reads the canonical DBs **in place** — it does not copy them, and it never
falls back to the decoy root under ``1TradingApp/data`` (which holds a 12 KB
stub ``replaydata.duckdb`` that looks like a real DB and is not one).

Stdlib only. Every script under ``miniend/`` bootstraps this module from its own
``__file__``, so nothing here needs an absolute literal except the two anchors
below. Import ``REPLAY_DB`` / ``PERF_DB`` / ... instead of re-deriving paths.
"""

from pathlib import Path

# _paths.py now sits at the v2 ROOT: parents[0] == 'TradingTools v2'.
# (The dispatch brief said parents[2]; for a file at miniend/_paths.py that
#  resolves to '1TradingApp' and fails the verify_anchor() name assertion.)
REPO_ROOT = Path(__file__).resolve().parents[0]

# The directory that holds ``TradingTools/`` (i.e. '1TradingApp'). Used only for
# non-DB inputs such as the NinjaTrader export folders.
APP_ROOT = REPO_ROOT.parent

# ── v2 session corpus (the ONLY corpus) ──────────────────────────────────────
# Owner ruling 2026-12-20: the v1 tree is retired; v2 owns its structure. The
# old v1 TradingWorkflow/Trading sessons corpus was ABSORBED into v2's session
# containers (miniend/trading_sessions/<YYYY-MM-DD>/), so no v1 path constant
# exists here any more. SRC_ROOT / TRADING_SESSIONS / TRADING_SESSONS /
# V2_TRADING_SESSONS / V2_INDEX_MD / GRID_CSV_DIR were RETIRED 2026-12-21.
SESSION_CONTAINERS = REPO_ROOT / "miniend" / "trading_sessions"

# ── Data pipeline (ALL INSIDE v2) ────────────────────────────────────────────
# Owner ruling 2026-12-08: nothing lives outside v2. The whole pipeline sits in
# three sibling folders under data/:
#
#     data/raw/      NinjaTrader replay CSV drop zone (<YYYYMMDD>.csv) + session corpus
#                    (the replay pipeline reads <YYYYMMDD>.csv; see docs/replay-data-pipeline.md)
#     data/parquet/  replay/ + historical/          (STRUCTURE ONLY — no data)
#     data/duckdb/   the 5 duckdb/sqlite files      (COPIED IN FULL)
#
# The parquet TREE is mirrored as empty directories so the pipeline has its shape
# without 2.6 GB of data that no KEEP script currently reads.
DATA_ROOT = REPO_ROOT / "data"
RAW_ROOT = DATA_ROOT / "raw"
PARQUET_ROOT = DATA_ROOT / "parquet"   # flat: parquet/replay/ + parquet/historical/
DUCKDB_ROOT = DATA_ROOT / "duckdb"

# v2 sample corpora (data/raw/) — the Grid CSV + Index copies this build reads.
RAW_SESSIONS_11_26 = RAW_ROOT / "sessions-11_26"
# Merge target: a COPY under _out/, never the read-only source sample.
OUT_ROOT = RAW_ROOT / "_out"
OUT_INDEX_MD = OUT_ROOT / "Trading_Index.md"

# ── The two and only two absolute path literals ──────────────────────────────
CANONICAL_DATA = DUCKDB_ROOT  # v2 owns the DBs: data/duckdb/. Copied + sha256-verified.
FORBIDDEN_DATA = Path("E:/1TradingApp/data")               # decoy root — never for DBs

# ── Canonical DBs (all derived from CANONICAL_DATA) ──────────────────────────
REPLAY_DB = CANONICAL_DATA / "replaydata.duckdb"
GLOBAL_DB = CANONICAL_DATA / "global_processed.duckdb"
HISTORICAL_DB = CANONICAL_DATA / "historicaldata.duckdb"
PERF_DB = CANONICAL_DATA / "perf.db"
NEWS_DB = CANONICAL_DATA / "news_sentiment.duckdb"

ALL_DBS = (REPLAY_DB, GLOBAL_DB, HISTORICAL_DB, PERF_DB, NEWS_DB)


def assert_not_forbidden(p):
    """Raise RuntimeError if ``p`` resolves to, or under, the decoy data root."""
    resolved = Path(p).resolve()
    forbidden = FORBIDDEN_DATA.resolve()
    if resolved == forbidden or forbidden in resolved.parents:
        raise RuntimeError(
            f"refusing path under the forbidden decoy root {forbidden}: {resolved}"
        )
    return resolved


def replay_query(sql, db_path=None, **kwargs):
    """Run ``sql`` against a replay DB, RAISE if the DB resolves to the decoy root.

    This is the P0.1 hard-error arm. The decoy ``E:/1TradingApp/data/replaydata.duckdb``
    is a valid 12,288-byte duckdb file with **0 tables** — a query against it returns an
    empty result set and exits 0, i.e. silently wrong. So the path is checked BEFORE duckdb
    ever opens it, and a forbidden resolution raises RuntimeError rather than degrade.
    """
    db_path = REPLAY_DB if db_path is None else db_path
    safe = assert_not_forbidden(db_path)
    import duckdb  # local import: keeps _paths.py importable without duckdb

    con = duckdb.connect(str(safe), read_only=True, **kwargs)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def verify_anchor():
    """Assert REPO_ROOT is 'TradingTools v2' and report the resolved paths."""
    assert REPO_ROOT.name == "TradingTools v2", (
        f"anchor mismatch: REPO_ROOT={REPO_ROOT!r} (expected 'TradingTools v2')"
    )
    return {
        "repo_root": str(REPO_ROOT),
        "canonical_data": str(CANONICAL_DATA),
        "replay_db": str(REPLAY_DB),
        "canonical_exists": CANONICAL_DATA.exists(),
        "replay_db_exists": REPLAY_DB.exists(),
    }


# Every DB handed out must live in the canonical root, never the decoy.
for _db in ALL_DBS:
    assert_not_forbidden(_db)


if __name__ == "__main__":
    for _key, _value in verify_anchor().items():
        print(f"{_key}: {_value}")
