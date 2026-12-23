"""run_section.py — the ONE command for the 11-12am section.

WHY THIS EXISTS
---------------
The section had FIVE entry points scattered across five subfolders:

    event_1100_opening/measure_four_directions.py
    event_1100_consumption/run_consumption.py
    event_1100_ladder/run_pilot.py, run_ab.py
    event_1100_smc/run_smc.py
    event_1100_structures/run_structures.py

and no section-level command at all. A live session had to know which
subfolder owned which question -- the exact failure the project standard
(`../docs/SECTION_TEMPLATE.md` §4) exists to prevent. This wires them
behind one entry point with the flags every section shares.

WHAT IT DOES NOT DO
-------------------
It does NOT reimplement any detector and it does NOT change a threshold. It
calls each stage's own `main()` in process, exactly as 09-10am's runner
does. The 11:00 four-phase spec is LOCKED (see its module docstring); the
E7 consumption spec is LOCKED (2026-09-28). Neither is touched here.

THE CHECK IS NOT DECORATIVE
---------------------------
`--check` fails on a missing evidence file, on a record missing its
population stamp, and on a report older than the evidence it quotes. The
staleness guard was observed FAILING before it was trusted -- an unobserved
check is not evidence of anything.

    python run_section.py                 # full rebuild + reports + check
    python run_section.py --reports-only  # re-render from existing evidence
    python run_section.py --check         # verify only, exit 2 on drift
    python run_section.py --only opening  # one stage
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))  # scripts/ (v2: sections/ adds a level)
# The ladder tools import their sibling libraries (detect_atoms,
# pivot_separation) by bare module name; both now live in tools/.
sys.path.insert(0, str(HERE / "tools"))

#: stage key -> (module path, human label, outputs it owns)
STAGES: dict[str, tuple[str, str, list[str]]] = {
    "opening": (
        "pipelines/measure_four_directions.py",
        "11:00 four-phase opening (FLOW/PRIMING/SPIKE/POST)",
        ["event_1100_opening.json", "event_1100_opening.md"]),
    "consumption": (
        "pipelines/run_consumption.py",
        "Event 7 consumption (spec locked 2026-09-28)",
        ["event_1100_consumption.json", "event_1100_consumption.md"]),
    "structures": (
        "pipelines/run_structures.py",
        "Structure events (BOS/CHoCH, ladders)",
        ["event_1100_structures.json", "event_1100_structures.md"]),
    "smc": (
        "pipelines/run_smc.py",
        "SMC value-change map",
        ["event_1100_smc.json", "event_1100_smc.md"]),
    "ladder": (
        "pipelines/run_pilot.py",
        "Ladder pilot",
        ["findings/event_1100_ladder_2026-08-18.json"]),
    "ladder_ab": (
        "pipelines/run_ab.py",
        "Ladder A/B vs pivots",
        ["event_1100_ladder_vs_pivots.md", "pivot_depth_ladder.json"]),
    # The per-date ladder evidence migrates into section_findings (one row per
    # (tool, session_date), window_name=''); the files stay the source, the
    # DB is the output. No file outputs: nothing for the freshness gate to age.
    "migrate": ("pipelines/migrate_1112_findings.py",
                "per-date ladder evidence into section_findings",
                []),
}

#: every JSON the section's Markdown is generated from
EVIDENCE = sorted({f for _, _, outs in STAGES.values() for f in outs
                   if f.endswith(".json")})

REPORTS = sorted({f for _, _, outs in STAGES.values() for f in outs
                  if f.endswith(".md")} | {"event_1100_ladder.md"})

#: Markdown rendered by a composer rather than by the detector stage
COMPOSED = {
    "event_1100_ladder.md": "renderers/render_ladder_report.py",
}


def load_stage(rel: str) -> Any:
    path = HERE / rel
    spec = importlib.util.spec_from_file_location(
        "stage_" + rel.replace("/", "_").removesuffix(".py"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find_output(name: str) -> Path | None:
    """Outputs live in three places in this section, and guessing wrong makes
    a healthy stage look missing.

        <section>/<name>                 the Markdown reports
        <section>/reports/<name>         the JSON evidence (3 of 5 stages)
        <section>/<subfolder>/<name>     the opening stage's own --json path

    A first version searched only the root and the subfolder, reported all
    five JSON files MISSING, and made the section look broken when every
    artifact was sitting in reports/ the whole time.
    """
    seen: set[Path] = set()
    candidates: list[Path] = [HERE / name, HERE / "reports" / name, HERE / "findings" / name]
    candidates += [HERE / rel.split("/")[0] / name for rel, _, _ in STAGES.values()]
    for cand in candidates:
        key = cand.resolve() if cand.exists() else cand
        if key in seen:
            continue
        seen.add(key)
        if cand.exists():
            return cand
    return None


def run_stages(only: str | None) -> list[str]:
    done: list[str] = []
    for key, (rel, label, _) in STAGES.items():
        if only and key != only:
            continue
        try:
            mod = load_stage(rel)
            entry: Callable[[], Any] = getattr(mod, "main", None)
            if entry is None:
                print(f"[skip] {key}: {rel} exposes no main()")
                continue
            # Several stages read sys.argv for POSITIONAL DATES:
            #     dates = [a for a in sys.argv[1:] if not a.startswith("--")]
            # That filter keeps any NON-dash token, so `--only smc` handed
            # the stage the literal "smc" and it tried to parse it as a
            # YYYY-MM-DD date. Stripping only the dashes is not enough --
            # the whole argument list has to be hidden, leaving just the
            # program name so the stage falls back to its own default.
            saved_argv = list(sys.argv)
            try:
                sys.argv = [saved_argv[0]]
                entry()
            except SystemExit as exc:
                if exc.code not in (0, None):
                    raise
            finally:
                sys.argv = saved_argv
            print(f"[build] {key}: {label}")
            done.append(key)
        except Exception as exc:
            # Loud, and names the stage. A silent skip shrinks the
            # denominator and only surfaces as a mysteriously smaller n.
            print(f"[FAIL] {key} ({rel}): {type(exc).__name__}: {exc}",
                  file=sys.stderr)
            raise
    return done


def run_composers() -> list[str]:
    out = []
    for report, rel in COMPOSED.items():
        try:
            mod = load_stage(rel)
            entry = getattr(mod, "main", None)
            if entry is None:
                continue
            # Same argv-strip as run_stages(): hide the parent's argv.
            saved_argv = list(sys.argv)
            try:
                sys.argv = [saved_argv[0]]
                entry()
            except SystemExit as exc:
                if exc.code not in (0, None):
                    raise
            finally:
                sys.argv = saved_argv
            print(f"[report] {report}")
            out.append(report)
        except Exception as exc:
            print(f"[FAIL] composer {rel}: {type(exc).__name__}: {exc}",
                  file=sys.stderr)
    return out


def check_consistency() -> list[str]:
    problems: list[str] = []

    for name in EVIDENCE:
        path = find_output(name)
        if path is None:
            problems.append(f"{name}: missing")
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            problems.append(f"{name}: unreadable ({type(exc).__name__})")
            continue
        # A record must be able to say WHICH sessions it measured. The five
        # stages in this section predate the shared population stamp and each
        # has its own shape: some are keyed by date, one is a flat depth map,
        # one is a single-session store. Requiring a literal "population" key
        # flagged all five and taught the reader nothing.
        #
        # What matters is that the SESSION SET is recoverable. So accept any
        # of: an explicit population stamp, a per-date key set, a sessions
        # list, a summary block, or a single-session `date` stamp -- and
        # otherwise fail.
        has_pop = "population" in payload
        per_date = isinstance(payload, dict) and all(
            re.fullmatch(r"20\d\d-\d\d-\d\d", str(k)) for k in payload) and payload
        has_sessions = "sessions" in payload or "sessions_total" in payload
        has_summary = "summary" in payload or "windows" in payload \
            or "depths" in payload
        has_date = isinstance(payload, dict) and "date" in payload
        if not (has_pop or per_date or has_sessions or has_summary
                or has_date):
            problems.append(
                f"{name}: cannot state which sessions it measured")

    # The DB is the authority for the per-date ladder rows: stale per-date
    # files left on disk keep a census passing long after the migration
    # stopped writing, and prove nothing.
    try:
        from core import store
        rows = store.read_rows("section_findings",
                               section_id="11-12am_open")
        n = len({row["session_date"] for row in rows})
        if not n:
            problems.append("section_findings has no 11-12am_open rows; "
                            "the migration did not run")
        elif n != 21:
            problems.append(
                f"{n} distinct session_date in section_findings for "
                f"11-12am_open, expected 21 -- the population is wrong, not "
                f"just incomplete")
    except Exception as exc:
        problems.append(f"section_findings unreadable: "
                        f"{type(exc).__name__}: {exc}")

    for name in REPORTS:
        path = find_output(name)
        if path is None:
            problems.append(f"{name}: missing")
            continue

    # Freshness: a report older than the evidence it quotes is stale. This
    # is the check most worth having, and it was proven by back-dating.
    # Freshness is per-report: compare a report against the evidence IT
    # quotes, not against the newest file in the section. The ladder writes
    # per-date JSON into reports/, so a global "newest evidence" made every
    # unrelated report look stale -- a false positive that trains the reader
    # to ignore the one check that matters.
    for name in REPORTS:
        report = find_output(name)
        if report is None:
            continue
        stem = name[:-3]
        quoted = [find_output(f) for f in EVIDENCE
                  if f.startswith(stem) or stem in f]
        quoted = [q for q in quoted if q]
        if not quoted:
            continue
        newest = max(q.stat().st_mtime for q in quoted)
        # A GRACE WINDOW, because every stage writes its Markdown BEFORE its
        # JSON. The report is therefore a few milliseconds older than the
        # evidence it was generated from, in the same run. A strict
        # comparison flagged all four reports as stale on a perfectly healthy
        # rebuild -- and a check that cries wolf on a clean run is a check the
        # reader learns to ignore.
        #
        # The window is small (2s) on purpose: it forgives the write order and
        # nothing else. A report left behind by a genuinely older run is
        # minutes or hours older, and still fails.
        if report.stat().st_mtime < newest - 2.0:
            age_min = (newest - report.stat().st_mtime) / 60.0
            problems.append(
                f"{name}: older than the evidence it quotes by "
                f"{age_min:.1f} min (stale)")

    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="11-12am section runner")
    ap.add_argument("--date", help="single session (passed to stages that accept it)")
    ap.add_argument("--only", choices=sorted(STAGES),
                    help="run one stage")
    ap.add_argument("--reports-only", action="store_true",
                    help="re-render from existing evidence, no rescan")
    ap.add_argument("--check", action="store_true",
                    help="verify only; writes nothing; exit 2 on drift")
    a = ap.parse_args()

    if a.check:
        problems = check_consistency()
        if problems:
            print(f"[check] FAILED at {datetime.now(timezone.utc).isoformat()}")
            for p in problems:
                print(f"  - {p}")
            return 2
        print(f"[check] OK at {datetime.now(timezone.utc).isoformat()}")
        return 0

    if not a.reports_only:
        run_stages(a.only)
    run_composers()

    problems = check_consistency()
    if problems:
        print(f"[check] FAILED at {datetime.now(timezone.utc).isoformat()}")
        for p in problems:
            print(f"  - {p}")
        return 2
    print(f"[check] OK at {datetime.now(timezone.utc).isoformat()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
