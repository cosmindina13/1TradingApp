"""outcomes.py -- Phase 2 OUTCOMES evidence for the 09-10am section.

Three blocks per usable session, all measured on the same 1-min bar set:

  1. **Consumption** — calls `shared.consumption.detect_event7` UNCHANGED and
     takes its HELD / PARTIAL / FULL grade as-is. Thresholds stay in
     `shared/consumption.py` (NOTABLE_PCT=50.0, 100% cap); nothing here
     re-implements them.
  2. **Post-window resolution** — past 09:35: did the leg made in 09:00-09:35
     resolve back to the 09:00 open, extend past its own extreme, or chop?
  3. **Give-back timing** — when, and how far, the post-leg adverse extreme
     arrived relative to the leg extreme.

Writes ONLY evidence (never a report):
    findings/outcomes_0910.json                       (the roll-up, stays a file)
    DuckDB section_findings rows                      (one per usable session)

Per-session evidence goes through `core.store.write_finding`
(`section_id='09-10am_open'`, `tool='outcomes'`); there is no per-date JSON tree.

Population comes from `shared.population.usable_sessions` — never an inline
date range. Called as `module.main()` by run_section.py: no argparse, no
sys.argv. Read-only DuckDB.

Windows (minute-of-day UTC) are IMPORTED from `tools/consumption_0910.py` —
one owner for those literals, never mirrored here.
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

#: Evidence lives in `section_findings` (one row per tool/session); only the
#: roll-up stays a file.
SECTION_ID = "09-10am_open"
TOOL = "outcomes"
SOURCE_TOOL = "pipelines/outcomes.py"
TOOL_VERSION = "0910/1"

# `shared/` sits beside the section folders (scripts/shared).
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.consumption import FULL_PCT, NOTABLE_PCT, detect_event7  # noqa: E402
from shared.population import ROLLOVER_SESSIONS, usable_sessions  # noqa: E402

# `core.store` is the single writer for section_findings; core/ lives in scripts/.
SCRIPTS_ROOT = Path(__file__).resolve().parents[2]
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))
from core import store  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = Path(str(_paths.REPLAY_DB))
DB = DB_PATH  # run_section.check_consistency() imports this name
SECTION = Path(__file__).resolve().parent.parent
FINDINGS = SECTION / "findings" / "outcomes_0910.json"

SCHEMA = "miniend.outcomes_0910/1"
MODULE = "outcomes"

# --- windows: owned by tools/consumption_0910.py, imported not mirrored -----
sys.path.insert(0, str(SECTION / "tools"))
from consumption_0910 import (  # noqa: E402
    FETCH_HI, FETCH_LO, PRE_HI, PRE_LO, RES_HI, RES_LO,
    SCAN_HI, SCAN_LO, SEARCH_HI, SEARCH_LO,
)

PEAK_LO, PEAK_HI = 540, 575       # 09:00-09:35
POST_LO, POST_HI = 575, 630       # 09:35-10:30

#: an excursion smaller than this % of the 09:00 open is not a leg
NO_PEAK_MIN_PCT = 0.10

#: report-side labels for the consumption grades (owned by shared.consumption)
GRADES = ("HELD", "PARTIAL", "FULL")
RESOLUTION_LABELS = ("RESOLVED_DOWN", "RESOLVED_UP", "CHOPPED", "NO_PEAK")

WINDOW_NAMES = {
    "scan": (SCAN_LO, SCAN_HI),
    "search": (SEARCH_LO, SEARCH_HI),
    "pre": (PRE_LO, PRE_HI),
    "resolution": (RES_LO, RES_HI),
    "peak": (PEAK_LO, PEAK_HI),
    "post_window": (POST_LO, POST_HI),
}

BARS_FETCH_SQL = (
    "SELECT bucket, open, high, low, close, volume FROM bars_1min "
    "WHERE instrument='NQ' AND bucket >= ? AND bucket < ? ORDER BY bucket"
)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def hhmm(minute: int) -> str:
    """Minute-of-day -> 'HH:MM' (UTC, no conversion)."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def clock(ts: Any) -> str | None:
    """A datetime (or None) -> 'HH:MM' (UTC, no conversion)."""
    return None if ts is None else f"{ts.hour:02d}:{ts.minute:02d}"


