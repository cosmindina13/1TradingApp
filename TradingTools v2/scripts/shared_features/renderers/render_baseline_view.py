"""render_baseline_view.py -- the all-sessions population baseline (WP-5).

Absorbs ``30min_map_prototype/render_section_baseline_report.py``. That file
read a JSON snapshot; this one reads the DB and re-slices the stored rows, so a
change to the grader propagates here without a rescan.

READ-ONLY. Every connection is ``duckdb.connect(path, read_only=True)``. Nothing
here measures a bar: every number is an aggregate (mean / median / count /
share) of rows already stored in ``market_features``,
``market_features_sub`` and ``market_grades``. ``bars_1min`` is never read and
no metric is recomputed.

The generated ``baseline_view.md`` is **never hand-edited** -- edit this
renderer and re-run it.
"""
from __future__ import annotations

import argparse
import math
import statistics
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent            # .../shared_features/renderers
SCRIPTS = HERE.parents[1]                          # .../miniend/scripts
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from shared_features import grading               # noqa: E402

GLOBAL_DB = SCRIPTS.parents[0] / "data" / "duckdb" / "global_processed.duckdb"  # v2: <v2>/data/duckdb/
OUT = HERE.parent / "reports" / "baseline_view.md"

FEATURE_TABLE = "market_features"
GRADE_TABLE = "market_grades"
SUB_TABLE = "market_features_sub"
FEATURE_VERSION = "market_features/2"
GRADE_VERSION = "market_grades/1"

EM = "\u2014"                                      # an unstatable value
DIR_GRADES = (-3, -2, -1, 0, 1, 2, 3)
ACT_GRADES = (0, 1, 2, 3)
SHAPES = ("NET-CANCELS", "UP-THEN-DOWN", "DOWN-THEN-UP", "STEADY")


# ------------------------------------------------------------------ formatting
def _is_num(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


def _num(value: object, digits: int = 1, *, signed: bool = False) -> str:
    """A fixed-point number, or an em dash when it cannot be stated."""
    if not _is_num(value):
        return EM
    return format(float(value), f"+.{digits}f" if signed else f".{digits}f")


def _count_over(count: int | None, denominator: int | None) -> str:
    """`61/119`, or an em dash when the denominator is zero/absent."""
    if not denominator:
        return EM
    return f"{int(count or 0)}/{int(denominator)}"


def _pct(count: int | None, denominator: int | None, digits: int = 1) -> str:
    if not denominator:
        return EM
    return f"{(count or 0) / denominator * 100:.{digits}f}%"


def _rate(count: int | None, denominator: int | None, digits: int = 1) -> str:
    """`51.3% (61/119)` -- every rate carries its numerator and denominator."""
    if not denominator:
        return EM
    return f"{_pct(count, denominator, digits)} ({int(count or 0)}/{int(denominator)})"


def _mean(values: list[object]) -> float | None:
    kept = [float(v) for v in values if _is_num(v)]
    return statistics.mean(kept) if kept else None


def _median(values: list[object]) -> float | None:
    kept = [float(v) for v in values if _is_num(v)]
    return statistics.median(kept) if kept else None


def _churn(path_median: float | None, range_median: float | None) -> float | None:
    if not _is_num(path_median) or not _is_num(range_median):
        return None
    if float(range_median) <= 0:
        return None
    return float(path_median) / float(range_median)


def _ratio_x(value: float | None, digits: int = 2) -> str:
    if not _is_num(value):
        return EM
    return f"{float(value):.{digits}f}\u00d7"


# ---------------------------------------------------------------- classification
def _shape(values: list[int]) -> str:
    """Deterministic re-slice of the stored ordered sub-grades (prototype rule).

    ``first>0>=last and first!=last`` -> UP-THEN-DOWN; ``first<0<=last and
    first!=last`` -> DOWN-THEN-UP; ``mean==0 and (first>0)!=(last>0)`` ->
    NET-CANCELS; else STEADY. This reads stored grades; it measures nothing.
    """
    first, last = values[0], values[-1]
    mean = sum(values) / len(values)
    if first > 0 >= last and first != last:
        return "UP-THEN-DOWN"
    if first < 0 <= last and first != last:
        return "DOWN-THEN-UP"
    if mean == 0 and (first > 0) != (last > 0):
        return "NET-CANCELS"
    return "STEADY"


def _flipped(values: list[int]) -> bool:
    """First and last sub-grade point opposite ways."""
    first, last = values[0], values[-1]
    return (first > 0 > last) or (first < 0 < last)


def _mode_is_zero(counts: dict[int, int]) -> bool:
    if not counts:
        return False
    top = max(counts.values())
    return counts.get(0, 0) == top and top > 0


# ---------------------------------------------------------------------- reading
def _columns(con: duckdb.DuckDBPyConnection, table: str) -> set[str]:
    try:
        rows = con.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = ?",
            [table],
        ).fetchall()
    except Exception:
        return set()
    return {str(row[0]) for row in rows}


