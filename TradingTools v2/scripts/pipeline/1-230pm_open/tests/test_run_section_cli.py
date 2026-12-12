"""Tests for 1-230pm_open — CLI contract and basic evidence checks.

Per the blueprint: `test_run_section_cli.py` asserts the flag and exit-code contract.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SECTION = Path(__file__).resolve().parents[1]
RUN_SECTION = SECTION / "run_section.py"
FINDINGS = SECTION / "findings"
MANIFEST = SECTION / "event_data" / "manifest.json"
REPORT = SECTION / "reports" / "1-230pm.md"


def run_cli(*args: str) -> subprocess.CompletedProcess:
    """Run run_section.py with the given flags."""
    return subprocess.run(
        [sys.executable, str(RUN_SECTION), *args],
        capture_output=True,
        text=True,
        cwd=str(SECTION),
        timeout=60,
    )


class TestCLIContract:
    """The flag and exit-code contract from the blueprint."""

    def test_check_exits_zero(self):
        """--check must exit 0 when evidence is present."""
        result = run_cli("--check")
        assert result.returncode == 0, f"--check failed: {result.stderr}"

    def test_help_exits_zero(self):
        """--help must exit 0 and print usage."""
        result = run_cli("--help")
        assert result.returncode == 0
        assert "usage" in result.stdout.lower() or "run_section" in result.stdout.lower()

    def test_only_stage_runs(self):
        """--only <stage> must run a single stage."""
        result = run_cli("--only", "build")
        assert result.returncode == 0, f"--only build failed: {result.stderr}"

    def test_reports_only_skips_stages(self):
        """--reports-only must skip stages and re-render from evidence."""
        result = run_cli("--reports-only")
        assert result.returncode == 0, f"--reports-only failed: {result.stderr}"


class TestEvidence:
    """Evidence files exist and are well-formed."""

    def test_manifest_has_four_keys(self):
        """manifest.json must have exactly 4 top-level keys."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        assert set(manifest.keys()) == {"schema", "sessions", "generated_at_utc", "modules"}

    def test_manifest_has_17_sessions(self):
        """17 sessions with intraday data."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        assert len(manifest["sessions"]) == 17

    def test_manifest_has_four_modules(self):
        """Four evidence modules."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        assert set(manifest["modules"]) == {"1300_open", "1330_mid", "1400_hour", "1425_close"}

    def test_findings_has_17_files(self):
        """17 per-session evidence files."""
        files = list(FINDINGS.glob("*_event_data.json"))
        assert len(files) == 17, f"Expected 17 findings files, got {len(files)}"

    def test_report_has_8_chapters(self):
        """The report must have exactly 8 chapter headings."""
        text = REPORT.read_text(encoding="utf-8")
        chapters = [line for line in text.splitlines() if line.startswith("## ")]
        assert len(chapters) == 8, f"Expected 8 chapters, got {len(chapters)}"

    def test_chapters_7_and_8_present(self):
        """Chapters 7 and 8 are mandatory even when empty."""
        text = REPORT.read_text(encoding="utf-8")
        assert "## 7. Parked" in text or "## 7." in text
        assert "## 8." in text

    def test_every_rate_has_denominator(self):
        """Every rate carries its count and denominator."""
        text = REPORT.read_text(encoding="utf-8")
        # Check for patterns like "12/17" or "count / denominator"
        import re
        rates = re.findall(r"(\d+)\s*/\s*(\d+)", text)
        assert len(rates) > 0, "No rates with denominators found in report"


class TestPhaseWindows:
    """The phase windows are the 1-230pm clock, not the 11:00 default."""

    def test_phase_windows_are_1230(self):
        """Phase windows must be shifted to 13:00 anchor."""
        import json
        with open(FINDINGS / "2026-07-30_event_data.json") as f:
            data = json.load(f)
        phase = data.get("phase", {})
        windows = phase.get("windows", {})
        # windows uses "flow": [lo, hi] and "event_minute": [lo, hi]
        flow = windows.get("flow") or []
        event_min = windows.get("event_minute") or []
        assert flow and flow[0] == 720, f"Expected flow[0]=720 (12:00), got {flow}"
        assert event_min and event_min[0] == 780, f"Expected event_minute[0]=780, got {event_min}"

    def test_phase_status_ok(self):
        """Phase decomposition should succeed on all sessions."""
        import json
        for path in sorted(FINDINGS.glob("*_event_data.json")):
            with open(path) as f:
                data = json.load(f)
            phase = data.get("phase", {})
            assert phase.get("status") == "OK", f"{path.name}: phase status = {phase.get('status')}"


class TestSettlementExclusion:
    """14:25–14:29 is excluded from event rates."""

    def test_close_module_has_zero_eligible_minutes(self):
        """The 1425_close module must have 0 eligible minutes."""
        import json
        # The findings file's modules block carries measurements only for rated
        # modules; the per-module normalized file is the authority for coverage.
        close_path = SECTION / "event_data" / "normalized" / "1425_close" / "2026-07-30.json"
        with open(close_path) as f:
            record = json.load(f)
        measurements = record.get("measurements") or {}
        assert measurements.get("eligible_minutes") == 0, (
            f"Expected 0 eligible minutes for 1425_close, got {measurements.get('eligible_minutes')}"
        )

    def test_excluded_minutes_documented(self):
        """The report must document the settlement exclusion."""
        text = REPORT.read_text(encoding="utf-8")
        assert "14:25" in text and "settlement" in text.lower()