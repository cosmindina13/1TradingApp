"""RETIRED 2026-11-18 - archived copy of the former ``shared/volume.py``.

Retrieved 2026-11-18. ``DEFAULT_WINDOWS_30M`` and ``DEFAULT_REGIMES`` moved to
``shared/market_features.py`` (the only live symbols this module owned).

``session_regime_metrics``, ``build_prior_session_baselines`` and
``score_session_against_prior_baseline`` had ZERO production callers and were
already superseded by the raw SQL in ``tools/build_market_feature_baselines.py``
(AVG/MEDIAN/MIN/MAX/STDDEV_POP over volume_average, WHERE
coverage_status='COMPLETE').

That SQL baseline path is KEPT and is the live baseline path; it aggregates
strictly over prior/other sessions and never lets a session enter its own
baseline (causal clamp).
"""
from __future__ import annotations
"""Regime-based volume measurements.

DuckDB remains the source of raw volume. This module only groups already-loaded
bars into declared UTC market regimes and builds descriptive baselines.

Default regimes are operational hypotheses, not exchange guarantees. A caller
may provide a different regime map. Historical scoring uses prior sessions
only so the current session cannot leak into its own baseline.
"""

from collections import defaultdict
from datetime import date, datetime
from typing import Any, Iterable, Mapping, Sequence

# UTC half-open windows. These are research defaults, not fixed market facts.
DEFAULT_REGIMES: tuple[dict[str, Any], ...] = (
    {"name": "pre_european", "start": "06:00", "end": "07:00"},
    {"name": "europe_open", "start": "07:00", "end": "08:00"},
    {"name": "london_open", "start": "08:00", "end": "09:00"},
    {"name": "europe_active", "start": "09:00", "end": "10:00"},
    {"name": "late_europe", "start": "10:00", "end": "11:00"},
    {"name": "digestion", "start": "11:00", "end": "12:00"},
    {"name": "pre_us_transition", "start": "12:00", "end": "13:00"},
    {"name": "pre_us_final", "start": "13:00", "end": "13:30"},
)

# The 30-minute layer is the primary global feature scope. One-hour regimes
# remain parent context and may be derived from these rows.
DEFAULT_WINDOWS_30M: tuple[dict[str, str], ...] = (
    {"name": "06:00_06:30", "start": "06:00", "end": "06:30", "parent_regime": "pre_european"},
    {"name": "06:30_07:00", "start": "06:30", "end": "07:00", "parent_regime": "pre_european"},
    {"name": "07:00_07:30", "start": "07:00", "end": "07:30", "parent_regime": "europe_open"},
    {"name": "07:30_08:00", "start": "07:30", "end": "08:00", "parent_regime": "europe_open"},
    {"name": "08:00_08:30", "start": "08:00", "end": "08:30", "parent_regime": "london_open"},
    {"name": "08:30_09:00", "start": "08:30", "end": "09:00", "parent_regime": "london_open"},
    {"name": "09:00_09:30", "start": "09:00", "end": "09:30", "parent_regime": "europe_active"},
    {"name": "09:30_10:00", "start": "09:30", "end": "10:00", "parent_regime": "europe_active"},
    {"name": "10:00_10:30", "start": "10:00", "end": "10:30", "parent_regime": "late_europe"},
    {"name": "10:30_11:00", "start": "10:30", "end": "11:00", "parent_regime": "late_europe"},
    {"name": "11:00_11:30", "start": "11:00", "end": "11:30", "parent_regime": "digestion"},
    {"name": "11:30_12:00", "start": "11:30", "end": "12:00", "parent_regime": "digestion"},
    {"name": "12:00_12:30", "start": "12:00", "end": "12:30", "parent_regime": "pre_us_transition"},
    {"name": "12:30_13:00", "start": "12:30", "end": "13:00", "parent_regime": "pre_us_transition"},
    {"name": "13:00_13:30", "start": "13:00", "end": "13:30", "parent_regime": "pre_us_final"},
)


