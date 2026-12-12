"""The ONLY 30m/1h market-feature measurer.

Copied from ``shared/market_features.py`` (deleted 2026-11-22 in WP-7) with
the PLAN §3/§4-WP-1 changes applied:

* 30m grid is the six-section grid — 15 windows, ``07:00_07:30`` … ``14:00_14:30``.
  The two legacy ``06:00`` windows live in ``PRE_SCOPE_WINDOWS_30M`` and are used
  only to derive the 1h parent regimes, so 1h keeps its ``pre_european`` window.
* ``SCOPE_END = 14:30``; ``DEFAULT_REGIMES`` gains ``settlement`` (14:00-14:30)
  and ``pre_us_final`` now ends at 14:00.
* ``FEATURE_VERSIONS["30m"] = "market_features/2"``. ``/1`` is NEVER overwritten:
  it stays the pinned version for ``tools/build_market_feature_baselines.py``.
* ``build_features()`` accepts ``start_min``/``end_min`` (sub-grid of ``windows``,
  filtered by each window's clock start) and an optional ``population``. Grade
  columns (``dir_grade``/``act_grade``/``pos_grade``/``*_ratio``/``ruler_days``)
  are ``None`` unless a population is supplied; the grader itself is WP-2's
  ``shared_features/grading.py``, imported lazily and only when needed.
* Row shape is the PLAN §3 contract, plus ``window_name``, ``path_efficiency``,
  ``close``, ``day_open``, ``ruler_days``.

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
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

INTERVALS: tuple[str, ...] = ("30m", "1h")
FEATURE_VERSIONS: dict[str, str] = {
    # /2 is the new authority (WP-1). /1 is the legacy pinned version and is
    # never written by this module; see DECISIONS.md for the migration note.
    "30m": "market_features/2",
    "1h": "market_features_1h/1",
}
INSTRUMENT = "NQ"
SCOPE_START = time(6, 0)
SCOPE_END = time(14, 30)
REPLAY_DB_PATH = Path(str(_paths.REPLAY_DB))
SOURCE_TOOL = "shared_features/features"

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
    # The version filter is load-bearing, not cosmetic. ``market_features``
    # holds TWO 30m definitions: ``market_features_30m/1`` (efficiency =
    # |net|/range, unsigned) and ``market_features/2`` (efficiency =
    # net/range, SIGNED). Without the filter the legacy view blends all 510
    # rows and the ``efficiency`` column silently means two different things
    # depending on which row you read.
    + " FROM market_features WHERE interval = '30m'"
    + " AND feature_version = 'market_features_30m/1'"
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
    {"name": "pre_us_final", "start": "13:00", "end": "14:00"},
    {"name": "settlement", "start": "14:00", "end": "14:30"},
)

#: The two legacy pre-scope windows. They are OUTSIDE the six-section grid
#: (07:00→14:30) and exist only so the 1h interval keeps its ``pre_european``
#: parent regime. They are not part of the /2 30m grid.
PRE_SCOPE_WINDOWS_30M: tuple[dict[str, str], ...] = (
    {"name": "06:00_06:30", "start": "06:00", "end": "06:30", "parent_regime": "pre_european"},
    {"name": "06:30_07:00", "start": "06:30", "end": "07:00", "parent_regime": "pre_european"},
)

# The 30-minute layer is the primary global feature scope: the six section
# windows, 07:00→14:30 UTC, 15 windows. One-hour regimes remain parent context
# and are derived from the pre-scope + in-scope rows.
DEFAULT_WINDOWS_30M: tuple[dict[str, str], ...] = (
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
    {"name": "13:30_14:00", "start": "13:30", "end": "14:00", "parent_regime": "pre_us_final"},
    {"name": "14:00_14:30", "start": "14:00", "end": "14:30", "parent_regime": "settlement"},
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


#: 1h keeps its ``pre_european`` parent (06:00-07:00) by deriving from the
#: pre-scope windows + the six-section grid; 30m is the six-section grid alone.
WINDOWS_BY_INTERVAL: dict[str, tuple[dict[str, str], ...]] = {
    "30m": tuple(DEFAULT_WINDOWS_30M),
    "1h": derive_1h_windows(PRE_SCOPE_WINDOWS_30M + DEFAULT_WINDOWS_30M),
}

#: Grade columns are emitted only when a population is supplied (WP-2 grader).
GRADE_FIELDS: tuple[str, ...] = (
    "dir_grade", "act_grade", "pos_grade",
    "net_ratio", "range_ratio", "pos_ratio", "ruler_days",
)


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


def _filter_windows(
    windows: Sequence[Mapping[str, str]],
    start_min: int | None,
    end_min: int | None,
) -> tuple[Mapping[str, str], ...]:
    """Request a sub-grid: keep windows whose clock *start* is in ``[start_min, end_min)``.

    ``None`` on either side means "no bound". Minutes are minutes-since-midnight
    (e.g. ``420`` for 07:00).
    """
    if start_min is None and end_min is None:
        return tuple(windows)
    kept: list[Mapping[str, str]] = []
    for window in windows:
        start = _minute(window["start"])
        if start_min is not None and start < start_min:
            continue
        if end_min is not None and start >= end_min:
            continue
        kept.append(window)
    return tuple(kept)


def _day_open(day_rows: Sequence[tuple[Any, ...]], windows: Sequence[Mapping[str, str]]) -> Any:
    """Session first open, scoped to the grid actually being measured.

    With the 30m six-section grid this is the 07:00 open (the prototype's
    ``blk[blocks[0]][d]["open"]``); with the 1h grid it is the 06:00 open.
    """
    if not windows or not day_rows:
        return None
    starts = [_minute(window["start"]) for window in windows]
    ends = [_minute(window["end"]) for window in windows]
    low, high = min(starts), max(ends)
    for row in day_rows:
        current = row[0].hour * 60 + row[0].minute
        if low <= current < high:
            return row[1]
    return None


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


def _blank_grades() -> dict[str, Any]:
    return {field: None for field in GRADE_FIELDS}


def _grade_fields(
    rows: Sequence[dict[str, Any]], population: Sequence[Mapping[str, Any]]
) -> list[dict[str, Any]]:
    """Ask WP-2's grader for one grade dict per row.

    The grader is imported lazily so a population-free measurement never touches
    it (``grading.py`` is WP-2's deliverable). Contract for WP-2:
    ``grade_rows(rows, population)`` returns either a sequence aligned with
    ``rows`` or a mapping keyed by ``(session_date, window_name)``; each value is
    a mapping of ``GRADE_FIELDS``-shaped keys.
    """
    from . import grading  # local import: WP-2 supplies this module

    grader = getattr(grading, "grade_rows", None)
    if grader is None:  # pragma: no cover - contract error, surfaced loudly
        raise AttributeError(
            "shared_features.grading must expose grade_rows(rows, population)"
        )
    payload = grader(rows, population)
    if isinstance(payload, Mapping):
        out: list[dict[str, Any]] = []
        for row in rows:
            entry = (
                payload.get((row["session_date"], row["window_name"]))
                or payload.get((str(row["session_date"]), row["window_name"]))
                or {}
            )
            out.append(dict(entry))
        return out
    graded = [dict(entry) for entry in payload]
    if len(graded) != len(rows):
        raise ValueError(
            f"grading returned {len(graded)} rows for {len(rows)} measured rows"
        )
    return graded


def _apply_grades(
    rows: Sequence[dict[str, Any]], population: Sequence[Mapping[str, Any]]
) -> None:
    """Overlay grade fields, falling back to a leave-one-day-out ruler count."""
    fields = _grade_fields(rows, population)
    fallback_ruler = len({row["session_date"] for row in population}) - 1
    for row, extra in zip(rows, fields):
        for field in GRADE_FIELDS:
            if field in extra:
                row[field] = extra[field]
        if row["ruler_days"] is None and fallback_ruler >= 0:
            row["ruler_days"] = fallback_ruler


def build_features(
    conn: duckdb.DuckDBPyConnection,
    instrument: str,
    windows: Sequence[Mapping[str, str]],
    interval: str,
    feature_version: str,
    *,
    derived_at_utc: str | None = None,
    start_min: int | None = None,
    end_min: int | None = None,
    population: Sequence[Mapping[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Measure every available scope day for one interval; rows are store-shaped dicts.

    ``start_min``/``end_min`` select a sub-grid of ``windows`` by clock start
    (minutes since midnight, half-open: ``start_min <= start < end_min``).
    ``population`` is optional: without it every grade column is ``None``, and
    ``shared_features.grading`` is never imported.
    """
    bands = _bands()
    bands_json = json.dumps(bands, sort_keys=True, separators=(",", ":"))
    selected_windows = _filter_windows(windows, start_min, end_min)
    config_hash = _config_hash(interval, selected_windows, bands)
    derived_at = derived_at_utc or store.now_utc()
    built_at = datetime.now(timezone.utc).replace(microsecond=0)
    rows: list[dict[str, Any]] = []
    for day in _available_days(conn, instrument):
        day_rows = _rows_for_day(conn, instrument, day)
        day_open = _day_open(day_rows, selected_windows)
        for window in selected_windows:
            selected = [row for row in day_rows if _in_window(row[0], window)]
            unique = len({row[0] for row in selected})
            expected = _minute(window["end"]) - _minute(window["start"])
            volumes = [float(row[5]) for row in selected]
            metrics = segment_metrics(selected)
            net = metrics["net_points"]
            span = metrics["range_points"]
            path = metrics["path_points"]
            close = selected[-1][4] if selected else None
            status = (
                "COMPLETE" if len(selected) == expected and unique == expected
                else "MISSING" if not selected else "PARTIAL"
            )
            rows.append(
                {
                    "instrument": instrument,
                    "session_date": day,
                    "window_name": window["name"],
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
                    "net_points": net,
                    "range_points": span,
                    "path_points": path,
                    # PLAN §3: efficiency is signed net ÷ range; a zero range is
                    # blank, never 0 (segment_metrics itself returns |net|/range).
                    "efficiency": (
                        round(net / span, 4) if net is not None and span else None
                    ),
                    "path_efficiency": (
                        round(abs(net) / path, 4) if net is not None and path else None
                    ),
                    "close": close,
                    "day_open": day_open,
                    "direction": _direction(net),
                    "strength": _strength(net, bands),
                    "bands": bands_json,
                    "feature_version": feature_version,
                    "built_at_utc": built_at,
                    "source_tool": SOURCE_TOOL,
                    "tool_version": feature_version,
                    "config_hash": config_hash,
                    "derived_at_utc": derived_at,
                    **_blank_grades(),
                }
            )
    if population is not None:
        _apply_grades(rows, population)
    return rows


def build_all(conn: duckdb.DuckDBPyConnection, *, instrument: str = INSTRUMENT) -> dict[str, Any]:
    """Rebuild both intervals in ``global_processed`` and refresh the 30m view.

    NOT run by WP-1: this writes ``global_processed.duckdb``.
    """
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
        prog="python -m shared_features.features", description=__doc__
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
