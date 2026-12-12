"""Run one section's reports, or every section, with one command.

    "E:/1TradingApp/.venv/Scripts/python.exe" run_reports.py --list
    "E:/1TradingApp/.venv/Scripts/python.exe" run_reports.py --section 12-1pm
    "E:/1TradingApp/.venv/Scripts/python.exe" run_reports.py --all
    "E:/1TradingApp/.venv/Scripts/python.exe" run_reports.py --all --date 2026-09-15

WHY A SECOND ORCHESTRATOR. `scripts/orchestrator/run.py` already exists and
is NOT this. It calls modules exposing `analyze_day(day)` and writes one
JSON per module per day - a DATA pipeline contract. The section runners are
a REPORTING contract: each one writes its own markdown plus its own
`reports/*.json`, and reads a fixed clock window rather than a date.

Bending the data orchestrator to do that would have meant giving it two
incompatible contracts, so this is a sibling. It does one job: run the
section runners, and never touch measurement.

DESIGN RULES, all inherited from the section house rules:
  * a section that fails does NOT stop the others. It is reported as FAILED
    with its exit code, because a broken section is information, not an
    abort;
  * nothing here re-queries the market or alters a measurement. These are
    the same scripts a human would type by hand;
  * reports read only `reports/*.json`, so re-running is safe and cheap.

A section is registered by RUNNERS below. Adding a new section means adding
one line here - never a new orchestrator.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
PY = sys.executable

#: section key -> (label, runner path relative to SCRIPTS, how it takes a date)
#:
#: `noargs`   runs every session by itself; a --date is optional
#: `allflag`  needs --all-dates to run every session (legacy; no section uses it now)
#: `onedate`  needs --date and cannot run "all"
#: `noargs_nodate` takes no arguments at all; a --date is DROPPED because the
#:              tool measures the whole population and cannot scope to a day
#:
#: This exists because the section runners predate the orchestrator and do
#: NOT share one CLI contract. Rather than editing a working section's runner
#: to match the newest one - which would have changed behaviour in a section
#: that is already trusted - each runner declares what it wants and the
#: orchestrator adapts. Verified: with this table, --all is 5/5.
RUNNERS: dict[str, tuple[str, Path, str]] = {
    # 07-09am is a REPORTING runner, not the older data orchestrator's
    # analyze_day contract. `scan_07_09am.py` re-measures the whole
    # population on every run, so it takes no --date at all: passing one
    # would be meaningless, because the output is cross-session by design.
    "07-09am": ("07–09am", SCRIPTS / "07-09am_open" / "pipelines" / "scan_07_09am.py", "noargs_nodate"),
    # The 09-10am section's single command is `run_section.py` (canonical
    # STAGES/RENDERERS contract, same flags as 07-09am). Its separate
    # `orchestrator/run_reports.py` wrapper was retired 2026-10-26: two
    # entrypoints with two different flag sets is exactly the "which shape is
    # this section?" problem the template exists to remove. Mode `section`
    # speaks the canonical CLI: `--all`, or `--date <d>` (a READ, no rebuild).
    "09-10am": ("09–10am", SCRIPTS / "09-10am_open" / "run_section.py", "section"),
    # The 10-11am section's single command is `run_section.py` (canonical
    # STAGES/RENDERERS contract). Its `context/late_hour_cli.py` dispatch was
    # retired 2026-11-09: it bypassed the section contract (the orchestrator
    # called one stage directly with a different flag set) and made a second
    # entrypoint, exactly the "which shape is this section?" problem the
    # template exists to remove. Mode `section` runs the canonical CLI:
    # `--all` (full chain), or `--date <d>` (that session, passed to every stage).
    "10-11am": ("10–11am", SCRIPTS / "10-11am_open" / "run_section.py", "section"),
    "11-12am": ("11–12am", SCRIPTS / "11-12am_open" / "event_1100_consumption" / "run_consumption.py", "noargs"),
    "12-1pm": ("12–1pm", SCRIPTS / "12-1pm_open" / "pipelines" / "run_events.py", "noargs"),
    "12-1pm-moves": ("12–1pm moves", SCRIPTS / "12-1pm_open" / "pipelines" / "run_major_moves.py", "noargs"),
    # The renderer turns the raw snapshot into the human report, so it is a
    # runner in its own right. Sorting keeps 07-09am-scan before 07-09am
    # report, which is the order the report depends on.
    "07-09am-report": ("07–09am report", SCRIPTS / "07-09am_open" / "renderers" / "render_report.py", "noargs_nodate"),
    # Cross-day study of the section's OWN per-session tools. Separate from
    # the scan above: that one measures spike/break/consumption relationships,
    # this one runs the four existing tools and aggregates what they return.
    "07-09am-tools": ("07–09am tools", SCRIPTS / "07-09am_open" / "pipelines" / "study_tools.py", "noargs_nodate"),
    "07-09am-tools-report": ("07–09am tools report", SCRIPTS / "07-09am_open" / "renderers" / "render_tools_report.py", "noargs_nodate"),
}

#: sections known to exist but not yet runnable, surfaced by `--list`
PENDING = ["1-2:30pm"]


def build_cmd(path: Path, mode: str, date: str | None) -> list[str]:
    """Translate a date into whatever CLI this runner actually speaks.

    THREE contracts exist in the wild and none of them is the orchestrator's
    fault. Each was read from the runner itself, not guessed:
      * 12-1pm / 11-12am   a bare positional date, or nothing for "all"
      * 10-11am (legacy)   `--all-dates`, or `--date <d>`; now mode `section`
      * 09-10am            `--date=<d>`, or `--reports-only` for "all"
    """
    cmd = [PY, str(path)]
    if mode == "allflag":                      # legacy (no section uses it now)
        return cmd + (["--date", date] if date else ["--all-dates"])
    if mode == "eqflag":                       # 09-10am
        # `--date 2026-09-15` is rejected by this parser; it wants `--date=...`
        return cmd + ([f"--date={date}"] if date else ["--reports-only"])
    if mode == "section":                      # 09-10am (canonical run_section.py)
        # The canonical section CLI: no date = the whole chain (`--all`),
        # a date = READ-ONLY per-session (the section's stages are
        # cross-session, so `--date` must never shrink the denominator).
        return cmd + (["--date", date] if date else ["--all"])
    if mode == "selforch":                     # retired 2026-10-26 (kept for clarity)
        # the per-section orchestrator owns the full chain; forward the shared
        # level flags it understands (--date, --timeout via runner timeout)
        if date:
            return cmd + [f"--date={date}"]
        return cmd + ["--all"]
    if mode == "onedate":
        if not date:
            raise ValueError("this runner requires --date")
        return cmd + [date]
    if mode == "noargs_nodate":
        # Cross-session tool. A --date is meaningless here, so it is dropped
        # rather than passed, so a caller cannot believe the run was
        # date-scoped when it measured the whole population.
        return cmd
    return cmd + ([date] if date else [])       # 11-12am, 12-1pm


def listing() -> int:
    print("miniend report runners\n")
    for key, (label, path, mode) in RUNNERS.items():
        mark = "ok " if path.exists() else "MISSING"
        print(f"  [{mark}] {key:<14} {label:<14} {mode:<8} {path.relative_to(SCRIPTS)}")
    if PENDING:
        print("\n  not built yet (no runner):")
        for p in PENDING:
            print(f"  [----] {p:<14} future_updates.md: see the 1-2:30pm entries")
    return 0


def run_one(key: str, date: str | None, timeout: int) -> dict:
    label, path, mode = RUNNERS[key]
    if not path.exists():
        return {"section": key, "status": "MISSING_RUNNER", "path": str(path),
                "seconds": 0.0}
    try:
        cmd = build_cmd(path, mode, date)
    except ValueError as exc:
        return {"section": key, "label": label, "status": "NEEDS_DATE",
                "exit_code": None, "seconds": 0.0, "stderr": str(exc)}
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=str(path.parent), capture_output=True,
                           text=True, timeout=timeout)
        return {
            "section": key, "label": label,
            "status": "OK" if p.returncode == 0 else "FAILED",
            "exit_code": p.returncode, "seconds": round(time.time() - t0, 1),
            "stdout": p.stdout.strip()[-600:],
            "stderr": p.stderr.strip()[-600:],
        }
    except subprocess.TimeoutExpired:
        return {"section": key, "label": label, "status": "TIMEOUT",
                "exit_code": None, "seconds": round(time.time() - t0, 1),
                "stderr": f"exceeded {timeout}s"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--section", action="append", choices=sorted(RUNNERS),
                    help="run one section (repeatable)")
    ap.add_argument("--all", action="store_true", help="run every registered section")
    ap.add_argument("--list", action="store_true", help="show runners and exit")
    ap.add_argument("--date", help="limit to one session (YYYY-MM-DD)")
    ap.add_argument("--timeout", type=int, default=900,
                    help="per-section timeout in seconds (default 900)")
    args = ap.parse_args()

    if args.list:
        return listing()
    keys = sorted(RUNNERS) if args.all else (args.section or [])
    if not keys:
        ap.error("give --section, --all, or --list")

    results = [run_one(k, args.date, args.timeout) for k in keys]

    print(f"\n{'section':<14} {'status':<14} {'s':>6}")
    print("-" * 36)
    for r in results:
        print(f"{r['section']:<14} {r['status']:<14} {r['seconds']:>6}")
    failed = [r for r in results if r["status"] != "OK"]
    print(f"\n{len(results) - len(failed)}/{len(results)} ok")
    for r in failed:
        print(f"\n--- {r['section']} {r['status']} ---")
        if r.get("stderr"):
            print(r["stderr"])
        if r["status"] == "MISSING_RUNNER":
            print(f"no runner at {r['path']}")
    # a failed section is a RESULT, not a crash. Exit non-zero so CI and a
    # human both notice, but only after every section has been attempted.
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
