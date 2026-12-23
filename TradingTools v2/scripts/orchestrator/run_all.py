"""run_all.py — build or check EVERY section, in one command.

WHY THIS REPLACES THE OLD ORCHESTRATOR
--------------------------------------
`orchestrator/run.py` pointed at `07-09am_open/early_london_measurement.py`,
which was RETIRED on 2026-09-30 (it duplicated `market_features_30m` on 4 of
its 5 windows). Invoking it failed. `orchestrator/run_reports.py` called each
section's build modules directly, which means it can never pick up a section
runner, and it cannot run a `--check` at all.

This file calls the SIX `run_section.py` entry points -- the one command
per section -- so the orchestrator and a human run exactly the same code.

    python run_all.py            # rebuild every section, then check all
    python run_all.py --check    # check every section, write nothing
    python run_all.py --section 09-10am_open
    python run_all.py --reports-only

EXIT CODE IS THE POINT
---------------------
0 = every section passed its own check.
1 = at least one section FAILED. The failing section's own output is already
printed by its runner; this adds a summary line naming it. A non-zero exit
from any section is never swallowed -- a report that quotes evidence from a
broken build is worse than no report.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

#: the six time-window sections, in clock order
SECTIONS = [
    "07-09am_open",
    "09-10am_open",
    "10-11am_open",
    "11-12am_open",
    "12-1pm_open",
    "1-230pm_open",
    # The 30-minute feature product is not a time section -- it claims no
    # window and no section cites it until a claim beats its null. It joins
    # this list because it has the same run_section.py contract (stages,
    # renderers, --check, exit 2 on drift) and must be gated with the rest.
    "shared_features",
]

PY = "E:/1TradingApp/.venv/Scripts/python.exe"


def run_one(section: str, args: list[str]) -> tuple[int, str]:
    # v2 layout: the six time sections live under scripts/sections/<name>/;
    # the shared_features product sits directly under scripts/.
    cand = ROOT / "sections" / section / "run_section.py"
    if not cand.exists():
        cand = ROOT / section / "run_section.py"
    runner = cand
    if not runner.exists():
        return 2, f"{section}: no run_section.py"
    proc = subprocess.run(
        [PY, str(runner), *args],
        capture_output=True, text=True, cwd=str(runner.parent),
    )
    tail = (proc.stdout or "").strip().splitlines()
    summary = tail[-1].strip() if tail else ""
    if proc.returncode != 0:
        for line in (proc.stderr or "").strip().splitlines()[-3:]:
            print(f"    {line}")
    return proc.returncode, summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--section", action="append", choices=SECTIONS,
                    help="limit to one section (repeatable)")
    ap.add_argument("--check", action="store_true",
                    help="check only; write nothing")
    ap.add_argument("--reports-only", action="store_true")
    a = ap.parse_args()

    sections = a.section or SECTIONS
    passthrough = ["--check"] if a.check else (
        ["--reports-only"] if a.reports_only else [])

    print(f"miniend sections: {len(sections)}  "
          f"mode: {passthrough[0] if passthrough else 'full rebuild'}")
    print(f"started {datetime.now(timezone.utc).isoformat()}\n")

    results: list[tuple[str, int, str]] = []
    for section in sections:
        print(f"=== {section}")
        code, summary = run_one(section, passthrough)
        if summary:
            print(f"    {summary}")
        results.append((section, code, summary))

    print(f"\n=== SUMMARY  {datetime.now(timezone.utc).isoformat()}")
    for section, code, _ in results:
        mark = "OK  " if code == 0 else "FAIL"
        print(f"  [{mark}] {section}")
    failed = [s for s, c, _ in results if c != 0]
    if failed:
        print(f"\n{len(failed)} section(s) failed: {', '.join(failed)}")
        print("Do not read reports from a failed build.")
        return 1
    print(f"\nAll {len(results)} sections passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
