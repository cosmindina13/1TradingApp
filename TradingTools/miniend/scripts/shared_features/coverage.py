"""Expected vs observed bars for the shared 30m grid -- DATA + an EXIT CODE.

WHAT THIS OWNS (WP-3 of ``shared_features/PLAN.md``)
----------------------------------------------------
Coverage measurement for ANY window list (default: the 15 windows
``07:00_07:30`` ... ``14:00_14:30``), generalised out of the section's
Table C. Three things, in order:

  1. ``measure(conn, windows, instrument)`` -- one payload: config,
     population provenance, one row per window, totals. Pure read-only.
  2. ``gate(payload)`` -- the list of problems. Empty list == pass.
  3. ``main()`` -- prints a plain-text summary (one line per window plus a
     totals line) and exits 0 on pass / 2 on failure, matching the
     ``07-09am_open/pipelines/coverage_check.py`` contract.

WHAT IT DOES NOT OWN
--------------------
The Markdown table is a RENDERER concern (WP-5), not a coverage concern.
This module never prints ``|`` pipes and never writes a file. It also does
NOT write ``section_findings`` -- that is WP-4's stage; ``--sql`` prints the
reader's query with that noted in the comment.

THE ATOMS (imported, never edited)
----------------------------------
``shared.coverage.coverage()`` answers one (window, session): status,
missing, duplicate. ``shared.population.usable_sessions()`` answers the
session roster: rollover days removed, completeness rule stated.

Read-only by construction: ``duckdb.connect(..., read_only=True)``.

    python -m shared_features.coverage            # summary + exit 0/2
    python -m shared_features.coverage --check    # gate only; write nothing
    python -m shared_features.coverage --sql      # the reader's query
    python -m shared_features.coverage --json     # the payload as JSON
"""
from __future__ import annotations

import argparse
import json
from datetime import date, time
from typing import Any, Mapping, Sequence

import duckdb

from shared.coverage import coverage, expected_timestamps
from shared.population import INSTRUMENT, usable_sessions
from shared_features.features import DEFAULT_WINDOWS_30M, REPLAY_DB_PATH

#: Any calendar day works -- expected timestamps only need a date to stand on.
_REF_DAY = date(2000, 1, 1)

SQL_WIN = (
    "SELECT bucket FROM bars_1min WHERE instrument = ? "
    "AND CAST(bucket AS DATE) = CAST(? AS DATE) "
    "AND CAST(bucket AS TIME) >= ? AND CAST(bucket AS TIME) < ?"
)

#: The reader's query for the coverage rows. NOTE: this stage (WP-3) does NOT
#: write ``section_findings`` yet -- writing these rows is WP-4's coverage
#: stage. The query is printed for readers only.
SQL = """-- coverage rows for the shared 30m grid, straight from the DB
-- NOTE: shared_features/coverage.py (WP-3) measures and gates only; it does
-- NOT write section_findings. WP-4's coverage stage writes these rows.
SELECT section_id,
       session_date,
       json_extract_string(payload, '$.window_name')      AS window_name,
       json_extract_string(payload, '$.status')           AS status,
       json_extract(payload, '$.expected_bars')::INT      AS expected,
       json_extract(payload, '$.observed_bars')::INT      AS observed,
       json_extract(payload, '$.missing_bars')::INT       AS missing,
       json_extract(payload, '$.duplicate_bars')::INT     AS duplicate,
       derived_at_utc
FROM section_findings
WHERE tool = 'coverage'
ORDER BY session_date, window_name;"""


def _spec(window: Mapping[str, str]) -> tuple[str, time, time, int]:
    """(name, start, end, expected_bars) for one window of the grid."""
    start = time.fromisoformat(window["start"])
    end = time.fromisoformat(window["end"])
    # The atom defines expected as the half-open minute stamps; a window whose
    # start >= end yields 0 -- a zero denominator the gate refuses to pass.
    expected = len(expected_timestamps(_REF_DAY, start, end))
    return window["name"], start, end, expected


