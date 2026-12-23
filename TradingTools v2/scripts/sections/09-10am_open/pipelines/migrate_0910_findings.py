"""Migrate 09-10am per-family, per-session evidence into `section_findings`.

WHY
---
`event_data/normalized/<family>/<date>.json` held 157 files (8 families x ~20
dates, outcomes 17). They are measurements, and the section's doctrine is that
evidence lives in the DB while `reports/` is output only. This script moves the
whole tree into `global_processed.duckdb` so `event_data/` can be retired.

GRAIN
-----
`section_findings` PK is `(section_id, tool, session_date, window_name)`. A
session-level reading writes `window_name=''`. Eight families map to eight `tool`
values; **one row per (session, family)** with the file's JSON nested IN FULL as
the payload -- not a flattened subset. That keeps the per-date tree lossless: a
new filter is a re-slice of stored data, not a rescan.

`normalized_15s` IS NOT A NINTH TOOL
------------------------------------
`tools/event_london_opening.py` produces BOTH `london_open` and `normalized_15s`
in one run (plan D-B/C). So the 15-second evidence is nested INSIDE the
`london_open` payload under the key ``normalized_15s`` (``null`` when the
per-date file is absent). Every other record key stays at the top level of the
payload, so a reader of ``london_open`` sees the JSON file's shape plus one
nested key. This is what `pipelines/build_event_data.py` writes going forward and
what `render_parts/report_parts/common.py` reads back.

Usage:
    python migrate_0910_findings.py --dry-run     # print; write nothing
    python migrate_0910_findings.py               # write
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))          # 09-10am_open/
sys.path.insert(0, str(HERE.parent.parent.parent))   # scripts/ -- core/ lives there

from core import store  # noqa: E402

SECTION_ID = "09-10am_open"
SOURCE_TOOL = "pipelines/build_event_data.py"
TOOL_VERSION = "0910/1"
FAMILIES = (
    "0900_0910",
    "0915_1000",
    "0919_drop",
    "box_flag",
    "event_length",
    "london_open",
    "outcomes",
    "phase",
)
NORMALIZED = HERE.parent / "event_data" / "normalized"
NORMALIZED_15S = HERE.parent / "event_data" / "normalized_15s"
#: 07-09am's rows must be untouched by this migration (proven before AND after).
PROTECTED_SECTION = "07-09am"
PROTECTED_EXPECTED = 17


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _config_hash(records: list[dict[str, Any]]) -> str:
    """sha256 over the sorted canonical JSON of each record's config identity.

    ``module_version`` + ``coverage`` + ``windows`` is the part of a record that
    says WHAT was measured and over WHICH window; it is what changes when a
    scanner or a window is edited. Hashing it makes a config change detectable.
    """
    blobs = sorted(
        json.dumps(
            {key: rec.get(key) for key in ("module_version", "coverage", "windows")},
            sort_keys=True,
            separators=(",", ":"),
            default=str,
        )
        for rec in records
    )
    return hashlib.sha256("|".join(blobs).encode("utf-8")).hexdigest()


def build() -> tuple[list[dict[str, Any]], dict[str, dict[str, int]], str]:
    """Return (rows, per-family source/row counts, config_hash)."""
    rows: list[dict[str, Any]] = []
    counts: dict[str, dict[str, int]] = {}
    config_records: list[dict[str, Any]] = []

    for family in FAMILIES:
        files = sorted((NORMALIZED / family).glob("*.json"))
        counts[family] = {"source": len(files), "rows": 0}
        for path in files:
            record = _load(path)
            day = path.stem
            payload: dict[str, Any] = record
            if family == "london_open":
                norm_path = NORMALIZED_15S / f"{day}.json"
                norm15 = _load(norm_path) if norm_path.exists() else None
                payload = {**record, "normalized_15s": norm15}
                if norm15 is not None:
                    config_records.append(norm15)
            rows.append({"tool": family, "session_date": day, "payload": payload})
            counts[family]["rows"] += 1
            config_records.append(record)

    return rows, counts, _config_hash(config_records)


def _count_protected() -> int:
    return len(store.read_rows("section_findings", section_id=PROTECTED_SECTION))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="print; write nothing")
    args = ap.parse_args(argv)

    rows, counts, cfg_hash = build()
    if not rows:
        print("no records to migrate", file=sys.stderr)
        return 1

    total_source = sum(c["source"] for c in counts.values())
    total_rows = sum(c["rows"] for c in counts.values())
    print(
        f"[0910] {len(FAMILIES)} families, {total_rows} row(s) from "
        f"{total_source} file(s), cfg_hash={cfg_hash[:12]}"
    )

    if args.dry_run:
        for family in FAMILIES:
            c = counts[family]
            print(f"  {family:<12s} source={c['source']:>3d}  would-write={c['rows']:>3d}")
        return 0

    before = _count_protected()
    now = store.now_utc()
    written: dict[str, int] = {}
    for row in rows:
        store.write_finding(
            SECTION_ID,
            row["tool"],
            row["session_date"],
            row["payload"],
            cfg_hash,
            SOURCE_TOOL,
            TOOL_VERSION,
            now,
        )
        written[row["tool"]] = written.get(row["tool"], 0) + 1

    after = _count_protected()
    print(
        f"[0910] wrote {len(rows)} row(s) to section_findings "
        f"(section_id={SECTION_ID})"
    )
    for family in FAMILIES:
        print(
            f"  {family:<12s} written={written.get(family, 0):>3d}  "
            f"source={counts[family]['source']:>3d}"
        )
    print(f"[0910] section_id='{PROTECTED_SECTION}' rows before={before} after={after}")

    if after != before or after != PROTECTED_EXPECTED:
        print(
            f"[0910] ERROR: {PROTECTED_SECTION} rows changed "
            f"({before} -> {after}); expected {PROTECTED_EXPECTED} untouched",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
