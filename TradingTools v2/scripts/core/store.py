"""core.store — the ONLY writer for ``TradingTools/data/global_processed.duckdb``.

Restructure 2.0, Phase 1 (see ``Restructure 2.0/plans/PHASE1_IMPLEMENTATION_PLAN.md`` §1).

The five non-negotiable rules this module enforces:

1. **One writer.** No other module may open ``global_processed.duckdb`` for writing.
   Sections get read-only handles via :func:`readonly`.
2. **No table named after a section.** Grain is the tool and the date, never the
   section. A table called ``spike_0910`` would be a design leak.
3. **Every row carries provenance:** ``source_tool``, ``tool_version``,
   ``config_hash``, ``derived_at_utc``. Two sections disagreeing about a number
   must be traceable to the script that produced it.
4. **The DB is disposable.** It can be dropped and rebuilt from ``replaydata.duckdb``
   by re-running the runners. It is never the only copy of anything.
5. **No dual-write.** One writer, one direction. Never the same fact in JSON *and* the DB.

Hard boundaries: ``replaydata.duckdb`` is ETL-owned and is only ever opened read-only
(see :func:`core.parity`); this module never touches it. Times are UTC-only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Sequence

import duckdb

# ---------------------------------------------------------------------------
# Paths
#
#   <repo>/TradingTools/miniend/scripts/core/store.py
#   parents[0] = core            parents[1] = scripts
#   parents[2] = miniend         parents[3] = TradingTools   <- the data owner
#
# NOTE (measured 2026-11-16): the dispatch brief said ``parents[2]``. That resolves
# to ``TradingTools/miniend/data/global_processed.duckdb`` — one level too high.
# The binding target in plan §1 is ``TradingTools/data/global_processed.duckdb``,
# so the anchor is ``parents[3]`` and ``_assert_db_path()`` proves it.
# ---------------------------------------------------------------------------
# v2 layout: <repo>/TradingTools v2/scripts/core/store.py -> parents[2] is the
# v2 root ("TradingTools v2"); the data owner is <v2>/data/duckdb/ (the v1 tree
# TradingTools/ is GONE — never resolve through it).
# _assert_db_path() still proves the value ends .../data/duckdb/<file>.
TOOLS_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = TOOLS_ROOT / "data" / "duckdb" / "global_processed.duckdb"

INSTRUMENT_DEFAULT = "NQ"

# Disabled only inside selftest(), which points DB_PATH at a temp directory.
_PATH_CHECK = True

PROVENANCE_COLS: tuple[str, ...] = (
    "source_tool",
    "tool_version",
    "config_hash",
    "derived_at_utc",
)

#: ``(table, column)`` pairs where an EMPTY STRING is a value, not a missing key.
#:
#: ``section_findings.window_name`` is ``''`` for a session-level reading (every
#: section that measures a whole session writes one row per day) and a window
#: label for a window-grain reading (``shared_features`` measures the 15-window
#: 30m grid). Treating ``''`` as "caller forgot the key" would reject every
#: section but ``shared_features``.
_EMPTY_PK_ALLOWED: frozenset[tuple[str, str]] = frozenset(
    {("section_findings", "window_name")}
)

# A payload-bearing table = primary-key scalars + one JSON VARCHAR column.
# The plan's rule: "store the tool output as a JSON VARCHAR column plus the
# indexed scalar keys needed for their PK."


def _payload_table(
    pk_cols: Sequence[tuple[str, str]],
    extra: Sequence[tuple[str, str]] = (),
    json_col: str = "payload",
) -> list[tuple[str, str]]:
    return [(name, sql_type) for name, sql_type in list(pk_cols) + list(extra)] + [
        (json_col, "VARCHAR")  # JSON text; see _canonical_json
    ]


# ---------------------------------------------------------------------------
# Schema.  Grain and PK are copied verbatim from plan §1.  Column order matters
# only for readability; every table ends with the four provenance columns.
# ---------------------------------------------------------------------------
TABLES: dict[str, dict[str, Any]] = {
    "sessions": {
        "pk": ["instrument", "session_date"],
        "columns": [
            ("instrument", "VARCHAR"),
            ("session_date", "DATE"),
            ("usable", "BOOLEAN"),  # 07-31 / 08-05 / 08-11: 300 bars -> false
            ("bar_count", "INTEGER"),
            ("first_bucket", "TIMESTAMP_NS"),
            ("last_bucket", "TIMESTAMP_NS"),
            ("note", "VARCHAR"),
        ],
    },
    "window_catalog": {
        "pk": ["window_id"],
        "columns": [
            ("window_id", "VARCHAR"),
            ("instrument", "VARCHAR"),
            ("label", "VARCHAR"),
            ("start_hm", "VARCHAR"),
            ("end_hm", "VARCHAR"),
            ("start_min_utc", "INTEGER"),
            ("end_min_utc", "INTEGER"),
            ("half_open", "BOOLEAN"),  # [start, end) is the repo convention
            ("bar_count", "INTEGER"),
            ("description", "VARCHAR"),
        ],
    },
    # bars mirrors bars_1min exactly (all 26 columns measured from
    # pragma table_info('bars_1min') on 2026-11-16 -- the plan's "25 cols" is one
    # short), plus session_date for the plan's PK, plus provenance.
    "bars": {
        "pk": ["instrument", "session_date", "bucket"],
        "columns": [
            ("instrument", "VARCHAR"),
            ("bucket", "TIMESTAMP_NS"),
            ("session_date", "DATE"),
            ("open", "FLOAT"),
            ("high", "FLOAT"),
            ("low", "FLOAT"),
            ("close", "FLOAT"),
            ("volume", "INTEGER"),
            ("vwap", "FLOAT"),
            ("buy_volume", "INTEGER"),
            ("sell_volume", "INTEGER"),
            ("delta", "INTEGER"),
            ("cvd", "BIGINT"),
            ("trade_count", "INTEGER"),
            ("large_trade_count", "INTEGER"),
            ("large_trade_volume", "INTEGER"),
            ("max_trade_size", "INTEGER"),
            ("bid_price_0", "FLOAT"),
            ("ask_price_0", "FLOAT"),
            ("spread", "FLOAT"),
            ("spread_bps", "FLOAT"),
            ("weighted_mid", "FLOAT"),
            ("bid_depth_0_5", "INTEGER"),
            ("ask_depth_0_5", "INTEGER"),
            ("book_imbalance_0_5", "FLOAT"),
            ("liquidity_score_0_10", "INTEGER"),
            ("vwap_dev_bps", "FLOAT"),
        ],
    },
    "spike_events": {
        "pk": ["instrument", "session_date", "spike_id"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("session_date", "DATE"),
                ("spike_id", "VARCHAR"),
            ]
        ),
    },
    "spike_recurrence": {
        "pk": ["instrument", "window_id", "episode_id"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("window_id", "VARCHAR"),
                ("episode_id", "VARCHAR"),
            ]
        ),
    },
    "consumption": {
        "pk": ["instrument", "session_date", "event_id"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("session_date", "DATE"),
                ("event_id", "VARCHAR"),
            ]
        ),
    },
    "structure": {
        "pk": ["instrument", "session_date", "leg_id"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("session_date", "DATE"),
                ("leg_id", "VARCHAR"),
            ]
        ),
    },
    "trend": {
        "pk": ["instrument", "session_date", "hour"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("session_date", "DATE"),
                ("hour", "INTEGER"),
            ]
        ),
    },
    "volume_baseline": {
        "pk": ["instrument", "baseline_name", "session_date"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("baseline_name", "VARCHAR"),
                ("session_date", "DATE"),
            ]
        ),
    },
    "returns": {
        "pk": ["instrument", "session_date", "measure"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("session_date", "DATE"),
                ("measure", "VARCHAR"),
            ]
        ),
    },
    # The ONLY table a section writes.  Grain: one section's reading of one tool
    # on one date.  ``section_id`` also names the section's directory stem
    # ("12-1pm" -> 12-1pm_open) and is a column, never a table name.
    #
    # ``window_name`` is the optional SECOND grain, not decoration:
    #   * ''      -> a session-level reading; one row per day (every other section)
    #   * 'HH:MM_HH:MM' -> a window-level reading inside that day
    # ``shared_features`` measures the 15-window 30m grid, so it writes 15 rows a
    # day (255 over 17 days). Without ``window_name`` in the key, windows 2..15
    # of a day collide on (section_id, tool, session_date) -- measured 2026-11-22,
    # which is how this table ended up holding 1 of the 255 coverage rows.
    "section_findings": {
        "pk": ["section_id", "tool", "session_date", "window_name"],
        "columns": _payload_table(
            [
                ("section_id", "VARCHAR"),
                ("tool", "VARCHAR"),
                ("session_date", "DATE"),
                ("window_name", "VARCHAR"),
            ]
        ),
    },
    "market_features": {
        # NOTE: ``feature_version`` is part of the key on purpose. Without it a
        # ``market_features/2`` row upserts over the ``market_features_30m/1`` row
        # at the same (instrument, date, interval, window) -- measured 2026-11-22:
        # writing /2 silently collapsed /1 from 255 rows to 34. Two versions are
        # two different definitions of the same window and must coexist.
        "pk": ["instrument", "session_date", "interval", "window_start_utc", "feature_version"],
        "columns": _payload_table(
            [
                ("instrument", "VARCHAR"),
                ("session_date", "DATE"),
                ("interval", "VARCHAR"),
                ("window_start_utc", "TIMESTAMP"),
            ],
            extra=[
                ("window_end_utc", "TIMESTAMP"),
                ("resolution", "VARCHAR"),
                ("parent_regime", "VARCHAR"),
                ("volume_total", "DOUBLE"),
                ("volume_average", "DOUBLE"),
                ("bar_count", "INTEGER"),
                ("expected_bars", "INTEGER"),
                ("missing_bars", "INTEGER"),
                ("duplicate_bars", "INTEGER"),
                ("coverage_status", "VARCHAR"),
                ("net_points", "DOUBLE"),
                ("range_points", "DOUBLE"),
                ("path_points", "DOUBLE"),
                ("efficiency", "DOUBLE"),
                ("direction", "VARCHAR"),
                ("strength", "VARCHAR"),
                ("feature_version", "VARCHAR"),
                ("built_at_utc", "TIMESTAMP"),
                # --- market_features/2 columns (WP-1) ---
                # These are NULL for /1 rows and populated for /2. They must be
                # declared here or store.write_row raises ValueError on every /2
                # row -- measured 2026-11-22, which is why build_all could never
                # write /2 through the store and the migration wrote it by hand.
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
            ],
            json_col="bands",
        ),
    },
}


def _all_columns(table: str) -> list[tuple[str, str]]:
    return list(TABLES[table]["columns"]) + [(c, "VARCHAR") for c in PROVENANCE_COLS]


def _column_names(table: str) -> list[str]:
    return [name for name, _ in _all_columns(table)]


# ---------------------------------------------------------------------------
# Path / connection plumbing
# ---------------------------------------------------------------------------
def _assert_db_path(path: Path | None = None) -> Path:
    """Fail loud if the resolved path is not ``.../data/duckdb/*.duckdb``."""
    p = Path(path or DB_PATH)
    if not _PATH_CHECK:
        return p
    if p.parent.name != "duckdb" or p.parent.parent.name != "data":
        raise RuntimeError(
            f"DB_PATH resolved to {p} -- expected <v2>/data/duckdb/<file>.duckdb"
        )
    return p


def now_utc() -> str:
    """UTC timestamp literal used by every provenance row."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    """Open ``global_processed.duckdb``.  Read-only unless explicitly writing."""
    path = _assert_db_path()
    if read_only and not path.exists():
        raise FileNotFoundError(
            f"{path} does not exist -- run `python -m core.store --init` first"
        )
    return duckdb.connect(str(path), read_only=read_only)


@contextmanager
def readonly() -> Iterator[duckdb.DuckDBPyConnection]:
    """Read-only handle for sections and for :mod:`core.parity`."""
    con = connect(read_only=True)
    try:
        yield con
    finally:
        con.close()


# ---------------------------------------------------------------------------
# DDL
# ---------------------------------------------------------------------------
def _ddl(table: str) -> str:
    cols = ", ".join(f"{name} {sql_type}" for name, sql_type in _all_columns(table))
    pk = ", ".join(TABLES[table]["pk"])
    return f"CREATE TABLE IF NOT EXISTS {table} ({cols}, PRIMARY KEY ({pk}))"


# ---------------------------------------------------------------------------
# Table catalogue -- grain, PK, columns.  Copied from plan §1; the schema below
# is generated from :data:`TABLES`, so this comment is the human-readable twin.
#
#   sessions          grain 1 x date             PK (instrument, session_date)
#       instrument, session_date, usable, bar_count, first_bucket, last_bucket,
#       note, <provenance>
#       usable=false for 07-31 / 08-05 / 08-11 (300 bars) -> excluded, not missing.
#
#   window_catalog    grain 1 x named window     PK (window_id)
#       window_id, instrument, label, start_hm, end_hm, start_min_utc,
#       end_min_utc, half_open, bar_count, description, <provenance>
#       The only place a window exists. Populated by runners, never by hand.
#
#   bars              grain 1 min x date         PK (instrument, session_date, bucket)
#       Mirrors bars_1min column-for-column -- 26 measured columns: instrument,
#       bucket, open, high, low, close, volume, vwap, buy_volume, sell_volume,
#       delta, cvd, trade_count, large_trade_count, large_trade_volume,
#       max_trade_size, bid_price_0, ask_price_0, spread, spread_bps,
#       weighted_mid, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5,
#       liquidity_score_0_10, vwap_dev_bps -- plus session_date (for the PK) and
#       <provenance>. No re-shaping, no renamed column.
#
#   spike_events      grain 1 x spike x date     PK (instrument, session_date, spike_id)
#       instrument, session_date, spike_id, payload(JSON), <provenance>
#       written by spike_recurrence / spike_builder.
#
#   spike_recurrence  grain 1 x window x episode PK (instrument, window_id, episode_id)
#       instrument, window_id, episode_id, payload(JSON), <provenance>
#       written by spike_recurrence.find_recurring_windows.
#
#   consumption       grain 1 x event x date     PK (instrument, session_date, event_id)
#       instrument, session_date, event_id, payload(JSON), <provenance>
#       written by consumption.section_wipe.
#
#   structure         grain 1 x leg/box x date   PK (instrument, session_date, leg_id)
#       instrument, session_date, leg_id, payload(JSON), <provenance>
#       written by structure / smc_pyvsmc_package (pyvsmc boundary).
#
#   trend             grain 1 x hour x date      PK (instrument, session_date, hour)
#       instrument, session_date, hour(INT), payload(JSON), <provenance>
#       written by trend.
#
#   volume_baseline   grain 1 x baseline x date  PK (instrument, baseline_name, session_date)
#       instrument, baseline_name, session_date, payload(JSON), <provenance>
#       written by volume; replaces the thin market_features_30m.
#
#   returns           grain 1 x measure x date   PK (instrument, session_date, measure)
#       instrument, session_date, measure, payload(JSON), <provenance>
#       written by returns.
#
#   section_findings  grain 1 x section reading (x window)  PK (section_id, tool, session_date, window_name)
#       section_id, tool, session_date, window_name, payload(JSON), <provenance>
#       The ONLY table any section writes (through write_finding).
#       window_name = '' for a session-level reading; a window label for a
#       window-grain reading (shared_features: 15 windows x 17 days = 255 rows).
#
#   market_features   grain 1 x window x interval x date x feature_version  PK
#       (instrument, session_date, interval, window_start_utc, feature_version)
#       -- 30m + 1h rows, bands(JSON), written by shared_features/features; the
#       market_features_30m VIEW is its market_features_30m/1 slice.
#
# <provenance> = source_tool VARCHAR, tool_version VARCHAR, config_hash VARCHAR,
#                derived_at_utc VARCHAR (ISO-8601 UTC, seconds precision).
# ---------------------------------------------------------------------------
def init_db(con: duckdb.DuckDBPyConnection | None = None) -> list[str]:
    """Create every table in :data:`TABLES` if absent.  Idempotent.

    Returns the table names, in creation order.  Safe to call on an existing DB
    -- ``CREATE TABLE IF NOT EXISTS`` never alters a live table, so a schema
    change is a deliberate migration, not a side effect of a re-run.
    """
    own = con is None
    if own:
        _assert_db_path().parent.mkdir(parents=True, exist_ok=True)
        con = connect(read_only=False)
    try:
        for table in TABLES:
            con.execute(_ddl(table))
        return list(TABLES)
    finally:
        if own:
            con.close()


# ---------------------------------------------------------------------------
# Values
# ---------------------------------------------------------------------------
def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _norm_value(value: Any) -> Any:
    """Make a value JSON-serializable and re-insertable (UTC, no tz math)."""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, (bytes, bytearray)):
        return value.decode("utf-8", "replace")
    return value


def row_hash(table: str, row: dict[str, Any]) -> str:
    """Content hash of a row, ignoring ``derived_at_utc`` so re-runs are stable.

    ``row_hash`` itself is excluded too: it is derived from the rest of the row,
    so including it would make the digest uncomputable (and unstable).
    """
    body = {k: v for k, v in row.items() if k not in ("derived_at_utc", "row_hash")}
    blob = _canonical_json({"table": table, "row": body})
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _prepare_row(table: str, row: dict[str, Any]) -> dict[str, Any]:
    spec = TABLES[table]
    known = _column_names(table)
    unknown = sorted(set(row) - set(known))
    if unknown:
        raise ValueError(f"{table}: unknown column(s) {unknown}; known={known}")
    if table == "section_findings" and row.get("window_name") is None:
        # Absent ``window_name`` means a session-level reading, not a mistake.
        row = {**row, "window_name": ""}
    missing_pk = [
        c for c in spec["pk"]
        if row.get(c) is None
        or (row.get(c) == "" and (table, c) not in _EMPTY_PK_ALLOWED)
    ]
    if missing_pk:
        raise ValueError(f"{table}: missing primary-key value(s) {missing_pk}")

    prepared: dict[str, Any] = {}
    for name in known:
        value = row.get(name)
        if name == "payload" and isinstance(value, (dict, list)):
            value = _canonical_json(value)
        prepared[name] = value

    for col, default in (
        ("source_tool", "unknown"),
        ("tool_version", "unknown"),
        ("config_hash", ""),
    ):
        if prepared.get(col) is None:
            prepared[col] = default
    if prepared.get("derived_at_utc") is None:
        prepared["derived_at_utc"] = now_utc()
    return prepared


# ---------------------------------------------------------------------------
# Write side -- the only place that writes
# ---------------------------------------------------------------------------
def write_row(table: str, row: dict[str, Any]) -> str:
    """Upsert one row on the table's natural primary key.

    Idempotent by construction: the same input twice leaves exactly one row.
    Returns the content hash of the row (``derived_at_utc`` excluded), so a
    caller can assert a byte-identical re-run.
    """
    if table not in TABLES:
        raise ValueError(f"unknown table {table!r}; known={sorted(TABLES)}")
    prepared = _prepare_row(table, row)
    digest = row_hash(table, prepared)
    # Persist the digest instead of returning and discarding it: a stored hash is
    # what lets "what changed since the last run?" be a query rather than a diff.
    if "row_hash" in _column_names(table):
        prepared["row_hash"] = digest
    con = connect(read_only=False)
    try:
        _upsert(con, table, prepared)
    finally:
        con.close()
    return digest


def _upsert(con: duckdb.DuckDBPyConnection, table: str, row: dict[str, Any]) -> None:
    cols = _column_names(table)
    pk = TABLES[table]["pk"]
    values = [row.get(c) for c in cols]
    updates = ", ".join(f"{c} = excluded.{c}" for c in cols if c not in pk)
    placeholders = ", ".join("?" for _ in cols)
    sql = (
        f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({placeholders}) "
        f"ON CONFLICT ({', '.join(pk)}) DO UPDATE SET {updates}"
    )
    con.execute(sql, values)


def write_finding(
    section_id: str,
    tool: str,
    session_date: str,
    payload: Any,
    config_hash: str,
    source_tool: str,
    tool_version: str,
    derived_at_utc: str,
    window_name: str = "",
) -> str:
    """The section-facing write.  Touches ``section_findings`` and nothing else.

    ``window_name`` defaults to ``''`` -- the session-level grain every section
    but ``shared_features`` writes. A window-grain reader (the 15-window 30m
    grid) passes the window label so its rows key apart from each other.
    """
    return write_row(
        "section_findings",
        {
            "section_id": section_id,
            "tool": tool,
            "session_date": session_date,
            "window_name": window_name,
            "payload": payload,
            "config_hash": config_hash,
            "source_tool": source_tool,
            "tool_version": tool_version,
            "derived_at_utc": derived_at_utc,
        },
    )


def delete_rows(table: str, **filters: Any) -> int:
    """DELETE rows matching equality filters; return the number deleted.

    Filters use the SAME equality semantics as :func:`read_rows` (column = value).
    A filter set is REQUIRED -- a filterless call would wipe the table and is
    rejected on purpose.  Unknown tables / unknown filter columns raise, exactly
    like ``read_rows``, so a typo cannot silently delete the wrong thing.
    """
    if table not in TABLES:
        raise ValueError(f"unknown table {table!r}; known={sorted(TABLES)}")
    if not filters:
        raise ValueError(
            f"{table}: delete_rows requires at least one filter "
            "(a filterless delete would wipe the table)"
        )
    cols = _column_names(table)
    bad = sorted(set(filters) - set(cols))
    if bad:
        raise ValueError(f"{table}: unknown filter(s) {bad}; known={cols}")

    sql = f"DELETE FROM {table} WHERE " + " AND ".join(f"{c} = ?" for c in filters)
    con = connect(read_only=False)
    try:
        before = con.execute(
            f"SELECT count(*) FROM {table} WHERE " + " AND ".join(f"{c} = ?" for c in filters),
            list(filters.values()),
        ).fetchone()[0]
        con.execute(sql, list(filters.values()))
        return int(before)
    finally:
        con.close()


# ---------------------------------------------------------------------------
# Read side
# ---------------------------------------------------------------------------
def read_rows(table: str, **filters: Any) -> list[dict[str, Any]]:
    """Read rows as dicts.  Filters are equality matches on column names only."""
    if table not in TABLES:
        raise ValueError(f"unknown table {table!r}; known={sorted(TABLES)}")
    cols = _column_names(table)
    bad = sorted(set(filters) - set(cols))
    if bad:
        raise ValueError(f"{table}: unknown filter(s) {bad}; known={cols}")

    sql = f"SELECT {', '.join(cols)} FROM {table}"
    params: list[Any] = []
    if filters:
        sql += " WHERE " + " AND ".join(f"{c} = ?" for c in filters)
        params = list(filters.values())
    sql += " ORDER BY " + ", ".join(TABLES[table]["pk"])

    con = connect(read_only=True)
    try:
        rows = con.execute(sql, params).fetchall()
    finally:
        con.close()
    return [
        {col: _norm_value(value) for col, value in zip(cols, record)}
        for record in rows
    ]


def list_tables() -> list[str]:
    """Tables present in the live DB (empty list if the file is absent)."""
    if not _assert_db_path().exists():
        return []
    with readonly() as con:
        rows = con.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'main' ORDER BY table_name"
        ).fetchall()
    return [r[0] for r in rows]


def row_counts() -> dict[str, int]:
    if not _assert_db_path().exists():
        return {}
    with readonly() as con:
        return {
            table: con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            for table in TABLES
        }


# ---------------------------------------------------------------------------
# Self-test -- temp DB, exercise the PUBLIC API, never touch the real file
# ---------------------------------------------------------------------------
def selftest() -> int:
    """Create -> init -> write -> read back -> re-write -> assert count -> drop."""
    global DB_PATH, _PATH_CHECK
    original_path = DB_PATH
    tmp_dir = Path(tempfile.mkdtemp(prefix="gp_selftest_"))
    tmp_db = tmp_dir / "selftest.duckdb"

    row = {
        "instrument": "NQ",
        "session_date": "2026-09-15",
        "usable": True,
        "bar_count": 90,
        "note": "selftest",
        "source_tool": "core.store.selftest",
        "tool_version": "1",
        "config_hash": "selftest",
        "derived_at_utc": now_utc(),
    }
    payload = {"window": {"x0_min": 780, "x1_min": 870}, "n": [1, 2, 3]}

    try:
        DB_PATH = tmp_db
        _PATH_CHECK = False
        created = init_db()
        if len(created) != len(TABLES):
            raise AssertionError(f"init created {len(created)} of {len(TABLES)} tables")
        if list_tables() != sorted(TABLES):
            raise AssertionError(f"tables on disk {list_tables()} != {sorted(TABLES)}")
        init_db()  # idempotent: second init must not raise or duplicate

        h1 = write_row("sessions", row)
        got = read_rows("sessions", instrument="NQ", session_date="2026-09-15")
        if len(got) != 1:
            raise AssertionError(f"expected 1 row after first write, got {len(got)}")
        if got[0]["bar_count"] != 90 or got[0]["usable"] is not True:
            raise AssertionError(f"round-trip mismatch: {got[0]}")

        h2 = write_row("sessions", row)  # same input again
        if h1 != h2:
            raise AssertionError(f"row hash not stable: {h1} != {h2}")
        if len(read_rows("sessions")) != 1:
            raise AssertionError("second write duplicated a row (not idempotent)")

        f1 = write_finding(
            section_id="12-1pm_open",
            tool="events",
            session_date="2026-09-15",
            payload=payload,
            config_hash="selftest",
            source_tool="returns",
            tool_version="1",
            derived_at_utc=now_utc(),
        )
        stored = read_rows("section_findings")[0]["payload"]
        if json.loads(stored) != payload:
            raise AssertionError("section_findings payload did not round-trip")
        f2 = write_finding(
            section_id="12-1pm_open",
            tool="events",
            session_date="2026-09-15",
            payload=payload,
            config_hash="selftest",
            source_tool="returns",
            tool_version="1",
            derived_at_utc=now_utc(),
        )
        if f1 != f2 or len(read_rows("section_findings")) != 1:
            raise AssertionError("section_findings write is not idempotent")

        # provenance is materialised, not implicit
        if got[0]["source_tool"] != "core.store.selftest":
            raise AssertionError("provenance source_tool missing")

        with readonly() as con:
            n_bars = con.execute("SELECT count(*) FROM bars").fetchone()[0]
            if n_bars != 0:
                raise AssertionError("fresh DB should have 0 bar rows")

        # drop everything, then confirm it is gone
        con = connect(read_only=False)
        try:
            for table in TABLES:
                con.execute(f"DROP TABLE {table}")
        finally:
            con.close()
        if list_tables() != []:
            raise AssertionError("DROP TABLE did not clear the schema")

        print(
            f"SELFTEST PASS: {len(TABLES)} tables created, 2 rows written twice "
            f"(no duplicates), payload round-tripped, schema dropped; temp DB "
            f"removed"
        )
        return 0
    except Exception as exc:  # noqa: BLE001 - a selftest reports, never raises
        print(f"SELFTEST FAIL: {type(exc).__name__}: {exc}")
        return 1
    finally:
        DB_PATH = original_path
        _PATH_CHECK = True
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m core.store",
        description="The single writer for TradingTools/data/global_processed.duckdb",
    )
    parser.add_argument("--selftest", action="store_true", help="temp-DB self test")
    parser.add_argument("--init", action="store_true", help="create the real DB schema")
    parser.add_argument("--status", action="store_true", help="show tables + row counts")
    args = parser.parse_args(argv)

    if not (args.selftest or args.init or args.status):
        parser.print_help()
        return 2

    if args.selftest:
        return selftest()

    if args.init:
        created = init_db()
        print(f"INIT OK {_assert_db_path()} ({len(created)} tables)")
        return 0

    if not _assert_db_path().exists():
        print(f"STATUS: {_assert_db_path()} does not exist (run --init)")
        return 1
    try:
        counts = row_counts()
    except Exception as exc:  # noqa: BLE001 - a locked DB is an expected condition
        # Measured 2026-11-16: DuckDB refuses even read_only=True while a writer holds
        # the file, which turned a read-only status check into a traceback mid-audit.
        print(f"STATUS UNAVAILABLE: {_assert_db_path()} is locked ({type(exc).__name__}).")
        print("  Another process is writing it (a migration or a section gate). Retry")
        print("  after it finishes, or copy the .duckdb file and inspect the copy.")
        return 3
    print(f"STATUS {_assert_db_path()}")
    for table, n in counts.items():
        print(f"  {table}: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
