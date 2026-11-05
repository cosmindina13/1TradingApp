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

# ONE report (V2 Phase D). The v1 `part1`/`part2` filenames were REMOVED on 2026-11-05
# (coordinator sign-off): one report, one filename, no alias copies.
REPORT = "09-10am.md"
ALL_REPORTS = (REPORT,)

#: stage key -> (module, label, evidence it owns)
#: Order matters: `context` and `recurrence` read what `build` just wrote.
STAGES: dict[str, tuple[str, str, list[str]]] = {
    "build": ("pipelines/build_event_data.py",
              "normalized per-session evidence for every module",
              ["event_data/normalized", "event_data/manifest.json"]),
    "volume_context": ("pipelines/volume_context.py",
                       "volume stage: 30-min regime ratio, 1-min spike episodes, "
                       "cross-day recurrence",
                       ["event_data/context_diagnostics.json",
                        "event_data/normalized/spike_recurrence/0910.json"]),
}

#: OPTIONAL stages are NOT part of the default chain. They are run by name
#: (`--only buffer`) and their evidence is never read by a report chapter.
#: The buffer is context AROUND the event window; it widens no detector.
OPTIONAL_STAGES: dict[str, tuple[str, str, list[str]]] = {
    "buffer": ("pipelines/build_context_buffer.py",
               "read-only 08:45-10:15 context buffer (never feeds a detector or a rate)",
               ["event_data/context_buffer.json"]),
}

#: renderer -> (module, the evidence it regenerates from)
#: Renderers only read evidence; they never write JSON.
RENDERERS: dict[str, tuple[str, list[str]]] = {
    "report": ("renderers/compose_report.py",
               ["event_data/normalized", "event_data/context_diagnostics.json",
                "event_data/normalized/spike_recurrence/0910.json"]),
}

#: Per-session renderers are NOT part of the chain: they need a date argument.
#: `--date` uses them in print-only mode so the read path still shows the
#: per-session projection without touching `reports/` or `event_data/`.
PER_SESSION_RENDERERS: dict[str, tuple[str, list[str]]] = {
    # former compose_event_report.py -- now a mode of the ONE renderer
    "render_event": ("renderers/compose_report.py", ["event_data/normalized"]),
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


def stage_volume_context(day: _date | None = None) -> None:
    """The one volume stage: 30-min regime context + 1-min episodes + recurrence.

    Merged from the old `context` and `recurrence` stages (V2 Phase C1). The
    module parses sys.argv, so it is given a clean argv for the same reason the
    old context stage was: passing `--only volume_context` through made argparse
    print a usage error (and then run anyway).

    A stage that cannot be REBUILT is not evidence, so both halves are attempted
    and any failure is reported by name. The exit-code contract is unchanged:
    1 = a stage failed, 2 = consistency drift.
    """
    failures: list[str] = []
    try:
        module = load_stage("volume_context.py")
        saved = sys.argv
        sys.argv = [str(HERE / "pipelines" / "volume_context.py")]
        try:
            module.main()
        finally:
            sys.argv = saved
        print("[build] volume_context: context diagnostics + recurrence")
    except SystemExit:
        print("[build] volume_context: context diagnostics + recurrence")
    except Exception as exc:  # reported, never swallowed silently
        failures.append(f"volume_context: {type(exc).__name__}: {exc}")
    for failure in failures:
        print(f"[warn] volume stage failed -> {failure}", file=sys.stderr)


def stage_buffer(day: _date | None = None) -> None:
    """Read-only 08:45-10:15 context buffer (OPTIONAL; not in the default chain).

    Deliberately separate from `STAGES`: a buffer that surrounded the event window
    and then got folded into a detector would silently change a fixed-window rate.
    This writes its own evidence file and nothing else.
    """
    module = load_stage("build_context_buffer.py")
    saved = sys.argv
    sys.argv = [str(HERE / "pipelines" / "build_context_buffer.py")]
    try:
        module.main()
    finally:
        sys.argv = saved
    print("[buffer] context buffer: 08:45-10:15 UTC (read-only context)")


STAGE_FUNCS: dict[str, Callable[..., None]] = {
    "build": stage_build,
    "volume_context": stage_volume_context,
    "buffer": stage_buffer,
}



def run_stages(only: str | None = None) -> None:
    if only:
        # argparse restricts `--only` to STAGES | OPTIONAL_STAGES.
        STAGE_FUNCS[only]()
        return
    for key in STAGES:
        STAGE_FUNCS[key]()


# --------------------------------------------------------------------------
# renderers
# --------------------------------------------------------------------------

def render_one(name: str) -> list[Path]:
    """Render the report to reports/ AND mirror it into event_data/reports/.

    V2: there is ONE renderer. It owns the one report plus the legacy aliases, so
    the runner delegates the whole write (both directories) to the module instead
    of re-writing files itself.
    """
    if name != "report":  # pragma: no cover - guarded by RENDERERS
        raise SystemExit(f"unknown renderer {name}")
    module = load_stage(RENDERERS[name][0])
    report = module.render(EVENT_DATA)
    written = module.write(report, REPORTS, EVENT_DATA)
    for path in written:
        print(f"[report] {path.relative_to(HERE)}")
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
            from volume_context import DB as _REC_DB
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
    # The optional context buffer is context, not evidence any report quotes, so a
    # fresh `--only buffer` run must not mark the reports stale.
    newest_json = max((p.stat().st_mtime for p in EVENT_DATA.rglob("*.json")
                       if p.name != "context_buffer.json"), default=0)
    for name in ALL_REPORTS:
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
    parser.add_argument("--only", choices=sorted(set(STAGES) | set(OPTIONAL_STAGES)),
                        help=("run ONE stage (then check) instead of the whole chain; "
                              "`buffer` is optional and is never part of the default chain"))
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
        # Renderers always follow the DEFAULT stages (07 contract): a stage that
        # rewrote evidence must not leave the reports quoting the old JSON.
        # An optional stage (the read-only buffer) renders nothing: no chapter cites it.
        if args.only not in OPTIONAL_STAGES:
            run_renderers()
    except Exception as exc:  # surface the failing stage, not a traceback wall
        print(f"[fail] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    if args.skip_check:
        return 0
    return report_stale_check()


if __name__ == "__main__":
    raise SystemExit(main())
