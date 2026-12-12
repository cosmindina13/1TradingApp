"""Reusable normalized-surge methodology (baseline 0%, peak 100%).

This module is a NORMALIZATION TOOL, not an event detector. It rescales an
arbitrary UTC window's move so any section can express drop and recovery as
percentages of that window's own range.

Typical use from another section:

    from shared.price_normalizer import normalize_surge, SURGE_DEFAULTS
    result = normalize_surge(rows, start_utc="10:20", end_utc="11:15",
                             min_range_ticks=SURGE_DEFAULTS["min_range_ticks"])

`rows` are OHLCV rows: (bucket, open, high, low, close, volume).

Reconstruction of the printed table:

    python utility_price_normalizer.py            # London default
    python utility_price_normalizer.py --start 10:20 --end 11:15
"""
from __future__ import annotations

import argparse
import json
import statistics
from datetime import datetime, time
from typing import Any, Iterable, Sequence

import duckdb
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)
TICK = 0.25

# The default window describes the London surge. Callers may override it.
SURGE_DEFAULTS: dict[str, Any] = {
    "name": "london_open_surge",
    "start_utc": "08:58",
    "end_utc": "09:15",
    "baseline_utc": "08:58",
    "min_range_ticks": 14.0,
    "instrument": "NQ",
    "time_basis": "UTC",
}


def _hhmm(value: str) -> time:
    hour, minute = value.split(":")[:2]
    return time(int(hour), int(minute))


def _clock(stamp: datetime, reference: datetime) -> time:
    return reference.replace(
        hour=stamp.hour, minute=stamp.minute, second=stamp.second, microsecond=0
    ).timetz().replace(tzinfo=None)


def normalize_surge(
    rows: Iterable[Sequence[Any]],
    *,
    start_utc: str = SURGE_DEFAULTS["start_utc"],
    end_utc: str = SURGE_DEFAULTS["end_utc"],
    baseline_utc: str | None = None,
    min_range_ticks: float = SURGE_DEFAULTS["min_range_ticks"],
    name: str = SURGE_DEFAULTS["name"],
) -> dict[str, Any]:
    """Rescale one window's move as baseline 0% and peak 100%.

    Returns a descriptive payload. `status` distinguishes a real no-signal
    window from a missing-data window so callers never conflate the two.
    """
    rows = list(rows)
    meta: dict[str, Any] = {
        "name": name,
        "start_utc": start_utc,
        "end_utc": end_utc,
        "baseline_utc": baseline_utc or start_utc,
        "min_range_ticks": min_range_ticks,
        "time_basis": "UTC",
        "tick_size": TICK,
    }
    if not rows:
        return {**meta, "status": "MISSING_DATA", "bar_count": 0, "reason": "no bars in window"}

    reference = rows[0][0]
    baseline_clock = _hhmm(meta["baseline_utc"])
    start_clock, end_clock = _hhmm(start_utc), _hhmm(end_utc)
    selected = [r for r in rows if start_clock <= _clock(r[0], reference) < end_clock]
    if len(selected) < 2:
        return {**meta, "status": "MISSING_DATA", "bar_count": len(selected), "reason": "insufficient bars in window"}

    baseline_row = next(
        (r for r in rows if _clock(r[0], reference) == baseline_clock), selected[0]
    )
    baseline = float(baseline_row[4])

    peak_row = max(selected, key=lambda r: float(r[2]))
    peak_high = float(peak_row[2])
    event_range = peak_high - baseline
    meta["bar_count"] = len(selected)

    if event_range <= 0:
        return {**meta, "status": "NO_SURGE", "baseline": round(baseline, 2),
                "reason": "peak did not exceed baseline"}
    if event_range < min_range_ticks * TICK:
        return {**meta, "status": "NO_SURGE", "baseline": round(baseline, 2),
                "peak_high": round(peak_high, 2),
                "event_range_ticks": round(event_range / TICK, 1),
                "reason": f"event range below min_range_ticks={min_range_ticks}"}

    after_peak = selected[selected.index(peak_row):]
    trough_row = min(after_peak, key=lambda r: float(r[3]))
    trough_low = float(trough_row[3])
    last_row = selected[-1]

    drop_amount = peak_high - trough_low
    recovery = (
        (float(last_row[4]) - trough_low) / drop_amount * 100 if drop_amount > 0 else 0.0
    )
    # A drop can exceed 100% of the event range when price moves back past the
    # baseline. Report that separately instead of pooling it with ordinary
    # retracement percentages, which otherwise produces misleading averages.
    drop_pct = drop_amount / event_range * 100
    broke_baseline = float(trough_row[3]) < baseline
    return {
        **meta,
        "status": "COMPLETE",
        "baseline": round(baseline, 2),
        "peak_ts": peak_row[0].strftime("%H:%M:%S"),
        "peak_high": round(peak_high, 2),
        "event_range_ticks": round(event_range / TICK, 1),
        "minutes_to_peak": round(
            (peak_row[0] - baseline_row[0]).total_seconds() / 60, 1
        ),
        "trough_ts": trough_row[0].strftime("%H:%M:%S"),
        "trough_low": round(trough_low, 2),
        "drop_pct_of_event": round(drop_pct, 1),
        "broke_below_baseline": broke_baseline,
        "last_close": round(float(last_row[4]), 2),
        "last_ts": last_row[0].strftime("%H:%M:%S"),
        "last_drop_pct_of_event": round(
            (peak_high - float(last_row[4])) / event_range * 100, 1
        ),
        "recovery_pct_of_drop": round(recovery, 1),
    }