def _fetch(
    con: duckdb.DuckDBPyConnection,
    sql: str,
    params: list[object],
    reasons: list[str],
    table: str,
) -> list[dict[str, object]]:
    try:
        con.execute(sql, params)
        names = [str(desc[0]) for desc in con.description]
        return [dict(zip(names, row)) for row in con.fetchall()]
    except Exception as exc:                       # never traceback on read
        reasons.append(f"{table}: unreadable ({type(exc).__name__}: {exc})")
        return []


def _load(
    con: duckdb.DuckDBPyConnection, reasons: list[str]
) -> dict[str, object] | None:
    cols = {t: _columns(con, t) for t in (FEATURE_TABLE, GRADE_TABLE, SUB_TABLE)}
    for table in (FEATURE_TABLE, GRADE_TABLE, SUB_TABLE):
        if not cols[table]:
            reasons.append(f"{table}: table missing (owner WP-8)")
    if reasons:
        return None

    required: dict[str, tuple[str, ...]] = {
        FEATURE_TABLE: (
            "session_date",
            "net_points",
            "range_points",
            "path_points",
            "feature_version",
        ),
        GRADE_TABLE: (
            "session_date",
            "dir_grade",
            "act_grade",
            "pos_grade",
            "net_ratio",
            "ruler_days",
            "feature_version",
        ),
        SUB_TABLE: (
            "session_date",
            "window_name",
            "sub_index",
            "dir_grade",
            "feature_version",
        ),
    }
    for table, needed in required.items():
        for column in needed:
            if column not in cols[table]:
                reasons.append(f"{table}: column missing: {column}")
    if "window_name" not in cols[FEATURE_TABLE] and not {
        "window_start_utc",
        "window_end_utc",
    } <= cols[FEATURE_TABLE]:
        reasons.append(
            f"{FEATURE_TABLE}: column missing: window_name "
            "(or window_start_utc + window_end_utc)"
        )
    if "window_name" not in cols[GRADE_TABLE] and "window_start_utc" not in cols[GRADE_TABLE]:
        reasons.append(
            f"{GRADE_TABLE}: column missing: window_name (or window_start_utc)"
        )
    if reasons:
        return None

    for table, version in (
        (FEATURE_TABLE, FEATURE_VERSION),
        (GRADE_TABLE, GRADE_VERSION),
        (SUB_TABLE, FEATURE_VERSION),
    ):
        try:
            count = int(
                con.execute(
                    f"SELECT count(*) FROM {table} WHERE feature_version = ?",
                    [version],
                ).fetchone()[0]
            )
        except Exception as exc:
            reasons.append(f"{table}: unreadable ({type(exc).__name__})")
            continue
        if count <= 0:
            reasons.append(
                f"{table}: no rows at feature_version='{version}' (owner WP-8)"
            )
    if reasons:
        return None

    feature_key = (
        "window_name"
        if "window_name" in cols[FEATURE_TABLE]
        else "strftime(window_start_utc, '%H:%M') || '_' "
        "|| strftime(window_end_utc, '%H:%M')"
    )
    feature_start = (
        "strftime(window_start_utc, '%H:%M')"
        if "window_start_utc" in cols[FEATURE_TABLE]
        else "NULL"
    )
    feature_instrument = (
        "instrument" if "instrument" in cols[FEATURE_TABLE] else "NULL"
    )
    feature_rows = _fetch(
        con,
        f"SELECT CAST(session_date AS VARCHAR) AS session, "
        f"{feature_key} AS window_key, {feature_start} AS start_hhmm, "
        f"{feature_instrument} AS instrument, "
        f"net_points, range_points, path_points FROM {FEATURE_TABLE} "
        f"WHERE feature_version = ?",
        [FEATURE_VERSION],
        reasons,
        FEATURE_TABLE,
    )

    grade_key = (
        "window_name"
        if "window_name" in cols[GRADE_TABLE]
        else "strftime(window_start_utc, '%H:%M')"
    )
    grade_start = (
        "strftime(window_start_utc, '%H:%M')"
        if "window_start_utc" in cols[GRADE_TABLE]
        else "NULL"
    )
    grade_rows = _fetch(
        con,
        f"SELECT CAST(session_date AS VARCHAR) AS session, "
        f"{grade_key} AS window_key, {grade_start} AS start_hhmm, "
        f"dir_grade, act_grade, pos_grade, net_ratio, ruler_days "
        f"FROM {GRADE_TABLE} WHERE feature_version = ?",
        [GRADE_VERSION],
        reasons,
        GRADE_TABLE,
    )
    sub_rows = _fetch(
        con,
        f"SELECT CAST(session_date AS VARCHAR) AS session, window_name AS window_key, "
        f"CAST(sub_index AS INTEGER) AS sub_index, dir_grade FROM {SUB_TABLE} "
        f"WHERE feature_version = ?",
        [FEATURE_VERSION],
        reasons,
        SUB_TABLE,
    )
    if reasons:
        return None

    instruments = sorted(
        {str(row["instrument"]) for row in feature_rows if row["instrument"] is not None}
    )
    if len(instruments) > 1:
        reasons.append(
            f"{FEATURE_TABLE}: multiple instruments present "
            f"({', '.join(instruments)}) -- no instrument filter is defined"
        )
        return None

    # ---- block registry: one entry per measured window, order by clock start
    blocks: dict[str, dict[str, object]] = {}
    start_to_key: dict[str, str] = {}

    def ensure(key: str) -> dict[str, object]:
        key = str(key)
        if key not in blocks:
            blocks[key] = {
                "nets": [],
                "ranges": [],
                "paths": [],
                "dir": [],
                "act": [],
                "pos": [],
                "net_ratio": [],
                "subs": {},
                "order": key,
                "n_grades": 0,
            }
        return blocks[key]

    for row in feature_rows:
        key = str(row["window_key"])
        start = row["start_hhmm"]
        block = ensure(key)
        if start is not None:
            start_to_key.setdefault(str(start), key)
            block["order"] = str(start)
        block["nets"].append(row["net_points"])
        block["ranges"].append(row["range_points"])
        block["paths"].append(row["path_points"])

    def normalise(key: object, start: object) -> str:
        text = str(key)
        if text in blocks:
            return text
        if start is not None and str(start) in start_to_key:
            return start_to_key[str(start)]
        if len(text) == 5 and text in start_to_key:
            return start_to_key[text]
        return text

    sessions: set[str] = set()
    block_days = 0
    for row in feature_rows:
        sessions.add(str(row["session"]))
        block_days += 1

    grade_block_days = 0
    ruler_values: list[object] = []
    pos3 = 0
    for row in grade_rows:
        key = normalise(row["window_key"], row["start_hhmm"])
        block = ensure(key)
        block["n_grades"] = int(block["n_grades"]) + 1
        block["dir"].append(row["dir_grade"])
        block["act"].append(row["act_grade"])
        block["pos"].append(row["pos_grade"])
        block["net_ratio"].append(row["net_ratio"])
        grade_block_days += 1
        sessions.add(str(row["session"]))
        if row["ruler_days"] is not None:
            ruler_values.append(row["ruler_days"])
        if row["pos_grade"] == 3:
            pos3 += 1

    for row in sub_rows:
        key = str(row["window_key"])
        block = ensure(key)
        subs = block["subs"]
        assert isinstance(subs, dict)
        session = str(row["session"])
        if row["dir_grade"] is not None:
            subs.setdefault(session, []).append(
                (int(row["sub_index"]), int(row["dir_grade"]))
            )

    # ---- derive per-block aggregates (aggregates of stored rows only)
    for block in blocks.values():
        nets = block["nets"]
        ranges = block["ranges"]
        paths = block["paths"]
        dirs = block["dir"]
        acts = block["act"]
        dir_counts = {g: dirs.count(g) for g in DIR_GRADES}
        act_counts = {g: acts.count(g) for g in ACT_GRADES}
        pos_counts = {g: block["pos"].count(g) for g in DIR_GRADES}
        ratios = block["net_ratio"]
        subs = block["subs"]
        ordered = {
            session: [grade for _index, grade in sorted(values)]
            for session, values in subs.items()
        }
        shapes = [shape for shape in (_shape(v) for v in ordered.values())]
        flips = sum(1 for v in ordered.values() if _flipped(v))
        flat = [grade for values in ordered.values() for grade in values]
        sub_count = len(flat)
        block.update(
            {
                "n_raw": len(nets),
                "net_mean": _mean(nets),
                "net_median": _median(nets),
                "abs_net_median": _median([abs(float(v)) for v in nets if _is_num(v)]),
                "range_median": _median(ranges),
                "path_median": _median(paths),
                "dir_counts": dir_counts,
                "act_counts": act_counts,
                "pos_counts": pos_counts,
                "dir_mean": _mean(dirs),
                "act_mean": _mean(acts),
                "o15": sum(
                    1 for r in ratios if _is_num(r) and abs(float(r)) >= 1.5
                ),
                "o20": sum(
                    1 for r in ratios if _is_num(r) and abs(float(r)) >= 2.0
                ),
                "n_sub_sessions": len(ordered),
                "sub_mean": _mean(flat),
                "start_mean": _mean([v[0] for v in ordered.values() if v]),
                "end_mean": _mean([v[-1] for v in ordered.values() if v]),
                "shape_counts": {
                    name: shapes.count(name) for name in SHAPES
                },
                "flips": flips,
                "n_sub": sub_count,
                "pos3": sum(1 for g in block["pos"] if g == 3),
            }
        )

    order = sorted(blocks, key=lambda key: (str(blocks[key]["order"]), key))
    return {
        "blocks": blocks,
        "order": order,
        "sessions": len(sessions),
        "block_days": block_days,
        "ruler_days": (
            int(max(float(v) for v in ruler_values)) if ruler_values else None
        ),
        "grade_block_days": grade_block_days,
        "pos3": pos3,
    }


