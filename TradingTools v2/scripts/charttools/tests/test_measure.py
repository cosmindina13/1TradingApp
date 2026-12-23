"""Gate for the interval measurement: `measure_interval`.

WHY THIS FILE EXISTS
--------------------
The number this module returns is the number a trader acts on, and it is
produced by floating-point arithmetic over a timestamp axis. Both of those are
places where a result can be *plausible* and still wrong: 20 minutes measured
as 21, a boundary bar counted twice, "61 ticks" one run and "61.00000000001"
the next. So the numbers here are computed by hand, in a comment, and asserted
exactly -- a hand-counted fixture is the only thing that can catch "the rule was
implemented differently than it was defined".

The suite covers four separate claims:

  1. ARITHMETIC  -- a hand-built 20-bar fixture with the tick sums worked out
                    on paper. If the definition drifts, this fails with a
                    number, not a mystery.
  2. HALF-OPEN   -- the bar stamped exactly at `b` is outside. Mutation-proof:
                    change that bar and the measurement must not move.
  3. DETERMINISM -- same input twice -> equal dicts *and* byte-identical
                    `json.dumps(..., sort_keys=True)`. Also: insertion order of
                    the dates must not matter.
  4. HONESTY     -- inputs are not mutated, and every malformed input raises
                    `ValueError` instead of returning a quietly wrong number.

Plus a smoke test over both real payloads on disk, because a contract that only
ever sees fixtures is not a contract with reality.

Run:  python -m pytest charttools/tests/test_measure.py -q
"""
from __future__ import annotations

import copy
import json
import math
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent  # .../TradingTools v2/scripts
sys.path.insert(0, str(SCRIPTS))

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # charttools dir (self-sufficient from repo root)
from contract import measure as m  # noqa: E402

PAYLOADS = (
    SCRIPTS / "sections" / "1-230pm_open" / "chart" / "1230_chart_payload.json",
    SCRIPTS / "sections" / "12-1pm_open" / "chart" / "1200_chart_payload.json",
)


# --------------------------------------------------------------------------
# fixtures: bars whose ticks were counted by hand
# --------------------------------------------------------------------------

#: 20 bars, minutes 795..814 (12:75 is 13:15 .. 13:34). Each value is the
#: integer tick move *of that bar* versus the bar before it. The first bar has
#: no predecessor, so it carries no move.
INCREMENTS = {
    795: None,   # 27600.00  (first bar -- no predecessor)
    796: +2,     # 27600.50
    797: -1,     # 27600.25
    798: +3,     # 27601.00
    799: 0,      # 27601.00
    800: +4,     # 27602.00   <- interval opens here: its move counts ("into")
    801: -4,     # 27601.00
    802: +3,     # 27601.75
    803: -2,     # 27601.25   <- the peak marker sits here
    804: +6,     # 27602.75   (largest single move inside the interval)
    805: +5,     # 27604.00
    806: -3,     # 27603.25
    807: +2,     # 27603.75
    808: +4,     # 27604.75
    809: -1,     # 27604.50
    810: +1,     # 27604.75   <- interval closes here: EXCLUDED ([800, 810))
    811: +2,     # 27605.25
    812: -3,     # 27604.50
    813: +5,     # 27605.75
    814: -2,     # 27605.25
}

START_PRICE = 27600.0


def _bars_from_increments() -> list[dict]:
    """Materialise the fixture: dict bars, on the 0.25 grid."""
    bars: list[dict] = []
    price = START_PRICE
    for minute in sorted(INCREMENTS):
        step = INCREMENTS[minute]
        if step is not None:
            price += step * m.TICK
        bars.append({"minute": minute, "close": round(price, 2), "volume": 100 + minute})
    return bars


#: The three lines a user would drop: 13:20 -> 13:30, marker at 13:23.
LINES = [
    {"id": "L1", "t": "13:20", "role": "delimiter"},
    {"id": "L2", "t": "13:30", "role": "delimiter"},
    {"id": "L3", "t": "13:23", "role": "marker"},
]
SPEC = {"between": ["L1", "L2"], "peak": "L3", "unit": "ticks"}


