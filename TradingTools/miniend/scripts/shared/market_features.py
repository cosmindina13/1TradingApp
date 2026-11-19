"""Versioned 30m/1h market-feature measurer; writes ``global_processed.market_features``.

One measurement path for every interval: the same bars, the same arithmetic from
``shared.measurements.segment_metrics``, and the same strength ladder from
``TrendConfig``. Raw bars stay in ``replaydata.duckdb`` and are only ever read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import duckdb

SCRIPTS_ROOT = Path(__file__).resolve().parents[1]
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))
from core import store
from shared.measurements import segment_metrics
from shared.trend import TrendConfig

INTERVALS: tuple[str, ...] = ("30m", "1h")
FEATURE_VERSIONS: dict[str, str] = {
    "30m": "market_features_30m/1",
    "1h": "market_features_1h/1",
}
INSTRUMENT = "NQ"
SCOPE_START = time(6, 0)
SCOPE_END = time(13, 30)
REPLAY_DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
SOURCE_TOOL = "shared/market_features"

#: The 19 columns of the legacy ``replaydata.market_features_30m`` table, in its order.
LEGACY_30M_COLUMNS: tuple[str, ...] = (
    "instrument", "session_date", "window_start_utc", "window_end_utc", "resolution",
    "parent_regime", "volume_total", "volume_average", "bar_count", "expected_bars",
    "missing_bars", "duplicate_bars", "coverage_status", "net_points", "range_points",
    "path_points", "efficiency", "feature_version", "built_at_utc",
)

VIEW_SQL = (
    "CREATE OR REPLACE VIEW market_features_30m AS SELECT "
    + ", ".join(LEGACY_30M_COLUMNS)
    + " FROM market_features WHERE interval = '30m'"
)

# UTC half-open windows. These are research defaults, not fixed market facts.
DEFAULT_REGIMES: tuple[dict[str, Any], ...] = (
    {"name": "pre_european", "start": "06:00", "end": "07:00"},
    {"name": "europe_open", "start": "07:00", "end": "08:00"},
    {"name": "london_open", "start": "08:00", "end": "09:00"},
    {"name": "europe_active", "start": "09:00", "end": "10:00"},
    {"name": "late_europe", "start": "10:00", "end": "11:00"},
    {"name": "digestion", "start": "11:00", "end": "12:00"},
    {"name": "pre_us_transition", "start": "12:00", "end": "13:00"},
    {"name": "pre_us_final", "start": "13:00", "end": "13:30"},
)

# The 30-minute layer is the primary global feature scope. One-hour regimes
# remain parent context and may be derived from these rows.
DEFAULT_WINDOWS_30M: tuple[dict[str, str], ...] = (
    {"name": "06:00_06:30", "start": "06:00", "end": "06:30", "parent_regime": "pre_european"},
    {"name": "06:30_07:00", "start": "06:30", "end": "07:00", "parent_regime": "pre_european"},
    {"name": "07:00_07:30", "start": "07:00", "end": "07:30", "parent_regime": "europe_open"},
    {"name": "07:30_08:00", "start": "07:30", "end": "08:00", "parent_regime": "europe_open"},
    {"name": "08:00_08:30", "start": "08:00", "end": "08:30", "parent_regime": "london_open"},
    {"name": "08:30_09:00", "start": "08:30", "end": "09:00", "parent_regime": "london_open"},
    {"name": "09:00_09:30", "start": "09:00", "end": "09:30", "parent_regime": "europe_active"},
    {"name": "09:30_10:00", "start": "09:30", "end": "10:00", "parent_regime": "europe_active"},
    {"name": "10:00_10:30", "start": "10:00", "end": "10:30", "parent_regime": "late_europe"},
    {"name": "10:30_11:00", "start": "10:30", "end": "11:00", "parent_regime": "late_europe"},
    {"name": "11:00_11:30", "start": "11:00", "end": "11:30", "parent_regime": "digestion"},
    {"name": "11:30_12:00", "start": "11:30", "end": "12:00", "parent_regime": "digestion"},
    {"name": "12:00_12:30", "start": "12:00", "end": "12:30", "parent_regime": "pre_us_transition"},
    {"name": "12:30_13:00", "start": "12:30", "end": "13:00", "parent_regime": "pre_us_transition"},
    {"name": "13:00_13:30", "start": "13:00", "end": "13:30", "parent_regime": "pre_us_final"},
)


def derive_1h_windows(
    windows: Sequence[Mapping[str, str]] = DEFAULT_WINDOWS_30M,
) -> tuple[dict[str, str], ...]:
    """Collapse consecutive 30m children into one-hour windows by ``parent_regime``."""
    groups: list[dict[str, str]] = []
    for child in windows:
        if groups and groups[-1]["parent_regime"] == child["parent_regime"]:
            groups[-1]["end"] = child["end"]
        else:
            groups.append(
                {"start": child["start"], "end": child["end"],
                 "parent_regime": child["parent_regime"]}
            )
    return tuple(
        {"name": f"{group['start']}_{group['end']}", **group} for group in groups
    )


WINDOWS_BY_INTERVAL: dict[str, tuple[dict[str, str], ...]] = {
    "30m": tuple(DEFAULT_WINDOWS_30M),
    "1h": derive_1h_windows(),
}


def _minute(value: str) -> int:
    return int(value[:2]) * 60 + int(value[3:])


def _in_window(stamp: datetime, window: Mapping[str, str]) -> bool:
    current = stamp.hour * 60 + stamp.minute
    return _minute(window["start"]) <= current < _minute(window["end"])


def _available_days(conn: duckdb.DuckDBPyConnection, instrument: str) -> list[date]:
    rows = conn.execute(
        "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min "
        "WHERE instrument = ? AND CAST(bucket AS TIME) >= ? AND CAST(bucket AS TIME) < ? ORDER BY 1",
        [instrument, SCOPE_START, SCOPE_END],
    ).fetchall()
    return [row[0] for row in rows]


def _rows_for_day(
    conn: duckdb.DuckDBPyConnection, instrument: str, day: date
) -> list[tuple[Any, ...]]:
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume "
        "FROM bars_1min WHERE instrument = ? AND CAST(bucket AS DATE) = ? "
        "AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [instrument, day, datetime.combine(day, SCOPE_START), datetime.combine(day, SCOPE_END)],
    ).fetchall()


def _bands(cfg: TrendConfig = TrendConfig()) -> dict[str, float]:
    scale = cfg.scale_pts
    return {
        "flat": cfg.flat_pts * scale,
        "low": cfg.low_pts * scale,
        "strong": cfg.strong_pts * scale,
    }


def _direction(net: float | None) -> str | None:
    if net is None:
        return None
    return "UP" if net > 0 else "DOWN" if net < 0 else "FLAT"


def _strength(net: float | None, bands: Mapping[str, float]) -> str:
    if net is None:
        return "UNKNOWN"
    magnitude = abs(net)
    if magnitude <= bands["flat"]:
        return "FLAT"
    if magnitude < bands["low"]:
        return "LOW"
    if magnitude < bands["strong"]:
        return "MEDIUM"
    return "STRONG"


def _config_hash(
    interval: str, windows: Sequence[Mapping[str, str]], bands: Mapping[str, float]
) -> str:
    blob = json.dumps(
        {"interval": interval, "windows": list(windows), "bands": dict(bands)},
        sort_keys=True, separators=(",", ":"), default=str,
    )
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def build_features(
    conn: duckdb.DuckDBPyConnection,
    instrument: str,
    windows: Sequence[Mapping[str, str]],
    interval: str,
    feature_version: str,
    *,
    derived_at_utc: str | None = None,
) -> list[dict[str, Any]]:
    """Measure every available scope day for one interval; rows are store-shaped dicts."""
    bands = _bands()
    bands_json = json.dumps(bands, sort_keys=True, separators=(",", ":"))
    config_hash = _config_hash(interval, windows, bands)
    derived_at = derived_at_utc or store.now_utc()
    built_at = datetime.now(timezone.utc).replace(microsecond=0)
    rows: list[dict[str, Any]] = []
    for day in _available_days(conn, instrument):
        day_rows = _rows_for_day(conn, instrument, day)
        for window in windows:
            selected = [row for row in day_rows if _in_window(row[0], window)]
            unique = len({row[0] for row in selected})
            expected = _minute(window["end"]) - _minute(window["start"])
            volumes = [float(row[5]) for row in selected]
            metrics = segment_metrics(selected)
            status = (
                "COMPLETE" if len(selected) == expected and unique == expected
                else "MISSING" if not selected else "PARTIAL"
            )
            rows.append(
                {
                    "instrument": instrument,
                    "session_date": day,
                    "interval": interval,
                    "window_start_utc": datetime.combine(day, time.fromisoformat(window["start"])),
                    "window_end_utc": datetime.combine(day, time.fromisoformat(window["end"])),
                    "resolution": "1min",
                    "parent_regime": window["parent_regime"],
                    "volume_total": sum(volumes) if volumes else None,
                    "volume_average": (sum(volumes) / len(volumes)) if volumes else None,
                    "bar_count": len(selected),
                    "expected_bars": expected,
                    "missing_bars": max(0, expected - len(selected)),
                    "duplicate_bars": len(selected) - unique,
                    "coverage_status": status,
                    "net_points": metrics["net_points"],
                    "range_points": metrics["range_points"],
                    "path_points": metrics["path_points"],
                    "efficiency": metrics["efficiency"],
                    "direction": _direction(metrics["net_points"]),
                    "strength": _strength(metrics["net_points"], bands),
                    "bands": bands_json,
                    "feature_version": feature_version,
                    "built_at_utc": built_at,
                    "source_tool": SOURCE_TOOL,
                    "tool_version": feature_version,
                    "config_hash": config_hash,
                    "derived_at_utc": derived_at,
                }
            )
    return rows


def build_all(conn: duckdb.DuckDBPyConnection, *, instrument: str = INSTRUMENT) -> dict[str, Any]:
    """Rebuild both intervals in ``global_processed`` and refresh the 30m view."""
    store.init_db(conn)
    derived_at = store.now_utc()
    summary: dict[str, Any] = {"instrument": instrument, "derived_at_utc": derived_at, "intervals": {}}
    replay = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
    try:
        for interval in INTERVALS:
            version = FEATURE_VERSIONS[interval]
            rows = build_features(
                replay, instrument, WINDOWS_BY_INTERVAL[interval], interval, version,
                derived_at_utc=derived_at,
            )
            conn.execute(
                "DELETE FROM market_features "
                "WHERE instrument = ? AND interval = ? AND feature_version = ?",
                [instrument, interval, version],
            )
            for row in rows:
                store.write_row("market_features", row)
            summary["intervals"][interval] = {"feature_version": version, "rows": len(rows)}
        conn.execute(VIEW_SQL)
    finally:
        replay.close()
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m shared.market_features", description=__doc__
    )
    parser.add_argument("--instrument", default=INSTRUMENT)
    parser.add_argument("--dry-run", action="store_true", help="print row counts; write nothing")
    args = parser.parse_args(argv)

    if args.dry_run:
        replay = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
        try:
            for interval in INTERVALS:
                rows = build_features(
                    replay, args.instrument, WINDOWS_BY_INTERVAL[interval], interval,
                    FEATURE_VERSIONS[interval],
                )
                print(f"DRY-RUN {interval}: {len(rows)} rows ({FEATURE_VERSIONS[interval]})")
        finally:
            replay.close()
        return 0

    conn = store.connect(read_only=False)
    try:
        print(build_all(conn, instrument=args.instrument))
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
