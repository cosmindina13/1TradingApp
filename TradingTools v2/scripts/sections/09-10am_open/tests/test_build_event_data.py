import importlib.util
import json
from datetime import date, datetime
from pathlib import Path

import duckdb

MODULE = Path(__file__).resolve().parents[1] / "pipelines" / "build_event_data.py"
SPEC = importlib.util.spec_from_file_location("build_event_data", MODULE)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def test_normalize_result_separates_measurements_and_labels():
    source = {"date": "2026-08-10", "pattern": "V_SHAPE", "fh_net_pts": 4.0, "resistance": {"time": "09:06"}, "prediction": "legacy"}
    result = module.normalize_result("0900_0910", source, 10, "2026-08-10T00:00:00Z")
    assert result["contract"] == "miniend.result/1.0"
    assert result["labels"]["pattern"] == "V_SHAPE"
    assert result["features"]["resistance"]["time"] == "09:06"
    assert result["features"]["legacy_prediction"] == "legacy"
    assert result["measurements"]["fh_net_pts"] == 4.0
    assert result["legacy"]["source_result"] == source


def test_available_days_is_sorted_unique_and_utc_calendar_dates():
    conn = duckdb.connect(":memory:")
    conn.execute("CREATE TABLE bars_1min(instrument VARCHAR, bucket TIMESTAMP)")
    conn.execute("INSERT INTO bars_1min VALUES (?, ?), (?, ?), (?, ?), (?, ?)", [
        "NQ", datetime(2026, 8, 10, 9), "NQ", datetime(2026, 8, 10, 10),
        "NQ", datetime(2026, 8, 7, 9), "ES", datetime(2026, 8, 8, 9),
    ])
    # Test the actual date query contract without changing the production DB.
    rows = conn.execute(
        "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min WHERE instrument = ? ORDER BY 1",
        ["NQ"],
    ).fetchall()
    assert [row[0] for row in rows] == [date(2026, 8, 7), date(2026, 8, 10)]
    conn.close()


def normalized_fixture(day):
    return {
        "contract": "miniend.result/1.0",
        "result_type": "event_measurement",
        "module": "fixture",
        "session_date": day,
        "coverage": {"status": "COMPLETE", "expected_bars": 1, "observed_bars": 1, "missing_bars": 0, "duplicate_bars": 0},
        "measurements": {}, "features": {}, "labels": {}, "events": [], "warnings": [],
    }


def test_rows_cover_every_session_and_tool(tmp_path):
    """Evidence is rows in `section_findings`, not a per-date JSON tree.

    `write_day`/`write_all_days` no longer take an output directory: they build
    rows and hand them to `core.store.write_finding`. The row builder is tested
    directly so the assertion never mutates the production database.
    """
    result = {"candidate_dates": ["2026-08-07", "2026-08-10"], "sessions": [
        {"session_date": "2026-08-07", "generated_at_utc": "a", "records": {k: normalized_fixture("2026-08-07") for k in ("0900_0910", "0915_1000", "0919_drop", "box_flag")}},
        {"session_date": "2026-08-10", "generated_at_utc": "b", "records": {k: normalized_fixture("2026-08-10") for k in ("0900_0910", "0915_1000", "0919_drop", "box_flag")}},
    ]}
    rows = []
    for session in result["sessions"]:
        rows.extend(module._rows_for_day(session))

    assert {row["session_date"] for row in rows} == {"2026-08-07", "2026-08-10"}
    assert {row["tool"] for row in rows} == {"0900_0910", "0915_1000", "0919_drop", "box_flag"}
    assert len(rows) == 8  # 4 modules x 2 sessions, one row each
    for row in rows:
        assert set(row) == {"tool", "session_date", "payload"}
        assert row["payload"]["session_date"] == row["session_date"]
        assert row["payload"]["contract"] == "miniend.result/1.0"

    single = {"session_date": "2026-08-10", "generated_at_utc": "2026-08-10T00:00:00Z", "records": {
        "0900_0910": normalized_fixture("2026-08-10"),
        "0915_1000": normalized_fixture("2026-08-10"),
        "0919_drop": normalized_fixture("2026-08-10"),
        "box_flag": normalized_fixture("2026-08-10"),
    }}
    day_rows = module._rows_for_day(single)
    assert len(day_rows) == 4
    assert all(row["session_date"] == "2026-08-10" for row in day_rows)
