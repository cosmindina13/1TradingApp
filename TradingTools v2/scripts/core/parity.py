"""core.parity — read-only proof that the DB reproduces the on-disk evidence JSON.

Restructure 2.0, Phase 1 (see ``Restructure 2.0/plans/PHASE1_IMPLEMENTATION_PLAN.md`` §1).

The five layer rules, in short form:

1. **One writer.** Only ``core.store`` opens ``global_processed.duckdb`` for writing;
   everyone else (including this module on ``--all``) gets a read-only handle.
2. **No table named after a section.** The grain is the tool and the date, never the
   section. ``section_id`` is a column, not a table.
3. **Every row carries provenance:** ``source_tool``, ``tool_version``, ``config_hash``,
   ``derived_at_utc``.
4. **The DB is disposable.** It is rebuilt from ``replaydata.duckdb`` by re-running the
   runners; it is never the only copy of anything.
5. **No dual-write.** One writer, one direction — never the same fact in JSON *and* the DB.

**parity is the gate that must pass BEFORE any JSON is deleted.** A section may only drop
its legacy JSON once ``python -m core.parity --all`` reports ``PARITY OK n/n``.

Modes
-----
``--all`` (default)
    For every ``section_findings`` row, resolve the section's legacy JSON on disk, strip
    ``generated_at_utc`` at every level, canonicalise with ``json.dumps(..., sort_keys=True)``
    and compare against the stored ``payload`` column. Resolution order, first hit wins:

    1. ``<section>_open/findings/<...>.json``      (file whose stem names the tool)
    2. ``<section>_open/reports/*<date>*.json``    (date in the filename)
    3. ``<section>_open/event_data/normalized/<tool>/<date>.json``
    4. ``<section>_open/reports/*<tool>*.json``    (a tool-named, date-KEYED bundle)

    Rule 4 exists because a section's legacy evidence can be ONE bundle rather
    than one file per date: ``12-1pm_open/reports/event_1200_events.json`` is a
    single JSON keyed by session date plus a ``population`` key (measured
    2026-11-16), so rule 2 finds no date in its filename. Rule 4 picks the
    candidate that actually contains the row's date and lets
    :func:`_extract_for_date` pull the sub-document; the compared payload is
    then the same per-date record the section stored.

    A row with no resolvable JSON is ``UNVERIFIABLE``: counted separately, never fatal.
    On-disk evidence JSON with no DB row is listed under ``PENDING``: also never fatal —
    it is the expected state until a section is migrated.

``--check-idempotent``
    Re-``write_row`` every existing row in every table and assert ``row_counts()`` is
    unchanged. This is the only mode that opens the DB read-write (via
    :func:`core.store.write_row`, so the one-writer rule still holds).

Never opens ``replaydata.duckdb``. Times are UTC-only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Sequence

from core.store import DB_PATH, TABLES, read_rows, row_counts, write_row
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402

# core/parity.py -> parents[0]=core  parents[1]=scripts
SCRIPTS_ROOT = Path(__file__).resolve().parents[1]

GENERATED_AT = "generated_at_utc"

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Parsed-JSON cache: one file can be read for its session_date and then for comparison.
_JSON_CACHE: dict[Path, Any] = {}


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------
def _load_json(path: Path) -> Any:
    """Parse a JSON file once per process. Raises on malformed input."""
    key = path.resolve()
    if key not in _JSON_CACHE:
        _JSON_CACHE[key] = json.loads(path.read_text(encoding="utf-8"))
    return _JSON_CACHE[key]


def strip_generated_at(value: Any) -> Any:
    """Drop every ``generated_at_utc`` key, at every level of the tree.

    Timestamps are the one thing that legitimately differs between two runs of the same
    tool, so they can never take part in a parity comparison.
    """
    if isinstance(value, dict):
        return {
            k: strip_generated_at(v) for k, v in value.items() if k != GENERATED_AT
        }
    if isinstance(value, list):
        return [strip_generated_at(v) for v in value]
    return value


def canonical(value: Any) -> str:
    """Canonical text for comparison: sorted keys, generated_at_utc already stripped."""
    return json.dumps(strip_generated_at(value), sort_keys=True, default=str)


def _extract_for_date(doc: Any, session_date: str) -> tuple[Any, bool]:
    """If ``doc`` is a date-keyed bundle, return the sub-document for ``session_date``.

    Measured shape (2026-11-16): ``12-1pm_open/reports/event_1200_events.json`` is one
    file keyed by ``YYYY-MM-DD`` for 17 dates plus a ``population`` key, not one file per
    date. Treating that bundle as a single payload would make every date mismatch.
    """
    if isinstance(doc, dict) and isinstance(doc.get(session_date), (dict, list)):
        date_keys = [k for k in doc if _DATE_RE.match(str(k))]
        if len(date_keys) >= 2:
            return doc[session_date], True
    return doc, False


# ---------------------------------------------------------------------------
# Path resolution — first hit wins, in the documented order
# ---------------------------------------------------------------------------
def section_dir(section_id: str) -> Path:
    """``"12-1pm"`` -> ``<scripts>/12-1pm_open``."""
    return SCRIPTS_ROOT / f"{section_id}_open"


def _findings_candidate(sd: Path, tool: str, session_date: str) -> Path | None:
    d = sd / "findings"
    if not d.is_dir():
        return None
    tool_l = tool.lower()
    best: tuple[int, str, Path] | None = None
    for path in sorted(p for p in d.glob("*.json") if p.is_file()):
        if tool_l not in path.stem.lower():
            continue
        try:
            inner = _load_json(path)
        except (OSError, ValueError):
            inner = None
        inner_date = None
        if isinstance(inner, dict) and isinstance(inner.get("session_date"), str):
            inner_date = inner["session_date"]
        if inner_date is not None and inner_date != session_date:
            continue  # a different date's file: never a candidate
        score = 0
        if session_date in path.stem:
            score += 2
        if inner_date == session_date:
            score += 1
        cand = (-score, path.name, path)
        if best is None or cand < best:
            best = cand
    return best[2] if best else None


def _reports_candidate(sd: Path, session_date: str) -> Path | None:
    d = sd / "reports"
    if not d.is_dir():
        return None
    hits = sorted(p for p in d.glob(f"*{session_date}*.json") if p.is_file())
    return hits[0] if hits else None


def _normalized_candidate(sd: Path, tool: str, session_date: str) -> Path | None:
    base = sd / "event_data" / "normalized"
    if not base.is_dir():
        return None
    exact = base / tool / f"{session_date}.json"
    if exact.is_file():
        return exact
    tool_l = tool.lower()
    for sub in sorted(x for x in base.iterdir() if x.is_dir()):
        if tool_l in sub.name.lower():
            hit = sub / f"{session_date}.json"
            if hit.is_file():
                return hit
    return None


def _tool_bundle_candidate(sd: Path, tool: str, session_date: str) -> Path | None:
    """Rule 4: ``reports/*<tool>*.json`` — the tool-named bundle that holds the date.

    Some sections write ONE date-keyed bundle instead of one file per date
    (measured 2026-11-16: ``12-1pm_open/reports/event_1200_events.json`` is a
    single JSON keyed by ``YYYY-MM-DD`` for 17 dates plus a ``population`` key),
    so rule 2 — which needs the date in the filename — cannot resolve it.

    Candidates are the ``reports`` files whose name contains the tool name. The
    first one that actually contains this ``session_date`` as a date key wins;
    a dated run also writes a one-date bundle (``..._<date>.json``), which is
    why "contains the date" is checked rather than assuming the first hit.
    ``_extract_for_date`` in :func:`check_all` then yields the row's payload.
    """
    d = sd / "reports"
    if not d.is_dir():
        return None
    tool_l = tool.lower()
    hits = sorted(p for p in d.glob(f"*{tool_l}*.json") if p.is_file())
    if not hits:
        return None
    for path in hits:
        try:
            doc = _load_json(path)
        except (OSError, ValueError):
            continue
        _, extracted = _extract_for_date(doc, session_date)
        if extracted:
            return path
    return hits[0]


def resolve(section_id: str, tool: str, session_date: str) -> tuple[Path, str] | None:
    """Locate the legacy JSON for one ``section_findings`` row. First hit wins."""
    sd = section_dir(section_id)
    if not sd.is_dir():
        return None
    for mode, finder in (
        ("findings", lambda: _findings_candidate(sd, tool, session_date)),
        ("reports", lambda: _reports_candidate(sd, session_date)),
        ("normalized", lambda: _normalized_candidate(sd, tool, session_date)),
        ("reports-bundle", lambda: _tool_bundle_candidate(sd, tool, session_date)),
    ):
        hit = finder()
        if hit is not None:
            return hit, mode
    return None


def evidence_files() -> list[Path]:
    """Every on-disk evidence JSON in every section's three evidence locations."""
    out: list[Path] = []
    for sd in sorted(p for p in SCRIPTS_ROOT.glob("*_open") if p.is_dir()):
        for pattern in (
            "findings/*.json",
            "reports/*.json",
            "event_data/normalized/*/*.json",
        ):
            out.extend(sorted(p for p in sd.glob(pattern) if p.is_file()))
    return out


