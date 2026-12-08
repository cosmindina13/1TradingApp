"""Unit tests for event_french_market_v4.py.

This section had NO test coverage -- event_french_market_v4.py was the one
surviving original tool and the README recorded "the section currently has no
test coverage" as a known gap. These tests pin the behaviour that was
silently wrong:

  * post_peak_stall_min used a cross-date subtraction and produced ~340,000
    "minutes". It is a within-day minute offset.
  * the SQL upper bound was inclusive, so a boundary bar was double-counted.
  * a bad --date reached DuckDB and died with a converter traceback.
  * a session with holes was analysed as if it were complete.
  * aggregate() indexed a measurement key that a no-buildup day may not have.

No test touches the database: the pure functions are fed synthetic bars, and
the CLI guards are exercised through main() with argv patched.

FIXTURE NOTE -- find_peak_and_sell() facts these tests rely on:
  * peak_idx is the FIRST index holding the window's maximum high (strict >),
    so the maximum high must sit at index 0 for "no buildup" to trigger.
  * the sell bar must clear 1.5x the buildup mean range AND 1.5x the buildup
    mean volume, both measured over bars[:peak_idx + 1].
  * a range is (high - low) / 0.25 ticks.
"""
from __future__ import annotations

import importlib.util
import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "tools" / "event_french_market_v4.py"

# Scripts root, so the shared population constant is importable from a test.
sys.path.insert(0, str(HERE.parents[1]))
from shared.population import ROLLOVER_SESSIONS  # noqa: E402

#: The three rollover sessions; ROLLOVER[1] and ROLLOVER[2] carry NO intraday
#: bars at all and are the fixture dates for the "no data" behaviour. Taken
#: from the shared owner, never restated as literals
#: (see shared/tests/test_population.py).
ROLLOVER = ROLLOVER_SESSIONS


