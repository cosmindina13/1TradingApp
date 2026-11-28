"""The one implementation of an interval measurement.

WHY ONE IMPLEMENTATION
======================
The analysis chart lets a person drop two vertical lines on a session: two
``delimiter`` lines bound an interval, a ``marker`` line sits at the extremum.
The browser *draws* those lines -- it also knows how to do arithmetic, and that
is exactly the danger. If the canvas computes "61 ticks" its own way and this
module computes "59 ticks" its own way, the picture and the receipt disagree
and neither is obviously wrong. A trader then sizes a stop off a number that
depends on which surface asked.

So: one implementation, one number. Python owns the measurement; the browser
owns pixels. Anything the page wants to show about an interval it must get
from this module.

THE UNIT
--------
NQ moves in **0.25 point ticks**. Ticks are the measurement, because ticks are
what a stop is quoted in and what survives a contract-price change:

    ticks = points / TICK        TICK = 0.25

Dollars are an annotation the UI derives for humans; they are never the
measurement and never appear here.

THE INTERVAL IS HALF-OPEN, ``[a, b)``
-------------------------------------
13:20 -> 13:40 is 20 minutes, and the bar stamped 13:40 belongs to whatever
comes *after* the interval. Every other convention silently double-counts or
drops the boundary bar. The payload already carries this rule
(``window.half_open: true``, and ``expected_bars == len(minutes) - 1``); this
module applies the same rule to lines, so the invariant is the same everywhere.

WHAT IS MEASURED
----------------
A bar's *tick move* is ``abs(close[i] - close[i-1]) / TICK`` against the
nearest preceding bar **present in that date's data** -- so a data gap does not
hide the move that spanned it. A bar's move is a property of the bar, not of
the interval, therefore the bar sitting exactly at ``a`` contributes its own
move (the move *into* the interval). The bar at ``b`` contributes nothing:
it is outside.

``ticks_before_peak`` sums moves over ``[a, peak)``, ``ticks_after_peak`` over
``[peak, b)``. Across dates those sums are **added** -- "how much movement did
this 20-minute slice usually hold" is a total, not an average of totals.
``duration_min`` and ``peak_ratio_vs_interval`` are **averaged**, because they
are already per-date ratios/widths and summing them would be nonsense.

``peak_ratio_vs_interval`` is the largest single tick move inside ``[a, b)``
over the mean tick move inside ``[a, b)``: "how much bigger was the burst than
the ordinary pace of this interval". A flat interval has a mean of 0; that is
``None``, not a division by zero and not ``inf``.

PURITY
------
Same input -> byte-identical output. No clock, no I/O, no randomness, no
iteration-order dependence (dates are walked in sorted order, minute order is
explicit, result keys are inserted in a fixed order and every float is rounded
to ``PRECISION`` decimals so two runs cannot differ in the last bit). Inputs are
never mutated -- bars are normalised into fresh dicts. That is what makes this
function testable and what makes the number reproducible a week later.

Stdlib only.
"""
from __future__ import annotations

import math
from typing import Any, Iterable, Mapping, Sequence

__all__ = [
    "TICK",
    "PRECISION",
    "MEASUREMENT_KEYS",
    "parse_hhmm",
    "bars_from_series",
    "measure_interval",
]

#: NQ full tick, in points. The measurement unit for every tick field.
TICK = 0.25

#: Every float this module emits is rounded here, so float noise cannot make
#: two runs of the same input disagree in their last bits.
PRECISION = 4

#: Line roles the analysis surface uses.
DELIMITER = "delimiter"
MARKER = "marker"

#: Key order of a single measurement. Fixed, so ``json.dumps`` is stable even
#: without ``sort_keys``.
MEASUREMENT_KEYS = (
    "duration_min",
    "ticks_before_peak",
    "ticks_after_peak",
    "side_of_peak",
    "peak_ratio_vs_interval",
    "baseline",
    "n_dates",
)

