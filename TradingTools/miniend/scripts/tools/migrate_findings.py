"""Migrate section evidence JSONs into `global_processed.duckdb` → `section_findings`.

The DB already holds 12-1pm's two report files, exploded to one row per date
(34 rows). This tool generalises exactly that: every evidence file is classified by
GRAIN first, and a file whose grain is "the whole corpus" is REFUSED rather than
given an invented date.

Grain rules (measured from the corpus on 2026-11-16):
  * ``per_date``  — the filename carries ``YYYY-MM-DD`` → one row for that date.
  * ``date_map``  — the JSON's top-level keys are ISO dates → one row per date key
                    (this is how 12-1pm's ``event_1200_events.json`` became 17 rows).
  * ``aggregate`` — neither → NOT migrated. It has no single session_date, and
                    inventing one would put a fabricated date in a PK column.
                    Reported by ``--plan`` with the reason, never silently dropped.

Tool naming must match the rows already in the DB or the same evidence would land
twice under two names: ``event_<window>_<tool>.json`` → ``<tool>``
(``event_1200_events.json`` → ``events``, matching the existing 34 rows).

Usage (from TradingTools/miniend/scripts):
    python tools/migrate_findings.py --plan          # classify, write nothing
    python tools/migrate_findings.py --write         # upsert every migratable row
    python tools/migrate_findings.py --check         # disk vs DB, exit 1 on drift
    python tools/migrate_findings.py --plan --section 10-11am_open
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
sys.path.insert(0, str(SCRIPTS))

from core import store  # noqa: E402

DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
WINDOW_PREFIX_RE = re.compile(r"^event_\d{4}_")
SECTION_DIR_RE = re.compile(r"^\d")

#: Evidence roots, in the order the plan names them. `chart/` is excluded on
#: purpose: those are rendered payloads, not findings.
EVIDENCE_SUBDIRS = ("findings", "reports", "context/findings")

TOOL_VERSION = "migrate_findings/1"


def section_id_of(dirname: str) -> str:
    """'12-1pm_open' -> '12-1pm' (the DB's convention; the column names the section)."""
    return dirname[:-5] if dirname.endswith("_open") else dirname


def tool_of(path: Path) -> str:
    """Evidence filename -> the tool name already used in the DB."""
    stem = path.stem
    stem = DATE_RE.sub("", stem)
    stem = WINDOW_PREFIX_RE.sub("", stem)
    stem = re.sub(r"_+", "_", stem).strip("_")
    if stem.endswith("_all"):
        stem = stem[: -len("_all")]
    return stem or "unknown"


def classify(path: Path) -> tuple[str, object]:
    """Return (grain, dates_or_reason) WITHOUT guessing a date."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return "unreadable", f"{type(exc).__name__}: {exc}"

    named = DATE_RE.search(path.name)
    if named:
        return "per_date", [named.group(1)]

    if isinstance(doc, dict) and doc:
        keys = [str(k) for k in doc]
        date_keys = [k for k in keys if ISO_DATE_RE.match(k)]
        # Two or more date keys is a per-date map even when a summary block sits
        # beside them (`event_1200_events.json` carries a `population` sibling and
        # still produced the DB's existing 34 rows). Non-date keys are NOT migrated
        # and never get a date invented for them.
        if len(date_keys) >= 2:
            return "date_map", sorted(date_keys)

    return "aggregate", "no date in filename and no date-keyed top level"


def content_hash(path: Path) -> str:
    """Deterministic identity of the evidence bytes (goes in the config_hash column)."""
    return hashlib.md5(path.read_bytes()).hexdigest()[:16]


def collect(sections: list[str] | None = None) -> list[dict]:
    """Every evidence file on disk, classified. Pure inspection — writes nothing."""
    found: list[dict] = []
    for section_dir in sorted(p for p in SCRIPTS.iterdir() if p.is_dir()):
        if not SECTION_DIR_RE.match(section_dir.name):
            continue
        if sections and section_dir.name not in sections:
            continue
        for sub in EVIDENCE_SUBDIRS:
            root = section_dir / sub
            if not root.is_dir():
                continue
            for path in sorted(root.rglob("*.json")):
                if "payload" in path.name.lower():
                    continue                      # rendered chart payloads are not findings
                grain, detail = classify(path)
                found.append({
                    "path": path,
                    "rel": path.relative_to(SCRIPTS).as_posix(),
                    "section_id": section_id_of(section_dir.name),
                    "section_dir": section_dir.name,
                    "tool": tool_of(path),
                    "grain": grain,
                    "detail": detail,
                })
    return found


def rows_for(item: dict) -> list[tuple[str, str]]:
    """(session_date, payload_key) pairs this file contributes."""
    if item["grain"] == "per_date":
        return [(item["detail"][0], item["detail"][0])]
    if item["grain"] == "date_map":
        return [(d, d) for d in item["detail"]]
    return []


def db_counts() -> dict[tuple[str, str], int]:
    """(section_id, tool) -> rows already stored."""
    with store.readonly() as con:
        rows = con.execute(
            "SELECT section_id, tool, count(*) FROM section_findings GROUP BY 1, 2"
        ).fetchall()
    return {(str(s), str(t)): int(n) for s, t, n in rows}


def do_plan(items: list[dict], verbose: bool = True) -> int:
    by_grain: dict[str, int] = {}
    expected: dict[tuple[str, str], set[str]] = {}
    for item in items:
        by_grain[item["grain"]] = by_grain.get(item["grain"], 0) + 1
        for date, _key in rows_for(item):
            expected.setdefault((item["section_id"], item["tool"]), set()).add(date)

    print(f"files: {len(items)}")
    for grain in sorted(by_grain):
        print(f"  {grain:10s} {by_grain[grain]}")
    print(f"rows expected: {sum(len(v) for v in expected.values())}")
    if verbose:
        for (sec, tool), dates in sorted(expected.items()):
            print(f"  {sec:10s} {tool:24s} {len(dates):3d} dates  "
                  f"{min(dates)} .. {max(dates)}")
    aggregates = [i for i in items if i["grain"] in ("aggregate", "unreadable")]
    if aggregates:
        print(f"\nNOT migratable ({len(aggregates)}) — no single session_date:")
        for item in aggregates:
            print(f"  {item['rel']}\n      {item['detail']}")
    return 0


def do_write(items: list[dict]) -> int:
    written = skipped = 0
    for item in items:
        pairs = rows_for(item)
        if not pairs:
            skipped += 1
            continue
        try:
            doc = json.loads(item["path"].read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"FAIL {item['rel']}: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 2
        chash = content_hash(item["path"])
        for date, key in pairs:
            payload = doc[key] if item["grain"] == "date_map" else doc
            store.write_finding(
                section_id=item["section_id"],
                tool=item["tool"],
                session_date=date,
                payload=payload,
                config_hash=chash,
                source_tool=item["rel"],
                tool_version=TOOL_VERSION,
                derived_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            written += 1
    print(f"wrote {written} row(s); {skipped} file(s) skipped as aggregate")
    return 0


def do_check(items: list[dict]) -> int:
    expected: dict[tuple[str, str], set[str]] = {}
    for item in items:
        for date, _key in rows_for(item):
            expected.setdefault((item["section_id"], item["tool"]), set()).add(date)
    actual = db_counts()

    drift = 0
    for key in sorted(set(expected) | set(actual)):
        want = len(expected.get(key, ()))
        have = actual.get(key, 0)
        if want != have:
            drift += 1
            print(f"DRIFT {key[0]}/{key[1]}: disk expects {want}, DB has {have}")
    total_want = sum(len(v) for v in expected.values())
    total_have = sum(actual.values())
    if drift:
        print(f"CHECK FAILED — {drift} (section, tool) pair(s) drift; "
              f"rows disk={total_want} db={total_have}")
        return 1
    print(f"FINDINGS OK — {len(expected)} (section, tool) pairs, {total_have} rows, "
          f"disk and DB agree")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="classify only (default)")
    mode.add_argument("--write", action="store_true", help="upsert migratable rows")
    mode.add_argument("--check", action="store_true", help="disk vs DB, exit 1 on drift")
    ap.add_argument("--section", action="append", default=None,
                    help="limit to a section directory (repeatable)")
    ap.add_argument("--quiet", action="store_true", help="summary lines only")
    args = ap.parse_args(argv)

    items = collect(args.section)
    if not items:
        print("no evidence files found", file=sys.stderr)
        return 2
    if args.write:
        return do_write(items)
    if args.check:
        return do_check(items)
    return do_plan(items, verbose=not args.quiet)


if __name__ == "__main__":
    raise SystemExit(main())
