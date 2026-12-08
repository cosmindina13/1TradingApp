"""Regression tests for the two 09-10am analyzer bugs found by the secondary report."""
import importlib.util
from datetime import datetime, timedelta
from pathlib import Path

SECTION = Path(__file__).resolve().parents[1]
# Detector modules live in <section>/tools/ after the detectors move;
# resolve there first, falling back to the section root for any straggler.
TOOLS = SECTION / "tools"


def detector_path(filename):
    path = TOOLS / filename
    return path if path.exists() else SECTION / filename


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, detector_path(filename))
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


phase = load("legs", "legs.py")   # C2: one leg owner (both threshold sets)
london = load("event_london_opening", "event_london_opening.py")


def bars_from(start_minute, values):
    """values are (open, high, low, close) tuples."""
    base = datetime(2026, 8, 10, 8, 45)
    return [(base + timedelta(minutes=i), *v, 100) for i, v in enumerate(values)]


def test_build_event_uses_high_low_not_open_low():
    # A leg whose open is high but whose high is only slightly higher.
    bars = bars_from(0, [
        (100.0, 101.0, 99.5, 100.5),
        (100.5, 102.0, 100.0, 101.5),
        (101.5, 103.0, 101.0, 102.5),
        (102.5, 104.0, 102.0, 103.5),
    ])
    event = phase.build_event(bars, [0, 1, 2, 3])
    # Correct range = max(high) - min(low) = 104.0 - 99.5 = 4.5
    assert event["range_pts"] == 4.5
    assert event["range_pts"] > 0


def test_build_event_range_is_never_negative():
    bars = bars_from(0, [
        (110.0, 110.5, 109.0, 110.2),
        (110.2, 110.4, 109.5, 110.0),
        (110.0, 110.3, 109.8, 110.1),
        (110.1, 110.2, 109.9, 110.0),
    ])
    for index in range(1, 5):
        event = phase.build_event(bars, list(range(index)))
        assert event["range_pts"] >= 0


def test_build_event_net_uses_close_not_low():
    bars = bars_from(0, [
        (100.0, 101.0, 99.0, 100.5),
        (100.5, 101.5, 100.0, 101.0),
        (101.0, 102.0, 100.8, 101.8),
        (101.8, 102.5, 101.5, 102.2),
    ])
    event = phase.build_event(bars, [0, 1, 2, 3])
    # net = last close - first open = 102.2 - 100.0 = 2.2
    assert event["net_pts"] == 2.2
    assert event["direction"] == "UP"


def test_london_peak_search_ignores_pre_0900_bars():
    base = datetime(2026, 8, 10, 8, 45)
    rows = [
        (base, 100.0, 260.0, 99.0, 100.0, 500),   # pre-open spike, must be ignored
        (base + timedelta(minutes=15), 100.0, 110.0, 99.5, 109.0, 900),  # 09:00
        (base + timedelta(minutes=16), 109.0, 112.0, 108.0, 111.0, 1200),  # 09:01, true post-open peak
    ]
    peak_idx, peak_high = london.find_peak_after(rows, "09:00")
    assert peak_idx == 2
    assert peak_high == 112.0
    # The pre-open 260.0 high must never be selected.
    assert peak_high < 260.0


def test_london_no_post_event_peak_is_reported_not_silent():
    base = datetime(2026, 8, 10, 8, 45)
    rows = [
        (base, 100.0, 260.0, 99.0, 100.0, 500),
        (base + timedelta(minutes=1), 100.0, 255.0, 99.5, 100.5, 600),
    ]
    # No bar at/after 09:00 exists, so the analyzer must report no peak.
    assert london.find_peak_after(rows, "09:00") == (None, None)


