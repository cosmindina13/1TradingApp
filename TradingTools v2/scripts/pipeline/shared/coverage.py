"""Shared half-open UTC coverage helpers."""
from __future__ import annotations
from datetime import date, datetime, time, timedelta
from typing import Any, Iterable

def expected_timestamps(day: date, start: time, end: time) -> list[datetime]:
    out=[]; cur=datetime.combine(day,start); stop=datetime.combine(day,end)
    while cur < stop: out.append(cur); cur += timedelta(minutes=1)
    return out

def coverage(rows: Iterable[tuple[Any, ...]], day: date, start: time, end: time, expected_bars: int | None = None) -> dict[str, Any]:
    stamps=[r[0] for r in rows]; expected=expected_timestamps(day,start,end); missing=[x for x in expected if x not in set(stamps)]; dup=max(0,len(stamps)-len(set(stamps))); exp=expected_bars if expected_bars is not None else len(expected)
    return {"status":"COMPLETE" if not missing and not dup and len(rows)==exp else ("MISSING" if not rows else "PARTIAL"),"expected_bars":exp,"observed_bars":len(rows),"missing_bars":len(missing),"duplicate_bars":dup,"missing_timestamps":[x.isoformat() for x in missing]}

def coverage_from_counts(observed: int, expected: int, status: str) -> dict[str, Any]:
    """Count-based coverage summary; caller decides `status`, timestamps are not tracked."""
    return {
        "status": status,
        "expected_bars": expected,
        "observed_bars": observed,
        "missing_bars": max(0, expected - observed),
        "duplicate_bars": 0,
    }


def coverage_for_rows(
    rows: Iterable[tuple[Any, ...]],
    segment: str,
    day: date,
    windows: dict[str, Any],
    *,
    include_window_bounds: bool = False,
) -> dict[str, Any]:
    """Segment coverage dict driven by a caller-owned `windows` table.

    ``windows[segment]`` is either ``(start, end, expected_bars)`` or a mapping with
    ``start`` / ``end`` / ``expected_bars`` keys, so each section keeps its own window
    definitions while the measurement lives here. ``include_window_bounds`` adds the
    window clock bounds and the first/last observed timestamps.
    """
    spec = windows[segment]
    if isinstance(spec, dict):
        start, end, expected_bars = spec["start"], spec["end"], spec["expected_bars"]
    else:
        start, end, expected_bars = spec[0], spec[1], spec[2]
    observed = sorted(rows, key=lambda row: row[0])
    stamps = [row[0] for row in observed]
    expected = expected_timestamps(day, start, end)
    observed_set = set(stamps)
    missing = [stamp for stamp in expected if stamp not in observed_set]
    duplicates = max(0, len(stamps) - len(observed_set))
    out: dict[str, Any] = {"segment": segment, "date": day.isoformat()}
    if include_window_bounds:
        out["window_start_utc"] = datetime.combine(day, start).isoformat()
        out["window_end_utc_exclusive"] = datetime.combine(day, end).isoformat()
    out["expected_bars"] = expected_bars
    out["observed_bars"] = len(observed)
    out["missing_bars"] = len(missing)
    out["duplicate_bars"] = duplicates
    out["missing_timestamps"] = [stamp.isoformat() for stamp in missing]
    if include_window_bounds:
        out["first_timestamp_utc"] = stamps[0].isoformat() if stamps else None
        out["last_timestamp_utc"] = stamps[-1].isoformat() if stamps else None
    out["complete"] = not missing and duplicates == 0 and len(observed) == expected_bars
    return out


def bind_coverage(windows: dict[str, Any], *, include_window_bounds: bool = False):
    """Return ``coverage_for_rows(rows, segment, day)`` bound to `windows`."""

    def report(rows: Iterable[tuple[Any, ...]], segment: str, day: date) -> dict[str, Any]:
        return coverage_for_rows(rows, segment, day, windows, include_window_bounds=include_window_bounds)

    return report
