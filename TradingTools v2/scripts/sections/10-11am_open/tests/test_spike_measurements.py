from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

ARTIFACT = (
    Path(__file__).resolve().parents[1] / "findings" / "spike_measurements_1011.json"
)

REQUIRED_KEYS = (
    "schema_version", "generated_utc", "window", "instrument", "database",
    "near_min", "population", "totals", "clusters", "events", "consumption",
    "length", "trailing_episodes",
)

CLASSES = ("BOTH", "VOL_ONLY", "PRICE_ONLY")


def load_artifact() -> dict:
    """Load the generated artifact; a missing file is a hard FAIL, never a skip."""
    if not ARTIFACT.exists():
        pytest.fail(f"spike artifact missing: {ARTIFACT}")
    try:
        return json.loads(ARTIFACT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        pytest.fail(f"spike artifact unreadable: {ARTIFACT} ({exc})")


def test_artifact_exists_and_is_readable() -> None:
    artifact = load_artifact()
    missing = [key for key in REQUIRED_KEYS if key not in artifact]
    assert not missing, f"missing top-level keys: {missing}"
    assert artifact["schema_version"] == 1


def test_population_is_pinned() -> None:
    artifact = load_artifact()
    population = artifact["population"]
    assert population["n_sessions"] == 17
    assert len(population["dates"]) == 17
    assert len(population["excluded_rollover"]) == 3
    assert population["sessions_without_bars"] == []


def test_totals_and_per_class_are_pinned() -> None:
    artifact = load_artifact()
    totals = artifact["totals"]
    by_class = totals["by_class"]
    assert totals["n_events"] == 143
    assert by_class["BOTH"] == 124
    assert by_class["VOL_ONLY"] == 17
    assert by_class["PRICE_ONLY"] == 2
    assert sum(by_class.values()) == totals["n_events"]


def test_window_defaults_are_pinned() -> None:
    artifact = load_artifact()
    window = artifact["window"]
    assert window["lo"] == "10:00"
    assert window["hi"] == "11:00"
    assert window["pre_roll"] == "09:00"
    assert window["section_range"] == ["10:00", "11:00"]
    assert artifact["near_min"] == 5
    assert artifact["instrument"] == "NQ"


def test_trailing_episodes_are_pinned() -> None:
    artifact = load_artifact()
    trailing = artifact["trailing_episodes"]
    rules = trailing["rules"]
    assert trailing["n_episodes"] == 78
    assert len(trailing["episodes"]) == trailing["n_episodes"]
    assert rules["baseline_minutes"] == 30
    assert rules["spike_ratio"] == 1.3
    assert rules["contiguous"] is True
    assert rules["warmup_from"] == "09:00"
    for episode in trailing["episodes"]:
        for field in ("session_date", "start_utc", "end_utc", "peak_utc"):
            assert episode.get(field), f"episode missing {field}: {episode}"


def test_clusters_are_consistent_with_totals() -> None:
    artifact = load_artifact()
    counted = Counter(event["cls"] for event in artifact["events"])
    for cls in CLASSES:
        assert counted[cls] == artifact["totals"]["by_class"][cls]
        assert all(c["n_days"] >= 2 for c in artifact["clusters"][cls])
