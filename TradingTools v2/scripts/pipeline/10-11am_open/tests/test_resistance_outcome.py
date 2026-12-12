from __future__ import annotations

import importlib.util
import json
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

import duckdb


SCRIPT = Path(__file__).resolve().parents[1] / "pipelines" / "resistance_outcome.py"
SPEC = importlib.util.spec_from_file_location("resistance_outcome", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
outcome = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = outcome
SPEC.loader.exec_module(outcome)


def bar(minute: int, close: float, *, volume: int = 1000) -> tuple[datetime, float, float, float, float, int]:
    stamp = datetime.combine(date(2026, 8, 10), time(9, 50)) + timedelta(minutes=minute)
    return (stamp, close - 0.1, close + 0.2, close - 0.2, close, volume)


def rows_for_day() -> list[tuple[datetime, float, float, float, float, int]]:
    # A monotonic post-contest climb makes the direction-aligned sign easy to verify.
    return [bar(minute, 100.0 + minute * 0.1) for minute in range(0, 85)]


def sample_outcome(cohort: str, signed: float, absolute: float, aligned: float) -> dict:
    return {
        "date": "2026-08-10",
        "cohort": cohort,
        "prior_direction": "DOWN",
        "contest_proxy": cohort == "RESISTED",
        "anchor_timestamp_utc": "2026-08-10T10:54:00",
        "horizons": {
            "5": {"coverage": True, "signed_net_points": signed, "absolute_travel_points": absolute, "prior_direction_aligned_points": aligned},
            "10": {"coverage": True, "signed_net_points": signed * 2, "absolute_travel_points": absolute * 2, "prior_direction_aligned_points": aligned * 2},
            "15": {"coverage": True, "signed_net_points": signed * 3, "absolute_travel_points": absolute * 3, "prior_direction_aligned_points": aligned * 3},
        },
    }


def test_measure_outcomes_uses_1054_close_and_complete_horizons() -> None:
    measured = outcome.measure_outcomes(rows_for_day(), "DOWN", False)

    assert measured["anchor_timestamp_utc"].endswith("10:54:00")
    assert measured["anchor_close"] == 106.4
    for horizon in ("5", "10", "15"):
        assert measured["horizons"][horizon]["coverage"] is True
    assert measured["horizons"]["5"]["signed_net_points"] == 0.5
    assert measured["horizons"]["5"]["absolute_travel_points"] == 0.5
    assert measured["horizons"]["5"]["prior_direction_aligned_points"] == -0.5


def test_summarize_cohorts_reports_counts_medians_ranges_and_denominators() -> None:
    outcomes = [
        sample_outcome("RESISTED", 1.0, 1.0, -1.0),
        sample_outcome("RESISTED", 3.0, 3.0, -3.0),
        sample_outcome("UNRESISTED", 2.0, 2.0, -2.0),
    ]
    summary = outcome.summarize_cohorts(outcomes)

    assert summary["cohort_sizes"] == {"RESISTED": 2, "UNRESISTED": 1}
    five = summary["horizon_summaries"]["5"]
    assert five["RESISTED"]["count"] == 2
    assert five["RESISTED"]["denominator"] == 2
    assert five["RESISTED"]["median_signed_net_points"] == 2.0
    assert five["RESISTED"]["absolute_travel_range"] == [1.0, 3.0]
    assert five["UNRESISTED"]["median_absolute_travel_points"] == 2.0
    assert summary["future_likelihood_eligible"] is False


def test_summarize_cohorts_keeps_missing_horizons_in_the_denominator() -> None:
    missing = sample_outcome("UNRESISTED", 1.0, 1.0, -1.0)
    missing["horizons"]["10"]["coverage"] = False
    summary = outcome.summarize_cohorts([sample_outcome("UNRESISTED", 2.0, 2.0, -2.0), missing])

    ten = summary["horizon_summaries"]["10"]["UNRESISTED"]
    assert ten["count"] == 1
    assert ten["denominator"] == 2
    assert ten["missing_count"] == 1


def test_markdown_report_is_descriptive_and_compact() -> None:
    report = outcome.markdown_report({
        "source": "late_hour_movement_all.json",
        "anchor": "10:54 close; endpoints at 11:00, 11:05, and 11:10 UTC",
        "cohort_sizes": {"RESISTED": 1, "UNRESISTED": 13},
        "horizon_summaries": {
            "5": {
                "RESISTED": {"count": 1, "denominator": 1, "median_signed_net_points": -3.5, "median_absolute_travel_points": 3.5, "median_prior_direction_aligned_points": -3.5, "absolute_travel_range": [3.5, 3.5]},
                "UNRESISTED": {"count": 13, "denominator": 13, "median_signed_net_points": 1.0, "median_absolute_travel_points": 4.0, "median_prior_direction_aligned_points": -1.0, "absolute_travel_range": [0.0, 20.0]},
            },
            "10": {
                "RESISTED": {"count": 1, "denominator": 1, "median_signed_net_points": -1.75, "median_absolute_travel_points": 1.75, "median_prior_direction_aligned_points": 1.75, "absolute_travel_range": [1.75, 1.75]},
                "UNRESISTED": {"count": 13, "denominator": 13, "median_signed_net_points": 1.0, "median_absolute_travel_points": 4.0, "median_prior_direction_aligned_points": -1.0, "absolute_travel_range": [0.0, 20.0]},
            },
            "15": {
                "RESISTED": {"count": 1, "denominator": 1, "median_signed_net_points": -3.5, "median_absolute_travel_points": 3.5, "median_prior_direction_aligned_points": -3.5, "absolute_travel_range": [3.5, 3.5]},
                "UNRESISTED": {"count": 13, "denominator": 13, "median_signed_net_points": 1.0, "median_absolute_travel_points": 4.0, "median_prior_direction_aligned_points": -1.0, "absolute_travel_range": [0.0, 20.0]},
            },
        },
        "future_likelihood_eligible": False,
    })

    assert "RESISTED" in report
    assert "UNRESISTED" in report
    assert "descriptive" in report.lower()
    assert "future likelihood" not in report.lower()