# ---------------------------------------------------------------------------
# --all
# ---------------------------------------------------------------------------
def _print_pending(resolved: set[Path]) -> int:
    """Report evidence JSON with no DB row. Informational only — never touches exit code."""
    orphans = [p for p in evidence_files() if p.resolve() not in resolved]
    print("PENDING (no DB row yet) — expected until a section is migrated")
    print(f"  {len(orphans)} file(s) on disk with no section_findings row")
    by_group: dict[str, list[str]] = {}
    for path in orphans:
        try:
            group = str(path.parent.relative_to(SCRIPTS_ROOT)).replace("\\", "/")
        except ValueError:
            group = str(path.parent)
        by_group.setdefault(group, []).append(path.name)
    for group in sorted(by_group):
        names = sorted(by_group[group])
        sample = ", ".join(names[:5])
        more = "" if len(names) <= 5 else f", ... +{len(names) - 5} more"
        print(f"  {group}/  ({len(names)}): {sample}{more}")
    return len(orphans)


def check_all() -> int:
    if not DB_PATH.exists():
        print(f"PARITY: {DB_PATH} does not exist (run `python -m core.store --init`)")
        return 1

    rows = read_rows("section_findings")
    resolved_paths: set[Path] = set()
    unverifiable: list[str] = []
    mismatches: list[str] = []
    comparable = 0
    matched = 0

    for row in rows:
        section_id = row["section_id"]
        tool = row["tool"]
        session_date = row["session_date"]
        label = f"{section_id}/{tool}/{session_date}"

        found = resolve(section_id, tool, session_date)
        if found is None:
            unverifiable.append(label)
            continue

        path, mode = found
        resolved_paths.add(path.resolve())
        comparable += 1

        try:
            doc = _load_json(path)
        except (OSError, ValueError):
            mismatches.append(f"{label}: json")
            continue

        doc, extracted = _extract_for_date(doc, session_date)
        if extracted:
            mode += f"[{session_date}]"

        stored = row.get("payload")
        if not stored:
            mismatches.append(f"{label}: payload")
            continue
        try:
            stored_obj = json.loads(stored)
        except (TypeError, ValueError):
            mismatches.append(f"{label}: payload")
            continue

        if canonical(doc) == canonical(stored_obj):
            matched += 1
        else:
            mismatches.append(f"{label}: payload ({mode} {path.name})")

    _print_pending(resolved_paths)

    if unverifiable:
        print(f"UNVERIFIABLE {len(unverifiable)} row(s) (no JSON on disk):")
        for label in unverifiable:
            print(f"  {label}")

    if comparable == 0:
        print("PARITY OK 0/0")
        return 0
    if matched == comparable:
        print(f"PARITY OK {matched}/{comparable}")
        return 0

    print(f"PARITY FAIL {matched}/{comparable}")
    for line in mismatches:
        print(line)
    return 1


