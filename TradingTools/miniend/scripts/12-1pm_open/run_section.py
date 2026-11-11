"""run_section.py — the ONE command for the 12-1pm section.

The section had two entry points, both inside subfolders, and no
section-level command. A live session had to know that the opening V /
reversal / close families lived in one subfolder and the major-move study in
another. This wires them behind one entry point with the flags every section
shares (see ../docs/SECTION_TEMPLATE.md §4).

It does NOT reimplement a detector and does NOT touch a threshold. It calls
each stage's own `main()` in process, exactly as 09-10am's runner does.

The dropped 12:30 ±5min "turn" gate stays dropped. Two definitions of that
turn both read 0/17 in OPPOSITE directions, which is what a gate that
contradicts itself looks like; the first-leg reading is kept as the better
MEASUREMENT and the turn is reported as a distribution, never judged.

    python run_section.py                 # full rebuild + reports + check
    python run_section.py --reports-only  # re-render from existing evidence
    python run_section.py --check         # verify only, exit 2 on drift
    python run_section.py --only events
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

#: stage key -> (module path, human label, outputs it owns)
STAGES: dict[str, tuple[str, str, list[str]]] = {
    "events": (
        "pipelines/run_events.py",
        "named events: 12:00 opening V, section reversal, 12:45 close",
        ["12-1pm_events.md", "event_1200_events.json"]),
    "moves": (
        "pipelines/run_major_moves.py",
        "12:00 major moves",
        ["12-1pm_moves.md", "event_1200_major_moves.json"]),
}

#: explicit report -> evidence pairs (replaces stem-inference, which never
#  matched: 12-1pm_events is not a substring of event_1200_events.json)
REPORT_EVIDENCE: dict[str, str] = {
    "12-1pm_events.md": "event_1200_events.json",
    "12-1pm_moves.md": "event_1200_major_moves.json",
}

EVIDENCE = sorted({f for _, _, outs in STAGES.values() for f in outs
                   if f.endswith(".json")})
REPORTS = sorted({f for _, _, outs in STAGES.values() for f in outs
                  if f.endswith(".md")})


def load_stage(rel: str) -> Any:
    path = HERE / rel
    spec = importlib.util.spec_from_file_location(
        "stage_" + rel.replace("/", "_").removesuffix(".py"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find_output(name: str) -> Path | None:
    """Root, reports/, or the stage subfolder. A first version searched only
    two of those and reported healthy evidence as missing."""
    candidates = [HERE / name, HERE / "reports" / name]
    candidates += [HERE / rel.split("/")[0] / name
                   for rel, _, _ in STAGES.values()]
    for cand in candidates:
        if cand.exists():
            return cand
    return None


def run_stages(only: str | None, session: str | None) -> list[str]:
    done: list[str] = []
    for key, (rel, label, _) in STAGES.items():
        if only and key != only:
            continue
        try:
            mod = load_stage(rel)
            entry: Callable[[], Any] | None = getattr(mod, "main", None)
            if entry is None:
                print(f"[skip] {key}: {rel} exposes no main()")
                continue
            # Each stage parses its OWN argv (argparse), so it must never see
            # the runner's flags: `--only` / `--check` belong to this process.
            # A dated run passes --date to BOTH stages; each stage writes to
            # its own dated output path and never overwrites the 17-session
            # artifact.
            argv_before = sys.argv
            sys.argv = [argv_before[0]]
            if session:
                sys.argv.extend(["--date", session])
            try:
                try:
                    entry()
                except SystemExit as exc:
                    if exc.code not in (0, None):
                        raise
            finally:
                sys.argv = argv_before
            print(f"[build] {key}: {label}")
            done.append(key)
        except Exception as exc:
            print(f"[FAIL] {key} ({rel}): {type(exc).__name__}: {exc}",
                  file=sys.stderr)
            raise
    return done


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
        # A record must be able to say WHICH sessions it measured.
        has_pop = "population" in payload
        per_date = isinstance(payload, dict) and bool(payload) and all(
            re.fullmatch(r"20\d\d-\d\d-\d\d", str(k)) for k in payload)
        has_sessions = any(k in payload for k in
                           ("sessions", "sessions_total", "rows", "dates"))
        has_summary = any(k in payload for k in ("summary", "windows"))
        if not (has_pop or per_date or has_sessions or has_summary):
            problems.append(f"{name}: cannot state which sessions it measured")

    for name in REPORTS:
        if find_output(name) is None:
            problems.append(f"{name}: missing")

    # Freshness per report, with a small grace window: these stages write the
    # Markdown BEFORE the JSON, so a clean rebuild leaves the report a few
    # milliseconds older than the evidence it was generated from. The window
    # forgives the write order and nothing else.
    for name in REPORTS:
        report = find_output(name)
        if report is None:
            continue
        evidence_name = REPORT_EVIDENCE.get(name)
        if evidence_name is None:
            problems.append(f"{name}: no declared evidence pair")
            continue
        quoted = [find_output(evidence_name)]
        quoted = [q for q in quoted if q]
        if not quoted:
            problems.append(f"{name}: evidence {evidence_name} missing")
            continue
        newest = max(q.stat().st_mtime for q in quoted)
        if report.stat().st_mtime < newest - 2.0:
            age_min = (newest - report.stat().st_mtime) / 60.0
            problems.append(
                f"{name}: older than the evidence it quotes by "
                f"{age_min:.1f} min (stale)")

    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="12-1pm section runner")
    ap.add_argument("--date", help="single session, passed to the events stage")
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

    if not a.reports_only:
        run_stages(a.only, a.date)
    else:
        print("[report] reports-only: no rescan")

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
