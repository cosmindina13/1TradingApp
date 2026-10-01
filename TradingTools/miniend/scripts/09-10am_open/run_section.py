"""run_section.py — single command to rebuild the 09–10am evidence and both reports.

Why this exists
---------------
`build_event_data.py --all-dates` writes the JSON authority, but the two
`compose_*_report.py` scripts are separate manual steps. That gap is exactly how
the reports went stale twice: data was regenerated at 19:16/20:17 while
`report_09am_30days_part2.md` still quoted the 17:10 numbers.

One command now runs the whole chain and writes both reports to the SECTION ROOT
(where they are easy to find), plus a copy of each in `event_data/reports/`.

USAGE
    python run_section.py                # full rebuild + both reports
    python run_section.py --date 2026-08-13   # single session
    python run_section.py --reports-only      # re-render reports from existing JSON
    python run_section.py --check             # verify JSON/report consistency only

EXIT CODES
    0 = chain completed and consistency check passed
    1 = a stage failed
    2 = consistency check failed (data/report drift or a malformed record)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
EVENT_DATA = HERE / "event_data"

PRIMARY_REPORT = "report_09am_30days_part1.md"
SECONDARY_REPORT = "report_09am_30days_part2.md"


def load_stage(filename: str):
    """Import a sibling stage as a module without a package context."""
    path = HERE / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader, f"cannot load {path}"
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_build(day: str | None) -> int:
    build = load_stage("build_event_data.py")
    if day:
        from datetime import date as _date
        result = build.run_day(_date.fromisoformat(day))
        build.write_day(result, EVENT_DATA)
        print(f"[build] single session {day}")
        return 0
    build.write_all_days(build.run_all_days(), EVENT_DATA)
    print("[build] all available days")
    # Context diagnostics feed the global volume-spike chapter of part1. They
    # are cheap relative to the main build and were silently absent once when
    # event_data/ was removed by hand, which shrank the report without any
    # error. Regenerate them as part of the chain.
    try:
        load_stage("analyze_context_diagnostics.py").main()
        print("[build] context diagnostics")
    except SystemExit:
        print("[build] context diagnostics")
    except Exception as exc:
        print(f"[warn] context diagnostics failed: {type(exc).__name__}: {exc}", file=sys.stderr)
    # Cross-day volume-spike recurrence for this window.
    try:
        # LOCAL, not a cross-section reach. This used to load
        # 11-12am_open/build_spike_recurrence.py, which no longer exists;
        # the try/except turned that into a silent [warn] and the evidence
        # froze at 2026-09-25 while the report kept quoting it.
        recurrence = load_stage(str(HERE / "build_spike_recurrence.py"))
        recurrence.write(recurrence.run("09-10"))
        print("[build] spike recurrence evidence")
    except Exception as exc:
        print(f"[warn] spike recurrence failed: {type(exc).__name__}: {exc}", file=sys.stderr)
    return 0


def run_reports() -> list[Path]:
    """Render both reports to the section root AND event_data/reports/."""
    written: list[Path] = []
    for filename, name in (
        ("compose_all_days_report.py", PRIMARY_REPORT),
        ("compose_secondary_report.py", SECONDARY_REPORT),
    ):
        module = load_stage(filename)
        target = HERE / name
        report = module.render() if filename == "compose_secondary_report.py" else \
            module.render(module.load_records(EVENT_DATA), module.load_context(EVENT_DATA))
        target.write_text(report, encoding="utf-8")
        written.append(target)
        mirror = EVENT_DATA / "reports" / name
        mirror.parent.mkdir(parents=True, exist_ok=True)
        mirror.write_text(report, encoding="utf-8")
        written.append(mirror)
        print(f"[report] {target.relative_to(HERE)}")
    return written


def check_consistency() -> list[str]:
    """Return a list of problems; empty means the section is self-consistent."""
    problems: list[str] = []
    # Only the per-session module folders carry a `coverage` block. Aggregates
    # such as spike_recurrence/ hold their own summary schema and must not be
    # validated as per-session records.
    AGGREGATE_DIRS = {"spike_recurrence"}
    modules = [p for p in (EVENT_DATA / "normalized").iterdir()
               if p.is_dir() and p.name not in AGGREGATE_DIRS]
    for module_dir in modules:
        for path in sorted(module_dir.glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                problems.append(f"{path.name}: invalid JSON ({exc})")
                continue
            coverage = record.get("coverage") or {}
            status = coverage.get("status")
            if status not in {"COMPLETE", "PARTIAL", "MISSING"}:
                problems.append(f"{module_dir.name}/{path.name}: bad coverage status {status!r}")
            if status == "COMPLETE" and coverage.get("observed_bars") != coverage.get("expected_bars"):
                problems.append(
                    f"{module_dir.name}/{path.name}: COMPLETE but "
                    f"{coverage.get('observed_bars')}/{coverage.get('expected_bars')} bars"
                )
            # London-open specific invariants.
            if module_dir.name == "london_open":
                sell = (record.get("measurements") or {}).get("sell") or {}
                if sell.get("bar_utc") and sell.get("sell_pct_of_buildup") is not None:
                    if abs(float(sell["sell_pct_of_buildup"])) > 250:
                        problems.append(f"{path.name}: sell_pct_of_buildup exceeds 250% cap")
                if "bar_utc" in sell and not sell.get("end_reason"):
                    problems.append(f"{path.name}: sell record missing end_reason")
    # Cross-day recurrence aggregate: gates must hold and windows must respect
    # the clustering tolerance, otherwise the reported "recurring" windows are
    # just chained noise.
    rec_path = EVENT_DATA / "normalized" / "spike_recurrence" / "0910.json"
    if not rec_path.exists():
        problems.append("spike_recurrence/0910.json: missing")
    else:
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        cfg = rec.get("config", {})
        for window in rec.get("recurring_windows", []):
            if window["session_count"] < cfg.get("min_sessions", 3):
                problems.append(f"recurrence window {window['window_start_utc']} below min_sessions gate")
            if window.get("window_width_minutes", 0) > cfg.get("tolerance_minutes", 10):
                problems.append(f"recurrence window {window['window_start_utc']} wider than tolerance")
        # A stage that cannot be REBUILT is not evidence. The old check only
        # asserted the file existed, so an artifact frozen at 2026-09-25
        # passed while the report kept quoting it. The record must now carry
        # the population it was built from, and it must match the canonical
        # session list.
        if "population" not in rec:
            problems.append(
                "spike_recurrence/0910.json: no population stamp -- this is a "
                "pre-migration artifact and its denominators cannot be trusted")
        else:
            from build_spike_recurrence import DB as _REC_DB
            # --check runs WITHOUT the build stages, so nothing has put the
            # scripts root on sys.path yet. The build path gets it from
            # build_event_data; the check-only path must add it itself.
            import sys as _sys
            if str(HERE.parent) not in _sys.path:
                _sys.path.insert(0, str(HERE.parent))
            from shared.population import usable_sessions as _us
            import duckdb as _duck
            _c = _duck.connect(_REC_DB, read_only=True)
            try:
                _days, _prov = _us(_c, "bars_1min")
            finally:
                _c.close()
            if rec["population"].get("n_sessions") != len(_days):
                problems.append(
                    f"spike_recurrence population {rec['population'].get('n_sessions')}"
                    f" != canonical {len(_days)}")

    # Report freshness: a report older than the newest JSON is stale.
    newest_json = max((p.stat().st_mtime for p in EVENT_DATA.rglob("*.json")), default=0)
    for name in (PRIMARY_REPORT, SECONDARY_REPORT):
        path = HERE / name
        if not path.exists():
            problems.append(f"{name}: missing")
        elif path.stat().st_mtime < newest_json:
            problems.append(f"{name}: older than the newest evidence JSON (stale)")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--date", help="rebuild a single session (YYYY-MM-DD)")
    group.add_argument("--reports-only", action="store_true", help="re-render reports without rebuilding JSON")
    group.add_argument("--check", action="store_true", help="verify consistency without writing anything")
    parser.add_argument("--skip-check", action="store_true", help="do not run the consistency check afterwards")
    args = parser.parse_args()

    if not args.check:
        try:
            if not args.reports_only:
                run_build(args.date)
            run_reports()
        except Exception as exc:  # surface the failing stage, not a traceback wall
            print(f"[fail] {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1

    if args.skip_check:
        return 0
    problems = check_consistency()
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    if problems:
        print(f"[check] FAILED at {stamp}", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 2
    print(f"[check] OK at {stamp} — reports match evidence")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
