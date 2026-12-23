"""run_section.py — the ONE command for the 07-09am section.

Ten entry points existed at the section root: a scan, two renderers, a tools
study, a change detector, the start-of-hour scan plus its two renderers, and
Nothing chained them, so a report could quote evidence
from a different run than the one on disk. This is the single command, with
the flags every section shares (see ../docs/SECTION_TEMPLATE.md §4).

WHAT IS A STAGE AND WHAT IS NOT
-------------------------------
Stages that WRITE evidence and are therefore part of a normal rebuild:

    scan            -> findings/07-09am_scan.json          (the section snapshot)
    study_tools     -> findings/07-09am_tools_study.json   (the section's own tools)
    soh             -> findings/start_of_hour_all.json     (all eight anchors 07:00-14:00)

Renderers and the change detector are run AFTER the build, not as stages:

    render_report, render_tools_report,
    render_start_of_hour_report


THE CHECK
---------
Fails on: evidence missing, evidence unparseable, evidence unable to state
which sessions it measured, reports missing, and any report older than the
evidence it quotes. The staleness guard has been observed FAILING before
being trusted -- an unobserved check is not evidence of anything.

    python run_section.py                 # build + render + check
    python run_section.py --reports-only  # re-render from existing evidence
    python run_section.py --check         # verify only, exit 2 on drift
    python run_section.py --only soh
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

#: stage key -> (module, label, evidence it owns)
STAGES: dict[str, tuple[str, str, list[str]]] = {
    "scan": ("pipelines/scan_07_09am.py",
             "07-09am scan (volume, SMC, consumption)",
             ["findings/07-09am_scan.json"]),
    "study_tools": ("pipelines/study_tools.py",
                    "the section's own tools across every session",
                    ["findings/07-09am_tools_study.json"]),
    # ONE scan, eight anchors, one evidence file. `soh` and `soh_all` were two
    # runs of the same scanner writing two paths; start_of_hour.json was a
    # byte-identical subset (verified 2026-11-22: 34 shared records, 0
    # differing). Both collapsed into this single stage.
    "soh": ("pipelines/scan_start_of_hour.py",
            "start-of-hour, all eight anchors 07:00-14:00",
            ["findings/start_of_hour_all.json"]),
    # opening shape + resistance/flow, all eight anchors. Promoted out of
    # 09-10am_open (was section-local 2a/2b) so every anchor is comparable.
    "opening_shape": ("pipelines/scan_opening_shape.py",
                      "opening shape + resistance/flow, all eight anchors",
                      ["findings/opening_shape_all.json"]),
    # the 07:00 opening shape ladder — its own window (06:55-07:15), its own
    # evidence file, and its own renderer. Kept separate from the section scan
    # because it measures a different question.
    "pre_london": ("pipelines/render_pre_london_report.py",
                   "raw pre-London tool output (06:45-07:50)",
                   ["findings/pre_london_latest.json"]),
    "opening": ("pipelines/scan_07_00am_opening.py",
                "07:00 opening window shape (06:55-07:15)",
                ["findings/07_00am_opening.json"]),
    # --- shared-tool reports (PLAN_shared_tool_report_integration steps 3-6) ---
    #
    # RENDERER-ONLY stages. There is no evidence JSON for any of these: the
    # shared tool is called with the section's bars at render time and the
    # Markdown IS the output. That is why the third tuple element is the .md
    # and why none of them appear in REPORT_SOURCES -- REPORT_SOURCES maps a
    # report to ONE evidence file, and inventing one here would make the
    # freshness gate fail on a path that does not exist.
    #
    # They are also registered in RENDERERS below so `--reports-only`
    # regenerates them; a full rebuild therefore renders each one twice, which
    # is idempotent and costs a few seconds.
    # --- data-quality gate (was a renderer; now measured + stored + gated) ---
        #
        # `coverage` used to be a renderer-only stage that printed a Markdown page
        # whose answer never changed. It is now pipelines/coverage_check.py: it
        # measures with an EXPLICIT completeness rule, writes one section_findings
        # row per session, and FAILS the build when any bar is missing or doubled.
        # No .md is produced, so there is nothing to freshness-check and nothing to
        # read -- the gate and the SQL are the interface.
        "coverage": ("pipelines/coverage_check.py",
                     "data-quality gate: expected vs observed 1-min bars, 06:45-09:15",
                     []),
    "spike_recurrence": ("renderers/render_shared_spike_recurrence.py",
                         "cross-day volume-spike recurrence, default + strict",
                         ["reports/shared_spike_recurrence.md"]),
    "smc_events": ("renderers/render_shared_smc_events.py",
                   "SMC structures: BOX / V / ladder steps, direction",
                   ["reports/shared_smc_events.md"]),
    "event_phase": ("renderers/render_shared_event_phase.py",
                    "the 07:50 event as a 5-phase sequence",
                    ["reports/shared_event_phase.md"]),
    "legs": ("renderers/render_shared_legs.py",
             "two leg grammars: structure (primary) + zigzag",
             ["reports/shared_legs.md"]),
}

#: renderer -> (module, the reports it regenerates from which evidence)
RENDERERS: dict[str, tuple[str, list[str]]] = {
    "render_report": ("renderers/render_report.py", ["findings/07-09am_scan.json"]),
    "render_tools": ("renderers/render_tools_report.py",
                     ["findings/07-09am_tools_study.json"]),
    # the ONE start-of-hour report. It carries all eight anchors plus the
    # descriptive reading; `events_general.md` and its renderer were merged
    # into it on 2026-11-22 (same scanner, same snapshot, duplicate tables).
    "render_soh": ("renderers/render_start_of_hour_report.py",
                   ["findings/start_of_hour_all.json",
                    "findings/opening_shape_all.json"]),
    # the raw dump is now GENERATED rather than hand-pasted, so it joins the
    # freshness rules instead of living forever as a stale copy on disk.
    # the raw pre-London dump is EVIDENCE, not a report: it moved out of
    # reports/ on 2026-10-01 and is listed as a scan stage so --check treats
    # it as something that must exist and be fresh.

    # the 07:00 opening shape ladder. Its own scan + own evidence, so it is
    # regenerated from findings/07_00am_opening.json rather than the section
    # scan — otherwise a stale report would look fresh.
    # the 07:00 opening INDEX — every known figure about the opening, extracted
    # from evidence rather than typed. Volume figures are read from the tools
    # JSON directly: the standalone cross-day volume report was deleted
    # 2026-10-02 as redundant with 07-09am_spike_measurements.md section 3b.

    # --- shared-tool reports ------------------------------------------------
    # Renderer-only: no evidence JSON, so they are NOT in REPORT_SOURCES and
    # the freshness gate cannot age them. Registering them here is what makes
    # `--reports-only` regenerate them; the matching STAGES entries give each
    # one a declared output and an `--only` handle.
        # coverage is a GATE now, not a renderer -- it writes section_findings and
        # has no .md. See the STAGES entry; it must NOT be re-added here or the
        # build would render a page that no longer exists.
    "render_shared_spike_recurrence": (
        "renderers/render_shared_spike_recurrence.py", []),
    "render_shared_smc_events": ("renderers/render_shared_smc_events.py", []),
    "render_shared_event_phase": ("renderers/render_shared_event_phase.py", []),
    "render_shared_legs": ("renderers/render_shared_legs.py", []),
}


#: One stage, one scan, one file.
#:
#: This dict used to carry a `soh` entry that passed --output
#: findings/start_of_hour.json. That file was a byte-identical subset of the
#: all-anchors snapshot (verified 2026-11-22: 34 shared records, 0 differing),
#: so running both stages scanned the same bars twice and wrote one measurement
#: to two paths. `soh` is gone; the default --output is already correct.
STAGE_ARGS: dict[str, list[str]] = {
    # The default --output in scan_start_of_hour.py is already the all-anchors
    # path, so this is belt-and-braces rather than load-bearing.
    "soh": ["--all-anchors",
            "--output", "findings/start_of_hour_all.json"],
}

#: stages that accept `--date`, for the shared single-session flag.
#:
#: EMPTY, and that is a fact about this section rather than an omission.
#: Every stage below measures ALL 17 sessions by definition -- the whole
#: point of the scan is the cross-session rate, and `scan_start_of_hour.py`
#: has no single-date mode at all. A "one session" rebuild here would
#: overwrite the section's real evidence with a 1-day denominator and make
#: every published rate wrong.
#:
#: The flag is still accepted so this runner matches SECTION_TEMPLATE §4 and
#: so `run_all.py` can drive every section with one calling convention. When
#: it is passed we SAY the stages are cross-session rather than silently
#: doing the wrong thing.
#:
#: Per-session measurement in this section is done by the single-session tool
#: `event_french_market_v4.py --date YYYY-MM-DD`, which the runner invokes as
#: a REPORT, not as a stage, because it writes no evidence snapshot.
DATE_CAPABLE_STAGES: set[str] = set()

#: report -> the evidence it is generated from, for the freshness check.
#:
#: 2026-10-01: the raw pre-London dump moved OUT of reports/ to
#: findings/pre_london_latest.json. It is JSON evidence that no human
#: reads, so it is a STAGE (it produces evidence), not a RENDERER, and
#: it no longer appears in REPORT_SOURCES.


#: reports that must merely EXIST, with no freshness relationship
REPORTS_PRESENT_ONLY: list[str] = []


def load(rel: str) -> Any:
    path = HERE / rel
    # the module name must be a legal identifier: "m_renderers/render_report"
    # would be a SyntaxError-free but unusable name. Swap the slash for a dot.
    spec = importlib.util.spec_from_file_location(
        "m_" + rel.removesuffix(".py").replace("/", "."), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def call(rel: str, argv: list[str] | None = None) -> None:
    """Run a section module's main() with a CLEAN argv.

    The section's scripts read positional arguments out of sys.argv, so the
    runner's own flags must never be visible to them. Restoring argv
    afterwards is not enough on its own -- a stage that captured argv at
    import time would still see them -- so the list is replaced for the
    duration of the call and the program name is all that remains.
    """
    mod = load(rel)
    entry: Callable[[], Any] | None = getattr(mod, "main", None)
    if entry is None:
        print(f"[skip] {rel} exposes no main()")
        return
    saved = list(sys.argv)
    try:
        sys.argv = [saved[0]] + list(argv or [])
        entry()
    except SystemExit as exc:
        if exc.code not in (0, None):
            raise
    finally:
        sys.argv = saved


def run_stages(only: str | None) -> None:
    for key, (rel, label, _) in STAGES.items():
        if only and key != only:
            continue
        call(rel, STAGE_ARGS.get(key))
        print(f"[build] {key}: {label}")


def run_renderers() -> None:
    for name, (rel, _) in RENDERERS.items():
        call(rel)
        print(f"[report] {name}")


#: report file -> the evidence it was generated from. Drives the freshness
#: check (a report must never be older than the evidence it reads).
#:
#: 2026-10-01: the raw pre-London dump left reports/ for
#: findings/pre_london_latest.json. It is JSON evidence nobody reads, so it is
#: a STAGE that produces evidence, not a RENDERER, and it is not here.
REPORT_SOURCES = {
    "reports/07-09am_spike_measurements.md": "findings/07-09am_scan.json",
    "reports/07-09am_large_event_french_market_v4.md":
        "findings/07-09am_tools_study.json",
    "reports/report_start_of_hour.md": "findings/start_of_hour_all.json",
}


def check_consistency() -> list[str]:
    problems: list[str] = []

    evidence = {e for _, _, evs in STAGES.values() for e in evs}
    for rel in sorted(evidence):
        path = HERE / rel
        if not path.exists():
            problems.append(f"{rel}: missing")
            continue
        # A stage may own a Markdown report instead of JSON evidence: the
        # shared-tool stages are renderer-only, so the .md IS the output and
        # there is no JSON to parse. Presence is the whole check for those --
        # a .md cannot state which sessions it measured, and json.loads on one
        # reports "unreadable" for a file that is perfectly fine. Only .json
        # outputs are evidence and get the full gate.
        if not rel.endswith(".json"):
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            problems.append(f"{rel}: unreadable ({type(exc).__name__})")
            continue
        # A record must be able to say WHICH sessions it measured.
        has_pop = isinstance(payload, dict) and "population" in payload
        has_n = isinstance(payload, dict) and (
            "n_sessions" in payload or "sessions" in payload
            or "n" in payload)
        if not (has_pop or has_n):
            problems.append(f"{rel}: cannot state which sessions it measured")

    for report, ev in REPORT_SOURCES.items():
        rp = HERE / report
        if not rp.exists():
            problems.append(f"{report}: missing")
            continue
        ep = HERE / ev
        if not ep.exists():
            continue
        # Grace window: the renderers write Markdown AFTER their evidence in
        # the same run, so a clean rebuild leaves a sub-second gap. A 2s
        # window forgives that and nothing else.
        if rp.stat().st_mtime < ep.stat().st_mtime - 2.0:
            age = (ep.stat().st_mtime - rp.stat().st_mtime) / 60.0
            problems.append(
                f"{report}: older than {ev} by {age:.1f} min (stale)")

    # --- data-quality gate ------------------------------------------------
    # The coverage stage writes no report, so nothing above can age it. This
    # is its whole freshness story: re-run the gate against the STORED rows and
    # let it fail the build. coverage_check --check reads section_findings, not
    # the bars, so a stale-but-complete row still passes -- which is correct:
    # the reading is the artifact, and re-measuring here would silently repair
    # a row that was written before the bars changed.
    problems.extend(coverage_gate())

    return problems


def coverage_gate() -> list[str]:
    """Run `pipelines/coverage_check.py --check`; return its failures as text.

    Isolated so the import can never take down the whole check: a section that
    cannot load the coverage module must report that, not raise.
    """
    rel = "pipelines/coverage_check.py"
    if not (HERE / rel).exists():
        return [f"{rel}: missing (coverage gate cannot run)"]
    try:
        mod = load(rel)
        buf: list[str] = []
        real_print = print

        def _capture(*a, **k):
            text = " ".join(str(x) for x in a)
            buf.append(text)
            real_print(text)

        # The module prints its own FAIL lines; capture them so a bare exit code
        # never becomes the only signal in --check output.
        import builtins
        saved = builtins.print
        builtins.print = _capture
        try:
            rc = mod.main(["--check"])
        finally:
            builtins.print = saved
        if rc == 0:
            return []
        detail = [ln for ln in buf if "FAIL" in ln or "  - " in ln]
        return detail or [f"{rel} --check exited {rc}"]
    except SystemExit as exc:
        if exc.code in (0, None):
            return []
        return [f"{rel} --check exited {exc.code}"]
    except Exception as exc:
        return [f"{rel} --check raised {type(exc).__name__}: {exc}"]


def run_single_session(day: str) -> int:
    """Run the per-session tool for one date. Writes no evidence snapshot.

    Deliberately NOT a rebuild. Every stage in this section measures all 17
    sessions -- the published rates ARE the cross-session result -- so a
    one-date rebuild would replace the section's evidence with a 1-day
    denominator. This path only prints, exactly like calling the tool by
    hand, and then verifies nothing has drifted.
    """
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", day):
        print(f"ERROR: --date must be YYYY-MM-DD UTC, got {day!r}")
        return 2

    print(f"[session] {day}: per-session tool, no evidence is written")
    call("tools/event_french_market_v4.py", ["--date", day])

    problems = check_consistency()
    if problems:
        print(f"[check] FAILED at {datetime.now(timezone.utc).isoformat()}")
        for p in problems:
            print(f"  - {p}")
        return 2
    print(f"[check] OK at {datetime.now(timezone.utc).isoformat()}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="07-09am section runner")
    ap.add_argument("--date", metavar="YYYY-MM-DD",
                    help=("single session. Every STAGE here is cross-session by "
                          "design, so --date does NOT re-scan: it runs the "
                          "per-session tool tools/event_french_market_v4.py for that "
                          "date instead. Omit it for the normal full rebuild."))
    ap.add_argument("--only", choices=sorted(STAGES))
    ap.add_argument("--reports-only", action="store_true")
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

    if a.date:
        return run_single_session(a.date)

    if not a.reports_only:
        run_stages(a.only)
    run_renderers()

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
