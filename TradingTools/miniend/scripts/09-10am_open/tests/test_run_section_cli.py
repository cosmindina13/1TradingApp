"""Regression tests for the canonical `run_section.py` contract (Phase C1/C10).

Two behaviours are covered, because both were silently wrong before the rewrite:

1. **Stage targeting** — `--only <stage>` must address exactly one of the
   `STAGES` keys, and an unknown key must fail loudly (exit 2) instead of
   falling through to a full rebuild.
2. **`--date` is a READ** — the section's stages are cross-session, so a
   one-date run must leave `event_data/` byte-identical. A rebuild here would
   replace the 17-session denominator with n=1 and corrupt every published
   percentage.

Style follows the other files in this folder: import the module by path with
`importlib.util.spec_from_file_location`, no package context.
"""
import hashlib
import importlib.util
from pathlib import Path

import pytest

SECTION = Path(__file__).resolve().parents[1]
RUN_SECTION = SECTION / "run_section.py"


def load_runner():
    spec = importlib.util.spec_from_file_location("run_section_0910", RUN_SECTION)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def evidence_digest() -> dict[str, str]:
    """md5 of every file in the section, keyed by relative path.

    Evidence now lives in DuckDB, so this watches the whole section (reports,
    findings files, code) rather than a per-date folder: any file a `--date`
    run writes shows up here.
    """
    out = {}
    for path in sorted(SECTION.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or ".retired" in path.parts:
            continue
        out[str(path.relative_to(SECTION))] = hashlib.md5(path.read_bytes()).hexdigest()
    return out


runner = load_runner()


# --------------------------------------------------------------------------
# stage maps
# --------------------------------------------------------------------------

def test_stages_cover_the_two_build_steps():
    # V2 Phase C1 merged `context` + `recurrence` into one `volume_context` stage.
    assert set(runner.STAGES) == {"build", "volume_context", "outcomes"}
    # Phase 2: the outcomes stage runs AFTER the stage whose evidence it extends.
    assert list(runner.STAGES)[-1] == "outcomes"
    # E: the buffer is an OPTIONAL stage, runnable by name, never in the default chain.
    assert set(runner.OPTIONAL_STAGES) == {"buffer"}
    assert not set(runner.OPTIONAL_STAGES) & set(runner.STAGES)
    assert set(runner.STAGE_FUNCS) == set(runner.STAGES) | set(runner.OPTIONAL_STAGES)
    # every stage names the evidence it owns
    for key, (module, label, evidence) in runner.STAGES.items():
        assert module.endswith(".py"), key
        assert label, key
        assert isinstance(evidence, list) and evidence, key


def test_renderers_are_separate_from_per_session_renderers():
    # D: ONE markdown renderer plus the entry-page HTML renderer (R5).
    assert set(runner.RENDERERS) == {"report", "report_html"}
    # R5: the HTML page is built FROM the markdown report, so it runs last.
    assert list(runner.RENDERERS)[-1] == "report_html"
    assert runner.RENDERERS["report_html"][0].endswith("render_report_html.py")
    # compose_event_report needs a date, so it must NOT be in the chain
    assert "render_event" in runner.PER_SESSION_RENDERERS
    assert "render_event" not in runner.RENDERERS
    # The outcomes companion report was merged into the main report (2026-11-07).
    assert runner.ALL_REPORTS == ("09-10am.md",)


# --------------------------------------------------------------------------
# --only targeting
# --------------------------------------------------------------------------

def test_only_rejects_an_unknown_stage():
    with pytest.raises(SystemExit) as exc:
        runner.main(["--only", "bogus"])
    assert exc.value.code == 2


def test_only_dispatches_exactly_one_stage(monkeypatch):
    called = []

    def fake(key):
        def _run(day=None):
            called.append(key)
        return _run

    for key in runner.STAGES:
        monkeypatch.setitem(runner.STAGE_FUNCS, key, fake(key))
    monkeypatch.setattr(runner, "run_renderers", lambda only=None: [])
    monkeypatch.setattr(runner, "report_stale_check", lambda: 0)

    assert runner.main(["--only", "volume_context"]) == 0
    assert called == ["volume_context"]


def test_only_volume_context_runs_for_real():
    # Real execution of the stage (no monkeypatching): the stage must not raise
    # and the runner must exit 0. --skip-check keeps the test to the stage.
    assert runner.main(["--only", "volume_context", "--skip-check"]) == 0


# --------------------------------------------------------------------------
# --date is read-only
# --------------------------------------------------------------------------

def test_date_writes_nothing():
    before = evidence_digest()
    assert before, "section is empty — nothing to snapshot"

    exit_code = runner.main(["--date", "2026-08-12"])

    after = evidence_digest()
    assert exit_code == 0
    assert after == before, (
        "run_section.py --date wrote a file; --date must be a READ "
        f"(changed: {sorted(set(after.items()) ^ set(before.items()))[:5]})"
    )
    assert not (SECTION / "event_data").exists(), (
        "event_data/ must stay retired: per-date evidence lives in section_findings"
    )


def test_date_rejects_a_malformed_day(capsys):
    assert runner.main(["--date", "12-08-2026"]) == 2
    assert "YYYY-MM-DD" in capsys.readouterr().err


def test_date_rejects_an_impossible_day(capsys):
    assert runner.main(["--date", "2026-02-31"]) == 2
    assert "not a real date" in capsys.readouterr().err