def _minutes(value: str) -> int:
    hour, minute = (int(part) for part in value.split(":"))
    return hour * 60 + minute


def _in_window(timestamp: datetime, start: str, end: str) -> bool:
    current = timestamp.hour * 60 + timestamp.minute
    first, last = _minutes(start), _minutes(end)
    if last > first:
        return first <= current < last
    return current >= first or current < last


def _expected_minutes(regime: Mapping[str, Any]) -> int:
    first, last = _minutes(regime["start"]), _minutes(regime["end"])
    return last - first if last > first else 24 * 60 - first + last


def session_regime_metrics(
    session_date: date,
    rows: Iterable[tuple[Any, ...]],
    regimes: Sequence[Mapping[str, Any]] = DEFAULT_REGIMES,
) -> dict[str, Any]:
    """Return neutral volume measurements for one session and regime map."""
    rows = list(rows)
    result: dict[str, Any] = {
        "session_date": session_date.isoformat(),
        "regime_version": "utc_regime_defaults/1",
        "regimes": {},
    }
    for regime in regimes:
        selected = [row for row in rows if _in_window(row[0], regime["start"], regime["end"])]
        volumes = [float(row[5]) for row in selected]
        expected = _expected_minutes(regime)
        observed = len(selected)
        result["regimes"][regime["name"]] = {
            "start_utc": regime["start"],
            "end_utc": regime["end"],
            "expected_bars": expected,
            "observed_bars": observed,
            "missing_bars": max(0, expected - observed),
            "duplicate_bars": observed - len({row[0] for row in selected}),
            "coverage_status": (
                "COMPLETE" if observed == expected and len({row[0] for row in selected}) == expected
                else "MISSING" if not observed else "PARTIAL"
            ),
            "volume_total": sum(volumes) if volumes else None,
            "volume_average": (sum(volumes) / observed) if observed else None,
        }
    return result


def build_prior_session_baselines(
    sessions: Iterable[Mapping[str, Any]],
    *,
    minimum_sessions: int = 1,
) -> dict[str, Any]:
    """Build a baseline registry from complete historical regime sessions.

    This function intentionally returns counts, means, and medians only. It
    does not create event labels or threshold-based filters.
    """
    grouped: dict[str, list[float]] = defaultdict(list)
    for session in sessions:
        for name, values in session.get("regimes", {}).items():
            average = values.get("volume_average")
            if values.get("coverage_status") == "COMPLETE" and average is not None:
                grouped[name].append(float(average))
    output = {}
    for name, values in grouped.items():
        if len(values) < minimum_sessions:
            continue
        ordered = sorted(values)
        middle = len(ordered) // 2
        median = ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
        output[name] = {
            "count": len(values),
            "mean": sum(values) / len(values),
            "median": median,
            "minimum": ordered[0],
            "maximum": ordered[-1],
        }
    return output


def score_session_against_prior_baseline(
    session: Mapping[str, Any],
    prior_baselines: Mapping[str, Any],
) -> dict[str, Any]:
    """Compare a session's regime averages with baselines from prior sessions."""
    output: dict[str, Any] = {
        "session_date": session.get("session_date"),
        "baseline_status": "AVAILABLE" if prior_baselines else "UNAVAILABLE",
        "regimes": {},
    }
    for name, values in session.get("regimes", {}).items():
        baseline = prior_baselines.get(name)
        average = values.get("volume_average")
        ratio = None
        percentile = None
        if baseline and average is not None:
            ratio = average / baseline["mean"] if baseline["mean"] else None
            percentile = average / baseline["median"] if baseline["median"] else None
        output["regimes"][name] = {
            "volume_average": average,
            "baseline_mean": baseline.get("mean") if baseline else None,
            "baseline_median": baseline.get("median") if baseline else None,
            "baseline_count": baseline.get("count") if baseline else 0,
            "mean_ratio": ratio,
            "median_ratio": percentile,
        }
    return output
