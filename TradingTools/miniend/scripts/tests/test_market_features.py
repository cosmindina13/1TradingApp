"""Tests for ``shared_features/features.py`` -- in-memory only, never the real DBs.

Renamed 2026-11-22: this module was ``shared/market_features.py`` until the
30-minute merge moved it to ``shared_features/``. The assertions were updated
for the new six-section grid (07:00 start, 15 windows, 9 one-hour windows)."""
import sys
from datetime import datetime
from pathlib import Path

import duckdb

from core import store

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared_features import features as mf
from shared_features.features import DEFAULT_REGIMES, DEFAULT_WINDOWS_30M


def _minutes(value: str) -> int:
    return int(value[:2]) * 60 + int(value[3:])


def test_default_thirty_minute_windows_are_primary():
    assert DEFAULT_WINDOWS_30M[0] == {"name": "07:00_07:30", "start": "07:00", "end": "07:30", "parent_regime": "europe_open"}
    assert len(DEFAULT_WINDOWS_30M) == 15
    assert DEFAULT_WINDOWS_30M[-1]["end"] == "14:30"
    assert DEFAULT_WINDOWS_30M[-1]["parent_regime"] == "settlement"


def test_default_windows_are_non_overlapping_half_open_ranges():
    for current, following in zip(DEFAULT_WINDOWS_30M, DEFAULT_WINDOWS_30M[1:]):
        assert current["end"] == following["start"]
        assert _minutes(current["end"]) - _minutes(current["start"]) == 30

    assert DEFAULT_REGIMES[-1] == {"name": "settlement", "start": "14:00", "end": "14:30"}
    assert all(regime["end"] <= "14:30" for regime in DEFAULT_REGIMES)
    assert len(DEFAULT_REGIMES) == 9
    assert DEFAULT_REGIMES[0]["name"] == "pre_european"


def test_derive_1h_windows_groups_consecutive_children():
    windows = mf.derive_1h_windows()
    assert len(windows) == 8
    # The six-section grid starts at 07:00, not 06:00: the legacy 06:00
    # windows sit outside every section's window and were moved to
    # PRE_SCOPE_WINDOWS_30M (1h parents only) in WP-1.
    assert windows[0] == {
        "name": "07:00_08:00",
        "start": "07:00",
        "end": "08:00",
        "parent_regime": "europe_open",
    }
    assert windows[-1]["name"] == "14:00_14:30"
    assert (windows[-1]["start"], windows[-1]["end"]) == ("14:00", "14:30")
    assert windows[-1]["parent_regime"] == "settlement"
    assert [w["name"] for w in windows] == [
        "07:00_08:00",
        "08:00_09:00",
        "09:00_10:00",
        "10:00_11:00",
        "11:00_12:00",
        "12:00_13:00",
        "13:00_14:00",
        "14:00_14:30",
    ]


CREATE_BARS_SQL = (
    "CREATE TABLE bars_1min(instrument VARCHAR, bucket TIMESTAMP, open DOUBLE, "
    "high DOUBLE, low DOUBLE, close DOUBLE, volume INTEGER)"
)


