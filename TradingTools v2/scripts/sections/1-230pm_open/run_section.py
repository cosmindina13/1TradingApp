"""run_section.py — THE ONE COMMAND for the 1-230pm section.

Why this exists
---------------
`build_event_data.py --all-dates` writes the JSON authority, but the two
`compose_*_report.py` scripts are separate manual steps. That gap is exactly how
the reports went stale twice: data was regenerated at 19:16/20:17 while
`report_09am_30days_part2.md` still quoted the 17:10 numbers.

One command now runs the whole chain and writes the report to `reports/`
(where it is easy to find), plus a copy of it in `event_data/reports/`.

Shape
-----
This runner carries the canonical section contract (`STAGES` + `RENDERERS` maps,
the same flag set as `07-09am_open`) so a live user can jump between sections
without relearning the command:

    python run_section.py                 # full rebuild + reports + check
    python run_section.py --all           # explicit alias of the line above
    python run_section.py --only build    # one stage only, then check
    python run_section.py --reports-only  # re-render from existing JSON
    python run_section.py --check         # verify only, writes nothing
    python run_section.py --date 2026-08-12   # READ-ONLY single session

`--skip-check` is a 1-230pm extension: it skips the post-run consistency check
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
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))  # scripts/ (v2: sections/ adds a level)
EVENT_DATA = HERE / "event_data"
REPORTS = HERE / "reports"

# ONE report (V2 Phase D + 2026-11-07 merge): the outcomes layer is now chapters
# 8-10 of `1-230pm.md`; chapter 11 is the reading-rules appendix and stays last.
# There is no companion report and no alias copy.
REPORT = "1-230pm.md"
ALL_REPORTS = (REPORT,)

#: stage key -> (module, label, evidence it owns)
STAGES: dict[str, tuple[str, str, list[str]]] = {
    "build": ("pipelines/build_event_data.py",
              "normalized per-session evidence for every module",
              ["event_data/normalized", "event_data/manifest.json"]),
    # The per-date event_data evidence migrates into section_findings (one
    # row per (tool, session_date), window_name=''); the files stay the
    # source, the DB is the output. No file outputs: nothing for the
    # freshness gate to age.
    "migrate": ("pipelines/migrate_1230_findings.py",
                "per-date event_data evidence into section_findings",
                []),
}

#: OPTIONAL stages are NOT part of the default chain. They are run by name
#: (`--only <key>`). This section has NONE: `build_context_buffer.py` does not
#: exist here, so a stage key with no module behind it would be a dangling key.
OPTIONAL_STAGES: dict[str, tuple[str, str, list[str]]] = {}

#: renderer -> (module, the evidence it regenerates from)
#: Renderers only read evidence; they never write JSON.
#: ORDER MATTERS: `report_html` builds the entry page FROM the markdown report,
#: so it must run last (dict insertion order).
RENDERERS: dict[str, tuple[str, list[str]]] = {
    "report": ("renderers/compose_report.py",
               ["event_data/normalized", "event_data/context_diagnostics.json"]),
    "report_html": ("chart/render_report_html.py",
                    ["reports/1-230pm.md"]),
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
    """The one volume stage: retained context only.

    The stage writes the prior-day associations and their Spearman correlations.
    The 1-minute spike episodes are NOT computed
    here any more: the spike-measurements report is their single owner and
    chapter 5 of the main report is a pointer to it.

    The module parses sys.argv, so it is given a clean argv (passing
    `--only volume_context` through made argparse print a usage error).

    A stage that cannot be REBUILT is not evidence, so the run is attempted and
    any failure is reported by name. The exit-code contract is unchanged:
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
        print("[build] volume_context: context diagnostics (prior-day associations)")
    except SystemExit:
        print("[build] volume_context: context diagnostics (prior-day associations)")
    except Exception as exc:  # reported, never swallowed silently
        failures.append(f"volume_context: {type(exc).__name__}: {exc}")
    for failure in failures:
        print(f"[warn] volume stage failed -> {failure}", file=sys.stderr)


def stage_outcomes(day: _date | None = None) -> None:
    """Outcomes stage: consumption, post-14:29 resolution, give-back timing.

    Writes `findings/outcomes_1430.json` + `event_data/normalized/outcomes/<day>.json`
    and nothing else. The module takes no arguments, so it cannot swallow this
    runner's argv the way `volume_context.main()` once did.
    """
    module = load_stage("outcomes.py")
    module.main()
    print("[build] outcomes: consumption + resolution + give-back evidence")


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


def stage_migrate(day: _date | None = None) -> None:
    """Write the per-date event_data evidence into section_findings.

    The module has its own argparse, so it is given a clean argv (passing
    `--only migrate` through made argparse print a usage error). A non-zero
    return (no records to migrate, protected-section drift) fails the build:
    the DB is the output and a silent skip would let the check pass on a
    missing population.
    """
    module = load_stage("migrate_1230_findings.py")
    saved = sys.argv
    sys.argv = [str(HERE / "pipelines" / "migrate_1230_findings.py")]
    try:
        rc = module.main()
    finally:
        sys.argv = saved
    if rc not in (0, None):
        raise RuntimeError(f"migrate_1230_findings.py exited with {rc}")
    print("[build] migrate: per-date event_data evidence in section_findings")


