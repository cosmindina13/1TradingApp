"""run_section.py — the ONE command for the 07-09am section.

Ten entry points existed at the section root: a scan, two renderers, a tools
study, a change detector, the start-of-hour scan plus its two renderers, and
two parity harnesses. Nothing chained them, so a report could quote evidence
from a different run than the one on disk. This is the single command, with
the flags every section shares (see ../docs/SECTION_TEMPLATE.md §4).

WHAT IS A STAGE AND WHAT IS NOT
-------------------------------
Stages that WRITE evidence and are therefore part of a normal rebuild:

    scan            -> findings/07-09am_scan.json          (the section snapshot)
    study_tools     -> findings/07-09am_tools_study.json   (the section's own tools)
    soh             -> findings/start_of_hour.json         (start-of-hour, 07:00+08:00)
    soh_all         -> findings/start_of_hour_all.json     (all six anchors)

Renderers and the change detector are run AFTER the build, not as stages:

    render_report, render_tools_report,
    render_start_of_hour_report, render_all_sections_report, detect_changes

Parity harnesses are NOT part of a rebuild. They compare the shared core
against a legacy tool and their verdicts are recorded findings, not
regenerated artifacts. Run them deliberately:

    python parity_legacy_london.py
    python parity_11_00.py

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
sys.path.insert(0, str(HERE.parent))

#: stage key -> (module, label, evidence it owns)
STAGES: dict[str, tuple[str, str, list[str]]] = {
    "scan": ("scan_07_09am.py",
             "07-09am scan (volume, SMC, consumption)",
             ["findings/07-09am_scan.json"]),
    "study_tools": ("study_tools.py",
                    "the section's own tools across every session",
                    ["findings/07-09am_tools_study.json"]),
    "soh": ("scan_start_of_hour.py",
            "start-of-hour, 07:00 and 08:00",
            ["findings/start_of_hour.json"]),
    "soh_all": ("scan_start_of_hour.py",
                "start-of-hour, all six anchors",
                ["findings/start_of_hour_all.json"]),
}

#: renderer -> (module, the reports it regenerates from which evidence)
RENDERERS: dict[str, tuple[str, list[str]]] = {
    "render_report": ("render_report.py", ["findings/07-09am_scan.json"]),
    "render_tools": ("render_tools_report.py",
                     ["findings/07-09am_tools_study.json"]),
    "render_soh": ("render_start_of_hour_report.py",
                   ["findings/start_of_hour.json"]),
    "render_soh_all": ("render_all_sections_report.py",
                       ["findings/start_of_hour_all.json"]),
    # the PENDING worklist: every generated report section NOT yet in the HTML,
    # numbered, with the script that produced it. Reads the finished
    # 07-09am.md to decide what is already promoted, so it runs AFTER
    # render_report and after the other renderers that feed the comparison.
    "render_pending": ("render_pending_sections.py",
                       ["reports/07-09am.md"]),
    # the raw dump is now GENERATED rather than hand-pasted, so it joins the
    # freshness rules instead of living forever as a stale copy on disk.
    "render_pre_london": ("render_pre_london_report.py",
                          ["findings/07-09am_scan.json"]),
}

CHANGE_DETECTOR = ("detect_changes.py", ["findings/07-09am_scan.json"])

#: soh and soh_all share a module; they differ by argv.
#:
#: --output is MANDATORY here and is the whole reason this dict exists.
#: `scan_start_of_hour.py` defaults `--output` to findings/start_of_hour.json,
#: so running BOTH stages without it made `soh_all` overwrite the two-anchor
#: snapshot with the six-anchor one. findings/start_of_hour_all.json was then
#: never written at all and sat stale from an earlier manual run, while the
#: freshness check passed because the report was regenerated FROM that same
#: stale JSON. Two files disagreed and nothing noticed.
STAGE_ARGS: dict[str, list[str]] = {
    "soh": ["--anchor", "07:00", "--anchor", "08:00",
            "--output", "findings/start_of_hour.json"],
    "soh_all": ["--all-anchors",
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
#: `07-09am_pre_london.md` is generated NOW (2026-10-01) by
#: `render_pre_london_report.py`, so it has a real evidence source and a real
#: freshness rule. The note below records why it was exempt until then.
#: the verbatim stdout-style output of `event_french_market_v4.py` for a
#: single named session -- not something derived from a findings snapshot.
#: Comparing its mtime against `findings/07-09am_scan.json` flagged a healthy
#: file as 792 minutes stale, which is a false positive created by mapping a
#: report to evidence it never read.
REPORT_SOURCES = {
    "reports/07-09am.md": "findings/07-09am_scan.json",
    # Renamed 2026-10-01 to name their TOOL rather than "part1"/"part2".
    # The old names moved to .retired/20260930_035333/.
    "reports/07-09am_tool_event_french_market_v4__per_session.md":
        "findings/07-09am_tools_study.json",
    "reports/07-09am_tool_volume_filter_scanner__cross_day_volume.md":
        "findings/07-09am_tools_study.json",
    "report_start_of_hour.md": "findings/start_of_hour.json",
    "report_start_of_hour_all_sections.md": "findings/start_of_hour_all.json",
}

REPORT_SOURCES["reports/07-09am_pre_london.md"] = "findings/07-09am_scan.json"

#: reports that must merely EXIST, with no freshness relationship
REPORTS_PRESENT_ONLY: list[str] = []


def load(rel: str) -> Any:
    path = HERE / rel
    spec = importlib.util.spec_from_file_location(
        "m_" + rel.removesuffix(".py"), path)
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


def check_consistency() -> list[str]:
    problems: list[str] = []

    evidence = {e for _, _, evs in STAGES.values() for e in evs}
    for rel in sorted(evidence):
        path = HERE / rel
        if not path.exists():
            problems.append(f"{rel}: missing")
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

    # The numbered split is a projection of reports/07-09am.md. If the master
    # report moved on and the split did not, the numbered files are lying about
    # which section is which, which is the one thing they exist to guarantee.
    manifest = HERE / "reports" / "sections" / "_manifest.json"
    master = HERE / "reports" / "07-09am.md"
    if master.exists():
        if not manifest.exists():
            problems.append(
                "reports/sections/_manifest.json: missing — run render_pending_sections.py")
        elif manifest.stat().st_mtime < master.stat().st_mtime - 2.0:
            age = (master.stat().st_mtime - manifest.stat().st_mtime) / 60.0
            problems.append(
                f"reports/sections/: older than reports/07-09am.md by {age:.1f} min (stale)")
        else:
            # every section in the report must have a numbered file
            try:
                man = json.loads(manifest.read_text(encoding="utf-8"))
                if man.get("counts", {}).get("UNKNOWN"):
                    problems.append(
                        f"reports/sections/: {man['counts']['UNKNOWN']} UNKNOWN "
                        "section(s) — classify them in IDENTS (render_pending_sections.py)")
                for s in man.get("sections", []):
                    if s["status"] in ("PENDING", "PARTIAL"):
                        f = HERE / "reports" / "sections" / s["file"]
                        if not f.exists():
                            problems.append(f"reports/sections/{s['file']}: listed but missing")
            except Exception as exc:
                problems.append(
                    f"reports/sections/_manifest.json: unreadable ({type(exc).__name__})")

    return problems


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
    call("event_french_market_v4.py", ["--date", day])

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
                          "per-session tool event_french_market_v4.py for that "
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
    if not a.only:
        call(CHANGE_DETECTOR[0])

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
