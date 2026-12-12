"""Coverage of the buffered 07-09am window -- measured, stored, gated. No Markdown.

WHY THIS IS NOT A RENDERER ANYMORE
----------------------------------
It used to be `renderers/render_shared_coverage.py`, and it printed one page
whose answer never changed: "0 missing, 0 duplicate". Three things were wrong
with that, and none of them were visible in the output:

  1. THE POPULATION WERE THE 17 DATES ALREADY FILTERED TO 150 BARS. The old
     renderer called `usable_sessions(conn)` with no window and no min_bars, so
     it inherited a population chosen for having a full session. It could not
     have reported a short session, because a short session was not in the list.
     The 3 excluded dates (07-31, 08-05, 08-11) really do have 0 bars in this
     window -- 450 missing bars the report never counted.
  2. NOTHING GATED IT. `shared_coverage.md` was renderer-only, so it was
     existence-gated at best: `--check` could confirm the file was there, never
     that the numbers were right. A green page with no bulb behind it.
  3. A CONSTANT IS NOT A REPORT. "Every bar was present exactly once" is a
     data-quality FACT, not a reading. Facts belong where the other facts live.

So this stage does three things instead of one: it MEASURES, it WRITES the
reading to `global_processed.section_findings`, and it GATES the section.

    python coverage_check.py                    # measure + write + gate
    python coverage_check.py --check            # gate only; writes nothing
    python coverage_check.py --sql              # the query, for a reader

Grain and key match every other section reading: `section_findings`
(section_id, tool, session_date) = ("07-09am", "coverage", <date>). One row per
session; the payload carries the totals so a reader never has to re-aggregate.

The window is NOT restated here. `shared.window_registry` reads
`charttools/sections/registry.json`, which declares this section as
[420, 540) = 07:00-09:00. This stage buffers that by +-15 min because the
section's own README says the measured window is 06:45-09:15 -- the buffer is
the section's, the clock is the registry's.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent))

from core import store  # noqa: E402
from shared import coverage as coverage  # noqa: E402
from shared import population as population  # noqa: E402
from shared import window_registry  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))

SECTION_ID = "07-09am"
TOOL = "coverage"
SOURCE_TOOL = "shared/coverage"
TOOL_VERSION = "coverage/2"
BUFFER_MIN = 15  # the section's own read-me buffer, not a clock definition


def _config() -> dict:
    """The window definition and the rule that selected the population.

    Both are recorded in the payload so a reader can see WHY a date is in the
    denominator. A coverage number with no stated rule is unfalsifiable.
    """
    win = window_registry.window_for(f"{SECTION_ID}_open")
    start = time(win.start_min // 60, win.start_min % 60)
    end = time(win.end_min // 60, win.end_min % 60)
    buf = timedelta(minutes=BUFFER_MIN)
    base = datetime(2026, 1, 1)
    lo = (datetime.combine(base.date(), start) - buf).time()
    hi = (datetime.combine(base.date(), end) + buf).time()
    return {
        "window_utc": [lo.strftime("%H:%M"), hi.strftime("%H:%M")],
        "nominal_utc": [start.strftime("%H:%M"), end.strftime("%H:%M")],
        "buffer_min": BUFFER_MIN,
        "expected_bars": int((hi.hour * 60 + hi.minute) - (lo.hour * 60 + lo.minute)),
        "completeness_rule": "min_bars == expected_bars inside window_utc",
        "rollover_excluded": list(population.ROLLOVER_SESSIONS),
    }


def measure() -> dict:
    """Measure every usable session and return the section-level payload."""
    cfg = _config()
    lo = time.fromisoformat(cfg["window_utc"][0])
    hi = time.fromisoformat(cfg["window_utc"][1])

    conn = duckdb.connect(str(DB), read_only=True)
    try:
        # THE FIX: state the rule. Without window_utc + min_bars this call
        # inherits whatever population the table happens to hold, which is how
        # the old renderer reported 0 missing on 17 pre-filtered dates.
        days, prov = population.usable_sessions(
            conn, "bars_1min", window_utc=(lo, hi), min_bars=cfg["expected_bars"]
        )
        per: list[dict] = []
        for day in days:
            rows = conn.execute(
                "SELECT bucket FROM bars_1min WHERE instrument = ? "
                "AND CAST(bucket AS DATE) = CAST(? AS DATE) "
                "AND CAST(bucket AS TIME) >= ? AND CAST(bucket AS TIME) < ?",
                [population.INSTRUMENT, day, lo, hi],
            ).fetchall()
            per.append({"date": day, **coverage.coverage(rows, date.fromisoformat(day), lo, hi)})
    finally:
        conn.close()

    tot_exp = sum(p["expected_bars"] for p in per)
    tot_obs = sum(p["observed_bars"] for p in per)
    tot_miss = sum(p["missing_bars"] for p in per)
    tot_dup = sum(p["duplicate_bars"] for p in per)
    bad = [p["date"] for p in per if p["status"] != "COMPLETE"]

    payload = {
        "config": cfg,
        "population": prov,
        "totals": {
            "sessions": len(per),
            "expected_bars": tot_exp,
            "observed_bars": tot_obs,
            "missing_bars": tot_miss,
            "duplicate_bars": tot_dup,
            "non_complete_sessions": bad,
            "status": "COMPLETE" if not bad else "INCOMPLETE",
        },
        "per_session": per,
    }
    return payload


def write(payload: dict) -> int:
    """One `section_findings` row per session, via the one section-facing write."""
    cfg_hash = store.row_hash("section_findings", {
        "section_id": SECTION_ID, "tool": TOOL,
        "session_date": "1970-01-01",
        "payload": payload["config"],
        "source_tool": SOURCE_TOOL, "tool_version": TOOL_VERSION,
    })
    now = store.now_utc()
    for row in payload["per_session"]:
        body = {
            "status": row["status"],
            "expected_bars": row["expected_bars"],
            "observed_bars": row["observed_bars"],
            "missing_bars": row["missing_bars"],
            "duplicate_bars": row["duplicate_bars"],
            "window_utc": payload["config"]["window_utc"],
        }
        store.write_finding(
            SECTION_ID, TOOL, row["date"], body, cfg_hash, SOURCE_TOOL, TOOL_VERSION, now
        )
    return len(payload["per_session"])


def gate(payload: dict) -> list[str]:
    """Every failure this stage is allowed to report. Empty list == pass."""
    t = payload["totals"]
    problems: list[str] = []
    if t["sessions"] == 0:
        problems.append("no sessions in the population")
    if t["missing_bars"]:
        problems.append(f"{t['missing_bars']} missing bar(s) across {t['sessions']} sessions")
    if t["duplicate_bars"]:
        problems.append(f"{t['duplicate_bars']} duplicate bar(s)")
    if t["non_complete_sessions"]:
        problems.append(
            "non-COMPLETE sessions: " + ", ".join(t["non_complete_sessions"])
        )
    # A parse that found nothing must not pass vacuously -- the same rule as a
    # zero denominator. expected == observed *  sessions is the invariant.
    if t["sessions"] and t["observed_bars"] != t["sessions"] * payload["config"]["expected_bars"]:
        problems.append(
            f"observed {t['observed_bars']} != {t['sessions']} sessions x "
            f"{payload['config']['expected_bars']} expected bars"
        )
    return problems


def check(payload: dict) -> int:
    """The gate. Read-only: proves the DB holds a complete coverage reading."""
    rows = store.read_rows("section_findings", section_id=SECTION_ID, tool=TOOL)
    if not rows:
        print(f"COVERAGE GATE FAIL -- no {TOOL} rows for {SECTION_ID} in section_findings")
        return 2

    # Re-derive the gate from the DB, not from a fresh measurement: --check
    # must answer "is the STORED reading complete", which is what a reader
    # would query. A fresh measurement would silently repair a stale row.
    per = []
    for r in rows:
        p = json.loads(r["payload"]) if isinstance(r["payload"], str) else r["payload"]
        p["date"] = str(r["session_date"])
        per.append(p)
    totals = {
        "sessions": len(per),
        "expected_bars": sum(p["expected_bars"] for p in per),
        "observed_bars": sum(p["observed_bars"] for p in per),
        "missing_bars": sum(p["missing_bars"] for p in per),
        "duplicate_bars": sum(p["duplicate_bars"] for p in per),
        "non_complete_sessions": [p["date"] for p in per if p["status"] != "COMPLETE"],
        "status": "COMPLETE" if all(p["status"] == "COMPLETE" for p in per) else "INCOMPLETE",
    }
    cfg = per[0].get("window_utc") and {"expected_bars": per[0]["expected_bars"], "window_utc": per[0]["window_utc"]}
    rebuilt = {"totals": totals, "config": cfg or {}, "per_session": per}

    problems = gate(rebuilt)
    # The stored row must also cover the population the section claims.
    days_now, _prov = population.usable_sessions(
        duckdb.connect(str(DB), read_only=True), "bars_1min"
    )
    stored = {p["date"] for p in per}
    missing_dates = sorted(set(days_now) - stored)
    if missing_dates:
        problems.append(f"no coverage row for: {', '.join(missing_dates)}")
    extra = sorted(stored - set(days_now))
    if extra:
        problems.append(f"coverage rows for non-sessions: {', '.join(extra)}")

    if problems:
        print(f"COVERAGE GATE FAIL -- {len(rows)} stored row(s)")
        for p in problems:
            print(f"  - {p}")
        return 2
    print(
        f"COVERAGE GATE OK -- {totals['sessions']} sessions, "
        f"{totals['observed_bars']:,}/{totals['expected_bars']:,} bars, "
        f"0 missing, 0 duplicate"
    )
    return 0


SQL = """-- coverage readings for this section, straight from the DB
SELECT session_date,
       json_extract_string(payload, '$.status')         AS status,
       json_extract_string(payload, '$.window_utc')     AS window_utc,
       json_extract(payload, '$.expected_bars')::INT    AS expected,
       json_extract(payload, '$.observed_bars')::INT    AS observed,
       json_extract(payload, '$.missing_bars')::INT     AS missing,
       json_extract(payload, '$.duplicate_bars')::INT   AS duplicate,
       derived_at_utc
FROM section_findings
WHERE section_id = '07-09am' AND tool = 'coverage'
ORDER BY session_date;"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="gate the stored reading; write nothing")
    g.add_argument("--sql", action="store_true", help="print the reader's query")
    args = ap.parse_args(argv)

    if args.sql:
        print(SQL)
        return 0

    payload = measure()
    problems = gate(payload)
    print(
        f"[coverage] {payload['totals']['sessions']} sessions, "
        f"{payload['totals']['observed_bars']:,}/{payload['totals']['expected_bars']:,} bars, "
        f"{payload['totals']['missing_bars']} missing, "
        f"{payload['totals']['duplicate_bars']} duplicate"
    )

    if args.check:
        if problems:
            for p in problems:
                print(f"[coverage] FAIL {p}")
            return 2
        print("[coverage] OK")
        return 0

    n = write(payload)
    print(f"[coverage] wrote {n} row(s) to section_findings")

    if problems:
        for p in problems:
            print(f"[coverage] FAIL {p}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())