"""P4.2 — commit T4 instance-table rows into the ``lessons`` table.

Read-only-safe by design: the module only maps CSV rows to lesson dicts and,
when explicitly asked (``--apply --db <path>``), writes to the DB whose path
was given. The live ``perf.db`` is hard-guarded against writes and is never
touched at import time.
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _paths import PERF_DB  # noqa: E402

CANONICAL_CSV = (
    Path(__file__).resolve().parents[2]
    / "miniend"
    / "rules"
    / "INSTANCE-TABLE-v1.csv"
)

INSERT_SQL = (
    "INSERT INTO lessons "
    "(session_id, kind, rule_ids, text, source_block_seq, payload, schema_version) "
    "VALUES (?, ?, ?, ?, ?, ?, ?)"
)


def load_rows_from_csv(path) -> list[dict]:
    """Read the instance table CSV into a list of row dicts (csv.DictReader)."""
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def t4_row_to_lesson(row: dict) -> dict:
    """Map one 25-column CSV row to a ``lessons``-table record."""
    raw_block_seq = row.get("block_seq")
    block_seq = "" if raw_block_seq is None else str(raw_block_seq).strip()
    if block_seq in ("UNLINKED", "", "-"):
        source_block_seq = None
    else:
        try:
            source_block_seq = int(block_seq)
        except (TypeError, ValueError):
            source_block_seq = None
    rule_ids = row["rule_ids"]
    if rule_ids == "-":
        rule_ids = None
    # v2 schema dropped the `kind` column: derive it from the lesson_id suffix
    # (T = trade observation, B = block feedback). v1 rows still carry the key.
    kind = row.get("kind")
    if not kind:
        lid = str(row.get("lesson_id", ""))
        if lid.endswith("-EOD"):
            kind = "lesson"
        elif "-B" in lid:
            kind = "feedback"
        else:
            kind = "observation"
    return {
        "session_id": f"{row['date']}_NQ",
        "kind": kind,
        "rule_ids": rule_ids,
        "text": row["lesson_text"],
        "source_block_seq": source_block_seq,
        "payload": json.dumps(row, ensure_ascii=False),
        "schema_version": 1,
    }


def _count_lessons(conn, lesson_id: str) -> int:
    """Count existing lessons whose payload ``lesson_id`` matches (JSON1, LIKE fallback)."""
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM lessons WHERE json_extract(payload,'$.lesson_id') = ?",
            (lesson_id,),
        ).fetchone()[0]
    except sqlite3.OperationalError:
        needle = json.dumps({"lesson_id": lesson_id})[1:-1]
        return conn.execute(
            "SELECT COUNT(*) FROM lessons WHERE payload LIKE ?",
            (f'%"{needle}"%',),
        ).fetchone()[0]


def _delete_lessons(conn, lesson_id: str) -> None:
    """Delete lessons whose payload ``lesson_id`` matches (JSON1, LIKE fallback)."""
    try:
        conn.execute(
            "DELETE FROM lessons WHERE json_extract(payload,'$.lesson_id') = ?",
            (lesson_id,),
        )
    except sqlite3.OperationalError:
        needle = json.dumps({"lesson_id": lesson_id})[1:-1]
        conn.execute(
            "DELETE FROM lessons WHERE payload LIKE ?",
            (f'%"{needle}"%',),
        )


def commit_lessons(rows, conn, replace=True) -> dict:
    """Commit mapped rows into ``lessons``; idempotent replace-by-lesson_id.

    Returns ``{"inserted": int, "replaced": int, "skipped": int}``.
    With ``replace=True``: existing rows for the same ``lesson_id`` are deleted
    first and re-inserted. With ``replace=False``: rows whose ``lesson_id``
    already exists are skipped. Everything runs inside a single transaction.
    """
    counts = {"inserted": 0, "replaced": 0, "skipped": 0}
    with conn:
        for row in rows:
            lesson = t4_row_to_lesson(row)
            lesson_id = row["lesson_id"]
            n = _count_lessons(conn, lesson_id)
            if replace:
                _delete_lessons(conn, lesson_id)
                counts["replaced"] += n
            elif n > 0:
                counts["skipped"] += 1
                continue
            conn.execute(
                INSERT_SQL,
                (
                    lesson["session_id"],
                    lesson["kind"],
                    lesson["rule_ids"],
                    lesson["text"],
                    lesson["source_block_seq"],
                    lesson["payload"],
                    lesson["schema_version"],
                ),
            )
            counts["inserted"] += 1
    return counts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Commit T4 instance-table rows to the lessons table (dry run by default)."
    )
    parser.add_argument(
        "--csv",
        default=str(CANONICAL_CSV),
        help="Path to the instance-table CSV (default: canonical INSTANCE-TABLE-v1.csv)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually write to the DB (requires --db); default is a dry run",
    )
    parser.add_argument(
        "--db",
        default=None,
        help="SQLite DB path to write to (required with --apply)",
    )
    args = parser.parse_args(argv)

    rows = load_rows_from_csv(args.csv)

    if not args.apply:
        for row in rows:
            print(
                f"LESSON {row['lesson_id']} | block={row['block_seq']} | kind={row['kind']}"
            )
        print(f"total={len(rows)}")
        return 0

    if args.db is None:
        parser.error("--apply requires --db <path>")

    db_path = Path(args.db).resolve()
    if db_path == Path(PERF_DB).resolve():
        print("refusing to write the live perf.db", file=sys.stderr)
        return 3

    conn = sqlite3.connect(db_path)
    try:
        counts = commit_lessons(rows, conn, replace=True)
    finally:
        conn.close()

    print(f"inserted={counts['inserted']} replaced={counts['replaced']} skipped={counts['skipped']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
