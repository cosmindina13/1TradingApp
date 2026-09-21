"""Acceptance tests for the contract-aware path/data resolver."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from tools.path_data_resolver import (
    InvalidConfigError,
    PathDataResolver,
    ResourceUnavailableError,
    SectionAliasError,
    UnknownAliasError,
    UnknownSectionError,
)


def write_config(root: Path, sections: dict, resources: dict) -> Path:
    config = {
        "schema_version": 1,
        "project": {"root": "."},
        "sections": sections,
        "resources": resources,
    }
    path = root / "config" / "data-sources.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config), encoding="utf-8")
    return path


def make_resolver(root: Path) -> PathDataResolver:
    sections = {
        "miniend": {"resources": ["query_entrypoint", "replay_database"]},
        "db-data-pipeline": {"resources": ["replay_pipeline", "replay_source_root"]},
    }
    resources = {
        "query_entrypoint": {
            "path": "TradingTools/miniend/_run_query.py",
            "kind": "file",
            "fingerprint": "sha256",
            "required": True,
        },
        "replay_database": {
            "path": "TradingTools/data/replaydata.duckdb",
            "kind": "file",
            "fingerprint": "metadata",
            "required": True,
        },
        "replay_pipeline": {
            "path": "TradingTools/etl/run_replay_pipeline.py",
            "kind": "file",
            "fingerprint": "sha256",
            "required": True,
        },
        "replay_source_root": {
            "path": "NinjaTrader Data/NQ Replay data",
            "kind": "directory",
            "fingerprint": "directory",
            "required": True,
        },
    }
    config = write_config(root, sections, resources)
    for relative_path, content in {
        "TradingTools/miniend/_run_query.py": "query\n",
        "TradingTools/etl/run_replay_pipeline.py": "pipeline\n",
    }.items():
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    for relative_path, content in {
        "TradingTools/data/replaydata.duckdb": b"replay",
        "TradingTools/data/historicaldata.duckdb": b"historical",
    }.items():
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    (root / "NinjaTrader Data/NQ Replay data").mkdir(parents=True, exist_ok=True)
    cache = root / "architecture/runtime/ai/cache/path-resolver.json"
    return PathDataResolver(root, config, cache)


def test_resolves_only_resources_declared_for_the_section(tmp_path: Path) -> None:
    (tmp_path / "TradingTools/miniend").mkdir(parents=True)
    (tmp_path / "TradingTools/miniend/_run_query.py").write_text("query\n", encoding="utf-8")
    (tmp_path / "TradingTools/data").mkdir(parents=True)
    (tmp_path / "TradingTools/data/replaydata.duckdb").write_bytes(b"db")
    resolver = make_resolver(tmp_path)

    resolved = resolver.resolve_all("miniend")

    assert resolved["query_entrypoint"] == tmp_path / "TradingTools/miniend/_run_query.py"
    assert resolved["replay_database"] == tmp_path / "TradingTools/data/replaydata.duckdb"
    assert "replay_pipeline" not in resolved


def test_rejects_an_alias_that_is_not_owned_by_the_section(tmp_path: Path) -> None:
    resolver = make_resolver(tmp_path)

    with pytest.raises(SectionAliasError):
        resolver.resolve("replay_pipeline", "miniend")


def test_rejects_unknown_sections_and_aliases(tmp_path: Path) -> None:
    resolver = make_resolver(tmp_path)

    with pytest.raises(UnknownSectionError):
        resolver.resolve_all("not-a-section")
    with pytest.raises(UnknownAliasError):
        resolver.resolve("missing", "miniend")


def test_cache_is_reused_and_rebuilt_when_a_declared_file_changes(tmp_path: Path) -> None:
    entrypoint = tmp_path / "TradingTools/miniend/_run_query.py"
    entrypoint.parent.mkdir(parents=True)
    entrypoint.write_text("first\n", encoding="utf-8")
    resolver = make_resolver(tmp_path)

    first = resolver.resolve_all("miniend")
    cache_before = json.loads(resolver.cache_path.read_text(encoding="utf-8"))
    entrypoint.write_text("second\n", encoding="utf-8")
    second = resolver.resolve_all("miniend")
    cache_after = json.loads(resolver.cache_path.read_text(encoding="utf-8"))

    assert first["query_entrypoint"] == entrypoint
    assert second["query_entrypoint"] == entrypoint
    assert cache_before["sections"]["miniend"]["resources"]["query_entrypoint"]["fingerprint"][
        "value"
    ]
    assert cache_after["sections"]["miniend"]["resources"]["query_entrypoint"]["fingerprint"][
        "value"
    ]
    assert (
        cache_before["sections"]["miniend"]["resources"]["query_entrypoint"]["fingerprint"]
        != cache_after["sections"]["miniend"]["resources"]["query_entrypoint"]["fingerprint"]
    )


def test_cache_is_invalidated_when_config_changes(tmp_path: Path) -> None:
    resolver = make_resolver(tmp_path)
    resolver.resolve_all("miniend")
    config = json.loads(resolver.config_path.read_text(encoding="utf-8"))
    config["resources"]["query_entrypoint"]["path"] = "TradingTools/miniend/other.py"
    resolver.config_path.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ResourceUnavailableError):
        resolver.resolve_all("miniend")


def test_strict_mode_hashes_file_content_even_when_metadata_is_unchanged(tmp_path: Path) -> None:
    resolver = make_resolver(tmp_path)
    config = json.loads(resolver.config_path.read_text(encoding="utf-8"))
    config["resources"]["query_entrypoint"]["fingerprint"] = "metadata"
    resolver.config_path.write_text(json.dumps(config), encoding="utf-8")
    resolver = PathDataResolver(tmp_path, resolver.config_path, resolver.cache_path)
    entrypoint = tmp_path / "TradingTools/miniend/_run_query.py"

    resolver.resolve_all("miniend", strict=True)
    original_stat = entrypoint.stat()
    entrypoint.write_text("query!\n", encoding="utf-8")
    os.utime(entrypoint, ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns))

    resolver.resolve_all("miniend", strict=True)
    cache = json.loads(resolver.cache_path.read_text(encoding="utf-8"))
    fingerprint = cache["sections"]["miniend"]["resources"]["query_entrypoint"]["fingerprint"]

    assert fingerprint["type"] == "sha256"
    assert fingerprint["value"]


def test_cache_rejects_a_tampered_relative_path(tmp_path: Path) -> None:
    resolver = make_resolver(tmp_path)
    resolver.resolve_all("miniend")
    cache = json.loads(resolver.cache_path.read_text(encoding="utf-8"))
    cache["sections"]["miniend"]["resources"]["query_entrypoint"]["path"] = "../outside.py"
    resolver.cache_path.write_text(json.dumps(cache), encoding="utf-8")

    resolved = resolver.resolve_all("miniend")

    assert resolved["query_entrypoint"] == tmp_path / "TradingTools/miniend/_run_query.py"


def test_cli_reuses_cache_across_subprocesses(tmp_path: Path) -> None:
    resolver = make_resolver(tmp_path)
    resolver.resolve_all("miniend")
    cache_before = resolver.cache_path.stat().st_mtime_ns
    environment = os.environ.copy()
    project_root = Path(__file__).resolve().parents[1]
    environment["PYTHONPATH"] = os.pathsep.join([str(project_root), str(tmp_path)])

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "tools.path_data_resolver",
            "--root",
            str(tmp_path),
            "--config",
            str(resolver.config_path),
            "--cache",
            str(resolver.cache_path),
            "--section",
            "miniend",
            "--alias",
            "query_entrypoint",
        ],
        cwd=tmp_path.parent,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["paths"]["query_entrypoint"] == str(
        tmp_path / "TradingTools/miniend/_run_query.py"
    )
    assert resolver.cache_path.stat().st_mtime_ns == cache_before


def test_invalid_config_rejects_paths_outside_the_project_root(tmp_path: Path) -> None:
    config = write_config(
        tmp_path,
        {"miniend": {"resources": ["escape"]}},
        {
            "escape": {
                "path": "../outside.txt",
                "kind": "file",
                "fingerprint": "metadata",
                "required": True,
            }
        },
    )
    with pytest.raises(InvalidConfigError):
        PathDataResolver(tmp_path, config, tmp_path / "architecture/runtime/ai/cache/tampered.json")
