"""Tests for the Phase 2 OUTCOMES stage and its companion renderer.

Four contracts are pinned here, because each was a way the evidence could lie:

1. **Window literals** — `pipelines/outcomes.py` declares its own copies of the
   caller-supplied windows. They must match `tools/consumption_0910.py` exactly,
   or the same session is measured over two different clocks.
2. **Grade thresholds** — the HELD / PARTIAL / FULL line lives in
   `shared/consumption.py` (50 %, 100 %). The test calls that function; it never
   re-implements a threshold.
3. **Denominators** — every published rate must name the population it divides
   by: 17 usable sessions, and the rollover sessions are not among them.
4. **Renderer isolation** — the companion renderer writes ONE file,
   `09-10am_outcomes.md`, and never touches `09-10am.md` / `.html`.

Style follows the other files in this folder: modules are loaded by file path with
`importlib.util.spec_from_file_location`, no package context, plain pytest functions.
"""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

SECTION = Path(__file__).resolve().parents[1]
SCRIPTS = SECTION.parent  # scripts/ — holds shared/
OUTCOMES_PIPELINE = SECTION / "pipelines" / "outcomes.py"
OUTCOMES_RENDERER = SECTION / "renderers" / "compose_outcomes.py"
CONSUMPTION_TOOL = SECTION / "tools" / "consumption_0910.py"
FINDINGS = SECTION / "findings" / "outcomes_0910.json"
NORMALIZED = SECTION / "event_data" / "normalized" / "outcomes"
REPORTS = SECTION / "reports"

#: overnight-rollover days: no session exists for them, so they must not appear
ROLLOVER_DAYS = ("2026-07-31", "2026-08-05", "2026-08-11")

