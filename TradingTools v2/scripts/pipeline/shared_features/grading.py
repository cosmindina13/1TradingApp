"""The three-axis section grader: DIR / ACT / POS, never fused (WP-2).

Lifted from ``30min_map_prototype/scan_grade_scale.py``; no rung was retuned.
The ladder is published, not derived, and a re-slice must move it deliberately.

THREE AXES, NEVER FUSED
-----------------------
  DIR  -3..+3  which way, net vs that block's own median |net|
  ACT  0..3    how much fight, range vs that block's own median range
  POS  -3..+3  where it ended, close vs THAT SESSION'S OWN opening level,
               denominated in that block's own median range

``path_points`` and ``efficiency`` stay RAW, never graded. Path separates a
clean trend from a violent fight that nets out flat; fusing it into a score
destroys exactly that distinction. The three axes are never summed either --
a block can be quiet AND displaced, or loud with no direction.

CALIBRATION IS LEAVE-ONE-DAY-OUT, FOR EVERY SESSION
---------------------------------------------------
Each session is scored using medians computed from the OTHER sessions only. A
day that contributes to its own ruler measures itself with a ruler it helped
draw. ``population_ruler`` is the published table (all sessions); ``ruler`` is
the per-session, leave-one-out view; ``grade_rows`` is what
``features.build_features(population=...)`` calls.

A saturated axis is worse than no axis because it looks like data. POS once
pinned at -3 on every block under an absolute-price basis; that is why
``assert_axes_not_saturated`` exists.
"""
from __future__ import annotations

import statistics as st
from typing import Any, Iterable, Mapping, Sequence

from .transitions import transition

__all__ = [
    "RUNGS",
    "ACT_RUNGS",
    "POS_RUNGS",
    "N_TRIALS",
    "SUB_MIN",
    "MIN_BARS_PER_BLOCK",
    "lbl",
    "grade_dir",
    "grade_act",
    "grade_pos",
    "transition",
    "population_ruler",
    "ruler",
    "grade_rows",
    "grade_spread",
    "saturation_problems",
    "assert_axes_not_saturated",
]

#: DIR rungs as multiples of the block's own median |net|.
#: TOP RUNG 1.5, NOT 2.0 -- measured UNREACHABLE: 0/15 blocks ever hit
#: 2.0x, so the scale had no top rung. 1.5 reaches all of them.
RUNGS = ((0.33, 1), (1.0, 2), (1.5, 3))
#: ACT rungs as multiples of the block's own median range.
#: CHOSEN SO THE SCALE SPREADS 0..3, not derived from any prior. Published
#: as a ladder so a re-slice changes it without a rescan.
ACT_RUNGS = ((0.8, 1), (1.3, 2), (1.8, 3))
#: POS rungs: session-relative displacement / block's own median range.
POS_RUNGS = ((0.75, 1), (2.0, 2), (4.0, 3))

N_TRIALS = 5000
#: SUB-SCORES ARE 10-MIN, NOT 5-MIN. 3 ordered readings per block is enough
#: to show "started one way, finished another" without grading noise.
SUB_MIN = 10
MIN_BARS_PER_BLOCK = 25                        # out of 30

GRADE_AXES: tuple[tuple[str, str], ...] = (
    ("dir", "dir_grade"),
    ("act", "act_grade"),
    ("pos", "pos_grade"),
)


