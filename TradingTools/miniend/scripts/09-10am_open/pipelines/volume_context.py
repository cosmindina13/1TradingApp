"""volume_context.py — the 09–10am volume stage, one owner for three blocks.

MERGED FROM (V2 Phase C1): `analyze_context_diagnostics.py` +
`build_spike_recurrence.py`. One stage, two evidence files, zero behaviour change:

  1. **30-min regime ratio** — read straight off the global
     `market_features_30m` / `market_regime_baselines_30m` tables through
     `shared/volume.py`. This section no longer re-derives the division, and
     `baseline_count` stays `None` (not `0`) when a session has no baseline.
  2. **1-min contiguous spike episodes** — the denominator is the mean of the
     PRECEDING 30 minutes WITHIN the same session, from raw `bars_1min`. No
     global layer materialises that quantity, so this is a LOCAL loop, kept.
  3. **Cross-day recurrence** — `shared/spike_recurrence.py` with the stated
     config, plus a population stamp so the denominators cannot drift back to
     a hardcoded date range.

`SPIKE_RATIO = 1.3` STAYS caller-side: it is this section's review boundary,
never a shared threshold, and it is never moved into `shared/`.

Outputs (unchanged paths, unchanged bytes):
    event_data/context_diagnostics.json
    event_data/normalized/spike_recurrence/0910.json

    python volume_context.py [--window 09-10]
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Any

import duckdb

# `shared/` sits beside the section folders. Resolved from this file so the
# stage works both under run_section.py and when called directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared import volume as _shared_volume  # noqa: E402
from shared.population import usable_sessions  # noqa: E402
from shared.spike_recurrence import SpikeConfig, build  # noqa: E402

DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
DB = DB_PATH  # run_section.check_consistency() imports this name
SECTION = Path(__file__).resolve().parent.parent
REPOSITORY = SECTION / "event_data"
NORMALIZED = REPOSITORY / "normalized"
FEATURE_VERSION = "market_features_30m/1"
BASELINE_VERSION = "market_regime_baselines_30m/1"
SPIKE_RATIO = 1.3
WINDOWS = ((date(2000, 1, 1), "09:00:00", "09:30:00"), (date(2000, 1, 1), "09:30:00", "10:00:00"))

# Cross-day recurrence constants (were build_spike_recurrence.py's).
WINDOW = "09-10"
WINDOW_UTC = "09:00-10:00"
LO, HI = time(9, 0), time(10, 0)


# ---------------------------------------------------------------------------
# 1 + 2 — context diagnostics (30-min regime ratio, 1-min episodes, 15-sec overlay)
# ---------------------------------------------------------------------------
def direction(value: float) -> str:
    return "UP" if value > 0 else "DOWN" if value < 0 else "FLAT"


def day_move(conn: duckdb.DuckDBPyConnection, day: date) -> dict[str, Any]:
    row = conn.execute(
        "SELECT MIN(open) FILTER (WHERE CAST(bucket AS TIME) >= TIME '09:00:00' AND CAST(bucket AS TIME) < TIME '10:00:00'), "
        "MAX(close) FILTER (WHERE CAST(bucket AS TIME) >= TIME '09:00:00' AND CAST(bucket AS TIME) < TIME '10:00:00') "
        "FROM bars_1min WHERE instrument='NQ' AND CAST(bucket AS DATE)=?",
        [day],
    ).fetchone()
    # Close-minus-open requires ordered first/last values; query directly.
    values = conn.execute(
        "SELECT open, close FROM bars_1min WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
        "AND CAST(bucket AS TIME) >= TIME '09:00:00' AND CAST(bucket AS TIME) < TIME '10:00:00' ORDER BY bucket",
        [day],
    ).fetchall()
    if not values:
        return {"session_date": day.isoformat(), "status": "MISSING", "net_points": None, "direction": "MISSING"}
    net = float(values[-1][1] - values[0][0])
    return {"session_date": day.isoformat(), "status": "COMPLETE", "net_points": round(net, 2), "direction": direction(net)}


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    def ranks(values: list[float]) -> list[float]:
        order = sorted(range(len(values)), key=lambda i: values[i])
        result = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i + 1
            while j < len(order) and values[order[j]] == values[order[i]]:
                j += 1
            rank = (i + 1 + j) / 2
            for k in range(i, j): result[order[k]] = rank
            i = j
        return result
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    numerator = sum((x - mx) * (y - my) for x, y in zip(rx, ry))
    denominator = math.sqrt(sum((x - mx) ** 2 for x in rx) * sum((y - my) ** 2 for y in ry))
    return round(numerator / denominator, 4) if denominator else None


def structure_records(repository: Path) -> dict[str, dict[str, Any]]:
    result = {}
    for path in (repository / "normalized" / "0915_1000").glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("coverage", {}).get("status") == "COMPLETE":
            result[record["session_date"]] = record
    return result


def run(repository: Path = REPOSITORY, db_path: Path = DB_PATH) -> dict[str, Any]:
    """The context-diagnostics record (was analyze_context_diagnostics.run)."""
    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        days = [row[0] for row in conn.execute("SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min WHERE instrument='NQ' ORDER BY 1").fetchall()]
        moves = {day: day_move(conn, day) for day in days}
        baselines = {(row[0].isoformat(), row[1].isoformat()): row for row in conn.execute(
            "SELECT window_start_utc, window_end_utc, mean_volume, median_volume, session_count "
            "FROM market_regime_baselines_30m WHERE instrument='NQ' AND baseline_version=?",
            [BASELINE_VERSION],
        ).fetchall()}
        volume_rows = conn.execute(
            "SELECT session_date, CAST(window_start_utc AS TIME), CAST(window_end_utc AS TIME), volume_average "
            "FROM market_features_30m WHERE instrument='NQ' AND feature_version=? ORDER BY session_date, window_start_utc",
            [FEATURE_VERSION],
        ).fetchall()
        overlay = fifteen_second_overlay(conn, days)
        spikes = one_minute_spikes(conn, days)
    finally:
        conn.close()
    volume = []
    for day, start, end, average in volume_rows:
        if start.isoformat() not in {"09:00:00", "09:30:00"}:
            continue
        baseline = baselines.get((start.isoformat(), end.isoformat()))
        # The ratio arithmetic belongs to shared/volume.py -- this section reads
        # the same market_features_30m / market_regime_baselines_30m rows it always
        # did, but no longer re-derives the division itself.
        scored = _shared_volume.score_session_against_prior_baseline(
            {"session_date": day.isoformat(),
             "regimes": {start.isoformat(): {"volume_average": average,
                                             "coverage_status": "COMPLETE"}}},
            {start.isoformat(): {"count": baseline[4], "mean": baseline[2],
                                 "median": baseline[3]}} if baseline else {},
        )["regimes"][start.isoformat()]
        ratio = scored["mean_ratio"]
        # SPIKE_RATIO stays caller-side: it is this section's review boundary, not
        # a shared threshold. baseline_count stays None on a missing baseline --
        # shared/volume.py reports 0 there, and this report has always emitted None.
        volume.append({"session_date": day.isoformat(), "window_start_utc": start.isoformat(), "window_end_utc": end.isoformat(), "volume_average": average, "baseline_mean": scored["baseline_mean"], "baseline_median": scored["baseline_median"], "baseline_count": baseline[4] if baseline else None, "baseline_ratio": round(ratio, 4) if ratio is not None else None, "high_volume_candidate": bool(ratio is not None and ratio >= SPIKE_RATIO)})
    structures = structure_records(repository)
    associations = []
    for index, day in enumerate(days):
        record = structures.get(day.isoformat())
        if not record or index == 0:
            continue
        previous = moves[days[index - 1]]
        current = moves[day]
        if previous["status"] != "COMPLETE" or current["status"] != "COMPLETE":
            continue
        associations.append({"session_date": day.isoformat(), "previous_available_date": previous["session_date"], "previous_direction": previous["direction"], "current_direction": current["direction"], "pattern": record.get("labels", {}).get("pattern")})
    table = Counter((a["previous_direction"], a["current_direction"], a["pattern"]) for a in associations)
    numeric = [(a["previous_direction"], a["current_direction"], a["pattern"], float(a["previous_direction"] == "UP") - float(a["previous_direction"] == "DOWN"), float(a["current_direction"] == "UP") - float(a["current_direction"] == "DOWN")) for a in associations]
    return {"schema": "miniend.09_10_context/1", "spike_ratio_boundary": SPIKE_RATIO, "volume_windows": volume, "volume_summary": {w: {"mean_ratio": round(statistics.mean([r["baseline_ratio"] for r in volume if r["window_start_utc"] == w and r["baseline_ratio"] is not None]), 4), "high_volume_candidate_sessions": sum(r["high_volume_candidate"] for r in volume if r["window_start_utc"] == w)} for w in ("09:00:00", "09:30:00")}, "prior_day_associations": associations, "association_table": [{"previous_direction": k[0], "current_direction": k[1], "pattern": k[2], "count": v} for k, v in sorted(table.items())], "association_spearman": {"previous_vs_current": spearman([x[3] for x in numeric], [x[4] for x in numeric]) if numeric else None, "previous_up_vs_pattern_A": spearman([x[3] for x in numeric], [float(x[2] == "A_TREND_CONTINUATION") for x in numeric]) if numeric else None}, "fifteen_second_overlay": overlay, "one_minute_spikes": spikes, "limitations": ["17 complete pattern sessions is a small descriptive sample.", "Previous direction uses the immediately previous available replay session.", "Association and correlation are not predictive probability.", "1.3x is a visible candidate boundary for review, not a tuned filter."]}


def one_minute_spikes(conn: duckdb.DuckDBPyConnection, days: list[date]) -> list[dict[str, Any]]:
    """Find contiguous 1-minute volume episodes above 1.3x the preceding 30-minute mean."""
    episodes: list[dict[str, Any]] = []
    for day in days:
        rows = conn.execute(
            "SELECT bucket, volume FROM bars_1min WHERE instrument='NQ' "
            "AND CAST(bucket AS DATE)=? AND CAST(bucket AS TIME) >= TIME '09:00:00' "
            "AND CAST(bucket AS TIME) < TIME '10:00:00' ORDER BY bucket", [day]
        ).fetchall()
        volumes = [float(row[1] or 0) for row in rows]
        i = 0
        while i < len(rows):
            prior = volumes[max(0, i - 30):i]
            baseline = sum(prior) / len(prior) if prior else 0
            if not baseline or volumes[i] < baseline * SPIKE_RATIO:
                i += 1
                continue
            start = i
            while i + 1 < len(rows) and volumes[i + 1] >= baseline * SPIKE_RATIO:
                i += 1
            end = i
            episodes.append({
                "session_date": day.isoformat(),
                "start_utc": rows[start][0].isoformat(),
                "end_utc": rows[end][0].isoformat(),
                "duration_minutes": end - start + 1,
                "baseline_average_volume": round(baseline, 2),
                "peak_volume": max(volumes[start:end + 1]),
                "mean_episode_volume": round(sum(volumes[start:end + 1]) / (end - start + 1), 2),
            })
            i += 1
    return episodes


def fifteen_second_overlay(conn: duckdb.DuckDBPyConnection, days: list[date]) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT CAST(bucket AS DATE), COUNT(*), SUM(volume), AVG(volume), MIN(bucket), MAX(bucket) "
        "FROM bars_15sec WHERE instrument='NQ' AND CAST(bucket AS TIME) >= TIME '09:00:00' "
        "AND CAST(bucket AS TIME) < TIME '10:00:00' GROUP BY 1 ORDER BY 1"
    ).fetchall()
    by_day = {row[0]: {"session_date": row[0].isoformat(), "bar_count": row[1], "volume_total": row[2], "volume_average": row[3], "start_utc": row[4], "end_utc": row[5], "status": "COMPLETE" if row[1] == 40 else "PARTIAL"} for row in rows}
    return {"resolution": "15sec", "window_utc": ["09:00", "10:00"], "expected_bars": 40, "candidate_dates": len(days), "covered_dates": len(by_day), "sessions": [by_day.get(day) for day in days], "note": "Coverage/context only. It is not mixed into 1-minute detector labels or thresholds."}


def write_context(result: dict[str, Any], output: Path | None = None) -> Path:
    out = output or (REPOSITORY / "context_diagnostics.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, default=str) + "\n", encoding="utf-8")
    return out


# ---------------------------------------------------------------------------
# 3 — cross-day spike recurrence (was build_spike_recurrence.py)
# ---------------------------------------------------------------------------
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


def recurrence(window: str = WINDOW) -> dict[str, Any]:
    """The cross-day recurrence record (was build_spike_recurrence.run)."""
    conn = duckdb.connect(str(DB), read_only=True)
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
        "note": "rebuilt by 09-10am_open/pipelines/volume_context.py; "
                "population from shared/population.py",
    }
    return payload


def write_recurrence(payload: dict[str, Any]) -> Path:
    out = NORMALIZED / "spike_recurrence" / "0910.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, default=str),
                   encoding="utf-8")
    return out


# ---------------------------------------------------------------------------
# entrypoint
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", default=WINDOW)
    parser.add_argument("--output", type=Path, default=REPOSITORY / "context_diagnostics.json")
    args = parser.parse_args()
    out = write_context(run(), args.output)
    print(out)
    payload = recurrence(args.window)
    rec_out = write_recurrence(payload)
    s = payload["summary"]
    print(f"spike recurrence {args.window}: sessions {s.get('sessions_with_data')}"
          f"  spikes {s.get('spikes_total')}"
          f"  recurring {s.get('recurring_windows')}")
    print(f"wrote {rec_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
