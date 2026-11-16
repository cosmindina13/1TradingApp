"""One screen: what the artifact-contract layer covers, and what is broken.

Answers, in a single command and without reading any prose:

    registered ids         : how many schema ids exist, and which prefixes
    schemas on disk        : *.schema.json files in the canonical registry dir
    schemas not in registry: on-disk schema files no REGISTRY id points at
    orphan schema files    : the same check over the whole schemas/ tree
    sections configured    : sections in architecture/config/contracts.json
    section <name>         : files / valid / invalid for one section
    section_findings rows  : rows in DuckDB table section_findings (n/a if absent)
    row_hash persisted     : whether the DuckDB row carries the writer's hash
    TOTAL                  : every configured artifact, validated

Exit 0 when every artifact validates, no schema is unregistered or orphaned,
and DuckDB persists `row_hash`. Exit 1 otherwise. `--json` prints the same
fields as a dict for a machine reader.

Strictly read-only: the DuckDB connection is opened `read_only=True`, and no
file under `architecture/contracts/` or `TradingTools/` is ever written. When
`architecture/config/contracts.json` does not exist yet, the tool reports
`sections configured : 0` and still exits cleanly — a missing config is not a
contract violation, it is an un-built one.

    python architecture/tools/contract_status.py
    python architecture/tools/contract_status.py --json
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "architecture" / "contracts" / "schemas"
CONFIG = ROOT / "architecture" / "config" / "contracts.toml"
DB_PATH = ROOT / "TradingTools" / "data" / "global_processed.duckdb"

#: DuckDB table the evidence writer persists rows into.
FINDINGS_TABLE = "section_findings"

#: Column that binds a stored row to the artifact bytes it came from.
ROW_HASH_COLUMN = "row_hash"

#: Status values in contracts.json that mean "listed, but not wired yet".
UNADOPTED_STATUS = {"pending", "planned", "not-adopted", "not_adopted", "draft", "todo"}

#: Label column width; every summary line's colon lands in the same column.
_LABEL_WIDTH = 23


def _load_validator():
    """Resolve validate_file whether imported as a package or by file path.

    pytest puts ``architecture/`` on sys.path (pyproject ``pythonpath``), so
    ``from tools.validate_artifact import ...`` works there. Run as a script,
    ``sys.path[0]`` is this directory, so fall back to loading the sibling
    module by path — the same contract ``contract_writer`` honours.
    """
    try:
        from tools.validate_artifact import REGISTRY, SCHEMAS as schema_dir  # type: ignore[import-not-found]
        from tools.validate_artifact import validate_file  # type: ignore[import-not-found]
        return REGISTRY, schema_dir, validate_file
    except ImportError:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "contract_validate_artifact", Path(__file__).with_name("validate_artifact.py")
        )
        if spec is None or spec.loader is None:  # pragma: no cover - defensive
            raise
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.REGISTRY, module.SCHEMAS, module.validate_file


REGISTRY, _REGISTRY_SCHEMAS, validate_file = _load_validator()


# --------------------------------------------------------------------------- #
# schema registry
# --------------------------------------------------------------------------- #
def schema_files(recursive: bool = False) -> list[Path]:
    """Every ``*.schema.json`` in the canonical registry directory."""
    if not SCHEMAS.is_dir():
        return []
    pattern = "**/*.schema.json" if recursive else "*.schema.json"
    return sorted(SCHEMAS.glob(pattern))


def registered_schema_names() -> set[str]:
    """Filenames the registry points at (the only schemas an artifact may use)."""
    return {Path(name).name for name in REGISTRY.values()}


def dangling_registry_entries() -> list[str]:
    """Registry prefixes whose schema file does not exist — an id we cannot honour."""
    return sorted(
        prefix for prefix, name in REGISTRY.items() if not (SCHEMAS / name).is_file()
    )


def files_not_in_registry(recursive: bool = False) -> list[Path]:
    """On-disk schema files no REGISTRY entry references."""
    known = registered_schema_names()
    return [path for path in schema_files(recursive=recursive) if path.name not in known]


# --------------------------------------------------------------------------- #
# section configuration
# --------------------------------------------------------------------------- #
def load_config(path: Path | None = None) -> dict[str, Any]:
    """Read contracts.json; a missing or unreadable file is an empty config."""
    target = Path(path) if path is not None else CONFIG
    if not target.is_file():
        return {}
    try:
        text = target.read_text(encoding="utf-8")
        if target.suffix == ".toml" or not text.lstrip().startswith("{"):
            import tomllib

            data = tomllib.loads(text)
        else:  # legacy JSON fixture
            data = json.loads(text)
    except Exception:  # noqa: BLE001 - a broken config must not crash the health check
        return {}
    return data if isinstance(data, dict) else {}


def configured_sections(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    sections = config.get("sections")
    if not isinstance(sections, dict):
        return {}
    return {str(name): spec for name, spec in sections.items() if isinstance(spec, dict)}


def _resolve_dir(spec: dict[str, Any]) -> Path | None:
    raw = spec.get("evidence_dir") or spec.get("dir") or spec.get("path")
    if not raw:
        return None
    base = Path(str(raw))
    return base if base.is_absolute() else ROOT / base


def _resolve_override(entry: dict[str, Any]) -> dict[str, Any]:
    """Per-location `ids` / `schema_id` overrides an `evidence` entry carries."""
    return {key: entry[key] for key in ("ids", "schema_id", "schema") if entry.get(key)}


def section_locations(spec: dict[str, Any]) -> list[tuple[Path | None, str, dict[str, Any]]]:
    """Every evidence location a section names, as ``(base_dir, glob, overrides)``.

    The top-level ``evidence_dir`` (+ ``glob``) is the FIRST location and keeps exactly
    the meaning it always had; a section with no ``evidence`` list therefore resolves to
    one location and reports the same files it always did. Each ``evidence`` entry adds a
    location with its own ``dir`` + ``glob`` and may override ``ids`` / ``schema_id`` for
    that directory only.
    """
    out: list[tuple[Path | None, str, dict[str, Any]]] = []
    legacy = _resolve_dir(spec)
    if legacy is not None:
        out.append((legacy, str(spec.get("glob") or "*"), {}))

    extra = spec.get("evidence")
    if isinstance(extra, dict):  # one inline table instead of a list
        extra = [extra]
    if isinstance(extra, list):
        for entry in extra:
            if not isinstance(entry, dict):
                continue
            raw = entry.get("dir") or entry.get("evidence_dir") or entry.get("path")
            if not raw:
                continue
            base = Path(str(raw))
            out.append(
                (
                    base if base.is_absolute() else ROOT / base,
                    str(entry.get("glob") or "*"),
                    _resolve_override(entry),
                )
            )
    return out


def section_files(spec: dict[str, Any]) -> list[Path]:
    """Artifacts a section's config points at, sorted, de-duplicated by path.

    A file matched by two locations counts once — an overlapping glob must never inflate
    a section's reported count.
    """
    found: dict[Path, None] = {}
    for base, pattern, _ in section_locations(spec):
        if base is None or not base.is_dir():
            continue
        for path in sorted(base.glob(pattern)):
            if path.is_file():
                found.setdefault(path, None)
    return sorted(found)


def _as_schema_id(value: Any) -> str | None:
    if isinstance(value, str):
        return value or None
    if isinstance(value, dict):
        for key in ("schema", "schema_id", "id"):
            found = value.get(key)
            if isinstance(found, str) and found:
                return found
    return None


def schema_id_for(
    spec: dict[str, Any], path: Path, location: dict[str, Any] | None = None
) -> str | None:
    """Explicit schema id for one artifact, or None to auto-detect from the payload.

    ``ids`` is a mapping of artifact name (exact, glob, or bare stem) to a
    registry id — needed for sections whose artifacts carry no `schema` key at
    all (12-1pm: a bare date-keyed dict whose keys must stay the session dates).

    ``location`` is one `evidence` entry's own overrides: they win for that
    directory, then the section-wide ``ids`` / ``schema_id`` apply, so a section
    can pin different ids per evidence location.
    """
    if location:
        found = _schema_id_in(location, path)
        if found:
            return found
    return _schema_id_in(spec, path)


def _schema_id_in(container: dict[str, Any], path: Path) -> str | None:
    """`ids` / `schema_id` lookup inside one config table (section or location)."""
    ids = container.get("ids")
    if isinstance(ids, str):
        return _as_schema_id(ids)
    if isinstance(ids, list):
        found = [i for i in (_as_schema_id(v) for v in ids) if i]
        return found[0] if len(found) == 1 else None
    if isinstance(ids, dict):
        if path.name in ids:
            return _as_schema_id(ids[path.name])
        if path.stem in ids:
            return _as_schema_id(ids[path.stem])
        for pattern, value in ids.items():
            if fnmatch.fnmatch(path.name, str(pattern)) or fnmatch.fnmatch(
                path.stem, str(pattern)
            ):
                return _as_schema_id(value)
    # No per-file match (or `ids` is an empty table): fall back to the section-wide
    # default. Needed for artifacts that carry no identifier of their own (11-12am ladder).
    for key in ("schema_id", "schema"):
        found = _as_schema_id(container.get(key))
        if found:
            return found
    return None


def is_adopted(spec: dict[str, Any]) -> bool:
    """Whether a section is wired into the contract layer.

    ``adopted: false``, a pending/planned `status`, or a null/absent
    ``evidence_dir`` marks a section that is listed but not yet wired — the
    config says so on purpose rather than guessing a path, so it is reported
    as NOT ADOPTED instead of being silently validated against a wrong directory.
    """
    if spec.get("adopted") is not None:
        return bool(spec["adopted"])
    status = str(spec.get("status") or "").strip().lower()
    if status in UNADOPTED_STATUS:
        return False
    return bool(section_locations(spec))


def section_targets(spec: dict[str, Any]) -> list[tuple[Path, str | None]]:
    """Every ``(artifact, schema id)`` a section's config points at.

    Walks each evidence location in turn so a location's own ``ids`` / ``schema_id``
    overrides apply to exactly the files it matched; the first location that matches a
    path owns it, so an overlapping glob still counts the file once.
    """
    targets: dict[Path, str | None] = {}
    for base, pattern, location in section_locations(spec):
        if base is None or not base.is_dir():
            continue
        for path in sorted(base.glob(pattern)):
            if path.is_file() and path not in targets:
                targets[path] = schema_id_for(spec, path, location)
    return sorted(targets.items())


def audit_section(name: str, spec: dict[str, Any]) -> dict[str, Any]:
    """Validate every artifact one section's config points at."""
    targets = section_targets(spec)
    invalid: list[dict[str, str]] = []
    for path, schema_id in targets:
        try:
            errors = validate_file(path, schema_id=schema_id)
        except Exception as exc:  # noqa: BLE001 - one bad artifact must not stop the report
            errors = [f"validation raised: {exc}"]
        if errors:
            invalid.append(
                {"path": _rel(path), "error": errors[0], "errors": len(errors)}
            )
    files = targets
    return {
        "name": name,
        "files": len(files),
        "valid": len(files) - len(invalid),
        "invalid": len(invalid),
        "adopted": is_adopted(spec),
        "invalid_artifacts": invalid,
    }


