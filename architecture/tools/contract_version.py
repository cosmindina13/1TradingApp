"""Version detection and in-memory migration for evidence artifacts.

Artifacts in this repo were written under four different version spellings
(``schema``, ``schema_version``, ``contract``, ``version``) and three value shapes
(``1``, ``"1"``, ``"1.0"``, plus namespaced ids like ``"miniend.event_data/1"``).
This module reads every one of them and normalises to a single contract version.

Migration is strictly in memory: ``load_artifact`` never writes the source file, so
old artifacts stay byte-identical and auditable while new code reads one version.

    python architecture/tools/contract_version.py <artifact.json> [...]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Callable

#: Version every artifact is read as once migrations are applied.
CONTRACT_VERSION = "1.0"

#: Keys that have carried a version in the wild, probed in this order.
LEGACY_VERSION_KEYS = ("schema", "schema_version", "contract", "version")

#: (from_version, to_version) -> payload transform. Empty at contract v1; any
#: non-current artifact therefore fails loudly instead of being read wrong.
MIGRATIONS: dict[tuple[str, str], Callable[[dict], dict]] = {}


def _canonical(value: object) -> str:
    """Reduce an observed version spelling to a dotted ``major.minor`` string.

    >>> _canonical(1), _canonical("1"), _canonical("1.0")
    ('1.0', '1.0', '1.0')
    >>> _canonical("miniend.event_data/1")
    '1.0'
    """
    if isinstance(value, bool):  # bool is an int subclass; never a version
        raise ValueError(f"unsupported version value {value!r}")
    if isinstance(value, int):
        major, minor = value, 0
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            raise ValueError("empty version")
        if "/" in text:  # namespaced id: "miniend.result/1.0" -> "1.0"
            text = text.rpartition("/")[2].strip()
        parts = text.split(".")
        if not 1 <= len(parts) <= 2 or not all(p.isdigit() for p in parts):
            raise ValueError(f"unsupported version value {value!r}")
        major = int(parts[0])
        minor = int(parts[1]) if len(parts) == 2 else 0
    else:
        raise ValueError(f"unsupported version value {value!r}")
    return f"{major}.{minor}"


def read_version(payload: dict) -> str | None:
    """Return the payload's contract version, normalised, or ``None`` if unversioned.

    Probes :data:`LEGACY_VERSION_KEYS` in order; the first key present and non-null
    wins. Any spelling that cannot be interpreted raises ``ValueError`` rather than
    guessing.
    """
    if not isinstance(payload, dict):
        raise ValueError(f"payload must be a JSON object, got {type(payload).__name__}")
    for key in LEGACY_VERSION_KEYS:
        if key in payload and payload[key] is not None:
            return _canonical(payload[key])
    return None


def file_md5(path: Path) -> str:
    """MD5 of a file's bytes; used to prove ``load_artifact`` did not rewrite it."""
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def load_artifact(path: Path) -> dict:
    """Parse ``path`` and migrate it to :data:`CONTRACT_VERSION` in memory.

    The source file is read once and never written. An artifact whose version has
    no registered migration raises ``ValueError`` naming the offending version.
    """
    path = Path(path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path}: artifact must be a JSON object")

    version = read_version(payload)
    if version is None:  # unversioned payload: nothing to migrate, hand it back as-is
        return payload

    seen: set[str] = set()
    while version != CONTRACT_VERSION:
        if version in seen:
            raise ValueError(f"{path.name}: migration loop revisiting version {version!r}")
        seen.add(version)
        migrate = MIGRATIONS.get((version, CONTRACT_VERSION))
        if migrate is None:
            raise ValueError(
                f"{path.name}: cannot migrate version {version!r} "
                f"to {CONTRACT_VERSION!r} (no migration registered)"
            )
        payload = migrate(payload)
        version = read_version(payload) or CONTRACT_VERSION
    return payload


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", type=Path, help="artifact JSON files")
    args = ap.parse_args()
    failed = 0
    for path in args.paths:
        try:
            payload = load_artifact(path)
        except (ValueError, json.JSONDecodeError, OSError) as exc:
            failed += 1
            print(f"FAIL {path.name}: {exc}")
            continue
        print(f"{read_version(payload) or '(unversioned)':>12}  {path.name}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