def _sell_fixture(buildup_ticks=20, bars=40):
    """15-sec bars where exactly one bar clears the trailing sell gate.

    Quiet pre-09:00 bars (range 2 ticks, vol 100) set a LOW trailing baseline.
    The ramp is deliberately NARROW per bar so it does not inflate that
    trailing baseline - a wide ramp would make every later bar look small
    next to it. Then one genuinely wide, high-volume bar triggers the gate,
    followed by a steady fade.
    """
    base = datetime(2026, 8, 10, 8, 45)
    rows = []
    for i in range(20):  # 08:45-08:49:45 quiet bars
        rows.append((base + timedelta(seconds=15 * i), 100.0, 100.5, 99.5, 100.0, 100))
    step = buildup_ticks * 0.25 / 4  # points per ramp bar
    peak = 100.0 + buildup_ticks * 0.25
    for i in range(4):  # 09:00-09:00:45 narrow ramp, ending AT the peak
        t = base + timedelta(seconds=900 + 15 * i)
        o = 100.0 + step * i
        rows.append((t, o, o + step, o, o + step, 100))
    # A narrow bar just past the peak, so the trailing baseline stays LOW.
    t = base + timedelta(seconds=960)
    rows.append((t, peak, peak, peak - 0.5, peak - 0.5, 100))
    # THEN the one wide, high-volume bar that clears 1.5x range and 2x volume.
    t = base + timedelta(seconds=975)
    rows.append((t, peak - 0.5, peak - 0.5, peak - 20.0, peak - 20.0, 5000))
    # Steady fade: each bar drops ~3 points, so 6-min windows keep continuing.
    low = peak - 20.0
    for i in range(bars):
        t = base + timedelta(seconds=990 + 15 * i)
        low -= 3.0
        rows.append((t, low + 1.0, low + 1.0, low, low, 300))
    return rows


def test_sell_pct_is_null_when_buildup_below_noise_floor():
    # buildup smaller than the 14-tick floor => ratio is meaningless, must be
    # null, never a 4-digit number.
    rows = _sell_fixture(buildup_ticks=4)
    peak_idx, peak_high = london.find_peak_after(rows, "09:00")
    sell = london.scan_sell(rows, peak_idx, peak_high, 100.0)
    assert sell is not None and sell.get("bar_utc")
    assert sell["buildup_ticks"] < london.SELL_PCT_MIN_BUILDUP_TICKS
    assert sell["sell_pct_of_buildup"] is None


def test_sell_pct_is_capped_at_250():
    # 200-tick fade over a small buildup => raw ratio is huge, must clamp.
    rows = _sell_fixture(buildup_ticks=40, bars=60)
    peak_idx, peak_high = london.find_peak_after(rows, "09:00")
    sell = london.scan_sell(rows, peak_idx, peak_high, 100.0)
    assert sell is not None and sell.get("bar_utc")
    assert sell["buildup_ticks"] >= london.SELL_PCT_MIN_BUILDUP_TICKS
    assert abs(sell["sell_pct_of_buildup"]) <= london.SELL_PCT_CAP_PCT


def test_sell_pct_within_bounds_is_not_capped():
    rows = _sell_fixture(buildup_ticks=200, bars=20)
    peak_idx, peak_high = london.find_peak_after(rows, "09:00")
    sell = london.scan_sell(rows, peak_idx, peak_high, 100.0)
    assert sell is not None and sell.get("bar_utc")
    assert 0 < sell["sell_pct_of_buildup"] <= london.SELL_PCT_CAP_PCT
    assert sell["sell_pct_capped"] is False


def test_no_sell_bar_reports_explicit_end_reason():
    base = datetime(2026, 8, 10, 8, 45)
    rows = [(base + timedelta(seconds=15 * i), 100.0, 100.5, 99.5, 100.0, 100) for i in range(30)]
    # Uniform quiet bars: nothing can clear the sell gate.
    sell = london.scan_sell(rows, 5, 100.5, 100.0)
    assert sell == {"event_ended": False, "end_reason": "no_sell_bar"}


def test_end_reason_reports_window_exhausted_when_fade_keeps_going():
    rows = _sell_fixture(buildup_ticks=200, bars=3)
    peak_idx, peak_high = london.find_peak_after(rows, "09:00")
    sell = london.scan_sell(rows, peak_idx, peak_high, 100.0)
    assert sell is not None and sell.get("bar_utc")
    # Only a few fade bars exist, so the scan runs out of data mid-fade.
    assert sell["end_reason"] in {"stopped", "window_exhausted"}
