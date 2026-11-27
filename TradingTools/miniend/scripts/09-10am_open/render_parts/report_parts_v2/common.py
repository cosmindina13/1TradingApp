"""common.py — the NUMBERS for the 09–10am v2 report. Wording lives in the parts.

Rule (taken from 07–09am): **parts = wording, `common.py` = numbers, `ORDER` = order.**
Nothing in this module formats prose; nothing in the parts recomputes a statistic.
Every value here is read from, or aggregated out of, `section_findings` rows for
this section (one row per tool/session, payload nested in full) plus the
section-wide context files under `findings/`. The `repository` arguments are kept
only so existing callers keep working; per-date evidence is no longer a folder.
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any

#: 09-10am_open/ -- the section root that owns `findings/`.
SECTION = Path(__file__).resolve().parents[2]
SECTION_ID = "09-10am_open"
# `core/` lives in scripts/, four levels up (report_parts_v2 -> render_parts ->
# 09-10am_open -> scripts), and `shared/` lives beside it.
SCRIPTS = Path(__file__).resolve().parents[3]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
from core import store  # noqa: E402

#: primary detectors, in report order
MODULES = ("0900_0910", "0915_1000", "0919_drop",
           "event_length", "phase", "london_open", "normalized_15s")
#: secondary analyzers, in report order
SECONDARY_MODULES = ("event_length", "phase", "london_open")

TITLES = {
    "0900_0910": "09:00–09:10 Opening",
    "0915_1000": "09:15–10:00 Structure",
    "0919_drop": "09:19 Drop",
    "event_length": "Sustained legs (09:00–10:00)",
    "phase": "Phase classifier (08:45–10:00)",
    "london_open": "London-open engine (08:45–09:15)",
    "normalized_15s": "15-second normalized surge (08:58–09:15)",
}
WINDOWS = {
    "event_length": "09:00–10:00",
    "phase": "08:45–10:00",
    "london_open": "08:45–09:15",
}


# The ONE distribution shape now lives in shared/measurements.py (2026-11-19).
# These names stay as thin aliases so the ~31 call sites below keep working
# untouched; a new section imports from shared directly.
from shared.measurements import (  # noqa: E402
    format_ratio as pct,
    format_stats as stats,
    summary_stats as numeric_summary,
)


# ---------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------
def _payloads(tool: str) -> list[dict[str, Any]]:
    """Every `section_findings` payload for one tool, sorted by session date.

    `payload` is stored as a JSON string (VARCHAR column), so each row is
    decoded here and callers keep receiving plain dicts -- the same shape the
    per-date JSON files used to have.
    """
    rows = store.read_rows("section_findings", section_id=SECTION_ID, tool=tool)
    output: list[dict[str, Any]] = []
    for row in rows:
        payload = row.get("payload")
        if isinstance(payload, str):
            payload = json.loads(payload) if payload else {}
        if payload:
            output.append(payload)
    return sorted(output, key=lambda record: record.get("session_date") or "")


def load_records(repository: Path | None = None) -> dict[str, list[dict[str, Any]]]:
    """Per-family records from `section_findings`, one list per report module.

    `normalized_15s` is NOT its own tool: `tools/event_london_opening.py` emits
    the 15-second slice in the same run as `london_open`, so it is nested inside
    that payload under ``normalized_15s`` (plan D-B/C). `repository` is accepted
    and ignored -- per-date evidence is no longer a folder.
    """
    output: dict[str, list[dict[str, Any]]] = {}
    for module in MODULES:
        if module == "normalized_15s":
            output[module] = [record["normalized_15s"]
                              for record in _payloads("london_open")
                              if record.get("normalized_15s")]
        else:
            output[module] = _payloads(module)
    return output


def _finding_file(name: str) -> Path:
    return SECTION / "findings" / name


def load_context(repository: Path | None = None) -> dict[str, Any]:
    """`findings/context_diagnostics.json` -- section-wide, not per-session."""
    path = _finding_file("context_diagnostics.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def load_outcomes(repository: Path | None = None) -> dict[str, Any]:
    """The outcomes roll-up (`findings/outcomes_0910.json`), empty when absent."""
    path = _finding_file("outcomes_0910.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def load_outcome_sessions(repository: Path | None = None) -> list[dict[str, Any]]:
    """The per-session outcomes records, sorted by session date."""
    return _payloads("outcomes")


def dash_text(value: Any) -> str:
    """Print an evidence value, `—` for a missing one."""
    return "—" if value is None else str(value)


def dash_num(value: Any) -> str:
    """Print a numeric evidence value without inventing precision."""
    return "—" if value is None else f"{value:g}"


def complete_of(records: dict[str, list[dict[str, Any]]]) -> dict[str, list[dict[str, Any]]]:
    return {module: [r for r in values if r.get("coverage", {}).get("status") == "COMPLETE"]
            for module, values in records.items()}


def bundle(repository: Path | None = None) -> dict[str, Any]:
    """Everything a chapter needs, computed once.

    `repository` is accepted and ignored: every loader reads the DB or
    `findings/` and no longer needs a per-date folder.
    """
    records = load_records(repository)
    context = load_context(repository)
    complete = complete_of(records)
    dates = sorted({r["session_date"] for values in records.values() for r in values
                    if r.get("session_date")})
    resolutions: dict[str, str] = {}
    for module, values in records.items():
        found = sorted({r.get("resolution", "unknown") for r in values if r.get("resolution")})
        if found:
            resolutions[module] = ", ".join(found)
    by_date: dict[Any, dict[str, Any]] = {}
    for module, values in records.items():
        for record in values:
            by_date.setdefault(record.get("session_date"), {})[module] = record
    return {
        "records": records,
        "complete": complete,
        "context": context,
        "outcomes": load_outcomes(repository),
        "outcome_sessions": load_outcome_sessions(repository),
        "dates": dates,
        "resolutions": resolutions,
        "by_date": by_date,
        "counts": {
            "candidate": sum(len(v) for v in records.values()),
            "complete": sum(len(v) for v in complete.values()),
            "missing": sum(len(records[m]) - len(complete[m]) for m in MODULES),
        },
    }


def counter_of(records: list[dict[str, Any]], *path: str) -> Counter:
    """Counter over a nested key path, skipping records where it is absent."""
    out: Counter = Counter()
    for record in records:
        value: Any = record
        for step in path:
            value = (value or {}).get(step) if isinstance(value, dict) else None
        if value not in (None, ""):
            out[value] += 1
    return out
