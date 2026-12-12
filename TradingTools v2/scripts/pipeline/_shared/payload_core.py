"""Shared payload envelope for every section's chart emitter.

Four emitters had byte-identical copies of these constants and this dumps call.
Extracted so a payload's envelope is defined once.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

#: The replay database. Opened READ-ONLY by every emitter.
DB = str(_paths.REPLAY_DB)

#: Payload size budget, in KB.
PAYLOAD_WARN_KB = 250.0
PAYLOAD_FAIL_KB = 400.0


def dumps_payload(payload: dict) -> str:
    """Compact, quota-safe serialisation. allow_nan=False so a bad float fails loudly."""
    return json.dumps(payload, separators=(",", ":"), allow_nan=False)
