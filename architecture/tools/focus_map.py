"""Build a bounded, section-scoped focus map for AI navigation."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __package__:
    from .focus_relations import (
        direct_dependencies,
        fallback_matches,
        index_sources,
        related_tests,
        reverse_references,
    )
else:
    from focus_relations import (
        direct_dependencies,
        fallback_matches,
        index_sources,
        related_tests,
        reverse_references,
    )

PROJECT_ROOT = Path(__file__).resolve().parents[2]
NAVIGATION_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PROJECT_ROOT / ".hermes" / "skills"
PROTOCOL = "architecture/contracts/SEED_PROTOCOL.md"
SUFFIXES = {".py", ".md"}
IGNORED_PARTS = {
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    "build",
    "dist",
    "data",
    "models",
    "runtime",
    "NinjaTrader Data",
    "Trading sessons",
    "Feedback",
    "findings",
    "vision",
    "TradingTools v2",
}


def scalar(value: str) -> Any:
    value = value.strip()
    if not value:
        return None
    if value.startswith("[") and value.endswith("]"):
        return [item.strip().strip("'\"") for item in value[1:-1].split(",") if item.strip()]
    if len(value) > 1 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    if value.casefold() in {"true", "false"}:
        return value.casefold() == "true"
    return value


def parse_frontmatter(text: str) -> dict[str, Any]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    try:
        end = next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
    except StopIteration:
        return {}
    result: dict[str, Any] = {}
    key: str | None = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        stripped = line.strip()
        if indent == 0 and ":" in stripped:
            key, value = stripped.split(":", 1)
            parsed = scalar(value)
            result[key.strip()] = [] if parsed is None else parsed
        elif indent > 0 and key and stripped.startswith("- "):
            result.setdefault(key, []).append(scalar(stripped[2:]))
    return result


frontmatter = parse_frontmatter


def contracts() -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for path in SKILL_DIR.glob("*/SKILL.md"):
        data = parse_frontmatter(path.read_text(encoding="utf-8"))
        if data.get("section"):
            found[str(data["section"])] = {**data, "path": relative(path)}
    return found


def relative(path: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return resolved.as_posix().replace("\\", "/")


def inside(path: Path, roots: list[Path]) -> bool:
    return any(path == root or root in path.parents for root in roots)


def ignored(path: Path) -> bool:
    parts = {part.casefold() for part in relative(path).split("/")}
    return bool(parts & {part.casefold() for part in IGNORED_PARTS})


def files(roots: list[str], include_ignored: bool = False) -> list[Path]:
    found: dict[Path, Path] = {}
    for value in roots:
        root = (PROJECT_ROOT / value).resolve()
        paths = [root] if root.is_file() else root.rglob("*") if root.is_dir() else []
        for path in paths:
            if not path.is_file() or path.suffix.casefold() not in SUFFIXES:
                continue
            path = path.resolve()
            if not include_ignored and ignored(path):
                continue
            found[path] = path
    return sorted(found.values(), key=relative)


def resolve_seed(value: str, roots: list[str]) -> list[Path]:
    raw = Path(value)
    candidate = raw.resolve() if raw.is_absolute() else (PROJECT_ROOT / value).resolve()
    root_paths = [(PROJECT_ROOT / root).resolve() for root in roots]
    looks_like_path = raw.suffix != "" or "/" in value or "\\" in value
    if candidate.exists() and inside(candidate, root_paths):
        if candidate.is_file() and candidate.suffix.casefold() in SUFFIXES:
            return [candidate]
        if candidate.is_dir():
            return files([relative(candidate)], include_ignored=True)
    if looks_like_path:
        return []
    terms = [
        word
        for word in value.casefold().replace("_", " ").replace("-", " ").split()
        if len(word) >= 2
    ]
    matches: list[Path] = []
    for path in files(roots):
        text = f"{path.name} {relative(path)}".casefold()
        if terms and all(term in text for term in terms):
            matches.append(path)
    if not matches and terms:
        indexed = index_sources(files(roots))
        matches.extend(
            path
            for path, info in indexed.items()
            if all(term in str(info["text"]).casefold() for term in terms)
        )
    return sorted(set(matches), key=relative)[:20]


def expand(seeds: list[Path], roots: list[str], limit: int) -> list[Path]:
    candidates = files(roots)
    indexed = index_sources(candidates)
    root_paths = [(PROJECT_ROOT / root).resolve() for root in roots]
    ranked: list[tuple[int, Path]] = []
    seen: set[Path] = set()

    def add(path: Path, rank: int) -> None:
        path = path.resolve()
        if path not in seen:
            seen.add(path)
            ranked.append((rank, path))

    for rank, seed in enumerate(seeds):
        add(seed, rank)
    for seed in seeds:
        for path in direct_dependencies(seed, indexed, root_paths):
            add(path, 10)
        for path in reverse_references(seed, indexed, root_paths):
            add(path, 20)
        for path in related_tests(seed, PROJECT_ROOT, root_paths):
            add(path, 30)
        for path in fallback_matches(seed, indexed, root_paths):
            add(path, 100)
    ranked.sort(key=lambda item: (item[0], relative(item[1])))
    return [path for _, path in ranked[:limit]]


def describe(path: Path) -> str:
    try:
        if path.suffix.casefold() == ".py":
            tree = __import__("ast").parse(path.read_text(encoding="utf-8"), filename=str(path))
            doc = __import__("ast").get_docstring(tree)
            return doc.strip().splitlines()[0].strip() if doc else "unknown"
        text = path.read_text(encoding="utf-8", errors="ignore")
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("#") and not line.startswith("---"):
                return line.lstrip("#").strip()
            if line:
                return line[:120]
    except (OSError, SyntaxError, UnicodeError):
        pass
    return "unknown"


def render(section: str, contract: dict[str, Any], seeds: list[str], paths: list[Path]) -> str:
    lines = [
        f"# Focus Map: {section}",
        "",
        f"Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        "",
        f"Contract: `{contract['path']}`  ",
        f"Seed protocol: `{PROTOCOL}`  ",
        f"Seed count: {len(seeds)}  ",
        f"File cap: {len(paths)}",
        "",
        "## Seeds",
        "",
    ]
    lines.extend(f"- `{seed}`" for seed in seeds)
    lines.extend(["", "## Ranked Files", "", "| Priority | Path | Description |", "|---:|---|---|"])
    for index, path in enumerate(paths, 1):
        description = describe(path).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {index} | `{relative(path)}` | {description} |")
    lines.extend(["", "Generated output is disposable orientation data, not durable truth.", ""])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    known = contracts()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", required=True, choices=sorted(known))
    parser.add_argument("--seed", action="append", help="Starting path or symbol; repeatable")
    parser.add_argument("--max-files", type=int, default=20)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if not 1 <= args.max_files <= 100:
        parser.error("--max-files must be between 1 and 100")

    contract = known[args.section]
    roots = list(contract.get("focus_roots") or [])
    hints = list(contract.get("seed_hints") or [])
    values = list(args.seed or hints)
    seeds = [path for value in values for path in resolve_seed(value, roots)]
    if not seeds:
        parser.error("no resolvable seed; do not broaden into a full-project scan")

    paths = expand(seeds, roots, args.max_files)
    output = args.output or PROJECT_ROOT / "architecture/runtime/ai/focus" / f"{args.section}.md"
    if not output.is_absolute():
        output = PROJECT_ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "json":
        payload = {
            "section": args.section,
            "contract": contract["path"],
            "seed_protocol": PROTOCOL,
            "seeds": values,
            "files": [{"path": relative(path), "description": describe(path)} for path in paths],
        }
        output.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    else:
        output.write_text(render(args.section, contract, values, paths), encoding="utf-8")
    print(f"Focus map: {relative(output)} ({len(paths)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
