"""Write an evidence artifact once, atomically, and only if it validates.

This is the single choke point every section adopts. Two properties matter more
than anything else here:

1. **Byte compatibility with the historical producer.**
   ``TradingTools/miniend/scripts/1-230pm_open/pipelines/build_event_data.py``
   writes ``json.dumps(_clean(payload), indent=2, allow_nan=False) + "\\n"`` as
   UTF-8 text. :func:`clean` and :func:`write_artifact` reproduce that exactly
   (same key order preservation, same NaN policy, same trailing newline, same
   platform newline translation), so adopting this writer does not rewrite a
   single byte of the artifacts already on disk. Formatting changes here are a
   data migration, not a refactor.

2. **No invalid artifact ever lands.** The payload is serialised to a sibling
   ``<name>.tmp`` file, validated *there*, and only then moved into place with
   :func:`os.replace`. A failing validation leaves the previous artifact (or the
   absence of one) untouched, so a reader never observes a half-written or
   schema-invalid file.

Usage::

    from tools.contract_writer import write_artifact

    write_artifact(
        out_path,
        payload,
        provenance={
            "source_tool": "1-230pm_open/pipelines/build_event_data.py",
            "tool_version": "1-230pm-evidence/1",
            "config_hash": config_hash(),
            "derived_at_utc": stamp,
        },
        schema_id="miniend.event_data/1",
    )
"""
from __future__ import annotations

import json
import math
import os
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

def _load_validator():
    """Resolve ``validate_file`` whether imported as a package or by file path.

    pytest puts ``architecture/`` on sys.path (pyproject ``pythonpath``), so
    ``from tools.validate_artifact import ...`` works there. A section script
    lives outside ``architecture/`` and must not be forced into a sys.path hack,
    so fall back to loading the sibling module by path.
    """
    try:
        from tools.validate_artifact import validate_file  # type: ignore[import-not-found]
        return validate_file
    except ImportError:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "contract_validate_artifact", Path(__file__).with_name("validate_artifact.py")
        )
        if spec is None or spec.loader is None:
            raise
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.validate_file


validate_file = _load_validator()

#: Keys a caller-supplied provenance block must carry. Kept in the writer rather
#: than in a schema because it is an API precondition, checkable before any file
#: is touched — the schema can only report it after the fact.
REQUIRED_PROVENANCE: tuple[str, ...] = (
    "source_tool",
    "tool_version",
    "config_hash",
    "derived_at_utc",
)

#: Canonical UTC stamp format: no microseconds, no "+00:00", literal Z.
TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


class ArtifactInvalid(ValueError):
    """Raised when the serialised artifact fails schema validation.

    ``errors`` holds the validator's messages verbatim so a caller can print
    them without re-parsing the exception text.
    """

    def __init__(self, errors: list[str]) -> None:
        self.errors: list[str] = list(errors)
        joined = "; ".join(self.errors) if self.errors else "no details"
        super().__init__(f"artifact invalid ({len(self.errors)} error(s)): {joined}")


def clean(obj: Any) -> Any:
    """JSON-safe copy of ``obj``.

    Mirrors ``build_event_data._clean`` exactly: datetimes become UTC ISO-8601
    strings (microseconds dropped, ``+00:00`` normalised to ``Z``), dates become
    ``YYYY-MM-DD``, NaN/Inf floats become ``None``, int/str/bool/None pass
    through untouched, and anything else is stringified. Dict keys are coerced
    with ``str`` and iteration order is preserved.
    """
    if isinstance(obj, dict):
        return {str(key): clean(value) for key, value in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(value) for value in obj]
    if isinstance(obj, datetime):
        stamp = obj.replace(microsecond=0)
        if stamp.tzinfo is None:
            return stamp.isoformat() + "Z"
        return (
            stamp.astimezone(timezone.utc)
            .replace(microsecond=0)
            .isoformat()
            .replace("+00:00", "Z")
        )
    if isinstance(obj, date):
        return obj.isoformat()
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, (int, str, bool)) or obj is None:
        return obj
    return str(obj)


def utc_stamp(moment: datetime | None = None) -> str:
    """Return ``YYYY-MM-DDTHH:MM:SSZ`` for ``moment`` (default: now, UTC)."""
    if moment is None:
        moment = datetime.now(timezone.utc)
    elif moment.tzinfo is not None:
        moment = moment.astimezone(timezone.utc)
    return moment.strftime(TIMESTAMP_FORMAT)


def dumps(payload: dict) -> str:
    """Serialise exactly as the historical producer does, plus the final newline.

    ``ensure_ascii=True`` is deliberate and load-bearing: the producer calls
    ``json.dumps(...)`` with the default, so existing evidence files store
    non-ASCII characters escaped (``"Q1 \\u2014 does the afternoon..."``).
    Emitting raw UTF-8 here instead would change the bytes of every artifact
    already on disk — a rewrite, not a refactor.
    """
    return json.dumps(clean(payload), indent=2, allow_nan=False, ensure_ascii=True) + "\n"


def write_artifact(
    path: str | Path,
    payload: dict,
    *,
    provenance: dict | None = None,
    schema_id: str | None = None,
    validate: bool = True,
) -> Path:
    """Validate ``payload`` in a temp file, then atomically publish it to ``path``.

    ``provenance=None`` leaves ``payload["provenance"]`` alone — the owning
    section computes its own ``config_hash``. ``schema_id=None`` leaves an
    existing identifier alone; it never silently overwrites one that differs.

    Raises:
        ValueError: bad payload type, a conflicting ``schema`` identifier, or an
            incomplete ``provenance`` block. Nothing is written.
        ArtifactInvalid: the serialised artifact failed validation. The temp
            file is removed and ``path`` is untouched.
    """
    if not isinstance(payload, dict):
        raise ValueError(f"payload must be a dict, got {type(payload).__name__}")

    if schema_id is not None:
        existing = payload.get("schema")
        if existing not in (None, "") and existing != schema_id:
            raise ValueError(
                f"payload schema {existing!r} conflicts with schema_id {schema_id!r}; "
                "refusing to overwrite an artifact identifier"
            )
        payload["schema"] = schema_id

    if provenance is not None:
        present = set(provenance) if isinstance(provenance, dict) else set()
        missing = [key for key in REQUIRED_PROVENANCE if key not in present]
        if missing:
            raise ValueError(
                "provenance is missing required key(s): "
                + ", ".join(missing)
                + f" (required: {', '.join(REQUIRED_PROVENANCE)})"
            )
        payload["provenance"] = provenance

    if "generated_at_utc" not in payload:
        payload["generated_at_utc"] = utc_stamp()

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    text = dumps(payload)

    # Sibling temp file so os.replace stays on the same volume and is atomic.
    tmp = target.with_name(target.name + ".tmp")
    try:
        tmp.write_text(text, encoding="utf-8")
        if validate:
            errors = list(validate_file(tmp))
            if errors:
                raise ArtifactInvalid(errors)
        os.replace(tmp, target)
    finally:
        # Covers the invalid case (delete the temp artifact) and any unexpected
        # failure mid-write. After a successful replace the temp no longer exists.
        if tmp.exists():
            tmp.unlink()

    return target