def lbl(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def grade_dir(net: float, med_net: float) -> int:
    if med_net <= 0:
        return 0
    r = net / med_net
    mag = 0
    for cut, g in RUNGS:
        if abs(r) >= cut:
            mag = g
    if mag == 0:
        return 0
    return mag if r > 0 else -mag


def grade_act(rng: float, med_rng: float) -> int:
    if med_rng <= 0:
        return 0
    r = rng / med_rng
    g = 0
    for cut, a in ACT_RUNGS:
        if r >= cut:
            g = a
    return g


def grade_pos(close: float, day_base: float, med_rng: float) -> int:
    """-3..+3 for WHERE price ended -- magnitude-free position.

    BUG FOUND BY READING THE RENDER: an earlier version compared against
    the absolute cross-day median close. Sep 15 trades far from the rest
    of the sample, so the ratio pinned at -3 on ALL 12 blocks and carried
    zero information -- a saturated axis is worse than no axis because it
    looks like data. Now measured against the session's own opening
    level, so a day is normalised to itself. Denominating in the block's
    own median range keeps a slow-but-drifted block visible.
    """
    if med_rng <= 0:
        return 0
    r = (close - day_base) / med_rng
    mag = 0
    for cut, p in POS_RUNGS:
        if abs(r) >= cut:
            mag = p
    if mag == 0:
        return 0
    return mag if r > 0 else -mag


# ------------------------------------------------------------------ rulers
def _window_name(window: Any) -> str:
    """Accept a window mapping (``{"name": ...}``) or a bare name."""
    if isinstance(window, Mapping):
        return str(window["name"])
    return str(window)


def _medians(
    rows: Iterable[Mapping[str, Any]], windows: Sequence[Any]
) -> dict[str, dict[str, float | None]]:
    names = [_window_name(window) for window in windows]
    nets: dict[str, list[float]] = {name: [] for name in names}
    ranges: dict[str, list[float]] = {name: [] for name in names}
    for row in rows:
        name = row.get("window_name")
        if name not in nets:
            continue
        net = row.get("net_points")
        span = row.get("range_points")
        if net is not None:
            nets[name].append(abs(float(net)))
        if span is not None:
            ranges[name].append(float(span))
    return {
        name: {
            "med_net": st.median(nets[name]) if nets[name] else None,
            "med_range": st.median(ranges[name]) if ranges[name] else None,
        }
        for name in names
    }


def population_ruler(
    rows: Iterable[Mapping[str, Any]], windows: Sequence[Any]
) -> dict[str, dict[str, float | None]]:
    """Median |net| and median range per window over every session in ``rows``.

    This is the published calibration table (the prototype's
    ``calibration_population_ruler``). ``windows`` may be window mappings or
    bare window names; the result is keyed by window name. An empty window
    keeps ``None`` medians rather than inventing a zero.
    """
    return _medians(rows, windows)


def ruler(
    rows: Iterable[Mapping[str, Any]],
    windows: Sequence[Any],
    exclude_session: Any,
) -> dict[str, dict[str, float | None]]:
    """One ruler per session: the population minus ``exclude_session``.

    Leave-one-day-out. ``exclude_session`` is compared with the row's own
    ``session_date`` value as-is (``date`` stays a ``date``).
    """
    kept = [row for row in rows if row.get("session_date") != exclude_session]
    return _medians(kept, windows)


# ------------------------------------------------------------- grading rows
def _dir_grade(net: Any, med_net: float | None) -> int | None:
    if net is None:
        return None
    return grade_dir(float(net), med_net if med_net is not None else 0.0)


def _act_grade(span: Any, med_range: float | None) -> int | None:
    if span is None:
        return None
    return grade_act(float(span), med_range if med_range is not None else 0.0)


def _pos_grade(close: Any, day_open: Any, med_range: float | None) -> int | None:
    if close is None or day_open is None:
        return None
    return grade_pos(
        float(close), float(day_open), med_range if med_range is not None else 0.0
    )


def _ratio(value: Any, median: float | None) -> float | None:
    if value is None or median is None or median <= 0:
        return None
    return round(float(value) / median, 3)


def grade_rows(
    rows: Sequence[Mapping[str, Any]],
    population: Sequence[Mapping[str, Any]],
) -> dict[tuple[Any, str], dict[str, Any]]:
    """Grade measured rows with a leave-one-day-out ruler.

    ``rows`` are the measured dicts from ``features.build_features`` (keys
    include ``session_date``, ``window_name``, ``net_points``,
    ``range_points``, ``close``, ``day_open``); ``population`` is the row list
    the ruler is drawn from. Each row is graded with the ruler computed from
    ``population`` EXCLUDING that row's own session -- a day never helps draw
    its own ruler.

    Returns ``{(session_date, window_name): {dir_grade, act_grade, pos_grade,
    net_ratio, range_ratio, pos_ratio, ruler_days}}`` with ``session_date`` as
    the raw value from the row. Ratios are ``None`` when the median is <= 0;
    grades are 0 in that case, matching ``grade_dir``/``grade_act``/
    ``grade_pos``.
    """
    session_dates = {row.get("session_date") for row in population}
    ruler_days = len(session_dates) - 1
    cache: dict[Any, dict[str, dict[str, float | None]]] = {}
    out: dict[tuple[Any, str], dict[str, Any]] = {}
    for row in rows:
        session = row.get("session_date")
        if session not in cache:
            cache[session] = ruler(population, _window_names(rows, population), session)
        window = cache[session].get(str(row.get("window_name")), {})
        med_net = window.get("med_net")
        med_range = window.get("med_range")
        close = row.get("close")
        day_open = row.get("day_open")
        out[(session, str(row.get("window_name")))] = {
            "dir_grade": _dir_grade(row.get("net_points"), med_net),
            "act_grade": _act_grade(row.get("range_points"), med_range),
            "pos_grade": _pos_grade(close, day_open, med_range),
            "net_ratio": _ratio(row.get("net_points"), med_net),
            "range_ratio": _ratio(row.get("range_points"), med_range),
            "pos_ratio": (
                round((float(close) - float(day_open)) / med_range, 3)
                if close is not None and day_open is not None
                and med_range is not None and med_range > 0
                else None
            ),
            "ruler_days": ruler_days,
        }
    return out


def _window_names(
    rows: Sequence[Mapping[str, Any]], population: Sequence[Mapping[str, Any]]
) -> list[str]:
    """Every window name seen in either list, in first-seen order."""
    names: list[str] = []
    for row in list(rows) + list(population):
        name = row.get("window_name")
        if name is not None and str(name) not in names:
            names.append(str(name))
    return names


# ----------------------------------------------------------- saturation guard
def grade_spread(rows: Iterable[Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """min / max / distinct per grade axis over the supplied graded rows."""
    rows = list(rows)
    spread: dict[str, dict[str, Any]] = {}
    for axis, field in GRADE_AXES:
        values = [row.get(field) for row in rows if row.get(field) is not None]
        spread[axis] = {
            "min": min(values) if values else None,
            "max": max(values) if values else None,
            "distinct": len(set(values)),
        }
    return spread


def saturation_problems(
    spread: Mapping[str, Mapping[str, Any]], max_distinct: int = 2
) -> list[str]:
    """Names each axis whose ``distinct <= max_distinct``.

    An axis with at most two observed values cannot separate ordinary from
    extreme; POS once read one value on every block and looked like data.
    """
    problems: list[str] = []
    for axis, _field in GRADE_AXES:
        entry = spread.get(axis) or {}
        distinct = entry.get("distinct")
        if distinct is not None and distinct <= max_distinct:
            problems.append(f"{axis} saturated: distinct={distinct} <= {max_distinct}")
    return problems


def assert_axes_not_saturated(
    spread: Mapping[str, Mapping[str, Any]], *, max_distinct: int = 2
) -> None:
    """Raise ``AssertionError`` naming every axis with ``distinct <= max_distinct``."""
    problems = saturation_problems(spread, max_distinct)
    if problems:
        raise AssertionError("saturated grade axis: " + "; ".join(problems))
