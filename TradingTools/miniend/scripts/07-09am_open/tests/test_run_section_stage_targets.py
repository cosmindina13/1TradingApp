"""Tests for run_section.py stage wiring.

THE BUG THIS EXISTS TO PREVENT
------------------------------
`soh` and `soh_all` both call `scan_start_of_hour.py`, which defaults its
`--output` to findings/start_of_hour.json. Neither stage passed --output, so
running the section made the six-anchor stage OVERWRITE the two-anchor
snapshot, while findings/start_of_hour_all.json sat stale from an earlier
manual run.

Nothing failed. The all-sections report was regenerated cleanly from the stale
JSON, and the freshness check passed -- because both files were internally
consistent. Two evidence files disagreed and no check could see it.

These tests assert that each stage names its OWN destination.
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
        ("soh", "findings/start_of_hour.json"),
        ("soh_all", "findings/start_of_hour_all.json"),
    ])
    def test_each_soh_stage_names_its_own_output(self, stage, expected):
        args = _args_of(stage)
        assert "--output" in args, (
            f"{stage} does not pass --output, so it writes to the scanner's "
            "default and clobbers another stage's evidence")
        if "--output" in args:                 # a clear assert, not an IndexError
            assert args[args.index("--output") + 1] == expected

    def test_the_two_soh_stages_do_not_share_a_destination(self):
        a = _args_of("soh")
        b = _args_of("soh_all")
        assert "--output" in a and "--output" in b
        if "--output" in a and "--output" in b:
            assert a[a.index("--output") + 1] != b[b.index("--output") + 1]

    def test_every_declared_stage_has_argv_when_it_shares_a_module(self):
        # a stage that shares a module must distinguish itself by argv
        assert _args_of("soh") != _args_of("soh_all")


class TestDeclaredEvidenceIsDistinct:
    def test_two_stages_never_claim_the_same_evidence_file(self):
        seen: dict[str, str] = {}
        for stage, (_mod, _label, evidence) in m.STAGES.items():
            for ev in evidence:
                assert ev not in seen, (
                    f"stages {seen[ev]!r} and {stage!r} both write {ev}")
                seen[ev] = stage

    def test_soh_and_soh_all_evidence_are_distinct(self):
        soh = set(m.STAGES["soh"][2])
        soh_all = set(m.STAGES["soh_all"][2])
        assert soh != soh_all
        assert not (soh & soh_all)

    def test_every_stage_has_a_label_and_evidence(self):
        for stage, (mod, label, evidence) in m.STAGES.items():
            assert mod.endswith(".py"), stage
            assert label, stage
            assert evidence, stage


class TestRealEvidenceOnDisk:
    """The live files must actually differ -- the bug made them identical."""

    def test_the_two_start_of_hour_snapshots_are_different_files(self):
        a = m.HERE / "findings" / "start_of_hour.json"
        b = m.HERE / "findings" / "start_of_hour_all.json"
        if not (a.exists() and b.exists()):
            pytest.skip("start-of-hour evidence not built yet")
        assert a.read_bytes() != b.read_bytes(), (
            "the two start-of-hour snapshots are byte-identical; one stage "
            "overwrote the other")
        assert a.resolve() != b.resolve()

    def test_the_all_anchors_snapshot_really_has_six_anchors(self):
        b = m.HERE / "findings" / "start_of_hour_all.json"
        if not b.exists():
            pytest.skip("start-of-hour evidence not built yet")
        d = json.loads(b.read_text(encoding="utf-8"))
        assert sorted(d["anchors"]) == ["07:00", "08:00", "09:00",
                                        "10:00", "11:00", "12:00"]
        # 6 anchors x 17 sessions
        assert len(d["records"]) == 102

    def test_the_two_anchor_snapshot_really_has_two(self):
        a = m.HERE / "findings" / "start_of_hour.json"
        if not a.exists():
            pytest.skip("start-of-hour evidence not built yet")
        d = json.loads(a.read_text(encoding="utf-8"))
        assert sorted(d["anchors"]) == ["07:00", "08:00"]
        assert len(d["records"]) == 34