# --------------------------------------------------------------------------- #
# DuckDB (optional, read-only)
# --------------------------------------------------------------------------- #
def duckdb_state(path: Path | None = None) -> tuple[int | None, bool | None, list[str]]:
    """(rows, row_hash_persisted, problems) — (None, None, []) when unreadable.

    Opened ``read_only=True``: this tool must never create, migrate, or write a
    database. An absent file or absent table is reported as ``n/a``, not an
    error, so the contract layer can be inspected before the DB exists.
    """
    target = Path(path) if path is not None else DB_PATH
    if not target.is_file():
        return None, None, []
    try:
        import duckdb
    except ImportError:  # pragma: no cover - duckdb is a project dependency
        return None, None, ["duckdb is not importable; DB state not checked"]
    try:
        con = duckdb.connect(str(target), read_only=True)
        try:
            tables = {
                row[0]
                for row in con.execute(
                    "SELECT table_name FROM information_schema.tables"
                ).fetchall()
            }
            if FINDINGS_TABLE not in tables:
                return None, None, []
            rows = con.execute(f"SELECT count(*) FROM {FINDINGS_TABLE}").fetchone()[0]
            columns = [row[0] for row in con.execute(f"DESCRIBE {FINDINGS_TABLE}").fetchall()]
        finally:
            con.close()
    except Exception as exc:  # noqa: BLE001 - a locked DB is not a contract violation
        return None, None, [f"could not read {FINDINGS_TABLE}: {exc}"]
    return int(rows), ROW_HASH_COLUMN in columns, []


