"""common.py — the NUMBERS for the 1-230pm v2 report. Wording lives in the parts.

Rule (taken from 07-09am): **parts = wording, `common.py` = numbers, `ORDER` = order.**
Nothing in this module formats prose; nothing in the parts recomputes a statistic.
Every value here is read from, or aggregated out of, the evidence the section ships:

* ``findings/<date>_event_data.json`` — the per-session authority (17 files):
  ``window``, ``baseline``, ``modules``, ``rates``, ``phase``, ``consumption``,
  ``continuation_q1``.
* ``event_data/normalized/<module>/<date>.json`` — per-module measurement records
  (``coverage``, ``events``, ``measurements``, ``features``).
* ``event_data/manifest.json`` — ``schema``, ``sessions``, ``generated_at_utc``,
  ``modules``.

Aggregation is *counting existing fields*, never re-measuring a bar: the chapters
only read what the pipeline already wrote, and every chapter names the file it
read it from.
"""
from __future__ import annotations

import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

#: the four evidence modules, in window order
MODULES = ("1300_open", "1330_mid", "1400_hour", "1425_close")

TITLES = {
    "1300_open": "13:00–13:30 Opening",
    "1330_mid": "13:30–14:00 Mid",
    "1400_hour": "14:00–14:25 Hour",
    "1425_close": "14:25–14:30 Close (excluded from rates)",
}

WINDOWS = {
    "1300_open": "13:00–13:30",
    "1330_mid": "13:30–14:00",
    "1400_hour": "14:00–14:25",
    "1425_close": "14:25–14:30",
}

#: fixed section literals (the plan's numbers, quoted as literals — never derived)
X0_MIN, X1_MIN = 780, 870
WINDOW_UTC = ("13:00", "14:30")
EXCLUDED_MINUTES = (865, 869)
EXCLUDED_UTC = "14:25–14:29"
BARS_PER_SESSION = 90
SPIKE_THRESHOLD = 3.0

#: the plan's Q1 anchor, quoted for comparison only (spec: 71%, 12/17)
Q1_PLAN_COUNT, Q1_PLAN_DENOMINATOR = 12, 17


def pct(count: int, denominator: int) -> str:
    """`count/denominator` as a percentage string, `n/a` when the denominator is 0."""
    return f"{count / denominator * 100:.1f}%" if denominator else "n/a"


def mean(values: list[float]) -> float | None:
    return round(statistics.mean(values), 2) if values else None


def median(values: list[float]) -> float | None:
    return round(statistics.median(values), 2) if values else None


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


def dash_text(value: Any) -> str:
    """Print an evidence value, `—` for a missing one."""
    return "—" if value is None else str(value)


def dash_num(value: Any) -> str:
    """Print a numeric evidence value without inventing precision."""
    return "—" if value is None else f"{value:g}"


def minute_label(minute_of_day: int) -> str:
    """Minute-of-day integer as literal UTC `HH:MM` (no timezone conversion)."""
    return f"{minute_of_day // 60:02d}:{minute_of_day % 60:02d}"


def counter_text(counter: Counter, order: tuple[str, ...] | None = None) -> str:
    """`UP 10 / DOWN 7` — a distribution, largest first unless an order is given."""
    items = [(key, counter.get(key, 0)) for key in order] if order else counter.most_common()
    items = [(key, count) for key, count in items if count]
    return " / ".join(f"{key} {count}" for key, count in items) if items else "n/a"


# ---------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------
def load_sessions(repository: Path) -> list[dict[str, Any]]:
    """The 17 per-session evidence files, sorted by session date.

    `repository` is `event_data/`; the per-session authority sits in its sibling
    `findings/` (`SECTION/findings/<date>_event_data.json`).
    """
    folder = repository.parent / "findings"
    records = [json.loads(path.read_text(encoding="utf-8"))
               for path in sorted(folder.glob("*_event_data.json"))]
    return sorted(records, key=lambda record: record.get("session_date") or "")


def load_modules(repository: Path) -> dict[str, list[dict[str, Any]]]:
    """Per-module measurement records, one list per module folder."""
    return {module: [json.loads(path.read_text(encoding="utf-8"))
                     for path in sorted((repository / "normalized" / module).glob("*.json"))]
            for module in MODULES}


def load_manifest(repository: Path) -> dict[str, Any]:
    path = repository / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


