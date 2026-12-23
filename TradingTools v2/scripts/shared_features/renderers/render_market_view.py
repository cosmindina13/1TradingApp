"""render_market_view.py -- the market-wide grader view, read from DuckDB only.

Absorbs ``30min_map_prototype/render_grade_scale_report.py`` (which wrote
``reports/grade_scale.md`` from ``findings/grade_scale.json``). That JSON path is
retired in WP-7; this renderer replaces it and reads the DB tables instead.

READ-ONLY. Every connection is ``duckdb.connect(path, read_only=True)``. No
metric is recomputed from bars: every number printed here is an aggregate
(mean, median, count, share) of a stored column in ``market_grades``,
``market_features`` (/2), ``market_transitions`` or ``market_nulls``.
Aggregating stored rows is the renderer's job; re-measuring a bar window is not.

UNCITED BY DESIGN. This is the market-wide view: a ruler, not an oracle. No
section cites it, and none may, until a claim built on it survives a null model.
Section-owned numbers live in ``reports/section_view.md`` and
``reports/baseline_view.md``; merging them here would publish an uncited grader
as section evidence, which is the exact thing the firewall prevents.

NEVER HAND-EDIT THE GENERATED .md. Edit this file and re-run:

    python shared_features/renderers/render_market_view.py
    python shared_features/renderers/render_market_view.py --focus 2026-09-15
    python shared_features/renderers/render_market_view.py --db fixture.duckdb --out out.md

A missing table, a missing column, or no rows at the declared ``feature_version``
prints ONE ``[refuse]`` line to stdout and exits 2 without writing the report.
``market_features_sub`` is the only optional input: without it the worked example
drops its sub-score table and everything else still renders (exit 0).
"""
from __future__ import annotations

import json

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent            # .../shared_features/renderers
SCRIPTS = HERE.parents[1]                          # .../miniend/scripts

#: Steps are 30 minutes; a section window is a whole number of them.
STEP_MINUTES = 30

#: Canonical per-section window registry (never restated here).
REGISTRY = SCRIPTS / "charttools" / "sections" / "registry.json"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import argparse
import math
import statistics as st
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from shared_features import grading
from shared.measurements import summary_stats  # noqa: E402

GLOBAL_DB = SCRIPTS.parents[0] / "data" / "duckdb" / "global_processed.duckdb"  # v2: <v2>/data/duckdb/
OUT = HERE.parent / "reports" / "market_view.md"

FEATURES_VERSION = "market_features/2"
GRADES_VERSION = "market_grades/1"
TRANSITIONS_VERSION = "market_transitions/1"
NULLS_VERSION = "market_nulls/1"
SUB_VERSION = "market_features/2"
OWNER = "WP-8"

DASH = "\u2014"
#: multiplication sign, hoisted out of f-string expressions (Python 3.11
#: forbids a backslash inside `{}`).
TIMES = "\u00d7"                                    # em dash: cannot be stated

#: The one and only p-value statement. It is emitted ONCE, right after the
#: transitions table. The prototype duplicated it in the generated report
#: (``30min_map_prototype/reports/grade_scale.md:134``); this string is the fix.
P_VALUE_NOTE = (
    "**No p-value is published for this table:** adjacent blocks share a "
    "session, so the pairs are not independent observations."
)

TRANSITION_ORDER = ("REVERSAL", "DIE", "BUILD", "UNCHANGED", "DECEL", "ACCEL")

TRANSITION_MEANING = {
    "REVERSAL": "sign flipped \u2014 direction turned around",
    "DIE": "signed \u2192 0, the move expired",
    "BUILD": "0 \u2192 signed, direction appeared",
    "UNCHANGED": "same signed score, magnitude held",
    "DECEL": "same sign, smaller magnitude \u2014 slowing",
    "ACCEL": "same sign, bigger magnitude \u2014 strengthening",
}


