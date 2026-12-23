"""orchestrator/run.py — RETIRED. A hard stop, not a shim.

WHY THIS FILE IS NOW AN ERROR
-----------------------------
It used to map two modules:

  early_london -> 07-09am_open/early_london_measurement.py
  late_hour    -> 10-11am_open/context/late_hour_cli.py

`early_london_measurement.py` was RETIRED 2026-09-30 (4 of its 5 windows
duplicated `market_features_30m`, which already covers 06:00-13:00 across
17 sessions). So the only module this file could actually run had already
been deleted, and the surviving `late_hour` branch raised SystemExit
anyway -- it never wrote a result.

Leaving a MODULES table full of dead paths is how a section ends up
"working" because nothing checks whether the file it names exists. This
entry point is now refused outright.

USE INSTEAD

    python orchestrator/run_all.py            # build or check every section
    python orchestrator/run_reports.py --all  # just the report runners

Both dispatch through each section's own run_section.py, which validates
its evidence and reports drift instead of pointing at hardcoded filenames.
"""
from __future__ import annotations

import sys

MESSAGE = __doc__.split("USE INSTEAD")[0].strip()


def main() -> int:
    print("ERROR: orchestrator/run.py is RETIRED and will not run.", file=sys.stderr)
    print(MESSAGE, file=sys.stderr)
    print(
        "\nUse:\n"
        "  python orchestrator/run_all.py            # build or check every section\n"
        "  python orchestrator/run_reports.py --all  # just the report runners\n",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