def minute_of(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def _number(value: float | int | None) -> float | int | None:
    """Round a median for JSON: int when integral, else one decimal."""
    if value is None:
        return None
    if isinstance(value, int):
        return value
    if float(value).is_integer():
        return int(value)
    return round(float(value), 1)


def _median(values: list[Any]) -> float | int | None:
    kept = [v for v in values if v is not None]
    if not kept:
        return None
    return statistics.median(kept)


def window_utc() -> dict[str, list[str]]:
    return {name: [hhmm(lo), hhmm(hi)] for name, (lo, hi) in WINDOW_NAMES.items()}


def minute_windows() -> dict[str, list[int]]:
    return {name: [lo, hi] for name, (lo, hi) in WINDOW_NAMES.items()}


def coverage_block(observed: int) -> dict[str, Any]:
    expected = FETCH_HI - FETCH_LO
    if observed <= 0:
        status = "MISSING"
    elif observed < expected:
        status = "PARTIAL"
    elif observed == expected:
        status = "COMPLETE"
    else:
        status = "PARTIAL"
    return {"status": status, "observed_bars": observed,
            "expected_bars": expected}


# ---------------------------------------------------------------------------
# fetch
# ---------------------------------------------------------------------------
def fetch_bars(conn: duckdb.DuckDBPyConnection, day: str) -> list[tuple]:
    """1-min NQ bars 08:30-10:30 UTC, half-open [510, 630)."""
    return conn.execute(
        BARS_FETCH_SQL,
        [f"{day} {hhmm(FETCH_LO)}:00", f"{day} {hhmm(FETCH_HI)}:00"],
    ).fetchall()


# ---------------------------------------------------------------------------
# A. consumption (imported detector, unmodified)
# ---------------------------------------------------------------------------
def consumption_block(rec: dict[str, Any]) -> dict[str, Any]:
    event = rec.get("event") or {}
    wipe = rec.get("wipe") or {}
    section = rec.get("section") or {}
    graded = bool(rec.get("graded"))
    return {
        "status": rec.get("status"),
        "graded": graded,
        "wipe_pct": wipe.get("wipe_pct") if graded else None,
        "consumed_at_time": clock(wipe.get("consumed_at_time")) if graded else None,
        "move_pts": event.get("move_pts"),
        "direction": event.get("direction"),
        "start_time": clock(event.get("start_time")),
        "peak_time": clock(event.get("peak_time")),
        "pre_level_reached": section.get("reached") if graded else None,
    }


def run_consumption(bars: list[tuple], day: str) -> dict[str, Any]:
    if not bars:
        rec: dict[str, Any] = {"status": "NO_DATA", "graded": False}
    else:
        rec = detect_event7(
            bars,
            scan_lo=SCAN_LO, scan_hi=SCAN_HI,
            search_lo=SEARCH_LO, search_hi=SEARCH_HI,
            pre_lo=PRE_LO, pre_hi=PRE_HI,
            res_lo=RES_LO, res_hi=RES_HI,
        )
    block = consumption_block(rec)
    block["date"] = day
    return block


# ---------------------------------------------------------------------------
# B. post-window resolution past 09:35
# ---------------------------------------------------------------------------
def resolution_block(bars: list[tuple]) -> dict[str, Any]:
    """Algorithm B: origin -> 09:00 open; peak 09:00-09:35; resolve 09:35-10:30.

    Each post bar is tested in time order; within one bar the DOWN condition is
    tested first (matching the order the spec lists it), so a bar that satisfies
    both cannot silently become a tie.
    """
    peak_bars = [b for b in bars if PEAK_LO <= minute_of(b[0]) < PEAK_HI]
    post_bars = [b for b in bars if POST_LO <= minute_of(b[0]) <= POST_HI]
    origin_bar = next((b for b in bars if minute_of(b[0]) >= SCAN_LO), None)

    empty = {"label": "NO_DATA", "leg_direction": None, "origin_price": None,
             "extreme_price": None, "extreme_time": None,
             "resolved_time": None, "time_to_resolve_min": None}
    if origin_bar is None or not peak_bars:
        return dict(empty)

    origin = float(origin_bar[1])  # `open` of the first bar at/after 09:00
    high = max(float(b[2]) for b in peak_bars)
    low = min(float(b[3]) for b in peak_bars)
    excursion_up = high - origin
    excursion_down = origin - low

    if max(excursion_up, excursion_down) < (NO_PEAK_MIN_PCT / 100.0) * origin:
        return {"label": "NO_PEAK", "leg_direction": None,
                "origin_price": round(origin, 2), "extreme_price": None,
                "extreme_time": None, "resolved_time": None,
                "time_to_resolve_min": None}

    if excursion_up >= excursion_down:
        leg = "UP"
        extreme_price = max(float(b[2]) for b in peak_bars)
        extreme_bar = next(b for b in peak_bars if float(b[2]) == extreme_price)
    else:
        leg = "DOWN"
        extreme_price = min(float(b[3]) for b in peak_bars)
        extreme_bar = next(b for b in peak_bars if float(b[3]) == extreme_price)

    label, resolved_bar = "CHOPPED", None
    for bar in post_bars:
        close, bar_high, bar_low = float(bar[4]), float(bar[2]), float(bar[3])
        if leg == "UP":
            if close <= origin:
                label, resolved_bar = "RESOLVED_DOWN", bar
                break
            if bar_high > extreme_price:
                label, resolved_bar = "RESOLVED_UP", bar
                break
        else:
            if close >= origin:
                label, resolved_bar = "RESOLVED_UP", bar
                break
            if bar_low < extreme_price:
                label, resolved_bar = "RESOLVED_DOWN", bar
                break

    return {
        "label": label,
        "leg_direction": leg,
        "origin_price": round(origin, 2),
        "extreme_price": round(extreme_price, 2),
        "extreme_time": clock(extreme_bar[0]),
        "resolved_time": clock(resolved_bar[0]) if resolved_bar is not None else None,
        "time_to_resolve_min": (minute_of(resolved_bar[0]) - POST_LO
                                if resolved_bar is not None else None),
    }


# ---------------------------------------------------------------------------
# C. give-back timing
# ---------------------------------------------------------------------------
def giveback_block(bars: list[tuple], resolution: dict[str, Any]) -> dict[str, Any]:
    """Algorithm C: the adverse extreme after the leg, and when it landed."""
    empty = {"clock_utc": None, "lag_from_extreme_min": None,
             "giveback_pts": None, "giveback_pct_of_leg": None}
    if resolution.get("label") in {"NO_PEAK", "NO_DATA"}:
        return dict(empty)

    post_bars = [b for b in bars if POST_LO <= minute_of(b[0]) <= POST_HI]
    extreme_price = resolution.get("extreme_price")
    origin = resolution.get("origin_price")
    if not post_bars or extreme_price is None or origin is None:
        return dict(empty)

    leg = resolution["leg_direction"]
    if leg == "UP":
        giveback_price = min(float(b[3]) for b in post_bars)
        giveback_bar = next(b for b in post_bars if float(b[3]) == giveback_price)
    else:
        giveback_price = max(float(b[2]) for b in post_bars)
        giveback_bar = next(b for b in post_bars if float(b[2]) == giveback_price)

    points = abs(float(extreme_price) - giveback_price)
    leg_size = abs(float(extreme_price) - float(origin))
    giveback_minute = minute_of(giveback_bar[0])
    extreme_minute = _hhmm_to_minute(resolution.get("extreme_time"))
    return {
        "clock_utc": clock(giveback_bar[0]),
        "lag_from_extreme_min": (giveback_minute - extreme_minute
                                 if extreme_minute is not None else None),
        "giveback_pts": round(points, 2),
        "giveback_pct_of_leg": round(100.0 * points / leg_size, 1) if leg_size else None,
    }


# ---------------------------------------------------------------------------
# one session
# ---------------------------------------------------------------------------
def classify(bars: list[tuple], day: str) -> dict[str, Any]:
    consumption = run_consumption(bars, day)
    resolution = resolution_block(bars)
    giveback = giveback_block(bars, resolution)
    return {
        "schema": SCHEMA,
        "module": MODULE,
        "session_date": day,
        "instrument": "NQ",
        "time_basis": "UTC",
        "consumption": consumption,
        "resolution": resolution,
        "giveback": giveback,
        "coverage": coverage_block(len(bars)),
    }


# ---------------------------------------------------------------------------
# roll-up
# ---------------------------------------------------------------------------
def summarise(records: list[dict[str, Any]]) -> dict[str, Any]:
    graded = [r for r in records if r["consumption"]["graded"]]
    consumption_counts = Counter(r["consumption"]["status"] for r in graded)
    consumption = {
        "n_sessions": len(records),
        "n_graded": len(graded),
        "status_counts": {g: consumption_counts.get(g, 0) for g in GRADES},
        "ungraded": [{"date": r["session_date"],
                      "status": r["consumption"]["status"]}
                     for r in records if not r["consumption"]["graded"]],
    }

    resolution_counts = Counter(r["resolution"]["label"] for r in records)
    resolution = {
        "n_sessions": len(records),
        "status_counts": {label: resolution_counts.get(label, 0)
                          for label in RESOLUTION_LABELS},
        "n_timed": sum(1 for r in records
                       if r["resolution"]["time_to_resolve_min"] is not None),
        "median_time_to_resolve_min": _number(_median(
            [r["resolution"]["time_to_resolve_min"] for r in records])),
    }

    with_leg = [r for r in records if r["resolution"]["label"] not in
                {"NO_PEAK", "NO_DATA"}]
    med_clock_min = _median([_hhmm_to_minute(r["giveback"]["clock_utc"])
                             for r in with_leg])
    giveback = {
        "n_with_leg": len(with_leg),
        "median_clock_utc": (hhmm(int(float(med_clock_min) + 0.5))
                             if med_clock_min is not None else None),
        "median_lag_min": _number(_median(
            [r["giveback"]["lag_from_extreme_min"] for r in with_leg])),
    }
    return {"consumption": consumption, "resolution": resolution,
            "giveback": giveback}


def _hhmm_to_minute(stamp: str | None) -> int | None:
    if not stamp:
        return None
    hour, minute = stamp.split(":")
    return int(hour) * 60 + int(minute)


# ---------------------------------------------------------------------------
# entrypoint
# ---------------------------------------------------------------------------
def main() -> int:
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    conn = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        days, provenance = usable_sessions(conn, table="bars_1min")
        records = [classify(fetch_bars(conn, day), day) for day in days]
    finally:
        conn.close()

    rollup = {
        "schema": SCHEMA,
        "generated_at_utc": generated,
        "instrument": "NQ",
        "time_basis": "UTC",
        "windows_utc": window_utc(),
        "minute_windows": minute_windows(),
        "constants": {
            "no_peak_min_pct": NO_PEAK_MIN_PCT,
            "notable_pct": NOTABLE_PCT,
            "full_pct": FULL_PCT,
            "rollover_excluded": list(ROLLOVER_SESSIONS),
        },
        "population": {
            "n_sessions": len(days),
            "sessions": list(days),
            "all_dates_in_table": provenance.get("all_dates_in_table"),
        },
        "summary": summarise(records),
        "sessions": [
            {"date": r["session_date"],
             "consumption": r["consumption"],
             "resolution": r["resolution"],
             "giveback": r["giveback"]}
            for r in records
        ],
    }

    FINDINGS.parent.mkdir(parents=True, exist_ok=True)
    FINDINGS.write_text(json.dumps(rollup, indent=2, default=str) + "\n",
                        encoding="utf-8")

    import hashlib

    # One row per session in `section_findings` (no per-date JSON tree).
    def _config_hash(records: list[dict[str, Any]]) -> str:
        """sha256 over each record's config identity (same shape as build_event_data)."""
        blobs = sorted(
            json.dumps(
                {key: rec.get(key) for key in ("schema", "module", "session_date")},
                sort_keys=True,
                separators=(",", ":"),
                default=str,
            )
            for rec in records
        )
        return hashlib.sha256("|".join(blobs).encode("utf-8")).hexdigest()

    cfg_hash = _config_hash(records)
    derived_at = store.now_utc()
    for record in records:
        store.write_finding(
            SECTION_ID,
            TOOL,
            record["session_date"],
            record,
            cfg_hash,
            SOURCE_TOOL,
            TOOL_VERSION,
            derived_at,
        )

    # Gate: what we wrote must come back, one row per session.
    rows = store.read_rows("section_findings", section_id=SECTION_ID, tool=TOOL)
    assert len(rows) == len(records), (
        f"expected {len(records)} '{TOOL}' rows in section_findings, got {len(rows)}"
    )
    written = len(rows)

    s = rollup["summary"]
    print(f"outcomes: {len(records)} sessions -> {FINDINGS}")
    print(f"  consumption graded {s['consumption']['n_graded']}/{s['consumption']['n_sessions']}"
          f"  {s['consumption']['status_counts']}")
    print(f"  resolution {s['resolution']['status_counts']}"
          f"  n_timed {s['resolution']['n_timed']}"
          f"  median {s['resolution']['median_time_to_resolve_min']}")
    print(f"  giveback n_with_leg {s['giveback']['n_with_leg']}"
          f"  median clock {s['giveback']['median_clock_utc']}"
          f"  median lag {s['giveback']['median_lag_min']}")
    print(f"  section_findings: {written} rows (tool={TOOL}) -> section_findings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
