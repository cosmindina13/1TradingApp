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

    This is now a thin wrapper: grouping comes from
    `episodes(..., contiguous=False, merge_minutes=5)` — the single grouping
    implementation. The record shape is unchanged (byte-identical output): the
    peak is the highest-volume MARKED bar inside the group (first max wins on
    ties, an unmarked bar inside the span can never win), and `peak_ratio` is
    still measured against the trailing `baseline_minutes` bars before that
    peak, not against the episode's first-bar baseline.
    """
    marked = mark_spike_bars(bars, cfg)
    if not marked:
        return []
    grouped = episodes(bars, cfg, contiguous=False, merge_minutes=5)
    # `episodes` reports timestamps, not indices; map back to recover the
    # marked bars that formed each group.
    index_of = {bars[index][0].isoformat(): index for index in range(len(bars))}

    out: list[dict[str, Any]] = []
    for episode in grouped:
        start_bar = index_of[episode["start_utc"]]
        end_bar = index_of[episode["end_utc"]]
        group = [index for index in marked if start_bar <= index <= end_bar]
        peak = _representative(group, bars)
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


def episodes(bars: Bar, cfg: SpikeConfig, *, contiguous: bool = True,
             merge_minutes: int | None = None) -> list[dict[str, Any]]:
    """1-minute volume episodes above `spike_ratio` x their trailing baseline.

    This is the lifted 5b body: `09-10am_open/pipelines/volume_context.py::
    one_minute_spikes`, kept bit-for-bit for `contiguous=True` — which is the
    contract. Why `contiguous=True` is STRICT ADJACENCY: the local detector
    walks the bars and extends an episode only while the very NEXT bar is still
    above the threshold (`index == previous + 1`). There is no 5-minute merge
    tolerance here, because a 1-minute episode is meant to describe an
    uninterrupted burst; a two-bar gap is two events, not one. The baseline is
    the mean of the `baseline_minutes` bars immediately BEFORE the episode's
    first bar and is held CONSTANT for the whole episode, so every bar in the
    episode is judged against the same denominator.

    `contiguous=False` is an additive variant, not used by the 09-10am report:
    a bar joins the current episode when its index gap from the previous marked
    bar is at most 5 minutes (this module's existing merge tolerance), and the
    baseline is still computed at the episode's first bar only.

    THREE MODES
    -----------
    - `contiguous=True` (default): strict adjacency, threshold frozen at the
      episode's first bar. Feeds `volume_context.one_minute_spikes` and both
      pipelines' `trailing_episodes`; kept bit-for-bit.
    - `contiguous=False, merge_minutes=None`: the fixed 5-minute-gap merge
      above, threshold still frozen at the episode's first bar.
    - `merge_minutes=<n>`: the mode `session_spikes` uses (n=5). Bars are marked
      first by `mark_spike_bars`, i.e. each bar is judged against its OWN
      trailing baseline rather than a threshold frozen at the episode start.
      Two marked indices join the same group when
      `index - previous_marked_index <= merge_minutes`. `merge_minutes`
      overrides `contiguous`. Each group reports the baseline from the
      `baseline_minutes` bars immediately before its FIRST bar, `peak_volume`
      as the max volume in the group and `mean_episode_volume` over the group's
      bars.

    Volume is read at index 5 of a full OHLCV `Bar` and at index 1 of the
    `(bucket, volume)` rows the 09-10am window query returns. (Grouping in
    `merge_minutes` mode goes through `mark_spike_bars`, which reads index 5
    and therefore expects full OHLCV bars.)
    """
    # Volume column: a full OHLCV bar carries it at index 5, while the 09-10am
    # window query returns `(bucket, volume)` rows, where it sits at index 1.
    volumes = [float((bar[5] if len(bar) > 5 else bar[1]) or 0) for bar in bars]
    count = len(bars)
    out: list[dict[str, Any]] = []
    if merge_minutes is not None:
        groups: list[list[int]] = []
        for index in mark_spike_bars(bars, cfg):
            if groups and index - groups[-1][-1] <= merge_minutes:
                groups[-1].append(index)
            else:
                groups.append([index])
        for group in groups:
            start, end = group[0], group[-1]
            prior = volumes[max(0, start - cfg.baseline_minutes):start]
            baseline = sum(prior) / len(prior) if prior else 0
            window = volumes[start:end + 1]
            out.append({
                "session_date": bars[start][0].date().isoformat(),
                "start_utc": bars[start][0].isoformat(),
                "end_utc": bars[end][0].isoformat(),
                "duration_minutes": end - start + 1,
                "baseline_average_volume": round(baseline, 2),
                "peak_volume": max(window),
                "mean_episode_volume": round(sum(window) / (end - start + 1), 2),
            })
        return out
    max_gap = 1 if contiguous else 5
    i = 0
    while i < count:
        prior = volumes[max(0, i - cfg.baseline_minutes):i]
        baseline = sum(prior) / len(prior) if prior else 0
        threshold = baseline * cfg.spike_ratio
        if not baseline or volumes[i] < threshold:
            i += 1
            continue
        start = i
        while True:
            join = None
            for candidate in range(i + 1, min(i + max_gap + 1, count)):
                if volumes[candidate] >= threshold:
                    join = candidate
                    break
            if join is None:
                break
            i = join
        end = i
        window = volumes[start:end + 1]
        out.append({
            "session_date": bars[start][0].date().isoformat(),
            "start_utc": bars[start][0].isoformat(),
            "end_utc": bars[end][0].isoformat(),
            "duration_minutes": end - start + 1,
            "baseline_average_volume": round(baseline, 2),
            "peak_volume": max(window),
            "mean_episode_volume": round(sum(window) / (end - start + 1), 2),
        })
        i += 1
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
