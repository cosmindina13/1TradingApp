"""Merge sections/*.json over registry.json (non-null values win); --dry-run and --check modes."""
import argparse
import json
import sys
from pathlib import Path

SECTIONS_DIR = Path(__file__).resolve().parents[1] / "sections"


def deep_merge(base: dict, overlay: dict) -> dict:
    """Return a new dict: base values, with non-null overlay values on top (recursive for dicts)."""
    result = dict(base)
    for key, value in overlay.items():
        if value is None:
            continue
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="print what would change; do not write")
    parser.add_argument("--check", action="store_true", help="exit 1 if anything would change; write nothing")
    args = parser.parse_args()

    registry_path = SECTIONS_DIR / "registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    sections = registry.get("sections", {})

    changed = []
    for cfg_path in sorted(SECTIONS_DIR.glob("*.json")):
        if cfg_path.name == "registry.json":
            continue
        name = cfg_path.stem
        config = json.loads(cfg_path.read_text(encoding="utf-8"))
        config.pop("section", None)
        if name not in sections:
            sections[name] = {}
        merged = deep_merge(sections[name], config)
        if merged != sections[name]:
            changed.append(name)
            sections[name] = merged

    if args.dry_run:
        for name in changed:
            print(f"would update {name}")
        print(f"would update {len(changed)} section(s)")
        return 0

    if args.check:
        if changed:
            print(f"{len(changed)} section(s) would change")
            return 1
        print("no sections would change")
        return 0

    registry["sections"] = sections
    registry_path.write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(changed)} section(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
