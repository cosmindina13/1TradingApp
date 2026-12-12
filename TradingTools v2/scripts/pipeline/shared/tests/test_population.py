"""Population is shared and cannot drift back to a hardcoded date range.

THE DEFECT THIS PINS
--------------------
Nine tools in 09-10am and 10-11am each carried their own copy of

    WHERE instrument='NQ' AND bucket >= '2026-07-30' AND bucket < '2026-08-22'

That range returns SEVENTEEN dates, so nothing looked wrong -- but it is the
WRONG seventeen: it swaps the three real September sessions (09-01, 09-02,
09-15) for three overnight-rollover days (07-31, 08-05, 08-11) that contain
ZERO bars in the 08:30-10:00 window. The tools then printed "Done. 14
sessions" while appearing complete. A silently wrong population is worse than
a small one, because a count that looks right hides the missing rows.

    python -m pytest shared/tests/test_population.py -q
"""
from __future__ import annotations

import pathlib
import re
import sys
from datetime import datetime, time, timedelta

import pytest

SCRIPTS = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))

from shared.population import ROLLOVER_SESSIONS, usable_sessions
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)

#: the three real sessions the old range threw away
SEPTEMBER = ("2026-09-01", "2026-09-02", "2026-09-15")

#: tools that must source their population from shared/population.py
#: NOTE: 10-11am_open/event_length_measurer.py and event_phase_classifier.py
#: were removed when 10-11am_open was restructured (pre-2026-11-09).
#: They are no longer consumers, so they are not tested here.
CONSUMERS = (
    "09-10am_open/tools/legs.py",   # C2: merged leg owner (both threshold sets)
    # event_0900_0910_patterns.py was PROMOTED 2026-11-26 -> shared/opening_shape.py
    # (all anchors). The shared module takes the anchor as a parameter and gets
    # its dates from shared.population, so it is covered by the rglob sweep below
    # rather than by an explicit entry here.
    "09-10am_open/tools/event_0915_1000_patterns.py",
    "09-10am_open/tools/event_0919_drop_scanner.py",
    "09-10am_open/tools/event_london_opening.py",
    "07-09am_open/pipelines/scan_07_00am_opening.py",
    "07-09am_open/pipelines/scan_07_09am.py",
    "07-09am_open/pipelines/scan_opening_shape.py",
)


@pytest.fixture(scope="module")
def conn():
    import duckdb
    c = duckdb.connect(DB, read_only=True)
    yield c
    c.close()


def test_population_is_seventeen(conn):
    days, prov = usable_sessions(conn, "bars_1min")
    assert len(days) == 17, f"expected 17 usable sessions, got {len(days)}"
    assert prov["n_sessions"] == 17


def test_september_sessions_are_included(conn):
    """The specific rows the old hardcoded range discarded."""
    days, _ = usable_sessions(conn, "bars_1min")
    for d in SEPTEMBER:
        assert d in days, f"{d} was silently dropped by the population query"


def test_rollover_sessions_are_excluded(conn):
    days, prov = usable_sessions(conn, "bars_1min")
    for d in ROLLOVER_SESSIONS:
        assert d not in days
    assert set(prov["excluded_rollover"]) == set(ROLLOVER_SESSIONS)


@pytest.mark.parametrize("rel", CONSUMERS)
def test_consumer_has_no_hardcoded_date_range(rel):
    """No tool may re-inline the old range.

    The check reads the FILE TEXT, not behaviour, because a tool can keep a
    dead copy of the query and still appear correct in a smoke test.
    """
    src = (SCRIPTS / rel).read_text(encoding="utf-8")
    assert "usable_sessions(" in src, f"{rel} does not use shared/population.py"
    bad = re.findall(r"bucket\s*>=\s*'20\d\d-\d\d-\d\d'", src)
    assert not bad, f"{rel} still inlines a date range: {bad}"


def test_no_live_tool_inlines_a_date_range():
    """Whole-tree sweep.

    Excluded, deliberately:
      - .retired / .popfix_backup / __pycache__  (not live code)
      - population.py itself (its DOCSTRING quotes the old range as the
        warning; a guard that flags its own explanation is not a guard)
      - tests/ (this file quotes it for the same reason)
      - event_london_open_v1.py -- SUPERSEDED and snapshot-hashed. It keeps
        the original text so it can still be read for what the core lacks.
        If it is ever revived, it must be migrated first.
    """
    offenders = []
    for p in SCRIPTS.rglob("*.py"):
        sp = str(p)
        if ".retired" in sp or ".popfix_backup" in sp or "__pycache__" in sp:
            continue
        rel = str(p.relative_to(SCRIPTS)).replace("\\", "/")
        if p.name == "population.py" or "/tests/" in f"/{rel}":
            continue
        if rel.endswith("event_london_open_v1.py"):
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        if re.search(r"bucket\s*>=\s*'20\d\d-\d\d-\d\d'", t):
            offenders.append(rel)
    assert not offenders, f"date range reintroduced in: {offenders}"


