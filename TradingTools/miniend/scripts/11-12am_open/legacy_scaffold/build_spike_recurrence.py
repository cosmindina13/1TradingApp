"""Build cross-day volume-spike recurrence evidence for a market window.

Answers a different question from the per-session volume tool: not "did a spike
happen today?" but "at which clock windows does volume expansion REPEAT across
independent sessions?" A single spike is indistinguishable from news or a
glitch; a window that expands on many different days is a candidate structural
event worth measuring.

The algorithm lives in `shared/spike_recurrence.py`. This script only supplies
the window and the thresholds, then writes one JSON record per session plus a
cross-day recurrence summary.

Usage:
    python build_spike_recurrence.py --window 09-10
    python build_spike_recurrence.py --window 11-12
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from shared.spike_recurrence import SpikeConfig, build, session_spikes  # noqa: E402

DB_PATH = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
INSTRUMENT = "NQ"

# Each window gets its own repository root and measured hour. The scan is the
# measured hour only: recurrence is a property of the hour under study.
WINDOWS = {
    "09-10": {"hour_start": "09:00:00", "hour_end": "10:00:00", "root": HERE.parent / "09-10am_open"},
    "11-12": {"hour_start": "11:00:00", "hour_end": "12:00:00", "root": HERE},
}

SPIKE_CFG = SpikeConfig(
    baseline_minutes=30,
    spike_ratio=1.3,
    tolerance_minutes=10,
    min_sessions=3,
)


def available_days(conn, start: str, end: str) -> list[date]:
    rows = conn.execute(
        "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min WHERE instrument = ? ORDER BY 1",
        [INSTRUMENT],
    ).fetchall()
    return [row[0] for row in rows]


def fetch_hour(conn, day: date, start: str, end: str) -> list[tuple]:
    """Bars in [start, end) -- HALF-OPEN.

    An inclusive `<= end` would also pull in the 12:00:00 bar and return 61
    rows for a one-minute hour, which fails the 60-bar coverage test on every
    session and silently produces an empty report.
    """
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument = ? AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [INSTRUMENT, f"{day.isoformat()} {start}", f"{day.isoformat()} {end}"],
    ).fetchall()


def run(window: str) -> dict[str, Any]:
    conf = WINDOWS[window]
    start, end = conf["hour_start"], conf["hour_end"]
    expected = 60
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        bars_by_session: dict[str, list[tuple]] = {}
        sessions: list[dict[str, Any]] = []
        for day in available_days(conn, start, end):
            rows = fetch_hour(conn, day, start, end)
            date_str = day.isoformat()
            complete = len(rows) == expected
            if complete:
                bars_by_session[date_str] = rows
            spikes = session_spikes(rows, SPIKE_CFG) if complete else []
            sessions.append({
                "session_date": date_str,
                "coverage": "COMPLETE" if complete else "MISSING",
                "observed_bars": len(rows),
                "spike_count": len(spikes),
                "spikes": spikes,
            })
    finally:
        conn.close()

    summary = build(bars_by_session, SPIKE_CFG)
    return {
        "schema": "miniend.spike_recurrence/1",
        "generated_at_utc": stamp,
        "instrument": INSTRUMENT,
        "time_basis": "UTC",
        "window": window,
        "window_utc": f"{start[:5]}-{end[:5]}",
        "resolution": "1min",
        "config": summary["config"],
        "summary": {
            "sessions_candidate": summary["sessions_candidate"],
            "sessions_with_data": summary["sessions_with_data"],
            "spikes_total": summary["spikes_total"],
            "recurring_windows": summary["recurring_windows"],
            "spikes_in_recurring_windows": summary["spikes_in_recurring_windows"],
            "spikes_dropped_as_non_recurring": summary["spikes_dropped_as_non_recurring"],
        },
        "recurring_windows": summary["windows"],
        "sessions": sessions,
        "interpretation_limits": [
            f"n={summary['sessions_with_data']} complete sessions; the recurrent-event gate is n>=30.",
            "Thresholds are first estimates and are not calibrated for this window.",
            "A recurring window is a CANDIDATE for investigation, not a proven event.",
            "An isolated spike is retained in the accounting but is not treated as a pattern.",
            "Clustering uses complete linkage, so a window's full spread never exceeds the tolerance.",
            "Nothing here is predictive.",
        ],
    }


def write(report: dict[str, Any]) -> list[Path]:
    root = WINDOWS[report["window"]]["root"] / "event_data" / "normalized" / "spike_recurrence"
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{report['window'].replace('-', '')}.json"
    path.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    return [path]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", required=True, choices=sorted(WINDOWS))
    args = parser.parse_args()
    report = run(args.window)
    for path in write(report):
        s = report["summary"]
        print(f"[recurrence {args.window}] sessions={s['sessions_with_data']} "
              f"spikes={s['spikes_total']} windows={s['recurring_windows']} "
              f"dropped={s['spikes_dropped_as_non_recurring']} -> {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
