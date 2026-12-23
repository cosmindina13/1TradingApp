#!/usr/bin/env python3
"""P5 — violation detector for one trading session (read-only).

Reads MEASURED data only; never writes to any database.

Diagnostic
----------
A trade is a violation candidate when its measured `mae_usd >= mfe_usd`
(perf.db values for `session_id = '2026-11-26_NQ'`). A candidate row is emitted
ONLY when the instance table (`INSTANCE-TABLE-v1.csv`) verdict for that trade
is `VIOLATED` — so exact MAE==MFE ties that the instance table marks COMPLIED
are skipped.

Rule ids are taken verbatim from the instance table's `rule_ids` column
(pipe-separated, `-` = none). No rule id is ever invented: ids not present in
`CATALOGUE-3cat-v1.csv` are dropped and printed to stdout.

Trade id space
--------------
`trade_id` = `trades.id` (the integer PK), NOT `trade_num`. Measured evidence
over the 616 existing `rule_violations` rows: 451 rows join `trades.id`
(256 distinct trade_ids); 165 rows are orphans created 2026-08-05, before the
trades were re-committed (current `trades.created_at` min 2026-09-02). Joining
on `trade_num` is ambiguous across sessions, so it cannot be used.

Stamped run (NOT executed by this script)
------------------------------------------
The `--insert-sql` flag prints the SQL template that the owner-stamped run
would use to insert the rows into `rule_violations`:

    INSERT INTO rule_violations (trade_id, rule_id, severity, cost_usd, context)
    VALUES (?, ?, ?, ?, ?)

with this CSV file as the parameter source. This script never executes it.

Severity / cost reuse the pipeline's own helpers from
`etl/trades_report/commit_trades.py` (`get_severity`,
`calculate_violation_cost`) so the numbers match the existing 616 rows; if that
import fails the script falls back to the worst case `abs(mae_usd)` and
prints which path was used.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

SESSION = "2026-11-26"
SESSION_ID = f"{SESSION}_NQ"

V2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V2))
from _paths import PERF_DB  # noqa: E402

RULES = V2 / "miniend" / "rules"
DEFAULT_OUT = RULES / f"VIOLATIONS-{SESSION}.csv"

# Reuse the pipeline's own severity table + cost formula (single source).
sys.path.insert(0, str(V2 / "etl" / "trades_report"))
try:
    import commit_trades as ct  # noqa: E402
    COST_SOURCE = "imported commit_trades.calculate_violation_cost / get_severity"
    get_severity = ct.get_severity
    calculate_violation_cost = ct.calculate_violation_cost
except Exception as exc:  # pragma: no cover - fallback if the module cannot be imported
    ct = None
    COST_SOURCE = f"fallback (commit_trades import failed: {exc})"

    def get_severity(rule_id):
        return "minor"

    def calculate_violation_cost(trade, rule_id, severity):
        return abs(trade.get("mae_usd", 0))

COLUMNS = ["trade_id", "rule_id", "severity", "cost_usd", "context"]


def _catalogue_ids() -> set[str]:
    p = RULES / "CATALOGUE-3cat-v1.csv"
    with p.open(encoding="utf-8") as fh:
        return {r["id"].strip() for r in csv.DictReader(fh) if r.get("id")}


def _live_rule_ids() -> set[str]:
    """The closed R-ID vocabulary: the live ``### R-`` headings of the rulebook.

    S2-17 (N9): refs accept only S3-locked IDs.  A tombstoned / RETIRED / DEAD id
    is *not* a rule (rulebook-index-v1.md retired table) — the catalogue is a
    superset that still lists R-TEMP-01..03 and R-MGMT-09, so it cannot be the
    validator.  Heading regex allows a following title (``### R-LIQ-01 🔹 Support``).
    """
    p = RULES / "rulebook-v1.md"
    with p.open(encoding="utf-8") as fh:
        t = fh.read()
    return set(re.findall(r"(?m)^###\s+(R-[A-Z]+-\d+)\b", t))


def _trades(session_id: str) -> list[dict]:
    """Read the session's trades from perf.db (read-only connection)."""
    con = sqlite3.connect(f"file:{PERF_DB}?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT id, trade_num, entry_time, mae_usd, mfe_usd, pnl_usd, exit_type "
            "FROM trades WHERE session_id = ? ORDER BY trade_num",
            (session_id,),
        ).fetchall()
        cols = ["id", "trade_num", "entry_time", "mae_usd", "mfe_usd", "pnl_usd", "exit_type"]
        return [dict(zip(cols, r)) for r in rows]
    finally:
        con.close()


def _instance_rules(session: str) -> dict[int, list[str]]:
    """trade_num -> rule ids from the 34-col instance table.

    Trade rows only (lesson_id starting with ``L-<session>-T``), verdict
    VIOLATED only; ``trade_ref`` of the form ``[N]`` maps to trade_num N.
    """
    p = RULES / "INSTANCE-TABLE-v1.csv"
    out: dict[int, list[str]] = {}
    with p.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            lid = r.get("lesson_id") or ""
            if not lid.startswith(f"L-{session}-T"):
                continue
            if (r.get("verdict") or "").strip().upper() != "VIOLATED":
                continue
            ref = (r.get("trade_ref") or "").strip()
            if not (len(ref) >= 3 and ref.startswith("[") and ref.endswith("]")):
                continue
            try:
                num = int(ref[1:-1])
            except ValueError:
                continue
            ids = [x.strip() for x in (r.get("rule_ids") or "").split("|") if x.strip() not in ("", "-")]
            if ids:
                out.setdefault(num, [])
                for rid in ids:
                    if rid not in out[num]:
                        out[num].append(rid)
    return out


def detect(session: str = SESSION) -> list[dict]:
    valid = _catalogue_ids()
    live = _live_rule_ids()
    trades = _trades(f"{session}_NQ")
    rules_by_num = _instance_rules(session)

    rows: list[dict] = []
    for t in trades:
        num = int(t["trade_num"])
        mae = t.get("mae_usd")
        mfe = t.get("mfe_usd")
        if mae is None or mfe is None:
            continue
        if not (mae >= mfe):
            continue
        for rid in rules_by_num.get(num, []):
            if rid not in valid:
                print(f"dropped unknown rule_id: {rid} (not in CATALOGUE-3cat-v1.csv)")
                continue
            if rid not in live:
                # S2-17 (N9): closed vocabulary — a tombstoned / RETIRED / DEAD id
                # is not a rule even though the catalogue still lists it.
                print(f"dropped non-live rule_id: {rid} (not a live rulebook heading)")
                continue
            sev = get_severity(rid)
            cost = calculate_violation_cost(t, rid, sev)
            ctx = json.dumps({
                "mae_usd": mae,
                "mfe_usd": mfe,
                "pnl_usd": t.get("pnl_usd"),
                "exit_type": t.get("exit_type"),
            }, sort_keys=True)
            rows.append({
                "trade_id": t["id"],  # rule_violations.trade_id joins trades.id
                "rule_id": rid,
                "severity": sev,
                "cost_usd": cost,
                "context": ctx,
            })
    rows.sort(key=lambda r: (r["trade_id"], r["rule_id"]))
    return rows


def _print_summary(rows: list[dict], out: Path) -> None:
    per = Counter(r["rule_id"] for r in rows)
    print(f"rows={len(rows)} rule_ids={len(per)}")
    for rid, n in sorted(per.items()):
        print(f"  {rid}: {n}")
    print(f"cost_source={COST_SOURCE}")
    print("note: rule_violations.trade_id = trades.id (NOT trade_num)")
    print(f"out={out}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=None,
                    help=f"output CSV path (default: {DEFAULT_OUT})")
    ap.add_argument("--insert-sql", action="store_true",
                    help="print the stamped-run SQL template (does NOT execute it)")
    a = ap.parse_args(argv)

    rows = detect()
    out = Path(a.out) if a.out else DEFAULT_OUT
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows([r[c] for c in COLUMNS] for r in rows)

    if a.insert_sql:
        print(f"-- source CSV: {out}")
        print("-- trade_id = trades.id (integer PK; NOT trade_num)")
        print("INSERT INTO rule_violations (trade_id, rule_id, severity, cost_usd, context) VALUES (?, ?, ?, ?, ?)")
        db_uri = f"file:{Path(PERF_DB).as_posix()}?mode=rw"
        csv_posix = out.as_posix()
        print(
            f"python -c \"import csv,sqlite3; con=sqlite3.connect('{db_uri}',uri=True); "
            f"rows=[(int(r['trade_id']), r['rule_id'], r['severity'], float(r['cost_usd']), r['context']) "
            f"for r in csv.DictReader(open('{csv_posix}',encoding='utf-8'))]; "
            f"con.executemany('INSERT INTO rule_violations (trade_id, rule_id, severity, cost_usd, context) "
            f"VALUES (?, ?, ?, ?, ?)', rows); con.commit(); con.close()\""
        )
        print("-- NOT executed (owner stamp required)")

    _print_summary(rows, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