@pytest.fixture()
def one_date() -> dict:
    return {"2026-08-03": _bars_from_increments()}


def _measure(bars_by_date, lines=LINES, spec=SPEC):
    return m.measure_interval(bars_by_date, lines, spec)["m1"]


# --------------------------------------------------------------------------
# 1. tick arithmetic, counted by hand
# --------------------------------------------------------------------------

def test_fixture_is_on_the_tick_grid():
    """NQ closes are multiples of 0.25; the fixture must be too, or it proves nothing."""
    bars = _bars_from_increments()
    for bar in bars:
        ticks = bar["close"] / m.TICK
        assert abs(ticks - round(ticks)) < 1e-9, bar


def test_hand_counted_ticks(one_date):
    """The whole measurement, with every number worked out on paper.

    before [13:20, 13:23) = bars 800,801,802 = 4 + 4 + 3 = 11 ticks
    after  [13:23, 13:30) = bars 803..809   = 2+6+5+3+2+4+1 = 23 ticks
    inside                = 11 + 23 = 34 ticks over 10 bars -> mean 3.4
    ratio                 = largest 6 / 3.4 = 1.76470588... -> 1.7647
    side                  = 803 < midpoint 805 -> "before"
    """
    result = _measure(one_date)

    assert result["duration_min"] == 10
    assert result["ticks_before_peak"] == 11
    assert result["ticks_after_peak"] == 23
    assert result["ticks_before_peak"] + result["ticks_after_peak"] == 34
    assert result["peak_ratio_vs_interval"] == 1.7647
    assert result["side_of_peak"] == "before"
    assert result["n_dates"] == 1


def test_bar_at_the_delimiter_contributes_its_own_move(one_date):
    """The move *into* the interval belongs to the bar at `a`.

    Bar 799 sits outside the interval, so moving it changes exactly one thing:
    the move of the bar at 800, which is inside. 4 ticks -> 8 ticks, so the
    before-sum must go 11 -> 15. An implementation that started at a+1 would
    still read 11 and fail here.
    """
    bars = copy.deepcopy(one_date["2026-08-03"])
    for bar in bars:
        if bar["minute"] == 799:
            bar["close"] = bar["close"] - 1.0  # 1 point == 4 ticks further away

    result = _measure({"2026-08-03": bars})
    assert result["ticks_before_peak"] == 15


def test_ticks_are_points_over_025(one_date):
    """10 points of range must read as 40 ticks, not 10 and not 40.0 dollars."""
    result = _measure(one_date)
    points = (result["ticks_before_peak"] + result["ticks_after_peak"]) * m.TICK
    assert points == 8.5  # 34 ticks * 0.25
    assert result["ticks_after_peak"] * m.TICK == 5.75


def test_side_of_peak_before_after_at(one_date):
    """`side_of_peak` is the marker against the interval midpoint, nothing else."""
    before = _measure(one_date)
    assert before["side_of_peak"] == "before"  # 13:23 vs midpoint 13:25

    at_lines = [LINES[0], {"id": "L2", "t": "13:30", "role": "delimiter"},
                {"id": "L3", "t": "13:25", "role": "marker"}]
    assert _measure(one_date, lines=at_lines)["side_of_peak"] == "at"

    after_lines = [LINES[0], {"id": "L2", "t": "13:30", "role": "delimiter"},
                   {"id": "L3", "t": "13:28", "role": "marker"}]
    assert _measure(one_date, lines=after_lines)["side_of_peak"] == "after"


def test_split_moves_with_the_marker(one_date):
    """Moving the marker only moves ticks between before and after; never the total."""
    base = _measure(one_date)
    later = _measure(
        one_date,
        lines=[LINES[0], {"id": "L2", "t": "13:30", "role": "delimiter"},
               {"id": "L3", "t": "13:27", "role": "marker"}],
    )
    assert later["ticks_before_peak"] > base["ticks_before_peak"]
    assert later["ticks_after_peak"] < base["ticks_after_peak"]
    assert (later["ticks_before_peak"] + later["ticks_after_peak"]
            == base["ticks_before_peak"] + base["ticks_after_peak"] == 34)


