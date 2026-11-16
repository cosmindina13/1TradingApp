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

import pytest

SCRIPTS = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))

from shared.population import ROLLOVER_SESSIONS, usable_sessions

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"

#: the three real sessions the old range threw away
SEPTEMBER = ("2026-09-01", "2026-09-02", "2026-09-15")

#: tools that must source their population from shared/population.py
#: NOTE: 10-11am_open/event_length_measurer.py and event_phase_classifier.py
#: were removed when 10-11am_open was restructured (pre-2026-11-09).
#: They are no longer consumers, so they are not tested here.
CONSUMERS = (
    "09-10am_open/tools/legs.py",   # C2: merged leg owner (both threshold sets)
    "09-10am_open/tools/event_0900_0910_patterns.py",
    "09-10am_open/tools/event_0915_1000_patterns.py",
    "09-10am_open/tools/event_0919_drop_scanner.py",
    "09-10am_open/tools/event_box_pattern_scanner.py",
    "09-10am_open/tools/event_london_opening.py",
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


@pytest.mark.xfail(strict=True,
                   reason="DEFERRED: 07-09am_open/pipelines/scan_07_00am_opening.py still inlines "
                          "a date range. Ticket: 07-09am_open/docs/TICKET_hardcoded_date_range.md. "
                          "strict=True -> this turns into an XPASS failure the day it is fixed, "
                          "which is the alarm to delete this marker.")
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
