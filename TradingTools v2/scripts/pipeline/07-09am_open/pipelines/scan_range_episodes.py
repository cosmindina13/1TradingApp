"""scan_range_episodes.py -- the POINTS twin of 3b's trailing episodes.

WHY THIS EXISTS
---------------
`07-09am_spike_measurements.md` §3b prints 163 rows of trailing-baseline
VOLUME episodes -- one row per session per burst, with start UTC, end UTC,
duration, peak volume, mean volume, baseline volume. It is the only place in
the report where the individual data points are printed, and §1 already
publishes the aggregate for the same idea.

This module is the same grammar measured in POINTS instead of volume:

    episode = a run of consecutive 1-min bars whose (high - low) is at or
              above 1.3x the mean (high - low) of the PRECEDING 30 bars.
    baseline = the mean range of those 30 bars, held constant across the
              episode, so every bar in the episode is judged against one
              denominator -- the same rule `shared/spike_recurrence.episodes`
              uses for volume, and for the same reason.

WHY POINTS AND VOLUME ARE BOTH KEPT
-----------------------------------
Volume asks "was this minute busy?" Range asks "did this minute travel?" They
are different questions and routinely disagree: a minute can be busy with no
travel (churn) or quiet with a single large print (a spike on thin size).
§1's R10 caution is the reason both exist -- a round-hour volume spike is a
data artifact, and a range episode is the check that does not share that
artifact's failure mode.

The baseline is a TRAILING one, so this is the REACTIVE view: "is this minute
big right now". It is NOT the cross-day hour-slot view §1 uses. Both are
published because they answer different questions; neither is a substitute for
the other, and a trailing-baseline round-hour reading must never be reported as
a market event.

    python scan_range_episodes.py            # measure, store, write findings
    python scan_range_episodes.py --dry-run  # measure only
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime, time, timezone
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent))

from core import store  # noqa: E402
from shared import population as population  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))
OUT = HERE.parent / "findings" / "range_episodes.json"

SECTION_ID = "07-09am"
TOOL = "range_episodes"
SOURCE_TOOL = "pipelines/scan_range_episodes.py"
TOOL_VERSION = "range_episodes/1"

#: THE CHOSEN RUNG, published as a ladder rung -- not a calibrated truth.
#: 1.3x mirrors the volume twin (SpikeConfig.spike_ratio) so the two views are
#: comparable; a section may legitimately re-slice at 1.5 or 2.0.
RANGE_RATIO = 1.3
BASELINE_MINUTES = 30
#: Cluster tolerance in minutes: episodes whose STARTS fall within this many
#: minutes of each other are the same recurring window. Mirrors §1's TOL so the
#: two tables line up when a reader compares them.
TOL = 5
MIN_DAYS = 2

#: Warm-up so the 07:00 baseline is not starved (same rule as §3b).
WARMUP_FROM = time(6, 0)
LO, HI = time(7, 0), time(9, 0)


def _config() -> dict:
    return {
        "range_ratio": RANGE_RATIO,
        "baseline_minutes": BASELINE_MINUTES,
        "warmup_from": WARMUP_FROM.strftime("%H:%M"),
        "window_utc": [LO.strftime("%H:%M"), HI.strftime("%H:%M")],
        "tolerance_minutes": TOL,
        "min_days": MIN_DAYS,
        "measure": "high - low per 1-min bar, in POINTS",
        "baseline_kind": "trailing mean of the preceding 30 bars (REACTIVE)",
        "ladder_note": "1.3x is a CHOSEN rung, not a calibrated threshold",
    }


def _bars(conn) -> dict[str, list[tuple]]:
    rows = conn.execute(
        "SELECT bucket::date d, bucket, open, high, low, close, volume "
        "FROM bars_1min WHERE instrument = 'NQ' "
        "AND CAST(bucket AS TIME) >= ? AND CAST(bucket AS TIME) < ? "
        "ORDER BY bucket",
        [WARMUP_FROM, HI],
    ).fetchall()
    out: dict[str, list[tuple]] = defaultdict(list)
    for d, b, o, h, lo, c, v in rows:
        out[str(d)].append((b, o, h, lo, c, v))
    return dict(out)


def _episodes_for_day(bars: list[tuple]) -> list[dict]:
    """Contiguous runs of bars whose RANGE >= RATIO x the preceding baseline.

    Strict adjacency: a run extends only while the very next bar is still above
    its own threshold. A two-bar gap is two episodes, not one -- the same
    contract `spike_recurrence.episodes(contiguous=True)` uses for volume.
    """
    eps: list[dict] = []
    i = BASELINE_MINUTES
    n = len(bars)
    while i < n:
        base = [bars[j][2] - bars[j][3] for j in range(i - BASELINE_MINUTES, i)]
        bm = st.mean(base)
        if bm <= 0:
            i += 1
            continue
        rng = bars[i][2] - bars[i][3]
        if rng < RANGE_RATIO * bm:
            i += 1
            continue
        # open an episode at i
        start = i
        last = i
        j = i + 1
        while j < n:
            b2 = [bars[k][2] - bars[k][3] for k in range(j - BASELINE_MINUTES, j)]
            m2 = st.mean(b2)
            if m2 <= 0 or (bars[j][2] - bars[j][3]) < RANGE_RATIO * m2:
                break
            last = j
            j += 1
        run = bars[start:last + 1]
        ranges = [b[2] - b[3] for b in run]
        # the baseline is frozen at the EPISODE'S FIRST BAR, per the volume twin
        b0 = [bars[k][2] - bars[k][3] for k in range(start - BASELINE_MINUTES, start)]
        peak = max(range(len(ranges)), key=lambda k: ranges[k])
        eps.append({
            "start_utc": run[0][0].isoformat(),
            "end_utc": run[-1][0].isoformat(),
            "duration_minutes": len(run),
            "peak_range_pts": round(ranges[peak], 2),
            "mean_range_pts": round(st.mean(ranges), 2),
            "baseline_range_pts": round(st.mean(b0), 2),
            "peak_ratio": round(ranges[peak] / st.mean(b0), 2) if st.mean(b0) else None,
            "peak_utc": run[peak][0].isoformat(),
        })
        i = last + 1
    return eps


def measure(conn) -> dict:
    """Measure every session and cluster the episode STARTS on the clock."""
    days, prov = population.usable_sessions(conn, "bars_1min")
    by_day = _bars(conn)
    episodes: list[dict] = []
    for d in days:
        for ep in _episodes_for_day(by_day.get(d, [])):
            m = ep["start_utc"][11:16]
            # only episodes whose PEAK lands at/after 07:00 -- an episode that
            # merely runs into the window is not a 07-09am event.
            peak_m = ep["peak_utc"][11:16]
            if peak_m < LO.strftime("%H:%M"):
                continue
            episodes.append({"session_date": d, **ep, "start_hm": m})

    # cluster the START minutes so a reader gets UTC RANGES, not 163 rows
    slots: dict[int, list[dict]] = defaultdict(list)
    for ep in episodes:
        h, mi = (int(x) for x in ep["start_hm"].split(":"))
        slots[h * 60 + mi].append(ep)
    keys = sorted(slots)
    clusters: list[dict] = []
    if keys:
        groups, cur = [], [keys[0]]
        for k in keys[1:]:
            if k - cur[0] <= TOL:
                cur.append(k)
            else:
                groups.append(cur)
                cur = [k]
        groups.append(cur)
        for g in groups:
            ev = [e for k in g for e in slots[k]]
            dates = sorted({e["session_date"] for e in ev})
            if len(dates) < MIN_DAYS:
                continue
            def hm(m: int) -> str:
                return f"{m // 60:02d}:{m % 60:02d}"
            peaks = [e["peak_range_pts"] for e in ev]
            means = [e["mean_range_pts"] for e in ev]
            bases = [e["baseline_range_pts"] for e in ev]
            durs = [e["duration_minutes"] for e in ev]
            clusters.append({
                "start": hm(g[0]),
                "end": hm(g[-1] + 1),
                "width_min": g[-1] - g[0] + 1,
                "n_days": len(dates),
                "n_episodes": len(ev),
                "per_day": round(len(ev) / len(dates), 1),
                "duration_median_min": round(st.median(durs), 1),
                "duration_mean_min": round(st.mean(durs), 1),
                "duration_max_min": max(durs),
                "peak_pts_mean": round(st.mean(peaks), 1),
                "peak_pts_median": round(st.median(peaks), 1),
                "peak_pts_max": round(max(peaks), 1),
                "mean_pts_mean": round(st.mean(means), 1),
                "baseline_pts_mean": round(st.mean(bases), 1),
                "peak_over_baseline": round(
                    st.mean(peaks) / st.mean(bases), 2) if st.mean(bases) else None,
                "dates": dates,
            })
    clusters.sort(key=lambda r: (-r["n_days"], r["start"]))
    return {
        "config": _config(),
        "population": {**prov, "n_sessions": len(days), "source": "bars_1min"},
        "totals": {
            "episodes": len(episodes),
            "sessions": len({e["session_date"] for e in episodes}),
            "clusters": len(clusters),
        },
        "clusters": clusters,
        "episodes": episodes,
    }


def write(doc: dict) -> int:
    """One section_findings row per session, episodes nested.

    The PK is (section_id, tool, session_date) -- one row per session, with that
    session's episodes in the payload. Same grain as start_of_hour/coverage.
    """
    cfg_hash = store.row_hash("section_findings", {
        "section_id": SECTION_ID, "tool": TOOL,
        "session_date": "1970-01-01",
        "payload": doc["config"],
        "source_tool": SOURCE_TOOL, "tool_version": TOOL_VERSION,
    })
    now = store.now_utc()
    by_date: dict[str, list[dict]] = {}
    for ep in doc["episodes"]:
        by_date.setdefault(ep["session_date"], []).append(ep)
    for day, eps in sorted(by_date.items()):
        store.write_finding(
            SECTION_ID, TOOL, day,
            {
                "config": doc["config"],
                "n_episodes": len(eps),
                "episodes": eps,
            },
            cfg_hash, SOURCE_TOOL, TOOL_VERSION, now,
        )
    return len(by_date)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="measure; write nothing")
    a = ap.parse_args(argv)

    conn = duckdb.connect(str(DB), read_only=True)
    try:
        doc = measure(conn)
    finally:
        conn.close()

    print(f"[range] {doc['totals']['episodes']} episodes across "
          f"{doc['totals']['sessions']} sessions -> {doc['totals']['clusters']} "
          f"UTC ranges")
    if a.dry_run:
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=2, default=str), encoding="utf-8")
    n = write(doc)
    print(f"[range] wrote {n} row(s) to section_findings")
    print(f"[range] wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())