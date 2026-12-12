"""Window-agnostic structural detectors shared across market sections.

These are the clock-free cores extracted from the 09-10am analyzers. Nothing
here knows what time it is: every window, bucket, and threshold is supplied by
the caller. A section module owns the *parameters*; this module owns the
*algorithm*, so a pattern is implemented once and reused everywhere.

Bar row contract: `(bucket, open, high, low, close, volume)` — index 1=open,
2=high, 3=low, 4=close, 5=volume. All prices are POINTS (see the points-vs-ticks
rule in the feature matrix); callers convert to ticks for comparison.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

TICK = 0.25  # NQ tick size -> 4 ticks per point


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class LegConfig:
    """Thresholds for directional-leg segmentation.

    A leg qualifies when it moves the same direction across more than
    `start_min_bars` bars AND more than `start_ticks` net. It ends on
    `end_opp_bars` consecutive opposite-direction bars.
    """
    start_ticks: float = 20.0
    start_min_bars: int = 3
    end_opp_bars: int = 3
    min_report_pts: float = 15.0
    # Start-time buckets in minutes-of-day (UTC). Empty buckets are ignored.
    buckets: Sequence[tuple[str, int, int]] = ()


@dataclass(frozen=True)
class RunConfig:
    """Thresholds for sustained directional runs measured against a baseline.

    A bar is UP/DOWN/FLAT relative to the session's baseline close. A run is a
    maximal same-direction sequence of at least `min_surge` bars whose net
    displacement clears `tick_threshold` ticks.
    """
    baseline: str = "first_close"   # or "prior_session_close"
    tick_threshold: float = 15.0
    settle_ticks: float = 10.0      # within this, price counts as FLAT/back home
    min_surge: int = 3


# ---------------------------------------------------------------------------
# Leg segmentation
# ---------------------------------------------------------------------------
def bar_sign(bar: Sequence[Any]) -> int:
    """+1 / -1 / 0 from open->close (real market direction, not close-to-close)."""
    delta = bar[4] - bar[1]
    if delta > 0:
        return 1
    if delta < 0:
        return -1
    return 0


def _build_leg(bars: Sequence[Sequence[Any]], run: list[int], cfg: LegConfig) -> dict[str, Any]:
    first_open = bars[run[0]][1]
    last_close = bars[run[-1]][4]
    net = last_close - first_open
    span = max(bars[k][2] for k in run) - min(bars[k][3] for k in run)
    start_t, end_t = bars[run[0]][0], bars[run[-1]][0]
    minutes = int((end_t - start_t).total_seconds() // 60)
    net_pts = round(abs(net), 2)
    return {
        "start_idx": run[0], "end_idx": run[-1],
        "start_time": start_t.strftime("%H:%M"),
        "end_time": end_t.strftime("%H:%M"),
        "start_hm": start_t.strftime("%H:%M"), "end_hm": end_t.strftime("%H:%M"),
        "start_price": round(float(bars[run[0]][1]), 2),
        "end_price": round(float(bars[run[-1]][4]), 2),
        "duration_min": minutes if minutes > 0 else len(run),
        "bars": len(run),
        "direction": "UP" if net > 0 else "DOWN",
        "net_pts": net_pts,
        "net_ticks": round(net_pts / TICK, 1),
        "range_pts": round(span, 2),
        "range_ticks": round(span / TICK, 1),
        "extra": {"structure": {
            "qualifies": (len(run) > cfg.start_min_bars) and (abs(net) > cfg.start_ticks * TICK),
        }},
    }


def detect_legs(bars: Sequence[Sequence[Any]], cfg: LegConfig) -> list[dict[str, Any]]:
    """Split the full range into legs on genuine reversals.

    Scans one continuous sequence and splits only where the market actually
    reverses (`end_opp_bars` consecutive opposite bars), never at artificial
    window edges. A flat bar keeps a leg alive; a small wick before the reversal
    threshold also keeps it alive.
    """
    if not bars or len(bars) < 5:
        return []
    legs: list[dict[str, Any]] = []
    n = len(bars)
    i = 0
    while i < n:
        if bar_sign(bars[i]) == 0:
            i += 1
            continue
        sign = bar_sign(bars[i])
        run = [i]
        opp = 0
        j = i + 1
        while j < n:
            s = bar_sign(bars[j])
            if s == 0:
                run.append(j)
            elif (s > 0) == (sign > 0):
                run.append(j)
                opp = 0
            else:
                opp += 1
                if opp >= cfg.end_opp_bars:
                    break
                run.append(j)
            j += 1
        if len(run) > 1:
            leg = _build_leg(bars, run, cfg)
            if leg["extra"]["structure"]["qualifies"]:
                legs.append(leg)
        i = (run[-1] + 1) if run else i + 1
    return legs


def bucket_by_start(legs: Iterable[dict[str, Any]], buckets: Sequence[tuple[str, int, int]],
                    overlap: Sequence[str] = ()) -> dict[str, int]:
    """Count legs per start-time bucket.

    `buckets` are MUTUALLY EXCLUSIVE zones; the first match wins and anything
    outside them falls into `OTHER`.

    Names in `overlap` are windows that deliberately INTERSECT the exclusive
    zones, so they cannot live in `buckets` (first-match-wins would make them
    unreachable). They are counted independently and SUPPRESSED whenever the
    session produced any exclusive-zone leg: an overlap observation is a
    fallback for sessions where nothing landed in the exclusive zones, not an
    extra tag on legs that already have one. Without suppression a leg would be
    counted twice and the totals would overstate the leg count.
    """
    counts: dict[str, int] = {name: 0 for name, _, _ in buckets}
    for name, _, _ in overlap:
        counts.setdefault(name, 0)
    counts.setdefault("OTHER", 0)

    overlap_counts: dict[str, int] = {name: 0 for name, _, _ in overlap}
    for leg in legs:
        m = int(leg["start_time"][:2]) * 60 + int(leg["start_time"][3:])
        placed = False
        for name, lo, hi in buckets:
            if lo <= m <= hi:
                counts[name] = counts.get(name, 0) + 1
                placed = True
                break
        if not placed:
            counts["OTHER"] += 1
        for name, lo, hi in overlap:
            if lo <= m <= hi:
                overlap_counts[name] += 1

    # Priority: a leg in an exclusive zone outranks an overlap observation.
    if any(counts[name] for name, _, _ in buckets):
        for name, _, _ in overlap:
            counts[name] = 0
    else:
        for name, value in overlap_counts.items():
            counts[name] = value
    return counts


def filter_by_report_floor(legs: list[dict[str, Any]], min_pts: float) -> list[dict[str, Any]]:
    """Drop noise slivers below a net-points floor."""
    return [leg for leg in legs if leg["net_pts"] >= min_pts]


# ---------------------------------------------------------------------------
# Sustained directional runs
# ---------------------------------------------------------------------------
def detect_runs(bars: Sequence[Sequence[Any]], cfg: RunConfig) -> list[dict[str, Any]]:
    """Find sustained directional runs relative to a baseline close.

    Returns every maximal same-direction sequence of at least `min_surge` bars.
    Direction and magnitude are both reported; the caller decides what counts.
    """
    if not bars:
        return []
    baseline = bars[0][4] if cfg.baseline == "first_close" else cfg.baseline_value  # type: ignore[attr-defined]
    labels: list[str] = []
    for bar in bars:
        # Direction is measured close-relative-to-baseline, matching the
        # original analyzer. Using open->close here would reclassify bars.
        diff = (bar[4] - baseline) / TICK
        if diff >= cfg.tick_threshold:
            labels.append("UP")
        elif diff <= -cfg.tick_threshold:
            labels.append("DOWN")
        elif abs(diff) <= cfg.settle_ticks:
            labels.append("FLAT")
        else:
            labels.append("TRANS")

    runs: list[dict[str, Any]] = []
    i = 0
    n = len(labels)
    while i < n:
        if labels[i] in ("UP", "DOWN"):
            direction = labels[i]
            j = i
            while j < n and labels[j] == direction:
                j += 1
            if j - i >= cfg.min_surge:
                first, last = bars[i], bars[j - 1]
                net = (last[4] - first[1]) / TICK
                minutes = int((last[0] - first[0]).total_seconds() // 60)
                runs.append({
                    "start_time": first[0].strftime("%H:%M"),
                    "end_time": last[0].strftime("%H:%M"),
                    "direction": direction,
                    "bars": j - i,
                    "duration_min": minutes if minutes > 0 else (j - i),
                    # Displacement of the run itself, measured from the run's
                    # first open to its last close. This is NOT the same anchor
                    # as `direction`, which is close-vs-baseline: a DOWN run
                    # that began far below the baseline can still show a small
                    # positive displacement. Kept as a separate, clearly named
                    # field so the two are never confused.
                    "run_displacement_ticks": round(net, 1),
                    "displacement_from_baseline_ticks": round((last[4] - baseline) / TICK, 1),
                })
            i = j
        else:
            i += 1
    return runs
