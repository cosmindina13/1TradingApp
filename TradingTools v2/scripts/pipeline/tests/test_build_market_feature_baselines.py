import importlib.util
from pathlib import Path

import duckdb

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "build_market_feature_baselines.py"
SPEC = importlib.util.spec_from_file_location("build_market_feature_baselines", MODULE_PATH)
assert SPEC and SPEC.loader
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


def seeded_features():
    conn = duckdb.connect(":memory:")
    conn.execute("""CREATE TABLE market_features_30m(
        instrument VARCHAR, session_date DATE, window_start_utc TIMESTAMP, window_end_utc TIMESTAMP,
        volume_average DOUBLE, coverage_status VARCHAR, parent_regime VARCHAR, feature_version VARCHAR
    )""")
    rows = []
    for day, value in ((1, 100.0), (2, 200.0), (3, None)):
        for hour in (9, 10):
            rows.append(("NQ", f"2026-08-{day:02d}", f"2026-08-{day:02d} {hour:02d}:00:00", f"2026-08-{day:02d} {hour:02d}:30:00", value, "COMPLETE" if value is not None else "MISSING", "test", "feature/1"))
    conn.executemany("INSERT INTO market_features_30m VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
    return conn


def test_baselines_aggregate_complete_same_window_rows():
    conn = seeded_features()
    result = builder.build_baselines(conn, instrument="NQ", source_feature_version="feature/1", baseline_version="baseline/1")
    assert result["inserted_rows"] == 2
    rows = conn.execute("SELECT window_start_utc, window_end_utc, session_count, mean_volume, median_volume FROM market_regime_baselines_30m ORDER BY window_start_utc").fetchall()
    assert [row[2] for row in rows] == [2, 2]
    assert [row[3] for row in rows] == [150.0, 150.0]
    assert [row[4] for row in rows] == [150.0, 150.0]
    conn.close()


def test_baseline_rerun_is_idempotent():
    conn = seeded_features()
    builder.build_baselines(conn, instrument="NQ", source_feature_version="feature/1", baseline_version="baseline/1")
    builder.build_baselines(conn, instrument="NQ", source_feature_version="feature/1", baseline_version="baseline/1")
    assert conn.execute("SELECT COUNT(*) FROM market_regime_baselines_30m").fetchone()[0] == 2
    conn.close()