#: Keys appended only when the bars actually carry the field.
OPTIONAL_DELTA_KEY = "delta_net"
OPTIONAL_CVD_KEY = "cvd_change"


# ---------------------------------------------------------------------------
# small pure helpers
# ---------------------------------------------------------------------------

def _round(value: float) -> float:
    """Round to ``PRECISION`` decimals, never emitting ``-0.0``."""
    rounded = round(float(value), PRECISION)
    return 0.0 if rounded == 0 else rounded


def _emit(value: float) -> float | int:
    """``_round``, but an integral result is emitted as ``int``.

    Tick counts on the NQ grid are whole numbers; printing ``61`` rather than
    ``61.0`` is what the contract says, and it keeps JSON stable either way.
    """
    rounded = _round(value)
    return int(rounded) if float(rounded).is_integer() else rounded


def _is_number(value: Any) -> bool:
    """True for a real, finite, non-bool number. Keeps NaN/inf out of results."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def parse_hhmm(text: Any) -> int:
    """Parse a line stamp ``"HH:MM"`` into a minute-of-day int.

    ``"13:20"`` -> ``800``. This is the same axis the payload uses in
    ``payload["minutes"]`` (UTC minute-of-day), so lines and bars can be
    compared directly without a timezone round-trip.
    """
    if not isinstance(text, str):
        raise ValueError(f"line time must be an 'HH:MM' string, got {text!r}")
    parts = text.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"line time must be 'HH:MM', got {text!r}")
    try:
        hour, minute = int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(f"line time must be 'HH:MM', got {text!r}") from None
    if not (0 <= hour <= 23) or not (0 <= minute <= 59):
        raise ValueError(f"line time out of range, got {text!r}")
    return hour * 60 + minute


def _norm_bar(raw: Any, date: str, index: int) -> dict[str, Any] | None:
    """Normalise one bar into a fresh dict, or ``None`` for a gap.

    Dict bars need ``minute`` and ``close``; ``volume``, ``delta`` and ``cvd``
    are optional. Tuple bars are positional::

        (minute, close)
        (minute, close, volume)
        (minute, close, volume, delta)
        (minute, close, volume, delta, cvd)

    A ``None`` close is a data gap, not a bar -- the payload treats nulls the
    same way (``bars == count of non-null closes``).
    """
    where = f"{date} bars[{index}]"
    if isinstance(raw, Mapping):
        if "minute" not in raw:
            raise ValueError(f"{where}: bar is missing 'minute'")
        if "close" not in raw:
            raise ValueError(f"{where}: bar is missing 'close'")
        minute = raw["minute"]
        close = raw["close"]
        volume = raw.get("volume")
        delta = raw.get("delta")
        cvd = raw.get("cvd")
    elif isinstance(raw, (tuple, list)):
        if len(raw) < 2:
            raise ValueError(
                f"{where}: tuple bar needs at least (minute, close), got {len(raw)} item(s)"
            )
        minute = raw[0]
        close = raw[1]
        volume = raw[2] if len(raw) > 2 else None
        delta = raw[3] if len(raw) > 3 else None
        cvd = raw[4] if len(raw) > 4 else None
    else:
        raise ValueError(
            f"{where}: bar is {type(raw).__name__}, expected dict or tuple"
        )

    if isinstance(minute, bool) or not isinstance(minute, int):
        raise ValueError(f"{where}: minute must be an int, got {minute!r}")
    if not (0 <= minute <= 24 * 60):
        raise ValueError(f"{where}: minute {minute} is outside a day")

    if close is None:  # a gap: not a bar
        return None
    if not _is_number(close):
        raise ValueError(f"{where}: close must be numeric, got {close!r}")

    return {
        "minute": minute,
        "close": float(close),
        "volume": None if volume is None else volume,
        "delta": float(delta) if _is_number(delta) else None,
        "cvd": float(cvd) if _is_number(cvd) else None,
    }


def _prepare(bars_by_date: Mapping[str, Iterable[Any]]) -> dict[str, tuple[dict[str, Any], ...]]:
    """Validate + normalise ``bars_by_date`` into ``{date: sorted bar tuple}``.

    Builds new objectives only; the caller's structures are read, never touched.
    """
    if not isinstance(bars_by_date, Mapping):
        raise ValueError(
            f"bars_by_date must be a mapping {{date: bars}}, got {type(bars_by_date).__name__}"
        )
    if not bars_by_date:
        raise ValueError("bars_by_date is empty; nothing to measure")

    prepared: dict[str, tuple[dict[str, Any], ...]] = {}
    for date, bars in bars_by_date.items():
        if not isinstance(date, str) or not date:
            raise ValueError(f"bars_by_date keys must be date strings, got {date!r}")
        if isinstance(bars, (str, bytes)) or not isinstance(bars, Iterable):
            raise ValueError(f"{date}: bars must be a sequence, got {type(bars).__name__}")

        by_minute: dict[int, dict[str, Any]] = {}
        for index, raw in enumerate(bars):
            bar = _norm_bar(raw, date, index)
            if bar is None:
                continue
            minute = bar["minute"]
            if minute in by_minute:
                raise ValueError(f"{date}: duplicate bar at minute {minute}")
            by_minute[minute] = bar

        if not by_minute:
            raise ValueError(f"{date}: no bars with a numeric close")

        prepared[date] = tuple(by_minute[m] for m in sorted(by_minute))

    return prepared


def _index_lines(lines: Sequence[Any]) -> tuple[dict[str, dict[str, Any]], int]:
    """Return ``({id: line}, n_delimiters)`` with every ``t`` parsed to a minute."""
    if isinstance(lines, (str, bytes)) or not isinstance(lines, Sequence):
        raise ValueError(f"lines must be a sequence, got {type(lines).__name__}")

    indexed: dict[str, dict[str, Any]] = {}
    n_delimiters = 0
    for position, line in enumerate(lines):
        if not isinstance(line, Mapping):
            raise ValueError(f"lines[{position}] must be a dict, got {type(line).__name__}")
        line_id = line.get("id")
        if not isinstance(line_id, str) or not line_id:
            raise ValueError(f"lines[{position}] has no usable 'id'")
        if line_id in indexed:
            raise ValueError(f"duplicate line id {line_id!r}")
        if "t" not in line:
            raise ValueError(f"line {line_id!r} has no 't' stamp")
        role = line.get("role")
        if role not in (DELIMITER, MARKER):
            raise ValueError(
                f"line {line_id!r} has role {role!r}, expected {DELIMITER!r} or {MARKER!r}"
            )
        indexed[line_id] = {
            "id": line_id,
            "minute": parse_hhmm(line["t"]),
            "role": role,
        }
        if role == DELIMITER:
            n_delimiters += 1

    return indexed, n_delimiters


def _resolve_specs(measure_spec: Any) -> list[Mapping[str, Any]]:
    """Accept one spec, a list of specs, or ``{"measurements": [...]}``."""
    if isinstance(measure_spec, Mapping) and "measurements" in measure_spec:
        measure_spec = measure_spec["measurements"]
    if isinstance(measure_spec, Mapping):
        return [measure_spec]
    if isinstance(measure_spec, (list, tuple)):
        if not measure_spec:
            raise ValueError("measure_spec is an empty list; nothing to measure")
        for i, spec in enumerate(measure_spec):
            if not isinstance(spec, Mapping):
                raise ValueError(
                    f"measure_spec[{i}] must be a dict, got {type(spec).__name__}"
                )
        return list(measure_spec)
    raise ValueError(
        f"measure_spec must be a dict or list of dicts, got {type(measure_spec).__name__}"
    )


def _measure_one(
    prepared: Mapping[str, tuple[dict[str, Any], ...]],
    a: int,
    peak: int,
    b: int,
    baseline: str | None,
) -> dict[str, Any]:
    """Measure ``[a, b)`` with the extremum at ``peak`` across every usable date."""
    ticks_before = 0.0
    ticks_after = 0.0
    duration_total = 0.0
    ratios: list[float] = []
    delta_total = 0.0
    have_delta = False
    cvd_total = 0.0
    have_cvd = False
    n_dates = 0

    for date in sorted(prepared):
        bars = prepared[date]
        minutes = {bar["minute"] for bar in bars}
        # A date can only speak to the split if it has all three stamps; a gap
        # at the peak would make "before" and "after" incomparable.
        if not (a in minutes and peak in minutes and b in minutes):
            continue

        # Tick move per bar against the nearest preceding bar present that day.
        moves: list[tuple[int, float]] = []
        previous_close: float | None = None
        for bar in bars:
            move = 0.0 if previous_close is None else abs(bar["close"] - previous_close) / TICK
            moves.append((bar["minute"], move))
            previous_close = bar["close"]

        inside = [move for minute, move in moves if a <= minute < b]
        ticks_before += sum(move for minute, move in moves if a <= minute < peak)
        ticks_after += sum(move for minute, move in moves if peak <= minute < b)
        duration_total += float(b - a)

        total = sum(inside)
        if inside and total > 0.0:
            ratios.append(max(inside) / (total / len(inside)))

        in_interval = [bar for bar in bars if a <= bar["minute"] < b]
        deltas = [bar["delta"] for bar in in_interval if bar["delta"] is not None]
        if deltas:
            have_delta = True
            delta_total += sum(deltas)
        cvds = [bar["cvd"] for bar in in_interval if bar["cvd"] is not None]
        if len(cvds) >= 2:
            have_cvd = True
            cvd_total += cvds[-1] - cvds[0]

        n_dates += 1

    if n_dates == 0:
        raise ValueError(
            "no date carries bars at "
            f"{_hhmm(a)} ({a}), {_hhmm(peak)} ({peak}) and {_hhmm(b)} ({b}); "
            "cannot measure an interval nothing spans"
        )

    doubled = peak * 2
    side = "at" if doubled == a + b else ("before" if doubled < a + b else "after")

    result: dict[str, Any] = {
        "duration_min": _emit(duration_total / n_dates),
        "ticks_before_peak": _emit(ticks_before),
        "ticks_after_peak": _emit(ticks_after),
        "side_of_peak": side,
        "peak_ratio_vs_interval": _round(sum(ratios) / len(ratios)) if ratios else None,
        "baseline": baseline,
        "n_dates": n_dates,
    }
    if have_delta:
        result[OPTIONAL_DELTA_KEY] = _emit(delta_total)
    if have_cvd:
        result[OPTIONAL_CVD_KEY] = _emit(cvd_total)
    return result


def _hhmm(minute: int) -> str:
    """``800`` -> ``"13:20"``, for error messages only."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def _baseline_for(spec: Mapping[str, Any], measure_spec: Any) -> str | None:
    """The payload's ``spike_rule.baseline``, if the caller passed it through."""
    for source in (spec, measure_spec if isinstance(measure_spec, Mapping) else {}):
        value = source.get("baseline")
        if isinstance(value, str):
            return value
        rule = source.get("spike_rule")
        if isinstance(rule, Mapping) and isinstance(rule.get("baseline"), str):
            return rule["baseline"]
    return None


