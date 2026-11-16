"""Generate architecture/contracts/SCHEMA.md from the JSON Schemas.

The schema is the contract, so the human-readable reference must be a projection of it — never a
second hand-written description that can drift. `--check` fails when the committed file is stale,
which is what makes this run in CI.

    python architecture/tools/schema_docs.py            # write SCHEMA.md
    python architecture/tools/schema_docs.py --check    # exit 1 if SCHEMA.md is stale
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCHEMAS = Path(__file__).resolve().parents[1] / "contracts" / "schemas"
TARGET = Path(__file__).resolve().parents[1] / "contracts" / "SCHEMA.md"


def _type_of(spec: dict[str, Any]) -> str:
    if "const" in spec:
        return f"`{json.dumps(spec['const'])}`"
    if "enum" in spec:
        return "enum: " + ", ".join(f"`{json.dumps(v)}`" for v in spec["enum"])
    t = spec.get("type")
    if isinstance(t, list):
        return " | ".join(t)
    if isinstance(t, str):
        return t
    for key in ("patternProperties", "properties", "items"):
        if key in spec:
            return {"patternProperties": "object (keyed map)", "properties": "object", "items": "array"}[key]
    return "any"


def _rows(props: dict[str, Any], required: list[str]) -> list[str]:
    out = []
    for name, spec in props.items():
        if not isinstance(spec, dict):
            continue
        req = "**yes**" if name in required else "no"
        desc = str(spec.get("description", "")).replace("|", "\\|")
        out.append(f"| `{name}` | {_type_of(spec)} | {req} | {desc} |")
    return out


def render() -> str:
    schemas = sorted(SCHEMAS.glob("*.schema.json"))
    lines = [
        "# Artifact schemas",
        "",
        "> **Generated** by `architecture/tools/schema_docs.py` from `architecture/contracts/schemas/`.",
        "> Do not edit by hand. `--check` fails when this file is stale.",
        "",
    ]
    for path in schemas:
        spec = json.loads(path.read_text(encoding="utf-8"))
        required = list(spec.get("required", []))
        lines += [
            f"## `{spec.get('$id', path.name)}`",
            "",
            f"**File:** `architecture/contracts/schemas/{path.name}`  ",
            f"**Title:** {spec.get('title', '(none)')}",
            "",
            str(spec.get("description", "")),
            "",
        ]
        props = spec.get("properties") or {}
        if props:
            lines += ["| Field | Type | Required | Meaning |", "|---|---|---|---|"] + _rows(props, required)
            lines.append("")
        pattern = spec.get("patternProperties") or {}
        for regex, subspec in pattern.items():
            subs = subspec.get("properties") or {}
            sub_req = list(subspec.get("required", []))
            lines += [f"### Keys matching `{regex}`", ""]
            if subs:
                lines += ["| Field | Type | Required | Meaning |", "|---|---|---|---|"] + _rows(subs, sub_req)
                lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="fail if SCHEMA.md is stale")
    args = ap.parse_args()
    rendered = render()
    if args.check:
        current = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
        if current != rendered:
            print("STALE: architecture/contracts/SCHEMA.md does not match the schemas")
            print("  fix: python architecture/tools/schema_docs.py")
            return 1
        print(f"OK: {TARGET.name} matches {len(list(SCHEMAS.glob('*.schema.json')))} schemas")
        return 0
    TARGET.write_text(rendered, encoding="utf-8")
    print(f"wrote {TARGET} ({len(rendered)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
