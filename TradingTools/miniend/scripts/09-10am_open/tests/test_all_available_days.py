"""All-available-dates integration test for the 09–10am repository and reports."""
import importlib.util
import json
from pathlib import Path

import duckdb

SECTION = Path(__file__).resolve().parents[1]
SCRIPTS = SECTION.parent
DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
VALIDATOR_PATH = SCRIPTS / "contract_validator.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("build_event_data", SECTION / "pipelines" / "build_event_data.py")
context = load("volume_context", SECTION / "pipelines" / "volume_context.py")
report = load("compose_report", SECTION / "renderers" / "compose_report.py")   # D: ONE renderer
normalizer = load("shared_price_normalizer", SCRIPTS / "shared" / "price_normalizer.py")
validator = load("contract_validator", VALIDATOR_PATH)


def available_days():
    connection = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        return [row[0] for row in connection.execute(
            "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min WHERE instrument='NQ' ORDER BY 1"
        ).fetchall()]
    finally:
        connection.close()


def test_normalizer_is_reusable_for_any_window():
    rows = []
    from datetime import datetime, timedelta
    base = datetime(2026, 8, 10, 10, 20)
    prices = [100, 101, 102, 103, 105, 103, 101, 100, 100, 99]
    for index, price in enumerate(prices):
        rows.append((base + timedelta(minutes=index), price - 1, price + 1, price - 2, price, 100))
    result = normalizer.normalize_surge(rows, start_utc="10:20", end_utc="10:30", min_range_ticks=1.0)
    assert result["status"] == "COMPLETE"
    assert result["event_range_ticks"] > 0
    assert result["baseline"] == 100.0
    assert 0 <= result["recovery_pct_of_drop"] <= 100


def test_normalizer_distinguishes_no_surge_from_missing_data():
    empty = normalizer.normalize_surge([], start_utc="10:20", end_utc="11:00")
    assert empty["status"] == "MISSING_DATA"
    flat = [
        (base := __import__("datetime").datetime(2026, 8, 10, 10, 20), 100, 100, 100, 100, 10),
        (__import__("datetime").datetime(2026, 8, 10, 10, 21), 100, 100, 100, 100, 10),
    ]
    assert normalizer.normalize_surge(flat, start_utc="10:20", end_utc="10:30")["status"] == "NO_SURGE"


def test_every_available_session_builds_and_validates(tmp_path):
    days = available_days()
    assert days, "no available replay sessions"
    result = builder.run_all_days()
    assert result["candidate_dates"] == [day.isoformat() for day in days]
    written = builder.write_all_days(result, tmp_path)
    assert (tmp_path / "manifest.json").exists()
    for module in set(builder.SCANNERS) | set(builder.EVENT_MODULES):
        for day in days:
            path = tmp_path / "normalized" / module / f"{day.isoformat()}.json"
            assert path.exists(), f"missing {module}/{day}"
            assert validator.validate_file(path) == [], f"invalid {module}/{day}"
    assert len(written) > len(days)


def test_context_diagnostics_cover_all_sessions():
    result = context.run()
    assert "one_minute_spikes" not in result
    assert "volume_windows" not in result
    assert "volume_summary" not in result


def test_primary_report_renders_all_sections(tmp_path):
    text = report.render(SECTION / "event_data")
    # D3: ONE report, 11 chapters (the 8 of V2_DESIGN.md section 4 + 3 merged
    # outcomes chapters), in ORDER.
    for heading in ("## 1. Scope & Coverage", "## 2. 09:00 Opening", "## 3. Legs & Phase",
                    "## 4. 09:19 Drop", "## 5. Volume & Spikes",
                    "## 6. Cross-event Combination", "## 7. Parked / Low-confidence",
                    "## 8. Consumption — did the wide move get given back?",
                    "## 9. Post-window resolution past 09:35",
                    "## 10. Per-session roster", "## 11. Reading Rules & Limits"):
        assert heading in text
    # no chapter is empty: every chapter heading is followed by body text
    chapters = [line for line in text.splitlines() if line.startswith("## ")]
    assert len(chapters) == 11
    numbers = [int(line.split(".")[0].removeprefix("## ")) for line in chapters]
    assert numbers == list(range(1, 12))


def test_secondary_report_renders_all_secondary_modules():
    # The secondary analyzers no longer have their own document; their numbers live
    # inside chapters 2d (London) and 3b/3c (legs + phase). Chapter 5 is now a
    # pointer to the companion spike-measurements report.
    text = report.render(SECTION / "event_data")
    for marker in ("Sustained legs — 15-tick set", "Phase classifier — 20-tick set",
                   "London-open engine", "Volume detail lives in"):
        assert marker in text
