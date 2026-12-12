"""The ONE canonical serialization for S7 stage snapshots.

Pinned: `json.dumps(obj, sort_keys=True)` with default separators / ensure_ascii,
encoded utf-8, NO indent and NO trailing newline. The snapshot SHAs recorded in
`golden_<date>.json` were measured on exactly these bytes -- do not "pretty" this.
"""
import hashlib
import json


def canonical(obj):
    """Canonical snapshot bytes for `obj` (sorted keys, utf-8, no trailing newline)."""
    return json.dumps(obj, sort_keys=True).encode("utf-8")


def sha256_hex(obj):
    """sha256 hex digest of the canonical bytes."""
    return hashlib.sha256(canonical(obj)).hexdigest()
