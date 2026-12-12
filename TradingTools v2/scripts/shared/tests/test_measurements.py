"""Tests for `shared/measurements.py`, pinning the surge primitive relocated here.

`normalize_surge` (with its private `_hhmm`/`_clock` helpers) moved verbatim out of
the retired normalizer module on 2026-11-17. The SAME synthetic window is asserted in
`09-10am_open/tests/test_all_available_days.py`, so drift between the two is a defect
in the move, not a refactor.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.measurements import normalize_surge  # noqa: E402


def test_the_relocated_primitive_keeps_its_pinned_contract():
    rows = []
    base = datetime(2026, 8, 10, 10, 20)
    prices = [100, 101, 102, 103, 105, 103, 101, 100, 100, 99]
    for index, price in enumerate(prices):
        rows.append((base + timedelta(minutes=index), price - 1, price + 1, price - 2, price, 100))
    result = normalize_surge(rows, start_utc="10:20", end_utc="10:30", min_range_ticks=1.0)
    assert result["status"] == "COMPLETE"
    assert result["baseline"] == 100.0
    assert result["event_range_ticks"] > 0

    assert normalize_surge([], start_utc="10:20", end_utc="11:00")["status"] == "MISSING_DATA"

    flat = [
        (datetime(2026, 8, 10, 10, 20), 100, 100, 100, 100, 10),
        (datetime(2026, 8, 10, 10, 21), 100, 100, 100, 100, 10),
    ]
    assert normalize_surge(flat, start_utc="10:20", end_utc="10:30")["status"] == "NO_SURGE"


# --------------------------------------------------------------- summary_stats
from shared.measurements import (  # noqa: E402
    LEG_SIZE_BANDS, MED_MIN, LARGE_MIN,
    classify_leg_size, dominant_size, format_ratio, format_stats,
    leg_size_counts, summary_stats,
)


def test_summary_stats_is_the_one_shape():
    d = summary_stats([1, 2, 3, 4])
    assert tuple(d) == ("count", "mean", "median", "min", "max")
    assert d == {"count": 4, "mean": 2.5, "median": 2.5, "min": 1.0, "max": 4.0}


def test_summary_stats_drops_none_instead_of_zeroing():
    """The whole point: a suppressed measurement must not become a 0."""
    with_none = summary_stats([10, None, 20])
    assert with_none["count"] == 2, "None was counted as a value"
    assert with_none["mean"] == 15.0, "None was averaged in as zero"


def test_summary_stats_empty_has_every_key():
    d = summary_stats([])
    assert d["count"] == 0
    assert all(d[k] is None for k in ("mean", "median", "min", "max"))


def test_format_stats_matches_the_legacy_string():
    assert format_stats([1, 2, 3, 4]) == "mean 2.5 / median 2.5 / min 1.0 / max 4.0"
    assert format_stats([]) == "n/a"


def test_format_ratio_never_prints_zero_percent_for_zero_denominator():
    assert format_ratio(0, 0) == "n/a"
    assert format_ratio(0, 17) == "0.0%"
    assert format_ratio(7, 17) == "41.2%"


# ------------------------------------------------------------------ leg sizing
def test_classify_leg_size_bands_are_disjoint_and_cover_everything():
    assert [classify_leg_size(v) for v in (0, MED_MIN - 0.1, MED_MIN,
                                           LARGE_MIN - 0.1, LARGE_MIN, 500)] == \
        ["small", "small", "medium", "medium", "large", "large"]


def test_classify_leg_size_accepts_a_leg_dict():
    assert classify_leg_size({"net_pts": 25}) == "medium"
    assert classify_leg_size({"pts": 60}) == "large", "legacy pts alias not read"
    assert classify_leg_size({"net_pts": None}) == "small"


def test_leg_size_counts_always_returns_all_three_bands():
    c = leg_size_counts([{"net_pts": 5}, {"net_pts": 25}, {"net_pts": 60}])
    assert c == {"small": 1, "medium": 1, "large": 1}
    assert leg_size_counts([]) == {"small": 0, "medium": 0, "large": 0}


def test_dominant_size_keeps_the_07_09am_read():
    assert dominant_size(6, 0) == "volatile"
    assert dominant_size(1, 3) == "large moves"
    assert dominant_size(3, 1) == "mixed"
    assert dominant_size(1, 0) == "calm"


def test_leg_size_bands_match_the_07_09am_literals():
    """07-09am rendered `medium >=20pt` / `large >40pt`; do not move them."""
    assert (MED_MIN, LARGE_MIN) == (20.0, 40.0)
    assert [b[0] for b in LEG_SIZE_BANDS] == ["small", "medium", "large"]