# ---------------------------------------------------------------------------
# the public measurement
# ---------------------------------------------------------------------------

def measure_interval(
    bars_by_date: Mapping[str, Iterable[Any]],
    lines: Sequence[Mapping[str, Any]],
    measure_spec: Any,
) -> dict[str, dict[str, Any]]:
    """Measure a chart interval in NQ ticks. One implementation, one number.

    Parameters
    ----------
    bars_by_date:
        ``{date_string: [bar, ...]}``. Each bar is a dict with ``minute``
        (minute-of-day int), ``close`` and optionally ``volume`` / ``delta`` /
        ``cvd``, or a positional tuple ``(minute, close[, volume[, delta[, cvd]]])``.
        A ``None`` close is a gap and is skipped.
    lines:
        The ``lines[]`` array from ``miniend.state/1``, e.g.::

            [{"id": "L1", "t": "13:20", "role": "delimiter"},
             {"id": "L2", "t": "13:40", "role": "delimiter"},
             {"id": "L3", "t": "13:30", "role": "marker"}]

        ``t`` is ``"HH:MM"`` and is parsed to a minute-of-day int.
    measure_spec:
        ``{"between": ["L1", "L2"], "peak": "L3", "unit": "ticks"}``, or a list
        of such dicts (or ``{"measurements": [...]}``). ``baseline`` /
        ``spike_rule.baseline`` is copied through to the result when present.

    Returns
    -------
    ``{"m1": {...}, "m2": {...}}`` -- always keyed by measurement id, in spec
    order, even when there is only one measurement, so callers never branch on
    the shape. Each value is::

        {"duration_min": 20,              # b - a, half-open
         "ticks_before_peak": 61,         # sum |close[i]-close[i-1]| / TICK over [a, peak)
         "ticks_after_peak": 44,          # same, over [peak, b)
         "side_of_peak": "before",        # peak vs midpoint of [a, b)
         "peak_ratio_vs_interval": 1.42,  # max move / mean move inside [a, b)
         "baseline": "hour_slot",         # payload spike_rule.baseline, else None
         "n_dates": 17}                   # dates that contributed

    ``delta_net`` / ``cvd_change`` are added only when the bars carry
    ``delta`` / ``cvd``; absent fields are absent keys, never zeros.

    Raises
    ------
    ValueError
        Unknown line id, fewer than two delimiters, ``a >= b``, a peak outside
        ``[a, b)``, a non-numeric close, a stamp outside the minute axis, or an
        interval no date spans.
    """
    prepared = _prepare(bars_by_date)
    axis = {bar["minute"] for bars in prepared.values() for bar in bars}

    line_by_id, n_delimiters = _index_lines(lines)
    if n_delimiters < 2:
        raise ValueError(
            f"an interval needs 2 delimiter lines, got {n_delimiters}"
        )

    specs = _resolve_specs(measure_spec)
    measurements: dict[str, dict[str, Any]] = {}

    for index, spec in enumerate(specs, start=1):
        measurement_id = f"m{index}"

        between = spec.get("between")
        if not isinstance(between, (list, tuple)) or len(between) != 2:
            raise ValueError(
                f"measurement {measurement_id}: 'between' must be two line ids, got {between!r}"
            )
        for line_id in between:
            if not isinstance(line_id, str) or line_id not in line_by_id:
                raise ValueError(
                    f"measurement {measurement_id}: unknown line id {line_id!r} in 'between'"
                )
            if line_by_id[line_id]["role"] != DELIMITER:
                raise ValueError(
                    f"measurement {measurement_id}: line {line_id!r} is a "
                    f"{line_by_id[line_id]['role']}, not a delimiter"
                )

        peak_id = spec.get("peak")
        if peak_id is not None:
            if not isinstance(peak_id, str) or peak_id not in line_by_id:
                raise ValueError(
                    f"measurement {measurement_id}: unknown line id {peak_id!r} in 'peak'"
                )

        a = line_by_id[between[0]]["minute"]
        b = line_by_id[between[1]]["minute"]
        peak = line_by_id[peak_id]["minute"] if peak_id is not None else None

        if a == b:
            raise ValueError(
                f"measurement {measurement_id}: empty interval, both delimiters at {_hhmm(a)}"
            )
        if a > b:
            raise ValueError(
                f"measurement {measurement_id}: delimiters are reversed, "
                f"{_hhmm(a)} ({a}) >= {_hhmm(b)} ({b})"
            )

        if peak is None:
            # No marker line: the extremum is the largest single move inside the
            # interval. Deterministic tie-break: earliest minute wins.
            peak = _extremum_minute(prepared, a, b)
        if not (a <= peak < b):
            raise ValueError(
                f"measurement {measurement_id}: peak {_hhmm(peak)} ({peak}) is outside "
                f"the half-open interval [{_hhmm(a)}, {_hhmm(b)})"
            )

        for label, minute in (("delimiter a", a), ("peak", peak), ("delimiter b", b)):
            if minute not in axis:
                raise ValueError(
                    f"measurement {measurement_id}: {label} {_hhmm(minute)} ({minute}) "
                    "is not present in the minute axis"
                )

        measurements[measurement_id] = _measure_one(
            prepared, a, peak, b, _baseline_for(spec, measure_spec)
        )

    return measurements


