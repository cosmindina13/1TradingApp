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
sys.path.insert(0, str(HERE.parent.parent))  # scripts/ (v2: sections/ adds a level)

#: Each stage MEASURES only. The Markdown for its `.md` output is built by
#: `renderers/render_*.py`, which the stage calls; the split changed no path,
#: so this table is unchanged by it.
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


#: Where a stage may legitimately drop a file: the section root, `reports/`, and
#: beside its own code in `pipelines/`. The retired code folders that now sit in
#: `archive/.retired/` are deliberately NOT searched — after the Step-5 move a
#: stale copy there must never satisfy a check for a file the live stage failed
#: to write.
OUTPUT_DIRS = (HERE, HERE / "reports", HERE / "pipelines")


def find_output(name: str) -> Path | None:
    """Root, reports/, or pipelines/. A first version searched only two of those
    and reported healthy evidence as missing."""
    for cand in (d / name for d in OUTPUT_DIRS):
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


#: 17 of the 20 dates in replaydata.duckdb carry an intraday session;
#  07-31 / 08-05 / 08-11 are overnight-rollover days with no session.
SESSIONS = 17

DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")

#: keys that only annotate usability — on their own they measure nothing
STATUS_KEYS = ("status", "coverage", "state", "result_status")

#: statuses meaning "we looked and measured nothing"
NO_MEASUREMENT = {"COVERAGE", "NO_DATA", "NODATA", "MISSING",
                  "INSUFFICIENT_DATA", "EMPTY"}


def _status_token(record: dict) -> str | None:
    """First status-ish value in a record, upper-cased; None when absent."""
    for key in STATUS_KEYS:
        if key not in record:
            continue
        value = record[key]
        if isinstance(value, dict):
            value = value.get("status", value.get("state"))
        if isinstance(value, str):
            token = re.split(r"[^A-Za-z0-9]+", value.strip().upper())[0]
            if token:
                return token
    return None


def _has_measurement(record: dict) -> bool:
    """True when any non-status key carries a value that is not empty/null."""
    for key, value in record.items():
        if key in STATUS_KEYS:
            continue
        if value is None:
            continue
        if isinstance(value, (str, list, tuple, dict)) and len(value) == 0:
            continue
        return True
    return False


def _check_evidence(name: str, payload: Any) -> list[str]:
    """One evidence file must say WHICH sessions it measured, keep a
    measurement for each of them, and not be a bare coverage roll-up."""
    out: list[str] = []
    if not isinstance(payload, dict) or not payload:
        kind = ("empty object" if isinstance(payload, dict)
                else type(payload).__name__)
        out.append(f"{name}: cannot state which sessions it measured "
                   f"(payload is {kind}, not a session map)")
        return out

    date_keys = [k for k in payload if DATE_RE.fullmatch(str(k))]
    date_keyed = bool(date_keys) and len(date_keys) == len(payload)
    declared = "population" in payload or any(
        k in payload for k in ("sessions", "sessions_total", "rows", "dates"))

    if not (declared or date_keyed):
        keys = ", ".join(sorted(map(str, payload))[:6])
        out.append(f"{name}: cannot state which sessions it measured "
                   f"(no population/session-count field and not a date-keyed "
                   f"object; keys: {keys})")
        return out

    if date_keyed and len(date_keys) != SESSIONS:
        out.append(f"{name}: measured only {len(date_keys)} of {SESSIONS} "
                   f"sessions (expected one record per date)")
    for key in ("sessions", "sessions_total"):
        value = payload.get(key)
        if isinstance(value, int) and not isinstance(value, bool) \
                and value != SESSIONS:
            out.append(f"{name}: {key}={value}, expected {SESSIONS}")

    if not date_keyed:
        token = _status_token(payload)
        if token in NO_MEASUREMENT:
            out.append(f"{name}: coverage-only payload (status {token}, "
                       f"no measured sessions)")
        return out

    # Every date must carry an actual record, and the payload must not be a
    # status roll-up dressed as 17 sessions.
    bare: list[str] = []
    for key in sorted(date_keys):
        record = payload[key]
        if not isinstance(record, dict) or not record:
            kind = ("null" if record is None else
                    type(record).__name__ if not isinstance(record, dict)
                    else "empty object")
            out.append(f"{name}: {key} has no record ({kind})")
            continue
        if _status_token(record) in NO_MEASUREMENT \
                and not _has_measurement(record):
            bare.append(key)
    if bare and len(bare) == len(date_keys):
        out.append(f"{name}: coverage-only payload — all {len(bare)} date "
                   f"records publish a status ({_status_token(payload[bare[0]])}) "
                   f"and no measurement: {' '.join(bare[:3])}"
                   f"{' ...' if len(bare) > 3 else ''}")
    return out


#: Evidence artifact -> the contract id that describes it. These two carry NO
#: `schema` key, and adding one is not allowed: `_check_evidence` asserts the
#: payload's keys are exactly the session dates, so an extra key would break the
#: gate it is supposed to strengthen. The id is therefore supplied explicitly.
CONTRACT_ARTIFACTS: dict[str, str] = {
    "event_1200_events.json": "miniend.events/1",
    "event_1200_major_moves.json": "miniend.moves/1",
}


def _load_validate_file():
    """Import the shared validator without assuming `architecture/` is on sys.path."""
    import sys
    here = Path(__file__).resolve()
    for parent in here.parents:
        tools = parent / "architecture" / "tools"
        if (tools / "validate_artifact.py").is_file():
            if str(tools) not in sys.path:
                sys.path.insert(0, str(tools))
            import validate_artifact  # noqa: PLC0415

            return validate_artifact.validate_file
    raise ImportError(f"architecture/tools/validate_artifact.py not found above {here}")


def validate_contract_artifacts(paths: dict[str, Path] | None = None) -> list[str]:
    """Schema errors for the section's declared artifacts; [] when clean.

    `paths` exists for tests: pass temp copies so a broken artifact is proven
    broken without ever touching the real evidence.
    """
    out: list[str] = []
    try:
        validate_file = _load_validate_file()
    except Exception as exc:  # noqa: BLE001 - a missing gate is a problem, not a crash
        return [f"contract validator unavailable ({type(exc).__name__}: {exc})"]
    for name, schema_id in CONTRACT_ARTIFACTS.items():
        path = (paths or {}).get(name)
        if path is None:
            path = find_output(name)
        if path is None:
            out.append(f"{name}: missing (cannot validate {schema_id})")
            continue
        for error in validate_file(path, schema_id=schema_id):
            out.append(f"{name}: {error}")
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
        # A record must be able to say WHICH sessions it measured, must carry a
        # measurement per date, and must not be a COVERAGE-only shell.
        problems.extend(_check_evidence(name, payload))

    # Schema conformance: structure/shape, which _check_evidence cannot see.
    problems.extend(validate_contract_artifacts())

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
