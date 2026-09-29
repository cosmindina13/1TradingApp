from datetime import date, datetime, timedelta
import importlib.util
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "shared" / "volume.py"
SPEC = importlib.util.spec_from_file_location("shared_volume", MODULE_PATH)
assert SPEC and SPEC.loader
shared_volume = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(shared_volume)

DEFAULT_REGIMES = shared_volume.DEFAULT_REGIMES
build_prior_session_baselines = shared_volume.build_prior_session_baselines
score_session_against_prior_baseline = shared_volume.score_session_against_prior_baseline
session_regime_metrics = shared_volume.session_regime_metrics

# Keep the public names below documented for readers of the test contract.
_UNUSED_IMPORT_GUARD = (DEFAULT_REGIMES,)


def rows_for(day, start_minute, count, volume=100):
    result = []
    for index in range(count):
        stamp = datetime.combine(day, datetime.min.time()) + timedelta(minutes=start_minute + index)
        result.append((stamp, 100.0, 101.0, 99.0, 100.5, volume))
    return result


def test_regime_uses_half_open_hour_windows():
    day = date(2026, 8, 4)
    metrics = session_regime_metrics(day, rows_for(day, 420, 120))
    assert metrics["regimes"]["europe_open"]["observed_bars"] == 60
    assert metrics["regimes"]["london_open"]["observed_bars"] == 60
    assert metrics["regimes"]["europe_open"]["coverage_status"] == "COMPLETE"


def test_regime_coverage_reports_missing_bars():
    day = date(2026, 8, 4)
    metrics = session_regime_metrics(day, rows_for(day, 660, 59))
    assert metrics["regimes"]["digestion"]["coverage_status"] == "PARTIAL"
    assert metrics["regimes"]["digestion"]["missing_bars"] == 1


def test_prior_baseline_is_separate_from_scoring():
    prior = []
    for day, volume in ((date(2026, 8, 3), 100), (date(2026, 8, 4), 200)):
        prior.append(session_regime_metrics(day, rows_for(day, 660, 60, volume)))
    baseline = build_prior_session_baselines(prior[:1])
    scored = score_session_against_prior_baseline(prior[1], baseline)
    assert scored["regimes"]["digestion"]["mean_ratio"] == 2.0
    assert scored["regimes"]["digestion"]["baseline_count"] == 1


def test_default_thirty_minute_windows_are_primary():
    assert shared_volume.DEFAULT_WINDOWS_30M[0] == {"name": "06:00_06:30", "start": "06:00", "end": "06:30", "parent_regime": "pre_european"}
    assert len(shared_volume.DEFAULT_WINDOWS_30M) == 15
    assert shared_volume.DEFAULT_WINDOWS_30M[-1]["end"] == "13:30"
    assert shared_volume.DEFAULT_WINDOWS_30M[-1]["parent_regime"] == "pre_us_final"


def test_default_windows_are_non_overlapping_half_open_ranges():
    for current, following in zip(shared_volume.DEFAULT_WINDOWS_30M, shared_volume.DEFAULT_WINDOWS_30M[1:]):
        assert current["end"] == following["start"]
        assert (int(current["end"][:2]) * 60 + int(current["end"][3:])) - (int(current["start"][:2]) * 60 + int(current["start"][3:])) == 30

    assert DEFAULT_REGIMES[-1] == {"name": "pre_us_final", "start": "13:00", "end": "13:30"}
    assert all(regime["end"] <= "13:30" for regime in DEFAULT_REGIMES)

    assert DEFAULT_REGIMES[0]["name"] == "pre_european"
    custom = ({"name": "custom", "start": "11:00", "end": "12:00"},)
    day = date(2026, 8, 4)
    metrics = session_regime_metrics(day, rows_for(day, 660, 60), custom)
    assert list(metrics["regimes"]) == ["custom"]
