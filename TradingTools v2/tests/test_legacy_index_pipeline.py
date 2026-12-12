"""
test_legacy_index_pipeline.py — end-to-end gate: legacy Trading_Index round-trip.

Run: E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/tests/test_legacy_index_pipeline.py"
Exit 0 = every CHECK passes. Exit 1 = any CHECK failed or raised.

Pipeline proven (read-only legacy leaves, all writes sandboxed):
  1. legacy_parse             — parse_csv on each *.csv (sorted) + stages.normalize.run;
                                count == sum(per-file) - dedupe removals; fingerprints unique
  2. legacy_write             — write_index_md -> OUT/Trading_Index_test.md (exists, non-empty)
  3. roundtrip_csv_parser     — parse_full_index_md: count + pnl sum == normalized
  4. roundtrip_migrate_parser — migrate_index_md.parse_index_md: same test; field quirks WARN
  5. db_commit                — ro-backup perf.db -> OUT/test_perf.db; commit_trades replace=True
  6. db_census                — independent mode=ro SQL census matches check-4 numbers
  7. db_recommit_idempotent   — recommit replace=True; census unchanged

Write boundary: ONLY under
  TradingTools v2/miniend/processed/reconciliation/legacy_index_test/
Corpus Trading_Index.md is never written; corpus perf.db is only ever opened
``mode=ro`` as the backup source. Known legacy format quirks are WARN lines, not failures.
"""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
TR = V2 / "etl" / "trades_report"

#: Every write in this test lands here and nowhere else (guarded below).
OUT = V2 / "miniend" / "processed" / "reconciliation" / "legacy_index_test"
TEST_INDEX = OUT / "Trading_Index_test.md"
TEST_DB = OUT / "test_perf.db"
SNAPSHOT = OUT / "snapshot.json"

INPUT_DIR = V2 / "miniend" / "raw" / "incoming" / "2026-11-26"
SESSION_DATE = "2026-11-26"