def test_duration_is_a_minus_b_not_the_bar_count():
    """13:20 -> 13:40 is 20 minutes: 21 stamps span it, 20 bars fit in it."""
    closes = [27600.0 + (0.25 if i % 2 else 0.0) for i in range(91)]
    bars = [{"minute": 780 + i, "close": value, "volume": 1}
            for i, value in enumerate(closes)]
    result = _measure(
        {"2026-08-03": bars},
        lines=[{"id": "L1", "t": "13:20", "role": "delimiter"},
               {"id": "L2", "t": "13:40", "role": "delimiter"},
               {"id": "L3", "t": "13:30", "role": "marker"}],
    )
    assert result["duration_min"] == 20


# --------------------------------------------------------------------------
# 2. half-open boundary
# --------------------------------------------------------------------------

def test_bar_at_b_is_excluded(one_date):
    """Mutating the bar stamped exactly at `b` must not change the measurement."""
    base = _measure(one_date)

    bars = copy.deepcopy(one_date["2026-08-03"])
    for bar in bars:
        if bar["minute"] == 810:  # 13:30 == b, outside [a, b)
            bar["close"] = bar["close"] + 100.0  # +400 ticks of violence

    mutated = _measure({"2026-08-03": bars})

    assert mutated["ticks_before_peak"] == base["ticks_before_peak"] == 11
    assert mutated["ticks_after_peak"] == base["ticks_after_peak"] == 23
    assert mutated["peak_ratio_vs_interval"] == base["peak_ratio_vs_interval"]
    assert mutated["duration_min"] == base["duration_min"] == 10


def test_bar_at_a_is_included(one_date):
    """The mirror rule: the bar at `a` *is* inside, so mutating it must move the number."""
    base = _measure(one_date)

    bars = copy.deepcopy(one_date["2026-08-03"])
    for bar in bars:
        if bar["minute"] == 800:
            bar["close"] = bar["close"] + 2.0  # +8 ticks against its neighbour

    mutated = _measure({"2026-08-03": bars})
    assert mutated["ticks_before_peak"] == base["ticks_before_peak"] + 16  # +8 on 800, -8 on 801


def test_boundary_jump_at_b_cannot_leak_across_a_full_axis():
    """Two 10-point jumps placed exactly on/around `b` must stay out of `[a, b)`.

    Axis 780..870, interval 13:20..13:40 (800..820). The bar at 820 jumps 40
    ticks; the bar at 815 does not. If the interval were closed, the after-sum
    would pick up 40 ticks instead of 0.
    """
    closes = [27600.0] * 91
    closes[820 - 780] = 27610.0  # 13:40, exactly at b
    closes[821 - 780] = 27610.0  # 13:41, outside too
    bars = [{"minute": 780 + i, "close": value, "volume": 1}
            for i, value in enumerate(closes)]

    result = _measure(
        {"2026-08-03": bars},
        lines=[{"id": "L1", "t": "13:20", "role": "delimiter"},
               {"id": "L2", "t": "13:40", "role": "delimiter"},
               {"id": "L3", "t": "13:30", "role": "marker"}],
    )
    assert result["duration_min"] == 20
    assert result["ticks_before_peak"] == 0
    assert result["ticks_after_peak"] == 0
    assert result["peak_ratio_vs_interval"] is None  # flat: mean 0, not a ZeroDivision


# --------------------------------------------------------------------------
# 3. determinism
# --------------------------------------------------------------------------

def test_two_calls_are_equal_and_byte_identical(one_date):
    """Same input -> same dict -> same bytes. This is the whole contract."""
    first = m.measure_interval(one_date, LINES, SPEC)
    second = m.measure_interval(one_date, LINES, SPEC)

    assert first == second
    assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)
    assert json.dumps(first, sort_keys=True, allow_nan=False)


def test_date_insertion_order_does_not_matter():
    """Python dicts are insertion-ordered; the result must not be order-dependent."""
    bars = _bars_from_increments()
    forward = {"2026-08-03": copy.deepcopy(bars), "2026-08-04": copy.deepcopy(bars)}
    reverse = {"2026-08-04": copy.deepcopy(bars), "2026-08-03": copy.deepcopy(bars)}

    assert (json.dumps(m.measure_interval(forward, LINES, SPEC), sort_keys=True)
            == json.dumps(m.measure_interval(reverse, LINES, SPEC), sort_keys=True))


