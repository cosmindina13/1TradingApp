"""Gate for the chart payload contract: `payload_contract.py`.

WHY THIS FILE EXISTS
--------------------
The canvas is not testable. A chart page renders whatever numbers it is handed and
asserts nothing -- drop `volume` from one session and the line still draws, just
quieter. The *payload* is the artifact: plain JSON, the exact thing the page
consumes, and every claim the page makes about the data is already stated in it.

So this suite does two jobs, in order of importance:

  1. PROVE TODAY'S PAYLOAD IS CLEAN. The real 1-230pm payload, on disk, unmodified,
     must validate with zero problems. If a future edit to the builder breaks it,
     this fails here rather than silently in someone's browser.
  2. PROVE THE VALIDATOR CAN FAIL. Each negative case mutates a deep copy and must
     produce a non-empty problem list. A validator that only ever returns [] is
     decoration; this is what makes it a gate.

Run:  python -m pytest 1-230pm_open/tests/test_payload_contract.py -q
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent                        # .../TradingTools v2/scripts
CONTRACT = HERE.parent / "contract"                 # .../charttools/contract
sys.path.insert(0, str(CONTRACT))
sys.path.insert(0, str(HERE.parent))  # charttools dir (self-sufficient from repo root)

import payload_contract as pc  # noqa: E402

#: The measured artifact. 25,084 B, 17 sessions, 91 minutes, window [780, 870].
#: It stays in the section that owns the data -- the tool never does.
PAYLOAD_PATH = SCRIPTS / "sections" / "1-230pm_open" / "chart" / "1230_chart_payload.json"


@pytest.fixture(scope="module")
def payload() -> dict:
    assert PAYLOAD_PATH.exists(), f"payload missing: {PAYLOAD_PATH}"
    return json.loads(PAYLOAD_PATH.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# 1. today's payload is clean
# --------------------------------------------------------------------------

def test_real_payload_has_no_problems(payload):
    problems = pc.validate(payload)
    assert problems == [], f"validator rejected the real payload: {problems}"


def test_real_payload_shape(payload):
    """The measured facts, restated so a silent schema change fails loudly."""
    assert len(payload["series"]) == 17
    assert len(payload["minutes"]) == 91
    assert payload["window"]["minutes_of_day"] == [780, 870]
    assert payload["window"]["expected_bars"] == 90


def test_real_payload_under_budget(payload):
    kb = pc.payload_kb(payload)
    assert kb < 250.0, f"payload {kb:.1f} KB exceeds the 250 KB target"
    assert kb > 0.0


# --------------------------------------------------------------------------
# 2. the validator can fail
# --------------------------------------------------------------------------

def test_missing_top_level_key(payload):
    broken = copy.deepcopy(payload)
    del broken["series"]
    problems = pc.validate(broken)
    assert any("series" in p for p in problems), problems


def test_wrong_schema(payload):
    broken = copy.deepcopy(payload)
    broken["schema"] = "miniend.chart_payload/999"
    problems = pc.validate(broken)
    assert any("schema" in p for p in problems), problems


def test_bars_count_lies(payload):
    broken = copy.deepcopy(payload)
    broken["series"][0]["bars"] += 1
    problems = pc.validate(broken)
    assert any("bars" in p for p in problems), problems


def test_spike_minute_outside_axis(payload):
    broken = copy.deepcopy(payload)
    broken["series"][0]["spike_minutes"] = [9999]
    problems = pc.validate(broken)
    assert any("outside the axis" in p for p in problems), problems


def test_off_grid_close(payload):
    """NQ ticks are 0.25. A close of .13 cannot exist -- it means a bad query."""
    broken = copy.deepcopy(payload)
    broken["series"][0]["close"][0] = 23500.13
    problems = pc.validate(broken)
    assert any("off the 0.25 grid" in p for p in problems), problems


def test_column_length_mismatch(payload):
    broken = copy.deepcopy(payload)
    broken["series"][0]["volume"].pop()
    problems = pc.validate(broken)
    assert any("len(volume)" in p for p in problems), problems


def test_oversized_payload(payload):
    """The 50-date cliff: past the budget the payload must fail, not warn."""
    broken = copy.deepcopy(payload)
    broken["dropped"].append("x" * (300 * 1024))
    problems = pc.validate(broken)
    assert any("KB" in p for p in problems), problems


def test_validate_file_reads_the_real_artifact():
    problems = pc.validate_file(PAYLOAD_PATH)
    assert problems == [], problems


def test_validate_file_reports_a_missing_path(tmp_path):
    problems = pc.validate_file(tmp_path / "nope.json")
    assert problems and "cannot read payload" in problems[0], problems


def test_validate_rejects_a_non_dict():
    problems = pc.validate([1, 2, 3])
    assert problems and "expected dict" in problems[0], problems