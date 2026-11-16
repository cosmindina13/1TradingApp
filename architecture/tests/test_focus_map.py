from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
FOCUS = ROOT / "tools" / "focus_map.py"
VENV_PYTHON = PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"


def run_focus(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(VENV_PYTHON), str(FOCUS), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_contract_seed_protocol_is_enabled_for_every_active_contract() -> None:
    for contract in (
        "db-data-pipeline",
        "daily-events",
        "miniend",
        "raccoon-coach",
    ):
        text = (ROOT.parent / ".hermes" / "skills" / contract / "SKILL.md").read_text(
            encoding="utf-8"
        )
        assert "## Contract" in text
        assert "## Navigation" in text
        assert "seed_protocol: architecture/contracts/SEED_PROTOCOL.md" in text
        assert "seed_hints:" in text


def test_frontmatter_parser_reads_indented_block_lists() -> None:
    from tools.focus_map import parse_frontmatter

    data = parse_frontmatter(
        "---\nsection: test\nfocus_roots:\n  - TradingTools/miniend\n"
        "seed_hints:\n  - TradingTools/miniend/_run_query.py\n---\n"
    )
    assert data["section"] == "test"
    assert data["focus_roots"] == ["TradingTools/miniend"]
    assert data["seed_hints"] == ["TradingTools/miniend/_run_query.py"]


def test_focus_map_writes_a_bounded_markdown_output(tmp_path: Path) -> None:
    output = tmp_path / "focus.md"
    result = run_focus(
        "--section",
        "miniend",
        "--seed",
        "TradingTools/miniend/_run_query.py",
        "--max-files",
        "5",
        "--output",
        str(output),
    )

    assert result.returncode == 0, result.stderr
    assert output.exists()
    text = output.read_text(encoding="utf-8")
    assert "Focus Map: miniend" in text
    assert "TradingTools/miniend/_run_query.py" in text
    assert "SEED_PROTOCOL.md" in text
    assert text.count("\n|") <= 7


def test_focus_map_uses_contract_hints_when_no_seed_is_given(tmp_path: Path) -> None:
    output = tmp_path / "focus.md"
    result = run_focus(
        "--section",
        "miniend",
        "--max-files",
        "5",
        "--output",
        str(output),
    )

    assert result.returncode == 0, result.stderr
    text = output.read_text(encoding="utf-8")
    assert "Seed count: 2" in text
    assert "File cap: 5" in text
    assert "TradingTools/miniend/_run_query.py" in text
    assert "TradingTools/miniend/query-catalog.md" in text


def test_focus_map_rejects_unknown_sections() -> None:
    result = run_focus("--section", "not-a-section")
    assert result.returncode == 2
    assert "invalid choice" in result.stderr


def test_keyword_seed_resolves_inside_section_root() -> None:
    result = run_focus(
        "--section",
        "daily-events",
        "--seed",
        "length measurer",
        "--max-files",
        "8",
        "--output",
        "architecture/runtime/ai/focus/keyword-scenario.md",
    )

    assert result.returncode == 0, result.stderr
    text = (ROOT / "runtime/ai/focus/keyword-scenario.md").read_text(encoding="utf-8")
    assert "event_length_measurer.py" in text
    assert "TradingTools/miniend/scripts" in text


def test_keyword_seed_can_match_file_contents() -> None:
    result = run_focus(
        "--section",
        "daily-events",
        "--seed",
        "analyze all resolutions",
        "--max-files",
        "4",
        "--output",
        "architecture/runtime/ai/focus/content-keyword-scenario.md",
    )

    assert result.returncode == 0, result.stderr
    text = (ROOT / "runtime/ai/focus/content-keyword-scenario.md").read_text(encoding="utf-8")
    assert "event_london_opening.py" in text
    returned_paths = [
        line.split("`", 2)[1] for line in text.splitlines() if line.startswith("| ") and "`" in line
    ]
    assert returned_paths
    assert all(not path.startswith("architecture/contracts/") for path in returned_paths)


def test_focus_map_includes_local_caller_and_test_relationships() -> None:
    result = run_focus(
        "--section",
        "daily-events",
        "--seed",
        "TradingTools/miniend/scripts/10-11am_open/tools/event_length_measurer.py",
        "--max-files",
        "16",
        "--output",
        "architecture/runtime/ai/focus/event-length-scenario.md",
    )

    assert result.returncode == 0, result.stderr
    text = (ROOT / "runtime/ai/focus/event-length-scenario.md").read_text(encoding="utf-8")
    assert "event_length_measurer.py" in text
    assert "10-11am_open/run_section.py" in text
    assert "shared/tests/test_population.py" in text
    assert "run_all_open.py" not in text


def test_json_output_is_machine_readable_and_bounded() -> None:
    output = ROOT / "runtime/ai/focus/json-scenario.json"
    result = run_focus(
        "--section",
        "daily-events",
        "--seed",
        "event_length_measurer",
        "--max-files",
        "4",
        "--format",
        "json",
        "--output",
        str(output),
    )

    assert result.returncode == 0, result.stderr
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["section"] == "daily-events"
    assert 1 <= len(payload["files"]) <= 4
    assert all(Path(item["path"]).is_absolute() is False for item in payload["files"])


def test_directory_seed_stays_inside_contract_root() -> None:
    result = run_focus(
        "--section",
        "daily-events",
        "--seed",
        "TradingTools/miniend/scripts/09-10am_open",
        "--max-files",
        "12",
        "--output",
        "architecture/runtime/ai/focus/directory-scenario.md",
    )

    assert result.returncode == 0, result.stderr
    text = (ROOT / "runtime/ai/focus/directory-scenario.md").read_text(encoding="utf-8")
    assert "event_london_opening.py" in text
    assert "run_all_open.py" not in text

    returned_paths = [
        line.split("`", 2)[1] for line in text.splitlines() if line.startswith("| ") and "`" in line
    ]
    assert returned_paths
    assert len(returned_paths) <= 12
    assert all(
        path.startswith("TradingTools/miniend/scripts/09-10am_open/") for path in returned_paths
    )
