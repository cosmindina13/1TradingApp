#!/usr/bin/env python3
"""Verify that every local path in opencode.json's "instructions" list exists.

The script lives at <repo>/TradingTools/miniend/scripts/tools/check_instructions.py,
so the repo root is parents[4] from __file__ (parents[0]=tools, [1]=scripts,
[2]=miniend, [3]=TradingTools, [4]=repo). The brief suggested parents[3], but
that resolves to TradingTools, which does not contain opencode.json.

Exit codes:
  0 - all local instruction paths exist
  1 - drift detected (missing files or unreadable config)
"""

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Check that local instruction paths in opencode.json exist."
    )
    parser.add_argument(
        "--config",
        default=str(REPO_ROOT / "opencode.json"),
        help="Path to the opencode config JSON (default: <repo_root>/opencode.json)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print a JSON summary instead of per-line output.",
    )
    return parser.parse_args(argv)


def load_instructions(config_path):
    """Return the 'instructions' list from the config file.

    Raises on missing file, unreadable JSON, or malformed structure.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"config file not found: {config_path}")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in config: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("config root is not a JSON object")
    instructions = data.get("instructions")
    if not isinstance(instructions, list):
        raise ValueError("'instructions' is not a list")
    return instructions


def check(instructions, repo_root):
    """Yield (entry, exists) for each non-URL entry in the instructions list."""
    for entry in instructions:
        if not isinstance(entry, str):
            continue
        if entry.startswith("http://") or entry.startswith("https://"):
            continue  # URLs are not local files
        resolved = repo_root / entry
        yield entry, resolved.is_file()


def main(argv=None):
    args = parse_args(argv)
    try:
        instructions = load_instructions(args.config)
    except (OSError, ValueError) as exc:
        if args.json:
            print(json.dumps({"ok": False, "checked": 0, "missing": [], "error": str(exc)},
                             indent=2))
        else:
            print(f"INSTRUCTIONS DRIFT (config unreadable: {exc})")
        return 1

    results = list(check(instructions, REPO_ROOT))
    missing = [entry for entry, exists in results if not exists]
    checked = len(results)
    ok = not missing

    if args.json:
        print(json.dumps({"ok": ok, "checked": checked, "missing": missing}, indent=2))
    else:
        for entry, exists in results:
            print(f"{'PASS' if exists else 'MISSING'} {entry}")
        if ok:
            print(f"INSTRUCTIONS OK ({checked} paths)")
        else:
            print(f"INSTRUCTIONS DRIFT ({len(missing)} of {checked} missing)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
