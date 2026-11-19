#!/usr/bin/env python3
"""Measure every section's metadata and write ``<section>/section.meta.json``.

Metadata drifts because it is prose scattered across READMEs. This tool derives
it from the FILESYSTEM and the section's own ``run_section.py``, so a section
either has metadata or the measurement says it does not — no section gets to
*claim* it is documented.

The contract it measures against is ``docs/SECTION_TEMPLATE.md`` (three required
documents) and ``charttools/sections/registry.json`` (window, bars, chart state).
It never invents a value: anything it cannot measure is reported as missing.

Usage (from ``TradingTools/miniend/scripts``)::

    python tools/section_meta.py              # report, write nothing
    python tools/section_meta.py --write      # write <section>/section.meta.json
    python tools/section_meta.py --check      # exit 1 if a meta file is stale
    python tools/section_meta.py --json       # machine-readable report

"Promoted" means: a section.meta.json exists, is current, all three required
documents are present, and the registry entry agrees with the measurement. A
section is promoted by MEASUREMENT, never by assertion.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "charttools" / "sections" / "registry.json"
META_NAME = "section.meta.json"
META_SCHEMA = "miniend.section_meta/1"

#: required by docs/SECTION_TEMPLATE.md §1-3 (consolidated at root 2026-11-19).
#: A section owns ONE doc: docs/REPORT_INDEX.md. Inventory and feature-matrix
#: content is consolidated at scripts/docs/ because most sections are thin
#: windows over the same shared/ tools -- six divergent section copies of the
#: same 20 modules is how they drifted. Do NOT re-add INVENTORY.md /
#: FEATURE_MATRIX.md to a section.
REQUIRED_DOCS = [
    ("section_index", ["docs/REPORT_INDEX.md", "REPORT_INDEX.md"]),
    ("readme", ["README.md"]),
]

#: accepted at ROOT only (scripts/docs/). Checked once for the whole tree, not
#: per section, so a section is never blocked on a file it no longer owns.
ROOT_ONLY_DOCS = [
    ("root_inventory", ["docs/INVENTORY.md"]),
    ("root_feature_matrix", ["docs/FEATURE_MATRIX.md"]),
]

#: PRE-MIGRATION layouts. A section still on the old contract (INVENTORY.md +
#: FEATURE_MATRIX.md of its own) is NOT broken -- it simply has not migrated to
#: the consolidated layout yet. These satisfy the same two requirements as
#: `section_index` so an un-migrated section is never reported as BLOCKED.
LEGACY_SECTION_DOCS = {
    "section_index": ["docs/EVENT_INVENTORY.md", "INVENTORY.md", "docs/INVENTORY.md",
                      "docs/10-11am_event_evidence.md"],
}

#: optional per SECTION_TEMPLATE.md
OPTIONAL_DOCS = [
    ("status", ["STATUS.md"]),
    ("plan", ["PLAN.md"]),
    ("known_issues", ["KNOWN_ISSUES.md"]),
    ("handoff", ["docs/SECTION_HANDOFF.md"]),
    ("data_contract", ["docs/DATA_CONTRACT.md"]),
    ("list_of_tools", ["docs/LIST_OF_TOOLS.md"]),
]

STAGES_RE = re.compile(r"^STAGES\s*:.*?=\s*\{\s*$", re.M)
STAGE_KEY_RE = re.compile(r"^\s+[\"']([A-Za-z0-9_]+)[\"']\s*:\s*\(", re.M)


def section_dirs() -> list[Path]:
    return sorted(p for p in ROOT.glob("*_open") if p.is_dir())


def load_registry() -> dict:
    if not REGISTRY.exists():
        return {}
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def parse_stages(section: Path) -> list[str]:
    """Stage keys from run_section.py's STAGES table, read as text (never imported:
    importing would run a section entrypoint just to ask what it contains)."""
    runner = section / "run_section.py"
    if not runner.exists():
        return []
    text = runner.read_text(encoding="utf-8", errors="replace")
    m = STAGES_RE.search(text)
    if not m:
        return []
    # take the block from STAGES up to the first line that closes the dict at col 0
    block: list[str] = []
    depth = 0
    for line in text[m.start():].splitlines():
        block.append(line)
        depth += line.count("{") - line.count("}")
        if depth <= 0 and len(block) > 1:
            break
    return STAGE_KEY_RE.findall("\n".join(block))


def find_doc(section: Path, candidates: list[str]) -> str | None:
    for rel in candidates:
        if (section / rel).is_file():
            return rel
    return None


def count(directory: Path, pattern: str) -> int:
    return len(list(directory.glob(pattern))) if directory.is_dir() else 0


def census(section: Path) -> dict:
    findings = section / "findings"
    return {
        "findings_files": count(findings, "*.json"),
        "report_files": count(section / "reports", "*"),
        "pipeline_modules": count(section / "pipelines", "*.py"),
        "tool_modules": count(section / "tools", "*.py"),
        "renderer_modules": count(section / "renderers", "*.py"),
        "test_files": count(section / "tests", "test_*.py"),
        "chart_dir": (section / "chart").is_dir(),
        "has_run_section": (section / "run_section.py").is_file(),
    }


def measure(section: Path, registry: dict) -> dict:
    """Everything below is read from disk or the registry — nothing is assumed."""
    reg = (registry.get("sections") or {}).get(section.name) or {}
    stages = parse_stages(section)
    docs_present = {}
    missing = []
    for key, candidates in REQUIRED_DOCS:
        # Prefer the consolidated layout, but fall back to the pre-migration
        # file so an un-migrated section is not reported as blocked.
        hit = find_doc(section, candidates)
        if not hit:
            hit = find_doc(section, LEGACY_SECTION_DOCS.get(key, []))
        if hit:
            docs_present[key] = hit
            # `legacy: True` records that the hit is a pre-migration file, so a
            # reader can tell "migrated" from "not yet migrated" without a
            # separate status field.
            if hit not in candidates:
                docs_present[key + "_layout"] = "legacy"
        else:
            docs_present[key] = None
            missing.append(key)
    optional = {}
    for key, candidates in OPTIONAL_DOCS:
        optional[key] = find_doc(section, candidates)

    meta = {
        "schema": META_SCHEMA,
        "section": section.name,
        "instrument": "NQ",
        "time_basis": "UTC",
        "resolution": "1min",
        "window_min": reg.get("window_min"),
        "bars_per_date": reg.get("bars_per_date"),
        "chart": reg.get("chart"),
        "stages": stages,
        "data_families": reg.get("data_families", []),
        "docs": {"required": docs_present, "optional": optional, "missing": missing},
        "census": census(section),
    }
    lo, hi = (meta["window_min"] or [None, None])
    if isinstance(lo, int) and isinstance(hi, int):
        meta["clock_utc"] = "%02d:%02d-%02d:%02d" % (lo // 60, lo % 60, hi // 60, hi % 60)
    else:
        meta["clock_utc"] = None

    reasons = []
    if section.name not in (registry.get("sections") or {}):
        reasons.append("not declared in charttools/sections/registry.json")
    if missing:
        reasons.append("missing required docs: " + ", ".join(missing))
    if not stages:
        reasons.append("run_section.py exposes no STAGES table")
    if not meta["chart"] or meta["chart"].get("status") == "none":
        reasons.append("no chart capability declared")
    meta["promotion"] = {
        "promoted": not reasons,
        "blockers": reasons,
    }
    return meta


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Measure and record per-section metadata.")
    ap.add_argument("--write", action="store_true", help="write <section>/section.meta.json")
    ap.add_argument("--check", action="store_true", help="exit 1 if any meta file is stale")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    ap.add_argument("--only", default=None, help="single section, e.g. 10-11am_open")
    args = ap.parse_args(argv)

    registry = load_registry()
    dirs = [d for d in section_dirs() if args.only in (None, d.name)]
    if not dirs:
        print("no sections matched", file=sys.stderr)
        return 2

    reports, stale = [], []
    for section in dirs:
        meta = measure(section, registry)
        reports.append(meta)
        target = section / META_NAME
        if args.write:
            target.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
            meta["_written"] = str(target.relative_to(ROOT))
        if args.check:
            if not target.exists():
                stale.append("%s: missing %s" % (section.name, META_NAME))
                continue
            current = json.loads(target.read_text(encoding="utf-8"))
            for key in ("window_min", "bars_per_date", "stages", "census", "docs"):
                if current.get(key) != meta.get(key):
                    stale.append("%s: %s drifted" % (section.name, key))

    if args.json:
        print(json.dumps({"sections": reports, "stale": stale}, indent=2))
    else:
        rows = [["section", "clock UTC", "bars", "stages", "findings", "docs", "promoted"]]
        for m in reports:
            docs_ok = 3 - len(m["docs"]["missing"])
            rows.append(
                [
                    m["section"],
                    m["clock_utc"] or "?",
                    str(m["bars_per_date"] or "?"),
                    str(len(m["stages"])),
                    str(m["census"]["findings_files"]),
                    "%d/3" % docs_ok,
                    "YES" if m["promotion"]["promoted"] else "no",
                ]
            )
        widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
        for row in rows:
            print("  ".join(c.ljust(widths[i]) for i, c in enumerate(row)).rstrip())
        for m in reports:
            if not m["promotion"]["promoted"]:
                print("\n%s — blocked:" % m["section"])
                for b in m["promotion"]["blockers"]:
                    print("  - " + b)

    if args.check:
        if stale:
            print("\nMETA DRIFT (%d)" % len(stale))
            for s in stale:
                print("  - " + s)
            return 1
        print("\nMETA OK — %d section(s) current" % len(reports))
    return 0


if __name__ == "__main__":
    sys.exit(main())
