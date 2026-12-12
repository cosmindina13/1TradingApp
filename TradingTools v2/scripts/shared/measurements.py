"""Small shared measurement primitives; event thresholds remain caller-owned.

Three families live here, and nothing else does:

    segment math      segment_metrics / ticks_to_points / points_to_ticks
    distribution      summary_stats / format_stats / dominant_label
    leg sizing        LEG_SIZE_BANDS / classify_leg_size / leg_size_counts

`summary_stats` is the ONE distribution shape (count / mean / median / min /
max). Before it existed that block was hand-copied into four renderers and one
diagnostics tool, and one of them had renamed the keys to `minimum`/`maximum`.
`summary_stats` never lets a None become a 0: a suppressed measurement drops
out of the count instead of being averaged in as zero.
"""
from __future__ import annotations

import statistics as _statistics
from datetime import datetime, time
from typing import Any, Iterable, Sequence

TICK = 0.25

#: The ONE distribution shape. `count` always comes first and always counts
#: kept values, never the input length.
STATS_KEYS = ("count", "mean", "median", "min", "max")

def segment_metrics(rows: Iterable[tuple[Any, float, float, float, float, int]]) -> dict[str, Any]:
    rows = list(rows)
    if not rows:
        return {"bar_count": 0, "net_points": None, "range_points": None, "path_points": None, "efficiency": None}
    highs = [r[2] for r in rows]; lows = [r[3] for r in rows]
    net = rows[-1][4] - rows[0][1]; high = max(highs); low = min(lows); span = high-low
    return {"bar_count": len(rows), "net_points": round(net, 2), "range_points": round(span, 2), "path_points": round(sum(r[2]-r[3] for r in rows), 2), "efficiency": round(abs(net)/span, 4) if span else 0.0}

def ticks_to_points(value: float | None) -> float | None:
    return None if value is None else round(value * TICK, 2)

def points_to_ticks(value: float | None) -> float | None:
    return None if value is None else round(value / TICK, 2)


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
    start_utc: str = "08:58",
    end_utc: str = "09:15",
    baseline_utc: str | None = None,
    min_range_ticks: float = 14.0,
    name: str = "london_open_surge",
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


def summary_stats(values: Sequence[float | None]) -> dict[str, Any]:
    """The ONE distribution: count / mean / median / min / max.

    `None` means the tool SUPPRESSED that value (a near-zero denominator, a
    session that never produced the event). It is dropped, not zeroed: counting
    it as zero is how a guard quietly becomes a worse market.

    Empty input returns every key as None rather than a missing key, so a caller
    reading `d["mean"]` gets None instead of a KeyError.
    """
    kept = [float(v) for v in values if isinstance(v, (int, float)) and v is not None]
    if not kept:
        return {k: None for k in STATS_KEYS} | {"count": 0}
    return {
        "count": len(kept),
        "mean": round(_statistics.mean(kept), 2),
        "median": round(_statistics.median(kept), 2),
        "min": round(min(kept), 2),
        "max": round(max(kept), 2),
    }


def format_stats(values: Sequence[float | None], *, digits: int = 1) -> str:
    """`mean 72.4 / median 72.5 / min 36.8 / max 113.2`, or `n/a`.

    The renderer-facing half of `summary_stats`. Digits default to 1 because
    that is what every report that hand-rolled this printed.
    """
    d = summary_stats(values)
    if not d["count"]:
        return "n/a"
    f = f"{{:.{digits}f}}"
    return (f"mean {f.format(d['mean'])} / median {f.format(d['median'])}"
            f" / min {f.format(d['min'])} / max {f.format(d['max'])}")


def format_ratio(count: int, denominator: int, *, digits: int = 1) -> str:
    """`41.2%`, or `n/a` when there is no denominator. Never `0.0%`.

    A zero denominator means "no session qualified", which is a different fact
    from "0% of sessions did". Callers must show the count beside this.
    """
    if not denominator:
        return "n/a"
    return f"{count / denominator * 100:.{digits}f}%"


# --------------------------------------------------------------------- leg size
#: The universal size bands, in POINTS, and the default `large` threshold.
#: `medium` is INCLUSIVE (>=) and `large` is EXCLUSIVE (>) -- the two bands are
#: disjoint by construction, so `medium + large <= legs` and the remainder is
#: `small`. Inherited verbatim from 07-09am's `MED_MIN, LARGE_MIN` (2026-10-02)
#: so the numbers in that report do not move when it starts importing this.
MED_MIN = 20.0
LARGE_MIN = 40.0

#: Named sizes, ascending. Extend here, never in a section.
LEG_SIZE_BANDS = (
    ("small", 0.0, MED_MIN),
    ("medium", MED_MIN, LARGE_MIN),
    ("large", LARGE_MIN, float("inf")),
)


def classify_leg_size(net_pts: float | None, *,
                      med_min: float = MED_MIN,
                      large_min: float = LARGE_MIN) -> str:
    """`small` / `medium` / `large` for one leg's displacement, in points.

    Accepts a LEG DICT or a bare number, because callers hold both: a renderer
    iterating `build_legs()` has dicts, and a section that already reduced its
    legs to sizes has floats.
    """
    if isinstance(net_pts, dict):
        net_pts = net_pts.get("net_pts", net_pts.get("pts"))
    if net_pts is None:
        return "small"
    v = float(net_pts)
    if v >= large_min:
        return "large"
    if v >= med_min:
        return "medium"
    return "small"


def leg_size_counts(legs: Iterable[Any], *,
                    med_min: float = MED_MIN,
                    large_min: float = LARGE_MIN) -> dict[str, int]:
    """Bucket legs by size. Returns all three keys, zeroed, so a table row
    never silently loses a band."""
    out = {"small": 0, "medium": 0, "large": 0}
    for leg in legs:
        out[classify_leg_size(leg, med_min=med_min, large_min=large_min)] += 1
    return out


def dominant_size(med: float, large: float) -> str:
    """The one-line read on a leg-size mix: `volatile` / `large moves` /
    `mixed` / `calm`.

    Thresholds are 07-09am's (`legs.py::_read`, 2026-10-02) and are deliberately
    COUNT-based: exact leg size is not used, because many medium legs imply
    conflict while few large ones imply a slow, predictable market, and few of
    either implies neither. `med`/`large` are per-session AVERAGES.
    """
    if med >= 5 and large <= 1:
        return "volatile"
    if large >= 2:
        return "large moves"
    if med >= 2:
        return "mixed"
    return "calm"