# --- path bootstrap (never rely on cwd) -------------------------------------
for _p in (str(TR), str(V2)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import csv_to_index_md as legacy_csv  # noqa: E402  (read-only leaf)
import migrate_index_md as legacy_mig  # noqa: E402  (read-only leaf — main() never called)
from stages import normalize  # noqa: E402

_ct_spec = importlib.util.spec_from_file_location(
    "commit_trades_leaf", TR / "commit_trades.py"
)
if _ct_spec is None or _ct_spec.loader is None:
    raise RuntimeError("cannot load commit_trades.py as a module leaf")
commit_trades_leaf = importlib.util.module_from_spec(_ct_spec)
_ct_spec.loader.exec_module(commit_trades_leaf)

# --- tolerance classes -------------------------------------------------------
#: Fields that must survive the round-trip verbatim.
EXACT_FIELDS = ("entry_time", "exit_time", "direction", "exit_type", "grade", "notes")
#: (field, tolerance) — mae/mfe are written with :.0f, duration with round(min,1).
NUM_FIELDS = (
    ("entry_price", 1e-9),
    ("exit_price", 1e-9),
    ("qty", 0.0),
    ("ticks", 0.011),
    ("pnl_usd", 0.011),
    ("mae_usd", 0.51),
    ("mfe_usd", 0.51),
    ("duration_sec", 6.0),
    ("confidence", 1e-9),
)
LIST_FIELDS = ("rules_followed", "rules_violated", "pattern_tags")
WARN_CAP = 40

failures: list[str] = []
results: list[tuple[str, bool, str]] = []
state: dict = {}


class Ctx:
    """Minimal stand-in for the pipeline's stage context."""

    def __init__(self, date: str, notes: list, held: list) -> None:
        self.date = date
        self.notes = notes
        self.held = held


def _guard_sandbox(paths) -> None:
    """Refuse to run if any write target resolves outside OUT."""
    out_resolved = OUT.resolve()
    for p in paths:
        parent = Path(p).resolve().parent
        if parent != out_resolved:
            raise RuntimeError(
                f"refusing to write outside the sandbox: {p} -> {parent} != {out_resolved}"
            )


def _run_check(name: str, fn) -> None:
    """Execute one check body; failures and exceptions are recorded, never swallowed."""
    try:
        ok, detail = fn()
    except Exception as exc:  # noqa: BLE001 — reported, not swallowed
        print(f"CHECK {name} EXCEPTION {type(exc).__name__}: {exc}")
        failures.append(f"{name}: EXCEPTION {type(exc).__name__}: {exc}")
        results.append((name, False, f"exception {type(exc).__name__}"))
        return
    print(f"CHECK {name} {'PASS' if ok else 'FAIL'} {detail}")
    results.append((name, ok, detail))
    if not ok:
        failures.append(f"{name}: {detail}")


def _same_money(a: float, b: float) -> bool:
    return abs(float(a) - float(b)) <= 0.01


def _pnl_sum(trades) -> float:
    return round(sum(float(t.get("pnl_usd") or 0.0) for t in trades), 2)


def _field_warns(label: str, ours, legacy) -> int:
    """Print (capped) WARN lines for per-field mismatches. Never fails a check."""
    by_num = {}
    for t in legacy:
        by_num.setdefault(t.get("trade_num"), t)
    rows: list[tuple[int, str, object, object]] = []
    for t in sorted(ours, key=lambda x: x.get("trade_num") or 0):
        n = t.get("trade_num")
        other = by_num.get(n)
        if other is None:
            rows.append((n, "<trade_num>", "present", "absent"))
            continue
        for f in EXACT_FIELDS:
            a, b = t.get(f), other.get(f)
            if str(a) != str(b):
                rows.append((n, f, a, b))
        for f, tol in NUM_FIELDS:
            a, b = t.get(f), other.get(f)
            try:
                if abs(float(a) - float(b)) > tol:
                    rows.append((n, f, a, b))
            except (TypeError, ValueError):
                if a != b:
                    rows.append((n, f, a, b))
        for f in LIST_FIELDS:
            a, b = t.get(f) or [], other.get(f) or []
            if list(a) != list(b):
                rows.append((n, f, a, b))

    for n, f, a, b in rows[:WARN_CAP]:
        print(f"WARN {label} trade_num={n} field={f} ours={a!r} legacy={b!r}")
    if len(rows) > WARN_CAP:
        print(f"WARN {label} ... {len(rows) - WARN_CAP} more suppressed (cap {WARN_CAP})")
    return len(rows)


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------
def check_legacy_parse():
    csv_paths = sorted(INPUT_DIR.glob("*.csv"))
    if not csv_paths:
        raise RuntimeError(f"no *.csv under {INPUT_DIR}")
    per_file = []
    raw: list[dict] = []
    for p in csv_paths:
        parsed = legacy_csv.parse_csv(str(p))
        per_file.append((p.name, len(parsed)))
        raw.extend(parsed)
    print(
        "  note: per-file counts "
        + ", ".join(f"{name}={n}" for name, n in per_file)
        + f" (raw total {len(raw)})"
    )

    ctx = Ctx(SESSION_DATE, [], [])
    normalized = normalize.run(raw, ctx)
    dedupe = [n for n in ctx.notes if n.startswith("DEDUPE removed")]
    for n in ctx.notes:
        print(f"  note: normalize: {n}")

    # spec: expected == sum(per-file) - dedupe removals. This fixture must hold
    # nothing (every entry is on SESSION_DATE), so requiring held == 0 keeps the
    # formula honest instead of letting silently-excluded trades pass the check.
    expected = sum(n for _, n in per_file) - len(dedupe) - len(ctx.held)
    fps = [legacy_csv.make_fingerprint(t) for t in normalized]
    unique = len(set(fps)) == len(fps)

    state["per_file"] = per_file
    state["raw_total"] = len(raw)
    state["dedupe_removed"] = len(dedupe)
    state["held"] = len(ctx.held)
    state["normalized"] = normalized

    ok = len(normalized) == expected and unique and not ctx.held
    detail = (
        f"raw={len(raw)} dedupe={len(dedupe)} held={len(ctx.held)} "
        f"expected={expected} normalized={len(normalized)} "
        f"fingerprints_unique={unique} sessions={sorted({t['session_id'] for t in normalized})}"
    )
    return ok, detail


def check_legacy_write():
    normalized = state["normalized"]
    groups: dict[str, list] = {}
    for t in normalized:
        groups.setdefault(t["session_id"], []).append(t)
    legacy_csv.write_index_md(groups, str(TEST_INDEX))
    if not TEST_INDEX.is_file():
        return False, f"missing output {TEST_INDEX}"
    size = TEST_INDEX.stat().st_size
    ok = size > 0
    return ok, f"path={TEST_INDEX} bytes={size} sessions={sorted(groups)}"


def check_roundtrip_csv_parser():
    normalized = state["normalized"]
    ours_count = len(normalized)
    ours_pnl = _pnl_sum(normalized)

    if hasattr(legacy_csv, "parse_full_index_md"):
        readback = legacy_csv.parse_full_index_md(str(TEST_INDEX))
        mode = "parse_full_index_md"
    else:  # documented fallback: manual-field dicts only, count-only comparison
        readback = list(legacy_csv.parse_index_md(str(TEST_INDEX)).values())
        mode = "parse_index_md(fallback)"
    #: Legacy quirk: `MIGRATE parser defaults confidence to 1.0 when a grade exists`
    #: style mismatch is reported below as WARN, never as a failure.

    rb_count = len(readback)
    rb_pnl = _pnl_sum(readback)
    delta_count = rb_count - ours_count
    delta_pnl = round(rb_pnl - ours_pnl, 2)

    # Legacy quirk: parse_full_index_md does not emit a `qty` key at all (the
    # markdown has no qty column). The documented default is 1; apply it for
    # comparison instead of emitting 40 identical WARN lines.
    missing_qty = sum(1 for t in readback if "qty" not in t)
    if missing_qty:
        print(f"  note: roundtrip_csv_parser readback omits qty on {missing_qty} trade(s) — implicit qty=1")
    readback_cmp = [dict(t, qty=t.get("qty", 1)) for t in readback]

    warn_n = _field_warns("roundtrip_csv_parser", normalized, readback_cmp)
    ok = rb_count == ours_count and _same_money(rb_pnl, ours_pnl)
    detail = (
        f"mode={mode} count={ours_count} pnl={ours_pnl:+.2f} "
        f"readback_count={rb_count} readback_pnl={rb_pnl:+.2f} "
        f"delta_count={delta_count} delta_pnl={delta_pnl:+.2f} field_warns={warn_n}"
    )
    return ok, detail


def check_roundtrip_migrate_parser():
    normalized = state["normalized"]
    ours_count = len(normalized)
    ours_pnl = _pnl_sum(normalized)

    migrated = legacy_mig.parse_index_md(str(TEST_INDEX))
    rb_count = len(migrated)
    rb_pnl = _pnl_sum(migrated)
    delta_count = rb_count - ours_count
    delta_pnl = round(rb_pnl - ours_pnl, 2)

    warn_n = _field_warns("roundtrip_migrate_parser", normalized, migrated)
    state["migrated"] = migrated
    state["migrated_count"] = rb_count
    state["migrated_pnl"] = rb_pnl

    ok = rb_count == ours_count and _same_money(rb_pnl, ours_pnl)
    detail = (
        f"count={ours_count} pnl={ours_pnl:+.2f} "
        f"readback_count={rb_count} readback_pnl={rb_pnl:+.2f} "
        f"delta_count={delta_count} delta_pnl={delta_pnl:+.2f} field_warns={warn_n}"
    )
    return ok, detail


def check_db_commit():
    migrated = state["migrated"]
    sid = sorted({t["session_id"] for t in migrated})

    if TEST_DB.exists():
        TEST_DB.unlink()  # our own artifact, safe to replace

    src = sqlite3.connect(f"file:{Path(legacy_csv.PERF_DB).as_posix()}?mode=ro", uri=True)
    try:
        dst = sqlite3.connect(str(TEST_DB))
        try:
            src.backup(dst)
        finally:
            dst.close()
    finally:
        src.close()

    conn = sqlite3.connect(str(TEST_DB))
    try:
        have_trades = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='trades'"
        ).fetchone()[0]
        if have_trades != 1:
            raise RuntimeError(f"test db copy has no trades table: {TEST_DB}")
        # Fresh stage: drop any pre-existing rows for the sessions under test.
        ph = ",".join("?" * len(sid))
        purged = conn.execute(f"DELETE FROM trades WHERE session_id IN ({ph})", sid).rowcount
        conn.commit()
        returned = commit_trades_leaf.commit_trades(migrated, conn, replace=True)
        conn.commit()
    finally:
        conn.close()

    state["purged"] = purged
    ok = returned == len(migrated)
    return ok, (
        f"committed={returned} expected={len(migrated)} "
        f"purged_from_copy={purged} sessions={sid} db={TEST_DB}"
    )


