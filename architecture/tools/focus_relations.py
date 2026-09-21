"""Relationship helpers for the bounded focus-map generator."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Iterable


def words(value: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", value.casefold())


def index_sources(paths: Iterable[Path]) -> dict[Path, dict[str, object]]:
    indexed: dict[Path, dict[str, object]] = {}
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        imports: set[str] = set()
        names: set[str] = set()
        strings: set[str] = set()
        tree = None
        try:
            tree = ast.parse(text, filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.update(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imports.add(node.module)
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if not node.name.startswith("_"):
                        names.add(node.name)
                elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                    strings.add(node.value)
        except (SyntaxError, UnicodeError):
            pass
        indexed[path] = {
            "text": text,
            "tree": tree,
            "imports": imports,
            "names": names,
            "strings": strings,
        }
    return indexed


def module_variants(path: Path, roots: list[Path]) -> set[str]:
    variants: set[str] = set()
    for root in roots:
        try:
            parts = path.resolve().relative_to(root.resolve()).with_suffix("").parts
        except ValueError:
            continue
        if parts and parts[-1] == "__init__":
            parts = parts[:-1]
        if parts:
            variants.add(".".join(parts))
            variants.add(parts[-1])
    return {value for value in variants if value}


def seed_terms(path: Path, roots: list[Path]) -> set[str]:
    terms = {path.stem.casefold(), path.name.casefold()}
    terms.update(module_variants(path, roots))
    stem_words = [word for word in words(path.stem) if len(word) >= 3]
    terms.update(stem_words)
    try:
        parent_parts = words(path.parent.name)
    except IndexError:
        parent_parts = []
    generic = {"scripts", "src", "tools", "tests", "tradingtools", "miniend"}
    specific = [part for part in parent_parts if part not in generic and len(part) >= 2]
    if specific:
        terms.update(specific)
    return terms


def direct_dependencies(
    seed: Path, indexed: dict[Path, dict[str, object]], roots: list[Path]
) -> set[Path]:
    variants = module_variants(seed, roots)
    related: set[Path] = set()
    for path, info in indexed.items():
        if path == seed:
            continue
        for imported in info["imports"]:  # type: ignore[union-attr]
            if imported in variants or imported.split(".")[-1] == seed.stem:
                related.add(path)
    return related


def reverse_references(
    seed: Path, indexed: dict[Path, dict[str, object]], roots: list[Path]
) -> set[Path]:
    terms = seed_terms(seed, roots)
    related: set[Path] = set()
    for path, info in indexed.items():
        if path == seed:
            continue
        text = str(info["text"]).casefold()
        if any(term and term in text for term in terms):
            related.add(path)
    return related


def related_tests(seed: Path, project_root: Path, roots: list[Path]) -> set[Path]:
    tests_root = project_root / "tests"
    if not tests_root.is_dir():
        return set()
    test_paths = [
        path
        for path in tests_root.rglob("*.py")
        if not any(part.casefold() in {".venv", ".ai-map"} for part in path.parts)
    ]
    indexed = index_sources(test_paths)
    terms = seed_terms(seed, roots)
    return {
        path
        for path, info in indexed.items()
        if any(term and term in str(info["text"]).casefold() for term in terms)
    }


def fallback_matches(
    seed: Path, indexed: dict[Path, dict[str, object]], roots: list[Path]
) -> set[Path]:
    terms = seed_terms(seed, roots)
    return {
        path
        for path, info in indexed.items()
        if path != seed and any(term and term in str(info["text"]).casefold() for term in terms)
    }
