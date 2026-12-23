"""Section adapter: the ONLY place this section talks to global_processed.duckdb.

Restructure 2.0, Phase 1 — copied in shape from the binding template in
``Restructure 2.0/plans/PHASE1_IMPLEMENTATION_PLAN.md`` §3. Changed only
``SECTION_ID``, ``TOOLS`` and the legacy path shape; nothing else in the template
was re-designed.

Section 12-1pm (``12-1pm_open/``) imports exactly three shared modules —
``population``, ``returns``, ``smc_events`` — and today writes two evidence
bundles, which are the two grains this adapter persists:

    reports/event_1200_events.json       -> tool ``events``
    reports/event_1200_major_moves.json  -> tool ``major_moves``

Reads come from ``core.store`` (read-only handle). Writes go to
``section_findings`` only.

Non-destructive by construction:

  - never imports another section's code
  - never writes to ``replaydata.duckdb``
  - never deletes a JSON file (the old path is left in place until PARITY passes)
  - every write is idempotent: same inputs -> same rows, re-run is a no-op

Adapter rules (plan §3 — these are what make the migration non-destructive):

| rule | why |
|---|---|
| Never import another section's module | keeps sections independent; no cross-section coupling to break |
| Never write to ``replaydata.duckdb`` | raw stays ETL-owned |
| Never delete a JSON file | rollback must be a config change, not a restore |
| Every write idempotent, keyed on the natural grain | re-running a section must be a no-op |
| Keep the legacy JSON path in the adapter, unused | the rollback switch lives in one place |
| Section reads global; section writes only ``section_findings`` | the boundary, in code |

Rollback = one line: ``USE_DB = False`` below. Nothing else changes.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

#: The single-line rollback switch. ``False`` -> JSON path only, no DB writes,
#: the section still runs exactly as it did before this migration.
USE_DB = True

SECTION_ID = "12-1pm_open"

#: The shared modules this section imports. This is the adapter's real surface
#: (plan §0): the tools that produce the numbers, not the section's own name.
TOOLS = ["population", "returns", "smc_events"]

#: Global table each tool's rows live in (schema: plan §1 / ``core.store.TABLES``).
#: ``population`` -> ``sessions`` and ``smc_events`` -> ``structure`` are the
#: documented homes of those tools' output. No Phase-1 runner populates them yet,
#: so :func:`read_inputs` returns ``[]`` for them rather than guessing.
TOOL_TABLES: dict[str, str] = {
    "population": "sessions",
    "returns": "returns",
    "smc_events": "structure",
}

#: The grains this section actually writes. Kept explicit so a typo cannot
#: silently invent a third tool name in ``section_findings``.
FINDING_TOOLS: tuple[str, ...] = ("events", "major_moves")

#: Legacy evidence file stems (no date, no extension). See
#: :func:`json_fallback_path` for why these are bundles, not per-date files.
LEGACY_STEMS: dict[str, str] = {
    "events": "event_1200_events",
    "major_moves": "event_1200_major_moves",
}

# `core/` lives at ``<repo>/TradingTools/miniend/scripts/core``.
#   store_adapter.py -> parents[0] = pipelines
#                       parents[1] = 12-1pm_open
#                       parents[2] = scripts          <- where `core` is importable from
# Guarded so BOTH supported invocations work:
#   python TradingTools/miniend/scripts/12-1pm_open/run_section.py   (cwd = repo root)
#   python pipelines/run_events.py                                   (cwd = pipelines/)
try:  # pragma: no cover - path bootstrap, not logic
    import core.store  # noqa: F401  (already reachable: leave sys.path alone)
except ImportError:  # pragma: no cover - only when this module is imported cold
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))


# ---------------------------------------------------------------- read side
def read_inputs(session_date: str, tool: str) -> list[dict]:
    """Read what this section needs from the global layer. Never touches disk JSON.

    Returns ``[]`` when the tool's global table is absent or still empty — that is
    the measured state today (Phase 1 step 1 populates ``section_findings`` only),
    and an empty read must never be confused with an error.
    """
    from core.store import readonly

    table = TOOL_TABLES.get(tool)
    if table is None:
        raise KeyError(
            f"no global table registered for tool {tool!r}; known={sorted(TOOL_TABLES)}"
        )
    with readonly() as con:
        cols = [r[0] for r in con.execute(f"PRAGMA table_info('{table}')").fetchall()]
        if not cols:
            return []
        sql = f"SELECT * FROM {table}"
        params: list = []
        if "session_date" in cols:
            sql += " WHERE session_date = ?"
            params.append(session_date)
        cur = con.execute(sql, params)
        names = [d[0] for d in cur.description]
        return [dict(zip(names, row)) for row in cur.fetchall()]


# --------------------------------------------------------------- write side
def persist(section_date: str, tool: str, payload: dict) -> str:
    """
    Write THIS section's reading of a tool's output. Idempotent.

    Returns the row hash so the caller can assert byte-identical re-runs.

    ``payload`` must be the SAME sub-document the pipeline writes into its JSON
    bundle for that date, because ``core.parity`` compares the two. Nothing is
    re-shaped here — redirecting the write never re-computes the reading.
    """
    from core.store import write_finding

    # These payloads carry no "config" key (the section's parameters live inside
    # each measured record), so the canonical empty object is the honest hash
    # until a section publishes its config. Stable across re-runs, which is what
    # row_hash() needs.
    cfg_hash = hashlib.sha256(
        json.dumps(payload.get("config", {}), sort_keys=True, default=str).encode()
    ).hexdigest()[:16]
    return write_finding(
        section_id=SECTION_ID,
        tool=tool,
        session_date=section_date,
        payload=payload,
        config_hash=cfg_hash,
        source_tool=tool,
        tool_version=str(payload.get("tool_version", "unknown")),
        derived_at_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


# ------------------------------------------------------- legacy compatibility
def json_fallback_path(session_date: str, tool: str) -> Path:
    """
    The OLD path, kept ONLY so a rollback is a one-line change.
    Never written to by this adapter.

    MEASURED (2026-11-16): this section's legacy evidence is a BUNDLE, not one
    file per date. ``reports/event_1200_<tool>.json`` is a single JSON keyed by
    session date (plus a ``population`` key), so ``session_date`` is accepted for
    signature compatibility and deliberately NOT used in the filename. A dated run
    writes a second, one-date bundle ``..._<date>.json``; parity resolves the
    date-keyed bundle with rule 4 (``reports/*<tool>*.json`` + date-key
    extraction). Do not pretend this is a per-date file.
    """
    stem = LEGACY_STEMS.get(tool, f"event_1200_{tool}")
    return Path(__file__).resolve().parents[1] / "reports" / f"{stem}.json"