def test_tuple_bars_match_dict_bars():
    """The positional form must produce the identical measurement, to the byte."""
    dict_bars = _bars_from_increments()
    tuple_bars = [(bar["minute"], bar["close"], bar["volume"]) for bar in dict_bars]

    from_dicts = m.measure_interval({"2026-08-03": dict_bars}, LINES, SPEC)
    from_tuples = m.measure_interval({"2026-08-03": tuple_bars}, LINES, SPEC)

    assert json.dumps(from_dicts, sort_keys=True) == json.dumps(from_tuples, sort_keys=True)
    assert from_dicts["m1"]["ticks_before_peak"] == 11


def test_floats_are_rounded_to_fixed_precision():
    """A messy close must not leak 15 digits of float noise into the result."""
    bars = [
        {"minute": 800, "close": 100.1},
        {"minute": 801, "close": 100.35},
        {"minute": 802, "close": 100.6},
    ]
    result = m.measure_interval(
        {"2026-08-03": bars},
        lines=[{"id": "L1", "t": "13:20", "role": "delimiter"},
               {"id": "L2", "t": "13:22", "role": "delimiter"},
               {"id": "L3", "t": "13:21", "role": "marker"}],
        measure_spec={"between": ["L1", "L2"], "peak": "L3"},
    )["m1"]
    for key in ("ticks_before_peak", "ticks_after_peak"):
        assert result[key] == round(result[key], m.PRECISION)
        assert len(str(float(result[key])).split(".")[-1]) <= m.PRECISION
    assert json.dumps(result, allow_nan=False)


# --------------------------------------------------------------------------
# 4. input immutability
# --------------------------------------------------------------------------

def test_inputs_are_not_mutated(one_date):
    bars_before = copy.deepcopy(one_date)
    lines_before = copy.deepcopy(LINES)
    spec_before = copy.deepcopy(SPEC)

    m.measure_interval(one_date, LINES, SPEC)

    assert one_date == bars_before
    assert LINES == lines_before
    assert SPEC == spec_before
    assert json.dumps(one_date, sort_keys=True) == json.dumps(bars_before, sort_keys=True)


def test_no_mutation_when_bars_are_tuples():
    """Tuple inputs (immutable leaves) must not be rewritten into lists."""
    tuple_bars = [(bar["minute"], bar["close"]) for bar in _bars_from_increments()]
    snapshot = [(t[0], t[1]) for t in tuple_bars]
    outer = {"2026-08-03": tuple_bars}
    m.measure_interval(outer, LINES, SPEC)
    assert outer["2026-08-03"] == snapshot
    assert all(isinstance(bar, tuple) for bar in outer["2026-08-03"])


# --------------------------------------------------------------------------
# 5. multi-date aggregation
# --------------------------------------------------------------------------

def test_dates_sum_ticks_and_average_the_rest(one_date):
    """Two identical dates: tick sums double, duration and ratio do not."""
    one = _measure(one_date)
    two = _measure({"2026-08-03": _bars_from_increments(),
                    "2026-08-04": _bars_from_increments()})

    assert two["ticks_before_peak"] == 2 * one["ticks_before_peak"]
    assert two["ticks_after_peak"] == 2 * one["ticks_after_peak"]
    assert two["duration_min"] == one["duration_min"]
    assert two["peak_ratio_vs_interval"] == one["peak_ratio_vs_interval"]
    assert two["n_dates"] == 2 and one["n_dates"] == 1


def test_dates_missing_a_stamp_do_not_contribute(one_date):
    """A date without a bar at `b` cannot be measured; it is skipped, not zero-filled."""
    complete = _bars_from_increments()
    truncated = [bar for bar in complete if bar["minute"] != 810]

    result = _measure({"2026-08-03": complete, "2026-08-04": truncated})
    assert result["n_dates"] == 1
    assert result["ticks_before_peak"] == 11
    assert result["duration_min"] == 10


