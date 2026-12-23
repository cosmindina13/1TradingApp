"""
trade_format_filter.py — canonicalise every trade to ONE shape before anything enters the DB.

WHY THIS EXISTS
    perf.db currently holds trades from two different source formats. Measured 2026-12-08:

        session          entry_time        exit_type     grade
        ---------------  ----------------  ------------  ------------
        all except 08-03 ISO 'T'-separated  Stop1/Close/   '' or A-/B+
                                           Target1        (or a paragraph)
        2026-08-03_*     bare 'HH:MM:SS'   Entry/Exit     '—' or a paragraph

    That single session (65 trades across EU/MID/US) is why the row counts never reconciled
    (481 index / 484 db / 504 plan). It is a second schema, not a parsing bug.

WHAT IT DOES
    Reads every trade, classifies its format 'family', repairs every deviation to the canonical
    shape, and writes a machine-readable report. It NEVER writes to the DB.
    Nothing is inserted until the report is reviewed and approved.

USAGE
    python trade_format_filter.py                    # dry run, report to stdout + JSON
    python trade_format_filter.py --json out.json    # also write the full report
    python trade_format_filter.py --strict           # exit 1 if any row is unfixable

CANONICAL SHAPE (one row, one meaning)
    session_id    TEXT    YYYY-MM-DD_NQ_<BLOCK>
    trade_num     INT     >= 1, unique within session_id
    entry_time    TEXT    ISO 8601 'YYYY-MM-DDTHH:MM:SS'  (UTC, literal — never converted)
    exit_time     TEXT    ISO 8601, same format, >= entry_time
    direction     TEXT    exactly 'Long' | 'Short'
    entry_price   REAL    > 0
    exit_price    REAL    > 0
    qty           INT     >= 1
    pnl_usd       REAL    any
    exit_type     TEXT    exactly 'Stop' | 'Target' | 'Close' | 'Unknown'
    grade         TEXT    '' (empty) | one of A+,A,A-,B+,B,B-,C+,C,C-,D,F
    notes         TEXT    free prose — where a paragraph-grade gets moved
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402

PERF_DB = _paths.PERF_DB

# ---------------------------------------------------------------- canonical vocab
DIRECTIONS = {"Long", "Short"}
EXIT_TYPES = {"Stop", "Target", "Close", "Unknown"}
GRADES = {"A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"}

# exit_type -> canonical bucket
EXIT_MAP = {
    "Stop1": "Stop",
    "Stop": "Stop",
    "Target1": "Target",
    "Target": "Target",
    "Close": "Close",
    "Exit": "Close",       # legacy 08-03 family: a closing fill IS a close
    "Entry": "Close",      # legacy family: row HAS entry+exit prices, ticks and pnl — the closing
                           # fill was mislabelled by the source, so it is a Close, not an entry
}

GRADE_RE = re.compile(r"^(A[+-]?|B[+-]?|C[+-]?|D|F)$")
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")
BARE_RE = re.compile(r"^\d{2}:\d{2}:\d{2}$")
SESSION_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_NQ_[A-Z]+$")


def is_paragraph(s: str) -> bool:
    """A prose note smuggled into a categorical column."""
    return len(s) > 12 or " " in s.strip() and not GRADE_RE.match(s.strip())


def classify_family(row: sqlite3.Row) -> str:
    """Which source format did this row come from? Measured, not assumed."""
    et = row["entry_time"] or ""
    if ISO_RE.match(et):
        return "A_iso"
    if BARE_RE.match(et):
        return "B_bare"
    return "C_unknown"


def canon_time(value: str, session_id: str) -> tuple[str | None, str | None]:
    """
    Return (canonical_iso, problem). A bare HH:MM:SS is anchored to the session DATE.
    Never converts timezone — the value is taken literally as UTC.
    """
    if not value:
        return None, "empty"
    v = value.strip()
    if ISO_RE.match(v):
        return v, None
    if BARE_RE.match(v):
        date_part = (session_id or "")[:10]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_part):
            return None, f"bare time {v!r} but session_id has no date"
        return f"{date_part}T{v}", None
    # try a couple of common shapes
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f"):
        try:
            return datetime.strptime(v, fmt).strftime("%Y-%m-%dT%H:%M:%S"), None
        except ValueError:
            continue
    return None, f"unparseable {v!r}"


def filter_row(row: sqlite3.Row) -> dict:
    """Return {'ok': bool, 'row': dict, 'fixes': [...], 'problems': [...]}"""
    fixes: list[str] = []
    problems: list[str] = []
    d = dict(row)

    # -- session_id
    sid = (d.get("session_id") or "").strip()
    if not SESSION_RE.match(sid):
        problems.append(f"session_id {sid!r} not YYYY-MM-DD_NQ_<BLOCK>")
    d["session_id"] = sid

    # -- times
    for col in ("entry_time", "exit_time"):
        new, problem = canon_time(d.get(col) or "", sid)
        if problem:
            problems.append(f"{col}: {problem}")
        elif new != d.get(col):
            fixes.append(f"{col} {d.get(col)!r} -> {new!r}")
            d[col] = new

    # -- direction
    dirn = (d.get("direction") or "").strip().title()
    if dirn not in DIRECTIONS:
        problems.append(f"direction {d.get('direction')!r} not in {DIRECTIONS}")
    d["direction"] = dirn

    # -- exit_type
    raw_exit = (d.get("exit_type") or "").strip()
    mapped = EXIT_MAP.get(raw_exit, "Unknown")
    if raw_exit not in ("Stop", "Target", "Close", "Unknown"):
        fixes.append(f"exit_type {raw_exit!r} -> {mapped!r}")
    d["exit_type"] = mapped
    if mapped == "Unknown":
        problems.append(f"exit_type {raw_exit!r} maps to Unknown (needs a human ruling)")

    # -- REVIEW FLAGS: not format errors, but rows a human should eyeball once
    if d.get("entry_time") and d.get("entry_time") == d.get("exit_time"):
        problems.append("REVIEW: entry_time == exit_time (zero-duration)")
    if (d.get("exit_price") is not None and d.get("entry_price") is not None
            and abs(float(d["exit_price"]) - float(d["entry_price"])) < 0.01):
        problems.append("REVIEW: entry_price == exit_price (no price movement)")

    # -- grade / notes
    raw_grade = (d.get("grade") or "").strip()
    notes = (d.get("notes") or "").strip()
    if raw_grade in ("", "—", "-", "n/a", "N/A"):
        d["grade"] = ""
        if raw_grade:
            fixes.append(f"grade {raw_grade!r} -> ''")
    elif GRADE_RE.match(raw_grade):
        d["grade"] = raw_grade
    else:
        # a paragraph landed in grade — move it to notes, don't lose it
        notes = (raw_grade + (" | " + notes if notes else "")).strip()
        d["grade"] = ""
        fixes.append("grade paragraph -> notes")
    d["notes"] = notes

    # -- numerics
    for col, minimum in (("entry_price", 0), ("exit_price", 0), ("qty", 1)):
        v = d.get(col)
        if v is None:
            problems.append(f"{col} is NULL")
        elif col == "qty":
            if int(v) < 1:
                problems.append(f"{col}={v} not >= 1")
        elif float(v) <= minimum:
            problems.append(f"{col}={v} not > {minimum}")

    # -- exit >= entry
    try:
        et, xt = d.get("entry_time"), d.get("exit_time")
        if ISO_RE.match(et or "") and ISO_RE.match(xt or "") and xt < et:
            problems.append(f"exit_time {xt} precedes entry_time {et}")
    except Exception:
        pass

    hard = [p for p in problems if not p.startswith("REVIEW")]
    return {"ok": not hard, "row": d, "fixes": fixes, "problems": problems}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(PERF_DB))
    ap.add_argument("--json", help="write the full report here")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any row unfixable")
    args = ap.parse_args()

    con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM trades ORDER BY session_id, trade_num").fetchall()
    con.close()

    families = Counter()
    fixes_by_kind = Counter()
    problems_by_kind = Counter()
    ok_rows, bad_rows = [], []

    for r in rows:
        fam = classify_family(r)
        families[fam] += 1
        res = filter_row(r)
        for f in res["fixes"]:
            key = f.split(" ")[0]
            fixes_by_kind[key] += 1
        for p in res["problems"]:
            key = "REVIEW" if p.startswith("REVIEW") else p.split(":")[0].split(" ")[0]
            problems_by_kind[key] += 1
        packed = {
            "id": r["id"],
            "session_id": r["session_id"],
            "trade_num": r["trade_num"],
            "family": fam,
            "fixes": res["fixes"],
            "problems": res["problems"],
            "before": dict(r),
            "after": res["row"],
        }
        (ok_rows if res["ok"] else bad_rows).append(packed)

    total_fixes = sum(fixes_by_kind.values())
    print("=" * 66)
    print("TRADE FORMAT FILTER — DRY RUN (nothing written)")
    print("=" * 66)
    print(f"rows scanned          : {len(rows)}")
    print(f"format families       : {dict(families)}")
    print(f"rows clean after fix  : {len(ok_rows)}")
    print(f"rows with problems    : {len(bad_rows)}")
    print(f"total repairs queued  : {total_fixes}")
    print()
    print("repairs by column:")
    for k, n in fixes_by_kind.most_common():
        print(f"  {k:<16} {n}")
    if problems_by_kind:
        print()
        print("PROBLEMS by column (need a ruling):")
        for k, n in problems_by_kind.most_common():
            print(f"  {k:<16} {n}")

    if bad_rows:
        print()
        print("first 10 unfixable rows:")
        for b in bad_rows[:10]:
            print(f"  id={b['id']} {b['session_id']} #{b['trade_num']}: {b['problems'][:2]}")

    if args.json:
        Path(args.json).write_text(
            json.dumps(
                {
                    "db": args.db,
                    "rows": len(rows),
                    "families": dict(families),
                    "clean": len(ok_rows),
                    "problems": len(bad_rows),
                    "repairs_by_column": dict(fixes_by_kind),
                    "problems_by_column": dict(problems_by_kind),
                    "bad_rows": bad_rows,
                    "fixed_rows": ok_rows,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print()
        print(f"report written: {args.json}")

    print()
    print("VERDICT:", "CLEAN — safe to stage" if not bad_rows else "NEEDS A RULING on the rows above")
    if args.strict and bad_rows:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