def _flat_day_rows(instrument="NQ"):
    """450 one-minute bars, 2026-08-04 06:00-13:29 UTC, volume 10 each.

    Every bar is O=H=L=C=100.0 except 07:29-07:59, which sit at 105.0, so the
    07:00-07:30 and 07:00-08:00 windows both measure 100.0 -> 105.0.

    The spike used to sit at 06:29-06:59. The six-section grid starts at 07:00
    (the 06:00 windows moved to PRE_SCOPE_WINDOWS_30M), so a 06:xx spike now
    falls outside every measured window and the first row reads net 0.0.
    """
    rows = []
    for index in range(450):
        minute = 6 * 60 + index
        price = 105.0 if 89 <= index < 120 else 100.0
        rows.append(
            (
                instrument,
                datetime(2026, 8, 4, minute // 60, minute % 60),
                price, price, price, price, 10,
            )
        )
    return rows


def _flat_day_db():
    conn = duckdb.connect(":memory:")
    conn.execute(CREATE_BARS_SQL)
    conn.executemany("INSERT INTO bars_1min VALUES (?, ?, ?, ?, ?, ?, ?)", _flat_day_rows())
    return conn


def test_build_features_measures_both_intervals_over_one_day():
    conn = _flat_day_db()
    try:
        rows_30 = mf.build_features(
            conn, "NQ", DEFAULT_WINDOWS_30M, "30m", mf.FEATURE_VERSIONS["30m"]
        )
        rows_1h = mf.build_features(
            conn, "NQ", mf.derive_1h_windows(), "1h", mf.FEATURE_VERSIONS["1h"]
        )
        assert len(rows_30) == 15
        assert len(rows_1h) == 8

        first_30 = rows_30[0]
        first_hour = rows_1h[0]
        # The six-section grid starts at 07:00 (was 06:00); the 06:00 windows
        # moved to PRE_SCOPE_WINDOWS_30M. Both bare calls above therefore start
        # at 07:00, not 06:00.
        assert first_30["window_start_utc"] == datetime(2026, 8, 4, 7, 0)
        assert first_hour["window_start_utc"] == datetime(2026, 8, 4, 7, 0)
        assert first_30["coverage_status"] == first_hour["coverage_status"] == "COMPLETE"
        assert first_30["volume_total"] == 300
        # The 1h window spans both 30m children: volume doubles, average holds.
        assert first_hour["volume_total"] == 600
        assert first_hour["volume_average"] == first_30["volume_average"] == 10.0
        # net/range are first-bar OPEN -> last-bar CLOSE for both intervals.
        assert first_30["net_points"] == 5.0
        assert first_hour["net_points"] == 5.0
        assert first_hour["range_points"] == 5.0
    finally:
        conn.close()


def test_build_features_honours_the_requested_instrument():
    """The instrument argument is the filter: an "ES" build must never measure NQ."""
    conn = duckdb.connect(":memory:")
    try:
        conn.execute(CREATE_BARS_SQL)
        conn.executemany(
            "INSERT INTO bars_1min VALUES (?, ?, ?, ?, ?, ?, ?)", _flat_day_rows("ES")
        )
        rows = mf.build_features(
            conn, "ES", DEFAULT_WINDOWS_30M, "30m", mf.FEATURE_VERSIONS["30m"]
        )
        assert len(rows) == 15
        assert all(row["instrument"] == "ES" for row in rows)
        # The ES bars were actually measured (not an empty window scan).
        assert rows[0]["coverage_status"] == "COMPLETE"
        assert rows[0]["volume_total"] == 300
    finally:
        conn.close()


def test_direction_and_strength_follow_the_ladder():
    bands = mf._bands()
    assert bands == {"flat": 5.0, "low": 20.0, "strong": 50.0}
    assert [
        mf._strength(net, bands)
        for net in (0.0, 5.0, -5.0, 5.25, 19.75, 20.0, 49.75, 50.0, -75.0)
    ] == ["FLAT", "FLAT", "FLAT", "LOW", "LOW", "MEDIUM", "MEDIUM", "STRONG", "STRONG"]
    assert mf._strength(None, bands) == "UNKNOWN"
    assert [mf._direction(net) for net in (0.5, -0.5, 0.0)] == ["UP", "DOWN", "FLAT"]
    assert mf._direction(None) is None


def test_rows_carry_direction_strength_and_json_bands():
    import json

    conn = _flat_day_db()
    try:
        rows = mf.build_features(
            conn, "NQ", DEFAULT_WINDOWS_30M, "30m", mf.FEATURE_VERSIONS["30m"]
        )
        assert rows[0]["net_points"] == 5.0
        # net 5.0 sits exactly on the FLAT ceiling; direction still follows the sign.
        assert (rows[0]["direction"], rows[0]["strength"]) == ("UP", "FLAT")
        assert isinstance(rows[0]["bands"], str)
        assert json.loads(rows[0]["bands"]) == {"flat": 5.0, "low": 20.0, "strong": 50.0}
        assert rows[0]["source_tool"] == "shared_features/features"
        assert rows[0]["tool_version"] == rows[0]["feature_version"] == mf.FEATURE_VERSIONS["30m"]
    finally:
        conn.close()


def test_build_all_writes_both_intervals_and_the_30m_view(tmp_path, monkeypatch):
    replay_path = tmp_path / "replaydata.duckdb"
    replay = duckdb.connect(str(replay_path))
    try:
        replay.execute(CREATE_BARS_SQL)
        replay.executemany(
            "INSERT INTO bars_1min VALUES (?, ?, ?, ?, ?, ?, ?)", _flat_day_rows()
        )
    finally:
        replay.close()

    gp_path = tmp_path / "global_processed.duckdb"
    monkeypatch.setattr(mf, "REPLAY_DB_PATH", replay_path)
    monkeypatch.setattr(mf.store, "DB_PATH", gp_path)
    monkeypatch.setattr(mf.store, "_PATH_CHECK", False)

    conn = duckdb.connect(str(gp_path))
    try:
        summary = mf.build_all(conn)
        assert summary["intervals"]["30m"]["rows"] == 15
        # 9, not 8: the 1h interval derives from PRE_SCOPE_WINDOWS_30M +
        # DEFAULT_WINDOWS_30M so it keeps its 06:00-07:00 `pre_european` parent
        # (features.py:143). The six-section 30m grid alone would give 8.
        assert summary["intervals"]["1h"]["rows"] == 9
        assert conn.execute(
            "SELECT count(*) FROM market_features WHERE interval = '30m'"
        ).fetchone()[0] == 15
        assert conn.execute(
            "SELECT count(*) FROM market_features WHERE interval = '1h'"
        ).fetchone()[0] == 9

        view_columns = [
            d[0] for d in conn.execute("SELECT * FROM market_features_30m LIMIT 0").description
        ]
        assert view_columns == list(mf.LEGACY_30M_COLUMNS)

        # The legacy view is pinned to market_features_30m/1 on purpose: /2 has
        # SIGNED efficiency, /1 has |net|/range. Blending them makes the view's
        # efficiency column mean two things at once. So a /2-only build leaves
        # the view empty -- that is correct, not a regression.
        assert conn.execute(
            "SELECT count(*) FROM market_features_30m"
        ).fetchone()[0] == 0

        # Write a /1 row alongside /2 and the view picks up exactly that one.
        # Build one legacy row from the same measurer so the columns match.
        legacy_row = mf.build_features(
            duckdb.connect(str(replay_path), read_only=True),
            "NQ", mf.DEFAULT_WINDOWS_30M[:1], "30m", "market_features_30m/1",
        )[0]
        store.write_row("market_features", legacy_row)
        assert conn.execute(
            "SELECT count(*) FROM market_features_30m"
        ).fetchone()[0] == 1

        # Re-running replaces its own feature_version instead of duplicating.
        mf.build_all(conn)
        assert conn.execute(
            "SELECT count(*) FROM market_features WHERE feature_version = 'market_features/2'"
        ).fetchone()[0] == 15
    finally:
        conn.close()