# ---------------------------------------------------------------------------
# --check-idempotent
# ---------------------------------------------------------------------------
def check_idempotent() -> int:
    """Re-write every existing row; row counts must not move. Idempotency is the net."""
    if not DB_PATH.exists():
        print(f"PARITY: {DB_PATH} does not exist (run `python -m core.store --init`)")
        return 1

    before = row_counts()
    for table in TABLES:
        for row in read_rows(table):
            write_row(table, row)
    after = row_counts()

    new_rows = sum(after.get(t, 0) - before.get(t, 0) for t in TABLES)
    print(f"{new_rows} new rows")
    if new_rows != 0:
        for table in TABLES:
            delta = after.get(table, 0) - before.get(table, 0)
            if delta:
                print(f"  {table}: {before.get(table, 0)} -> {after.get(table, 0)}")
        return 1
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m core.parity",
        description=(
            "Read-only parity gate between global_processed.duckdb and the legacy JSON. "
            "Run from TradingTools/miniend/scripts."
        ),
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--all",
        action="store_true",
        help="compare every section_findings row to its on-disk JSON (default)",
    )
    group.add_argument(
        "--check-idempotent",
        action="store_true",
        help="re-write every row and assert row counts are unchanged",
    )
    args = parser.parse_args(argv)

    if args.check_idempotent:
        return check_idempotent()
    return check_all()


if __name__ == "__main__":
    sys.exit(main())
