"""build_context_buffer.py — READ-ONLY 08:45–10:15 context buffer (V2 Phase E1).

WHAT THIS IS
------------
A buffer zone is context, not a detector. This module reads 1-minute bars over
**08:45–10:15 UTC** and records what happened *around* the 09:00–10:00 event
window — the 15 minutes before it and the 15 minutes after it.

WHAT THIS IS NOT
----------------
It does **not** widen, resize, feed, or gate any existing detector. It writes its
own evidence file (`findings/context_buffer.json`), it is NOT part of the default
`run_section.py` chain, it is NOT read by any of the 8 report chapters, and no
published rate or denominator is derived from it. Every detector keeps its own
fixed window: this section's rates stay `n/17` on those windows.

Coverage comes from `shared/coverage.py` (half-open UTC), segment arithmetic from
`shared/measurements.py`. Nothing here re-derives either.

    python build_context_buffer.py [--output findings/context_buffer.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, time
from pathlib import Path
from typing import Any

import duckdb

# `shared/` sits beside the section folders (09-10am_open/pipelines -> scripts).
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.coverage import coverage as _coverage  # noqa: E402
from shared.measurements import segment_metrics  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = Path(str(_paths.REPLAY_DB))
SECTION = Path(__file__).resolve().parent.parent
#: Section-wide context is not per-date evidence, so it lives in `findings/`
#: beside the other section-wide artifacts -- not in the retired `event_data/`.
REPOSITORY = SECTION / "findings"

#: Half-open UTC window: 08:45:00 <= bucket < 10:15:00 -> 90 one-minute bars.
BUFFER_START, BUFFER_END = time(8, 45), time(10, 15)
EVENT_START, EVENT_END = time(9, 0), time(10, 0)
EXPECTED_BARS = 90  # (10:15 - 08:45) one-minute bars

SCHEMA = "miniend.09_10_context_buffer/1"


def fetch(conn: duckdb.DuckDBPyConnection, day: date) -> list[tuple]:
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
        "AND CAST(bucket AS TIME) >= ? AND CAST(bucket AS TIME) < ? "
        "ORDER BY bucket",
        [day, BUFFER_START, BUFFER_END],
    ).fetchall()


def _segment(rows: list[tuple], lo: time, hi: time) -> dict[str, Any]:
    """Context summary for one clock slice. Context only: no label, no gate."""
    inside = [r for r in rows if lo <= r[0].time() < hi]
    metrics = segment_metrics(inside)
    return {
        "window_utc": [lo.strftime("%H:%M"), hi.strftime("%H:%M")],
        "bar_count": metrics["bar_count"],
        "net_points": metrics["net_points"],
        "range_points": metrics["range_points"],
        "path_points": metrics["path_points"],
        "efficiency": metrics["efficiency"],
        "volume_total": sum(float(r[5] or 0) for r in inside) if inside else 0,
    }


def session_record(day: date, rows: list[tuple]) -> dict[str, Any]:
    return {
        "session_date": day.isoformat(),
        "coverage": _coverage(rows, day, BUFFER_START, BUFFER_END, expected_bars=EXPECTED_BARS),
        "before_event": _segment(rows, BUFFER_START, EVENT_START),
        "event_window_reference": _segment(rows, EVENT_START, EVENT_END),
        "after_event": _segment(rows, EVENT_END, BUFFER_END),
    }


def run(db_path: Path = DB_PATH) -> dict[str, Any]:
    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        days = [row[0] for row in conn.execute(
            "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min WHERE instrument='NQ' ORDER BY 1"
        ).fetchall()]
        sessions = [session_record(day, fetch(conn, day)) for day in days]
    finally:
        conn.close()

    complete = [s for s in sessions if s["coverage"]["status"] == "COMPLETE"]
    return {
        "schema": SCHEMA,
        "window_utc": [BUFFER_START.strftime("%H:%M"), BUFFER_END.strftime("%H:%M")],
        "resolution": "1min",
        "time_basis": "UTC",
        "instrument": "NQ",
        "expected_bars": EXPECTED_BARS,
        "candidate_dates": len(sessions),
        "covered_dates": sum(1 for s in sessions if s["coverage"]["observed_bars"]),
        "complete_dates": len(complete),
        "sessions": sessions,
        "note": (
            "READ-ONLY CONTEXT. The 08:45-10:15 buffer surrounds the 09:00-10:00 event window "
            "and is never mixed into a detector window, a denominator, or a published rate; "
            "no report chapter reads this file. event_window_reference is a copy of the same "
            "clock slice, not a second detector."
        ),
        "limitations": [
            "n=17 complete sessions is a small descriptive sample.",
            "The buffer describes surrounding movement; it does not measure an event.",
            "No threshold in this file gates anything.",
        ],
    }


def write(payload: dict[str, Any], output: Path | None = None) -> Path:
    out = output or (REPOSITORY / "context_buffer.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=REPOSITORY / "context_buffer.json")
    args = parser.parse_args(argv)
    payload = run()
    out = write(payload, args.output)
    print(f"context buffer {payload['window_utc'][0]}-{payload['window_utc'][1]} UTC: "
          f"{payload['complete_dates']}/{payload['candidate_dates']} complete sessions")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
