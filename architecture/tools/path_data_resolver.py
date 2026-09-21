"""Resolve declared project paths with pathlib and a validated persistent cache."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any


class ResolverError(RuntimeError):
    """Base class for resolver failures."""


class InvalidConfigError(ResolverError):
    """The resolver configuration is malformed or unsafe."""


class UnknownSectionError(ResolverError):
    """The requested section is not declared."""


class UnknownAliasError(ResolverError):
    """The requested resource alias is not declared."""


class SectionAliasError(ResolverError):
    """A resource is declared but is not allowed for the section."""


class ResourceUnavailableError(ResolverError):
    """A declared resource does not exist or has the wrong kind."""


class PathDataResolver:
    """Resolve only aliases declared by a section contract.

    The resolver deliberately does not walk the application tree. A section
    snapshot contains only its declared resources and is cached under
    ``architecture/runtime/ai/cache/``. Cache hits compare cheap metadata; ``refresh`` or
    ``strict`` performs a stronger fingerprint check.
    """

    schema_version = 1
    resolver_version = 1

    @classmethod
    def from_project(
        cls,
        project_root: Path | str | None = None,
        *,
        config_path: Path | str | None = None,
        cache_path: Path | str | None = None,
    ) -> PathDataResolver:
        root = (
            Path(project_root).expanduser().resolve()
            if project_root
            else Path(__file__).resolve().parents[2]
        )
        config_value = (
            Path(config_path) if config_path else Path("architecture/config/data-sources.json")
        )
        cache_value = (
            Path(cache_path)
            if cache_path
            else Path("architecture/runtime/ai/cache/path-resolver.json")
        )
        config = config_value if config_value.is_absolute() else root / config_value
        cache = cache_value if cache_value.is_absolute() else root / cache_value
        return cls(root, config, cache)

    def __init__(
        self, project_root: Path | str, config_path: Path | str, cache_path: Path | str
    ) -> None:
        self.project_root = Path(project_root).expanduser().resolve()
        if not self.project_root.is_dir():
            raise InvalidConfigError(f"project root is not a directory: {self.project_root}")
        self.config_path = self._absolute(project_root, config_path)
        self.cache_path = self._absolute(project_root, cache_path)
        self._ensure_inside_root(self.config_path, "config path")
        self._ensure_inside_root(self.cache_path, "cache path")
        self.config = self._load_config()
        self._validate_config()

    @staticmethod
    def _absolute(root: Path | str, path: Path | str) -> Path:
        value = Path(path).expanduser()
        return (
            value.resolve()
            if value.is_absolute()
            else (Path(root).expanduser().resolve() / value).resolve()
        )

    def _ensure_inside_root(self, path: Path, label: str) -> None:
        try:
            path.relative_to(self.project_root)
        except ValueError as exc:
            raise InvalidConfigError(
                f"{label} must stay inside {self.project_root}: {path}"
            ) from exc

    def _load_config(self) -> dict[str, Any]:
        try:
            value = json.loads(self.config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise InvalidConfigError(
                f"cannot read resolver config {self.config_path}: {exc}"
            ) from exc
        if not isinstance(value, dict):
            raise InvalidConfigError("resolver config must be a JSON object")
        return value

    def _reload_config(self) -> None:
        self.config = self._load_config()
        self._validate_config()

    def _validate_config(self) -> None:
        if self.config.get("schema_version") != self.schema_version:
            raise InvalidConfigError(
                f"unsupported schema_version: {self.config.get('schema_version')!r}"
            )
        project = self.config.get("project", {})
        if not isinstance(project, dict) or project.get("root", ".") != ".":
            raise InvalidConfigError("project.root must be '.'")
        sections = self.config.get("sections")
        resources = self.config.get("resources")
        if not isinstance(sections, dict) or not sections:
            raise InvalidConfigError("sections must be a non-empty object")
        if not isinstance(resources, dict) or not resources:
            raise InvalidConfigError("resources must be a non-empty object")
        for section, definition in sections.items():
            if not isinstance(section, str) or not isinstance(definition, dict):
                raise InvalidConfigError("each section must be an object")
            aliases = definition.get("resources")
            if not isinstance(aliases, list) or not all(
                isinstance(alias, str) for alias in aliases
            ):
                raise InvalidConfigError(f"section {section!r} resources must be a list of aliases")
            for alias in aliases:
                if alias not in resources:
                    raise InvalidConfigError(
                        f"section {section!r} references unknown resource {alias!r}"
                    )
        for alias, definition in resources.items():
            if not isinstance(alias, str) or not isinstance(definition, dict):
                raise InvalidConfigError("each resource must be an object")
            path = definition.get("path")
            kind = definition.get("kind")
            fingerprint = definition.get("fingerprint", "metadata")
            if not isinstance(path, str) or not path:
                raise InvalidConfigError(f"resource {alias!r} needs a path")
            if kind not in {"file", "directory"}:
                raise InvalidConfigError(f"resource {alias!r} has invalid kind {kind!r}")
            if fingerprint not in {"metadata", "sha256", "directory"}:
                raise InvalidConfigError(
                    f"resource {alias!r} has invalid fingerprint {fingerprint!r}"
                )
            if not isinstance(definition.get("required", True), bool):
                raise InvalidConfigError(f"resource {alias!r} required must be boolean")
            self._resource_path(alias)

    def _resource_path(self, alias: str) -> Path:
        raw = Path(self.config["resources"][alias]["path"]).expanduser()
        path = raw.resolve() if raw.is_absolute() else (self.project_root / raw).resolve()
        self._ensure_inside_root(path, f"resource {alias!r} path")
        return path

    def _section_aliases(self, section: str) -> list[str]:
        if section not in self.config["sections"]:
            raise UnknownSectionError(f"unknown section: {section}")
        return list(self.config["sections"][section]["resources"])

    def resolve(self, alias: str, section: str) -> Path:
        """Resolve one alias allowed by ``section``."""
        self._reload_config()
        if section not in self.config["sections"]:
            raise UnknownSectionError(f"unknown section: {section}")
        if alias not in self.config["resources"]:
            raise UnknownAliasError(f"unknown resource alias: {alias}")
        if alias not in self.config["sections"][section]["resources"]:
            raise SectionAliasError(f"resource {alias!r} is not declared for section {section!r}")
        return self.resolve_all(section)[alias]

    def resolve_all(
        self, section: str, *, refresh: bool = False, strict: bool = False
    ) -> dict[str, Path]:
        """Resolve a section snapshot, reusing a valid persistent cache."""
        self._reload_config()
        aliases = self._section_aliases(section)
        config_digest = self._digest_bytes(self.config_path.read_bytes())
        cached = self._load_cache()
        snapshot = cached.get("sections", {}).get(section) if isinstance(cached, dict) else None
        if not refresh and self._cache_matches(snapshot, section, aliases, config_digest, strict):
            return {
                alias: self.project_root / item["path"]
                for alias, item in snapshot["resources"].items()
            }

        resources: dict[str, Path] = {}
        fingerprints: dict[str, dict[str, Any]] = {}
        for alias in aliases:
            path = self._resource_path(alias)
            self._require_resource(alias, path)
            resources[alias] = path
            fingerprints[alias] = self._fingerprint(path, self.config["resources"][alias], strict)

        snapshot = {
            "config_sha256": config_digest,
            "resources": {
                alias: {
                    "path": self._relative(resources[alias]).as_posix(),
                    "kind": self.config["resources"][alias]["kind"],
                    "fingerprint": fingerprints[alias],
                }
                for alias in aliases
            },
        }
        self._write_cache_section(section, snapshot)
        return resources

    def _load_cache(self) -> dict[str, Any]:
        if not self.cache_path.is_file():
            return {}
        try:
            value = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        return value if isinstance(value, dict) else {}

    def _cache_matches(
        self,
        snapshot: Any,
        section: str,
        aliases: list[str],
        config_digest: str,
        strict: bool,
    ) -> bool:
        if not isinstance(snapshot, dict):
            return False
        if snapshot.get("project_root") != self.project_root.as_posix():
            return False
        if snapshot.get("resolver_version") != self.resolver_version:
            return False
        if snapshot.get("config_sha256") != config_digest:
            return False
        resources = snapshot.get("resources")
        if not isinstance(resources, dict) or set(resources) != set(aliases):
            return False
        for alias in aliases:
            item = resources.get(alias)
            if (
                not isinstance(item, dict)
                or item.get("kind") != self.config["resources"][alias]["kind"]
            ):
                return False
            try:
                path = self._resource_path(alias)
            except ResolverError:
                return False
            if item.get("path") != self._relative(path).as_posix():
                return False
            if not self._fingerprint_matches(
                path, item.get("fingerprint"), self.config["resources"][alias], strict
            ):
                return False
        return True

    def _require_resource(self, alias: str, path: Path) -> None:
        definition = self.config["resources"][alias]
        exists = path.is_dir() if definition["kind"] == "directory" else path.is_file()
        if not exists and definition.get("required", True):
            raise ResourceUnavailableError(f"{alias} is unavailable: {path}")

    @staticmethod
    def _digest_bytes(value: bytes) -> str:
        return hashlib.sha256(value).hexdigest()

    def _fingerprint(self, path: Path, definition: dict[str, Any], strict: bool) -> dict[str, Any]:
        kind = definition["kind"]
        mode = definition.get("fingerprint", "metadata")
        if not path.exists():
            # An optional resource that is currently absent is not an error:
            # record a stable "missing" fingerprint so caching still matches.
            ftype = (
                "directory"
                if kind == "directory"
                else ("sha256" if (strict or mode == "sha256") else "metadata")
            )
            return {"type": ftype, "value": None, "stat": None}
        if kind == "directory":
            stat = self._stat(path)
            if strict or mode == "directory":
                value = self._digest_bytes(self._directory_metadata(path))
            else:
                value = self._digest_bytes(json.dumps(stat, sort_keys=True).encode("utf-8"))
            return {"type": "directory", "value": value, "stat": stat}
        stat = self._stat(path)
        if strict or mode == "sha256":
            value = self._digest_bytes(path.read_bytes())
            return {"type": "sha256", "value": value, "stat": stat}
        return {"type": "metadata", "stat": stat}

    def _fingerprint_matches(
        self,
        path: Path,
        cached: Any,
        definition: dict[str, Any],
        strict: bool,
    ) -> bool:
        if not isinstance(cached, dict) or cached.get("type") not in {
            "metadata",
            "sha256",
            "directory",
        }:
            return False
        try:
            current = self._fingerprint(path, definition, strict)
        except (OSError, ResolverError):
            return False
        if strict:
            return current.get("value") == cached.get("value")
        return current.get("stat") == cached.get("stat")

    @staticmethod
    def _stat(path: Path) -> dict[str, int]:
        value = path.stat()
        return {"size": value.st_size, "mtime_ns": value.st_mtime_ns, "mode": value.st_mode}

    def _directory_metadata(self, path: Path) -> bytes:
        rows: list[dict[str, Any]] = []
        for child in sorted(path.rglob("*"), key=lambda item: item.as_posix()):
            try:
                stat = child.stat()
            except OSError:
                continue
            rows.append(
                {
                    "path": child.relative_to(path).as_posix(),
                    "kind": "directory" if child.is_dir() else "file",
                    "size": stat.st_size,
                    "mtime_ns": stat.st_mtime_ns,
                }
            )
        return json.dumps(rows, sort_keys=True, separators=(",", ":")).encode("utf-8")

    def _relative(self, path: Path) -> Path:
        return path.relative_to(self.project_root)

    def _write_cache_section(self, section: str, snapshot: dict[str, Any]) -> None:
        current = self._load_cache()
        sections = current.setdefault("sections", {})
        if not isinstance(sections, dict):
            sections = {}
            current["sections"] = sections
        sections[section] = {
            "resolver_version": self.resolver_version,
            "project_root": self.project_root.as_posix(),
            **snapshot,
        }
        current["schema_version"] = self.schema_version
        current["resolver_version"] = self.resolver_version
        current["project_root"] = self.project_root.as_posix()
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.cache_path.with_name(f".{self.cache_path.name}.tmp")
        temporary.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(temporary, self.cache_path)


def main(argv: list[str] | None = None) -> int:
    default_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", required=True)
    parser.add_argument("--alias")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument(
        "--config", type=Path, default=Path("architecture/config/data-sources.json")
    )
    parser.add_argument(
        "--cache",
        type=Path,
        default=Path("architecture/runtime/ai/cache/path-resolver.json"),
    )
    parser.add_argument("--root", type=Path, default=default_root)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    root = args.root.expanduser().resolve()
    config = args.config if args.config.is_absolute() else root / args.config
    cache = args.cache if args.cache.is_absolute() else root / args.cache
    resolver = PathDataResolver(root, config, cache)
    if args.alias:
        paths = {args.alias: resolver.resolve(args.alias, args.section)}
    else:
        paths = resolver.resolve_all(args.section, refresh=args.refresh, strict=args.strict)
    payload = {
        "section": args.section,
        "config": str(resolver.config_path),
        "cache": str(resolver.cache_path),
        "paths": {alias: str(path) for alias, path in paths.items()},
    }
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.output:
        output = args.output if args.output.is_absolute() else root / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