# ---------------------------------------------------------------------------
# aggregation
# ---------------------------------------------------------------------------
def _module_stats(modules: dict[str, list[dict[str, Any]]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for module in MODULES:
        records = modules.get(module, [])
        measurements = [record.get("measurements") or {} for record in records]
        out[module] = {
            "records": len(records),
            "complete": sum(1 for record in records
                            if (record.get("coverage") or {}).get("status") == "COMPLETE"),
            "expected_bars": sum((record.get("coverage") or {}).get("expected_bars") or 0
                                 for record in records),
            "observed_bars": sum((record.get("coverage") or {}).get("observed_bars") or 0
                                 for record in records),
            "eligible_minutes": sum(m.get("eligible_minutes") or 0 for m in measurements),
            "spikes": sum(len(record.get("events") or []) for record in records),
            "range_pts": [m["range_pts"] for m in measurements if m.get("range_pts") is not None],
            "net_pts": [m["net_pts"] for m in measurements if m.get("net_pts") is not None],
        }
    return out


def _spikes(modules: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    events: list[dict[str, Any]] = []
    round_hour: list[dict[str, Any]] = []
    for module in MODULES:
        for record in modules.get(module, []):
            flagged = (record.get("features") or {}).get("round_hour_spike_minutes") or []
            for event in record.get("events") or []:
                row = {
                    "module": module,
                    "session_date": record.get("session_date"),
                    "minute_of_day": event.get("minute_of_day"),
                    "bar_utc": event.get("bar_utc"),
                    "volume": event.get("volume"),
                    "baseline_median_volume": event.get("baseline_median_volume"),
                    "ratio": event.get("ratio"),
                    "round_hour": event.get("minute_of_day") in flagged,
                }
                events.append(row)
                if row["round_hour"]:
                    round_hour.append(row)
    ratios = [row["ratio"] for row in events if row.get("ratio") is not None]
    volumes = [row["volume"] for row in events if row.get("volume") is not None]
    return {
        "events": events,
        "total": len(events),
        "round_hour": round_hour,
        "by_minute": Counter(row["minute_of_day"] for row in events
                             if row.get("minute_of_day") is not None),
        "by_module": Counter(row["module"] for row in events),
        "by_date": Counter(row["session_date"] for row in events),
        "ratios": ratios,
        "volumes": volumes,
    }


def _phase(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    results = [((session.get("phase") or {}).get("result") or {}) for session in sessions]
    results = [result for result in results if result.get("status") == "OK"]
    windows = ((sessions[0].get("phase") or {}).get("windows") if sessions else {}) or {}
    flow = [r.get("flow") or {} for r in results]
    priming = [r.get("priming") or {} for r in results]
    spike = [r.get("spike") or {} for r in results]
    post = [r.get("post") or {} for r in results]
    residual = [r.get("residual") or {} for r in results]
    return {
        "n": len(results),
        "windows": windows,
        "status": Counter((session.get("phase") or {}).get("status") for session in sessions),
        "cfg_status": Counter((result.get("cfg") or {}).get("status") for result in results),
        "denominator": Counter(result.get("denominator") for result in results),
        "normalizer": numeric_summary([(r.get("normalizer") or {}).get("value") for r in results
                                       if (r.get("normalizer") or {}).get("value") is not None]),
        "flow_direction": Counter(f.get("direction") for f in flow),
        "flow_frac": [f["frac"] for f in flow if f.get("frac") is not None],
        "flow_net_frac": [f["net_frac"] for f in flow if f.get("net_frac") is not None],
        "flow_range_pts": [f["range_pts"] for f in flow if f.get("range_pts") is not None],
        "priming_detected": Counter(p.get("detected") for p in priming),
        "priming_opposes": Counter(p.get("opposes_flow") for p in priming),
        "priming_direction": Counter(p.get("direction") for p in priming),
        "spike_utc": Counter(s.get("utc") for s in spike),
        "spike_direction": Counter(s.get("direction") for s in spike),
        "spike_real": Counter(s.get("is_real_spike") for s in spike),
        "spike_volume": [s["volume"] for s in spike if s.get("volume") is not None],
        "spike_body_pts": [s["body_pts"] for s in spike if s.get("body_pts") is not None],
        "spike_range_pts": [s["range_pts"] for s in spike if s.get("range_pts") is not None],
        "spike_range_frac": [s["range_frac"] for s in spike if s.get("range_frac") is not None],
        "post_direction": Counter(p.get("direction") for p in post),
        "post_real": Counter(p.get("is_real_reaction") for p in post),
        "post_frac": [p["frac"] for p in post if p.get("frac") is not None],
        "post_recovery_holds": Counter(p.get("recovery_holds") for p in post),
        "post_recovery_attempts": [p["recovery_attempts"] for p in post
                                   if p.get("recovery_attempts") is not None],
        "residual_frac": [r["frac"] for r in residual if r.get("frac") is not None],
        "sequence": Counter(tuple(result.get("sequence") or []) for result in results),
    }


def _consumption(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    records = [session.get("consumption") or {} for session in sessions]
    records = [record for record in records if record.get("status")]
    wide = [r.get("wide_event") or {} for r in records]
    wipe = [r.get("wipe") or {} for r in records]
    grade = [r.get("grade") or {} for r in records]
    return {
        "n": len(records),
        "status": Counter(r.get("status") for r in records),
        "source_tool": Counter(r.get("source_tool") for r in records),
        "wide_direction": Counter(w.get("direction") for w in wide),
        "wide_move_pts": [w["move_pts"] for w in wide if w.get("move_pts") is not None],
        "wide_minutes": [w["minutes"] for w in wide if w.get("minutes") is not None],
        "wipe_pct": [w["wipe_pct"] for w in wipe if w.get("wipe_pct") is not None],
        "consumed_in_frame": Counter(w.get("consumed_in_frame") for w in wipe),
        "capped": Counter(w.get("capped") for w in wipe),
        "grade_status": Counter(g.get("status") for g in grade),
        "grade_pct": [g["pct"] for g in grade if g.get("pct") is not None],
        "grade_notable": Counter(g.get("notable") for g in grade),
        "resolution_bars": Counter((r.get("windows") or {}).get("resolution_bars") for r in records),
    }


def _q1(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    records = [session.get("continuation_q1") or {} for session in sessions]
    records = [record for record in records if record.get("measured")]
    return {
        "n": len(records),
        "verdict": Counter(record.get("verdict") for record in records),
        "sign_agreement": Counter(record.get("sign_agreement") for record in records),
        "direction_1200_1300": Counter(record.get("direction_1200_1300") for record in records),
        "direction_1200_1429": Counter(record.get("direction_1200_1429") for record in records),
        "leg_1200_1300_pts": [r["leg_1200_1300_pts"] for r in records
                              if r.get("leg_1200_1300_pts") is not None],
        "leg_1200_1429_pts": [r["leg_1200_1429_pts"] for r in records
                              if r.get("leg_1200_1429_pts") is not None],
        "flat_threshold": Counter(record.get("flat_threshold_pts") for record in records),
        "question": next((record.get("question") for record in records
                          if record.get("question")), None),
        "anchors": next((record.get("anchors") for record in records
                         if record.get("anchors")), {}),
        "measured": sum(1 for record in records if record.get("measured")),
    }


def bundle(repository: Path) -> dict[str, Any]:
    """Everything a chapter needs, computed once from the shipped evidence."""
    sessions = load_sessions(repository)
    modules = load_modules(repository)
    manifest = load_manifest(repository)
    module_stats = _module_stats(modules)
    spikes = _spikes(modules)

    #: the rates block repeats the same baseline/denominator on every session file
    denominators = [(session.get("rates") or {}).get("volume_spike_cross_day") or {}
                    for session in sessions]
    baseline = (sessions[0].get("baseline") if sessions else {}) or {}
    window = (sessions[0].get("window") if sessions else {}) or {}
    return {
        "sessions": sessions,
        "by_date": {session.get("session_date"): session for session in sessions},
        "dates": [session.get("session_date") for session in sessions if session.get("session_date")],
        "modules": modules,
        "module_stats": module_stats,
        "manifest": manifest,
        "window": window,
        "baseline": baseline,
        "spikes": spikes,
        "evidence_denominator": sum(record.get("denominator") or 0 for record in denominators),
        "phase": _phase(sessions),
        "consumption": _consumption(sessions),
        "q1": _q1(sessions),
        "counts": {
            "sessions": len(sessions),
            "module_records": sum(stat["records"] for stat in module_stats.values()),
            "module_complete": sum(stat["complete"] for stat in module_stats.values()),
            "spike_events": spikes["total"],
            "eligible_minutes": sum(stat["eligible_minutes"] for stat in module_stats.values()),
        },
    }
