"""Tests for run_section.py stage wiring.

THE BUG THIS EXISTS TO PREVENT
------------------------------
`soh` and `soh_all` both called `scan_start_of_hour.py`, which defaulted its
`--output` to findings/start_of_hour.json. Neither stage passed --output, so
running the section made one stage OVERWRITE the other's snapshot.

Nothing failed. The all-sections report regenerated cleanly from the stale
JSON, and the freshness check passed -- because both files were internally
consistent. Two evidence files disagreed and no check could see it.

RESOLVED 2026-11-22 by DELETION rather than by wiring: start_of_hour.json was a
byte-identical subset of start_of_hour_all.json (verified: 34 shared records, 0
differing), so there is now ONE stage (`soh`) and ONE snapshot. These tests pin
that single destination so the split can never silently reappear.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parent / "run_section.py"


def _load():
    spec = importlib.util.spec_from_file_location("rs", RUNNER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m = _load()


def _args_of(stage: str) -> list[str]:
    return m.STAGE_ARGS.get(stage, [])


class TestStageOutputTargets:
    @pytest.mark.parametrize("stage,expected", [
        ("soh", "findings/start_of_hour_all.json"),
    ])
    def test_soh_stage_names_its_output(self, stage, expected):
        args = _args_of(stage)
        assert "--output" in args, (
            f"{stage} does not pass --output, so it writes to the scanner's "
            "default and can clobber another stage's evidence")
        if "--output" in args:
            assert args[args.index("--output") + 1] == expected

    def test_the_split_stage_is_gone(self):
        """`soh_all` must NOT come back -- it was a second scan of one measure."""
        assert "soh_all" not in m.STAGES, (
            "soh_all reappeared: it scans the same bars as soh and writes a "
            "second snapshot. One measurement, one stage, one file.")
        assert "soh_all" not in m.STAGE_ARGS


class TestDeclaredEvidenceIsDistinct:
    def test_two_stages_never_claim_the_same_evidence_file(self):
        seen: dict[str, str] = {}
        for stage, (_mod, _label, evidence) in m.STAGES.items():
            for ev in evidence:
                assert ev not in seen, (
                    f"stages {seen[ev]!r} and {stage!r} both write {ev}")
                seen[ev] = stage

    def test_soh_evidence_is_the_all_anchors_snapshot(self):
        """One stage, one file -- the deleted two-anchor snapshot stays gone."""
        assert m.STAGES["soh"][2] == ["findings/start_of_hour_all.json"]

    def test_every_stage_has_a_label_and_module(self):
        for stage, (mod, label, _evidence) in m.STAGES.items():
            assert mod.endswith(".py"), stage
            assert label, stage

    def test_evidence_less_stages_are_only_the_db_gate(self):
        """A stage with no evidence file must be the coverage GATE -- it writes
        rows to section_findings, not a report. Any OTHER stage with an empty
        evidence list means a renderer stopped declaring its output."""
        empty = {s for s, (_m, _l, ev) in m.STAGES.items() if not ev}
        assert empty == {"coverage"}, (
            f"stages with no declared evidence: {sorted(empty)}. Only `coverage` "
            "is allowed to be evidence-less (it writes to the DB gate); every "
            "other stage must name the file it produces.")


class TestRealEvidenceOnDisk:
    """The live file must actually hold what the tests claim."""

    def test_the_deleted_two_anchor_snapshot_stays_deleted(self):
        """It was byte-identical to the all-anchors file; resurrecting it would
        recreate the two-denominator bug this whole file exists to stop."""
        assert not (m.HERE / "findings" / "start_of_hour.json").exists(), (
            "start_of_hour.json is back. It was a byte-identical subset of "
            "start_of_hour_all.json -- delete it and filter at render time.")

    def test_the_all_anchors_snapshot_has_eight_anchors(self):
        b = m.HERE / "findings" / "start_of_hour_all.json"
        if not b.exists():
            pytest.skip("start-of-hour evidence not built yet")
        d = json.loads(b.read_text(encoding="utf-8"))
        assert sorted(d["anchors"]) == ["07:00", "08:00", "09:00", "10:00",
                                        "11:00", "12:00", "13:00", "14:00"]
        # 8 anchors x 17 sessions
        assert len(d["records"]) == 136

    def test_every_anchor_has_a_complete_event_on_every_session(self):
        """17/17 at all eight anchors -- the report's headline claim."""
        b = m.HERE / "findings" / "start_of_hour_all.json"
        if not b.exists():
            pytest.skip("start-of-hour evidence not built yet")
        d = json.loads(b.read_text(encoding="utf-8"))
        n = d["population"]["n_sessions"]
        for anchor, s in d["summary"].items():
            assert s["complete"] == n, f"{anchor}: {s['complete']}/{n} complete"
            assert s["no_event"] == 0, f"{anchor}: {s['no_event']} no-event"

    def test_the_deleted_renderer_stays_deleted(self):
        """events_general.md and render_all_sections_report.py were the same
        measurement under a second name; both merged into report_start_of_hour."""
        assert not (HERE.parent / "renderers"
                    / "render_all_sections_report.py").exists(), (
            "render_all_sections_report.py is back -- it duplicated the "
            "start-of-hour report under a second name.")
        assert not (HERE.parent / "reports" / "events_general.md").exists()

    def test_one_renderer_owns_the_start_of_hour_report(self):
        assert "render_soh" in m.RENDERERS
        assert "render_soh_all" not in m.RENDERERS
        assert m.RENDERERS["render_soh"][1] == ["findings/start_of_hour_all.json"]