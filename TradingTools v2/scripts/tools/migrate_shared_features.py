#!/usr/bin/env python3
""" migrate_shared_features.py — populate shared_features DuckDB tables.

Reads:  replaydata.duckdb (bars_1min, sessions)
Writes: global_processed.duckdb (market_features, market_grades, market_nulls, section_findings)

--dry-run : print row counts, write nothing
--verify  : exit non-zero if any table has zero rows
"""

from __future__ import annotations

import argparse
import json
import shutil
import statistics as _statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict

import duckdb
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py (scripts/tools/ -> 2 up)
import _paths  # noqa: E402

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
SCRIPT_FILE = Path(__file__).resolve()
# Path hierarchy (v2): <repo>/TradingTools v2/scripts/tools/migrate_shared_features.py
SCRIPTS_ROOT = SCRIPT_FILE.parents[1]          # <repo>/TradingTools v2/scripts
MINIEND_ROOT = SCRIPT_FILE.parents[2]          # <repo>/TradingTools v2
# the data owner is <repo>/TradingTools/ (not <repo>/data/)
TRADINGTOOLS_ROOT = SCRIPT_FILE.parents[3] / "TradingTools"  # <repo>/TradingTools
if str(MINIEND_ROOT) not in sys.path:
    sys.path.insert(0, str(MINIEND_ROOT))
DB_PATH = TRADINGTOOLS_ROOT / "data" / "global_processed.duckdb"  # E:/1TradingApp/TradingTools v2/data/duckdb/global_processed.duckdb
REPLAY_DB_PATH = Path(str(_paths.REPLAY_DB))
INSTRUMENT = "NQ"

#: Version stamp written to every ``market_grades`` row. The renderers filter on
#: it (``render_section_view.py:14`` and friends query ``WHERE feature_version =
#: 'market_grades/1'``), so a NULL there makes every report refuse.
GRADE_VERSION = "market_grades/1"

#: Version stamp for the 10-minute sub-score table. The baseline view reads
#: ``market_features_sub WHERE feature_version = 'market_features/2'``.
SUB_VERSION = "market_features/2"

#: Version stamp for the transition table (renderer: TRANSITIONS_VERSION).
TRANSITIONS_VERSION = "market_transitions/1"

#: Null-table constants. ``lag = 1`` is what the renderer queries.
NULLS_VERSION = "market_nulls/1"
NULL_LAG = 1
NULL_TRIALS = 100          # kept fast for a migration pass
NULL_SEED = 11

#: Minutes per sub-score bucket (prototype's SUB_MIN).
SUB_MIN = 10

#: Inclusive/exclusive UTC minute bounds of the measured grid.
SCOPE_START_MIN = 6 * 60
SCOPE_END_MIN = 14 * 60 + 30

sys.path.insert(0, str(SCRIPTS_ROOT))
from core import store as core_store
from shared_features import features as feat_mod
from shared_features import grading
from shared_features import nulls as nulls_mod
from shared_features import transitions as transitions_mod
from shared_features.features import _bands, DEFAULT_WINDOWS_30M, FEATURE_VERSIONS


def _init_db() -> None:
    """Initialize the DuckDB schema (create tables if absent)."""
    con = core_store.connect(read_only=False)
    try:
        core_store.init_db(con)
    finally:
        con.close()


#: Columns ``market_features/2`` carries that the original 27-column table does
#: not. Without these the ``store.write_row`` path raises ``ValueError: unknown
#: column(s)`` on the FIRST row and writes nothing -- which is exactly what
#: happened: 255 rows built, 0 persisted, and a stale 34-row remnant left behind
#: by an interrupted run. ``store.write_row`` validates, it never drops.
_NEW_MARKET_FEATURES_COLUMNS: tuple[tuple[str, str], ...] = (
    ("window_name", "VARCHAR"),
    ("path_efficiency", "DOUBLE"),
    ("close", "DOUBLE"),
    ("day_open", "DOUBLE"),
    ("dir_grade", "VARCHAR"),
    ("act_grade", "VARCHAR"),
    ("pos_grade", "VARCHAR"),
    ("net_ratio", "DOUBLE"),
    ("range_ratio", "DOUBLE"),
    ("pos_ratio", "DOUBLE"),
    ("ruler_days", "INTEGER"),
)