def normalize_sessions(
    days: Iterable[Any],
    *,
    table: str = "bars_15sec",
    config: dict[str, Any] | None = None,
    db_path: str = DB_PATH,
) -> list[dict[str, Any]]:
    """Run normalize_surge across many session dates from a bar table."""
    config = {**SURGE_DEFAULTS, **(config or {})}
    connection = duckdb.connect(db_path, read_only=True)
    try:
        results: list[dict[str, Any]] = []
        for day in days:
            day_text = day.isoformat() if hasattr(day, "isoformat") else str(day)
            rows = connection.execute(
                f"SELECT bucket, open, high, low, close, volume FROM {table} "
                "WHERE instrument = ? AND bucket >= ? AND bucket < ? ORDER BY bucket",
                [
                    config["instrument"],
                    f"{day_text} {config['baseline_utc']}:00",
                    f"{day_text} {config['end_utc']}:00",
                ],
            ).fetchall()
            results.append(normalize_surge(rows, **{
                k: v for k, v in config.items()
                if k in {"start_utc", "end_utc", "baseline_utc", "min_range_ticks", "name"}
            }))
        return results
    finally:
        connection.close()


def available_days(table: str = "bars_15sec", instrument: str = "NQ",
                   db_path: str = DB_PATH) -> list[Any]:
    connection = duckdb.connect(db_path, read_only=True)
    try:
        return [
            row[0]
            for row in connection.execute(
                "SELECT DISTINCT CAST(bucket AS DATE) FROM " + table +
                " WHERE instrument = ? ORDER BY 1", [instrument]
            ).fetchall()
        ]
    finally:
        connection.close()


def summarize(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate descriptive statistics over normalized surge results."""
    valid = [r for r in results if r.get("status") == "COMPLETE"]
    if not valid:
        return {"complete_sessions": 0, "results": len(results)}
    def stats(key: str, rows: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        source = valid if rows is None else rows
        values = [float(r[key]) for r in source if key in r]
        if not values:
            return {"count": 0}
        return {
            "count": len(values),
            "mean": round(statistics.mean(values), 2),
            "median": round(statistics.median(values), 2),
            "min": round(min(values), 2),
            "max": round(max(values), 2),
        }
    return {
        "complete_sessions": len(valid),
        "no_signal_sessions": sum(1 for r in results if r.get("status") == "NO_SURGE"),
        "missing_sessions": sum(1 for r in results if r.get("status") == "MISSING_DATA"),
        "broke_below_baseline_sessions": sum(1 for r in valid if r.get("broke_below_baseline")),
        "event_range_ticks": stats("event_range_ticks"),
        "minutes_to_peak": stats("minutes_to_peak"),
        # Restricts the pooled average to sessions that retraced but did not
        # break the baseline; a >100% drop would otherwise dominate the mean.
        "drop_pct_within_range": stats(
            "drop_pct_of_event", [r for r in valid if not r.get("broke_below_baseline")]
        ),
        "last_drop_pct_within_range": stats(
            "last_drop_pct_of_event", [r for r in valid if not r.get("broke_below_baseline")]
        ),
        "recovery_pct_of_drop": stats("recovery_pct_of_drop"),
    }


def _print_table(results: list[dict[str, Any]]) -> None:
    print(f"{'date':12} {'base':>10} {'peak':>10} {'rng':>7} {'min':>6} {'trough':>10} {'drop%':>7} {'recov%':>8}")
    print("-" * 74)
    for r in results:
        if r.get("status") != "COMPLETE":
            print(f"{r.get('name', '?'):12} {r.get('status', 'UNKNOWN')} — {r.get('reason', '')}")
            continue
        print(f"{r.get('session', ''):12} {r['baseline']:>10.2f} {r['peak_high']:>10.2f} "
              f"{r['event_range_ticks']:>7.1f} {r['minutes_to_peak']:>6.1f} {r['trough_low']:>10.2f} "
              f"{r['drop_pct_of_event']:>7.1f} {r['recovery_pct_of_drop']:>8.1f}")
    print()
    print(json.dumps(summarize(results), indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalized surge report (reusable tool)")
    parser.add_argument("--start", default=SURGE_DEFAULTS["start_utc"], help="Window start HH:MM UTC")
    parser.add_argument("--end", default=SURGE_DEFAULTS["end_utc"], help="Window end HH:MM UTC (exclusive)")
    parser.add_argument("--baseline", default=None, help="Baseline HH:MM UTC; defaults to start")
    parser.add_argument("--min-range", type=float, default=SURGE_DEFAULTS["min_range_ticks"], help="Minimum event range in ticks")
    parser.add_argument("--table", default="bars_15sec", help="Bar table, e.g. bars_15sec or bars_1min")
    parser.add_argument("--instrument", default="NQ")
    parser.add_argument("--date", default=None, help="Single session YYYY-MM-DD")
    parser.add_argument("--all-dates", action="store_true", help="All available dates")
    parser.add_argument("--json", action="store_true", help="Write JSON summary to stdout")
    args = parser.parse_args()
    config = {
        "start_utc": args.start, "end_utc": args.end,
        "baseline_utc": args.baseline or args.start,
        "min_range_ticks": args.min_range,
        "table": args.table, "instrument": args.instrument,
        "name": f"surge_{args.start.replace(':','')}_{args.end.replace(':','')}",
    }
    if args.date:
        days = [datetime.strptime(args.date, "%Y-%m-%d").date()]
    elif args.all_dates:
        days = available_days(args.table, args.instrument)
    else:
        days = available_days(args.table, args.instrument)
    results = normalize_sessions(days, table=args.table, config=config)
    for day, result in zip(days, results):
        result["session"] = day.isoformat()
    if args.json:
        print(json.dumps({"config": config, "summary": summarize(results), "results": results}, indent=2))
    else:
        _print_table(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
