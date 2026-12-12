"""Evidence stage — 1-2:30pm section (`1-230pm_open`).

Window
------
`[780, 870)` minutes-of-day UTC = **13:00-14:30**, half-open, so exactly 90
1-minute bars per session (proven twice in the canonical plan: 1530 = 17 x 90
rows; the closed encoding `[780, 870]` returns 91 bars and 0/17 dates).

Excluded segment
----------------
Minutes **865-869 (14:25-14:29)** are the settlement ramp: 1,811% of body
volume ratio 1.81x, an artifact of the close, not of the market (plan §2,
Trap 1). Those bars are still READ for measurement endpoints (the 14:29 close
is the Q1 endpoint) but they never enter a rate denominator. Every module
payload carries `"excluded_minutes": [865, 869]`.

Baseline
--------
**Cross-day hour-slot, leave-one-out.** Each minute's volume is compared with
the SAME clock minute on the OTHER usable sessions (median of n-1 values), so
13:30 and 14:00 round-hour spikes are read against the same clock minute on
17 sessions instead of against a trailing window that cannot tell a session
artifact from a market event (plan §2, Trap 2). The morning section's adapter this file
is adapted from had no cross-day baseline at all, so this is new code, not a
replacement of a trailing one.

What it writes (JSON authority only)
------------------------------------
    findings/<date>_event_data.json                  one per session
    event_data/normalized/<module>/<date>.json       per module per session
    event_data/normalized_15s/<date>.json            15-sec overlay (methodology)
    event_data/manifest.json                         exactly 4 keys

Numbers only: no detector is invented here. Every measurement comes from
`shared/` (`event_phase.decompose`, `consumption`, `coverage`, `population`,
`measurements`). Nothing is imported from another section.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                              # the section root
sys.path.insert(0, str(ROOT.parent))            # scripts/ — shared/ lives there

from shared.consumption import (                # noqa: E402
    NOT_FOUND as NO_WIDE_EVENT,
    find_wide_event,
    grade_wipe,
    measure_wipe,
    window as minute_window,
)
from shared.coverage import coverage_from_counts  # noqa: E402
from shared.event_phase import PhaseWindows, decompose  # noqa: E402
from shared.measurements import points_to_ticks  # noqa: E402
from shared.population import ROLLOVER_SESSIONS, usable_sessions  # noqa: E402
from shared.measurements import normalize_surge  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DEFAULT_DB = Path(str(_paths.REPLAY_DB))
CONTRACT = "miniend.result/1.0"
SCHEMA = "miniend.event_data/1"

#: The repository INDEX is a different shape from the per-session record, so it
#: carries its own id. Sharing one id across two shapes is what made the manifest
#: unvalidatable before 2026-11-16.
MANIFEST_SCHEMA = "miniend.manifest/1"
SECTION = "1-230pm_open"
TOOL_VERSION = "1-230pm-evidence/1"

# --- the window, once --------------------------------------------------------
X0_MIN = 780        # 13:00 = 13*60
X1_MIN = 870        # 14:30 = 14*60 + 30 ; window = 90 min = 90 x 1-min bars
WINDOW_BARS = X1_MIN - X0_MIN

# --- the excluded settlement ramp, inclusive endpoints -----------------------
EXCLUDED_LO = 865   # 14:25
EXCLUDED_HI = 869   # 14:29
EXCLUDED_MINUTES = [EXCLUDED_LO, EXCLUDED_HI]
EXCLUDED_NOTE = (
    "14:25-14:29 settlement ramp: 1.81x body volume, an artifact of the close. "
    "Bars are read as measurement endpoints (14:29 close) but never enter a "
    "rate denominator."
)

#: The phase decomposition this section asks for. `windows=` is required and
#: keyword-only in `shared/event_phase.decompose`; a default would silently
#: measure another section's clock.
PHASE_WINDOWS = PhaseWindows(
    flow_lo=720, flow_hi=780, event_min=780,
    post_lo=781, post_hi=827, priming_lo=775,
)

#: Cross-day hour-slot spike threshold. A minute is a spike when its volume is
#: at least this multiple of the same clock minute's median on the other
#: sessions. 3x is the plan's own spike definition (§1).
SPIKE_RATIO = 3.0

#: Round-hour minutes inside the window. Their cross-day ratio is reported next
#: to the spike so a data artifact is never published as a market event.
ROUND_HOUR_MINUTES = (780, 810, 840)     # 13:00, 13:30, 14:00

#: The consumption search/resolution windows: the event is sought in the flow
#: hour (12:00-13:00) and resolved across the window BODY, ramp removed.
CONSUMPTION_SEARCH = (720, 780)
CONSUMPTION_RESOLUTION = (780, EXCLUDED_LO)

#: Continuation anchors. Prices are taken at the close of the last bar BEFORE
#: the boundary, which is the price standing AT the boundary:
#:   1200 <- close of the 11:59 bar (minute 719)
#:   1300 <- close of the 12:59 bar (minute 779)
#:   1429 <- close of the 14:29 bar (minute 869) — a measurement endpoint only.
CONT_P_1200 = 719
CONT_P_1300 = 779
CONT_P_1429 = 869
FLAT_EPS_PTS = 0.25      # one tick: below this a leg is flat, not directional

#: The four evidence modules. The canonical plan lists no per-pattern keys for
#: this section, so the module set follows the window's OWN clock structure —
#: contiguous, half-open, together covering [780, 870) exactly once.
EVENT_MODULES: dict[str, dict[str, Any]] = {
    "1300_open": {
        "lo": 780, "hi": 810, "expected_bars": 30,
        "label": "13:00-13:30 UTC open half-hour",
        "excluded_from_rates": False,
    },
    "1330_mid": {
        "lo": 810, "hi": 840, "expected_bars": 30,
        "label": "13:30-14:00 UTC mid window (round-hour boundary at 13:30)",
        "excluded_from_rates": False,
    },
    "1400_hour": {
        "lo": 840, "hi": 865, "expected_bars": 25,
        "label": "14:00-14:24 UTC hour boundary, ramp removed",
        "excluded_from_rates": False,
    },
    "1425_close": {
        "lo": 865, "hi": 870, "expected_bars": 5,
        "label": "14:25-14:29 UTC settlement ramp — measured, never a rate input",
        "excluded_from_rates": True,
    },
}

#: 15-second overlay. Reusable methodology, caller-supplied window, so it is a
#: separate evidence stream (`normalized_15s/`), never a per-event module.
#: The adapted morning adapter's opening-surge overlay shifts onto this
#: section's open: a 12:58 baseline and a 13:15 end. Resolution is 15s
#: (the plan's overlay, §5).
NORMALIZER_MODULE = "shared.measurements"
NORMALIZER_WINDOWS = {
    "afternoon_surge": {
        "name": "afternoon_surge",
        "start_utc": "12:58",
        "end_utc": "13:15",
        "baseline_utc": "12:58",
        "min_range_ticks": 14.0,
    },
}


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def minute_of(ts: datetime) -> int:
    return ts.hour * 60 + ts.minute


def hhmm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def utc_stamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def r2(value: Any) -> float | None:
    if value is None:
        return None
    value = float(value)
    if math.isnan(value) or math.isinf(value):
        return None
    return round(value, 2)


def ticks(points: float | None) -> float | None:
    if points is None:
        return None
    return r2(points_to_ticks(points))


def is_excluded(minute: int) -> bool:
    """The 14:25-14:29 ramp, inclusive endpoints: [865, 869]."""
    return EXCLUDED_LO <= minute <= EXCLUDED_HI


def _clean(obj: Any) -> Any:
    """JSON-safe copy: datetimes -> UTC ISO-8601, NaN/Inf -> None."""
    if isinstance(obj, dict):
        return {str(key): _clean(value) for key, value in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(value) for value in obj]
    if isinstance(obj, datetime):
        stamp = obj.replace(microsecond=0)
        if stamp.tzinfo is None:
            return stamp.isoformat() + "Z"
        return stamp.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    if isinstance(obj, date):
        return obj.isoformat()
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, (int, str, bool)) or obj is None:
        return obj
    return str(obj)


def _contract_writer():
    """Import the shared contract writer without assuming `architecture/` is on sys.path."""
    import sys
    here = Path(__file__).resolve()
    for parent in here.parents:
        tools = parent / "architecture" / "tools"
        if (tools / "contract_writer.py").is_file():
            if str(tools) not in sys.path:
                sys.path.insert(0, str(tools))
            import contract_writer  # noqa: PLC0415
            return contract_writer
    raise ImportError(f"architecture/tools/contract_writer.py not found above {here}")


def write_json(path: Path, payload: Any, *, validate: bool = False) -> Path:
    """Write through the ONE contract writer (atomic, byte-identical to the old code).

    `validate=True` is only for artifacts whose shape is registered in
    `architecture/contracts/schemas/`. Two write targets here are deliberately NOT
    validated: the per-module `normalized/*.json` records carry the
    `miniend.result/1.0` envelope (`contract` key, not `schema`), and
    `manifest.json` reuses the `miniend.event_data/1` id for a DIFFERENT shape.
    Validating either would reject a legitimate artifact.
    """
    return _contract_writer().write_artifact(path, payload, validate=validate)


def config_hash() -> str:
    """Stable fingerprint of every caller-owned constant above."""
    config = {
        "window": [X0_MIN, X1_MIN],
        "excluded": EXCLUDED_MINUTES,
        "phase_windows": {
            "flow_lo": PHASE_WINDOWS.flow_lo, "flow_hi": PHASE_WINDOWS.flow_hi,
            "event_min": PHASE_WINDOWS.event_min,
            "post_lo": PHASE_WINDOWS.post_lo, "post_hi": PHASE_WINDOWS.post_hi,
            "priming_lo": PHASE_WINDOWS.priming_lo,
        },
        "spike_ratio": SPIKE_RATIO,
        "modules": {key: [spec["lo"], spec["hi"]] for key, spec in EVENT_MODULES.items()},
        "normalizer": NORMALIZER_WINDOWS,
    }
    blob = json.dumps(config, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


CONFIG_HASH = config_hash()


def provenance(derived_at: str) -> dict[str, Any]:
    return {
        "source_tool": "1-230pm_open/pipelines/build_event_data.py",
        "tool_version": TOOL_VERSION,
        "config_hash": CONFIG_HASH,
        "derived_at_utc": derived_at,
    }


def duckdb_connection(db_path: Path = DEFAULT_DB):
    import duckdb
    return duckdb.connect(str(db_path), read_only=True)


def coverage(status: str, expected: int, observed: int) -> dict[str, Any]:
    """Call-site wrapper; the arithmetic lives in shared/coverage.py."""
    return coverage_from_counts(observed, expected, status)


def status_for(expected: int, observed: int) -> str:
    if observed == expected:
        return "COMPLETE"
    return "PARTIAL" if observed else "MISSING"


# ---------------------------------------------------------------------------
# data loading — one read, all sessions
# ---------------------------------------------------------------------------

def load_window(db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    """Bars for the measurement span of every usable session.

    The span starts at 11:59 (minute 719) because the Q1 continuation leg is
    anchored on the 12:00 boundary price and the phase flow window is
    12:00-13:00. The rows are the 1-minute authority; nothing is resampled.
    """
    connection = duckdb_connection(db_path)
    try:
        days, population = usable_sessions(connection, "bars_1min")
        rows = connection.execute(
            "SELECT CAST(bucket AS DATE) AS d, bucket, open, high, low, close, volume "
            "FROM bars_1min WHERE instrument = 'NQ' "
            "AND (EXTRACT(hour FROM bucket) * 60 + EXTRACT(minute FROM bucket)) "
            "BETWEEN ? AND ? ORDER BY bucket",
            [CONT_P_1200, X1_MIN - 1],
        ).fetchall()
    finally:
        connection.close()

    usable = set(days)
    bars: dict[str, list[tuple[Any, float, float, float, float, int]]] = {day: [] for day in days}
    volumes: dict[str, dict[int, float]] = {day: {} for day in days}
    for _d, bucket, open_, high, low, close, volume in rows:
        day = str(bucket.date())
        if day not in usable:
            continue
        bars[day].append((bucket, float(open_), float(high), float(low), float(close), int(volume or 0)))
        volumes[day][minute_of(bucket)] = float(volume or 0)
    return {
        "days": days,
        "population": population,
        "bars": bars,
        "volumes": volumes,
    }


def slot_median(volumes: dict[str, dict[int, float]], minute: int,
                exclude: str, population: Sequence[str]) -> tuple[float | None, int]:
    """Leave-one-out median volume for one clock minute-slot.

    The session being measured is REMOVED before the median is taken; that is
    what makes 13:30/14:00 round-hour spikes comparable across sessions
    instead of against themselves.
    """
    values = [volumes[day][minute] for day in population
              if day != exclude and minute in volumes[day]]
    if not values:
        return None, 0
    return float(statistics.median(values)), len(values)


# ---------------------------------------------------------------------------
# per-module measurement
# ---------------------------------------------------------------------------

def measure_module(module_key: str, spec: dict[str, Any], day: str,
                   bars: list[Sequence[Any]], volumes: dict[str, dict[int, float]],
                   population: Sequence[str], generated_at: str) -> dict[str, Any]:
    """One clock segment: coverage, cross-day spikes, and its own rate parts."""
    lo, hi = spec["lo"], spec["hi"]
    expected = spec["expected_bars"]
    segment = [bar for bar in bars if lo <= minute_of(bar[0]) < hi]
    minutes = [minute_of(bar[0]) for bar in segment]
    rate_minutes = [m for m in minutes if not is_excluded(m)]

    spikes: list[dict[str, Any]] = []
    ratios: list[float] = []
    leave_out_ns: list[int] = []
    for bar in segment:
        minute = minute_of(bar[0])
        volume = float(bar[5] or 0)
        median, n_used = slot_median(volumes, minute, day, population)
        leave_out_ns.append(n_used)
        ratio = (volume / median) if median else None
        if ratio is not None:
            ratios.append(ratio)
        excluded = is_excluded(minute)
        round_hour = minute in ROUND_HOUR_MINUTES
        if ratio is not None and ratio >= SPIKE_RATIO:
            spikes.append({
                "type": "VOLUME_SPIKE_CROSS_DAY",
                "minute_of_day": minute,
                "bar_utc": bar[0],
                "volume": int(volume),
                "baseline_median_volume": r2(median),
                "baseline_leave_out_sessions": n_used,
                "ratio": round(ratio, 2),
                "round_hour": round_hour,
                "round_hour_artifact": bool(round_hour),
                "counts_toward_rate": not excluded,
            })

    rate_spikes = [event for event in spikes if event["counts_toward_rate"]]
    warnings: list[dict[str, str]] = []
    status = status_for(expected, len(segment))
    if status != "COMPLETE":
        warnings.append({
            "code": status,
            "path": "coverage",
            "message": f"segment {hhmm(lo)}-{hhmm(hi)} has {len(segment)}/{expected} 1-min bars",
        })

    first, last = (segment[0], segment[-1]) if segment else (None, None)
    high = max((float(bar[2]) for bar in segment), default=None)
    low = min((float(bar[3]) for bar in segment), default=None)
    range_pts = r2(high - low) if high is not None and low is not None else None
    net_pts = r2(float(last[4]) - float(first[1])) if first and last else None

    return {
        "contract": CONTRACT,
        "result_type": "event_measurement",
        "module": module_key,
        "module_version": TOOL_VERSION,
        "generated_at_utc": generated_at,
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": day,
        "resolution": "1min",
        "aggregation_period": "1d",
        "windows": {
            "utc": [hhmm(lo), hhmm(hi)],
            "minutes_of_day": [lo, hi],
            "half_open": True,
            "label": spec["label"],
            "excluded_from_rates": spec["excluded_from_rates"],
        },
        "excluded_minutes": EXCLUDED_MINUTES,
        "excluded_note": EXCLUDED_NOTE,
        "coverage": coverage(status, expected, len(segment)),
        "events": spikes,
        "measurements": {
            "bar_count": len(segment),
            "eligible_minutes": len(rate_minutes),
            "open": r2(first[1]) if first else None,
            "high": r2(high),
            "low": r2(low),
            "close": r2(last[4]) if last else None,
            "range_pts": range_pts,
            "range_ticks": ticks(range_pts),
            "net_pts": net_pts,
            "net_ticks": ticks(net_pts),
            "volume_total": int(sum(float(bar[5] or 0) for bar in segment)),
            "volume_mean": r2(statistics.fmean(float(bar[5] or 0) for bar in segment)) if segment else None,
            "baseline_median_volume": r2(statistics.median(ratios)) if ratios else None,
            "spike_ratio_threshold": SPIKE_RATIO,
            "spike_count": len(rate_spikes),
            "spike_rate": {
                "count": len(rate_spikes),
                "denominator": len(rate_minutes),
                "definition": "eligible 1-min slots in this segment; the 865-869 ramp is never eligible",
            },
        },
        "features": {
            "round_hour_minutes": [m for m in ROUND_HOUR_MINUTES if lo <= m < hi],
            "round_hour_spike_minutes": sorted(e["minute_of_day"] for e in rate_spikes if e["round_hour"]),
            "max_ratio": r2(max(ratios)) if ratios else None,
        },
        "labels": {
            "module_excluded_from_rates": spec["excluded_from_rates"],
            "settlement_ramp_present": any(is_excluded(m) for m in minutes),
        },
        "comparisons": {
            "cross_day_hour_slot": {
                "kind": "leave_one_out",
                "statistic": "median volume of the same clock minute on the other sessions",
                "sessions_used_min": min(leave_out_ns) if leave_out_ns else 0,
                "sessions_used_max": max(leave_out_ns) if leave_out_ns else 0,
                "leave_out_session": day,
            }
        },
        "warnings": warnings,
        "source": {
            "module": "pipelines/build_event_data.py",
            "database": str(DEFAULT_DB),
            "table": "bars_1min",
            "source_schema": "session-segment",
        },
        "provenance": provenance(generated_at),
        "legacy": {},
    }


# ---------------------------------------------------------------------------
# the window-level measurements: phase, consumption, continuation (Q1)
# ---------------------------------------------------------------------------

def phase_record(bars: list[Sequence[Any]]) -> dict[str, Any]:
    result = decompose(bars, windows=PHASE_WINDOWS)
    return {
        "windows": {
            "flow": [PHASE_WINDOWS.flow_lo, PHASE_WINDOWS.flow_hi],
            "event_minute": [PHASE_WINDOWS.event_min, PHASE_WINDOWS.event_min + 1],
            "post": [PHASE_WINDOWS.post_lo, PHASE_WINDOWS.post_hi],
            "priming_lo": PHASE_WINDOWS.priming_lo,
            "utc": {
                "flow": [hhmm(PHASE_WINDOWS.flow_lo), hhmm(PHASE_WINDOWS.flow_hi)],
                "post": [hhmm(PHASE_WINDOWS.post_lo), hhmm(PHASE_WINDOWS.post_hi)],
                "priming_lo": hhmm(PHASE_WINDOWS.priming_lo),
            },
        },
        "result": result,
        "status": result.get("status", "OK"),
    }


def consumption_record(bars: list[Sequence[Any]]) -> dict[str, Any]:
    """Grade the afternoon against the 12:00-13:00 excursion.

    The search window is the flow hour; the resolution window is the window
    BODY with the settlement ramp removed. The grade itself is
    `shared/consumption.grade_wipe` — never reimplemented here.
    """
    search = minute_window(bars, *CONSUMPTION_SEARCH)
    resolution = minute_window(bars, *CONSUMPTION_RESOLUTION)
    windows = {
        "search": [hhmm(CONSUMPTION_SEARCH[0]), hhmm(CONSUMPTION_SEARCH[1])],
        "resolution": [hhmm(CONSUMPTION_RESOLUTION[0]), hhmm(CONSUMPTION_RESOLUTION[1])],
        "resolution_bars": len(resolution),
    }
    if not search or not resolution:
        return {"status": "COVERAGE", "graded": False, "windows": windows,
                "search_bars": len(search), "resolution_bars": len(resolution)}
    event = find_wide_event(bars, search)
    if event.get("status") == NO_WIDE_EVENT:
        return {"status": NO_WIDE_EVENT, "graded": False, "wide_event": False,
                "windows": windows, "search_bars": len(search)}
    wipe = measure_wipe(bars, event, resolution)
    return {
        "status": "MEASURED",
        "wide_event": event,
        "wipe": wipe,
        "grade": grade_wipe(wipe.get("wipe_pct")),
        "windows": windows,
        "source_tool": "shared/consumption.py",
    }


def _close_at(bar_by_minute: dict[int, Sequence[Any]], minute: int) -> float | None:
    bar = bar_by_minute.get(minute)
    return r2(bar[4]) if bar else None


def continuation_q1(bars: list[Sequence[Any]]) -> dict[str, Any]:
    """Q1 — does the afternoon extend or retrace the 12:00 move?

    Two legs from the same 12:00 anchor:
        leg_1200_1300 = P(13:00) - P(12:00)
        leg_1200_1429 = P(14:29) - P(12:00)
    Same sign  -> the afternoon EXTENDS; opposite -> it RETRACES.
    14:29 is a MEASUREMENT ENDPOINT: it is inside the excluded ramp and is
    never used as a rate input anywhere in this file.
    """
    bar_by_minute = {minute_of(bar[0]): bar for bar in bars}
    p_1200 = _close_at(bar_by_minute, CONT_P_1200)
    p_1300 = _close_at(bar_by_minute, CONT_P_1300)
    p_1429 = _close_at(bar_by_minute, CONT_P_1429)

    leg_1300 = r2(p_1300 - p_1200) if p_1200 is not None and p_1300 is not None else None
    leg_1429 = r2(p_1429 - p_1200) if p_1200 is not None and p_1429 is not None else None

    def direction(leg: float | None) -> str | None:
        if leg is None:
            return None
        if abs(leg) < FLAT_EPS_PTS:
            return "FLAT"
        return "UP" if leg > 0 else "DOWN"

    d_1300, d_1429 = direction(leg_1300), direction(leg_1429)
    if d_1300 is None or d_1429 is None:
        verdict, agrees = "UNDEFINED", None
    elif "FLAT" in (d_1300, d_1429):
        verdict, agrees = "FLAT", None
    elif d_1300 == d_1429:
        verdict, agrees = "EXTENDS", True
    else:
        verdict, agrees = "RETRACES", False

    return {
        "question": "Q1 — does the afternoon extend or retrace the 12:00 move?",
        "anchors": {
            "1200": "close of the 11:59 bar (minute 719)",
            "1300": "close of the 12:59 bar (minute 779)",
            "1429": "close of the 14:29 bar (minute 869) — measurement endpoint, never a rate input",
        },
        "p_1200": p_1200,
        "p_1300": p_1300,
        "p_1429": p_1429,
        "leg_1200_1300_pts": leg_1300,
        "leg_1200_1300_ticks": ticks(leg_1300),
        "leg_1200_1429_pts": leg_1429,
        "leg_1200_1429_ticks": ticks(leg_1429),
        "direction_1200_1300": d_1300,
        "direction_1200_1429": d_1429,
        "sign_agreement": agrees,
        "verdict": verdict,
        "flat_threshold_pts": FLAT_EPS_PTS,
        "measured": leg_1300 is not None and leg_1429 is not None,
    }


# ---------------------------------------------------------------------------
# 15-second overlay
# ---------------------------------------------------------------------------

def run_normalizer(day: date, db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    """Normalized 15-second surge for the open, as a separate evidence stream."""
    connection = duckdb_connection(db_path)
    try:
        rows = connection.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_15sec "
            "WHERE instrument = 'NQ' AND CAST(bucket AS DATE) = ? "
            "AND (EXTRACT(hour FROM bucket) * 60 + EXTRACT(minute FROM bucket)) BETWEEN ? AND ? "
            "ORDER BY bucket",
            [day, 778, 794],
        ).fetchall()
    finally:
        connection.close()

    windows = {
        key: normalize_surge(rows, **{field: config[field] for field in
                                     ("start_utc", "end_utc", "baseline_utc", "min_range_ticks", "name")})
        for key, config in NORMALIZER_WINDOWS.items()
    }
    complete = sum(1 for payload in windows.values() if payload.get("status") == "COMPLETE")
    generated_at = utc_stamp()
    return {
        "contract": CONTRACT,
        "result_type": "normalized_measurement",
        "module": NORMALIZER_MODULE,
        "module_version": "reusable-normalizer/1",
        "generated_at_utc": generated_at,
        "instrument": "NQ",
        "time_basis": "UTC",
        "session_date": day.isoformat(),
        "resolution": "15sec",
        "aggregation_period": "1d",
        "windows": windows,
        "coverage": coverage(
            "COMPLETE" if complete == len(windows) and rows else ("MISSING" if not rows else "PARTIAL"),
            len(windows), complete if rows else 0,
        ),
        "events": [],
        "measurements": {
            key: {field: payload.get(field) for field in
                  ("event_range_ticks", "minutes_to_peak", "drop_pct_of_event",
                   "last_drop_pct_of_event", "recovery_pct_of_drop", "broke_below_baseline")}
            for key, payload in windows.items()
        },
        "features": {key: payload.get("peak_ts") for key, payload in windows.items()},
        "labels": {f"{key}_status": payload.get("status") for key, payload in windows.items()},
        "comparisons": {},
        "warnings": [] if complete == len(windows) and rows else [
            {"code": "INCOMPLETE_NORMALIZATION", "path": "windows",
             "message": "The 15-second overlay did not complete for this session."}
        ],
        "source": {
            "module": NORMALIZER_MODULE + ".py",
            "database": str(db_path),
            "table": "bars_15sec",
            "source_schema": "reusable-normalizer",
        },
        "provenance": provenance(generated_at),
        "legacy": {},
    }


# ---------------------------------------------------------------------------
# one session
# ---------------------------------------------------------------------------

def measure_session(day: str, bars: list[Sequence[Any]],
                    volumes: dict[str, dict[int, float]], population: Sequence[str],
                    population_provenance: dict[str, Any] | None = None) -> dict[str, Any]:
    """Session payload (`findings/`) plus its per-module records."""
    generated_at = utc_stamp()
    records = {
        key: measure_module(key, spec, day, bars, volumes, population, generated_at)
        for key, spec in EVENT_MODULES.items()
    }

    rate_spikes = sum(record["measurements"]["spike_count"] for record in records.values())
    rate_minutes = sum(record["measurements"]["eligible_minutes"] for record in records.values())
    excluded_bars = sum(1 for bar in bars if is_excluded(minute_of(bar[0])))

    phase = phase_record(bars)
    consumption = consumption_record(bars)
    continuation = continuation_q1(bars)

    payload = {
        "schema": SCHEMA,
        "result_type": "session_evidence",
        "section": SECTION,
        "session_date": day,
        "instrument": "NQ",
        "time_basis": "UTC",
        "generated_at_utc": generated_at,
        "window": {
            "minutes_of_day": [X0_MIN, X1_MIN],
            "utc": [hhmm(X0_MIN), hhmm(X1_MIN)],
            "half_open": True,
            "expected_bars": WINDOW_BARS,
            "observed_bars": sum(1 for bar in bars if X0_MIN <= minute_of(bar[0]) < X1_MIN),
        },
        "excluded_minutes": EXCLUDED_MINUTES,
        "excluded_note": EXCLUDED_NOTE,
        "excluded_bars_measured": excluded_bars,
        "baseline": {
            "kind": "cross_day_hour_slot",
            "leave_one_out": True,
            "statistic": "median volume of the same clock minute on the other sessions",
            "spike_ratio_threshold": SPIKE_RATIO,
            "sessions_in_population": len(population),
            "population_note": (
                f"{len(population)} sessions with intraday data; "
                + " / ".join(str(d)[5:] for d in
                             ((population_provenance or {}).get("excluded_rollover")
                              or list(ROLLOVER_SESSIONS)))
                + " are rollover days with no session"),
            "population_provenance": population_provenance or {},
        },
        "modules": {
            key: {
                "window_utc": record["windows"]["utc"],
                "coverage": record["coverage"]["status"],
                "spike_count": record["measurements"]["spike_count"],
                "eligible_minutes": record["measurements"]["eligible_minutes"],
                "range_pts": record["measurements"]["range_pts"],
                "net_pts": record["measurements"]["net_pts"],
                "excluded_from_rates": record["windows"]["excluded_from_rates"],
            }
            for key, record in records.items()
        },
        "rates": {
            "volume_spike_cross_day": {
                "count": rate_spikes,
                "denominator": rate_minutes,
                "threshold_ratio": SPIKE_RATIO,
                "denominator_definition": "eligible 1-min slots in [13:00, 14:30) with the 14:25-14:29 ramp removed",
            }
        },
        "phase": phase,
        "consumption": consumption,
        "continuation_q1": continuation,
        "provenance": provenance(generated_at),
        "warnings": [],
    }
    if payload["window"]["observed_bars"] != WINDOW_BARS:
        payload["warnings"].append({
            "code": "PARTIAL_WINDOW",
            "path": "window.observed_bars",
            "message": f"{payload['window']['observed_bars']}/{WINDOW_BARS} bars in [13:00, 14:30)",
        })
    return {"session_date": day, "generated_at_utc": generated_at,
            "records": records, "payload": payload}


def run_day(day: date, db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    """Measure ONE session in memory (writes nothing). Used by `run_section --date`."""
    data = load_window(db_path)
    if day.isoformat() not in data["bars"]:
        return {"session_date": day.isoformat(), "generated_at_utc": utc_stamp(),
                "records": {}, "payload": {"schema": SCHEMA, "session_date": day.isoformat(),
                                           "error": "SESSION_NOT_IN_POPULATION",
                                           "population": data["days"]},
                "normalized_15s": {}}
    day_iso = day.isoformat()
    session = measure_session(day_iso, data["bars"][day_iso], data["volumes"],
                              data["days"], data["population"])
    session["normalized_15s"] = run_normalizer(day, db_path)
    return session


def run_all_days(db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    data = load_window(db_path)
    sessions = [
        measure_session(day, data["bars"][day], data["volumes"], data["days"], data["population"])
        for day in data["days"]
    ]
    for session in sessions:
        session["normalized_15s"] = run_normalizer(date.fromisoformat(session["session_date"]), db_path)
    return {"sessions": sessions, "candidate_dates": data["days"]}


# ---------------------------------------------------------------------------
# writing
# ---------------------------------------------------------------------------

def write_day(result: dict[str, Any], repository: Path) -> list[Path]:
    """Write one session: `findings/` payload, per-module JSON, 15s overlay."""
    written: list[Path] = []
    day = result["session_date"]
    findings = ROOT / "findings"
    written.append(write_json(findings / f"{day}_event_data.json", result["payload"], validate=True))
    for module_key, record in result["records"].items():
        written.append(write_json(repository / "normalized" / module_key / f"{day}.json", record))
    normalized_15s = result.get("normalized_15s")
    if normalized_15s:
        written.append(write_json(repository / "normalized_15s" / f"{day}.json", normalized_15s))
    return written


def write_manifest(repository: Path, sessions: Sequence[str], generated_at: str) -> Path:
    """EXACTLY four keys, fixed order: schema, sessions, generated_at_utc, modules."""
    manifest = {
        "schema": MANIFEST_SCHEMA,
        "sessions": list(sessions),
        "generated_at_utc": generated_at,
        "modules": list(EVENT_MODULES),
    }
    return write_json(repository / "manifest.json", manifest, validate=True)


def write_all_days(result: dict[str, Any], repository: Path) -> list[Path]:
    written: list[Path] = []
    for session in result["sessions"]:
        written.extend(write_day(session, repository))
    stamp = result["sessions"][-1]["generated_at_utc"] if result["sessions"] else utc_stamp()
    written.append(write_manifest(repository, result["candidate_dates"], stamp))
    return written


def available_days(db_path: Path = DEFAULT_DB) -> list[str]:
    """Usable sessions only (rollover days are not missing, they are not sessions)."""
    connection = duckdb_connection(db_path)
    try:
        days, _provenance = usable_sessions(connection, "bars_1min")
        return days
    finally:
        connection.close()


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--date", type=date.fromisoformat)
    group.add_argument("--all-dates", action="store_true")
    parser.add_argument("--repository", type=Path, default=ROOT / "event_data")
    parser.add_argument("--database", type=Path, default=DEFAULT_DB)
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.all_dates:
        written = write_all_days(run_all_days(args.database), args.repository)
    else:
        written = write_day(run_day(args.date, args.database), args.repository)
    print(json.dumps({"written": [str(path) for path in written]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
