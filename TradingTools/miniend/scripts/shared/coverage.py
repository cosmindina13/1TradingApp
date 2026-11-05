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