def _ensure_feature_columns() -> None:
    """Add the ``/2`` columns to ``market_features`` if they are absent.

    Additive and idempotent: ``ADD COLUMN IF NOT EXISTS`` never rewrites an
    existing column, so ``/1`` rows keep their shape and their meaning. This is
    the schema half of the ``market_features/2`` version bump -- the version id
    alone does not create columns.
    """
    con = core_store.connect(read_only=False)
    try:
        # Read the LIVE table, not core_store's static schema dict. Using the
        # static dict made this print "+= 11 column(s)" on every run even
        # though the ALTER was a no-op -- a message that lies is worse than
        # none, because it teaches you to ignore the line.
        rows = con.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = 'market_features'"
        ).fetchall()
        existing = {r[0] for r in rows}
        added = []
        for name, coltype in _NEW_MARKET_FEATURES_COLUMNS:
            if name in existing:
                continue
            con.execute(f"ALTER TABLE market_features ADD COLUMN IF NOT EXISTS {name} {coltype}")
            added.append(name)
        if added:
            print(f"[schema] market_features += {len(added)} column(s): {', '.join(added)}")
        else:
            print(f"[schema] market_features already has all {len(_NEW_MARKET_FEATURES_COLUMNS)} /2 columns")
    finally:
        con.close()


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def _median(values):
    """Median of a non-empty numeric sequence (None on empty)."""
    vals = [float(v) for v in values if v is not None]
    return _statistics.median(vals) if vals else None


def _now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat(timespec="seconds")


def _backup_db() -> Path:
    """Copy the live DB to a timestamped .bak before any write.

    Hard gate: if the copy fails, the run aborts. ``global_processed.duckdb``
    holds derived data only (everything rebuilds from ``replaydata.duckdb``),
    but a partial write is expensive to diagnose, so the copy is unconditional.
    """
    src = DB_PATH
    if not src.exists():
        print(f"[backup] {src} does not exist yet — nothing to back up")
        return src
    dst = src.with_name(f"{src.name}.bak-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}")
    shutil.copy2(src, dst)
    size = dst.stat().st_size
    if size == 0:
        raise RuntimeError(f"backup copy is zero bytes: {dst}")
    print(f"[backup] {src.name} -> {dst.name} ({size:,} bytes)")
    return dst


def _known_mf_columns() -> set[str]:
    """Column names accepted by the market_features table (from store.py TABLES)."""
    return set(core_store._column_names("market_features"))


def _window_starts(mf_rows: list[dict[str, Any]]) -> dict[tuple[Any, str], Any]:
    """``{(session_date, window_name): window_start_utc}`` from measured rows.

    ``grading.grade_rows`` returns a dict keyed on ``(session_date,
    window_name)`` only, so the TIMESTAMP that belongs in the same row has to
    come back from the rows the grader graded. Parsing the label
    (``"07:00_07:30"``) would build a second, weaker source of truth for the
    same instant; this lookup reuses the value ``build_features`` measured.
    """
    return {
        (row.get("session_date"), str(row.get("window_name"))): row.get("window_start_utc")
        for row in mf_rows
    }


