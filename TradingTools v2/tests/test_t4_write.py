"""
Tests for scripts/core/t4_write.py + scripts/core/commit_lessons.py — P4.3.

Covers (tmp paths only; never the live perf.db, never the canonical CSV):
1. build_rows returns 57 rows: 40 T01..T40 + 17 B01..B17, ids unique.
2. Header equals the 34 spec columns in order; every data row has 34 cells.
3. Every verdict non-empty and in {VIOLATED, COMPLIED, CLEAN, UNKNOWN};
   at least one COMPLIED and at least one VIOLATED.
4. Facet cells A1..C4 never blank ('?' allowed).
5. write_csv twice to two tmp files -> byte-identical.
6. commit_lessons on a tmp sqlite DB with the lessons schema: 57 inserted,
   re-run stays 57 (replace, not append), 57 distinct lesson_ids,
   second call reports replaced == 57.
7. Live perf.db mtime/size/hash unchanged across build_rows (no DB write).

Stdlib + pytest only. READ-ONLY with respect to the live databases.
"""

from __future__ import annotations

import csv
import hashlib
import sqlite3
import sys
from pathlib import Path

import pytest

# Bootstrap the v2 tree (tests/test_t4_write.py -> parents[1] == v2 root),
# then the core package dir so `t4_write` / `commit_lessons` import
# without a package (mirrors test_measure_facets.py).
V2_ROOT = Path(__file__).resolve().parents[1]
CORE = V2_ROOT / "scripts" / "core"
for _p in (str(V2_ROOT), str(CORE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _paths import PERF_DB  # noqa: E402
from t4_write import COLUMNS, build_rows, write_csv  # noqa: E402
from commit_lessons import commit_lessons, load_rows_from_csv, t4_row_to_lesson  # noqa: E402

SESSION = "2026-11-26"

# The 25 columns, in lesson-template.md §1 order (spec P4.1, verbatim).
EXPECTED_COLUMNS = [
    "lesson_id",
    "date",
    "time_utc",
    "window",
    "verdict",
    "block_seq",
    "prediction_ref",
    "observation_ref",
    "trade_ref",
    "event_desc",
    "lesson_text",
    "rule_ids",
    "cluster",
    "A1",
    "A2",
    "A3",
    "A4",
    "B1",
    "B2",
    "B3",
    "B4",
    "C1",
    "C2",
    "C3",
    "C4",
    "outcome",
    "mae_usd",
    "mfe_usd",
    "pnl_usd",
    "exit_type",
    "duration_sec",
    "recurrence_count",
    "escalation_state",
    "source",
]

ALLOWED_VERDICTS = {"VIOLATED", "COMPLIED", "CLEAN", "UNKNOWN"}

FACT_COLS = ("A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4")

# Exact `lessons` schema from spec P4.2, as confirmed on disk in perf.db.
LESSONS_SCHEMA = """
CREATE TABLE lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,
    kind TEXT,
    rule_ids TEXT,
    text TEXT,
    source_block_seq INTEGER,
    payload TEXT,
    schema_version INTEGER DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now'))
)
"""


def _make_tmp_lessons_db(tmp_path: Path) -> sqlite3.Connection:
    """Create a fresh tmp sqlite DB with the exact lessons schema."""
    conn = sqlite3.connect(str(tmp_path / "lessons_test.db"))
    conn.execute(LESSONS_SCHEMA)
    conn.commit()
    return conn


def _perf_db_fingerprint(path: Path) -> tuple:
    """(mtime_ns, size, sha256 of first 64KB) of a file."""
    st = path.stat()
    with open(path, "rb") as fh:
        head = fh.read(64 * 1024)
    return (st.st_mtime_ns, st.st_size, hashlib.sha256(head).hexdigest())


def test_row_counts_and_ids() -> None:
    rows = build_rows(SESSION)
    assert len(rows) == 57

    trade_ids = [r["lesson_id"] for r in rows[:40]]
    assert trade_ids == [f"L-{SESSION}-T{n:02d}" for n in range(1, 41)]

    block_ids = [r["lesson_id"] for r in rows[40:]]
    assert block_ids == [f"L-{SESSION}-B{n:02d}" for n in range(1, 18)]

    all_ids = [r["lesson_id"] for r in rows]
    assert len(all_ids) == len(set(all_ids)), "lesson ids must be unique"


def test_header_and_width(tmp_path: Path) -> None:
    assert COLUMNS == EXPECTED_COLUMNS
    assert len(COLUMNS) == 34

    rows = build_rows(SESSION)
    out = tmp_path / "instance.csv"
    write_csv(rows, out)

    with open(out, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        assert header == COLUMNS, f"header mismatch: {header!r}"
        data_rows = list(reader)
    assert len(data_rows) == 57
    for i, row in enumerate(data_rows):
        assert len(row) == 34, f"data row {i}: expected 34 cells, got {len(row)}"


def test_verdicts_nonempty_and_allowed() -> None:
    rows = build_rows(SESSION)
    for row in rows:
        assert row["verdict"] != ""
        assert row["verdict"] in ALLOWED_VERDICTS, f"bad verdict {row['verdict']!r}"

    verdicts = [r["verdict"] for r in rows]
    assert any(v == "COMPLIED" for v in verdicts), "expected at least one COMPLIED"
    assert any(v == "VIOLATED" for v in verdicts), "expected at least one VIOLATED"


def test_facets_never_blank() -> None:
    rows = build_rows(SESSION)
    for i, row in enumerate(rows):
        for col in FACT_COLS:
            assert row[col] != "", f"row {i} ({row['lesson_id']}): {col} is blank"


def test_rerun_byte_identical(tmp_path: Path) -> None:
    rows = build_rows(SESSION)
    p1 = tmp_path / "run1.csv"
    p2 = tmp_path / "run2.csv"
    write_csv(rows, p1)
    write_csv(rows, p2)
    assert p1.read_bytes() == p2.read_bytes()


def test_commit_lessons_idempotent_on_tmp_db(tmp_path: Path) -> None:
    conn = _make_tmp_lessons_db(tmp_path)
    rows = build_rows(SESSION)
    # Production path: commit_lessons consumes CSV rows (strings); the
    # build_rows dicts carry int block_seq, which t4_row_to_lesson does not
    # accept. Round-trip through the CSV on a tmp path.
    csv_path = tmp_path / "instance.csv"
    write_csv(rows, csv_path)
    rows = load_rows_from_csv(csv_path)
    assert len(rows) == 57

    first = commit_lessons(rows, conn, replace=True)
    assert first["inserted"] == 57, f"first commit should insert 57, got {first}"
    count1 = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    assert count1 == 57, f"expected 57 after first commit, got {count1}"

    second = commit_lessons(rows, conn, replace=True)
    count2 = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    assert count2 == 57, f"expected 57 after second commit (replace), got {count2}"

    ids = [
        r[0]
        for r in conn.execute("SELECT json_extract(payload, '$.lesson_id') FROM lessons")
    ]
    assert len(ids) == 57
    assert len(set(ids)) == 57, "lesson_ids in payload must be distinct"

    assert second["replaced"] == 57, f"second call must replace all 57, got {second}"
    conn.close()


def test_commit_lessons_accepts_build_rows_dicts(tmp_path: Path) -> None:
    """commit_lessons must accept T4 row dicts straight from build_rows (int/str/None block_seq)."""
    rows = build_rows(SESSION)
    assert len(rows) == 57

    assert t4_row_to_lesson(rows[0])["source_block_seq"] == 1
    unlinked = [x for x in rows if x["block_seq"] == "UNLINKED"]
    assert unlinked, "expected at least one UNLINKED trade row"
    assert t4_row_to_lesson(unlinked[0])["source_block_seq"] is None

    conn = _make_tmp_lessons_db(tmp_path)
    first = commit_lessons(rows, conn, replace=True)
    count1 = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    assert count1 == 57, f"expected 57 after first commit, got {count1}"

    second = commit_lessons(rows, conn, replace=True)
    count2 = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    assert count2 == 57, f"expected 57 after second commit (replace), got {count2}"
    assert second["replaced"] == 57, f"second call must replace all 57, got {second}"
    conn.close()


def test_live_perf_db_untouched() -> None:
    assert PERF_DB.exists(), f"perf.db must exist for this test: {PERF_DB}"
    before = _perf_db_fingerprint(PERF_DB)

    build_rows(SESSION)  # read-only: opens perf.db + replaydata.duckdb, writes no CSV

    after = _perf_db_fingerprint(PERF_DB)
    assert before == after, (
        f"perf.db changed across build_rows: {before!r} -> {after!r}"
    )
