"""Validate a miniend evidence artifact against a JSON Schema in architecture/contracts/schemas/.

JSON Schema cannot compare two properties (count <= denominator), so the one rule that
matters most for this project is enforced here as a semantic pass. Exit 1 on any error.

Auto-detection probes three keys in order — `schema`, `schema_version`, then `contract` —
so an artifact that identifies itself only through the `miniend.result/1.0` envelope
(09-10am's event_data/normalized/**) is validated without a pinned id.

    python architecture/tools/validate_artifact.py <artifact.json> [...]
    python architecture/tools/validate_artifact.py --section 1-230pm
    python architecture/tools/validate_artifact.py --section 09-10am
    python architecture/tools/validate_artifact.py --schema miniend.events/1 <artifact.json>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "architecture" / "contracts" / "schemas"

#: human-written section -> evidence map; every tool only ever reads it
CONTRACTS = ROOT / "architecture" / "config" / "contracts.toml"

#: artifact `schema` prefix -> schema file
REGISTRY = {
    "miniend.event_data/": "event_data.schema.json",
    "miniend.events/": "events.schema.json",
    "miniend.moves/": "moves.schema.json",
    "miniend.manifest/": "manifest.schema.json",
    # no `schema` key on these: the id is read from their `contract` key instead
    "miniend.result/": "result_envelope.schema.json",
    "miniend.outcomes_0910/": "outcomes_0910.schema.json",
    "miniend.ladder_1100/": "ladder_1100.schema.json",
    "miniend.event_data_1011/": "event_data_1011.schema.json",
    "miniend.phase_1011/": "phase_1011.schema.json",
    "miniend.start_of_hour_1011/": "start_of_hour_1011.schema.json",
    # 07-09am: 9 shapes. These artifacts self-declare ids with no registered prefix
    # (`miniend.start_of_hour/1.0`, `miniend.pre_london/1.0`), so contracts.toml pins
    # every 07-09am filename to one of the ids below.
    "miniend.start_of_hour_0709/": "start_of_hour_0709.schema.json",
    "miniend.opening_0700/": "opening_0700.schema.json",
    "miniend.scan_0709/": "scan_0709.schema.json",
    "miniend.tools_study_0709/": "tools_study_0709.schema.json",
    "miniend.volume_scanner_0709/": "volume_scanner_0709.schema.json",
    "miniend.spike_event_0709/": "spike_event_0709.schema.json",
    "miniend.extension_0830_0709/": "extension_0830_0709.schema.json",
    "miniend.pre_london_0709/": "pre_london_0709.schema.json",
    "miniend.pre_london_latest_0709/": "pre_london_latest_0709.schema.json",
}


def resolve_schema(schema_id: str) -> Path | None:
    """Map an explicit artifact id (or a payload's `schema` value) to a schema file."""
    for prefix, name in REGISTRY.items():
        if str(schema_id).startswith(prefix):
            return SCHEMAS / name
    return None


def pick_schema(payload: dict, schema_id: str | None = None) -> Path | None:
    """Resolve the schema for a payload.

    When `schema_id` is given it wins outright — needed for artifacts that carry no
    schema key at all (e.g. the date-keyed daily events artifact).

    Otherwise the payload is probed in a fixed order: `schema`, then `schema_version`,
    then `contract`. The first two are the original behaviour and are still the first
    two probes (the first *present and truthy* one wins, even when it resolves to no
    schema). `contract` is a new fallback only: the miniend.result envelope files carry
    `contract: "miniend.result/1.0"` and no `schema` key, so without this probe they
    would report "no schema registered for identifier None".
    """
    if schema_id is not None:
        return resolve_schema(schema_id)
    for key in ("schema", "schema_version", "contract"):
        ident = payload.get(key)
        if ident:
            return resolve_schema(str(ident))
    return None



class SectionError(Exception):
    """A `--section` request that cannot be resolved to a file list.

    Raised instead of letting a missing directory, an unmapped section, or an empty
    glob surface as a traceback or — worse — as a silent zero-file success.
    """


def read_config(path: Path) -> dict:
    """Parse the section map. TOML is canonical; a legacy .json is still accepted.

    TOML was chosen over JSON because it allows comments — the map is hand-written
    and needs to say *why* a section is unadopted, not just that it is.
    """
    text = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix == ".toml" or not text.lstrip().startswith("{"):
        import tomllib

        return tomllib.loads(text)
    return json.loads(text)


def load_sections() -> dict[str, dict]:
    """Read `architecture/config/contracts.toml` and return its `sections` map.

    The file is human-written and read-only for tools: this function never writes it.
    Read at call time (not import time) so a test or a caller can point `CONTRACTS`
    at a fixture without reloading the module.
    """
    if not CONTRACTS.is_file():
        return {}
    try:
        data = read_config(CONTRACTS)
    except Exception:  # noqa: BLE001 - a broken map must not crash the validator
        return {}
    sections = data.get("sections") if isinstance(data, dict) else None
    return sections if isinstance(sections, dict) else {}


def contracts_label() -> str:
    """Repo-relative name for the contracts map, safe for a map outside the repo."""
    try:
        return CONTRACTS.relative_to(ROOT).as_posix()
    except ValueError:
        return str(CONTRACTS)


def evidence_locations(spec: dict) -> list[tuple[str, str, dict]]:
    """Every evidence location a section entry names, as `(dir, glob, overrides)`.

    The top-level `evidence_dir` + `glob` pair is the FIRST location and keeps exactly
    the meaning it always had, so a section without an `evidence` list resolves to one
    location and behaves byte-for-byte as before.

    Each `evidence` entry is an ADDITIONAL location with its own `dir` + `glob`; an entry
    may also carry its own `ids` / `schema_id` to override the section-wide values for
    just that directory (its `overrides` dict, empty when it inherits them).
    """
    out: list[tuple[str, str, dict]] = []
    legacy_dir = spec.get("evidence_dir")
    if legacy_dir:
        out.append((str(legacy_dir), str(spec.get("glob") or "*"), {}))

    extra = spec.get("evidence")
    if isinstance(extra, dict):  # a single inline table instead of a list
        extra = [extra]
    if isinstance(extra, list):
        for entry in extra:
            if not isinstance(entry, dict):
                continue
            raw_dir = entry.get("dir") or entry.get("evidence_dir")
            if not raw_dir:
                continue
            overrides = {
                key: entry[key] for key in ("ids", "schema_id", "schema") if entry.get(key)
            }
            out.append((str(raw_dir), str(entry.get("glob") or "*"), overrides))
    return out


def section_files(name: str) -> list[tuple[Path, str | None]]:
    """Resolve one section name to its evidence files and any explicit artifact ids.

    Returns `(path, schema_id)` pairs, sorted by path. Resolution order: the per-file
    `ids` entry (location-level first, then the section's), then a location-level
    `schema_id`, then the section-wide `schema_id` default, else None → auto-detect from
    the payload's own identifier. Raises `SectionError` with a human-readable reason for
    every way the request can fail.

    A section may name several locations (see `evidence_locations`); files are collected
    from all of them and de-duplicated by path, so an overlapping glob cannot make a
    section count the same artifact twice.
    """
    sections = load_sections()
    if not sections:
        raise SectionError(
            f"no section contracts configured — {CONTRACTS} is missing, unreadable, "
            "or has no `sections` map"
        )
    spec = sections.get(name)
    if spec is None:
        configured = ", ".join(sorted(sections))
        raise SectionError(f"unknown section {name!r} — configured sections: {configured}")
    if not isinstance(spec, dict):
        raise SectionError(f"section {name!r} has a malformed entry in {CONTRACTS}")

    locations = evidence_locations(spec)
    if not locations:
        raise SectionError(
            f"section {name!r} is not adopted yet — its evidence_dir is null in "
            f"{contracts_label()}; fill in evidence_dir and glob there "
            "before validating it with --section"
        )

    # Per-file ids win; then a section-wide default (`schema_id`), for sections whose
    # artifacts carry no identifier of their own (the 11-12am ladder is one).
    section_ids = spec.get("ids") or {}
    section_default_id = spec.get("schema_id") or None
    resolved: dict[Path, str | None] = {}
    for evidence_dir, pattern, overrides in locations:
        base = ROOT / evidence_dir
        if not base.is_dir():
            raise SectionError(
                f"section {name!r} evidence_dir does not exist: {evidence_dir} "
                f"(configured in {contracts_label()})"
            )
        files = sorted(p for p in base.glob(pattern) if p.is_file())
        if not files:
            raise SectionError(
                f"section {name!r}: no files match {pattern!r} in {evidence_dir}"
            )
        ids = overrides.get("ids") or section_ids
        default_id = overrides.get("schema_id") or overrides.get("schema") or section_default_id
        for path in files:
            if path not in resolved:  # first location that matches a path owns it
                resolved[path] = ids.get(path.name) or default_id

    return sorted(resolved.items())


def semantic_errors(payload: dict) -> list[str]:
    """Rules a JSON Schema cannot express."""
    out: list[str] = []
    rates = payload.get("rates") or {}
    for name, rec in rates.items():
        if not isinstance(rec, dict):
            continue
        count, den = rec.get("count"), rec.get("denominator")
        if isinstance(count, int) and isinstance(den, int) and isinstance(count, bool) is False:
            if den and count > den:
                out.append(f"$.rates.{name}: count {count} > denominator {den}")
    win = payload.get("window") or {}
    exp, obs = win.get("expected_bars"), win.get("observed_bars")
    if isinstance(exp, int) and isinstance(obs, int) and obs > exp:
        out.append(f"$.window: observed_bars {obs} > expected_bars {exp}")
    return out


def validate_file(path: Path, schema_id: str | None = None) -> list[str]:
    """Validate one artifact. `schema_id` selects a registered shape explicitly.

    Without `schema_id` the schema is auto-detected from the payload's `schema` key,
    exactly as before. With it, the payload's own key is ignored (an artifact that
    carries no schema key at all can still be validated).
    """
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return [f"cannot read JSON: {exc}"]
    if not isinstance(payload, dict):
        return ["artifact must be a JSON object"]
    if schema_id is not None:
        schema_path = resolve_schema(schema_id)
        if schema_path is None or not schema_path.exists():
            known = ", ".join(f"{k}*" for k in REGISTRY)
            return [
                f"no schema registered for artifact id {schema_id!r} "
                f"(registered prefixes: {known}) — an unknown id is INVALID, never 'not applicable'"
            ]
    else:
        schema_path = pick_schema(payload)
        if schema_path is None or not schema_path.exists():
            ident = (
                payload.get("schema")
                or payload.get("schema_version")
                or payload.get("contract")
            )
            return [f"no schema registered for identifier {ident!r}"]
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    errs = []
    for err in sorted(Draft202012Validator(schema).iter_errors(payload), key=lambda e: list(e.path)):
        ptr = "$" + "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in err.path)
        errs.append(f"{ptr}: {err.message}")
    return errs + semantic_errors(payload)


def list_registry() -> int:
    """Print every artifact schema id an agent may encounter, and where it lives."""
    for prefix, name in REGISTRY.items():
        path = SCHEMAS / name
        title = ""
        if path.exists():
            title = json.loads(path.read_text(encoding="utf-8")).get("title", "")
        print(f"{prefix}*  ->  {name}  ({title})")
    print("\nAn artifact whose `schema` matches no prefix above is INVALID.")
    list_sections()
    return 0


def list_sections() -> None:
    """Print the configured sections and every evidence glob each one resolves to."""
    sections = load_sections()
    print(f"\nSections ({contracts_label()}):")
    if not sections:
        print("  none configured")
        return
    for name in sorted(sections):
        spec = sections[name] if isinstance(sections[name], dict) else {}
        locations = evidence_locations(spec)
        ids = spec.get("ids") or {}
        if not locations:
            print(f"  {name:<10} (not adopted yet — evidence_dir is null)")
            continue
        suffix = f"  [{', '.join(sorted(ids))} pinned by id]" if ids else ""
        evidence_dir, pattern, _ = locations[0]
        print(f"  {name:<10} {evidence_dir}/{pattern}{suffix}")
        for evidence_dir, pattern, _ in locations[1:]:
            print(f"  {'':<10} {evidence_dir}/{pattern}")



def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        epilog="Registry: " + ", ".join(f"{k}* -> {v}" for k, v in REGISTRY.items()),
    )
    ap.add_argument("--list", action="store_true", help="print the schema registry and exit")
    ap.add_argument("paths", nargs="*", type=Path)
    ap.add_argument(
        "--section",
        help="validate a whole section using its entry in architecture/config/contracts.json",
    )
    ap.add_argument(
        "--schema",
        metavar="ID",
        default=None,
        help=(
            "validate every path against this artifact id instead of the payload's own `schema` key "
            "(e.g. --schema miniend.events/1 for artifacts that carry no schema key)"
        ),
    )
    args = ap.parse_args()
    targets = list(args.paths)
    pinned: dict[Path, str | None] = {}
    if args.section:
        try:
            resolved = section_files(args.section)
        except SectionError as exc:
            print(f"ERROR: {exc}")
            return 2
        for path, schema_id in resolved:
            if path not in pinned:
                pinned[path] = schema_id
                targets.append(path)
    if args.list:
        return list_registry()
    if not targets:
        ap.error("give artifact paths, --section <name>, or --list")
    failed = 0
    for path in targets:
        # An explicit --schema always wins; otherwise the contracts.json id for this
        # file (if any), otherwise auto-detection from the payload.
        schema_id = args.schema or pinned.get(path)
        errs = validate_file(path, schema_id=schema_id)

        if errs:
            failed += 1
            print(f"INVALID {path.name}")
            for e in errs:
                print(f"   - {e}")
        else:
            print(f"VALID   {path.name}")
    print(f"\n{len(targets) - failed}/{len(targets)} valid")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
