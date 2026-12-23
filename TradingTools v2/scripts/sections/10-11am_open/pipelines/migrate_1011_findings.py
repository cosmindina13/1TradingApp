"""Migrate 10-11am per-family, per-session evidence into `section_findings`.

WHY
---
`findings/` holds three complete per-date families (17 files each) that are
MEASUREMENTS: the event data, the phase legs, and the start-of-hour anchor
read. The section's doctrine is that evidence lives in the DB while `reports/`
is output only, so those 51 files move into `global_processed.duckdb` and stop
being the authority a reader globs. `--dry-run` prints what would happen and
writes nothing.

GRAIN
-----
`section_findings` PK is `(section_id, tool, session_date, window_name)`. Every
family here measures a WHOLE session, so `window_name=''` and the grain is one
row per (tool, session_date): 3 tools x 17 dates = 51 rows.

  tool             source files                          date rule
  --------------   ---------------------------------   ----------------------------
  event_data       findings/2026-*_event_data.json     stem minus suffix "_event_data"
  phase            findings/2026-*_phase.json          stem minus suffix "_phase"
  start_of_hour    findings/start_of_hour_2026-*.json  stem minus prefix "start_of_hour_"

`session_date` is parsed from the FILENAME stem via an explicit per-family
suffix/prefix strip, never from inside the payload -- a payload may state the
wrong date, and the file name is what the old glob-based reader keyed on.
`payload` is the file's JSON nested IN FULL: a new filter is a re-slice of
stored data, not a rescan.

WHAT STAYS A FILE (and why)
---------------------------
The cross-day aggregates and non-per-session files have NO session grain, so
they cannot key a row here and are not migrated:

    findings/aggregate_event_data.json    findings/aggregate_phase.json
    findings/spike_measurements_1011.json findings/shape_*.json
    findings/start_of_hour_all.json

They are section-wide summaries (one row would claim a session it does not
have), and `run_section.py --check` still reads them as files for the
aggregate/staleness gates.

Usage:
    python migrate_1011_findings.py --dry-run     # print; write nothing
    python migrate_1011_findings.py               # write (idempotent)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))          # 10-11am_open/
sys.path.insert(0, str(HERE.parent.parent.parent))   # scripts/ -- core/ lives there

from core import store  # noqa: E402

SECTION_ID = "10-11am_open"
SOURCE_TOOL = "pipelines/migrate_1011_findings.py"
TOOL_VERSION = "1011/1"
FINDINGS = HERE.parent / "findings"
FAMILIES = (
    "event_data",
    "phase",
    "start_of_hour",
)
#: Per-family (glob, strip, kind) rules: the date is the stem with the named
#: suffix (or prefix) removed -- explicit, no regex.
_FAMILY_STEPS = {
    "event_data": ("2026-*_event_data.json", "_event_data", "suffix"),
    "phase": ("2026-*_phase.json", "_phase", "suffix"),
    "start_of_hour": ("start_of_hour_2026-*.json", "start_of_hour_", "prefix"),
}
#: These sections' rows must be untouched by this migration (proven before AND after).
PROTECTED_SECTIONS = ("07-09am", "09-10am_open")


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
        glob, strip, kind = _FAMILY_STEPS[family]
        files = sorted(FINDINGS.glob(glob))
        counts[family] = {"source": len(files), "rows": 0}
        for path in files:
            record = _load(path)
            stem = path.stem
            if kind == "suffix":
                day = stem.removesuffix(strip)
            else:
                day = stem.removeprefix(strip)
            payload: dict[str, Any] = record
            rows.append({"tool": family, "session_date": day, "payload": payload})
            counts[family]["rows"] += 1
            config_records.append(record)

    return rows, counts, _config_hash(config_records)


def _count_protected(section_id: str) -> int:
    return len(store.read_rows("section_findings", section_id=section_id))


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
        f"[1011] {len(FAMILIES)} families, {total_rows} row(s) from "
        f"{total_source} file(s), cfg_hash={cfg_hash[:12]}"
    )

    if args.dry_run:
        for family in FAMILIES:
            c = counts[family]
            src = c["source"]; rws = c["rows"]
            print(f"  {family:<12s} source={src:>3d}  would-write={rws:>3d}")
        return 0

    before = {s: _count_protected(s) for s in PROTECTED_SECTIONS}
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

    after = {s: _count_protected(s) for s in PROTECTED_SECTIONS}
    print(
        f"[1011] wrote {len(rows)} row(s) to section_findings "
        f"(section_id={SECTION_ID})"
    )
    for family in FAMILIES:
        c = counts[family]
        print(
            f"  {family:<12s} written={written.get(family, 0):>3d}  "
            f"source={c['source']:>3d}"
        )
    for s in PROTECTED_SECTIONS:
        print(f"[1011] section_id='{s}' rows before={before[s]} after={after[s]}")

    for s in PROTECTED_SECTIONS:
        if after[s] != before[s]:
            print(
                f"[1011] ERROR: {s} rows changed "
                f"({before[s]} -> {after[s]}); expected untouched",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