class _Refuse(Exception):
    """One refusal reason. ``main`` prints it as a single ``[refuse]`` line."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


# ------------------------------------------------------------------ formatting
def _num(value: Any, fmt: str = "{:.1f}") -> str:
    """Format a stored number, or an em dash when it cannot be stated."""
    if value is None:
        return DASH
    try:
        number = float(value)
    except (TypeError, ValueError):
        return DASH
    if not math.isfinite(number):
        return DASH
    return fmt.format(number)


def _int(value: Any) -> str:
    if value is None:
        return DASH
    try:
        return str(int(value))
    except (TypeError, ValueError):
        return DASH


def _mark(grade: Any) -> str:
    """+3 -> '+++', 0 -> '0', -3 -> '\u2212\u2212\u2212'."""
    if grade is None:
        return DASH
    try:
        value = int(grade)
    except (TypeError, ValueError):
        return DASH
    if value > 0:
        return "+" * value
    if value < 0:
        return "\u2212" * (-value)
    return "0"


def _bar(value: float, widest: float, width: int = 10) -> str:
    if widest is None or widest <= 0:
        return ""
    return "#" * round(max(0.0, min(1.0, value / widest)) * width)


def _rate(numerator: Any, denominator: Any) -> str:
    """'51.3% (61/119)'; a zero or absent denominator is a blank, never 0.0%."""
    if denominator in (None, 0):
        return DASH
    try:
        num = int(numerator)
        den = int(denominator)
    except (TypeError, ValueError):
        return DASH
    if not den:
        return DASH
    return f"{100.0 * num / den:.1f}% ({num}/{den})"


def _share(count: Any, total: Any) -> str:
    """'58/187 (31.0%)'; a zero denominator is a blank."""
    if total in (None, 0):
        return DASH
    try:
        num = int(count)
        den = int(total)
    except (TypeError, ValueError):
        return DASH
    if not den:
        return DASH
    return f"{num}/{den} ({100.0 * num / den:.1f}%)"


def _pct(value: Any) -> str:
    return _num(value, "{:.1f}%")


# ------------------------------------------------------------------ db helpers
def _connect(path: Path):
    try:
        import duckdb
    except Exception as exc:                        # pragma: no cover - env issue
        raise _Refuse(
            f"--db {path}: duckdb unavailable ({type(exc).__name__})"
        ) from None
    try:
        return duckdb.connect(str(path), read_only=True)
    except Exception as exc:
        raise _Refuse(f"--db {path}: cannot open ({type(exc).__name__})") from None


def _table_columns(conn, table: str) -> set[str]:
    try:
        found = conn.execute(
            "SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
            [table],
        ).fetchone()[0]
    except Exception as exc:
        raise _Refuse(f"{table}: cannot read catalog ({type(exc).__name__})") from None
    if not found:
        raise _Refuse(f"{table}: table missing (owner {OWNER})")
    try:
        return {
            row[0]
            for row in conn.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_name = ?",
                [table],
            ).fetchall()
        }
    except Exception as exc:
        raise _Refuse(f"{table}: cannot read catalog ({type(exc).__name__})") from None


def _optional_columns(conn, table: str) -> set[str] | None:
    """Column set for an OPTIONAL table; ``None`` when the table is absent."""
    try:
        found = conn.execute(
            "SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
            [table],
        ).fetchone()[0]
    except Exception:
        return None
    if not found:
        return None
    return _table_columns(conn, table)


def _need(table: str, columns: set[str], required: list[str] | tuple[str, ...]) -> None:
    for name in required:
        if name not in columns:
            raise _Refuse(f"{table}: column `{name}` missing (owner {OWNER})")


def _fetch(conn, table: str, sql: str, params: list[Any] | None = None):
    try:
        cursor = conn.execute(sql, list(params or []))
        names = [description[0] for description in cursor.description]
        return [dict(zip(names, row)) for row in cursor.fetchall()]
    except Exception as exc:
        detail = " ".join(str(exc).split())
        raise _Refuse(f"{table}: cannot read ({type(exc).__name__}: {detail})") from None


# -------------------------------------------------------------- row identities
def _day(value: Any) -> str:
    """'2026-09-15' from a date, a timestamp, or a string of either."""
    if value is None:
        return ""
    return str(value)[:10]


def _stamp(value: Any) -> str:
    return "" if value is None else str(value)


def _hhmm(value: Any) -> str | None:
    if value is None:
        return None
    if hasattr(value, "strftime"):
        return value.strftime("%H:%M")
    text = str(value)
    if len(text) >= 16 and text[13] == ":":
        return text[11:16]
    return None


def _name_start_minutes(name: str) -> int | None:
    head = name.split("_")[0]
    hours, _, minutes = head.partition(":")
    if hours.isdigit() and minutes.isdigit():
        return int(hours) * 60 + int(minutes)
    return None


def _start_minutes(row: dict[str, Any]) -> int | None:
    stamp = row.get("window_start_utc")
    if hasattr(stamp, "hour") and hasattr(stamp, "minute"):
        return int(stamp.hour) * 60 + int(stamp.minute)
    parsed = _hhmm(stamp)
    if parsed is not None:
        return _name_start_minutes(parsed)
    return None


def _feature_block_name(row: dict[str, Any], columns: set[str]) -> str:
    """Use ``window_name``; otherwise derive ``HH:MM_HH:MM`` (identity, not a metric)."""
    name = row.get("window_name")
    if "window_name" in columns and name not in (None, ""):
        return str(name)
    start = row.get("window_start_utc")
    end = row.get("window_end_utc")
    start_text, end_text = _hhmm(start), _hhmm(end)
    if start_text is None or end_text is None:
        raise _Refuse(
            f"market_features: window identity missing on a {FEATURES_VERSION} row "
            f"(owner {OWNER})"
        )
    return f"{start_text}_{end_text}"


def _ladder(rungs) -> str:
    """Render a published rung tuple without retyping any rung value."""
    return ", ".join(f"\u2265{cut:g}\u00d7 \u2192 {grade}" for cut, grade in rungs)


def _rung_span(rungs, *, from_zero: bool) -> str:
    top = max(grade for _cut, grade in rungs)
    return f"0\u2026{top}" if from_zero else f"\u2212{top}\u2026+{top}"


# ------------------------------------------------------------------ rendering
#: The six time-window sections, in clock order. Derived from the registry
#: rather than hardcoded, so registering a seventh section makes it appear in
#: the all-sections table without editing this file.
def _registry_sections() -> tuple[str, ...]:
    try:
        payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
        names = list((payload.get("sections") or {}).keys())
    except Exception:  # noqa: BLE001 - an unreadable registry yields none
        return ()
    return tuple(names)


SECTIONS: tuple[str, ...] = _registry_sections()

def _build(db: Path, focus_arg: str | None) -> str:
    conn = _connect(db)
    try:
        return _render(conn, focus_arg)
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _render(conn, focus_arg: str | None) -> str:
    # --- required tables, in declared order ------------------------------
    grade_columns = _table_columns(conn, "market_grades")
    _need("market_grades", grade_columns, [
        "session_date", "dir_grade", "act_grade", "pos_grade", "net_ratio",
        "range_ratio", "pos_ratio", "ruler_days", "feature_version",
    ])
    if not ({"window_name", "window_start_utc"} & grade_columns):
        raise _Refuse(
            f"market_grades: column `window_name` (or `window_start_utc`) missing "
            f"(owner {OWNER})"
        )

    transition_columns = _table_columns(conn, "market_transitions")
    _need("market_transitions", transition_columns, [
        "session_date", "transition", "feature_version",
    ])

    null_columns = _table_columns(conn, "market_nulls")
    _need("market_nulls", null_columns, [
        "lag", "trials", "observed_pct", "numerator", "denominator",
        "null_median_pct", "null_p95_pct", "verdict", "feature_version",
    ])

    feature_columns = _table_columns(conn, "market_features")
    _need("market_features", feature_columns, [
        "session_date", "net_points", "range_points", "path_points",
        "efficiency", "feature_version",
    ])
    if "window_name" not in feature_columns:
        _need("market_features", feature_columns, ["window_start_utc", "window_end_utc"])

    # --- required rows at the declared versions ---------------------------
    grade_rows = _fetch(
        conn, "market_grades",
        "SELECT * FROM market_grades WHERE feature_version = ?", [GRADES_VERSION])
    if not grade_rows:
        raise _Refuse(f"market_grades: no rows at {GRADES_VERSION} (owner {OWNER})")

    feature_rows = _fetch(
        conn, "market_features",
        "SELECT * FROM market_features WHERE feature_version = ?", [FEATURES_VERSION])
    if not feature_rows:
        raise _Refuse(f"market_features: no rows at {FEATURES_VERSION} (owner {OWNER})")

    if "instrument" in feature_columns:
        instruments = sorted({
            str(row["instrument"]) for row in feature_rows
            if row.get("instrument") is not None
        })
        if len(instruments) > 1:
            raise _Refuse(
                f"market_features: {len(instruments)} instruments at "
                f"{FEATURES_VERSION} ({', '.join(instruments)}) \u2014 the view is "
                f"per-instrument (owner {OWNER})"
            )

    transition_rows = _fetch(
        conn, "market_transitions",
        "SELECT * FROM market_transitions WHERE feature_version = ?",
        [TRANSITIONS_VERSION])
    if not transition_rows:
        raise _Refuse(
            f"market_transitions: no rows at {TRANSITIONS_VERSION} (owner {OWNER})")

    null_rows = _fetch(
        conn, "market_nulls",
        "SELECT * FROM market_nulls WHERE feature_version = ? AND lag = 1 "
        "ORDER BY trials DESC", [NULLS_VERSION])
    if not null_rows:
        raise _Refuse(f"market_nulls: no rows at lag = 1 (owner {OWNER})")
    null_row = null_rows[0]

    # --- optional worked-example enrichment -------------------------------
    sub_columns = _optional_columns(conn, "market_features_sub")
    sub_rows: list[dict[str, Any]] = []
    if sub_columns is None:
        print(f"[skip] worked example: market_features_sub: table missing "
              f"(owner {OWNER})")
    else:
        missing = [
            name for name in ("session_date", "sub_index", "dir_grade",
                              "feature_version")
            if name not in sub_columns
        ]
        if not ({"window_name", "window_start_utc"} & sub_columns):
            missing.append("window_name or window_start_utc")
        if missing:
            print(f"[skip] worked example: market_features_sub: column "
                  f"`{missing[0]}` missing (owner {OWNER})")
            sub_columns = None
        else:
            sub_rows = _fetch(
                conn, "market_features_sub",
                "SELECT * FROM market_features_sub WHERE feature_version = ?",
                [SUB_VERSION])
            if not sub_rows:
                print(f"[skip] worked example: market_features_sub: no rows at "
                      f"{SUB_VERSION} (owner {OWNER})")

    # --- the grid, in clock order ----------------------------------------
    block_order: dict[str, int] = {}
    feature_by_name: dict[tuple[str, str], dict[str, Any]] = {}
    feature_by_start: dict[tuple[str, str], str] = {}
    for row in feature_rows:
        day = _day(row.get("session_date"))
        name = _feature_block_name(row, feature_columns)
        feature_by_name.setdefault((day, name), row)
        start = _stamp(row.get("window_start_utc"))
        if start:
            feature_by_start.setdefault((day, start), name)
        if name not in block_order:
            minutes = _start_minutes(row)
            if minutes is None:
                minutes = _name_start_minutes(name)
            block_order[name] = minutes if minutes is not None else 10 ** 6
    blocks = sorted(block_order, key=lambda name: (block_order[name], name))
    block_names = set(blocks)

    # --- population medians (aggregates of stored columns) ----------------
    net_abs: dict[str, list[float]] = defaultdict(list)
    range_values: dict[str, list[float]] = defaultdict(list)
    for row in feature_rows:
        name = _feature_block_name(row, feature_columns)
        if row.get("net_points") is not None:
            net_abs[name].append(abs(float(row["net_points"])))
        if row.get("range_points") is not None:
            range_values[name].append(float(row["range_points"]))
    med_net = {
        name: (st.median(net_abs[name]) if net_abs[name] else None)
        for name in blocks
    }
    med_range = {
        name: (st.median(range_values[name]) if range_values[name] else None)
        for name in blocks
    }

    # --- graded block-days ------------------------------------------------
    graded: list[dict[str, Any]] = []
    grade_by: dict[tuple[str, str], dict[str, Any]] = {}
    for row in grade_rows:
        day = _day(row.get("session_date"))
        block = None
        if "window_name" in grade_columns and row.get("window_name") not in (None, ""):
            candidate = str(row["window_name"])
            if candidate in block_names:
                block = candidate
        if block is None and row.get("window_start_utc") is not None:
            block = feature_by_start.get((day, _stamp(row["window_start_utc"])))
        if block is None:
            continue
        enriched = dict(row)
        enriched["_day"] = day
        enriched["_block"] = block
        graded.append(enriched)
        grade_by[(day, block)] = enriched

    feature_days = {_day(row.get("session_date")) for row in feature_rows}
    grade_days = {_day(row.get("session_date")) for row in grade_rows}
    sessions = sorted(feature_days & grade_days)
    n = len(sessions)
    block_days = len(graded)

    ruler_counter = Counter(
        int(row["ruler_days"]) for row in grade_rows
        if row.get("ruler_days") is not None
    )
    ruler_days = ruler_counter.most_common(1)[0][0] if ruler_counter else None

    # --- continuation from the stored null --------------------------------
    observed_cell = _rate(null_row.get("numerator"), null_row.get("denominator"))

    # --- transitions -------------------------------------------------------
    # Each row is (session_date, transition, count): ``count`` is how many times
    # that transition occurred in that session. Counting ROWS instead reported
    # 93 (sessions-with-category) as if it were 93 pairs -- the real denominator
    # is 238 (17 sessions x 14 adjacent pairs).
    transition_counts: Counter[str] = Counter()
    for row in transition_rows:
        weight = row.get("count")
        transition_counts[str(row.get("transition"))] += (
            int(weight) if weight is not None else 1)
    transition_total = sum(transition_counts.values())
    transition_days = {_day(row.get("session_date")) for row in transition_rows}

    # --- worked example day -----------------------------------------------
    focus = focus_arg[:10] if focus_arg else (sessions[-1] if sessions else "")
    focus_blocks = [
        block for block in blocks if (focus, block) in feature_by_name
    ]
    subs_by_block: dict[str, list[tuple[int, Any]]] = defaultdict(list)
    for row in sub_rows:
        if _day(row.get("session_date")) != focus:
            continue
        block = None
        if "window_name" in sub_columns and row.get("window_name") not in (None, ""):
            candidate = str(row["window_name"])
            if candidate in block_names:
                block = candidate
        if block is None and row.get("window_start_utc") is not None:
            block = feature_by_start.get((focus, _stamp(row["window_start_utc"])))
        if block is None:
            continue
        try:
            index = int(row.get("sub_index"))
        except (TypeError, ValueError):
            continue
        subs_by_block[block].append((index, row.get("dir_grade")))
    for block in subs_by_block:
        subs_by_block[block].sort(key=lambda pair: pair[0])

    # ======================================================================
    # The report
    # ======================================================================
    lines: list[str] = []
    add = lines.append

    add("# Market view \u2014 three axes, calibrated per clock block")
    add("")
    add("> **A ruler, not an oracle.** This is the market-wide grader view: it "
        "standardises 30-minute blocks so they can be compared, and it claims "
        "no section. It is **uncited by design** \u2014 no section cites it, and "
        "none may, until a claim built on it survives a null model. The rungs "
        "below are a *ladder*, not a tuned truth.")
    add("")

    grid = f"{blocks[0]} \u2026 {blocks[-1]}" if blocks else DASH
    add(f"`bars_1min` \u2192 grid **{grid} UTC** \u00b7 **{n} sessions** \u00b7 "
        f"**{len(blocks)} blocks/day** \u00b7 **{block_days} block-days** \u00b7 "
        f"each session scored by a ruler built from **{_int(ruler_days)} other "
        f"sessions** \u00b7 generated by `render_market_view.py`, never "
        f"hand-edited.")

    # --- what it answers ---------------------------------------------------
    verdict_text = str(null_row.get("verdict") or "").strip()
    if verdict_text:
        continuation_head = f"**{verdict_text[0].upper()}{verdict_text[1:]}.**"
    else:
        continuation_head = f"**{DASH}**"
    add("")
    add("## What it answers")
    add("")
    add("| question | answer |")
    add("|---|---|")
    add("| Does one clock block dominate the scale? | **No.** Calibration is "
        "per clock block, so no block owns the ruler. |")
    add("| Can a quiet section still be seen? | **Yes.** `POS` is "
        "session-relative and denominated in the block's own median range, so "
        "quiet-and-displaced is not read as flat. |")
    add("| Is `ACT` free of direction? | **Yes.** It uses range only, so a "
        "fight with no direction scores high on activity and ~0 on direction. |")
    add("| Do the three axes collapse into one score? | **No.** They are never "
        "summed, and `path` / `efficiency` stay raw. |")
    add(f"| Does one block predict the next? | {continuation_head} "
        f"{observed_cell} same direction; null median "
        f"{_pct(null_row.get('null_median_pct'))}, p95 "
        f"{_pct(null_row.get('null_p95_pct'))} \u2014 the rotate-by-day null is "
        f"the bar. |")
    add("")
    add("**The grader is a ruler, not an oracle.** It standardises sections so "
        "they can be compared. The tempo hypothesis inherited from iteration 1 "
        "is **still not supported** \u2014 measuring the blocks better did not "
        "create a continuation edge.")

    # --- grade spread / saturation -----------------------------------------
    spread = grading.grade_spread(graded)
    problems = grading.saturation_problems(spread)
    for problem in problems:
        print(f"[warn] render_market_view: {problem}")

    add("")
    add("### Grade spread \u2014 the saturation check that caught a real bug")
    add("")
    add("| axis | range used | distinct values | verdict |")
    add("|---|---:|---:|---|")
    for axis in ("dir", "act", "pos"):
        entry = spread.get(axis) or {}
        low, high = entry.get("min"), entry.get("max")
        distinct = entry.get("distinct", 0)
        if low is None or high is None:
            used = DASH
            verdict = "**TOO NARROW**"
        else:
            used = f"{_mark(low)} \u2026 {_mark(high)}"
            verdict = "spreads" if (int(high) - int(low)) >= 2 else "**TOO NARROW**"
        add(f"| `{axis.upper()}` | {used} | {_int(distinct)} | {verdict} |")
    add("")
    if problems:
        for problem in problems:
            add(f"Saturation: {problem} \u2014 read it as secondary.")
    else:
        add("Saturation: no axis below 3 distinct values.")
    add("")
    add("`POS` previously read `\u2212\u2212\u2212` on **every block of the worked "
        "day** \u2014 confident, saturated, and carrying zero information. It was "
        "comparing each close against the *absolute* cross-day median price, so "
        "any day trading away from the sample pinned the whole column. It is "
        "now measured against the session's own opening level. **A saturated "
        "axis is worse than no axis, because it looks like data.**")

    # --- the three axes -----------------------------------------------------
    add("")
    add("## 1. The three axes")
    add("")
    add("| axis | range | what it measures |")
    add("|---|---|---|")
    add(f"| `DIR` | {_rung_span(grading.RUNGS, from_zero=False)} | **which way** "
        f"\u2014 net points vs that block's own median \\|net\\| |")
    add(f"| `ACT` | {_rung_span(grading.ACT_RUNGS, from_zero=True)} | **how much "
        f"fight** \u2014 high-low range vs that block's own median range |")
    add(f"| `POS` | {_rung_span(grading.POS_RUNGS, from_zero=False)} | **where it "
        f"ended** \u2014 close vs the session's own open, in units of that block's "
        f"own median range |")
    add("| `path` | raw | **sum of per-bar (high \u2212 low)** \u2014 the "
        "project's `path_points` contract. A clean trend vs a fight that nets "
        "flat |")
    add("| `efficiency` | raw | net \u00f7 range, and \\|net\\| \u00f7 path |")
    add("")
    add("**They are never summed.** A block can be quiet *and* displaced, or "
        "loud with no direction. Fusing the axes destroys precisely the "
        "distinction this tool exists to draw, and `path` exists to keep the "
        "difference between \"moved 50pt in a straight line\" and \"wrestled "
        "415pt of bar-ranges and finished where it started\".")
    add("")
    add(f"Rungs are a **ladder, not calibration**: `DIR` {_ladder(grading.RUNGS)}; "
        f"`ACT` {_ladder(grading.ACT_RUNGS)}; `POS` {_ladder(grading.POS_RUNGS)}.")
    add("")
    add(f"Sub-scores are **{grading.SUB_MIN}-minute** buckets \u2014 "
        f"{30 // grading.SUB_MIN} ordered readings per 30-minute block. Chosen "
        f"because most blocks contain few distinct movements; a 5-minute grid "
        f"graded noise rather than structure.")

    # --- population ---------------------------------------------------------
    add("")
    add("## 2. Population")
    add("")
    add("| item | value |")
    add("|---|---|")
    add(f"| **valid denominator** | **{n}** |")
    add(f"| blocks per day | {len(blocks)} |")
    add(f"| block-days | {block_days} |")
    add(f"| ruler days per session | {_int(ruler_days)} (leave-one-day-out) |")
    add("")
    add("The calendar days absent from this sample are **overnight-rollover "
        "days** with no intraday session \u2014 see `shared_features/README.md`. "
        "They are **not missing data** and must never be reported as such.")
    add("")
    add("Every session is scored with medians from the other sessions only. The "
        "first version excluded only the focus day from its own ruler, which "
        "left the other sessions graded by a ruler they helped draw.")

    # --- per-block calibration ---------------------------------------------
    add("")
    add("## 3. Per-block calibration \u2014 the actual ruler")
    add("")
    add(f"Population medians across all {n} valid sessions (this is the "
        f"*published* table; each session is individually scored against a "
        f"leave-one-out version of it).")
    add("")
    add("| block | med \\|net\\| | med range | movement rank | vs widest range |")
    add("|---|---:|---:|---:|---|")
    ranked = sorted(
        (name for name in blocks if med_net[name] is not None),
        key=lambda name: med_net[name],
        reverse=True,
    )
    rank = {name: index + 1 for index, name in enumerate(ranked)}
    widest = max(
        (value for value in med_range.values() if value is not None),
        default=0.0,
    )
    for block in blocks:
        add(f"| {block} | {_num(med_net[block])} | {_num(med_range[block])} | "
            f"{_int(rank.get(block))} | "
            f"{_bar(med_range[block] or 0.0, widest)} |")
    add("")
    if ranked:
        low_block = ranked[-1]
        high_block = ranked[0]
        low_value = med_net[low_block] or 0.0
        high_value = med_net[high_block] or 0.0
        if low_value > 0:
            ratio = high_value / low_value
            add(f"Typical movement varies **{ratio:.2f}\u00d7** across the grid "
                f"({low_block} {low_value:.1f}pt \u2192 {high_block} "
                f"{high_value:.1f}pt). One shared points cut would call "
                f"{low_block} permanently quiet and {high_block} permanently "
                f"loud. **That is the \"one section owns the scale\" failure, "
                f"measured rather than assumed.**")
        else:
            add(f"Typical movement is widest at **{high_block}** "
                f"({high_value:.1f}pt median \\|net\\|); the quietest block's "
                f"median is {DASH}, so no ratio is stated. **A shared points cut "
                f"would call these blocks permanently quiet and permanently "
                f"loud \u2014 the \"one section owns the scale\" failure.**")
    add("")
    add("**Median price level is not the ruler.** Price drifts across this "
        "six-hour window \u2014 that is the day trending, not busyness. Grading "
        "on price would call 07:00 loud because NQ happened to sit higher "
        "there. Movement, not level, sets the scale.")

    # --- transitions --------------------------------------------------------
    add("")
    add("## 4. Transitions \u2014 the relationship measure")
    add("")
    if transition_total:
        add(f"Over **{transition_total} block-to-block pairs** across "
            f"{len(transition_days)} sessions.")
    else:
        add("No block-to-block pairs are stored.")
    add("")
    add("| transition | count | share | meaning |")
    add("|---|---:|---:|---|")
    for key in TRANSITION_ORDER:
        count = transition_counts.get(key, 0)
        add(f"| `{key}` | {count} | {_share(count, transition_total)} | "
            f"{TRANSITION_MEANING[key]} |")
    extra = {
        key: count for key, count in transition_counts.items()
        if key not in TRANSITION_MEANING
    }
    if extra:
        extra_total = sum(extra.values())
        add(f"| `other` | {extra_total} | {_share(extra_total, transition_total)} "
            f"| unclassified labels: {', '.join(sorted(extra))} |")
    add("")
    add(P_VALUE_NOTE)
    add("")
    add("Two probe bugs were fixed to get these categories honest: equal "
        "scores must read `UNCHANGED` (+3 \u2192 +3 is not `ACCEL`), and a sign "
        "flip must read `REVERSAL` (\u22121 \u2192 +2 is not `DECEL`). Both first "
        "versions were confidently wrong in exactly the direction that would "
        "have inflated a signal.")

    # --- continuation -------------------------------------------------------
    add("")
    add("## 5. Continuation \u2014 still no edge")
    add("")
    add("| lag-1 same direction | value |")
    add("|---|---|")
    add(f"| observed | **{observed_cell}** |")
    add(f"| null median | {_pct(null_row.get('null_median_pct'))} |")
    add(f"| null p95 | {_pct(null_row.get('null_p95_pct'))} |")
    add(f"| verdict | {str(null_row.get('verdict') or DASH)} |")
    add("")
    add("The null **rotates each day's grade sequence** by a random non-zero "
        "offset, keeping within-day autocorrelation and the day's overall "
        "direction while destroying block-to-block alignment. The bar is "
        "**50%**, not 0% \u2014 a trending day makes neighbours agree for boring "
        "reasons.")
    add("")
    add("Iteration 1 measured the same question with a cruder score and found "
        "no tempo either. A better ruler and better nulls changed the number, "
        "not the answer: **there is still no continuation edge.**")

    # --- worked example -----------------------------------------------------
    add("")
    add(f"## 6. Worked example \u2014 {focus or DASH}")
    add("")
    if not focus or focus not in sessions:
        add(f"**{focus or DASH} is not in the measured sample.** No block rows "
            f"are printed for it.")
    elif not focus_blocks:
        add(f"**{focus} has no stored block rows** in `market_features` at "
            f"{FEATURES_VERSION}. Nothing is invented here.")
    else:
        add(f"Scored with a ruler built from the other {_int(ruler_days)} "
            f"sessions \u2014 {focus} never contributed to its own ruler.")
        add("")
        add("| block | net | range | **path** | eff | **DIR** | **ACT** | "
            "**POS** | net ratio | range ratio | pos ratio |")
        add("|---|---:|---:|---:|---:|:---:|:---:|:---:|---:|---:|---:|")
        pos_ratios: list[float] = []
        for block in focus_blocks:
            feature = feature_by_name.get((focus, block)) or {}
            graded_row = grade_by.get((focus, block)) or {}
            pos_ratio = graded_row.get("pos_ratio")
            if pos_ratio is not None:
                try:
                    pos_ratios.append(float(pos_ratio))
                except (TypeError, ValueError):
                    pass
            add(f"| {block} | {_num(feature.get('net_points'), '{:+.1f}')} | "
                f"{_num(feature.get('range_points'))} | "
                f"{_num(feature.get('path_points'))} | "
                f"{_num(feature.get('efficiency'), '{:+.2f}')} | "
                f"**{_mark(graded_row.get('dir_grade'))}** | "
                f"**{_int(graded_row.get('act_grade'))}** | "
                f"**{_mark(graded_row.get('pos_grade'))}** | "
                f"{_num(graded_row.get('net_ratio'), '{:+.2f}' + TIMES)} | "
                f"{_num(graded_row.get('range_ratio'), '{:.2f}' + TIMES)} | "
                f"{_num(graded_row.get('pos_ratio'), '{:+.2f}' + TIMES)} |")
        add("")
        if pos_ratios:
            add(f"**`POS` now spreads instead of saturating.** The `pos_ratio` "
                f"column runs from {min(pos_ratios):+.2f}\u00d7 to "
                f"{max(pos_ratios):+.2f}\u00d7 across the day's blocks \u2014 that "
                f"spread is the information the saturated version destroyed.")
            add("")

        if sub_columns is None:
            add(f"Sub-scores are not shown: the `market_features_sub` input is "
                f"unavailable (owner {OWNER}). The block table above is "
                f"complete without them.")
        elif not subs_by_block:
            add(f"Sub-scores are not shown: `market_features_sub` has no rows "
                f"for {focus}.")
        else:
            add(f"### The {grading.SUB_MIN}-minute sub-scores")
            add("")
            add("| block | DIR | " + f"{grading.SUB_MIN}-min scores | "
                "start | end | mean |")
            add("|---|:---:|---|---:|---:|---:|")
            rendered = 0
            for block in focus_blocks:
                pairs = [
                    (index, value) for index, value in subs_by_block.get(block, [])
                    if value is not None
                ]
                if not pairs:
                    continue
                grades = [int(value) for _index, value in pairs]
                mean = st.mean(grades)
                add(f"| {block} | **{_mark((grade_by.get((focus, block)) or {}).get('dir_grade'))}** | "
                    f"{' '.join(str(value) for value in grades)} | "
                    f"{grades[0]:+d} | {grades[-1]:+d} | {mean:+.2f} |")
                rendered += 1
            add("")
            if rendered:
                add("The ordered sub-scores exist because a single net number "
                    "hides the path. Reading start against end is a re-slice of "
                    "the stored ordered grades, never a new bar measurement.")

    # --- limits -------------------------------------------------------------
    add("")
    # --- 7. All six sections side by side --------------------------------
    # Absorbs the old render_section_view.py Table A, generalised from one
    # section to every section. The windows come from registry.json, never a
    # literal, so a new section appears here the moment it is registered.
    add("")
    add("## 7. All sections \u2014 the same ruler, side by side")
    add("")
    add("Every section's own 30m windows, measured by the same measurer and "
        "graded by the same per-block ruler. This is the table that replaced "
        "`render_section_view.py`: one row per **section**, not per run.")
    add("")
    add("| section | windows | n | net pts mean | range pts mean | path pts mean "
        "| efficiency mean | vol mean | direction mix | act mix |")
    add("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")

    section_summary: list[tuple[str, int, int]] = []
    for section in SECTIONS:
        try:
            s_windows = section_windows(section)
        except Exception:  # noqa: BLE001 - an unregistered section is skipped
            continue
        names = {str(w["name"]) for w in s_windows}
        rows = [
            r for r in feature_rows
            if _feature_block_name(r, feature_columns) in names
        ]
        if not rows:
            continue
        # ``graded`` rows carry ``_block`` (the resolved block name) -- use it
        # directly. The previous version rebuilt a synthetic dict and called
        # _feature_block_name on it, which raised _Refuse because the synthetic
        # dict had no window_name; the broad except turned that into acts=[],
# which made every section row vanish (0 sections rendered).
        acts = [
            grade.get("act_grade")
            for grade in graded
            if grade.get("_block") in names and grade.get("act_grade") is not None
        ]
        days = len({_day(r.get("session_date")) for r in rows})
        add("| " + " | ".join([
            f"`{section}`",
            str(len(names)),
            str(len(rows)),
            _num(_mean_of(rows, "net_points"), "{:.2f}"),
            _num(_mean_of(rows, "range_points"), "{:.2f}"),
            _num(_mean_of(rows, "path_points"), "{:.2f}"),
            _num(_raw_mean(rows, "efficiency"), "{:.3f}"),
            _int(_mean_value(rows, "volume_total")),
            _direction_mix_of(rows),
            _act_mix_of(acts),
        ]) + " |")
        section_summary.append((section, len(names), len(rows)))

    add("")
    add(f"*{len(section_summary)} sections \u00b7 "
        f"{sum(s[2] for s in section_summary)} block-days \u00b7 "
        f"each cell is a mean over that section's own rows. "
        f"`n` is rows, not sessions \u2014 a 4-window section has 4 rows per day.*")
    add("")
    add("> Per-section drill-down is gone: this table is the whole view. "
        "Coverage is gated by `shared_features/coverage.py --check` and is not "
        "repeated here.")

    add("")
    add("## 8. Limits")
    add("")
    add(f"- **n={n} sessions.** Each block's median rests on "
        f"{_int(ruler_days)} observations. The calendar days absent from this "
        f"sample are rollover days, not data loss.")
    add(f"- **Rungs are a ladder, not calibration.** `DIR`'s top rung is "
        f"{grading.RUNGS[-1][0]:g}\u00d7 the block's own median because a higher "
        f"rung was measured *unreachable* \u2014 the scale had no top. The lower "
        f"rungs are chosen, not derived.")
    add("- **`ACT` uses high-low range**, which ignores where inside the range "
        "price travelled. `path` is stored alongside to compensate, but no "
        "single number captures both.")
    add("- **`POS` is measured against the session open**, so on a strongly "
        "trending day `POS` mixes trend with displacement. It answers \"where "
        "did this block leave price\", not \"was the move unusual\".")
    add("- **Blocks are half-open 30-min windows on :00/:30.** An event "
        "straddling a boundary is invisible.")
    add("- **Sub-scores are bucketed, not continuous.** An event inside one "
        "bucket is smoothed.")
    add("- **Transitions are descriptive counts, not independent "
        "observations.** Adjacent blocks share a session.")
    add("- **Nothing here is predictive.** It is a ruler for comparing blocks, "
        "and the continuation question is still answered no.")
    add("")
    add("---")
    add("")
    add("*Pipeline: `bars_1min` \u2192 `market_features` (/2) \u2192 "
        "`market_grades` \u2192 `market_transitions` / `market_nulls` \u2192 this "
        "report. Every number is an aggregate of a stored column; nothing is "
        "re-measured from bars. The tables keep net, range, path, both "
        "efficiencies, all three grades and all three ratios for every "
        "block-day, so a section filter is a re-slice rather than a rescan.*")

    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------ main
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render the market-wide grader view from DuckDB (read-only).")
    parser.add_argument("--db", default=str(GLOBAL_DB),
                        help="DuckDB file (default: global_processed.duckdb)")
    parser.add_argument("--out", default=str(OUT),
                        help="Markdown output path (default: reports/market_view.md)")
    parser.add_argument("--focus", default=None,
                        help="worked-example session date (default: latest present)")
    args = parser.parse_args(sys.argv[1:] if argv is None else list(argv))

    try:
        report = _build(Path(args.db), args.focus)
    except _Refuse as exc:
        print(f"[refuse] render_market_view: {exc.reason}")
        return 2

    target = Path(args.out)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(report)
    except OSError as exc:
        print(f"[refuse] render_market_view: --out {target}: cannot write "
              f"({type(exc).__name__})")
        return 2

    print(f"wrote {target}")
    return 0





# --- helpers lifted from render_section_view.py (deleted with it) ------
# The all-sections table below needs the same window derivation and mix
# formatters. They live here now so the per-section renderer can go.







def _fmt(value: Any, digits: int = 2) -> str:
    """A number with thousands separators, or the em dash when unstatable."""
    if value is None:
        return DASH
    try:
        number = float(value)
    except (TypeError, ValueError):
        return DASH
    if not math.isfinite(number):
        return DASH
    return f"{number:,.{digits}f}"

def _mean_value(rows: Sequence[Mapping[str, Any]], field: str) -> float | None:
    values = _numbers(rows, field)
    if not values:
        return None
    return summary_stats(values)["mean"]

DIRECTION_ORDER = ("UP", "FLAT", "DOWN")

ACT_ORDER = (0, 1, 2, 3)

MID = "\u00b7"


def _numbers(rows: Sequence[Mapping[str, Any]], field: str) -> list[float]:
    values: list[float] = []
    for row in rows:
        value = row.get(field)
        if value is None:
            continue
        try:
            values.append(float(value))
        except (TypeError, ValueError):
            continue
    return values


def _raw_mean(rows: Sequence[Mapping[str, Any]], field: str) -> float | None:
    """Unrounded mean. ``summary_stats`` rounds ``mean`` to 2 decimals, which erases
    a ratio in [-1, 1]: efficiency 0.0128 -> 0.01 -> prints as 0.010 for every
    section. Use this only where the third decimal carries the signal."""
    values = _numbers(rows, field)
    return (sum(values) / len(values)) if values else None


def _mean_of(rows: Sequence[Mapping[str, Any]], field: str, digits: int = 2) -> str:
    return _fmt(_mean_value(rows, field), digits)


def _direction_mix_of(rows: Sequence[Mapping[str, Any]]) -> str:
    """Counts out of this window's n; blank when no row states a direction."""
    counts: dict[str, int] = {}
    seen = 0
    for row in rows:
        value = row.get("direction")
        if value is None:
            continue
        label = str(value)
        counts[label] = counts.get(label, 0) + 1
        seen += 1
    if not seen:
        return DASH
    order = list(DIRECTION_ORDER) + sorted(
        label for label in counts if label not in DIRECTION_ORDER)
    return f" {MID} ".join(f"{label}:{counts.get(label, 0)}" for label in order)


