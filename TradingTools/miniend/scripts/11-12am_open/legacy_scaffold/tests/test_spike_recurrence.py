"""Tests for cross-day volume-spike recurrence.

The question under test is not "did a spike occur" but "does the same clock
window expand on independent days", so most fixtures deliberately place spikes
on different days and minutes within the tolerance.
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from shared.spike_recurrence import (  # noqa: E402
    SpikeConfig,
    _cluster_minutes,
    build,
    find_recurring_windows,
    mark_spike_bars,
    session_spikes,
)

BASE = datetime(2026, 1, 5, 11, 0)
QUIET = 1000


def bar(minute, volume):
    return (BASE + timedelta(minutes=minute), 100.0, 101.0, 99.0, 100.0, volume)


def session(peak_minutes, peak_volume=5000, quiet=QUIET, length=60):
    """Flat volume with quiet bumps at the given minutes."""
    rows = [bar(i, quiet) for i in range(length)]
    for minute in peak_minutes:
        rows[minute] = bar(minute, peak_volume)
    return rows


# ------------------------------------------------------------------ marking
def test_only_loud_bars_are_marked():
    bars = session([35])
    marked = mark_spike_bars(bars, SpikeConfig(baseline_minutes=30, spike_ratio=1.3))
    assert marked == [35]


def test_quiet_session_marks_nothing():
    assert mark_spike_bars(session([]), SpikeConfig()) == []


def test_first_bar_is_never_marked():
    """Index 0 has no trailing baseline, so it must be skipped."""
    rows = [bar(0, 99999)] + [bar(i, QUIET) for i in range(1, 10)]
    assert 0 not in mark_spike_bars(rows, SpikeConfig())


def test_empty_input_is_safe():
    assert mark_spike_bars([], SpikeConfig()) == []
    assert session_spikes([], SpikeConfig()) == []
    assert find_recurring_windows({}, SpikeConfig()) == []


# ------------------------------------------------------------ within session
def test_contiguous_spikes_collapse_to_one():
    """A sustained expansion is one event, not one per bar."""
    rows = session([20, 21, 22, 23], peak_volume=5000)
    spikes = session_spikes(rows, SpikeConfig())
    assert len(spikes) == 1
    assert spikes[0]["duration_bars"] == 4


def test_separated_spikes_are_separate_events():
    rows = session([10, 45], peak_volume=5000)
    assert len(session_spikes(rows, SpikeConfig())) == 2


# --------------------------------------------------------------- clustering
def test_complete_linkage_bounds_cluster_width():
    """Regression: single-linkage chained 11:01, 11:09, 11:17 into one 'window'
    spanning the entire hour, which is meaningless."""
    minutes = [661, 669, 677, 685]
    clusters = _cluster_minutes(minutes, tolerance=10)
    for cluster in clusters:
        assert max(cluster) - min(cluster) <= 10


def test_tolerance_merges_nearby_minutes():
    assert _cluster_minutes([660, 665, 670], tolerance=10) == [[660, 665, 670]]


def test_tolerance_separates_distant_minutes():
    assert _cluster_minutes([660, 700], tolerance=10) == [[660], [700]]


# ---------------------------------------------------------------- recurrence
def test_only_recurring_windows_survive_the_min_session_gate():
    """A spike on three separate days is kept; one-off spikes are dropped.

    The 5th date spikes at 11:12, which is outside the +/-10 minute window
    around 11:30, so it must not join the recurring cluster.
    """
    per_session = {
        "2026-01-05": session_spikes(session([30]), SpikeConfig()),
        "2026-01-06": session_spikes(session([32]), SpikeConfig()),
        "2026-01-07": session_spikes(session([28]), SpikeConfig()),
        "2026-01-08": session_spikes(session([30], peak_volume=9000), SpikeConfig()),
        "2026-01-09": session_spikes(session([12]), SpikeConfig()),
    }
    windows = find_recurring_windows(per_session, SpikeConfig(min_sessions=3))
    assert len(windows) == 1
    assert windows[0]["session_count"] == 4   # 4 dates all spiked near 11:30
    assert windows[0]["candidate_sessions"] == 5
    assert windows[0]["rate_pct"] == 80.0
    assert "2026-01-09" not in windows[0]["dates"]


def test_a_lone_off_window_spike_is_not_recurring():
    per_session = {
        "2026-01-05": session_spikes(session([30]), SpikeConfig()),
        "2026-01-06": session_spikes(session([31]), SpikeConfig()),
        "2026-01-07": session_spikes(session([29]), SpikeConfig()),
        "2026-01-08": session_spikes(session([30], peak_volume=9000), SpikeConfig()),
    }
    windows = find_recurring_windows(per_session, SpikeConfig(min_sessions=3))
    assert len(windows) == 1
    assert windows[0]["session_count"] == 4


def test_min_sessions_gate_is_inclusive():
    """Exactly min_sessions distinct days must pass."""
    per_session = {
        f"2026-01-{d:02d}": session_spikes(session([30]), SpikeConfig())
        for d in (5, 6, 7)
    }
    assert find_recurring_windows(per_session, SpikeConfig(min_sessions=3))
    assert not find_recurring_windows(per_session, SpikeConfig(min_sessions=4))


def test_one_session_counting_twice_does_not_satisfy_the_gate():
    """Two spikes on the SAME day are one session, not two."""
    per_session = {
        "2026-01-05": session_spikes(session([20, 40], peak_volume=5000), SpikeConfig()),
        "2026-01-06": session_spikes(session([20], peak_volume=5000), SpikeConfig()),
    }
    assert find_recurring_windows(per_session, SpikeConfig(min_sessions=3)) == []


def test_window_width_is_reported():
    per_session = {
        f"2026-01-{d:02d}": session_spikes(session([30 + (d % 3)]), SpikeConfig())
        for d in (5, 6, 7)
    }
    window = find_recurring_windows(per_session, SpikeConfig(min_sessions=3))[0]
    assert window["window_width_minutes"] <= 10
    assert "center_utc" in window


# --------------------------------------------------------------------- build
def test_build_reports_honest_denominators():
    bars = {f"2026-01-{d:02d}": session([30]) for d in (5, 6, 7, 8)}
    report = build(bars, SpikeConfig(min_sessions=3))
    assert report["sessions_candidate"] == 4
    assert report["sessions_with_data"] == 4
    assert report["spikes_total"] == 4
    assert report["recurring_windows"] == 1
    assert report["spikes_in_recurring_windows"] == 4
    assert report["spikes_dropped_as_non_recurring"] == 0
    assert report["config"]["tolerance_minutes"] == 10
    assert report["config"]["min_sessions"] == 3


def test_isolated_spikes_are_reported_as_dropped():
    """Non-recurring spikes stay visible in the accounting."""
    bars = {
        "2026-01-05": session([30]), "2026-01-06": session([30]),
        "2026-01-07": session([30]), "2026-01-08": session([5]),
    }
    report = build(bars, SpikeConfig(min_sessions=3))
    assert report["spikes_dropped_as_non_recurring"] == 1


def test_results_are_sorted_by_recurrence():
    bars = {f"2026-01-{d:02d}": session([30, 5, 50]) for d in (5, 6, 7, 8, 9)}
    report = build(bars, SpikeConfig(min_sessions=3))
    counts = [w["session_count"] for w in report["windows"]]
    assert counts == sorted(counts, reverse=True)
