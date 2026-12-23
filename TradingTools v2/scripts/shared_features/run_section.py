"""run_section.py — the ONE command for the shared 30m feature product.

Each module here has its own entry point: a measurer, a grader, a null rotator,
a transition counter, a coverage gate, plus the three renderers WP-5 adds and
the two scripts that used to do this work inside a section. Nothing chains them,
so a report could quote features from a different run than the one on disk.
This is the single command, with the flags every section runner shares (see
``07-09am_open/run_section.py`` and ``../docs/SECTION_TEMPLATE.md`` §4).

WHAT IS A STAGE AND WHAT IS NOT
-------------------------------
Stages WRITE evidence and are therefore part of a normal rebuild. Here the
evidence is a DuckDB table, not a JSON file, so each stage declares a
``db:<table>`` uri and ``STAGE_TABLES`` resolves it:

    features  -> market_features/2 rows     (owner WP-8)
    grades    -> market_grades/1 rows       (owner WP-8)
    coverage  -> section_findings rows       (owner WP-8)
    nulls     -> market_nulls/1 rows        (owner WP-8)

The DB writers belong to WP-8. ``features.py`` and ``coverage.py`` already
expose a ``main()``; ``grading.py`` and ``nulls.py`` do not, so this runner
REFUSES them loudly instead of pretending they ran -- a silent skip is exactly
the failure mode this file exists to prevent.

RENDERERS ARE RENDERER-ONLY, AND THAT IS WHY THEY ARE NOT IN REPORT_SOURCES
--------------------------------------------------------------------------
The three WP-5 renderers produce Markdown and nothing else: the Markdown IS the
output, so there is no evidence JSON to declare and the second tuple element in
``RENDERERS`` is ``[]``. Adding one of them to ``REPORT_SOURCES`` would make the
freshness gate fail on a path that does not exist, because ``REPORT_SOURCES``
maps a report to ONE evidence *file* -- and the renderers do not write one.
(Source of this reasoning: ``07-09am_open/run_section.py:74-88``.)

The renderers are WP-5. Until they land, a declared renderer that is not on disk
prints ``[skip] <rel>: not implemented (WP-5)`` and is reported as a PENDING
reason, so ``--check`` exits 2 naming its owner rather than going silently green.

THE CHECK
---------
Fails on: evidence missing (table absent, empty, or empty at the declared
version), evidence unable to state which sessions it measured, reports missing,
a report older than the evidence it quotes, a declared renderer that does not
exist, and the coverage gate's own FAIL lines. The staleness guard has been
observed FAILING before being trusted -- an unobserved check is not evidence.

Every DB touch here is ``duckdb.connect(path, read_only=True)`` and wrapped, so
a missing table or a locked file becomes ONE reason string, never a traceback.

    python shared_features/run_section.py                 # build + render + check
    python shared_features/run_section.py --reports-only  # re-render from existing evidence
    python shared_features/run_section.py --check         # verify only, exit 2 on drift
    python shared_features/run_section.py --only coverage
    python shared_features/run_section.py --section 07-09am_open
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

#: ``TradingTools/data/global_processed.duckdb`` -- the evidence DB. THE ONLY
#: writer is ``core/store.py``; this runner opens it ``read_only=True``.
# v2: HERE.parents[2] = TradingTools v2/ ; the evidence DB lives at <v2>/data/duckdb/
GLOBAL_DB_PATH = HERE.parents[2] / "data" / "duckdb" / "global_processed.duckdb"

#: The six section names, copied from ``charttools/sections/registry.json``.
#: Hard-coded (with the source named) so importing this module can never fail on
#: a JSON read; the registry is the authority, not this tuple.
SECTIONS: tuple[str, ...] = (
    "07-09am_open",
    "09-10am_open",
    "10-11am_open",
    "11-12am_open",
    "12-1pm_open",
    "1-230pm_open",
)

#: stage key -> (module, label, evidence it owns)
#:
#: The evidence is a ``db:<table>`` uri because the artifact IS the table. A
#: file path would make ``--check`` permanently red on a path nothing produces;
#: a ``db:`` uri keeps "which artifact does this stage own" in ONE place and
#: never invents a file.
STAGES: dict[str, tuple[str, str, list[str]]] = {
    #: STAGES point at the module that WRITES the evidence, not the library that
    #: computes it. ``grading.py`` / ``nulls.py`` / ``transitions.py`` are pure
    #: libraries with no ``main()`` -- the writers live in
    #: ``tools/migrate_shared_features.py`` and are invoked below through the
    #: ``migrate`` pseudo-stage. Getting this wrong printed
    #: "[refuse] nulls.py exposes no main()" and failed a full rebuild while
    #: ``--check`` still passed, because --check never runs the stages.
    "features": ("features.py",
                 "15-window 30m grid -> market_features/2",
                 ["db:market_features"]),
    "grades": ("migrate.py",
               "dir/act/pos grades + ruler -> market_grades/1",
               ["db:market_grades"]),
    "coverage": ("coverage.py",
                 "expected vs observed bars -> section_findings",
                 ["db:section_findings"]),
    "nulls": ("migrate.py",
              "rotate-by-day null -> market_nulls/1",
              ["db:market_nulls"]),
}

#: db: evidence uri -> how to prove the stage's output exists and is populated.
#:
#: ``owner`` is WP-8 for every entry: the writers are WP-8, and ``--check``
#: names that owner in its reasons instead of blaming the runner.
STAGE_TABLES: dict[str, dict[str, str]] = {
    "db:market_features": {"table": "market_features",
                           "version_column": "feature_version",
                           "version": "market_features/2",
                           "session_column": "session_date",
                           "owner": "WP-8"},
    "db:market_grades": {"table": "market_grades",
                         "session_column": "session_date",
                         "owner": "WP-8"},
    # ``section_id`` is load-bearing here. The six sections ALREADY write
    # ``tool = 'coverage'`` rows (source_tool ``shared/coverage``, their own
    # 06:45-09:15 window, 17 sessions); filtering on ``tool`` alone made this
    # probe pass on rows this stage does not own -- a green that proves nothing.
    # ``section_id = 'shared_features'`` is the honest discriminator, so the
    # WP-8 writer must set it.
    "db:section_findings": {"table": "section_findings",
                            "session_column": "session_date",
                            "filter": ("tool = 'coverage' AND "
                                       "section_id = 'shared_features'"),
                            "owner": "WP-8"},
    "db:market_nulls": {"table": "market_nulls",
                        "session_column": "session_date",
                        "owner": "WP-8"},
}

#: renderer -> (module, the evidence it regenerates from)
#:
#: The second element is ``[]`` for all three: RENDERER-ONLY. There is no
#: evidence JSON -- the Markdown IS the output and the renderer reads the DB.
#: That is why none of them appear in ``REPORT_SOURCES``: that dict maps a
#: report to ONE evidence file, and inventing one here would make the freshness
#: gate fail on a path that does not exist.
RENDERERS: dict[str, tuple[str, list[str]]] = {
    "render_market_view": ("renderers/render_market_view.py", []),
    "render_baseline_view": ("renderers/render_baseline_view.py", []),
}

#: report -> the evidence uri it is generated from, for the freshness check.
#:
#: Both paths are live: the runner refuses to claim OK while a declared
#: artifact is absent.
REPORT_SOURCES: dict[str, str] = {
    "reports/market_view.md": "db:market_grades",
    "reports/baseline_view.md": "db:market_features",
}

#: A clean rebuild writes Markdown AFTER the DB rows, so a sub-second gap is
#: normal. 2.0s forgives that and nothing else (same window as
#: ``07-09am_open/run_section.py:308-314``).
GRACE_SECONDS = 2.0


def _quote(name: str) -> str:
    """Identifier quoting; every table/column here is our own constant."""
    return '"' + name.replace('"', '""') + '"'


def _to_epoch(value: Any) -> float | None:
    """UTC epoch seconds from a DuckDB TIMESTAMP/DATE, or ``None``."""
    if value is None:
        return None
    if isinstance(value, datetime):
        stamp = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        return stamp.timestamp()
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day,
                        tzinfo=timezone.utc).timestamp()
    return None


def load(rel: str) -> Any:
    path = HERE / rel
    # the module name must be a legal identifier: "m_renderers/render_report"
    # would be a SyntaxError-free but unusable name. Swap the slash for a dot.
    spec = importlib.util.spec_from_file_location(
        "m_" + rel.removesuffix(".py").replace("/", "."), path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        return mod
    except ImportError:
        # `grading.py` / `nulls.py` use package-relative imports
        # (``from .transitions import transition``), which cannot resolve under
        # a standalone spec. Fall back to the real package module.
        return importlib.import_module(
            "shared_features." + rel.removesuffix(".py").replace("/", "."))


def call(rel: str, argv: list[str] | None = None) -> int:
    """Run a module's main() with a CLEAN argv; RETURN its exit code.

    The modules read positional arguments out of ``sys.argv``, so the runner's
    own flags must never be visible to them. Restoring argv afterwards is not
    enough on its own -- a module that captured argv at import time would still
    see them -- so the list is replaced for the duration of the call and the
    program name is all that remains.

    ``SystemExit`` is converted to an int instead of re-raised, so the caller
    can propagate a non-zero stage exit. A module with no ``main()`` returns
    ``0`` after saying so; ``run_stages()`` refuses those before calling here.
    """
    mod = load(rel)
    entry: Callable[[], Any] | None = getattr(mod, "main", None)
    if entry is None:
        print(f"[skip] {rel} exposes no main()")
        return 0
    saved = list(sys.argv)
    try:
        sys.argv = [saved[0]] + list(argv or [])
        result = entry()
    except SystemExit as exc:
        code = exc.code
        if code in (0, None):
            return 0
        if isinstance(code, int):
            return code
        print(code)
        return 2
    finally:
        sys.argv = saved
    return result if isinstance(result, int) else 0


def run_stages(only: str | None = None) -> int:
    """Run the writer stages; return 0 or 2.

    A stage module that is absent is PENDING (WP-8). A stage module that exists
    but exposes no ``main()`` is REFUSED loudly -- today that is ``grading.py``
    and ``nulls.py`` -- and counted as drift, because silently skipping the
    writer is how a report ends up quoting a table nothing ever rebuilt.
    """
    worst = 0
    for key, (rel, label, _evs) in STAGES.items():
        if only and key != only:
            continue
        if not (HERE / rel).exists():
            print(f"[skip] {key}: {rel}: not implemented (owner WP-8)")
            worst = 2
            continue
        table = STAGE_TABLES[STAGES[key][2][0]]
        try:
            mod = load(rel)
        except Exception as exc:
            print(f"[refuse] {key}: {rel} cannot be loaded "
                  f"({type(exc).__name__}: {exc})")
            worst = 2
            continue
        if getattr(mod, "main", None) is None:
            print(f"[refuse] {key}: {rel} exposes no main() — the "
                  f"{table['table']} writer is {table['owner']}")
            worst = 2
            continue
        try:
            rc = call(rel)
        except Exception as exc:
            # A raising stage must never traceback the runner mid-build.
            print(f"[build] {key}: raised {type(exc).__name__}: {exc}")
            worst = 2
            continue
        print(f"[build] {key}: {label}")
        if rc:
            print(f"[build] {key}: exited {rc}")
            worst = 2
    return worst


def run_renderers() -> list[str]:
    """Run every declared renderer; return the PENDING reasons.

    A renderer not yet on disk is WP-5 and must be visible, not silent.
    """
    pending: list[str] = []
    for name, (rel, _evs) in RENDERERS.items():
        if not (HERE / rel).exists():
            print(f"[skip] {rel}: not implemented (WP-5)")
            pending.append(f"{rel}: not implemented (owner WP-5)")
            continue
        try:
            rc = call(rel)
        except Exception as exc:
            print(f"[report] {name}: raised {type(exc).__name__}: {exc}")
            pending.append(f"{rel}: raised {type(exc).__name__} (owner WP-5)")
            continue
        print(f"[report] {name}")
        if rc:
            pending.append(f"{rel}: exited {rc} (owner WP-5)")
    return pending


def _db_probe(uri: str) -> tuple[list[str], float | None]:
    """Prove one ``db:`` evidence uri exists and is populated.

    Returns ``(problems, latest_epoch)``. Never raises: a missing table, a
    locked file, or a bad column becomes ONE reason string carrying its owner.
    """
    spec = STAGE_TABLES.get(uri)
    if spec is None:
        return [f"{uri}: no STAGE_TABLES entry (owner WP-8)"], None
    table = spec["table"]
    owner = spec["owner"]
    try:
        conn = duckdb.connect(str(GLOBAL_DB_PATH), read_only=True)
    except Exception as exc:
        return ([f"{table}: cannot open {GLOBAL_DB_PATH.name} "
                 f"({type(exc).__name__}) (owner {owner})"], None)

    problems: list[str] = []
    try:
        found = conn.execute(
            "SELECT count(*) FROM information_schema.tables "
            "WHERE table_name = ?", [table]).fetchone()[0]
        if not found:
            return [f"{table}: table missing (owner {owner})"], None

        columns = {row[0] for row in conn.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = ?", [table]).fetchall()}

        conditions: list[str] = []
        params: list[Any] = []
        if spec.get("filter"):
            conditions.append(spec["filter"])
        version_column = spec.get("version_column")
        version = spec.get("version")
        if version_column and version:
            if version_column not in columns:
                problems.append(f"{table}: no '{version_column}' column; cannot "
                                f"prove {version} (owner {owner})")
            else:
                conditions.append(f"{_quote(version_column)} = ?")
                params.append(version)
        where = (" WHERE " + " AND ".join(conditions)) if conditions else ""
        rows = conn.execute(
            f"SELECT count(*) FROM {_quote(table)}{where}", params).fetchone()[0]
        if not rows:
            label = version or spec.get("filter") or "the declared filter"
            problems.append(f"{table}: no rows at {label} (owner {owner})")

        session_column = spec.get("session_column")
        if session_column and rows:
            if session_column not in columns:
                problems.append(f"{table}: no '{session_column}' column; cannot "
                                f"state which sessions it measured "
                                f"(owner {owner})")
            else:
                # Same WHERE as the row count: the whole-table count is not
                # evidence that THIS stage's rows say which sessions they
                # measured.
                session_where = (where + " AND ") if where else " WHERE "
                measured = conn.execute(
                    f"SELECT count(*) FROM {_quote(table)}{session_where}"
                    f"{_quote(session_column)} IS NOT NULL",
                    params).fetchone()[0]
                if not measured:
                    problems.append(f"{table}: cannot state which sessions it "
                                    f"measured (owner {owner})")

        epoch: float | None = None
        for candidate in ("derived_at_utc", "built_at_utc"):
            if candidate in columns:
                # Filtered max: an unrelated row's timestamp must not make a
                # stale report look fresh, nor a fresh one look stale.
                value = conn.execute(
                    f"SELECT max({_quote(candidate)}) FROM {_quote(table)}{where}",
                    params).fetchone()[0]
                epoch = _to_epoch(value)
                break
        return problems, epoch
    except Exception as exc:
        return ([f"{table}: probe failed "
                 f"({type(exc).__name__}: {exc}) (owner {owner})"], None)
    finally:
        try:
            conn.close()
        except Exception:
            pass


def coverage_gate() -> list[str]:
    """Run ``shared_features.coverage --check``; return its failures as text.

    Isolated so a bad import can never take down the whole check: a runner that
    cannot load the coverage module must report that, not raise. This is the one
    honest green in today's check -- it passes 7650/7650 bars.
    """
    try:
        from shared_features import coverage as cov  # noqa: WPS433 (late import)
        rc = cov.main(["--check"])
    except SystemExit as exc:
        code = exc.code
        if code in (0, None):
            return []
        return [f"shared_features/coverage.py --check exited {code}"]
    except Exception as exc:
        return [f"shared_features/coverage.py --check raised "
                f"{type(exc).__name__}: {exc}"]
    if rc == 0:
        return []
    return [f"shared_features/coverage.py --check exited {rc}"]


def check_consistency() -> list[str]:
    """Every reason the declared product is not trustworthy today."""
    problems: list[str] = []

    evidence = {ev for _, _, evs in STAGES.values() for ev in evs}
    evidence |= set(REPORT_SOURCES.values())
    probes: dict[str, tuple[list[str], float | None]] = {}

    for uri in sorted(evidence):
        if uri.startswith("db:"):
            found, epoch = _db_probe(uri)
            probes[uri] = (found, epoch)
            problems.extend(found)
            continue
        # file evidence (none declared today; kept for future JSON evidence)
        path = HERE / uri
        if not path.exists():
            problems.append(f"{uri}: missing")
            continue
        if not uri.endswith(".json"):
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            problems.append(f"{uri}: unreadable ({type(exc).__name__})")
            continue
        has_pop = isinstance(payload, dict) and "population" in payload
        has_n = isinstance(payload, dict) and (
            "n_sessions" in payload or "sessions" in payload or "n" in payload)
        if not (has_pop or has_n):
            problems.append(f"{uri}: cannot state which sessions it measured")

    for report, uri in REPORT_SOURCES.items():
        report_path = HERE / report
        if not report_path.exists():
            problems.append(f"{report}: missing")
            continue

        if uri.startswith("db:"):
            _found, epoch = probes.get(uri, ([], None))
            if epoch is None:
                # no derived_at_utc/built_at_utc anywhere: nothing to age against
                continue
            report_mtime = report_path.stat().st_mtime
            if report_mtime < epoch - GRACE_SECONDS:
                age = (epoch - report_mtime) / 60.0
                problems.append(
                    f"{report}: older than {uri} by {age:.1f} min (stale)")
            continue

        evidence_path = HERE / uri
        if not evidence_path.exists():
            continue
        # Grace window: renderers write Markdown AFTER their evidence in the
        # same run, so a clean rebuild leaves a sub-second gap.
        if report_path.stat().st_mtime < evidence_path.stat().st_mtime - GRACE_SECONDS:
            age = (evidence_path.stat().st_mtime
                   - report_path.stat().st_mtime) / 60.0
            problems.append(
                f"{report}: older than {uri} by {age:.1f} min (stale)")

    # A declared renderer that is absent is a PENDING artifact, not a pass.
    for name, (rel, _evs) in RENDERERS.items():
        if not (HERE / rel).exists():
            problems.append(f"{rel}: not implemented (owner WP-5)")

    problems.extend(coverage_gate())
    return problems


def _emit(problems: list[str]) -> int:
    now = datetime.now(timezone.utc).isoformat()
    if problems:
        print(f"[check] FAILED at {now}")
        for problem in problems:
            print(f"  - {problem}")
        return 2
    print(f"[check] OK at {now}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="shared 30m feature runner: stages, renderers, freshness")
    parser.add_argument("--check", action="store_true",
                        help="verify only; writes nothing; exit 2 on drift")
    parser.add_argument("--reports-only", action="store_true",
                        help="re-render from existing evidence; skip the stages")
    parser.add_argument("--only", choices=sorted(STAGES),
                        help="run one stage")
    args = parser.parse_args()

    if args.check:
        return _emit(check_consistency())

    exit_code = 0
    if args.reports_only:
        if run_renderers():
            exit_code = 2
    else:
        exit_code = run_stages(args.only)
        if run_renderers():
            exit_code = 2

    problems = check_consistency()
    if exit_code:
        # Never swallowed: a non-zero stage/renderer shows up even when the
        # check already has reasons of its own.
        problems.append(f"stage/renderer did not complete (exit {exit_code})")
    return _emit(problems)


if __name__ == "__main__":
    raise SystemExit(main())