GRADE_KEYS = ("HELD", "PARTIAL", "FULL")
RESOLUTION_KEYS = ("RESOLVED_DOWN", "RESOLVED_UP", "CHOPPED", "NO_PEAK")
COVERAGE_STATES = {"COMPLETE", "PARTIAL", "MISSING"}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader, path
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_or_skip(name, path, why):
    """Load a module by path, skipping the test if its imports are unavailable."""
    try:
        return load_module(name, path)
    except ImportError as exc:  # pragma: no cover - environment guard
        pytest.skip(f"{why}: {exc}")


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def evidence():
    if not FINDINGS.exists():
        pytest.skip(f"{FINDINGS} not built yet — run the outcomes stage first")
    return json.loads(FINDINGS.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# 1. window constants
# --------------------------------------------------------------------------

def test_window_constants_match_the_consumption_adapter():
    tool = load_or_skip("consumption_0910_tool", CONSUMPTION_TOOL,
                        f"cannot import {CONSUMPTION_TOOL.name} (duckdb / shared.*)")
    pipeline = load_or_skip("outcomes_pipeline_windows", OUTCOMES_PIPELINE,
                            "cannot import pipelines/outcomes.py")

    # the five window pairs the adapter supplies and the pipeline mirrors
    pairs = {
        "scan": ("SCAN_LO", "SCAN_HI"),
        "search": ("SEARCH_LO", "SEARCH_HI"),
        "pre": ("PRE_LO", "PRE_HI"),
        "resolution": ("RES_LO", "RES_HI"),
        "fetch": ("FETCH_LO", "FETCH_HI"),
    }
    for label, (lo, hi) in pairs.items():
        assert (getattr(pipeline, lo), getattr(pipeline, hi)) == \
               (getattr(tool, lo), getattr(tool, hi)), \
            f"{label} window drifted from tools/consumption_0910.py"

    # the section's own split: peak ends 09:35, post window starts there
    assert pipeline.PEAK_LO == 540, "PEAK_LO must be 09:00"
    assert pipeline.PEAK_HI == 575, "PEAK_HI must be 09:35"
    assert pipeline.POST_LO == 575, "POST_LO must be 09:35"
    assert pipeline.POST_HI == 630, "POST_HI must be 10:30"

    # the fetch window brackets every measurement window
    assert (pipeline.FETCH_LO < pipeline.SCAN_LO
            <= pipeline.SEARCH_LO < pipeline.PEAK_HI <= pipeline.SCAN_HI)

    assert pipeline.NO_PEAK_MIN_PCT == 0.10


# --------------------------------------------------------------------------
# 2. shared grade mapping
# --------------------------------------------------------------------------

def test_grade_mapping_uses_the_shared_thresholds():
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    from shared.consumption import FULL, HELD, PARTIAL, grade_wipe

    # 50 % is the notability line, 100 % the success cap — both live in shared/
    assert grade_wipe(0.0)["status"] == HELD
    assert grade_wipe(49.9)["status"] == HELD
    assert grade_wipe(50.0)["status"] == PARTIAL
    assert grade_wipe(99.9)["status"] == PARTIAL
    assert grade_wipe(100.0)["status"] == FULL
    assert grade_wipe(250.0)["status"] == FULL

    # an ungraded wipe is reported as such, not silently graded HELD
    assert grade_wipe(None)["graded"] is False


# --------------------------------------------------------------------------
# 3. denominators
# --------------------------------------------------------------------------

def test_every_published_rate_carries_a_denominator():
    data = evidence()
    population = data["population"]
    assert population["n_sessions"] == 17
    assert population["n_sessions"] == len(population["sessions"])

    summary = data["summary"]

    # --- consumption: graded over the ones that could be graded -------------
    consumption = summary["consumption"]
    assert consumption["n_sessions"] == 17
    assert isinstance(consumption["n_graded"], int) and consumption["n_graded"] > 0
    counts = consumption["status_counts"]
    assert sum(counts.values()) == consumption["n_graded"]
    for label in GRADE_KEYS:
        assert label in counts, label

    # --- resolution: every session lands in exactly one bucket -------------
    resolution = summary["resolution"]
    assert resolution["n_sessions"] == 17
    rcounts = resolution["status_counts"]
    assert set(rcounts) == set(RESOLUTION_KEYS)
    assert sum(rcounts.values()) == 17
    assert resolution["n_timed"] == \
        rcounts["RESOLVED_DOWN"] + rcounts["RESOLVED_UP"]

    # --- give-back: the denominator is the sessions WITH a leg ------------
    giveback = summary["giveback"]
    assert giveback["n_with_leg"] == 17 - rcounts["NO_PEAK"]
    assert giveback["n_with_leg"] > 0
    assert re.fullmatch(r"\d{2}:\d{2}", giveback["median_clock_utc"])

    # --- per-session evidence: coverage named, not implied ----------------
    files = sorted(NORMALIZED.glob("*.json"))
    assert files, f"no per-session records under {NORMALIZED}"
    for path in files:
        coverage = json.loads(path.read_text(encoding="utf-8"))["coverage"]
        assert coverage["expected_bars"] == 120, path.name
        assert coverage["status"] in COVERAGE_STATES, path.name
        if coverage["status"] == "COMPLETE":
            assert coverage["observed_bars"] == coverage["expected_bars"], path.name

    # --- rollover days are excluded, not silently "missing" ---------------
    sessions = set(population["sessions"])
    for day in ROLLOVER_DAYS:
        assert day not in sessions, day


# --------------------------------------------------------------------------
# 4. renderer writes only its own file
# --------------------------------------------------------------------------

def test_outcomes_renderer_never_writes_the_main_report(tmp_path):
    renderer = load_module("compose_outcomes_renderer", OUTCOMES_RENDERER)

    main_report = REPORTS / "09-10am.md"
    html_report = REPORTS / "09-10am.html"
    before_md5 = md5(main_report)
    before_html = (html_report.stat().st_mtime_ns, html_report.read_bytes()) \
        if html_report.exists() else None

    text = renderer.render(SECTION / "event_data")
    written = renderer.write(text, tmp_path, SECTION / "event_data")

    # exactly one file, and it is the companion
    assert written == [tmp_path / "09-10am_outcomes.md"]
    assert written[0].exists()
    assert renderer.REPORT_NAME == "09-10am_outcomes.md"
    for path in written:
        assert path.name != "09-10am.md", "renderer wrote the main report"
        assert path.parent == tmp_path, "renderer wrote outside the tmp reports dir"

    # the real reports were not touched
    assert md5(main_report) == before_md5, "reports/09-10am.md changed"
    if before_html is not None:
        assert (html_report.stat().st_mtime_ns, html_report.read_bytes()) == before_html, \
            "reports/09-10am.html changed"

    # five chapters, matching the companion shape
    assert text.count("\n## ") == 5