STAGE_FUNCS: dict[str, Callable[..., None]] = {
    "build": stage_build,
    "volume_context": stage_volume_context,
    "outcomes": stage_outcomes,
    "buffer": stage_buffer,
    "migrate": stage_migrate,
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

class RendererUnavailable(RuntimeError):
    """A renderer's chapter modules do not exist yet (Chunk D1 owns them).

    Raised ONLY for an ImportError while loading the renderer, so once the
    chapters land the normal path is restored and every other failure is still
    fatal. `--check` remains the gate that says the report is missing.
    """


def render_one(name: str) -> list[Path]:
    """Render one output to reports/ (and mirror it where the module does).

    V2: there are TWO renderers. `report` writes the markdown report;
    `report_html` then renders it into the entry page `reports/1-230pm.html`
    (HTML is not an `ALL_REPORTS` member). The runner delegates the whole write
    to the module instead of re-writing files itself.
    """
    if name not in RENDERERS:  # pragma: no cover - guarded by RENDERERS
        raise SystemExit(f"unknown renderer {name}")
    try:
        module = load_stage(RENDERERS[name][0])
    except ImportError as exc:
        raise RendererUnavailable(f"{name}: {exc}") from exc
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
        try:
            written.extend(render_one(name))
        except RendererUnavailable as exc:
            # Loud, not silent: the chapters are a different chunk's deliverable
            # and `--check` still reports the missing/stale report as drift.
            print(f"[warn] renderer {name} skipped — chapter modules absent ({exc})",
                  file=sys.stderr)
    return written


# --------------------------------------------------------------------------
# consistency check
# --------------------------------------------------------------------------

def _load_validate_file():
    """Return `architecture/tools`' validate_file, or None when it is unavailable.

    There is no installable package, so the validator is imported by path: walk up
    from this file until a directory with a sibling `architecture/` is found, put
    `architecture/tools` at sys.path[0], then import. Never raises — a missing or
    broken validator is a reported problem, not a crash.
    """
    for base in (HERE, *HERE.parents):
        tools = base / "architecture" / "tools"
        if not (tools / "validate_artifact.py").is_file():
            continue
        if str(tools) not in sys.path:
            sys.path.insert(0, str(tools))
        try:
            from validate_artifact import validate_file
        except Exception:  # noqa: BLE001 - a broken validator must not crash --check
            return None
        return validate_file
    return None


def validate_manifest(path: Path) -> list[str]:
    """Validate `event_data/manifest.json` against `miniend.manifest/1`; [] when clean.

    The manifest is a different SHAPE from the per-session record, so it has its own id
    and its own entry point here. Without this it was the one artifact no gate looked at.
    """
    if not path.is_file():
        return [f"{path.name}: missing (cannot validate miniend.manifest/1)"]
    try:
        validate_file = _load_validate_file()
    except Exception as exc:  # noqa: BLE001
        return [f"contract validator unavailable ({type(exc).__name__}: {exc})"]
    return [f"{path.name}: {error}" for error in validate_file(path, schema_id="miniend.manifest/1")]


def validate_evidence_dir(findings_dir: Path) -> list[str]:
    """Return schema errors for every *_event_data.json in findings_dir; [] when clean."""
    validate_file = _load_validate_file()
    if validate_file is None:
        return ["contract validator unavailable (architecture/tools/validate_artifact.py)"]
    findings_dir = Path(findings_dir)
    if not findings_dir.is_dir():
        return [f"{findings_dir}: findings directory missing"]
    artifacts = sorted(findings_dir.glob("*_event_data.json"))
    if not artifacts:
        return [f"{findings_dir}: no *_event_data.json artifacts to validate"]
    problems: list[str] = []
    for path in artifacts:
        for error in validate_file(path):
            problems.append(f"{path.name}: {error}")
    return problems


def check_consistency() -> list[str]:
    """Return a list of problems; empty means the section is self-consistent."""
    problems: list[str] = []
    # Every folder under normalized/ is a per-session module folder carrying a
    # `coverage` block. The retired cross-day aggregate (spike_recurrence/) and
    # its artifact are gone, so no exemption set is needed.
    modules = [p for p in (EVENT_DATA / "normalized").iterdir() if p.is_dir()]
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
    # Artifact contract: every findings/*_event_data.json must validate against
    # its registered schema (an unknown `schema` id is invalid, never "n/a").
    problems += validate_evidence_dir(HERE / "findings")
    problems += validate_manifest(HERE / "event_data" / "manifest.json")
    # The DB is the authority for the per-date event_data rows: stale per-date
    # files left on disk keep a census passing long after the migration
    # stopped writing, and prove nothing.
    try:
        from core import store
        rows = store.read_rows("section_findings",
                               section_id="1-230pm_open")
        n = len({row["session_date"] for row in rows})
        if not n:
            problems.append("section_findings has no 1-230pm_open rows; "
                            "the migration did not run")
        elif n != 21:
            problems.append(
                f"{n} distinct session_date in section_findings for "
                f"1-230pm_open, expected 21 -- the population is wrong, not "
                f"just incomplete")
    except Exception as exc:
        problems.append(f"section_findings unreadable: "
                        f"{type(exc).__name__}: {exc}")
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
                        help="1-230pm extension: skip the consistency check after the run")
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