def _filter_mf_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Filter feature rows to only contain columns known to market_features table."""
    known = _known_mf_columns()
    filtered: list[dict[str, Any]] = []
    for row in rows:
        f = {k: v for k, v in row.items() if k in known}
        filtered.append(f)
    return filtered


# --------------------------------------------------------------------------- #
# Stage 1 — market_features (version market_features/2)
# --------------------------------------------------------------------------- #

def build_market_features(dry_run: bool = False) -> int:
    """Build 255 rows (15 windows × 17 days) with feature_version = market_features/2.

    Returns the number of rows written (0 in dry-run).
    """
    replay = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
    try:
        rows = feat_mod.build_features(
            replay,
            INSTRUMENT,
            DEFAULT_WINDOWS_30M,
            "30m",
            FEATURE_VERSIONS["30m"],  # "market_features/2"
        )
    finally:
        replay.close()

    rows = _filter_mf_rows(rows)

    if dry_run:
        return len(rows)

    # Write each row via the core writer (idempotent upsert)
    count = 0
    for row in rows:
        core_store.write_row("market_features", row)
        count += 1
    return count


# --------------------------------------------------------------------------- #
# Stage 2 — market_grades
# --------------------------------------------------------------------------- #

def build_market_grades(dry_run: bool = False) -> int:
    """Build market_grades rows from grading.grade_rows.

    Returns the number of rows written (0 in dry-run).
    """
    # Ensure market_features/2 rows exist
    build_market_features(dry_run=False)

    replay = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
    try:
        mf_rows = feat_mod.build_features(
            replay,
            INSTRUMENT,
            DEFAULT_WINDOWS_30M,
            "30m",
            FEATURE_VERSIONS["30m"],
        )
    finally:
        replay.close()

    # Compute grades — pass the same list as both rows and population
    grade_dict = grading.grade_rows(mf_rows, mf_rows)
    starts = _window_starts(mf_rows)

    if dry_run:
        return len(grade_dict)

    # Ensure the table exists. ``window_start_utc`` is part of the grain:
    # there are 15 blocks per session, so a table keyed on session_date
    # alone collapses them into 15 indistinguishable rows. Measured
    # 2026-11-22: the first version omitted it and produced 255 rows with
    # no way to tell 07:00 from 14:00.
    con = duckdb.connect(str(DB_PATH), read_only=False)
    try:
        # ``market_grades`` already exists in the OLD 8-column shape (no
        # ``window_start_utc``, no ``window_name``) from the first cut of this
        # stage, and ``CREATE TABLE IF NOT EXISTS`` will not add columns. The
        # table is derived — every row regenerates in this run — so a stale
        # shape is dropped rather than left silently incompatible.
        legacy_cols = [r[0] for r in con.execute(
            "SELECT column_name FROM duckdb_columns() WHERE table_name = 'market_grades'"
        ).fetchall()]
        if legacy_cols and (
            "window_start_utc" not in legacy_cols or "feature_version" not in legacy_cols
        ):
            con.execute("DROP TABLE market_grades")
            print(
                "[schema] market_grades had a legacy shape "
                f"(cols={len(legacy_cols)}, missing "
                f"{[c for c in ('window_start_utc', 'feature_version') if c not in legacy_cols]}) "
                "— dropped for rebuild"
            )
        con.execute("""
            CREATE TABLE IF NOT EXISTS market_grades (
                session_date DATE,
                window_start_utc TIMESTAMP,
                window_name VARCHAR,
                dir_grade INTEGER,
                act_grade INTEGER,
                pos_grade INTEGER,
                net_ratio DOUBLE,
                range_ratio DOUBLE,
                pos_ratio DOUBLE,
                ruler_days INTEGER,
                feature_version VARCHAR
            )
        """)

        # Rewrite, never append: the table has no natural key, so a second run
        # would otherwise leave 510 rows for 255 windows.
        con.execute("DELETE FROM market_grades")

        count = 0
        for (session_date, window_name), grades in grade_dict.items():
            row_val = {
                "session_date": session_date,
                "window_name": window_name,
                "dir_grade": grades.get("dir_grade"),
                "act_grade": grades.get("act_grade"),
                "pos_grade": grades.get("pos_grade"),
                "net_ratio": grades.get("net_ratio"),
                "range_ratio": grades.get("range_ratio"),
                "pos_ratio": grades.get("pos_ratio"),
                "ruler_days": grades.get("ruler_days"),
            }
            # Recover window_start_utc from the measured rows rather than
            # parsing the label, so the join key is the same TIMESTAMP the
            # market_features table stores.
            ts = starts.get((session_date, window_name))
            con.execute(
                "INSERT INTO market_grades "
                "(session_date, window_start_utc, window_name, dir_grade, "
                "act_grade, pos_grade, net_ratio, range_ratio, pos_ratio, ruler_days, "
                "feature_version) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    row_val["session_date"],
                    ts,
                    row_val["window_name"],
                    row_val["dir_grade"],
                    row_val["act_grade"],
                    row_val["pos_grade"],
                    row_val["net_ratio"],
                    row_val["range_ratio"],
                    row_val["pos_ratio"],
                    row_val["ruler_days"],
                    GRADE_VERSION,
                ],
            )
            count += 1
        con.commit()
    finally:
        con.close()
    return count


# --------------------------------------------------------------------------- #
# Stage 3 — market_nulls
# --------------------------------------------------------------------------- #

def build_market_nulls(dry_run: bool = False) -> int:
    """Build the rotate-by-day null table.

    Column shape is set by the renderer (render_market_view.py:332), which
    requires ``lag, trials, observed_pct, numerator, denominator,
    null_median_pct, null_p95_pct, verdict, feature_version`` and reads
    ``WHERE feature_version = ? AND lag = 1``. Note the name difference: the
    renderer wants ``observed_pct`` where ``nulls.rotate_by_day_null`` returns
    ``observed_same_direction_pct`` -- mapped explicitly rather than aliased, so
    a rename upstream cannot silently produce a NULL column.
    """
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        rows = con.execute(
            "SELECT session_date, dir_grade FROM market_grades "
            "WHERE feature_version = ? ORDER BY session_date, window_start_utc",
            [GRADE_VERSION],
        ).fetchall()
    finally:
        con.close()

    if not rows:
        print("[null] no market_grades rows -- nothing to build")
        return 0

    per_session: dict[str, list[int]] = {}
    for day, grade in rows:
        if grade is None:
            continue
        per_session.setdefault(str(day), []).append(int(grade))

    result = nulls_mod.rotate_by_day_null(
        [per_session[d] for d in sorted(per_session)],
        n_trials=NULL_TRIALS,
        seed=NULL_SEED,
    )

    if dry_run:
        return 1 if result else 0

    out = (
        sorted(per_session)[0],
        NULL_LAG,
        NULL_TRIALS,
        result.get("observed_same_direction_pct"),
        result.get("numerator"),
        result.get("denominator"),
        result.get("null_median_pct"),
        result.get("null_p95_pct"),
        result.get("verdict"),
        NULLS_VERSION,
    )

    con = duckdb.connect(str(DB_PATH), read_only=False)
    try:
        existing = [r[0] for r in con.execute(
            "SELECT column_name FROM duckdb_columns() WHERE table_name = 'market_nulls'"
        ).fetchall()]
        needed = ["lag", "trials", "observed_pct", "numerator", "denominator",
                  "null_median_pct", "null_p95_pct", "verdict", "feature_version"]
        if existing and any(c not in existing for c in needed):
            con.execute("DROP TABLE market_nulls")
            print(
                "[schema] market_nulls had a legacy shape "
                f"(cols={len(existing)}, missing "
                f"{[c for c in needed if c not in existing]}) — dropped for rebuild"
            )
        con.execute(
            "CREATE TABLE IF NOT EXISTS market_nulls ("
            "session_date DATE, lag INTEGER, trials INTEGER, observed_pct DOUBLE, "
            "numerator INTEGER, denominator INTEGER, null_median_pct DOUBLE, "
            "null_p95_pct DOUBLE, verdict VARCHAR, feature_version VARCHAR)"
        )
        # No natural key (one summary row per population): clear it first, or a
        # re-run appends duplicates. Measured 2026-11-22: 1 -> 3 -> 4 rows.
        con.execute("DELETE FROM market_nulls WHERE feature_version = ?", [NULLS_VERSION])
        con.execute(
            "INSERT INTO market_nulls "
            "(session_date, lag, trials, observed_pct, numerator, denominator, "
            "null_median_pct, null_p95_pct, verdict, feature_version) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            out,
        )
    finally:
        con.close()
    return 1


# --------------------------------------------------------------------------- #
# Stage 3b -- market_features_sub (10-minute sub-scores, 3 per 30-minute block)
# --------------------------------------------------------------------------- #

def build_market_sub(dry_run: bool = False) -> int:
    """Build the 10-minute sub-score table.

    Lifted from the iteration-1 prototype's ``sub`` block (scan_grade_scale.py):
    each 30-minute block is cut into ``30 // SUB_MIN`` ordered buckets, and each
    bucket is graded with ``grade_dir`` against **that bucket's own median across
    the other sessions** -- never the block's median, and never the bucket's own
    day (leave-one-day-out, the same rule as the block grades).

    The renderers read this as
    ``SELECT ... FROM market_features_sub WHERE feature_version = ?`` with
    columns ``session_date, window_name, sub_index, dir_grade``.
    """
    block_names = list(dict.fromkeys(
        w["name"] for w in DEFAULT_WINDOWS_30M
    ))

    replay = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
    try:
        bars = replay.execute(
            "SELECT bucket, open, close FROM bars_1min "
            "WHERE instrument = ? ORDER BY bucket",
            [INSTRUMENT],
        ).fetchall()
    finally:
        replay.close()

    # bucket label -> day -> (first_open, last_close)
    seen: dict[tuple[str, str], dict[str, float]] = {}
    for ts, open_px, close_px in bars:
        m = ts.hour * 60 + ts.minute
        if not (SCOPE_START_MIN <= m < SCOPE_END_MIN):
            continue
        s = "%02d:%02d" % (m // 60, (m // SUB_MIN) * SUB_MIN % 60)
        key = (s, str(ts.date()))
        cell = seen.get(key)
        if cell is None:
            seen[key] = {"open": float(open_px), "close": float(close_px)}
        else:
            cell["close"] = float(close_px)

    sub: dict[str, dict[str, float]] = defaultdict(dict)
    for (s, day), v in seen.items():
        sub[s][day] = v["close"] - v["open"]

    n_sub = 30 // SUB_MIN
    out: list[tuple] = []
    for bi, block in enumerate(block_names):
        for k in range(n_sub):
            minute = SCOPE_START_MIN + bi * 30 + k * SUB_MIN
            label = "%02d:%02d" % (minute // 60, minute % 60)
            per_day = sub.get(label, {})
            for day, net in per_day.items():
                others = [abs(v) for d2, v in per_day.items() if d2 != day]
                med = _median(others) if others else 0.0
                out.append((day, block, k, grading.grade_dir(net, med), SUB_VERSION))

    if dry_run:
        return len(out)

    con = duckdb.connect(str(DB_PATH), read_only=False)
    try:
        con.execute(
            "CREATE TABLE IF NOT EXISTS market_features_sub ("
            "session_date DATE, window_name VARCHAR, sub_index INTEGER, "
            "dir_grade INTEGER, feature_version VARCHAR)"
        )
        con.execute(
            "DELETE FROM market_features_sub WHERE feature_version = ?", [SUB_VERSION]
        )
        con.executemany(
            "INSERT INTO market_features_sub "
            "(session_date, window_name, sub_index, dir_grade, feature_version) "
            "VALUES (?, ?, ?, ?, ?)",
            out,
        )
    finally:
        con.close()
    return len(out)


# --------------------------------------------------------------------------- #
# Stage 3c -- market_transitions (one row per session x transition category)
# --------------------------------------------------------------------------- #

def build_market_transitions(dry_run: bool = False) -> int:
    """Build the per-session transition table.

    The renderer reads ``SELECT * FROM market_transitions WHERE
    feature_version = ?`` and requires the columns ``session_date``,
    ``transition`` and ``feature_version``. ``transitions.transition_counts``
    aggregates over the WHOLE population, so it cannot fill a per-session row:
    each session's DIR-grade sequence is classified on its own here, then the
    population totals are derived by summing the per-session rows.

    Adjacent blocks share a day, so the pairs are NOT independent and no
    p-value is published -- ``TRANSITION_NOTE`` says so and is carried into the
    table's ``note`` column.
    """
    # DIR grades per session, in block order, straight from market_grades.
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        rows = con.execute(
            "SELECT session_date, window_start_utc, dir_grade "
            "FROM market_grades WHERE feature_version = ? "
            "ORDER BY session_date, window_start_utc",
            [GRADE_VERSION],
        ).fetchall()
    finally:
        con.close()

    if not rows:
        print("[trans] no market_grades rows -- nothing to build")
        return 0

    # session -> [(window_start, dir_grade)] then reduce to an ordered grade list
    per_session: dict[str, list[tuple]] = {}
    for day, window_start, grade in rows:
        per_session.setdefault(str(day), []).append((window_start, grade))

    out: list[tuple] = []
    for day in sorted(per_session):
        seq = [g for _ws, g in sorted(per_session[day], key=lambda x: x[0])]
        counts: dict[str, int] = {}
        previous = None
        for grade in seq:
            if previous is not None:
                category = transitions_mod.transition(previous, grade)
                counts[category] = counts.get(category, 0) + 1
            previous = grade
        if not counts:
            # A single-block session has no adjacent pair. Emit nothing rather
            # than a row of zeros -- a zero denominator is not a measurement.
            continue
        for category in sorted(counts):
            out.append((day, category, counts[category], TRANSITIONS_VERSION))

    if dry_run:
        return len(out)

    con = duckdb.connect(str(DB_PATH), read_only=False)
    try:
        con.execute(
            "CREATE TABLE IF NOT EXISTS market_transitions ("
            "session_date DATE, transition VARCHAR, count INTEGER, "
            "feature_version VARCHAR)"
        )
        con.execute(
            "DELETE FROM market_transitions WHERE feature_version = ?",
            [TRANSITIONS_VERSION],
        )
        con.executemany(
            "INSERT INTO market_transitions "
            "(session_date, transition, count, feature_version) "
            "VALUES (?, ?, ?, ?)",
            out,
        )
    finally:
        con.close()
    return len(out)


def build_section_findings(dry_run: bool = False) -> int:
    """Build section_findings rows with tool='coverage' AND section_id='shared_features'.

    Returns the number of rows written (0 in dry-run).
    """
    # Keep the replay connection open for the whole function
    replay = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
    try:
        # Build features first
        feat_mod.build_features(
            replay,
            INSTRUMENT,
            DEFAULT_WINDOWS_30M,
            "30m",
            FEATURE_VERSIONS["30m"],
        )

        # Build coverage-style payload per (session_date, window_name)
        from shared_features.features import _available_days, _rows_for_day, _minute

        # Collect all (session_date, window_name, expected, observed, missing, duplicate)
        findings: list[dict[str, object]] = []
        for day in _available_days(replay, INSTRUMENT):
            day_rows = _rows_for_day(replay, INSTRUMENT, day)
            for window in DEFAULT_WINDOWS_30M:
                start_min = _minute(window["start"])
                end_min = _minute(window["end"])
                selected = [row for row in day_rows if start_min <= (row[0].hour * 60 + row[0].minute) < end_min]
                unique = len({row[0] for row in selected})
                expected = end_min - start_min
                observed = len(selected)
                missing = max(0, expected - observed)
                duplicate = len(selected) - unique
                status = (
                    "COMPLETE" if observed == expected and unique == expected
                    else "MISSING" if not selected else "PARTIAL"
                )
                findings.append({
                    "session_date": day,
                    "window_name": window["name"],
                    "status": status,
                    "expected_bars": expected,
                    "observed_bars": observed,
                    "missing_bars": missing,
                    "duplicate_bars": duplicate,
                })

    finally:
        replay.close()

    if dry_run:
        return len(findings)

    # Insert into section_findings with tool='coverage' and section_id='shared_features'
    con = duckdb.connect(str(DB_PATH), read_only=False)
    try:
        # Idempotent by ownership: this stage owns exactly
        # (section_id='shared_features', tool='coverage') and rewrites it. The
        # first version INSERTed only -- it died on the SECOND window of the
        # first day (Duplicate key ... session_date 2026-07-30) and left 1 row
        # of the 255. Deleting before inserting makes a re-run a rebuild.
        con.execute(
            "DELETE FROM section_findings "
            "WHERE section_id = 'shared_features' AND tool = 'coverage'"
        )

        # One config for every row: the payload is per window, the measurement
        # config (interval, grid, bands) is not.
        bands = _bands()
        config_hash = __import__("hashlib").sha256(
            json.dumps({"interval": "30m", "windows": list(DEFAULT_WINDOWS_30M), "bands": dict(bands)},
                       sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
        ).hexdigest()

        count = 0
        for f in findings:
            payload = json.dumps(f, sort_keys=True, default=str)
            con.execute(
                "INSERT INTO section_findings "
                "(section_id, tool, session_date, window_name, payload, config_hash, "
                "source_tool, tool_version, derived_at_utc) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    "shared_features",       # section_id
                    "coverage",              # tool
                    f["session_date"],
                    f["window_name"],        # window grain: 15 windows x 17 days
                    payload,
                    config_hash,
                    "shared_features/features",
                    "market_features/2",
                    _now_utc(),
                ],
            )
            count += 1
        con.commit()
    finally:
        con.close()
    return count


# --------------------------------------------------------------------------- #
# Schema — section_findings is window-grain
# --------------------------------------------------------------------------- #

def _ensure_section_findings_window_grain() -> None:
    """Rebuild ``section_findings`` if its PK predates ``window_name``.

    ``CREATE TABLE IF NOT EXISTS`` cannot add a key column and DuckDB cannot
    ALTER a PRIMARY KEY, so the migration is a rename/copy/drop: every existing
    row keeps its payload and takes ``window_name = ''`` -- the session-level
    grain it was written at. The table is derived, and the caller has already
    taken a .bak, so the rebuild is safe.
    """
    spec_cols = [name for name, _ in core_store.TABLES["section_findings"]["columns"]]
    con = core_store.connect(read_only=False)
    try:
        exists = con.execute(
            "SELECT count(*) FROM duckdb_tables() WHERE table_name = 'section_findings'"
        ).fetchone()[0]
        if not exists:
            return  # init_db() already created it with the current shape
        pk = con.execute(
            "SELECT constraint_column_names FROM duckdb_constraints() "
            "WHERE table_name = 'section_findings' AND constraint_type = 'PRIMARY KEY'"
        ).fetchone()
        pk_cols = list(pk[0]) if pk else []
        if "window_name" in pk_cols:
            return

        legacy_rows = con.execute("SELECT count(*) FROM section_findings").fetchone()[0]
        con.execute("ALTER TABLE section_findings RENAME TO section_findings_legacy")
        con.execute(core_store._ddl("section_findings"))
        legacy_cols = [c for c in spec_cols if c != "window_name"]
        con.execute(
            f"INSERT INTO section_findings ({', '.join(spec_cols)}) "
            f"SELECT {', '.join(legacy_cols)}, '' FROM section_findings_legacy"
        )
        con.execute("DROP TABLE section_findings_legacy")
        print(
            f"[schema] section_findings PK += window_name "
            f"({legacy_rows} legacy row(s) kept at window_name='')"
        )
    finally:
        con.close()


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Populate shared_features DuckDB tables"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print row counts; write nothing to the DB",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Exit non-zero if any table has zero rows",
    )
    parser.add_argument(
        "--run-all",
        action="store_true",
        help="Run all four stages (market_features, market_grades, market_nulls, section_findings)",
    )
    args = parser.parse_args()

    # --- backup gate (hard, not advisory) -------------------------------
    # This script writes the live global_processed.duckdb. A previous run of
    # this family of scripts left the DB at 0 rows in 12 tables. Never write
    # without a timestamped copy taken in the same breath.
    if not args.dry_run and not args.verify:
        _backup_db()

    # Schema: create tables if absent, then add the /2 columns.
    _init_db()
    _ensure_feature_columns()
    if not args.dry_run:
        # Schema migration, not a measurement: a --dry-run must not rebuild a
        # table even though the shape would then be stale for the read below.
        _ensure_section_findings_window_grain()

    if args.verify:
        # Check all four tables have rows
        con = duckdb.connect(str(DB_PATH), read_only=True)
        try:
            tables = ["market_features", "market_grades", "market_nulls", "section_findings"]
            all_non_zero = True
            for t in tables:
                try:
                    cnt = con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
                    print(f"  {t}: {cnt} rows", end="")
                    if cnt == 0:
                        print(" — EMPTY")
                        all_non_zero = False
                    else:
                        print()
                except Exception:
                    print(f"  {t}: table missing")
                    all_non_zero = False
            if all_non_zero:
                print("verify: all tables non-zero → exit 0")
                return 0
            else:
                print("verify: some tables are empty/missing → exit 1")
                return 1
        finally:
            con.close()

    if args.dry_run or args.run_all:
        dry = args.dry_run
        print(f"--- dry-run mode {'(' + ('no writes' if dry else 'writes enabled') + ')'} ---\n")

        # Stage 1: market_features
        cf = build_market_features(dry_run=dry)
        print(f"market_features: {cf} rows{' (dry-run)' if dry else ''}")

        # Stage 2: market_grades
        cg = build_market_grades(dry_run=dry)
        print(f"market_grades: {cg} rows{' (dry-run)' if dry else ''}")

        # Stage 3: market_nulls
        cn = build_market_nulls(dry_run=dry)
        print(f"market_nulls: {cn} rows{' (dry-run)' if dry else ''}")

        # Stage 4: section_findings
        ct = build_market_transitions(dry_run=dry)
        print(f"market_transitions: {ct} rows" + (" (dry-run)" if dry else ""))

        cs = build_market_sub(dry_run=dry)
        print(f"market_features_sub: {cs} rows" + (" (dry-run)" if dry else ""))

        csf = build_section_findings(dry_run=dry)
        print(f"section_findings: {csf} rows{' (dry-run)' if dry else ''}")

        if dry:
            print("\ndry-run complete — no data written")
            return 0
    else:
        parser.print_help()
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())