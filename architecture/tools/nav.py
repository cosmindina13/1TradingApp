"""nav.py — Unified three-step navigation command for 1TradingApp.

One entrypoint that composes the resolver (cached path/data authority) and the
focus map (bounded fallback) so a single tool call answers:
  - resolve: canonical paths/data for a section (cache-hit when unchanged)
  - map:     a bounded, seed-scoped focus map (regenerated only when inputs change)

Usage (all flags compose; one call, never 20 variants):

    # resolve paths for a section
    nav --section miniend

    # resolve + generate a focus map
    nav --section miniend --seed TradingTools/miniend/_run_query.py --map

    # resolve + map, JSON output, more files, refresh cache
    nav --section db-data-pipeline --map --format json --max-files 16 --refresh

    # every section
    nav --all-sections --map --format json

Pre-render rule: the focus map is reused when the section, seeds, and the
sources it depends on are unchanged; it is regenerated only when those inputs
differ (fingerprint check). The resolver is always a cache-hit when paths have
not changed. So "run once, reuse until edits" is the default behaviour.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from path_data_resolver import (  # noqa: E402  (import sibling tool)
    PathDataResolver,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SKILL_HOME = PROJECT_ROOT / ".hermes" / "skills"
FOCUS_DIR = PROJECT_ROOT / "architecture" / "runtime" / "ai" / "focus"
VENV_PY = PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"
SECTIONS = ["daily-events", "db-data-pipeline", "miniend", "raccoon-coach"]


# --------------------------------------------------------------------------- #
# Focus-map pre-render cache (reuse when inputs unchanged)
# --------------------------------------------------------------------------- #
def _hash(*parts: str) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(p.encode("utf-8", errors="replace"))
        h.update(b"\x00")
    return h.hexdigest()[:16]


def _source_hashes() -> dict[str, str]:
    """Content-independent-ish fingerprint of the skills the map inspects."""
    out: dict[str, str] = {}
    for skill in ("miniend", "db-data-pipeline", "daily-events", "raccoon-coach"):
        p = SKILL_HOME / skill / "SKILL.md"
        if p.exists():
            try:
                out[skill] = str(p.stat().st_mtime_ns)
            except OSError:
                out[skill] = "missing"
    return out


def _stable_stamp(
    section: str, seeds: list[str], max_files: int, fmt: str, source_hashes: dict[str, str]
) -> str:
    return _hash(
        section, *sorted(seeds), str(max_files), fmt, json.dumps(source_hashes, sort_keys=True)
    )


def _focus_output(args, section: str) -> Path:
    """Return the output path for one section's focus map."""
    fmt = args.format
    ext = "md" if fmt == "markdown" else "json"
    if args.output and not args.all_sections:
        return Path(args.output)
    return FOCUS_DIR / f"{section}-nav.{ext}"


def _load_rendered(args, section: str) -> Path | None:
    """Return a ready map file if inputs are unchanged; else None (regenerate)."""
    out = _focus_output(args, section)
    stamp_file = FOCUS_DIR / f"{section}-nav.{args.format}.stamp"
    if not out.exists() or not stamp_file.exists():
        return None
    try:
        cached_stamp = stamp_file.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    current = _stable_stamp(section, args.seed or [], args.max_files, args.format, _source_hashes())
    return out if cached_stamp == current else None


def _render_map(args, section: str) -> Path:
    """Regenerate one section's focus map via the bounded focus_map tool."""
    cmd = [
        str(VENV_PY),
        str(PROJECT_ROOT / "architecture" / "tools" / "focus_map.py"),
        "--section",
        section,
        "--max-files",
        str(args.max_files),
        "--format",
        args.format,
    ]
    for seed in args.seed:
        cmd += ["--seed", seed]
    out = _focus_output(args, section)
    if out.suffix == "json":
        # focus_map can emit JSON to stdout; capture it
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        out.write_text(res.stdout, encoding="utf-8")
    else:
        res = subprocess.run(
            cmd + ["--output", str(out)], capture_output=True, text=True, check=True
        )
        if res.returncode != 0:
            sys.stderr.write(res.stderr)
            raise SystemExit(res.returncode)
    stamp = _stable_stamp(section, args.seed or [], args.max_files, args.format, _source_hashes())
    (FOCUS_DIR / f"{section}-nav.{args.format}.stamp").write_text(stamp, encoding="utf-8")
    return out


# --------------------------------------------------------------------------- #
# Bundle the answer
# --------------------------------------------------------------------------- #
def build_bundle(args, resolver: PathDataResolver) -> dict:
    resolution = {}
    sections = SECTIONS if getattr(args, "all_sections", False) else [args.section]
    for sec in sections:
        try:
            resolution[sec] = {a: str(p) for a, p in resolver.resolve_all(sec).items()}
        except Exception as exc:  # noqa: BLE001  report, don't crash the bundle
            resolution[sec] = {"error": str(exc)}

    bundle = {"sections": resolution}
    if getattr(args, "map", False):
        focus_maps = {}
        for section in sections:
            rendered = _load_rendered(args, section)
            reused = rendered is not None
            if rendered is None:
                rendered = _render_map(args, section)
            focus_maps[section] = {"path": str(rendered), "reused": reused}
        bundle["focus_maps"] = focus_maps
        if not getattr(args, "all_sections", False):
            section = sections[0]
            bundle["focus_map"] = focus_maps[section]["path"]
            bundle["focus_map_reused"] = focus_maps[section]["reused"]
    return bundle


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    g = p.add_mutually_exclusive_group()
    g.add_argument("--section", choices=SECTIONS, help="section to resolve/map")
    g.add_argument("--all-sections", action="store_true", help="resolve all four sections")
    p.add_argument("--map", action="store_true", help="also generate a bounded focus map")
    p.add_argument("--seed", action="append", default=[], help="seed path/symbol; repeatable")
    p.add_argument("--max-files", type=int, default=12, help="focus-map file cap (default 12)")
    p.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="focus-map output format (default markdown)",
    )
    p.add_argument("--output", help="override focus-map output path")
    p.add_argument("--refresh", action="store_true", help="force-refresh resolver cache")
    p.add_argument("--strict", action="store_true", help="strict resolver fingerprinting")
    args = p.parse_args(argv)

    if not (args.section or args.all_sections):
        p.error("provide --section <name> or --all-sections")

    sections = SECTIONS if args.all_sections else [args.section]
    resolver = PathDataResolver.from_project(
        PROJECT_ROOT,
        config_path=PROJECT_ROOT / "architecture" / "config" / "data-sources.json",
        cache_path=PROJECT_ROOT
        / "architecture"
        / "runtime"
        / "ai"
        / "cache"
        / "path-resolver.json",
    )
    # populate cache / revalidate (cache-hit when unchanged).
    # One section failing to resolve (e.g. an optional resource is absent) must
    # not abort the whole command; build_bundle reports errors per-section.
    for sec in sections:
        try:
            resolver.resolve_all(sec)
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write(f"warning: section {sec!r} did not fully resolve: {exc}\n")

    bundle = build_bundle(args, resolver)
    if args.format == "json" or (args.map and args.format == "json"):
        print(json.dumps(bundle, indent=2))
    else:
        print(f"Sections: {', '.join(sections)}")
        for sec, res in bundle["sections"].items():
            print(f"\n[{sec}]")
            for alias, path in res.items() if isinstance(res, dict) else []:
                print(f"  {alias}: {path}")
        if "focus_maps" in bundle:
            for section, item in bundle["focus_maps"].items():
                print(
                    f"\nfocus_map[{section}]: {item['path']}"
                    + (" (reused)" if item["reused"] else " (generated)")
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