def _census() -> tuple[int, float, list[str]]:
    migrated = state["migrated"]
    sid = sorted({t["session_id"] for t in migrated})
    ph = ",".join("?" * len(sid))
    conn = sqlite3.connect(f"file:{TEST_DB.as_posix()}?mode=ro", uri=True)
    try:
        count, pnl = conn.execute(
            f"SELECT COUNT(*), ROUND(SUM(pnl_usd),2) FROM trades WHERE session_id IN ({ph})",
            sid,
        ).fetchone()
    finally:
        conn.close()
    return int(count), float(pnl or 0.0), sid


def check_db_census():
    count, pnl, sid = _census()
    expect_count = state["migrated_count"]
    expect_pnl = state["migrated_pnl"]
    ok = count == expect_count and _same_money(pnl, expect_pnl)
    return ok, (
        f"count={count} pnl={pnl:+.2f} expected_count={expect_count} "
        f"expected_pnl={expect_pnl:+.2f} sessions={sid}"
    )


def check_db_recommit_idempotent():
    migrated = state["migrated"]
    conn = sqlite3.connect(str(TEST_DB))
    try:
        returned = commit_trades_leaf.commit_trades(migrated, conn, replace=True)
        conn.commit()
    finally:
        conn.close()

    count2, pnl2, _ = _census()
    count1, pnl1 = state["census1"]
    ok = (
        returned == len(migrated)
        and count2 == count1
        and pnl2 == pnl1
        and count2 == state["migrated_count"]
        and pnl2 == state["migrated_pnl"]
    )
    return ok, (
        f"recommit_returned={returned} count={count2} pnl={pnl2:+.2f} "
        f"previous_count={count1} previous_pnl={pnl1:+.2f} unchanged={count2 == count1 and pnl2 == pnl1}"
    )


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    # UTF-8 stdout: the legacy migrate parser prints an emoji warning on the
    # template row; a cp1252 console must not turn that into a UnicodeError.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:  # pragma: no cover — non-reconfigurable stream
        pass

    OUT.mkdir(parents=True, exist_ok=True)
    _guard_sandbox((TEST_INDEX, TEST_DB, SNAPSHOT))

    print("=" * 64)
    print("LEGACY TRADING_INDEX PIPELINE TEST")
    print("=" * 64)
    print(f"inputs     : {INPUT_DIR}")
    print(f"out dir    : {OUT}")
    print(f"perf.db ro : {legacy_csv.PERF_DB}")
    print(f"corpus idx : NOT WRITTEN ({legacy_csv.INDEX_MD})")
    print()

    _run_check("legacy_parse", check_legacy_parse)
    _run_check("legacy_write", check_legacy_write)
    _run_check("roundtrip_csv_parser", check_roundtrip_csv_parser)
    _run_check("roundtrip_migrate_parser", check_roundtrip_migrate_parser)

    # census1 must be captured right after check 5 (check 6 needs the baseline).
    _run_check("db_commit", check_db_commit)
    if "migrated" in state:
        try:
            c1 = _census()
            state["census1"] = (c1[0], c1[1])
        except Exception as exc:  # noqa: BLE001 — surfaced by db_census
            print(f"CHECK db_census EXCEPTION {type(exc).__name__}: {exc}")
            failures.append(f"db_census: baseline EXCEPTION {type(exc).__name__}: {exc}")
            state["census1"] = (None, None)
    _run_check("db_census", check_db_census)
    _run_check("db_recommit_idempotent", check_db_recommit_idempotent)

    # ---- evidence snapshot (own sandbox file; never authoritative) ---------
    snapshot = {
        "inputs": str(INPUT_DIR),
        "per_file_counts": state.get("per_file"),
        "raw_total": state.get("raw_total"),
        "dedupe_removed": state.get("dedupe_removed"),
        "held": state.get("held"),
        "normalized_count": len(state.get("normalized") or []),
        "normalized_pnl": _pnl_sum(state.get("normalized") or []),
        "migrated_count": state.get("migrated_count"),
        "migrated_pnl": state.get("migrated_pnl"),
        "census1": state.get("census1"),
        "results": [
            {"check": name, "ok": ok, "detail": detail} for name, ok, detail in results
        ],
        "failures": failures,
    }
    SNAPSHOT.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")

    print()
    print("-" * 64)
    print(f"{'CHECK':<28} {'RESULT':<6} DETAIL")
    print("-" * 64)
    for name, ok, detail in results:
        print(f"{name:<28} {'PASS' if ok else 'FAIL':<6} {detail}")
    print("-" * 64)
    print(f"artifacts: {TEST_INDEX} ({TEST_INDEX.stat().st_size} B)")
    print(f"artifacts: {TEST_DB} ({TEST_DB.stat().st_size} B)")
    print(f"artifacts: {SNAPSHOT} ({SNAPSHOT.stat().st_size} B)")
    print()

    if failures:
        print("RESULT: FAIL")
        for f in failures:
            print("  -", f)
        return 1
    print("RESULT: PASS — legacy index pipeline round-trips end to end")
    return 0


if __name__ == "__main__":
    sys.exit(main())
