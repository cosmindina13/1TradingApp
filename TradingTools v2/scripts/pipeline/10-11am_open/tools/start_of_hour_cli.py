"""start_of_hour_cli.py — Start-of-hour measurement at the 10:00 anchor.

Wraps shared/start_of_hour.measure_ladder for the 10:00 UTC anchor, using the
declared anchor in shared/anchors.py. One record per session: padding (pre-window
load), event (largest directional run at/after the anchor, sized not clocked),
coin flip (event bar direction vs volume), aftermath (consumption of the event's
own move), published as a tolerance ladder 0 / 2 / 4 minutes.

A signal that exists at one tolerance rung and not another is a STRONG but
INFREQUENT event — the ladder is published side by side, never collapsed.

Population: shared.population.usable_sessions -- 17 sessions (07-31 / 08-05 /
08-11 are overnight-rollover days: excluded, never "missing").
Status: shared/anchors.ANCHORS["10:00"] is "ported-unvalidated"; this run is the
validation pass. shared/start_of_hour.py is clock-free by construction and is
NOT a replacement for tools/event_phase_classifier.py (leg detector, fixed
windows, priority suppression) -- they answer different questions.

USAGE:
    python tools/start_of_hour_cli.py --all-dates
    python tools/start_of_hour_cli.py --date 2026-08-04
    python tools/start_of_hour_cli.py --all-dates --json-only
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path

# Population is owned by shared/population.py -- do NOT inline a date range here.
import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[2]))
from shared.population import usable_sessions  # noqa: E402
from shared.anchors import ANCHORS  # noqa: E402
from shared.start_of_hour import measure_ladder  # noqa: E402
import duckdb
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)
OUTPUT_DIR = str(_pl.Path(__file__).resolve().parents[1] / "findings")

ANCHOR_HHMM = "10:00"
# Fetch wide enough to cover pre-padding (09:45-10:00), the anchor, the search
# window and the aftermath including resolution_extra_minutes (to 11:35).
FETCH_START = time(9, 40, 0)
FETCH_END = time(11, 35, 0)


def clock_of(value: str) -> str:
    """Normalise `HH:MM` / `HH:MM:SS` to a DB-comparable `HH:MM:SS`."""
    parts = value.strip().split(":")
    if len(parts) == 2:
        return f"{parts[0]}:{parts[1]}:00"
    if len(parts) == 3:
        return value.strip()
    raise ValueError(f"clock must be HH:MM or HH:MM:SS, got {value!r}")


def get_all_dates(conn: duckdb.DuckDBPyConnection) -> list[date]:
    days, _prov = usable_sessions(conn, table="bars_1min")
    return [date.fromisoformat(d) if isinstance(d, str) else d for d in days]


def fetch_bars(conn, day: date) -> list[tuple]:
    """1-min bars for one session, 09:40-11:35 UTC, ordered."""
    rows = conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
        [f"{day.isoformat()} {FETCH_START.isoformat()}",
         f"{day.isoformat()} {FETCH_END.isoformat()}"],
    ).fetchall()
    return rows


def measure_session(conn, day: date, cfg) -> dict:
    bars = fetch_bars(conn, day)
    if not bars:
        return {
            "date": day.isoformat(),
            "has_data": False,
            "status": "NO_BARS",
            "anchor": ANCHOR_HHMM,
            "note": "no bars in fetch window",
        }
    ladder = measure_ladder(bars, cfg)
    return {
        "date": day.isoformat(),
        "has_data": True,
        "status": "OK",
        "anchor": ANCHOR_HHMM,
        "cfg": cfg.as_dict(),
        "ladder": ladder["ladder"],
    }


def build_aggregate(session_results: list[dict], cfg) -> dict:
    total = len(session_results)
    complete = sum(1 for r in session_results if r.get("status") == "OK")
    no_bars = sum(1 for r in session_results if r.get("status") == "NO_BARS")
    # Aggregate the COMPLETE ladder (tolerance 0) across sessions.
    events_complete = 0
    directions = {"UP": 0, "DOWN": 0, "FLAT": 0}
    grades = {"HELD": 0, "PARTIAL": 0, "FULL": 0}
    for r in session_results:
        if r.get("status") != "OK":
            continue
        ladder = r.get("ladder") or []
        rung0 = next((x for x in ladder if x.get("anchor_tolerance_minutes") == 0), None)
        if not rung0:
            continue
        res = rung0.get("result") or {}
        ev = res.get("event") or {}
        if ev.get("status") == "COMPLETE":
            events_complete += 1
            d = ev.get("direction")
            if d in directions:
                directions[d] += 1
        aft = res.get("aftermath") or {}
        g = aft.get("consumption_grade")
        if g in grades:
            grades[g] += 1
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "anchor": ANCHOR_HHMM,
        "anchor_minute": ANCHORS[ANCHOR_HHMM].anchor_minute,
        "window": {
            "pre_lo": cfg.pre_lo,
            "pre_hi": cfg.pre_hi,
            "search_lo": cfg.search_lo,
            "search_hi": cfg.search_hi,
            "resolution_hi": cfg.resolution_hi,
        },
        "population": {
            "n_sessions": total,
            "dates": sorted(r["date"] for r in session_results if r.get("has_data")),
            "excluded_rollover": ["2026-07-31", "2026-08-05", "2026-08-11"],
        },
        "ladder_minutes": [0, 2, 4],
        "sessions": {r["date"]: r for r in session_results},
        "summary": {
            "complete_sessions": complete,
            "no_bars_sessions": no_bars,
            "events_at_tolerance_0": events_complete,
            "event_direction_split": directions,
            "consumption_grades": grades,
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="10:00 start-of-hour measurement")
    ap.add_argument("--date", help="single session, YYYY-MM-DD")
    ap.add_argument("--all-dates", action="store_true", help="all usable sessions")
    ap.add_argument("--json-only", action="store_true", help="suppress console output")
    a = ap.parse_args()

    if a.date and a.all_dates:
        ap.error("--date and --all-dates are mutually exclusive")

    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        cfg = ANCHORS[ANCHOR_HHMM]
        if a.date:
            days = [date.fromisoformat(a.date)]
        else:
            days = get_all_dates(conn)
        results = [measure_session(conn, d, cfg) for d in days]
    finally:
        conn.close()

    aggregate = build_aggregate(results, cfg)

    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    agg_path = Path(OUTPUT_DIR) / "start_of_hour_all.json"
    agg_path.write_text(
        json.dumps(aggregate, indent=2, default=str), encoding="utf-8"
    )
    for r in results:
        if not r.get("has_data"):
            continue
        (Path(OUTPUT_DIR) / f"start_of_hour_{r['date']}.json").write_text(
            json.dumps(r, indent=2, default=str), encoding="utf-8"
        )

    if not a.json_only:
        s = aggregate["summary"]
        print(f"[start_of_hour] anchor {ANCHOR_HHMM} UTC")
        print(f"  sessions measured: {aggregate['population']['n_sessions']}")
        print(f"  complete: {s['complete_sessions']}, no bars: {s['no_bars_sessions']}")
        print(f"  events at tolerance 0: {s['events_at_tolerance_0']}")
        print(f"  direction split: {s['event_direction_split']}")
        print(f"  consumption grades: {s['consumption_grades']}")
        print(f"[start_of_hour] wrote {agg_path} + per-session JSON")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
