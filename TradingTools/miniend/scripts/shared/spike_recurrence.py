"""Cross-day volume-spike recurrence.

WHY THIS EXISTS
---------------
A single volume spike proves almost nothing: one-off news, a political headline,
or a data glitch all produce exactly the same bar. What we actually want to know
is where volume *reliably* expands, because a time-of-day that prints heavy on
many different days is a candidate structural event (institutional re-entry,
a scheduled data release, a coordinated push) rather than noise.

So this module answers a different question from "did a spike happen today?":
**at which clock times does volume expansion repeat across independent sessions?**

METHOD
------
1. Per session, mark every 1-minute bar whose volume reaches `spike_ratio` x the
   mean of the `baseline_minutes` bars immediately before it. Baseline is
   strictly trailing, so a bar is judged against its own local context.
2. Take the single peak bar per session per cluster attempt; contiguous spikes
   collapse to one representative.
3. Collect every session's spike start minute, then group those minutes into
   CLUSTERS: two spikes join the same cluster when they are within
   `tolerance_minutes` of each other. This is deliberate - real events drift by
   several minutes day to day, so exact-minute matching would find nothing.
4. Keep only clusters observed on at least `min_sessions` DISTINCT days.

Every cluster reports its own session count and denominator so the rate is
auditable, and `dates` is always emitted so a claimed pattern can be verified
against the chart by hand.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Iterable, Sequence

Bar = Sequence[Any]  # (bucket, open, high, low, close, volume)


@dataclass(frozen=True)
class SpikeConfig:
    """Thresholds for spike marking and cross-day recurrence."""
    baseline_minutes: int = 30
    spike_ratio: float = 1.3
    # Spikes within this many minutes of each other are treated as the same
    # recurring event. Events drift; 10 minutes is wide enough to survive
    # day-to-day variation without merging genuinely distinct windows.
    tolerance_minutes: int = 10
    # A cluster must appear on at least this many DISTINCT sessions.
    min_sessions: int = 3


def mark_spike_bars(bars: Bar, cfg: SpikeConfig) -> list[int]:
    """Indices of bars at or above `spike_ratio` x their trailing baseline."""
    marked: list[int] = []
    for index in range(1, len(bars)):
        window = bars[max(0, index - cfg.baseline_minutes):index]
        if not window:
            continue
        mean = sum(w[5] for w in window) / len(window)
        if mean <= 0:
            continue
        if bars[index][5] >= cfg.spike_ratio * mean:
            marked.append(index)
    return marked


def _representative(marked: Sequence[int], bars: Bar) -> int:
    """Collapse contiguous spike bars to the single highest-volume one."""
    if not marked:
        raise ValueError("no marked bars")
    best = marked[0]
    for index in marked:
        if bars[index][5] > bars[best][5]:
            best = index
    return best


def session_spikes(bars: Bar, cfg: SpikeConfig) -> list[dict[str, Any]]:
    """One record per spike cluster within a single session.

    Contiguous or near-contiguous spikes are grouped with a small internal
    tolerance (5 minutes) so a sustained 4-minute expansion is reported once,
    not four times.
    """
    marked = mark_spike_bars(bars, cfg)
    if not marked:
        return []
    groups: list[list[int]] = []
    for index in marked:
        if groups and index - groups[-1][-1] <= 5:
            groups[-1].append(index)
        else:
            groups.append([index])

    out: list[dict[str, Any]] = []
    for group in groups:
        peak = _representative(group, bars)
        start_bar, end_bar = group[0], group[-1]
        baseline = bars[max(0, peak - cfg.baseline_minutes):peak]
        base_mean = (sum(b[5] for b in baseline) / len(baseline)) if baseline else 0
        out.append({
            "start_utc": bars[start_bar][0].strftime("%H:%M"),
            "peak_utc": bars[peak][0].strftime("%H:%M"),
            "end_utc": bars[end_bar][0].strftime("%H:%M"),
            "start_minute": bars[start_bar][0].hour * 60 + bars[start_bar][0].minute,
            "peak_minute": bars[peak][0].hour * 60 + bars[peak][0].minute,
            "duration_bars": len(group),
            "peak_volume": bars[peak][5],
            "peak_ratio": round(bars[peak][5] / base_mean, 2) if base_mean else None,
        })
    return out


def _cluster_minutes(minutes: Sequence[int], tolerance: int) -> list[list[int]]:
    """Cluster minutes that sit within `tolerance` of each other.

    This is COMPLETE-LINKAGE, not single-linkage. Chaining would let 11:01 and
    11:09 join, then 11:17 join 11:09, and so on until an entire hour collapses
    into a single meaningless "recurring window". Complete linkage bounds the
    SPREAD of a cluster to `tolerance`, so a returned window is genuinely narrow
    and its width is reported alongside it.
    """
    if not minutes:
        return []
    ordered = sorted(set(minutes))
    clusters: list[list[int]] = [[ordered[0]]]
    for value in ordered[1:]:
        if value - clusters[-1][0] <= tolerance:
            clusters[-1].append(value)
        else:
            clusters.append([value])
    return clusters


def find_recurring_windows(per_session: dict[str, list[dict[str, Any]]],
                          cfg: SpikeConfig) -> list[dict[str, Any]]:
    """Group spikes across sessions and keep only genuinely recurring windows.

    `per_session` maps a session date to that session's `session_spikes()` list.
    """
    by_minute: dict[int, list[tuple[str, dict[str, Any]]]] = defaultdict(list)
    for date, spikes in per_session.items():
        for spike in spikes:
            by_minute[spike["peak_minute"]].append((date, spike))

    total_sessions = len(per_session)
    results: list[dict[str, Any]] = []
    for cluster in _cluster_minutes(list(by_minute), cfg.tolerance_minutes):
        members: list[tuple[str, dict[str, Any]]] = []
        for minute in cluster:
            members.extend(by_minute[minute])
        dates = sorted({date for date, _ in members})
        if len(dates) < cfg.min_sessions:
            continue
        minutes = [m for m in cluster]
        ratios = [s["peak_ratio"] for _, s in members if s.get("peak_ratio") is not None]
        results.append({
            "window_start_utc": _fmt(min(minutes)),
            "window_end_utc": _fmt(max(minutes)),
            "window_width_minutes": max(minutes) - min(minutes),
            "center_utc": _fmt(round(sum(minutes) / len(minutes))),
            "tolerance_minutes": cfg.tolerance_minutes,
            "session_count": len(dates),
            "candidate_sessions": total_sessions,
            "rate_pct": round(len(dates) / total_sessions * 100, 1) if total_sessions else None,
            "dates": dates,
            "peak_ratio_mean": round(sum(ratios) / len(ratios), 2) if ratios else None,
            "peak_ratio_max": max(ratios) if ratios else None,
        })
    results.sort(key=lambda r: (-r["session_count"], r["center_utc"]))
    return results


def _fmt(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def build(bars_by_session: dict[str, list[Bar]], cfg: SpikeConfig) -> dict[str, Any]:
    """Full recurrence report for a set of sessions."""
    per_session = {date: session_spikes(bars, cfg) for date, bars in bars_by_session.items()}
    complete = {d: s for d, s in per_session.items() if bars_by_session.get(d)}
    recurring = find_recurring_windows(per_session, cfg)
    isolated = sum(len(s) for s in per_session.values())
    kept = sum(w["session_count"] for w in recurring)
    return {
        "config": {
            "baseline_minutes": cfg.baseline_minutes,
            "spike_ratio": cfg.spike_ratio,
            "tolerance_minutes": cfg.tolerance_minutes,
            "min_sessions": cfg.min_sessions,
        },
        "sessions_candidate": len(per_session),
        "sessions_with_data": len(complete),
        "spikes_total": isolated,
        "recurring_windows": len(recurring),
        "spikes_in_recurring_windows": kept,
        "spikes_dropped_as_non_recurring": isolated - kept,
        "windows": recurring,
    }
