"""run_section.py — THE ONE COMMAND for the 09–10am section.

Why this exists
---------------
`build_event_data.py --all-dates` writes the JSON authority, but the two
`compose_*_report.py` scripts are separate manual steps. That gap is exactly how
the reports went stale twice: data was regenerated at 19:16/20:17 while
`report_09am_30days_part2.md` still quoted the 17:10 numbers.

One command now runs the whole chain and writes both reports to `reports/`
(where they are easy to find), plus a copy of each in `event_data/reports/`.

Shape
-----
This runner carries the canonical section contract (`STAGES` + `RENDERERS` maps,
the same flag set as `07-09am_open`) so a live user can jump between sections
without relearning the command:

    python run_section.py                 # full rebuild + reports + check
    python run_section.py --all           # explicit alias of the line above
    python run_section.py --only context  # one stage only, then check
    python run_section.py --reports-only  # re-render from existing JSON
    python run_section.py --check         # verify only, writes nothing
    python run_section.py --date 2026-08-12   # READ-ONLY single session

`--skip-check` is a 09–10am extension: it skips the post-run consistency check
(useful while iterating on a stage) and is documented rather than hidden.

`--date` IS A READ, NOT A REBUILD
---------------------------------
Every stage here is cross-session: the published rates ARE the 17-session
result, so a one-date rebuild would replace the section denominator with n=1
and silently corrupt every percentage in both reports. `--date` therefore runs
the per-session measurement in memory and prints it; `event_data/` is left
byte-identical. The same rule is stated in
`scripts/docs/SECTION_FILE_STRUCTURE.md` §3.

EXIT CODES
    0 = chain completed and consistency check passed
    1 = a stage failed
    2 = consistency check failed (data/report drift or a malformed record)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import date as _date, datetime, timezone
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
EVENT_DATA = HERE / "event_data"
REPORTS = HERE / "reports"

PRIMARY_REPORT = "report_09am_30days_part1.md"
SECONDARY_REPORT = "report_09am_30days_part2.md"

#: stage key -> (module, label, evidence it owns)
#: Order matters: `context` and `recurrence` read what `build` just wrote.
STAGES: dict[str, tuple[str, str, list[str]]] = {
    "build": ("pipelines/build_event_data.py",
              "normalized per-session evidence for every module",
              ["event_data/normalized", "event_data/manifest.json"]),
    "context": ("pipelines/analyze_context_diagnostics.py",
                "global context diagnostics (volume/spike chapters)",
                ["event_data/context_diagnostics.json"]),
    "recurrence": ("pipelines/build_spike_recurrence.py",
                   "cross-day volume-spike recurrence, 09-10 window",
                   ["event_data/normalized/spike_recurrence/0910.json"]),
}

#: renderer -> (module, the evidence it regenerates from)
#: Renderers only read evidence; they never write JSON.
RENDERERS: dict[str, tuple[str, list[str]]] = {
    "render_all_days": ("renderers/compose_all_days_report.py",
                        ["event_data/normalized", "event_data/context_diagnostics.json"]),
    "render_secondary": ("renderers/compose_secondary_report.py",
                         ["event_data/normalized"]),
}

#: Per-session renderers are NOT part of the chain: they need a date argument.
#: `--date` uses them in print-only mode so the read path still shows the
#: per-session projection without touching `reports/` or `event_data/`.
PER_SESSION_RENDERERS: dict[str, tuple[str, list[str]]] = {
    "render_event": ("renderers/compose_event_report.py", ["event_data/normalized"]),
}


def load_stage(filename: str):
    """Import a stage as a module without a package context.

    Resolves from the section root first, then subfolders (renderers/, pipelines/)
    so moving stages into their themed folder does not break the command.
    """
    candidates = [HERE / filename]
    for sub in ("renderers", "pipelines"):
        p = HERE / sub / filename
        if p.exists():
            candidates = [p] + candidates
    path = next((p for p in candidates if p.exists()), candidates[0])
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader, f"cannot load {path}"
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --------------------------------------------------------------------------
# stages
# --------------------------------------------------------------------------

def stage_build(day: _date | None = None) -> None:
    """Write the normalized per-session JSON authority for every module."""
    build = load_stage("build_event_data.py")
    build.write_all_days(build.run_all_days(), EVENT_DATA)
    print("[build] build: all available days")


def stage_context(day: _date | None = None) -> None:
    """Global context diagnostics — feeds the volume-spike chapter of part1.

    Cheap relative to the main build, and it was silently absent once when
    `event_data/` was removed by hand, which shrank the report without any
    error. It is its own stage so `--only context` can regenerate it alone.
    """
    try:
        module = load_stage("analyze_context_diagnostics.py")
        # The stage parses sys.argv. Passing `--only context` through to it made
        # argparse print a usage error (and then run anyway). Give it a clean
        # argv so the stage sees no section flags.
        saved = sys.argv
        sys.argv = [str(HERE / "pipelines" / "analyze_context_diagnostics.py")]
        try:
            module.main()
        finally:
            sys.argv = saved
        print("[build] context: context diagnostics")
    except SystemExit:
        print("[build] context: context diagnostics")
    except Exception as exc:  # a missing context file must never kill the build
        print(f"[warn] context diagnostics failed: {type(exc).__name__}: {exc}", file=sys.stderr)


def stage_recurrence(day: _date | None = None) -> None:
    """Cross-day volume-spike recurrence for this window.

    LOCAL module, not a cross-section reach. This used to load
    11-12am_open/build_spike_recurrence.py, which no longer exists; the
    try/except turned that into a silent [warn] and the evidence froze at
    2026-09-25 while the report kept quoting it.
    """
    try:
        recurrence = load_stage("build_spike_recurrence.py")
        recurrence.write(recurrence.run("09-10"))
        print("[build] recurrence: spike recurrence evidence")
    except Exception as exc:
        print(f"[warn] spike recurrence failed: {type(exc).__name__}: {exc}", file=sys.stderr)


STAGE_FUNCS: dict[str, Callable[..., None]] = {
    "build": stage_build,
    "context": stage_context,
    "recurrence": stage_recurrence,
}


def run_stages(only: str | None = None) -> None:
    for key in STAGES:
        if only and key != only:
            continue
        STAGE_FUNCS[key]()


# --------------------------------------------------------------------------
# renderers
# --------------------------------------------------------------------------

def render_one(name: str) -> list[Path]:
    """Render one report to reports/ AND mirror it into event_data/reports/."""
    module = load_stage(RENDERERS[name][0])
    if name == "render_all_days":
        report = module.render(module.load_records(EVENT_DATA), module.load_context(EVENT_DATA))
        filename = PRIMARY_REPORT
    elif name == "render_secondary":
        report = module.render()
        filename = SECONDARY_REPORT
    else:  # pragma: no cover - guarded by RENDERERS
        raise SystemExit(f"unknown renderer {name}")

    written: list[Path] = []
    target = REPORTS / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(report, encoding="utf-8")
    written.append(target)
    mirror = EVENT_DATA / "reports" / filename
    mirror.parent.mkdir(parents=True, exist_ok=True)
    mirror.write_text(report, encoding="utf-8")
    written.append(mirror)
    print(f"[report] {target.relative_to(HERE)}")
    return written


def run_renderers(only: str | None = None) -> list[Path]:
    written: list[Path] = []
    for name in RENDERERS:
        if only and name != only:
            continue
        written.extend(render_one(name))
    return written


# --------------------------------------------------------------------------
# consistency check
# --------------------------------------------------------------------------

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
            import sys as _sys
            for _p in (HERE, HERE / "pipelines", HERE.parent):
                if str(_p) not in _sys.path:
                    _sys.path.insert(0, str(_p))
            from build_spike_recurrence import DB as _REC_DB
            # --check runs WITHOUT the build stages, so nothing has put the
            # scripts dir on sys.path yet. The build path gets it from
            # build_event_data; the check-only path must add it itself.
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
        path = REPORTS / name
        if not path.exists():
            problems.append(f"{name}: missing")
        elif path.stat().st_mtime < newest_json:
            problems.append(f"{name}: older than the newest evidence JSON (stale)")
    return problems


def report_stale_check() -> int:
    """Print the check verdict and return the exit code (0 ok / 2 drift)."""
    problems = check_consistency()
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    if problems:
        print(f"[check] FAILED at {stamp}", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 2
    print(f"[check] OK at {stamp} — reports match evidence")
    return 0


# --------------------------------------------------------------------------
# read-only single session
# --------------------------------------------------------------------------

def run_single_session(day: str) -> int:
    """Measure one session in memory and print it. Writes NO evidence.

    Deliberately NOT a rebuild: every stage in this section measures all
    sessions, so a one-date rebuild would replace the section denominator with
    n=1. This path measures via `build_event_data.run_day()` (which returns a
    result and writes nothing) and prints a per-module summary, exactly like
    calling a per-session tool by hand.
    """
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", day):
        print(f"ERROR: --date must be YYYY-MM-DD UTC, got {day!r}", file=sys.stderr)
        return 2
    try:
        session = _date.fromisoformat(day)
    except ValueError as exc:
        print(f"ERROR: --date is not a real date: {exc}", file=sys.stderr)
        return 2

    print(f"[session] {day}: read-only, no evidence is written")
    build = load_stage("build_event_data.py")
    result = build.run_day(session)
    for key, record in result["records"].items():
        coverage = record.get("coverage") or {}
        print(f"  {key:<14s} {str(coverage.get('status')):<8s} "
              f"{coverage.get('observed_bars')}/{coverage.get('expected_bars')} bars")
    print(f"  {'normalized_15s':<14s} "
          f"{result.get('normalized_15s', {}).get('status', 'n/a')}")

    # Per-session projection, printed not written (see PER_SESSION_RENDERERS).
    try:
        composer = load_stage(PER_SESSION_RENDERERS["render_event"][0])
        records = composer.read_day(EVENT_DATA, day)
        text = composer.render_report(day, records)
        print()
        print(text)
    except Exception as exc:
        print(f"[warn] per-session report not rendered: {type(exc).__name__}: {exc}",
              file=sys.stderr)
    return 0


# --------------------------------------------------------------------------
# entrypoint
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true",
                       help="full chain: every stage, then every renderer, then check (the default)")
    group.add_argument("--date", metavar="YYYY-MM-DD",
                       help=("READ-ONLY single session: measure in memory and print. "
                             "Nothing is written; the cross-session evidence is untouched."))
    group.add_argument("--reports-only", action="store_true",
                       help="re-render reports from existing JSON, no rescan")
    group.add_argument("--check", action="store_true",
                       help="verify consistency only; writes nothing; exit 2 on drift")
    parser.add_argument("--only", choices=sorted(STAGES),
                        help="run ONE stage (then check) instead of the whole chain")
    parser.add_argument("--skip-check", action="store_true",
                        help="09-10am extension: skip the consistency check after the run")
    args = parser.parse_args(argv)

    if args.date:
        return run_single_session(args.date)

    if args.check:
        return report_stale_check()

    try:
        if not args.reports_only:
            run_stages(args.only)
        # Renderers always follow the stages (07 contract): a stage that
        # rewrote evidence must not leave the reports quoting the old JSON.
        run_renderers()
    except Exception as exc:  # surface the failing stage, not a traceback wall
        print(f"[fail] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    if args.skip_check:
        return 0
    return report_stale_check()


if __name__ == "__main__":
    raise SystemExit(main())