def _extremum_minute(
    prepared: Mapping[str, tuple[dict[str, Any], ...]], a: int, b: int
) -> int:
    """Minute of the largest single tick move in ``[a, b)``, earliest on a tie."""
    best_minute = a
    best_move = -1.0
    for date in sorted(prepared):
        bars = prepared[date]
        previous_close: float | None = None
        for bar in bars:
            if previous_close is not None and a <= bar["minute"] < b:
                move = abs(bar["close"] - previous_close) / TICK
                if move > best_move:
                    best_move, best_minute = move, bar["minute"]
            previous_close = bar["close"]
    return best_minute


# ---------------------------------------------------------------------------
# payload adapter
# ---------------------------------------------------------------------------

def bars_from_series(
    series: Sequence[Mapping[str, Any]], minutes: Sequence[int]
) -> dict[str, list[dict[str, Any]]]:
    """Turn a payload's ``series`` + ``minutes`` into ``bars_by_date``.

    The payload stores columns (``close``/``volume`` aligned to ``minutes``);
    the measurement wants rows. This is the only place that translation is
    allowed to happen, so the tests and the page build the same structures.
    ``delta`` / ``cvd`` columns are picked up when present and aligned; columns
    of the wrong length raise rather than silently shifting every bar.
    """
    axis = list(minutes)
    out: dict[str, list[dict[str, Any]]] = {}

    for position, row in enumerate(series):
        if not isinstance(row, Mapping):
            raise ValueError(f"series[{position}] is not a dict")
        date = row.get("date")
        if not isinstance(date, str) or not date:
            raise ValueError(f"series[{position}] has no usable 'date'")

        close = row.get("close")
        if not isinstance(close, Sequence) or isinstance(close, (str, bytes)):
            raise ValueError(f"series[{position}] ({date}) close is not a list")
        if len(close) != len(axis):
            raise ValueError(
                f"series[{position}] ({date}) len(close)={len(close)} != len(minutes)={len(axis)}"
            )

        optional: dict[str, list[Any]] = {}
        for name in ("volume", "delta", "cvd"):
            column = row.get(name)
            if column is None:
                continue
            if not isinstance(column, Sequence) or isinstance(column, (str, bytes)):
                raise ValueError(f"series[{position}] ({date}) {name} is not a list")
            if len(column) != len(axis):
                raise ValueError(
                    f"series[{position}] ({date}) len({name})={len(column)} "
                    f"!= len(minutes)={len(axis)}"
                )
            optional[name] = list(column)

        bars: list[dict[str, Any]] = []
        for i, minute in enumerate(axis):
            value = close[i]
            if value is None:  # gap, not a bar
                continue
            bar: dict[str, Any] = {"minute": int(minute), "close": value}
            for name, column in optional.items():
                if column[i] is not None:
                    bar[name] = column[i]
            bars.append(bar)
        out[date] = bars

    return out