def _act_mix_of(values: Sequence[Any]) -> str:
    """ACT grade counts out of the window's n; blank when none is graded."""
    counts: dict[int, int] = {grade: 0 for grade in ACT_ORDER}
    seen = 0
    for value in values:
        if value is None:
            continue
        try:
            grade = int(value)
        except (TypeError, ValueError):
            continue
        counts[grade] = counts.get(grade, 0) + 1
        seen += 1
    if not seen:
        return DASH
    order = list(ACT_ORDER) + sorted(
        grade for grade in counts if grade not in ACT_ORDER)
    return f" {MID} ".join(f"{grade}:{counts.get(grade, 0)}" for grade in order)


def _clock_of(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def section_windows(section: str) -> list[dict[str, Any]]:
    """The section's 30m windows, derived from ``registry.json``.

    ``sections.<name>.window_min`` is ``[start_min, end_min]`` in UTC minutes.
    An unreadable registry, a missing section, or a span that is not 30m-aligned
    is a refusal -- there is deliberately no hard-coded fallback.
    """
    try:
        payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except Exception as exc:
        raise _Refuse(f"registry unreadable: {REGISTRY.name} "
                     f"({type(exc).__name__}: {exc})")
    sections = payload.get("sections") if isinstance(payload, dict) else None
    if not isinstance(sections, dict):
        raise _Refuse(f"registry: no 'sections' mapping in {REGISTRY.name}")
    entry = sections.get(section)
    if not isinstance(entry, dict):
        raise _Refuse(f"registry: sections.{section} missing in {REGISTRY.name}")
    span = entry.get("window_min")
    if (not isinstance(span, (list, tuple)) or len(span) != 2
            or not all(isinstance(value, int) for value in span)):
        raise _Refuse(f"registry: sections.{section}.window_min is not a "
                     f"[start_min, end_min] pair")
    start, end = int(span[0]), int(span[1])
    if not 0 <= start < end <= 24 * 60:
        raise _Refuse(f"registry: sections.{section}.window_min "
                     f"[{start}, {end}] is not a valid UTC minute span")
    if start % STEP_MINUTES or end % STEP_MINUTES:
        raise _Refuse(f"registry: sections.{section}.window_min "
                     f"[{start}, {end}] is not {STEP_MINUTES}m-aligned")
    return [{"name": f"{_clock_of(minute)}_{_clock_of(minute + STEP_MINUTES)}",
             "start_min": minute, "end_min": minute + STEP_MINUTES}
            for minute in range(start, end, STEP_MINUTES)]


if __name__ == "__main__":
    raise SystemExit(main())
