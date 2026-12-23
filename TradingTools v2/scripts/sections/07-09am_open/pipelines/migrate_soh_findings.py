"""Migrate 07-09am start_of_hour per-day rows into `section_findings`.

WHY
---
`report_start_of_hour.md` §6 carried 34 per-day rows (17 sessions x 2 anchors)
inline. They are measurements, not prose, and the section's own doctrine is that
evidence lives in `findings/` + the DB while `reports/` is OUTPUT ONLY.

Grain and why the anchor is in the payload
------------------------------------------
`section_findings` PK is `(section_id, tool, session_date)` -- there is no anchor
column. 07-09am measures TWO anchors (07:00 and 08:00) in one section, so one row
per (session, anchor) would collide. 10-11am sidesteps this by living in its own
`section_id` with a single anchor; 07-09am cannot.

So: **one row per session**, with `anchor` inside the payload. The payload nests
the full measurement (event / padding / coin_flip / aftermath) rather than a
flattened subset, because the whole point of moving this to the DB is that a new
filter becomes a re-slice of stored data instead of a rescan -- which is exactly
what the report's own footer promised and the Markdown could not deliver.

The base rung is stored (`ladder[0]`), matching what `summarise_soh.py` reads.
The other two rungs stay in `findings/start_of_hour.json`; they are a sensitivity
check on the same reading, not separate readings.

Usage:
    python migrate_soh_findings.py --dry-run     # show what would be written
    python migrate_soh_findings.py               # write
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent))

from core import store  # noqa: E402

SECTION_ID = "07-09am_open"
TOOL = "start_of_hour"
SOURCE_TOOL = "pipelines/scan_start_of_hour.py"
TOOL_VERSION = "soh/1"
#: The ALL-ANCHORS snapshot. It used to read start_of_hour.json (two anchors),
#: a byte-identical subset that has been deleted -- keeping two scans of one
#: measurement is how populations drift apart.
FINDINGS = HERE.parent / "findings" / "start_of_hour_all.json"
#: Only these anchors belong to THIS section. Writing all eight would collide
#: on the PK (section_id, tool, session_date): 8 anchors share 17 dates, so
#: last-anchor-wins would silently keep one and discard seven.
OWNED = ("07:00", "08:00")


def _payload(rec: dict) -> dict:
    """One session's reading: the base rung's measurement, plus its anchor.

    `ladder[0]` is the anchor_tolerance_minutes=0 rung -- the strict reading.
    The wider rungs are a sensitivity check on the same event and stay in
    findings/; storing all three would triple the rows without adding a grain.
    """
    ladder = rec.get("ladder") or []
    base = ladder[0] if ladder else {}
    result = base.get("result") or {}
    # `ladder[0].result` IS the measurement (status/cfg/event/padding/
    # coin_flip/aftermath) -- it is not wrapped in a "measurement" key, though
    # the record ALSO carries the same shape at rec["measurement"]. Reading
    # result.get("measurement") returned None and the payload stored an empty
    # dict: a write that reported success while moving nothing.
    measurement = result or rec.get("measurement") or {}
    if not measurement.get("event") and not measurement.get("status"):
        raise SystemExit(
            f"{rec.get('date')} {rec.get('anchor')}: no measurement in record -- "
            f"refusing to write an empty row"
        )
    return {
        "date": rec.get("date"),
        "anchor": rec.get("anchor"),
        "status": measurement.get("status") or rec.get("status"),
        "anchor_tolerance_minutes": base.get("anchor_tolerance_minutes"),
        "cfg": measurement.get("cfg") or rec.get("cfg"),
        "measurement": measurement,
        "window_leg_count": rec.get("window_leg_count"),
        "spikes": rec.get("spikes"),
    }


def _config_hash(records: list[dict]) -> str:
    """Hash of the cfg blocks, so a changed config is detectable."""
    blobs = sorted(
        json.dumps(r.get("cfg") or {}, sort_keys=True, default=str) for r in records
    )
    return hashlib.sha256("|".join(blobs).encode("utf-8")).hexdigest()


def build() -> tuple[list[dict], dict]:
    doc = json.loads(FINDINGS.read_text(encoding="utf-8"))
    records = [r for r in doc["records"] if r["anchor"] in OWNED]
    grouped: dict[str, list[dict]] = {}
    for rec in records:
        grouped.setdefault(rec["date"], []).append(rec)

    rows: list[dict] = []
    for day, recs in sorted(grouped.items()):
        anchors = sorted(r["anchor"] for r in recs)
        rows.append({
            "session_date": day,
            "payload": {
                "anchors": anchors,
                # one entry per anchor; the base rung of each
                "readings": {r["anchor"]: _payload(r) for r in recs},
            },
        })
    return rows, {
        "source": str(FINDINGS.relative_to(HERE.parent)),
        # the FILE declares eight anchors; this section owns two. Reporting the
        # file-level list here read as if 07-09am had migrated all eight.
        "anchors": sorted({r["anchor"] for r in records}),
        "population": doc.get("population"),
        "records": len(records),
        "sessions": len(rows),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="print; write nothing")
    a = ap.parse_args(argv)

    rows, prov = build()
    if not rows:
        print("no records to migrate", file=sys.stderr)
        return 1

    cfg_hash = _config_hash(
        [r for row in rows for r in row["payload"]["readings"].values()]
    )
    now = store.now_utc()
    print(f"[soh] {prov['sessions']} sessions, {prov['records']} records, "
          f"anchors={prov['anchors']}, cfg_hash={cfg_hash[:12]}")

    if a.dry_run:
        for row in rows:
            print(f"  {row['session_date']}  anchors={row['payload']['anchors']}")
        return 0

    for row in rows:
        store.write_finding(
            SECTION_ID, TOOL, row["session_date"], row["payload"],
            cfg_hash, SOURCE_TOOL, TOOL_VERSION, now,
        )
    print(f"[soh] wrote {len(rows)} row(s) to section_findings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())