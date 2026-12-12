"""Regression checks for the canonical navigation documentation."""

from __future__ import annotations

import re
from pathlib import Path

NAVIGATION_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = NAVIGATION_ROOT.parent
CANONICAL_NAVIGATION_FILES = (
    NAVIGATION_ROOT / "ARCHITECTURE.md",
    NAVIGATION_ROOT / "DEVELOPMENT.md",
    NAVIGATION_ROOT / "INSTRUCTIONS.md",
    NAVIGATION_ROOT / "PLAN.md",
    NAVIGATION_ROOT / "STATUS.md",
    NAVIGATION_ROOT / "contracts" / "AI_NAVIGATION.md",
    NAVIGATION_ROOT / "contracts" / "SEED_PROTOCOL.md",
    NAVIGATION_ROOT / "contracts" / "PATH_RESOLVER.md",
    NAVIGATION_ROOT / "docs" / "navigation-execution.md",
    NAVIGATION_ROOT / "docs" / "navigation-operations.md",
    PROJECT_ROOT / ".hermes" / "skills" / "project-structure" / "SKILL.md",
    PROJECT_ROOT / ".hermes.md",
    PROJECT_ROOT / ".clinerules" / "project-structure.md",
)
DOMAIN_SKILLS = (
    "daily-events",
    "db-data-pipeline",
    "miniend",
    "raccoon-coach",
)


def test_canonical_navigation_files_exist() -> None:
    for path in CANONICAL_NAVIGATION_FILES:
        assert path.is_file(), f"missing canonical navigation file: {path}"


def test_no_stale_contract_hub_references() -> None:
    pattern = re.compile(
        r"architecture-contracts|"
        r"contracts/(?:miniend|db-data-pipeline|daily-events|raccoon-coach)\.md"
    )
    for path in CANONICAL_NAVIGATION_FILES:
        text = path.read_text(encoding="utf-8", errors="ignore")
        assert not pattern.search(text), f"stale contract reference in {path}"


def test_router_points_to_the_architecture_map() -> None:
    text = (PROJECT_ROOT / ".hermes" / "skills" / "project-structure" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "architecture/ARCHITECTURE.md" in text
    assert "architecture/README.md" not in text
    assert "architecture/docs/navigation-operations.md" in text
    assert "architecture/contracts/SEED_PROTOCOL.md" in text
    assert "## Three-Step Navigation" not in text
    assert "### 1. Classify" not in text


def test_architecture_is_the_canonical_navigation_map() -> None:
    text = (NAVIGATION_ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
    assert "# 1TradingApp Architecture" in text
    assert "## Agent Navigation" in text
    assert "architecture/README.md" not in text


def test_retired_readme_and_event_contract_folders_are_absent() -> None:
    assert not (NAVIGATION_ROOT / "README.md").exists()
    assert not (NAVIGATION_ROOT / "contracts" / "README.md").exists()
    assert not (NAVIGATION_ROOT / "contracts" / "events").exists()


def test_domain_skills_keep_only_a_navigation_pointer() -> None:
    for section in DOMAIN_SKILLS:
        text = (PROJECT_ROOT / ".hermes" / "skills" / section / "SKILL.md").read_text(
            encoding="utf-8"
        )
        assert "## Contract" in text
        assert "## Navigation" in text
        assert "architecture/ARCHITECTURE.md" in text
        assert "architecture/README.md" not in text
        assert "## Fast Navigation" not in text


def test_architecture_and_development_point_elsewhere_for_routing() -> None:
    architecture = (NAVIGATION_ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
    development = (NAVIGATION_ROOT / "DEVELOPMENT.md").read_text(encoding="utf-8")

    assert "## Agent Navigation" in architecture
    assert "architecture/contracts/SEED_PROTOCOL.md" in development
    assert "architecture/README.md" not in architecture
    assert "architecture/README.md" not in development


def test_logical_components_paths_exist() -> None:
    """Every path in the Logical Components 'Current location' column resolves.

    Anti-rot guard for the hub: ARCHITECTURE.md called v2 'planned' for three
    months (Sep-Dec 2026) because nothing checked its table against the disk.
    Placeholder (``...``/``<...>``) and prose tokens are skipped; globs must
    match at least one file under an existing parent directory.
    """
    text = (NAVIGATION_ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
    table = text.split("## Logical Components", 1)[1].split("\n## ", 1)[0]
    missing = []
    for line in table.splitlines():
        if not line.startswith("|") or "---" in line or "Component" in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        for token in re.findall(r"`([^`]+)`", cells[1]):
            if "..." in token or "<" in token:
                continue
            if "/" not in token and not token.endswith((".db", ".py", ".json", ".md")):
                continue
            token = token.rstrip("/")
            if "*" in token:
                parent = token.split("*", 1)[0].rstrip("/")
                pattern = token[len(parent):].lstrip("/")
                if not (PROJECT_ROOT / parent).is_dir() or not list((PROJECT_ROOT / parent).glob(pattern)):
                    missing.append(token)
            elif not (PROJECT_ROOT / token).exists():
                missing.append(token)
    assert not missing, f"stale paths in Logical Components table: {missing}"