def measure(
    conn,
    windows: Sequence[Mapping[str, str]] = DEFAULT_WINDOWS_30M,
    instrument: str = INSTRUMENT,
) -> dict[str, Any]:
    """Measure coverage of ``windows`` over the usable session population.

    Read-only. One ``per_window`` row per window (NOT per session): observed
    bars are aggregated across the population, and the atom
    ``shared.coverage.coverage()`` still answers each (window, session) for
    status / missing / duplicate.
    """
    specs = [_spec(w) for w in windows]
    total_expected_per_session = sum(expected for _, _, _, expected in specs)

    # THE RULE, stated not inherited: window_utc spans the first window's start
    # to the last window's end (07:00..14:30 for the default grid), and
    # min_bars is the total expected bars across the whole grid (450), so a
    # date with a short session is dropped as incomplete -- never counted as
    # missing bars. Rollover days never reach this rule (see population.py).
    lo = specs[0][1] if specs else time(0, 0)
    hi = specs[-1][2] if specs else time(0, 0)
    days, prov = usable_sessions(
        conn, "bars_1min", instrument,
        window_utc=(lo, hi), min_bars=total_expected_per_session,
    )
    population = dict(prov)
    population["rule"] = (
        "window_utc = first window start .. last window end "
        f"({lo.strftime('%H:%M')}..{hi.strftime('%H:%M')}); "
        "min_bars = total expected bars across the grid "
        f"({total_expected_per_session})"
    )

    per_window: list[dict[str, Any]] = []
    for name, start, end, expected in specs:
        observed = missing = duplicate = 0
        statuses: list[str] = []
        for day in days:
            rows = conn.execute(
                SQL_WIN, [instrument, day, start, end]
            ).fetchall()
            result = coverage(
                rows, date.fromisoformat(day), start, end,
                expected_bars=expected,
            )
            observed += result["observed_bars"]
            missing += result["missing_bars"]
            duplicate += result["duplicate_bars"]
            statuses.append(result["status"])

        sessions = len(days)
        expected_total = sessions * expected
        if not statuses:
            # No sessions at all: there is nothing to be complete against.
            status = "MISSING"
        elif (
            all(s == "COMPLETE" for s in statuses)
            and not missing
            and not duplicate
            and observed == expected_total
        ):
            status = "COMPLETE"
        elif observed == 0:
            status = "MISSING"
        else:
            status = "PARTIAL"
        per_window.append(
            {
                "window_name": name,
                "window_start_utc": start.strftime("%H:%M"),
                "window_end_utc": end.strftime("%H:%M"),
                "expected_bars": expected,
                "sessions": sessions,
                "expected_total": expected_total,
                "observed_bars": observed,
                "missing_bars": missing,
                "duplicate_bars": duplicate,
                "status": status,
            }
        )

    non_complete = [
        r["window_name"] for r in per_window if r["status"] != "COMPLETE"
    ]
    totals = {
        "windows": len(per_window),
        "sessions": len(days),
        "expected_bars": sum(r["expected_total"] for r in per_window),
        "observed_bars": sum(r["observed_bars"] for r in per_window),
        "missing_bars": sum(r["missing_bars"] for r in per_window),
        "duplicate_bars": sum(r["duplicate_bars"] for r in per_window),
        "non_complete_windows": non_complete,
        "status": "COMPLETE" if not non_complete else "INCOMPLETE",
    }

    return {
        "config": {
            "windows": [[r["window_name"], r["window_start_utc"],
                         r["window_end_utc"]] for r in per_window],
            "expected_bars_per_session": total_expected_per_session,
            "completeness_rule": (
                "min_bars = total expected bars across the grid "
                f"({total_expected_per_session}); a date below it is "
                "excluded_incomplete, not counted as missing"
            ),
            "rollover_excluded": sorted(
                set(population.get("excluded_rollover", []))
            ),
            "instrument": instrument,
        },
        "population": population,
        "per_window": per_window,
        "totals": totals,
    }


def gate(payload: dict[str, Any]) -> list[str]:
    """Every failure this module is allowed to report. Empty list == pass."""
    totals = payload["totals"]
    cfg = payload["config"]
    problems: list[str] = []

    if totals["sessions"] == 0:
        problems.append("no sessions in the population")
    if totals["missing_bars"]:
        problems.append(
            f"{totals['missing_bars']} missing bar(s) across "
            f"{totals['windows']} windows x {totals['sessions']} sessions"
        )
    if totals["duplicate_bars"]:
        problems.append(f"{totals['duplicate_bars']} duplicate bar(s)")
    if totals["non_complete_windows"]:
        problems.append(
            "non-COMPLETE windows: "
            + ", ".join(totals["non_complete_windows"])
        )
    for row in payload["per_window"]:
        if row["expected_bars"] == 0:
            # A zero denominator is a BLANK, never a silent pass or a 0 rate.
            problems.append(
                f"window {row['window_name']} expects 0 bars "
                "(zero denominator -- blank, not a pass)"
            )
    # The invariant: observed must equal sessions x expected. A parse that
    # found nothing must not pass vacuously -- same rule as the zero denominator.
    if totals["sessions"] and totals["observed_bars"] != (
        totals["sessions"] * cfg["expected_bars_per_session"]
    ):
        problems.append(
            f"observed {totals['observed_bars']} != {totals['sessions']} "
            f"sessions x {cfg['expected_bars_per_session']} expected bars"
        )
    for row in payload["per_window"]:
        if row["sessions"] and row["observed_bars"] != row["expected_total"]:
            problems.append(
                f"window {row['window_name']}: observed "
                f"{row['observed_bars']} != {row['expected_total']} "
                f"({row['sessions']} sessions x {row['expected_bars']})"
            )
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true",
                   help="measure + gate only; write nothing; exit 0/2")
    g.add_argument("--sql", action="store_true",
                   help="print the reader's section_findings query")
    g.add_argument("--json", action="store_true",
                   help="dump the payload as JSON on stdout")
    args = ap.parse_args(argv)

    if args.sql:
        print(SQL)
        return 0

    conn = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
    try:
        payload = measure(conn)
    finally:
        conn.close()
    problems = gate(payload)

    if args.json:
        # stdout stays pure JSON; the gate speaks through the exit code only.
        print(json.dumps(payload, indent=2, sort_keys=False))
    else:
        if not args.check:
            for row in payload["per_window"]:
                print(
                    f"{row['window_name']}  {row['status']}  "
                    f"observed {row['observed_bars']}/{row['expected_total']}  "
                    f"missing {row['missing_bars']}  "
                    f"duplicate {row['duplicate_bars']}  "
                    f"({row['sessions']} sessions x {row['expected_bars']} bars)"
                )
            t = payload["totals"]
            print(
                f"totals  {t['windows']} windows  {t['sessions']} sessions  "
                f"observed {t['observed_bars']}/{t['expected_bars']}  "
                f"missing {t['missing_bars']}  "
                f"duplicate {t['duplicate_bars']}  {t['status']}"
            )
        if problems:
            for p in problems:
                print(f"[coverage] FAIL {p}")
            return 2
        if args.check:
            t = payload["totals"]
            print(
                f"[coverage] OK -- {t['windows']} windows, "
                f"{t['sessions']} sessions, "
                f"{t['observed_bars']}/{t['expected_bars']} bars, "
                "0 missing, 0 duplicate"
            )
    return 0 if not problems else 2


if __name__ == "__main__":
    raise SystemExit(main())
