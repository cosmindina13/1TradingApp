"""common.py — the NUMBERS for the 09–10am v2 report. Wording lives in the parts.

Rule (taken from 07–09am): **parts = wording, `common.py` = numbers, `ORDER` = order.**
Nothing in this module formats prose; nothing in the parts recomputes a statistic.
Every value here is read from, or aggregated out of, the same evidence JSON the
v1 report read (`event_data/normalized/**` + `event_data/context_diagnostics.json`).
"""
from __future__ import annotations

import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

#: primary detectors, in report order
MODULES = ("0900_0910", "0915_1000", "0919_drop", "box_flag",
           "event_length", "phase", "london_open", "normalized_15s")
#: secondary analyzers, in report order
SECONDARY_MODULES = ("event_length", "phase", "london_open")

TITLES = {
    "0900_0910": "09:00–09:10 Opening",
    "0915_1000": "09:15–10:00 Structure",
    "0919_drop": "09:19 Drop",
    "box_flag": "BOX / FLAG",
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


def pct(count: int, denominator: int) -> str:
    return f"{count / denominator * 100:.1f}%" if denominator else "n/a"


def numeric_summary(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "mean": None, "median": None, "min": None, "max": None}
    return {
        "count": len(values),
        "mean": round(statistics.mean(values), 2),
        "median": round(statistics.median(values), 2),
        "min": round(min(values), 2),
        "max": round(max(values), 2),
    }


def stats(values: list[float]) -> str:
    if not values:
        return "n/a"
    return (f"mean {statistics.mean(values):.1f} / median {statistics.median(values):.1f} "
            f"/ min {min(values):.1f} / max {max(values):.1f}")


# ---------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------
def load_records(repository: Path) -> dict[str, list[dict[str, Any]]]:
    output: dict[str, list[dict[str, Any]]] = {}
    for module in MODULES:
        base = repository / "normalized_15s" if module == "normalized_15s" else repository / "normalized" / module
        output[module] = [json.loads(path.read_text(encoding="utf-8"))
                          for path in sorted(base.glob("*.json"))]
    return output


def load_context(repository: Path) -> dict[str, Any]:
    path = repository / "context_diagnostics.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def load_outcomes(repository: Path) -> dict[str, Any]:
    """The outcomes roll-up (`findings/outcomes_0910.json`), empty when absent."""
    path = repository.parent / "findings" / "outcomes_0910.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def load_outcome_sessions(repository: Path) -> list[dict[str, Any]]:
    """The per-session outcomes records, sorted by session date."""
    folder = repository / "normalized" / "outcomes"
    records = [json.loads(path.read_text(encoding="utf-8"))
               for path in sorted(folder.glob("*.json"))]
    return sorted(records, key=lambda record: record.get("session_date")
                  or record["consumption"]["date"])


def dash_text(value: Any) -> str:
    """Print an evidence value, `—` for a missing one."""
    return "—" if value is None else str(value)


def dash_num(value: Any) -> str:
    """Print a numeric evidence value without inventing precision."""
    return "—" if value is None else f"{value:g}"


def complete_of(records: dict[str, list[dict[str, Any]]]) -> dict[str, list[dict[str, Any]]]:
    return {module: [r for r in values if r.get("coverage", {}).get("status") == "COMPLETE"]
            for module, values in records.items()}


def bundle(repository: Path) -> dict[str, Any]:
    """Everything a chapter needs, computed once."""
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
