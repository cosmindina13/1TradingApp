import importlib.util
from datetime import date, datetime
from pathlib import Path

import duckdb

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "build_market_features.py"
SPEC = importlib.util.spec_from_file_location("build_market_features", MODULE_PATH)
assert SPEC and SPEC.loader
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


def seeded_db(instrument="NQ"):
    conn = duckdb.connect(":memory:")
    conn.execute("CREATE TABLE bars_1min(instrument VARCHAR, bucket TIMESTAMP, open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume BIGINT)")
    rows = []
    for minute in range(6 * 60, 7 * 60):
        rows.append((instrument, datetime(2026, 8, 10, minute // 60, minute % 60), 100, 102, 99, 101, 10))
    conn.executemany("INSERT INTO bars_1min VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
    return conn


def test_build_features_creates_30_minute_rows():
    conn = seeded_db()
    result = builder.build_features(conn, instrument="NQ", feature_version="test/1")
    assert result["inserted_rows"] == 15
    assert conn.execute("SELECT COUNT(*) FROM market_features_30m").fetchone()[0] == 15
    assert conn.execute("SELECT COUNT(*) FROM market_features_30m WHERE coverage_status = 'COMPLETE'").fetchone()[0] == 2
    assert conn.execute("SELECT COUNT(*) FROM market_features_30m WHERE coverage_status = 'MISSING'").fetchone()[0] == 13
    row = conn.execute("SELECT volume_total, volume_average, net_points, range_points, coverage_status FROM market_features_30m ORDER BY window_start_utc LIMIT 1").fetchone()
    assert row[:4] == (300, 10.0, 1.0, 3.0)
    assert row[4] == "COMPLETE"
    conn.close()


def test_rerun_replaces_only_its_feature_version():
    conn = seeded_db()
    builder.build_features(conn, instrument="NQ", feature_version="test/1")
    builder.build_features(conn, instrument="NQ", feature_version="test/1")
    assert conn.execute("SELECT COUNT(*) FROM market_features_30m").fetchone()[0] == 15
    conn.close()


def test_builder_preserves_requested_instrument():
    conn = seeded_db("ES")
    builder.build_features(conn, instrument="ES", feature_version="test/1")
    assert conn.execute("SELECT DISTINCT instrument FROM market_features_30m").fetchall() == [("ES",)]
    conn.close()


def test_builder_does_not_create_event_labels():
    conn = seeded_db()
    builder.build_features(conn, instrument="NQ", feature_version="test/1")
    columns = {row[1] for row in conn.execute("PRAGMA table_info('market_features_30m')").fetchall()}
    assert "high_volume" not in columns
    assert "prediction" not in columns
    assert "event_label" not in columns
    conn.close()