def test_null_close_is_a_gap_not_a_bar(one_date):
    """A null close is dropped (as the payload's `bars` count does) and does not explode."""
    bars = [{"minute": 799, "close": 27601.0},
            {"minute": 800, "close": None},
            {"minute": 801, "close": 27602.0},
            {"minute": 802, "close": 27602.5}]
    result = m.measure_interval(
        {"2026-08-03": bars},
        lines=[{"id": "L1", "t": "13:21", "role": "delimiter"},
               {"id": "L2", "t": "13:22", "role": "delimiter"},
               {"id": "L3", "t": "13:21", "role": "marker"}],
        measure_spec={"between": ["L1", "L2"], "peak": "L3"},
    )["m1"]
    assert result["n_dates"] == 1
    assert result["duration_min"] == 1


def test_baseline_is_copied_from_the_spec():
    """The payload's spike_rule.baseline rides through untouched."""
    result = m.measure_interval(
        {"2026-08-03": _bars_from_increments()},
        LINES,
        {"between": ["L1", "L2"], "peak": "L3",
         "spike_rule": {"baseline": "hour_slot", "x": 1.3}},
    )["m1"]
    assert result["baseline"] == "hour_slot"


def test_baseline_is_none_when_absent(one_date):
    assert _measure(one_date)["baseline"] is None


def test_result_key_order_is_fixed(one_date):
    """Key insertion order is part of the contract: no `sort_keys` needed downstream."""
    result = _measure(one_date)
    assert list(result) == list(m.MEASUREMENT_KEYS)
    assert list(json.loads(json.dumps(result))) == list(m.MEASUREMENT_KEYS)


def test_peak_defaults_to_the_largest_move_when_no_marker(one_date):
    """No marker line -> the extremum is the biggest single move (bar 804, +6 ticks).

    before [13:20, 13:24) = 4 + 4 + 3 + 2 = 13
    after  [13:24, 13:30) = 6 + 5 + 3 + 2 + 4 + 1 = 21
    """
    result = m.measure_interval(
        one_date, LINES, {"between": ["L1", "L2"]}
    )["m1"]
    assert result["ticks_before_peak"] == 13
    assert result["ticks_after_peak"] == 21
    assert result["side_of_peak"] == "before"
    assert result["duration_min"] == 10


def test_multiple_measurements_are_keyed_in_order(one_date):
    """Two specs -> m1, m2; keys always present, always in spec order."""
    lines = LINES + [{"id": "L4", "t": "13:28", "role": "marker"}]
    out = m.measure_interval(
        one_date,
        lines,
        [{"between": ["L1", "L2"], "peak": "L3"},
         {"between": ["L1", "L2"], "peak": "L4"}],
    )
    assert list(out) == ["m1", "m2"]
    assert out["m1"]["duration_min"] == 10
    assert out["m1"]["side_of_peak"] == "before"
    assert out["m2"]["side_of_peak"] == "after"
    assert out["m1"]["ticks_before_peak"] != out["m2"]["ticks_before_peak"]


def test_delta_and_cvd_are_used_when_present():
    """delta/cvd are optional; when the bars carry them the measurement reports them."""
    bars = [
        {"minute": 799, "close": 27599.5, "delta": 2, "cvd": 98},
        {"minute": 800, "close": 27600.0, "delta": 5, "cvd": 100},
        {"minute": 801, "close": 27600.5, "delta": -3, "cvd": 97},
        {"minute": 802, "close": 27601.0, "delta": 8, "cvd": 105},
        {"minute": 803, "close": 27601.5, "delta": 1, "cvd": 106},
    ]
    result = m.measure_interval(
        {"2026-08-03": bars},
        lines=[{"id": "L1", "t": "13:20", "role": "delimiter"},
               {"id": "L2", "t": "13:23", "role": "delimiter"},
               {"id": "L3", "t": "13:21", "role": "marker"}],
        measure_spec={"between": ["L1", "L2"], "peak": "L3"},
    )["m1"]
    assert result["duration_min"] == 3
    assert result["delta_net"] == 10      # 5 - 3 + 8 over [13:20, 13:23)
    assert result["cvd_change"] == 5      # 105 - 100, first bar to last bar inside
    assert result["ticks_before_peak"] == 2   # bar 800 only
    assert result["ticks_after_peak"] == 4    # bars 801 + 802