# --------------------------------------------------------------------------- #
# report
# --------------------------------------------------------------------------- #
def _rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:  # pragma: no cover - path outside the repo (tests)
        return path.as_posix()


def collect(db_path: Path | None = None, config_path: Path | None = None) -> dict[str, Any]:
    """Build the whole report as a dict — the single source for text and --json."""
    config = load_config(config_path)
    sections = [
        audit_section(name, spec)
        for name, spec in sorted(configured_sections(config).items())
    ]

    unregistered = files_not_in_registry()
    orphans = [
        path
        for path in files_not_in_registry(recursive=True)
        if path not in unregistered
    ]
    dangling = dangling_registry_entries()
    rows, row_hash, db_problems = duckdb_state(db_path)

    total_files = sum(s["files"] for s in sections)
    total_valid = sum(s["valid"] for s in sections)
    total_invalid = sum(s["invalid"] for s in sections)

    problems: list[str] = list(db_problems)
    for entry in dangling:
        name = REGISTRY[entry]
        problems.append(f"registry id {entry!r} points at missing schema {name}")
    for path in unregistered:
        problems.append(f"schema file {_rel(path)} is not in REGISTRY")
    for path in orphans:
        problems.append(f"orphan schema file {_rel(path)} is not in REGISTRY")
    for section in sections:
        for bad in section["invalid_artifacts"]:
            problems.append(f"{section['name']}: INVALID {bad['path']} — {bad['error']}")
    if row_hash is False:
        problems.append(
            f"{FINDINGS_TABLE} has no {ROW_HASH_COLUMN} column; stored rows cannot be "
            "matched to the artifact bytes they came from"
        )

    ok = (
        total_invalid == 0
        and not unregistered
        and not orphans
        and not dangling
        and row_hash is not False
    )
    return {
        "registered_ids": len(REGISTRY),
        "registered_prefixes": sorted(REGISTRY),
        "schemas_on_disk": len(schema_files()),
        "schemas_not_in_registry": len(unregistered),
        "orphan_schema_files": len(orphans),
        "sections_configured": len(sections),
        "sections": sections,
        "section_findings_rows": rows,
        "row_hash_persisted": row_hash,
        "total": {"files": total_files, "valid": total_valid, "invalid": total_invalid},
        "ok": ok,
        "problems": problems,
    }


