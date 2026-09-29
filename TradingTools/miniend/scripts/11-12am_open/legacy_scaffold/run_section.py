"""run_section.py — one command to rebuild the 11-12am evidence and its report.

Chains: build structural evidence -> build volume evidence -> render the report
-> verify consistency. A non-zero exit means the outputs drifted and must not be
trusted.

USAGE
    python run_section.py                # full rebuild + report + check
    python run_section.py --reports-only # re-render the report from existing JSON
    python run_section.py --check        # verify only; writes nothing

EXIT CODES
    0 = chain completed and the consistency check passed
    1 = a stage failed
    2 = the consistency check failed
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVENT_DATA = HERE / "event_data"
REPORT = "report_11am_30days_part1.md"
DETAIL_REPORT = "report_11am_30days_part2.md"

MODULES = ("legs", "runs", "boxes", "volume")
EXPECTED = {"legs": 60, "runs": 60, "boxes": 60, "volume": 60}
RECURRENCE_FILES = {"09-10": "0910", "11-12": "1112"}


def load_stage(filename: str):
    path = HERE / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader, f"cannot load {path}"
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(HERE))
    spec.loader.exec_module(module)
    return module


def run_build() -> None:
    for filename, label in (("build_evidence.py", "structure"), ("build_volume.py", "volume")):
        module = load_stage(filename)
        module.write_all_days(module.available_days(), EVENT_DATA)
        print(f"[build] {label} evidence")
    # Cross-day recurrence: answers "where does volume expand repeatedly",
    # which per-session evidence cannot show.
    recurrence = load_stage("build_spike_recurrence.py")
    for window in ("11-12",):
        recurrence.write(recurrence.run(window))
    print("[build] spike recurrence evidence")


def run_report() -> list[Path]:
    written = []
    for filename, name in (("compose_reports.py", REPORT),
                           ("compose_detail_report.py", DETAIL_REPORT)):
        module = load_stage(filename)
        target = HERE / name
        target.write_text(module.render(), encoding="utf-8")
        written.append(target)
        print(f"[report] {name}")
    return written


def check() -> list[str]:
    problems: list[str] = []
    for module in MODULES:
        folder = EVENT_DATA / "normalized" / module
        files = sorted(folder.glob("*.json"))
        if not files:
            problems.append(f"{module}: no records")
            continue
        for path in files:
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                problems.append(f"{module}/{path.name}: invalid JSON ({exc})")
                continue
            coverage = record.get("coverage") or {}
            status = coverage.get("status")
            if status not in {"COMPLETE", "PARTIAL", "MISSING"}:
                problems.append(f"{module}/{path.name}: bad coverage status {status!r}")
            if status == "COMPLETE" and coverage.get("observed_bars") != EXPECTED[module]:
                problems.append(f"{module}/{path.name}: COMPLETE but "
                                f"{coverage.get('observed_bars')}/{EXPECTED[module]} bars")
            if status == "MISSING" and record.get("events"):
                problems.append(f"{module}/{path.name}: MISSING but has events")

    # Every module must cover the same sessions; a mismatch means a partial build.
    session_sets = {}
    for module in MODULES:
        files = sorted((EVENT_DATA / "normalized" / module).glob("*.json"))
        session_sets[module] = {p.stem for p in files}
    reference = session_sets.get("legs")
    for module, sessions in session_sets.items():
        if reference and sessions != reference:
            only_here = sorted(sessions - reference)
            only_there = sorted(reference - sessions)
            problems.append(f"{module}: session set differs from legs "
                            f"(extra={only_here}, missing={only_there})")

    # A bucket that is structurally unreachable shows up as all-zero.
    legs_files = sorted((EVENT_DATA / "normalized" / "legs").glob("*.json"))
    for path in legs_files:
        record = json.loads(path.read_text(encoding="utf-8"))
        if record["coverage"]["status"] != "COMPLETE":
            continue
        buckets = record.get("measurements", {}).get("bucket_counts", {})
        if not buckets:
            problems.append(f"legs/{path.name}: no bucket_counts")

    # Recurrence evidence must exist and agree with its own config.
    rec_path = EVENT_DATA / "normalized" / "spike_recurrence" / f"{RECURRENCE_FILES['11-12']}.json"
    if not rec_path.exists():
        problems.append("spike_recurrence/1112.json: missing")
    else:
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        for window in rec.get("recurring_windows", []):
            if window["session_count"] < rec["config"]["min_sessions"]:
                problems.append(f"recurrence window {window['window_start_utc']} "
                                f"below min_sessions gate")
            if window["window_width_minutes"] > rec["config"]["tolerance_minutes"]:
                problems.append(f"recurrence window {window['window_start_utc']} "
                                f"wider than tolerance")

    newest = max((p.stat().st_mtime for p in EVENT_DATA.rglob("*.json")), default=0)
    for name in (REPORT, DETAIL_REPORT):
        report_path = HERE / name
        if not report_path.exists():
            problems.append(f"{name}: missing")
        elif report_path.stat().st_mtime < newest:
            problems.append(f"{name}: older than the newest evidence JSON (stale)")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--reports-only", action="store_true")
    group.add_argument("--check", action="store_true")
    parser.add_argument("--skip-check", action="store_true")
    args = parser.parse_args()

    if not args.check:
        try:
            if not args.reports_only:
                run_build()
            run_report()
        except Exception as exc:
            print(f"[fail] {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
    if args.skip_check:
        return 0

    problems = check()
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    if problems:
        print(f"[check] FAILED at {stamp}", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 2
    print(f"[check] OK at {stamp} — report matches evidence")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