def test_delta_keys_are_absent_not_zero_without_the_field(one_date):
    result = _measure(one_date)
    assert "delta_net" not in result
    assert "cvd_change" not in result


# --------------------------------------------------------------------------
# 6. error cases
# --------------------------------------------------------------------------

def test_unknown_line_id_in_between(one_date):
    with pytest.raises(ValueError, match="unknown line id 'L9'"):
        m.measure_interval(one_date, LINES, {"between": ["L1", "L9"], "peak": "L3"})


def test_unknown_line_id_in_peak(one_date):
    with pytest.raises(ValueError, match="unknown line id 'L9'"):
        m.measure_interval(one_date, LINES, {"between": ["L1", "L2"], "peak": "L9"})


def test_single_delimiter(one_date):
    with pytest.raises(ValueError, match="needs 2 delimiter lines"):
        m.measure_interval(
            one_date,
            [{"id": "L1", "t": "13:20", "role": "delimiter"},
             {"id": "L3", "t": "13:23", "role": "marker"}],
            SPEC,
        )


def test_reversed_delimiters(one_date):
    with pytest.raises(ValueError, match="reversed"):
        m.measure_interval(
            one_date,
            [{"id": "L1", "t": "13:30", "role": "delimiter"},
             {"id": "L2", "t": "13:20", "role": "delimiter"},
             {"id": "L3", "t": "13:25", "role": "marker"}],
            SPEC,
        )


def test_identical_delimiters(one_date):
    with pytest.raises(ValueError, match="empty interval"):
        m.measure_interval(
            one_date,
            [{"id": "L1", "t": "13:20", "role": "delimiter"},
             {"id": "L2", "t": "13:20", "role": "delimiter"},
             {"id": "L3", "t": "13:20", "role": "marker"}],
            SPEC,
        )


def test_non_numeric_close(one_date):
    bars = copy.deepcopy(one_date["2026-08-03"])
    bars[4]["close"] = "27602.00"
    with pytest.raises(ValueError, match="close must be numeric"):
        m.measure_interval({"2026-08-03": bars}, LINES, SPEC)


def test_nan_close_is_rejected(one_date):
    bars = copy.deepcopy(one_date["2026-08-03"])
    bars[4]["close"] = float("nan")
    with pytest.raises(ValueError, match="close must be numeric"):
        m.measure_interval({"2026-08-03": bars}, LINES, SPEC)


def test_minute_missing_from_axis(one_date):
    """A line outside the data's minute axis is a bug, not an empty reading."""
    with pytest.raises(ValueError, match="not present in the minute axis"):
        m.measure_interval(
            one_date,
            [{"id": "L1", "t": "13:20", "role": "delimiter"},
             {"id": "L2", "t": "13:41", "role": "delimiter"},
             {"id": "L3", "t": "13:23", "role": "marker"}],
            SPEC,
        )


def test_peak_outside_interval(one_date):
    with pytest.raises(ValueError, match="outside the half-open interval"):
        m.measure_interval(
            one_date,
            [{"id": "L1", "t": "13:20", "role": "delimiter"},
             {"id": "L2", "t": "13:30", "role": "delimiter"},
             {"id": "L3", "t": "13:31", "role": "marker"}],
            SPEC,
        )


def test_bad_time_stamp(one_date):
    with pytest.raises(ValueError, match="line time"):
        m.measure_interval(
            one_date,
            [{"id": "L1", "t": "25:20", "role": "delimiter"},
             {"id": "L2", "t": "13:30", "role": "delimiter"},
             {"id": "L3", "t": "13:23", "role": "marker"}],
            SPEC,
        )


def test_duplicate_line_id(one_date):
    with pytest.raises(ValueError, match="duplicate line id"):
        m.measure_interval(
            one_date,
            [{"id": "L1", "t": "13:20", "role": "delimiter"},
             {"id": "L1", "t": "13:30", "role": "delimiter"}],
            SPEC,
        )


def test_empty_bars_by_date():
    with pytest.raises(ValueError, match="empty"):
        m.measure_interval({}, LINES, SPEC)


