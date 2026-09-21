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
