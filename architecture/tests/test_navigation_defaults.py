"""Regression tests for canonical navigation defaults after consolidation."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tools.path_data_resolver import PathDataResolver

NAVIGATION_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = NAVIGATION_ROOT.parent
RESOLVER = NAVIGATION_ROOT / "tools" / "path_data_resolver.py"
FOCUS_MAP = NAVIGATION_ROOT / "tools" / "focus_map.py"
NAV = NAVIGATION_ROOT / "tools" / "nav.py"
EVENT_VALIDATOR = NAVIGATION_ROOT / "tools" / "validate_event_specs.py"


def test_resolver_defaults_are_anchored_to_the_project_and_navigation_root() -> None:
    resolver = PathDataResolver.from_project()

    assert resolver.project_root == PROJECT_ROOT
    assert resolver.config_path == PROJECT_ROOT / "architecture/config/data-sources.json"
    assert resolver.cache_path == (
        PROJECT_ROOT / "architecture/runtime/ai/cache/path-resolver.json"
    )


def test_resolver_cli_uses_canonical_defaults_from_another_working_directory(
    tmp_path: Path,
) -> None:
    result = subprocess.run(
        [sys.executable, str(RESOLVER), "--section", "miniend"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert Path(payload["paths"]["query_entrypoint"]) == (
        PROJECT_ROOT / "TradingTools/miniend/_run_query.py"
    )
    assert payload["config"] == str(PROJECT_ROOT / "architecture/config/data-sources.json")
    assert payload["cache"] == str(
        PROJECT_ROOT / "architecture/runtime/ai/cache/path-resolver.json"
    )


def test_focus_map_uses_contracts_and_project_relative_focus_roots(
    tmp_path: Path,
) -> None:
    output = tmp_path / "focus.md"
    result = subprocess.run(
        [
            sys.executable,
            str(FOCUS_MAP),
            "--section",
            "miniend",
            "--max-files",
            "5",
            "--output",
            str(output),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    text = output.read_text(encoding="utf-8")
    assert "Contract: `.hermes/skills/miniend/SKILL.md`" in text
    assert "Seed protocol: `architecture/contracts/SEED_PROTOCOL.md`" in text
    assert "`TradingTools/miniend/_run_query.py`" in text
    assert "`architecture/TradingTools/miniend/_run_query.py`" not in text


def test_focus_map_default_output_is_under_navigation_runtime(tmp_path: Path) -> None:
    result = subprocess.run(
        [
            sys.executable,
            str(FOCUS_MAP),
            "--section",
            "miniend",
            "--max-files",
            "5",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    output = NAVIGATION_ROOT / "runtime/ai/focus/miniend.md"
    assert output.is_file()
    assert "Focus map: architecture/runtime/ai/focus/miniend.md" in result.stdout


def test_event_validator_uses_an_explicit_directory_from_another_cwd(
    tmp_path: Path,
) -> None:
    fixture = tmp_path / "event-fixtures"
    fixture.mkdir()
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["id", "window"],
        "properties": {
            "id": {"type": "string"},
            "window": {
                "type": "object",
                "required": ["start", "end"],
                "properties": {"start": {"type": "string"}, "end": {"type": "string"}},
            },
        },
    }
    spec = {"id": "test-event", "window": {"start": "09:00:00", "end": "10:00:00"}}
    (fixture / "schema.json").write_text(json.dumps(schema), encoding="utf-8")
    (fixture / "test-event.json").write_text(json.dumps(spec), encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(EVENT_VALIDATOR), str(fixture)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Validated 1 event specification(s)" in result.stdout


def test_resolver_config_does_not_require_event_specs() -> None:
    config = json.loads(
        (PROJECT_ROOT / "architecture/config/data-sources.json").read_text(encoding="utf-8")
    )

    assert "event_specs" not in config["resources"]
    assert all("event_specs" not in section["resources"] for section in config["sections"].values())


def test_unified_navigation_maps_every_section_with_per_section_reuse(tmp_path: Path) -> None:
    for section in ("daily-events", "db-data-pipeline", "miniend", "raccoon-coach"):
        (NAVIGATION_ROOT / "runtime/ai/focus" / f"{section}-nav.json").unlink(missing_ok=True)
        (NAVIGATION_ROOT / "runtime/ai/focus" / f"{section}-nav.json.stamp").unlink(missing_ok=True)
    command = [
        sys.executable,
        str(NAV),
        "--all-sections",
        "--map",
        "--format",
        "json",
        "--max-files",
        "2",
    ]
    first = subprocess.run(
        command,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert first.returncode == 0, first.stderr
    payload = json.loads(first.stdout)
    focus_maps = payload["focus_maps"]
    assert set(focus_maps) == {
        "daily-events",
        "db-data-pipeline",
        "miniend",
        "raccoon-coach",
    }
    for section, item in focus_maps.items():
        output = Path(item["path"])
        assert output.is_file()
        assert item["reused"] is False
        map_payload = json.loads(output.read_text(encoding="utf-8"))
        assert map_payload["section"] == section
        assert len(map_payload["files"]) <= 2

    second = subprocess.run(
        command,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert second.returncode == 0, second.stderr
    assert all(item["reused"] is True for item in json.loads(second.stdout)["focus_maps"].values())


def test_unified_navigation_preserves_single_section_map_fields(tmp_path: Path) -> None:
    output = NAVIGATION_ROOT / "runtime/ai/focus/miniend-nav.json"
    stamp = NAVIGATION_ROOT / "runtime/ai/focus/miniend-nav.json.stamp"
    output.unlink(missing_ok=True)
    stamp.unlink(missing_ok=True)
    command = [
        sys.executable,
        str(NAV),
        "--section",
        "miniend",
        "--map",
        "--format",
        "json",
        "--max-files",
        "3",
    ]
    first = subprocess.run(
        command,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert first.returncode == 0, first.stderr
    payload = json.loads(first.stdout)
    assert payload["focus_map"] == str(output)
    assert payload["focus_map_reused"] is False
    assert payload["focus_maps"]["miniend"] == {
        "path": str(output),
        "reused": False,
    }

    second = subprocess.run(
        command,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert second.returncode == 0, second.stderr
    second_payload = json.loads(second.stdout)
    assert second_payload["focus_map_reused"] is True
    assert second_payload["focus_maps"]["miniend"] == {
        "path": str(output),
        "reused": True,
    }
