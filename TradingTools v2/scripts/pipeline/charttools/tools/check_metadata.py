#!/usr/bin/env python3
"""Verify charttools/sections/METADATA.json against the payloads it names.

Standalone: stdlib only. Resolves all paths relative to this script so it can
run from any cwd:

    python check_metadata.py

Prints one line per field:
    PASS <section> <field> <value>
    FAIL <section> <field> expected <x> got <y>
and ends with `METADATA OK` (exit 0) or `METADATA DRIFT` (exit 1).
"""

import json
import sys
from pathlib import Path

# charttools/  (parent of this tools/ directory)
CHARTTOOLS = Path(__file__).resolve().parent.parent
# Payload paths in METADATA.json are relative to the scripts/ directory,
# i.e. the parent of charttools/.
SCRIPTS = CHARTTOOLS.parent

FIELDS = [
    "instrument",
    "window_utc",
    "expected_bars",
    "sessions",
    "axis_minutes",
    "band_grid",
    "bins",
    "spike_markers",
]


def derive(payload):
    """Re-derive every metadata field from a chart payload."""
    return {
        "instrument": payload["instrument"],
        "window_utc": payload["window"]["utc"],
        "expected_bars": payload["window"]["expected_bars"],
        "sessions": payload["sessions"],
        "axis_minutes": len(payload["minutes"]),
        "band_grid": payload["band_grid"],
        "bins": len(payload["band_lookup"]),
        "spike_markers": sum(len(s["spike_minutes"]) for s in payload["series"]),
    }


def main():
    metadata_path = CHARTTOOLS / "sections" / "METADATA.json"
    if not metadata_path.is_file():
        print(f"METADATA DRIFT: missing {metadata_path}", file=sys.stderr)
        return 1

    metadata = json.loads(metadata_path.read_text())
    sections = metadata.get("sections", {})

    failures = 0
    for section, meta in sections.items():
        payload_path = SCRIPTS / meta["payload"]
        if not payload_path.is_file():
            print(f"FAIL {section} payload expected {payload_path} got <missing>")
            failures += 1
            continue
        payload = json.loads(payload_path.read_text())
        derived = derive(payload)

        for field in FIELDS:
            expected = derived[field]
            got = meta.get(field, "<missing>")
            if expected == got:
                print(f"PASS {section} {field} {expected}")
            else:
                print(f"FAIL {section} {field} expected {expected} got {got}")
                failures += 1

    if failures:
        print("METADATA DRIFT")
        return 1
    print("METADATA OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
