"""run_section.py — the ONE command for the 10-11am section.

The section had three working tools and no section-level command. A live
session had to know that the shape scanner, the length measurer and the phase
classifier each took a different flag to reach the whole population. This
wires them behind one entry point with the flags every section shares (see
../docs/SECTION_TEMPLATE.md §4).

It does NOT reimplement a detector and does NOT touch a threshold.

THE STAGES ARE NOT INTERCHANGEABLE
----------------------------------
    shapes     tools/shape_0950_1020.py     direction-neutral SHAPE
                                              taxonomy, 09:50-10:20
    length     tools/event_length_measurer.py  event DURATION and the
                                              first/second surge split
    phase      tools/event_phase_classifier.py multi-LEG detection bucketed
                                              into fixed windows
    late_hour  pipelines/late_hour_cli.py   the 10:20-11:15 study

`phase` is explicitly NOT superseded by `shared/start_of_hour.py`. It is a
leg detector, not an anchor detector -- verified 2026-09-30, see
docs/EVENT_INVENTORY.md §4.

ARGV ISOLATION
--------------
None of these three read sys.argv positionally (each has a real argparse),
so argv is still isolated before every call: a stage that captured argv at
import time would otherwise see the runner's own flags.

THE CHECK
---------
Fails on missing evidence, unparseable evidence, evidence that cannot state
which sessions it measured, and any report older than the evidence it
quotes. The staleness guard was observed FAILING before being trusted.

    python run_section.py                 # build + render + check
    python run_section.py --reports-only  # re-render from existing evidence
    python run_section.py --check         # verify only, exit 2 on drift
    python run_section.py --only shapes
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
FINDINGS = HERE / "findings"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))  # scripts/ (v2: sections/ adds a level)

#: stage key -> (module, label, argv, evidence globs it owns)
STAGES: dict[str, tuple[str, str, list[str], list[str]]] = {
    "length": ("tools/event_length_measurer.py",
               "event duration and first/second surge, 10:00-11:00",
               ["--all-dates"],
               ["findings/aggregate_event_data.json"]),
    "phase": ("tools/event_phase_classifier.py",
              "multi-leg detection, fixed-window buckets 10:00-11:00",
              ["--all-dates", "--json"],
              ["findings/aggregate_phase.json"]),
    # --resolution matters: without it the scanner defaults to 1min and
    # writes shape_*_1min_all.json, leaving the paired `both_all` evidence
    # from an earlier run untouched. The check then watched a file nothing
    # updates. `both` is the paired 1min+15sec read the report quotes.
    "shapes": ("tools/shape_0950_1020.py",
               "direction-neutral shape taxonomy, 09:50-10:20 (paired)",
               ["--all-dates", "--resolution", "both",
                "--json", "--markdown"],
               ["findings/shape_0950_1020_both_all.json"]),
    # REPORT_SOURCES also lists the per-resolution shape reports. They are
    # produced by two extra invocations of the SAME tool (1min all-dates, and
    # the 15sec 2026-08-10 day); without them --check fails on the 2 .md files.
    "shapes_1min": ("tools/shape_0950_1020.py",
                    "shape taxonomy, 1min resolution, all dates",
                    ["--all-dates", "--resolution", "1min",
                     "--json", "--markdown"],
                    ["findings/shape_0950_1020_1min_all.json"]),
    "shapes_15sec": ("tools/shape_0950_1020.py",
                     "shape taxonomy, 15sec resolution, 2026-08-10",
                     ["--date", "2026-08-10", "--resolution", "15sec",
                      "--json", "--markdown"],
                     ["findings/shape_0950_1020_15sec_2026-08-10.json"]),
    # The late-hour study used to be reachable only through the root
    # orchestrator calling context/late_hour_cli.py directly -- a second
    # entrypoint with its own flag mode. It is a stage now (see
    # docs/PHASE1_TOOL_VERDICTS.md §5.6).
    "late_hour": ("pipelines/late_hour_cli.py",
                  "late-hour study, 10:20-11:15",
                  ["--all-dates"],
                  ["context/findings/late_hour_movement_all.json"]),
    # start_of_hour shares the 10:00 anchor declared in shared/anchors.py but
    # measures ONE event per anchor (padding/event/coin-flip/aftermath) across a
    # tolerance ladder 0/2/4 minutes. It is NOT the phase classifier (multi-leg,
    # fixed windows, priority suppression) -- adjacent tool, different question.
    "start_of_hour": ("tools/start_of_hour_cli.py",
                      "start-of-hour measurement at the 10:00 anchor, tolerance ladder",
                      ["--all-dates"],
                      ["findings/start_of_hour_all.json"]),
    # spike measurements: its own window/episode table, written to
    # findings/spike_measurements_1011.json; the report renderer reads it.
    "spike_measurements": ("pipelines/spike_measurements.py",
                           "spike measurements, 10:00-11:00 trailing episodes",
                           ["--all-dates"],
                           ["findings/spike_measurements_1011.json"]),
}

#: report -> the evidence it is generated from
REPORT_SOURCES = {
    "findings/shape_0950_1020_both_all.md":
        "findings/shape_0950_1020_both_all.json",
    "findings/shape_0950_1020_1min_all.md":
        "findings/shape_0950_1020_1min_all.json",
    "findings/shape_0950_1020_15sec_2026-08-10.md":
        "findings/shape_0950_1020_15sec_2026-08-10.json",
    # the spike-measurements report is generated from its own evidence file;
    # freshness-gate it here so a stale report is caught by --check.
    "reports/10-11am_spike_measurements.md":
        "findings/spike_measurements_1011.json",
}

#: renderer -> (module, the report it writes, the evidence it reads)
#: The shared report renderers are thin shims over `shared/` modules; they are
#: NOT stages (they read evidence, never write JSON) and they were previously
#: run only by hand. Wired here so `run_section.py` regenerates every report
#: in `reports/` in one pass.
RENDERERS: dict[str, tuple[str, str, str]] = {
    "report": ("renderers/compose_report.py",
               "reports/10-11am.md",
               "findings/aggregate_event_data.json"),
    "shared_legs": ("renderers/render_shared_legs.py",
                    "reports/shared_legs.md",
                    "findings/aggregate_phase.json"),
    "shared_event_phase": ("renderers/render_shared_event_phase.py",
                           "reports/shared_event_phase.md",
                           "findings/aggregate_phase.json"),
    "shared_smc_events": ("renderers/render_shared_smc_events.py",
                          "reports/shared_smc_events.md",
                          "findings/aggregate_event_data.json"),
    "shared_spike_recurrence": ("renderers/render_shared_spike_recurrence.py",
                                "reports/shared_spike_recurrence.md",
                                "findings/spike_measurements_1011.json"),
    "spike_measurements": ("renderers/render_spike_measurements.py",
                           "reports/10-11am_spike_measurements.md",
                           "findings/spike_measurements_1011.json"),
}

#: per-session evidence the length measurer writes. The aggregate is named
#: `aggregate_event_data.json` and does NOT match this pattern -- a first
#: version used `findings/*_event_data.json`, counted the aggregate as an
#: 18th session, and reported "the population is wrong" on a section whose
#: population was exactly right. The negative lookahead is what keeps the
#: aggregate out of the session count.
PER_SESSION_GLOB = "findings/[0-9]*_event_data.json"


def call(rel: str, argv: list[str]) -> None:
    path = HERE / rel
    spec = importlib.util.spec_from_file_location(
        "m_" + rel.removesuffix(".py").replace("/", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    entry: Callable[[], Any] | None = getattr(mod, "main", None)
    if entry is None:
        print(f"[skip] {rel} exposes no main()")
        return
    saved = list(sys.argv)
    try:
        sys.argv = [saved[0]] + argv
        try:
            entry()
        except SystemExit as exc:
            if exc.code not in (0, None):
                raise
    finally:
        sys.argv = saved


def run_stages(only: str | None) -> None:
    for key, (rel, label, argv, _) in STAGES.items():
        if only and key != only:
            continue
        call(rel, argv)
        print(f"[build] {key}: {label}")


def render() -> None:
    """Re-render reports/ from existing evidence. Never rescans."""
    for name, (rel, report, _) in RENDERERS.items():
        call(rel, [])
        print(f"[render] {report} from existing evidence")
    print(f"[render] {len(RENDERERS)} report(s) in reports/")


def check_consistency() -> list[str]:
    problems: list[str] = []

    for key, (_, _, _, evidence) in STAGES.items():
        for rel in evidence:
            path = HERE / rel
            if not path.exists():
                problems.append(f"{key}: {rel} missing")
                continue
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except Exception as exc:
                problems.append(f"{key}: {rel} unreadable "
                                f"({type(exc).__name__})")
                continue
            if not isinstance(payload, dict) or not payload:
                problems.append(f"{key}: {rel} is empty")
                continue
            # A record must be able to say WHICH sessions it measured.
            # The keys differ per tool and are NOT interchangeable:
            #   length  -> total_sessions / date_range
            #   shapes  -> paired_session_count / window
            # Requiring a shared name flagged both healthy tools.
            can_state = any(
                k in payload for k in
                ("population", "sessions", "sessions_total", "n_sessions",
                 "total_sessions", "paired_session_count", "summary",
                 "per_date", "dates", "date_range")
            ) or all(k.startswith("20") and len(k) == 10 for k in payload)
            if not can_state:
                problems.append(f"{key}: {rel} cannot state which sessions "
                                f"it measured")

    # The length measurer's per-session rows prove the sweep ran; a missing
    # one shrinks the denominator silently otherwise. The DB is the authority,
    # not the filesystem: stale per-session files left on disk keep a census
    # passing long after the sweep stopped writing, and prove nothing.
    try:
        from core import store
        rows = store.read_rows("section_findings",
                               section_id="10-11am_open")
        n = len({row["session_date"] for row in rows})
        if not n:
            problems.append("section_findings has no 10-11am_open rows; "
                            "the migration did not run")
        elif n != 21:
            problems.append(
                f"{n} distinct session_date in section_findings for "
                f"10-11am_open, expected 21 -- the population is wrong, not "
                f"just incomplete")
    except Exception as exc:
        problems.append(f"section_findings unreadable: "
                        f"{type(exc).__name__}: {exc}")

    for report, ev in REPORT_SOURCES.items():
        rp, ep = HERE / report, HERE / ev
        if not rp.exists():
            problems.append(f"{report}: missing")
            continue
        if not ep.exists():
            continue
        if rp.stat().st_mtime < ep.stat().st_mtime - 2.0:
            age = (ep.stat().st_mtime - rp.stat().st_mtime) / 60.0
            problems.append(
                f"{report}: older than {ev} by {age:.1f} min (stale)")

    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="10-11am section runner")
    ap.add_argument("--date", help="single session, passed to every stage")
    ap.add_argument("--only", choices=sorted(STAGES))
    ap.add_argument("--reports-only", action="store_true")
    ap.add_argument("--all", action="store_true",
                    help="explicit alias for the default full chain")
    ap.add_argument("--check", action="store_true",
                    help="verify only; writes nothing; exit 2 on drift")
    a = ap.parse_args()

    if a.all and a.date:
        ap.error("--all and --date are mutually exclusive")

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
        if a.date:
            argv = ["--date", a.date]
            for key, (rel, label, _, _) in STAGES.items():
                if a.only and key != a.only:
                    continue
                call(rel, argv)
                print(f"[build] {key}: {label}")
        else:
            run_stages(a.only)
    else:
        print("[report] reports-only: no rescan")

    render()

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
