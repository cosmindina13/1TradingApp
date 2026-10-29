"""Cross-day volume-spike recurrence for the 09-10am window.

WHY THIS FILE EXISTS NOW
-------------------------
`run_section.py` used to build this stage by reaching ACROSS SECTIONS:

    load_stage(HERE.parent / "11-12am_open" / "build_spike_recurrence.py")

That file no longer exists, and because the call was wrapped in try/except
the failure printed a `[warn]` and the build continued. The consequences were
twofold and both were silent:

  1. the spike-recurrence evidence stopped being REGENERATED, so
     `event_data/normalized/spike_recurrence/0910.json` froze at
     2026-09-25 and the report kept quoting those numbers;
  2. `--check` only verified the file EXISTED, so a stale artifact passed as
     current evidence.

A stage that cannot be rebuilt is not evidence. This module restores the
stage inside its owning section, writes the same schema, and reports its own
population so the numbers can be tied to a session list.

It uses `shared/spopulation.py`, so the denominator is the canonical 17
usable sessions and cannot drift back to a hardcoded date range.

    python build_spike_recurrence.py [--window 09-10]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, time, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SECTION = HERE.parent
sys.path.insert(0, str(SECTION.parent))

import duckdb

from shared.population import usable_sessions
from shared.spike_recurrence import SpikeConfig, build

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
REPOSITORY = SECTION / "event_data" / "normalized"
WINDOW = "09-10"
WINDOW_UTC = "09:00-10:00"
LO, HI = time(9, 0), time(10, 0)


def load_config() -> SpikeConfig:
    """The config the frozen 0910.json was built with. Changing any of these
    changes every number in the report, so they are stated, not defaulted
    silently."""
    return SpikeConfig(baseline_minutes=30, spike_ratio=1.3,
                       tolerance_minutes=10, min_sessions=3)


def fetch(conn, day: str) -> list[tuple]:
    """One minute of context BEFORE the window, so the 30-minute trailing
    baseline at 09:00 has real data instead of striding dead air."""
    return conn.execute(
        "select bucket, open, high, low, close, volume from bars_1min "
        "where instrument='NQ' and cast(bucket as date)=? "
        "and cast(bucket as time)>=? and cast(bucket as time)<? "
        "order by bucket",
        [day, time(8, 0), HI]).fetchall()


def run(window: str = WINDOW) -> dict[str, Any]:
    conn = duckdb.connect(DB, read_only=True)
    try:
        days, prov = usable_sessions(conn, "bars_1min")
        cfg = load_config()
        bars_by_session: dict[str, list] = {}
        for d in days:
            rows = fetch(conn, d)
            if rows:
                bars_by_session[d] = rows
        result = build(bars_by_session, cfg)
    finally:
        conn.close()

    # shared/spike_recurrence.build() returns these counters at the TOP LEVEL
    # and names the window list `windows` -- not `summary` and not
    # `recurring_windows`. Guessing the shape produced an empty record and a
    # KeyError in the composer, which is exactly the failure this project
    # already has a written rule about.
    payload = {
        "schema": "miniend.spike_recurrence/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "instrument": "NQ",
        "time_basis": "UTC",
        "window": window,
        "window_utc": WINDOW_UTC,
        "resolution": "1min",
        "config": {
            "baseline_minutes": cfg.baseline_minutes,
            "spike_ratio": cfg.spike_ratio,
            "tolerance_minutes": cfg.tolerance_minutes,
            "min_sessions": cfg.min_sessions,
        },
        "population": prov,
        "summary": {
            "sessions_candidate": result["sessions_candidate"],
            "sessions_with_data": result["sessions_with_data"],
            "spikes_total": result["spikes_total"],
            "recurring_windows": result["recurring_windows"],
            "spikes_in_recurring_windows": result["spikes_in_recurring_windows"],
            "spikes_dropped_as_non_recurring":
                result["spikes_dropped_as_non_recurring"],
        },
        "recurring_windows": result["windows"],
        "note": "rebuilt by 09-10am_open/build_spike_recurrence.py; "
                "population from shared/population.py",
    }
    return payload


def write(payload: dict[str, Any]) -> Path:
    out = REPOSITORY / "spike_recurrence" / "0910.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, default=str),
                   encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--window", default=WINDOW)
    a = ap.parse_args()
    payload = run(a.window)
    out = write(payload)
    s = payload["summary"]
    print(f"spike recurrence {a.window}: sessions {s.get('sessions_with_data')}"
          f"  spikes {s.get('spikes_total')}"
          f"  recurring {s.get('recurring_windows')}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