def test_between_must_be_two_ids(one_date):
    with pytest.raises(ValueError, match="two line ids"):
        m.measure_interval(one_date, LINES, {"between": ["L1"], "peak": "L3"})


# --------------------------------------------------------------------------
# 7. real payloads
# --------------------------------------------------------------------------

@pytest.fixture(scope="module", params=PAYLOADS, ids=lambda p: p.parent.parent.name)
def payload(request):
    path = request.param
    assert path.exists(), f"payload missing: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def test_real_payload_measures(payload):
    """17 sessions, first minute -> last minute, marker in the middle.

    The payload's own window is half-open (`expected_bars == len(minutes) - 1`),
    which is the same rule this module applies to lines: duration must be
    `last - first`, not `len(minutes)`.
    """
    minutes = payload["minutes"]
    first, last = minutes[0], minutes[-1]
    middle = minutes[len(minutes) // 2]

    def hhmm(minute: int) -> str:
        return f"{minute // 60:02d}:{minute % 60:02d}"

    lines = [
        {"id": "L1", "t": hhmm(first), "role": "delimiter"},
        {"id": "L2", "t": hhmm(last), "role": "delimiter"},
        {"id": "L3", "t": hhmm(middle), "role": "marker"},
    ]
    bars_by_date = m.bars_from_series(payload["series"], minutes)
    result = m.measure_interval(
        bars_by_date,
        lines,
        {"between": ["L1", "L2"], "peak": "L3",
         "spike_rule": payload["spike_rule"]},
    )["m1"]

    assert result["n_dates"] == 17
    assert result["duration_min"] == last - first
    assert result["duration_min"] == payload["window"]["expected_bars"]
    assert result["baseline"] == payload["spike_rule"]["baseline"]

    for key in ("duration_min", "ticks_before_peak", "ticks_after_peak",
                "peak_ratio_vs_interval"):
        value = result[key]
        assert isinstance(value, (int, float)) and not isinstance(value, bool), key
        assert math.isfinite(float(value)), key

    assert result["ticks_before_peak"] > 0
    assert result["ticks_after_peak"] > 0
    assert result["peak_ratio_vs_interval"] > 1.0
    assert result["side_of_peak"] in ("before", "after", "at")


def test_real_payload_tick_sums_are_whole_ticks(payload):
    """Every close sits on the 0.25 grid, so no measurement can be fractional."""
    minutes = payload["minutes"]
    bars_by_date = m.bars_from_series(payload["series"], minutes)

    def hhmm(minute: int) -> str:
        return f"{minute // 60:02d}:{minute % 60:02d}"

    lines = [{"id": "L1", "t": hhmm(minutes[0]), "role": "delimiter"},
             {"id": "L2", "t": hhmm(minutes[-1]), "role": "delimiter"},
             {"id": "L3", "t": hhmm(minutes[len(minutes) // 2]), "role": "marker"}]
    result = m.measure_interval(
        bars_by_date, lines, {"between": ["L1", "L2"], "peak": "L3"}
    )["m1"]

    for key in ("ticks_before_peak", "ticks_after_peak"):
        assert float(result[key]).is_integer(), f"{key}={result[key]} is not whole ticks"


def test_real_payload_is_deterministic(payload):
    """Two passes over 17 real sessions must come out byte-identical."""
    minutes = payload["minutes"]

    def hhmm(minute: int) -> str:
        return f"{minute // 60:02d}:{minute % 60:02d}"

    bars_by_date = m.bars_from_series(payload["series"], minutes)
    lines = [{"id": "L1", "t": hhmm(minutes[0]), "role": "delimiter"},
             {"id": "L2", "t": hhmm(minutes[-1]), "role": "delimiter"},
             {"id": "L3", "t": hhmm(minutes[len(minutes) // 3]), "role": "marker"}]
    spec = {"between": ["L1", "L2"], "peak": "L3"}

    first = json.dumps(m.measure_interval(bars_by_date, lines, spec), sort_keys=True)
    second = json.dumps(m.measure_interval(bars_by_date, lines, spec), sort_keys=True)
    assert first == second
    assert first.count("NaN") == 0 and "Infinity" not in first