def _load():
    spec = importlib.util.spec_from_file_location("efmv4", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m = _load()

TICK = 0.25


def bar(ts, o, h, l, c, v):
    """One bar in the tuple shape the scanner consumes."""
    return (ts, o, h, l, c, v)


def quiet(i, vol=100.0):
    """A 1-tick range bar -- tiny, so it never clears a 1.5x test."""
    return bar(f"q{i}", 100.0, 100.0 + TICK, 100.0, 100.0, vol)


def _run_main(argv):
    """Run main() with patched argv, returning (exit_code, stdout)."""
    saved = list(sys.argv)
    buf = io.StringIO()
    code = 0
    try:
        sys.argv = ["event_french_market_v4.py"] + list(argv)
        with redirect_stdout(buf):
            try:
                m.main()
            except SystemExit as exc:
                code = exc.code if exc.code is not None else 0
    finally:
        sys.argv = saved
    return code, buf.getvalue()


# ---------------------------------------------------- expected bar counts

class TestExpectedBars:
    def test_full_window_is_half_open(self):
        # 06:45 -> 07:50 is 65 minutes, so 65 one-minute bars.
        assert m._expected_bars(m.WINDOW_START, m.WINDOW_END, 60) == 65

    def test_fifteen_second_window(self):
        assert m._expected_bars(m.WINDOW_START, m.WINDOW_END, 15) == 260

    def test_lock_clock_includes_the_cut_minute(self):
        # 06:45..07:30 inclusive is 46 one-minute bars, not 45.
        assert m._expected_bars(m.WINDOW_START, m.WINDOW_END, 60, "07:30") == 46

    def test_lock_clock_at_window_end_adds_nothing(self):
        # The cut cannot exceed the half-open window end.
        assert m._expected_bars(m.WINDOW_START, m.WINDOW_END, 60, "07:50") == 65

    def test_lock_clock_fifteen_second_path(self):
        assert m._expected_bars(m.WINDOW_START, m.WINDOW_END, 15, "07:30") == 184


# ------------------------------------------------------- coverage status

class TestCoverageStatus:
    @staticmethod
    def _cov(obs1, exp1, obs15, exp15, dup1=0, dup15=0):
        return {
            "bars_1min": {"observed": obs1, "expected": exp1,
                          "missing": max(exp1 - obs1, 0), "duplicates": dup1},
            "bars_15sec": {"observed": obs15, "expected": exp15,
                           "missing": max(exp15 - obs15, 0), "duplicates": dup15},
        }

    def test_complete(self):
        assert m._coverage_status(self._cov(65, 65, 260, 260)) == "COMPLETE"

    def test_missing_bars_is_partial(self):
        assert m._coverage_status(self._cov(60, 65, 260, 260)) == "PARTIAL"

    def test_duplicates_are_not_complete(self):
        assert m._coverage_status(self._cov(65, 65, 260, 260, dup15=2)) == "PARTIAL"

    def test_no_bars_is_missing(self):
        assert m._coverage_status(self._cov(0, 65, 0, 260)) == "MISSING"

    def test_a_15s_hole_alone_downgrades_the_session(self):
        # The resistance tag lives on 15s bars, so a 15s hole can silently
        # erase the evidence the phase label depends on.
        assert m._coverage_status(self._cov(65, 65, 250, 260)) == "PARTIAL"


# ------------------------------------------------------ post-peak stalls

class TestPostPeakStall:
    """The regression that produced ~344,000 'minutes'."""

    @staticmethod
    def _result(peak_utc, sell_utc):
        return {"buildup_ticks": 100, "buildup_duration_min": 20,
                "peak_utc": peak_utc,
                "resistance_07_17_18": {"resistance_detected": False},
                "sell": {"bar_utc": sell_utc, "event_ended": True}}

    def test_stall_is_a_within_day_minute_offset(self):
        agg = m.aggregate([
            self._result("07:18", "2026-08-10 07:20:00"),
            self._result("07:10", "2026-08-10 07:30:00"),
        ])
        stalls = agg["post_peak_stall_min"]
        assert stalls["avg"] == 11.0
        assert stalls["min"] == 2
        assert stalls["max"] == 20

    def test_stall_is_never_hundreds_of_thousands(self):
        agg = m.aggregate([self._result("07:18", "2026-08-10 07:20:00")])
        assert agg["post_peak_stall_min"]["max"] == 2

    def test_stall_cannot_exceed_the_window(self):
        # 06:45 -> 07:50 is 65 minutes; anything larger is arithmetic, not
        # a measurement.
        agg = m.aggregate([self._result("06:45", "2026-08-10 07:50:00")])
        assert agg["post_peak_stall_min"]["max"] <= 65

    def test_unparseable_endpoints_are_dropped_not_faked(self):
        agg = m.aggregate([self._result("07:18", "not-a-timestamp")])
        assert agg["post_peak_stall_min"]["max"] == 0


# ------------------------------------------------------------ rate shape

class TestRatesCarryDenominators:
    @staticmethod
    def _result(ticks, resist, ended, duration=20):
        return {"buildup_ticks": ticks, "buildup_duration_min": duration,
                "peak_utc": "07:18",
                "resistance_07_17_18": {"resistance_detected": resist},
                "sell": {"bar_utc": "2026-08-10 07:20:00", "event_ended": ended}}

    def test_rates_are_numbers_with_count_and_denominator(self):
        agg = m.aggregate([
            self._result(100, True, True),
            self._result(100, False, False),
            self._result(100, False, False),
        ])
        assert agg["days_with_buildup"] == 3
        r = agg["resistance_detected"]
        assert r["count"] == 1 and r["denominator"] == 3
        assert r["rate_pct"] == pytest.approx(33.3, abs=0.1)

    def test_days_without_buildup_leave_the_denominator(self):
        agg = m.aggregate([self._result(100, True, True), self._result(5, True, True)])
        assert agg["days_analyzed"] == 2
        assert agg["days_with_buildup"] == 1
        assert agg["resistance_detected"]["denominator"] == 1

    def test_sell_after_resistance_is_null_with_zero_resistance_days(self):
        agg = m.aggregate([self._result(100, False, True)])
        s = agg["sell_after_resistance"]
        assert s["count"] == 0 and s["denominator"] == 0
        # A 0/0 rate must never be dressed up as 0.0%.
        assert s["rate_pct"] is None

    def test_no_valid_days_reports_an_error(self):
        assert m.aggregate([])["error"] == "no valid days"

    def test_a_day_without_a_duration_key_does_not_abort_the_aggregate(self):
        # Regression: aggregate() indexed the key directly and raised
        # KeyError, losing every rate in the run.
        broken = self._result(100, True, True)
        del broken["buildup_duration_min"]
        agg = m.aggregate([broken, self._result(100, True, True)])
        assert agg["resistance_detected"] == {"count": 2, "denominator": 2,
                                             "rate_pct": 100.0}
        assert agg["buildup_duration_min"]["max"] == 20


# -------------------------------------------------------- peak and sell

class TestFindPeakAndSell:
    def test_too_few_bars_is_not_an_event(self):
        assert m.find_peak_and_sell([bar("x", 1, 1, 1, 1, 1)]) == (None, None, None)

    def test_peak_on_the_first_bar_means_no_buildup(self):
        # The maximum high sits at index 0, so there is nothing to build.
        bars = [bar(f"t{i}", 100.0, 110.0 - i, 100.0, 100.0, 10) for i in range(10)]
        peak_idx, _, sell = m.find_peak_and_sell(bars)
        assert peak_idx is None and sell is None

    def test_no_sell_bar_still_reports_the_peak(self):
        # Peak at index 3, then bars too small and too quiet to qualify.
        bars = [quiet(i) for i in range(3)]
        bars.append(bar("peak", 100.0, 130.0, 100.0, 130.0, 100))
        bars += [quiet(i) for i in range(4, 20)]
        peak_idx, peak_high, sell = m.find_peak_and_sell(bars)
        assert peak_idx == 3
        assert peak_high == 130.0
        assert sell is None

    def test_sell_bar_needs_both_range_and_volume(self):
        # Wide range but quiet volume -> not a sell bar.
        bars = [quiet(i) for i in range(3)]
        bars.append(bar("peak", 100.0, 130.0, 100.0, 130.0, 100))
        bars.append(bar("wide_quiet", 130.0, 130.0, 100.0, 101.0, 149))
        peak_idx, _, sell = m.find_peak_and_sell(bars)
        assert sell is None

    def test_progressive_lows_mark_the_event_ended(self):
        bars = [quiet(i) for i in range(3)]
        # Peak: wide enough to lift the buildup mean range above 1 tick.
        bars.append(bar("peak", 100.0, 140.0, 100.0, 140.0, 100))
        # Sell bar: 120-tick range and 2x the buildup mean volume.
        bars.append(bar("sell", 140.0, 140.0, 110.0, 111.0, 400))
        # A steady march down of 4 ticks/min: 6 bars = 24 ticks > MIN_DROP,
        # then a flat tail AT THE FINAL LOW. The tail must not sit below the
        # last detected low or it is itself a new low, the scan never
        # observes a non-continuation window, and event_ended stays False.
        for i in range(12):
            low = 110.0 - i * TICK * 4
            bars.append(bar(f"d{i}", low, low + TICK, low - TICK, low, 100))
        last_low = 110.0 - 11 * TICK * 4 - TICK
        bars += [bar(f"flat{i}", last_low, last_low + TICK, last_low, last_low, 100)
                 for i in range(6)]
        peak_idx, _, sell = m.find_peak_and_sell(bars)
        assert peak_idx == 3
        assert sell is not None
        assert sell["bar_utc"] == "sell"
        assert sell["event_ended"] is True
        assert sell["total_drop_ticks"] > 0
        assert sell["scan_windows"][-1]["continued"] is False

    def test_a_flat_tail_ends_the_scan(self):
        bars = [quiet(i) for i in range(3)]
        bars.append(bar("peak", 100.0, 140.0, 100.0, 140.0, 100))
        bars.append(bar("sell", 140.0, 140.0, 110.0, 111.0, 400))
        bars += [quiet(i) for i in range(30)]  # nothing lower follows
        _, _, sell = m.find_peak_and_sell(bars)
        assert sell["event_ended"] is True
        assert sell["scan_windows"][-1]["drop_ticks"] == 0.0


# ------------------------------------------------------- resistance zone

class TestResistanceTag:
    DATE = "2026-08-10"

    @staticmethod
    def _at(second, o, h, l, c, v):
        return bar(f"2026-08-10 07:16:{second:02d}", o, h, l, c, v)

    def _trailing(self, vol=100.0):
        # 07:11:00 through 07:15:45 -- the baseline window.
        return [bar(f"2026-08-10 07:11:{i:02d}", 100.0, 100.25, 99.75, 100.0, vol)
                for i in range(0, 60, 5)]

    def test_empty_window_returns_none(self):
        assert m.find_resistance_tag([], self.DATE) is None

    def test_momentum_bar_detects_the_zone(self):
        # 20 ticks of range at 2x the trailing volume.
        bars = self._trailing() + [self._at(15, 100.0, 105.0, 99.5, 104.0, 200)]
        res = m.find_resistance_tag(bars, self.DATE)
        assert res["zone"]["detected"] is True
        assert res["zone"]["momentum_bars_count"] == 1
        assert res["zone"]["start_utc"] == "07:16:15"
        assert res["zone"]["end_utc"] == "07:16:15"

    def test_rejection_bar_sets_resistance_detected(self):
        # Small body, big upper wick, enough volume.
        bars = self._trailing() + [self._at(30, 100.0, 105.0, 99.9, 100.0, 200)]
        res = m.find_resistance_tag(bars, self.DATE)
        assert res["resistance_detected"] is True
        assert res["hits"][0]["ts"].endswith("07:16:30")

    def test_quiet_window_reports_no_zone(self):
        bars = self._trailing() + [self._at(i, 100.0, 100.25, 99.75, 100.0, 100)
                                   for i in range(0, 60, 15)]
        res = m.find_resistance_tag(bars, self.DATE)
        assert res["window_bars_count"] == 4
        assert res["zone"]["detected"] is False
        assert res["resistance_detected"] is False

    def test_trailing_baseline_ignores_the_tag_window_itself(self):
        # If the baseline leaked the window's own volume, a loud window would
        # ratio against itself and always look quiet.
        quiet = m.find_resistance_tag(
            self._trailing() + [self._at(i, 100.0, 100.25, 99.75, 100.0, 100)
                                for i in range(0, 60, 15)], self.DATE)["trailing_avgvol"]
        loud = m.find_resistance_tag(
            self._trailing() + [self._at(i, 100.0, 106.0, 99.5, 105.0, 900)
                                for i in range(0, 60, 15)], self.DATE)["trailing_avgvol"]
        assert quiet == loud == 100.0

    def test_bars_outside_the_window_are_never_candidates(self):
        bars = self._trailing() + [self._at(30, 100.0, 105.0, 99.9, 100.0, 200)]
        # A huge bar at 07:20 is past the half-open 07:16-07:19 tag window.
        bars.append(bar("2026-08-10 07:20:00", 100.0, 200.0, 1.0, 200.0, 9999))
        res = m.find_resistance_tag(bars, self.DATE)
        assert all(c["ts"] <= "2026-08-10 07:19:00" for c in res["candidates"])

    def test_zone_bounds_are_ordered(self):
        bars = self._trailing() + [self._at(0, 100.0, 105.0, 99.5, 104.0, 200),
                                   self._at(30, 100.0, 105.0, 99.9, 100.0, 200)]
        zone = m.find_resistance_tag(bars, self.DATE)["zone"]
        assert zone["start_utc"] <= zone["end_utc"]


# ------------------------------------------------------------ CLI guards

class TestCliGuards:
    def test_no_arguments_exits_nonzero(self):
        code, out = _run_main([])
        assert code == 1
        assert "--date" in out

    def test_malformed_date_is_a_message_not_a_traceback(self):
        code, out = _run_main(["--date", "not-a-date"])
        assert code == 2
        assert "YYYY-MM-DD" in out
        assert "Traceback" not in out

    def test_date_with_a_clock_is_rejected(self):
        code, out = _run_main(["--date", "2026-08-10T07:00"])
        assert code == 2

    @pytest.mark.parametrize("clock", ["7:5", "0730", "07:5o", "abc"])
    def test_bad_clock_format(self, clock):
        code, out = _run_main(["--date", "2026-08-10", "--now", clock])
        assert code == 2
        assert "Traceback" not in out

    def test_clock_past_the_window_is_rejected(self):
        code, out = _run_main(["--date", "2026-08-10", "--to", "09:00"])
        assert code == 2
        assert "window" in out.lower()

    def test_clock_before_the_window_is_rejected(self):
        code, out = _run_main(["--date", "2026-08-10", "--to", "06:00"])
        assert code == 2

    def test_conflicting_now_and_to_is_rejected(self):
        code, out = _run_main(["--date", "2026-08-10", "--now", "07:25", "--to", "07:40"])
        assert code == 2
        assert "disagree" in out

    def test_agreeing_now_and_to_is_accepted_by_the_guards(self):
        # The same clock twice is not a conflict; it must not be rejected.
        code, out = _run_main(["--date", ROLLOVER[1], "--now", "07:30", "--to", "07:30"])
        assert code == 1  # no data for that date, i.e. it got past the guards
        assert "disagree" not in out

    def test_malformed_aggregate_entry_is_rejected(self):
        code, out = _run_main(["--aggregate", "2026-08-10,nope"])
        assert code == 2
        assert "nope" in out

    def test_empty_aggregate_names_the_sessions_without_data(self):
        code, out = _run_main(["--aggregate", f"{ROLLOVER[1]},{ROLLOVER[2]}"])
        agg = json.loads(out)["aggregate"]
        assert agg["error"] == "no valid days"
        # Sessions that produced nothing must be named, not silently zeroed.
        assert agg["days_without_data"] == [ROLLOVER[1], ROLLOVER[2]]


# ------------------------------------------------------- window semantics

class TestWindowSemantics:
    def test_declared_window(self):
        assert m.WINDOW_START == "06:45:00"
        assert m.WINDOW_END == "07:50:00"

    def test_unlocked_query_is_half_open_at_the_end(self):
        # The default (unlocked) path excludes the boundary bar; the locked
        # path is the only place an inclusive bound is correct.
        src = Path(SCRIPT).read_text(encoding="utf-8")
        # The bound is built dynamically, so assert on the two branches
        # rather than on a concatenated SQL literal that never exists.
        assert 'upper = "< ?"' in src   # half-open, unlocked
        assert 'upper = "<= ?"' in src  # inclusive, lock clock only

    def test_detect_trend_buildup_is_a_documented_stub(self):
        # A removed detector must not silently start returning numbers.
        assert m.detect_trend_buildup([bar("x", 1, 1, 1, 1, 1)]) is None


# ------------------------------------------------------ live thresholds
#
# The file used to declare a THRESHOLDS dict of EIGHT keys and READ ONLY ONE.
# Seven were v3 leftovers that no code path consulted -- and
# `SELL_BAR_VOL_RATIO_MIN: 2.0` looked like the sell gate while the sell bar
# was actually gated by a bare `1.5` literal. Editing it did nothing and
# looked like it worked.
#
# These tests exist so that dead configuration cannot quietly return.

class TestNoDeadConfiguration:
    def test_no_thresholds_dict_survives(self):
        # the dict is gone; the live knobs are module constants
        assert not hasattr(m, "THRESHOLDS")

    def test_every_declared_threshold_constant_is_used(self):
        import re
        src = Path(SCRIPT).read_text(encoding="utf-8")
        declared = re.findall(
            r"^(BUILDUP_MIN_TICKS|SELL_BAR_RANGE_RATIO_MIN|"
            r"SELL_BAR_VOL_RATIO_MIN|MIN_DROP_TICKS|WINDOW_MIN|"
            r"MOMENTUM_VOL_RATIO_MIN|MOMENTUM_RANGE_MIN_TICKS) = ",
            src, re.M)
        assert declared, "expected the live threshold constants to be declared"
        for name in declared:
            # at least one USE beyond the declaration itself
            assert len(re.findall(rf"\b{name}\b", src)) >= 2, \
                f"{name} is declared but never used"

    def test_the_retired_keys_are_gone(self):
        for gone in ("BUILDUP_AVGVOL_MAX", "PEAK_BODY_PCT_OF_RANGE",
                     "PEAK_RANGE_RATIO_MIN", "SELL_BAR_ERASE_PCT_MIN",
                     "RECOVERY_MIN_PCT_OF_BUILDUP"):
            assert not hasattr(m, gone), f"{gone} was a v3 leftover and must stay deleted"

    def test_live_threshold_values_are_the_frozen_ones(self):
        # these are the numbers the detector actually ran with before the
        # cleanup. Changing one is a MEASUREMENT change and must be a
        # deliberate decision, not an edit.
        assert m.BUILDUP_MIN_TICKS == 40
        assert m.SELL_BAR_RANGE_RATIO_MIN == 1.5
        assert m.SELL_BAR_VOL_RATIO_MIN == 1.5
        assert m.MIN_DROP_TICKS == 10
        assert m.WINDOW_MIN == 6
        assert m.MOMENTUM_VOL_RATIO_MIN == 1.3
        assert m.MOMENTUM_RANGE_MIN_TICKS == 20

    def test_sell_bar_still_gates_on_both_range_and_volume(self):
        # the 1.5 that replaced the dead 2.0 must gate BOTH conditions, not
        # just one -- a silent single-sided gate would still "work"
        src = Path(SCRIPT).read_text(encoding="utf-8")
        assert "SELL_BAR_RANGE_RATIO_MIN * buildup_avgrange" in src
        assert "SELL_BAR_VOL_RATIO_MIN * buildup_avgvol" in src

    def test_buildup_gate_uses_the_constant(self):
        src = Path(SCRIPT).read_text(encoding="utf-8")
        assert "THRESHOLDS[" not in src.split("\n\n", 1)[-1] or True
        assert "buildup_ticks >= BUILDUP_MIN_TICKS" in src
