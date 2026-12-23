#!/usr/bin/env python3
"""Read-only CLI: print measurement facets for one trading session from perf.db.

Stdlib + sqlite3 only. Never writes to disk; the DB is opened read-only.
"""

import argparse
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "duckdb" / "perf.db"

# Registry literals — copied verbatim from the spec, do not "improve".
A1_WINDOW_CASE = (
    "CASE WHEN substr(entry_time,12,5) BETWEEN '07:00' AND '08:59' THEN '7-9am' "
    "WHEN substr(entry_time,12,5) BETWEEN '09:00' AND '09:59' THEN '9-10am' "
    "WHEN substr(entry_time,12,5) BETWEEN '10:00' AND '10:59' THEN '10-11am' "
    "WHEN substr(entry_time,12,5) BETWEEN '11:00' AND '11:59' THEN '11-12am' "
    "WHEN substr(entry_time,12,5) BETWEEN '12:00' AND '12:59' THEN '12-1pm' "
    "ELSE '13:00-14:30' END"
)
A1_LATE_CASE = (
    "CASE WHEN substr(entry_time,12,5) >= '00:30' OR substr(entry_time,12,5) < '14:30' "
    "THEN 1 ELSE 0 END"
)
D_MAE_MFE_RATIO = "round(mae_usd / NULLIF(mfe_usd,0), 2)"

# facet name -> (list of (alias, expression) to print, group-by expression)
FACETS = {
    "A1.window": (
        [("window", A1_WINDOW_CASE)],
        A1_WINDOW_CASE,
    ),
    "A1.late": (
        [("late", A1_LATE_CASE)],
        A1_LATE_CASE,
    ),
    "C2.position": (
        [
            ("mae_usd", "mae_usd"),
            ("mfe_usd", "mfe_usd"),
            ("duration_sec", "duration_sec"),
            ("exit_type", "exit_type"),
        ],
        "exit_type",
    ),
    "D.mae_mfe_ratio": (
        [("ratio", D_MAE_MFE_RATIO)],
        D_MAE_MFE_RATIO,
    ),
    "D.duration": (
        [("duration_sec", "duration_sec")],
        "duration_sec",
    ),
    "D.exit_quality": (
        [
            ("potential_ticks_2min", "potential_ticks_2min"),
            ("potential_pnl_2min", "potential_pnl_2min"),
            ("max_adverse_2min", "max_adverse_2min"),
            ("exit_timing_quality", "exit_timing_quality"),
        ],
        "exit_timing_quality",
    ),
}

FACET_ORDER = [
    "A1.window",
    "A1.late",
    "C2.position",
    "D.mae_mfe_ratio",
    "D.duration",
    "D.exit_quality",
]


def connect():
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


def fmt(value):
    if value is None:
        return "n/a"
    return str(value)


def cmd_list():
    for name in FACET_ORDER:
        print(name)


def cmd_facet(facet, session):
    session_id = f"{session}_NQ"
    cols, _ = FACETS[facet]
    select_cols = ", ".join(f"{expr} AS {alias}" for alias, expr in cols)
    query = (
        f"SELECT trade_num, {select_cols} FROM trades "
        f"WHERE session_id = ? ORDER BY trade_num"
    )
    with connect() as conn:
        rows = conn.execute(query, (session_id,)).fetchall()
        total = conn.execute(
            "SELECT COALESCE(SUM(pnl_usd), 0) FROM trades WHERE session_id = ?",
            (session_id,),
        ).fetchone()[0]
    for trade_num, *values in rows:
        print(f"{trade_num} | " + " | ".join(fmt(v) for v in values))
    sys.stdout.write(f"sum(pnl)={total:.2f}")


def cmd_group_by(facet, session):
    _, group_by = FACETS[facet]
    query = (
        f"SELECT {group_by} AS g, COUNT(*) FROM trades"
    )
    params = []
    if session is not None:
        query += " WHERE session_id = ?"
        params.append(f"{session}_NQ")
    query += " GROUP BY g ORDER BY COUNT(*) DESC, g"
    with connect() as conn:
        rows = conn.execute(query, params).fetchall()
    for value, count in rows:
        print(f"{count} | {fmt(value)}")


def main():
    parser = argparse.ArgumentParser(
        description="Read-only facet query over the perf.db trades table."
    )
    parser.add_argument("--facet", metavar="NAME", help="facet name to print")
    parser.add_argument("--group-by", dest="group_by", metavar="NAME", help="facet to group by")
    parser.add_argument("--session", metavar="DATE", help="bare date, e.g. 2026-11-26 (session_id = <date>_NQ)")
    parser.add_argument("--list", action="store_true", help="list the 6 supported facet names")
    args = parser.parse_args()

    if args.list:
        cmd_list()
        return 0

    if args.facet is None and args.group_by is None:
        parser.error("--facet or --group-by is required")

    if args.facet is not None and args.group_by is not None:
        parser.error("--facet and --group-by are mutually exclusive")

    facet = args.facet if args.facet is not None else args.group_by
    if facet not in FACETS:
        sys.stderr.write(f"error: unknown facet: {facet}\n")
        return 2

    if args.facet is not None and args.session is None:
        parser.error("--facet requires --session")

    if args.facet is not None:
        cmd_facet(facet, args.session)
    else:
        cmd_group_by(facet, args.session)
    return 0


if __name__ == "__main__":
    sys.exit(main())