# ---------------------------------------------------------------------------
# table whitelist + window-aware completeness (2026-11-17)
# ---------------------------------------------------------------------------

#: The 17 usable sessions the published 07-09am numbers were measured on.
EXPECTED_SESSIONS = (
    "2026-07-30", "2026-08-03", "2026-08-04", "2026-08-06", "2026-08-07",
    "2026-08-10", "2026-08-12", "2026-08-13", "2026-08-14", "2026-08-17",
    "2026-08-18", "2026-08-19", "2026-08-20", "2026-08-21", "2026-09-01",
    "2026-09-02", "2026-09-15",
)

#: The default provenance shape. `first`/`last` are APPENDED -- the six older
#: keys must never be removed or reordered, because every caller stores this
#: dict verbatim as its artifact's own `population` block.
PROV_KEYS = ["query", "table", "all_dates_in_table", "excluded_rollover",
             "n_sessions", "sessions", "first", "last"]


def test_table_whitelist_rejects_unknown_table(conn):
    """The table name is interpolated into SQL, so it is whitelisted."""
    with pytest.raises(ValueError):
        usable_sessions(conn, "bars_5min")


def test_default_call_still_returns_seventeen(conn):
    """No window, no min_bars -> same roster, same keys plus first/last."""
    days, prov = usable_sessions(conn, "bars_1min")
    assert len(days) == 17
    assert list(prov) == PROV_KEYS
    assert prov["first"] == "2026-07-30"
    assert prov["last"] == "2026-09-15"
    assert "excluded_incomplete" not in prov


def test_window_rule_drops_only_the_incomplete_date():
    """A date can be dense OUTSIDE 07:00-09:00 and still be unusable.

    The synthetic incomplete date carries 200 bars at 10:00 and one at 06:00 --
    more than min_bars in total -- so only an IN-WINDOW count can drop it. That
    is the difference between this rule and a total-bar count.
    """
    import duckdb

    con = duckdb.connect(":memory:")
    try:
        con.execute("CREATE TABLE bars_1min (instrument VARCHAR, bucket TIMESTAMP)")
        rows = []
        for day, in_window in (("2026-01-05", 120), ("2026-01-06", 10)):
            midnight = datetime.fromisoformat(day)
            rows.append(("NQ", midnight + timedelta(hours=6)))
            rows.extend(("NQ", midnight + timedelta(hours=7, minutes=i))
                        for i in range(in_window))
            rows.extend(("NQ", midnight + timedelta(hours=10, minutes=i))
                        for i in range(200))
        con.executemany("INSERT INTO bars_1min VALUES (?, ?)", rows)

        days, prov = usable_sessions(
            con, "bars_1min",
            window_utc=(time(7, 0), time(9, 0)), min_bars=115)
        assert days == ["2026-01-05"], days
        assert prov["excluded_incomplete"] == ["2026-01-06"]
        assert prov["window_utc"] == ["07:00", "09:00"]
        assert prov["min_bars"] == 115
        assert prov["n_sessions"] == 1
        assert prov["all_dates_in_table"] == 2
        assert prov["excluded_rollover"] == []
        assert prov["first"] == prov["last"] == "2026-01-05"

        # backward compatible: with no rule at all, both dates survive
        days_all, prov_all = usable_sessions(con, "bars_1min")
        assert days_all == ["2026-01-05", "2026-01-06"]
        assert "excluded_incomplete" not in prov_all
    finally:
        con.close()


def test_scan_07_09am_surviving_dates_are_unchanged():
    """The migrated load() must keep exactly the published roster.

    17 dates and 18,261 1-minute bars: those are the numbers the rendered
    07-09am report was measured on, so a drift here is report drift.
    """
    import importlib.util

    path = SCRIPTS / "07-09am_open" / "pipelines" / "scan_07_09am.py"
    spec = importlib.util.spec_from_file_location("scan_07_09am_pinned", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sessions = module.load()
    assert sorted(sessions) == list(EXPECTED_SESSIONS)
    assert sum(len(bars) for bars in sessions.values()) == 18261