def _line(label: str, value: str) -> str:
    return f"{label:<{_LABEL_WIDTH}}: {value}"


def render(report: dict[str, Any]) -> str:
    """The text report: stable labels, one value each, greppable."""
    out = [
        _line(
            "registered ids",
            f"{report['registered_ids']} ({', '.join(report['registered_prefixes'])})",
        ),
        _line("schemas on disk", str(report["schemas_on_disk"])),
        _line("schemas not in registry", str(report["schemas_not_in_registry"])),
        _line("orphan schema files", str(report["orphan_schema_files"])),
        _line("sections configured", str(report["sections_configured"])),
    ]
    for section in report["sections"]:
        value = (
            f"{section['files']} files, {section['valid']} valid, "
            f"{section['invalid']} invalid"
        )
        if not section["adopted"]:
            value += "  NOT ADOPTED"
        out.append(_line(f"section {section['name']}", value))
    rows = report["section_findings_rows"]
    out.append(_line("section_findings rows", "n/a" if rows is None else str(rows)))
    persisted = report["row_hash_persisted"]
    out.append(_line("row_hash persisted", "n/a" if persisted is None else ("yes" if persisted else "no")))
    total = report["total"]
    out.append(
        _line(
            "TOTAL",
            f"{total['files']} files, {total['valid']} valid, {total['invalid']} invalid",
        )
    )
    if report["problems"]:
        out.append("")
        for problem in report["problems"]:
            out.append(f"  ! {problem}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print the report as a JSON dict")
    ap.add_argument("--db", type=Path, default=None, help="inspect this DuckDB file instead of the default")
    args = ap.parse_args(argv)

    report = collect(db_path=args.db)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