# --------------------------------------------------------------------- report
def _render(model: dict[str, object]) -> list[str]:
    blocks: dict[str, dict[str, object]] = model["blocks"]      # type: ignore[assignment]
    order: list[str] = model["order"]                            # type: ignore[assignment]
    n_sessions = int(model["sessions"])                          # type: ignore[arg-type]
    block_days = int(model["block_days"])                        # type: ignore[arg-type]
    ruler_days = model["ruler_days"]
    grade_block_days = int(model["grade_block_days"])            # type: ignore[arg-type]
    pos3 = int(model["pos3"])                                    # type: ignore[arg-type]
    nblocks = len(order)

    def field(key: str, name: str) -> object:
        return blocks[key][name]

    L: list[str] = []
    A = L.append

    # ---- title -----------------------------------------------------------
    A("# All-sessions baseline \u2014 what is ordinary for each 30-minute block")
    A("")
    A("> **A ruler, not a signal.** This says what a block normally does across "
      "the sample, so a section report can ask *\"is today ordinary, or out of "
      "the ordinary?\"* It does not say what happens next. **No section may "
      "cite this as an edge** until a claim built on it survives a null model.")
    A("")
    A(f"**{n_sessions} sessions** \u00b7 **{nblocks} blocks/day** \u00b7 "
      f"**{block_days} block-days** \u00b7 every session graded "
      f"leave-one-day-out against **{_num(ruler_days, 0)}** others \u00b7 "
      f"generated by `shared_features/renderers/render_baseline_view.py`, "
      f"never hand-edited.")

    # ---- the rule, with the measured spread ------------------------------
    by_abs = sorted(
        order,
        key=lambda key: (
            field(key, "abs_net_median") is None,
            -(field(key, "abs_net_median") or 0.0),
            key,
        ),
    )
    by_range = sorted(
        order,
        key=lambda key: (
            field(key, "range_median") is None,
            -(field(key, "range_median") or 0.0),
            key,
        ),
    )
    lively, calm = by_abs[0], by_abs[-1]
    lively_med = field(lively, "abs_net_median")
    calm_med = field(calm, "abs_net_median")
    movement_ratio = (
        float(lively_med) / float(calm_med)
        if _is_num(lively_med) and _is_num(calm_med) and float(calm_med) > 0
        else None
    )
    rankings_differ = by_abs != by_range

    A("")
    A("## The one rule this file follows")
    A("")
    A("**No global average.** Each clock block keeps its own population "
      "statistics, so the busiest block cannot define the scale and every "
      "quiet block cannot be read as a fraction of it. Cross-block comparison "
      "is published only as a **ratio**.")
    A("")
    A(f"Typical movement varies **{_ratio_x(movement_ratio, 1)}** across the "
      f"grid \u2014 **{lively}** is the liveliest "
      f"(median |net| {_num(lively_med)}pt), **{calm}** the calmest "
      f"({_num(calm_med)}pt). One shared points cut would call {calm} "
      f"permanently quiet and {lively} permanently loud.")

    # ---- population ------------------------------------------------------
    A("")
    A("## Population")
    A("")
    A("| item | value |")
    A("|---|---|")
    A(f"| sessions | **{n_sessions}** |")
    A(f"| blocks per day | {nblocks} |")
    A(f"| block-days | {block_days} |")
    A(f"| ruler days per session | {_num(ruler_days, 0)} (leave-one-day-out) |")
    A(f"| sub-scores | {grading.SUB_MIN}-min, {30 // grading.SUB_MIN} per block |")
    A("")
    A("Days with no intraday session in the grid are **overnight-rollover "
      "days** per `shared_features/README.md`: they are absent from this table "
      "rather than zero-filled, and they are **not missing data**.")
    A("")
    dir_rungs = " \u00b7 ".join(
        f"{cut:g}\u2192\u00b1{grade}" for cut, grade in grading.RUNGS
    )
    act_rungs = " \u00b7 ".join(
        f"{cut:g}\u2192{grade}" for cut, grade in grading.ACT_RUNGS
    )
    pos_rungs = " \u00b7 ".join(
        f"{cut:g}\u2192\u00b1{grade}" for cut, grade in grading.POS_RUNGS
    )
    A(f"Rungs, published as a ladder and **not** calibrated truth: `DIR` "
      f"{dir_rungs} \u00d7 the block's own median |net|; `ACT` {act_rungs} "
      f"\u00d7 its own median range; `POS` {pos_rungs} \u00d7 its own median "
      f"range.")

    # ---- 1. rankings -----------------------------------------------------
    A("")
    A("## 1. Ranking \u2014 the quick reference")
    A("")
    A("By typical movement:")
    A("")
    A("| rank | block | med \\|net\\| | med range | med path |")
    A("|---:|---|---:|---:|---:|")
    for i, key in enumerate(by_abs, 1):
        A(f"| {i} | {key} | {_num(field(key, 'abs_net_median'))} | "
          f"{_num(field(key, 'range_median'))} | "
          f"{_num(field(key, 'path_median'))} |")
    A("")
    A("By typical range:")
    A("")
    A("| rank | block | med range | med \\|net\\| |")
    A("|---:|---|---:|---:|")
    for i, key in enumerate(by_range, 1):
        A(f"| {i} | {key} | {_num(field(key, 'range_median'))} | "
          f"{_num(field(key, 'abs_net_median'))} |")
    A("")
    A(f"**The two rankings {'differ' if rankings_differ else 'coincide'} on "
      f"this sample, and the distinction is the point.** A block can swing "
      f"widely and finish near where it started \u2014 high range, modest net. "
      f"A single score cannot hold both facts, which is why `DIR` and `ACT` "
      f"are separate axes.")
    A("")
    A("### Direction and activity, per block")
    A("")
    A("| block | DIR mean | positive | negative | flat | ACT mean | "
      "internal sign flip |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for key in order:
        dirs = blocks[key]["dir"]
        n_dir = int(field(key, "n_grades"))
        flips = int(field(key, "flips"))
        n_sub = int(field(key, "n_sub_sessions"))
        A(f"| {key} | **{_num(field(key, 'dir_mean'), 3, signed=True)}** | "
          f"{_count_over(dirs.count(1) + dirs.count(2) + dirs.count(3), n_dir)} | "
          f"{_count_over(dirs.count(-1) + dirs.count(-2) + dirs.count(-3), n_dir)} | "
          f"{_count_over(dirs.count(0), n_dir)} | "
          f"{_num(field(key, 'act_mean'), 3)} | "
          f"**{_rate(flips, n_sub, 0)}** |")
    A("")
    A("Denominators are per cell: the DIR/ACT columns use the block's graded "
      "row count, the sign-flip column the number of sessions with an ordered "
      "sub-score row for that block.")
    A("")
    dir_means = [
        (abs(float(field(key, "dir_mean"))), key)
        for key in order
        if _is_num(field(key, "dir_mean"))
    ]
    strongest = max(dir_means) if dir_means else None
    lead = (
        f"The largest block-mean `DIR` magnitude here is "
        f"**{_num(strongest[0], 3)}** on **{strongest[1]}**; "
        if strongest
        else ""
    )
    A(f"{lead}a `DIR` mean near zero is the standardisation working, not a "
      f"directional edge. Positive and negative splits sit beside each other "
      f"above \u2014 **nothing here justifies treating any block as reliably "
      f"directional.**")

    # ---- 2. distributions ------------------------------------------------
    A("")
    A("## 2. Grade distributions \u2014 every count with its denominator")
    A("")
    A("Each cell is a count of sessions out of that row's own `n`, printed in "
      "the last column.")
    A("")
    header = "| block | DIR \u22123 | \u22122 | \u22121 | 0 | +1 | +2 | +3 | " \
             "ACT 0 | 1 | 2 | 3 | n |"
    A(header)
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for key in order:
        counts = blocks[key]["dir_counts"]
        acts = blocks[key]["act_counts"]
        cells = " | ".join(str(counts[g]) for g in DIR_GRADES)
        act_cells = " | ".join(str(acts[g]) for g in ACT_GRADES)
        A(f"| {key} | {cells} | {act_cells} | {int(field(key, 'n_grades'))} |")
    A("")
    A("| block | POS \u22123 | \u22122 | \u22121 | 0 | +1 | +2 | +3 | n |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for key in order:
        pos = blocks[key]["pos_counts"]
        cells = " | ".join(str(pos[g]) for g in DIR_GRADES)
        A(f"| {key} | {cells} | {int(field(key, 'n_grades'))} |")
    A("")
    A("**A flat `DIR 0` cell is not a dead block.** It means net finished "
      "inside a third of that block's own typical movement. Read it beside "
      "`ACT` and `POS`: a block can be `DIR 0`, `ACT 3`, and still have moved "
      "a long way in both directions.")
    A("")
    A("### Is `0` the most common grade? \u2014 measured, no")
    A("")
    A("This reads wrong at a glance, because `0` sits in the middle of the "
      "table and the eye goes to it. Measured per block:")
    A("")
    zero_modes = sum(1 for key in order if _mode_is_zero(blocks[key]["dir_counts"]))
    zero_total = sum(int(field(key, "dir_counts")[0]) for key in order)
    A(f"- `DIR 0` is the single most common grade in only "
      f"**{zero_modes}/{nblocks} blocks**.")
    A(f"- Across all {grade_block_days} graded block-days, `0` occurs "
      f"**{_count_over(zero_total, grade_block_days)} = "
      f"{_pct(zero_total, grade_block_days)}**, against "
      f"{_pct(1, 7)} if the seven grades were equally likely.")
    A("- The middle column is simply the easiest one to notice.")
    A("")
    A("`DIR mean` in \u00a71 is a mean of `\u22123\u2026+3` grades, so its own "
      "bound is **`\u22123\u2026+3`**. A value near `\u00b11` is the typical "
      "magnitude at this sample size \u2014 nothing is clamped, and nothing "
      "should be.")

    # ---- 2b. points bands ------------------------------------------------
    A("")
    A("## 2b. Small / medium / high \u2014 the same grades in POINTS")
    A("")
    A("`DIR` is relative, so **\"high\" is a different number of points in "
      "every block**. This is the table that makes the grader readable "
      "without arithmetic. Each cell is a band of |net| points for that block.")
    A("")
    A("| block | med \\|net\\| | `0` flat | `\u00b11` low | `\u00b12` medium | "
      "`\u00b13` high |")
    A("|---|---:|---|---|---|---|")
    dir_cuts = [float(cut) for cut, _grade in grading.RUNGS]
    for key in order:
        med = field(key, "abs_net_median")
        if _is_num(med) and len(dir_cuts) >= 3:
            cuts = [cut * float(med) for cut in dir_cuts]
            band = (f"0\u2013{_num(cuts[0])} | {_num(cuts[0])}\u2013"
                    f"{_num(cuts[1])} | {_num(cuts[1])}\u2013"
                    f"{_num(cuts[2])} | >{_num(cuts[2])}")
        else:
            band = " | ".join([EM] * 4)
        A(f"| {key} | {_num(med)} | {band} |")
    A("")
    A("All bands are in **points of net**, and are symmetric: the same table "
      "applies to an up move and a down move.")
    A("")
    A("### And the activity rungs, in points of range")
    A("")
    A("| block | med range | `0` | `1` | `2` | `3` |")
    A("|---|---:|---|---|---|---|")
    act_cuts = [float(cut) for cut, _grade in grading.ACT_RUNGS]
    for key in order:
        med = field(key, "range_median")
        if _is_num(med) and len(act_cuts) >= 3:
            cuts = [cut * float(med) for cut in act_cuts]
            band = (f"0\u2013{_num(cuts[0])} | {_num(cuts[0])}\u2013"
                    f"{_num(cuts[1])} | {_num(cuts[1])}\u2013"
                    f"{_num(cuts[2])} | >{_num(cuts[2])}")
        else:
            band = " | ".join([EM] * 4)
        A(f"| {key} | {_num(med)} | {band} |")
    A("")
    churns = [
        _churn(field(key, "path_median"), field(key, "range_median"))
        for key in order
    ]
    churn_kept = [c for c in churns if c is not None]
    churn_span = (
        f"{min(churn_kept):.1f}\u2013{max(churn_kept):.1f}\u00d7"
        if churn_kept
        else EM
    )
    A(f"**Read `ACT 0` with care.** It fires when a block's range is below "
      f"the `{act_cuts[0]:g}\u00d7` rung of its own typical range \u2014 a "
      f"genuinely quiet block. It is *not* the same as \"nothing happened\": "
      f"\u00a73 shows churn of {churn_span} across the grid, so a quiet block "
      f"still crossed its own range repeatedly, it just resolved less than "
      f"usual.")

    # ---- 3. raw distribution ---------------------------------------------
    A("")
    A("## 3. Raw distribution per block")
    A("")
    A("Mean and median are both published. A single session with a 4\u00d7 net "
      "drags a mean somewhere the median refuses to go, and both numbers are "
      "wanted.")
    A("")
    A("| block | net mean | net median | range median | path median | "
      "churn (path \u00f7 range) |")
    A("|---|---:|---:|---:|---:|---:|")
    for key in order:
        churn = _churn(field(key, "path_median"), field(key, "range_median"))
        A(f"| {key} | {_num(field(key, 'net_mean'), 1, signed=True)} | "
          f"{_num(field(key, 'net_median'), 1, signed=True)} | "
          f"{_num(field(key, 'range_median'))} | "
          f"{_num(field(key, 'path_median'))} | {_ratio_x(churn)} |")
    A("")
    A("The last column is **churn**: how many times price crossed the block's "
      "own range in bar-range terms. A ratio near 1.0 is a clean one-way "
      "block; a high ratio is repeated back-and-forth inside a range that "
      "never resolves. A zero median range renders as an em dash, never as a "
      "division by zero.")

    # ---- 4. outliers -----------------------------------------------------
    A("")
    A("## 4. Outliers \u2014 the \"is today ordinary?\" check")
    A("")
    A(f"Sessions beyond each block's own median. Denominator is each block's "
      f"graded row count, and the test is the stored `net_ratio`, not a points "
      f"cut. The count uses `|net_ratio|`, so an equally large down-move "
      f"counts.")
    A("")
    A("| block | \u22651.5\u00d7 med | \u22652.0\u00d7 med | median \\|net\\| |")
    A("|---|---:|---:|---:|")
    for key in order:
        n_grades = int(field(key, "n_grades"))
        A(f"| {key} | {_count_over(int(field(key, 'o15')), n_grades)} | "
          f"{_count_over(int(field(key, 'o20')), n_grades)} | "
          f"{_num(field(key, 'abs_net_median'))} |")
    A("")
    A(f"**A ratio, never a points cut.** \"Was this block unusual today\" "
      f"means `net_ratio` against that block's own median \u2014 {lively}'s "
      f"is {_num(lively_med)}pt \u2014 not against a points number chosen "
      f"from another block, and not against a cross-block average that one "
      f"busy block dragged upward.")

    # ---- 5. shapes -------------------------------------------------------
    A("")
    A(f"## 5. Internal shape \u2014 {grading.SUB_MIN}-minute sub-scores")
    A("")
    A(f"Each block is cut into {30 // grading.SUB_MIN} ordered "
      f"{grading.SUB_MIN}-minute readings, each calibrated against its own "
      f"time-slot median on the other days. The shape labels are a "
      f"deterministic re-slice of the stored ordered sub-grades, not a new "
      f"measurement.")
    A("")
    A("| block | sub mean | start mean | end mean | NET-CANCELS | "
      "UP-THEN-DOWN | DOWN-THEN-UP | STEADY |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|")
    for key in order:
        shapes = blocks[key]["shape_counts"]
        m = int(field(key, "n_sub_sessions"))
        A(f"| {key} | {_num(field(key, 'sub_mean'), 2, signed=True)} | "
          f"{_num(field(key, 'start_mean'), 2, signed=True)} | "
          f"{_num(field(key, 'end_mean'), 2, signed=True)} | "
          f"{_count_over(int(shapes['NET-CANCELS']), m)} | "
          f"{_count_over(int(shapes['UP-THEN-DOWN']), m)} | "
          f"{_count_over(int(shapes['DOWN-THEN-UP']), m)} | "
          f"{_count_over(int(shapes['STEADY']), m)} |")
    A("")
    A("The denominator is the number of sessions carrying an ordered "
      "sub-score row for that block.")
    A("")
    ranked_flips = sorted(
        order,
        key=lambda key: (
            -(int(field(key, "flips")) / int(field(key, "n_sub_sessions")))
            if int(field(key, "n_sub_sessions"))
            else 0.0,
            key,
        ),
    )
    leaders = [
        key for key in ranked_flips if int(field(key, "n_sub_sessions")) > 0
    ]
    if leaders:
        first = leaders[0]
        clause = (
            f"**{first} reverses itself internally in "
            f"{_rate(int(field(first, 'flips')), int(field(first, 'n_sub_sessions')), 0)} "
            f"of sessions**"
        )
        if len(leaders) > 1:
            second = leaders[1]
            clause += (
                f", and {second} in "
                f"{_rate(int(field(second, 'flips')), int(field(second, 'n_sub_sessions')), 0)}"
            )
        A(f"{clause}. The first and last {grading.SUB_MIN} minutes of those "
          f"blocks routinely point **opposite ways**, which a single "
          f"30-minute net cannot express at all.")
        A("")
        A("This is a descriptive regularity, and only that: it says those "
          "blocks often start one way and finish another. It does **not** say "
          "the turn is tradeable, or that it predicts the next block.")
    else:
        A(f"**No block carries an ordered sub-score row**, so no sign-flip "
          f"rate can be stated: {EM}.")

    # ---- 5b. the POS saturation check ------------------------------------
    A("")
    A(f"## 5b. The axis that barely fires \u2014 this sample's own count")
    A("")
    A(f"`POS +3` fired in **{_count_over(pos3, grade_block_days)}** block-days "
      f"of this sample ({_pct(pos3, grade_block_days)}). The rung is reachable "
      f"but barely used at this sample size; `POS` is mostly `0` because most "
      f"blocks finish within a few percent of the session's own opening "
      f"level. `POS` carries less information than `DIR` and is read as "
      f"secondary.")

    # ---- 6. how to read --------------------------------------------------
    A("")
    A("## 6. How a section report should read this")
    A("")
    A("1. Look up **its own block only** in the ranking and distributions.")
    A("2. Compare the session's `net_ratio` / `range_ratio` against **that "
      "block's own median**, not against a global figure.")
    A("3. Read `DIR` beside `ACT` and `POS`. `DIR 0` with high `ACT` is a "
      "fight, not a flat market.")
    A("4. Use the sub-score **shape** to describe the block's interior; do not "
      "read it as an outcome.")
    A("5. **Then apply the section's own filters.** The rungs here are a "
      "ladder; a section may legitimately re-slice them.")

    # ---- 7. limits -------------------------------------------------------
    A("")
    A("## 7. Limits")
    A("")
    A(f"- **n={n_sessions} sessions.** Every cell above rests on this sample, "
      f"and each block's median rests on {_num(ruler_days, 0)} leave-one-out "
      f"sessions.")
    A("- **No significance is claimed anywhere in this file.** Adjacent blocks "
      "share a session, so their pairs are not independent observations.")
    A("- **`ACT` uses high-low range**, which ignores where inside the range "
      "price travelled; `path` is published beside it for that reason.")
    A("- **`POS` is measured against the session open**, so on a trending day "
      "it mixes trend with displacement. See \u00a75b for this sample's own "
      "`POS +3` count; it is not quoted from another sample.")
    A("- **Rungs are chosen, not derived.** They were picked so the scale "
      "spreads, not fitted to an outcome.")
    A(f"- **All {nblocks} windows in the grid are covered, but no section's "
      f"event filters are tested here.** A section that filters its own "
      f"blocks must validate those filters against this baseline separately.")
    A("- **Nothing here is predictive.** It is a ruler.")

    A("")
    A("---")
    A("")
    A("*Pipeline: `shared_features/features.py` \u2192 `market_features` + "
      "`market_features_sub`, `shared_features/grading.py` \u2192 "
      "`market_grades` \u2192 this report. The baseline adds no new "
      "measurement: it re-slices the grades already stored, so a change to the "
      "grader propagates here without a rescan.*")
    return L


# ------------------------------------------------------------------------- cli
def _refuse(reasons: list[str]) -> None:
    for reason in reasons:
        print(f"[refuse] render_baseline_view: {reason}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render the all-sessions 30-minute population baseline."
    )
    parser.add_argument("--db", default=str(GLOBAL_DB), help="DuckDB to read (read-only)")
    parser.add_argument("--out", default=str(OUT), help="Markdown report to write")
    args = parser.parse_args(argv)

    db_path = Path(args.db)
    if not db_path.is_file():
        _refuse([f"{db_path}: database not found"])
        return 2
    try:
        con = duckdb.connect(str(db_path), read_only=True)
    except Exception as exc:
        _refuse([f"{db_path}: cannot open database ({type(exc).__name__}: {exc})"])
        return 2

    reasons: list[str] = []
    try:
        model = _load(con, reasons)
    finally:
        con.close()
    if reasons or model is None:
        _refuse(reasons or ["unknown read failure"])
        return 2

    lines = _render(model)
    out_path = Path(args.out)
    tmp_path = out_path.with_name(out_path.name + ".tmp")
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with tmp_path.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")
        tmp_path.replace(out_path)
    except OSError as exc:
        try:
            if tmp_path.exists():
                tmp_path.unlink()
        except OSError:
            pass
        _refuse([f"{out_path}: cannot write report ({type(exc).__name__}: {exc})"])
        return 2

    print(f"wrote {out_path} ({len(lines)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
