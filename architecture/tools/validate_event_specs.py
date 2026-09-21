"""Validate bounded recurring-market-event specifications."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import time
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def format_path(parts: Any) -> str:
    path = "$"
    for part in parts:
        path += f"[{part}]" if isinstance(part, int) else f".{part}"
    return path


def semantic_errors(spec: dict[str, Any]) -> list[str]:
    window = spec.get("window", {})
    start = window.get("start")
    end = window.get("end")
    if not isinstance(start, str) or not isinstance(end, str):
        return []

    try:
        start_time = time.fromisoformat(start)
        end_time = time.fromisoformat(end)
    except ValueError:
        return ["$.window.start and $.window.end must be valid HH:MM:SS times"]

    if end_time <= start_time:
        return ["$.window.end must be later than $.window.start"]
    return []


def validate_spec(spec_path: Path, validator: Draft202012Validator) -> list[str]:
    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read specification: {exc}"]

    errors = sorted(
        validator.iter_errors(spec),
        key=lambda error: tuple(str(part) for part in error.absolute_path),
    )
    messages = [f"{format_path(error.absolute_path)}: {error.message}" for error in errors]
    if not errors:
        messages.extend(semantic_errors(spec))
    return messages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "spec_dir",
        help="directory containing schema.json and event JSON files",
    )
    args = parser.parse_args(argv)

    directory = Path(args.spec_dir).expanduser()
    if not directory.is_absolute():
        directory = PROJECT_ROOT / directory
    directory = directory.resolve()
    schema_path = directory / "schema.json"
    if not schema_path.is_file():
        parser.error(f"schema file not found: {schema_path}")

    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid schema: {exc}", file=sys.stderr)
        return 2

    spec_paths = sorted(directory.glob("*.json"))
    spec_paths = [path for path in spec_paths if path != schema_path]
    if not spec_paths:
        print("No event specifications found.", file=sys.stderr)
        return 2

    failed = False
    for spec_path in spec_paths:
        messages = validate_spec(spec_path, validator)
        if messages:
            failed = True
            print(f"Invalid: {spec_path.name}", file=sys.stderr)
            for message in messages:
                print(f"  - {message}", file=sys.stderr)
            continue
        print(f"Valid: {spec_path.name}")

    if failed:
        return 1

    print(f"Validated {len(spec_paths)} event specification(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
