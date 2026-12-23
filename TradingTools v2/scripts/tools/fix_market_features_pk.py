"""One-off: rebuild market_features with feature_version in the PHYSICAL primary key.

WHY A REBUILD: DuckDB cannot ALTER a primary key. Measured 2026-11-22:
  ALTER TABLE ... DROP CONSTRAINT ... -> NotImplementedException
  ALTER TABLE ... ADD PRIMARY KEY (5 cols) -> "can have only one primary key"
So the only route is CREATE TABLE AS SELECT -> DROP -> RENAME -> ADD PK.

MEASURED (duckdb_upsert_test.py): ON CONFLICT (col, ...) works against a PRIMARY
KEY, so once the 5-column PK exists the store's upsert needs no change beyond the
``TABLES[...]["pk"]`` edit already made in core/store.py.

Run ONCE. No-op when the PK already contains feature_version.
"""
from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.GLOBAL_DB))
NEW_PK = ["instrument", "session_date", "interval", "window_start_utc", "feature_version"]


def current_pk(con) -> list[str]:
    rows = con.execute(
        "SELECT constraint_column_names FROM duckdb_constraints() "
        "WHERE table_name = 'market_features' AND constraint_type = 'PRIMARY KEY'"
    ).fetchall()
    return list(rows[0][0]) if rows else []


def main() -> int:
    probe = duckdb.connect(str(DB), read_only=True)
    have = current_pk(probe)
    total_before = probe.execute("SELECT count(*) FROM market_features").fetchone()[0]
    versions = probe.execute(
        "SELECT feature_version, count(*) FROM market_features GROUP BY 1 ORDER BY 1"
    ).fetchall()
    probe.close()

    print("current PK:", have)
    print("rows before:", total_before)
    for v, n in versions:
        print("   ", v, n)

    if "feature_version" in have:
        print("\nPK already correct -- nothing to do")
        return 0

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    bak = DB.with_name(f"{DB.name}.bak-pk-{stamp}")
    shutil.copy2(DB, bak)
    print("\nbackup:", bak.name, f"({bak.stat().st_size:,} bytes)")
    if bak.stat().st_size == 0:
        print("BACKUP EMPTY -- aborting")
        return 1

    con = duckdb.connect(str(DB), read_only=False)
    try:
        con.execute("BEGIN TRANSACTION")
        # CTAS keeps every column and row; the temp name avoids the rename dance
        # failing on an open transaction in DuckDB.
        con.execute("CREATE TABLE mf_rebuild AS SELECT * FROM market_features")
        con.execute("DROP TABLE market_features")
        con.execute("ALTER TABLE mf_rebuild RENAME TO market_features")
        cols = ", ".join(NEW_PK)
        con.execute(f"ALTER TABLE market_features ADD PRIMARY KEY ({cols})")
        con.execute("COMMIT")
        print("rebuilt, PK:", NEW_PK)
    except Exception as exc:  # noqa: BLE001
        try:
            con.execute("ROLLBACK")
        except Exception:  # noqa: BLE001
            pass
        print("REBUILD FAILED:", type(exc).__name__, str(exc)[:200])
        con.close()
        return 1

    print("\nnew PK:", current_pk(con))
    total_after = con.execute("SELECT count(*) FROM market_features").fetchone()[0]
    print("rows after:", total_after)
    for v, n in con.execute(
        "SELECT feature_version, count(*) FROM market_features GROUP BY 1 ORDER BY 1"
    ).fetchall():
        print("   ", v, n)

    # the legacy view must still resolve
    try:
        vn = con.execute("SELECT count(*) FROM market_features_30m").fetchone()[0]
        print("view market_features_30m rows:", vn)
    except Exception as exc:  # noqa: BLE001
        print("view check failed:", type(exc).__name__, str(exc)[:120])
    con.close()

    if total_after != total_before:
        print(f"\nROW COUNT CHANGED {total_before} -> {total_after}")
        return 1
    print("\nOK: PK migrated, row count preserved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())