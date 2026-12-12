"""09-10am SCAN: write one raw findings snapshot.

Run this whenever the database gains a session. It writes
    findings/spike_measurements_0910.json
and prints the written path. `render_spike_measurements.py` turns that
file into the markdown report. The snapshot is overwritten each run; there
is no drift diff.

Detection is `shared.spike_builder.build_spike_events` called with the
09:00-10:00 UTC window, an 08:00 pre-roll, and the 09:00-10:00 section as
the significance denominator. Method:

    spike = volume >= SPIKE_X * leave-one-out mean of the SAME clock
            minute on OTHER days (cross-day baseline, needs >=2 samples,
            floor FLOOR). NOT a trailing baseline - a trailing baseline at
            round hours manufactures false positives.
    spike + structure break within NEAR minutes = ONE event (one event
            per minute, kinds merged as a set).
    significant leg = LEG_BARS bars forward, >= MIN_LEG_BARS bars AND
            >= LEG_RANGE_FRAC of the SECTION's own range
            (section_range_window="09:00-10:00").
    consumption via shared/consumption.py, anchored on the leg's own
            origin extreme, resolution runs to 10:00.
    clustering: TOL=5 complete-linkage, MIN_DAYS=2.

THREE EVENT CLASSES, all clustered on the clock with `tolerance` so two
events minutes apart on different days count as the SAME recurring
pattern, never a unique event:
    BOTH      volume spike + structure break within `NEAR` minutes,
              with a significant leg after it
    VOL_ONLY  spike with no significant price move after it
    PRICE_ONLY break with no spike within `NEAR` minutes,
              with no significant leg

EVERYTHING is keyed by cluster, and every cluster carries its own
n_days, dates, and population denominator. A cluster with n_days < 2 is
DROPPED - we only report repeated patterns, not unique events.
"""
from __future__ import annotations
import json, sys
from collections import defaultdict
from datetime import datetime, time as dtime, timezone
from pathlib import Path
import duckdb

# From pipelines/ the scripts dir is pipelines -> 09-10am_open -> scripts/.
SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))
#: SMC's OWN calibrated instruments. 09-10am must not invent its own scale.
from shared.smc_events import (            # noqa: E402
    MIN_LEG_BARS,      # a leg must last at least this many bars
    LEG_RANGE_FRAC,    # ... and cover this fraction of the section's range
)
from shared.population import usable_sessions  # noqa: E402
from shared.spike_recurrence import SpikeConfig, episodes  # noqa: E402
from shared.spike_builder import build_spike_events  # noqa: E402
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))
OUT = Path(__file__).resolve().parent.parent / "findings" / "spike_measurements_0910.json"

# --- config, all published with the results ---------------------------
FLOOR = 0.20          # ignore minutes whose own-time-of-day mean is tiny
SPIKE_X = 2.0         # volume vs the SAME minute on other days, leave-one-out
NEAR = 5              # minutes within which spike & break are "the same event"
LEG_BARS = 10         # bars over which a leg is measured
TOL = 5               # clustering tolerance in minutes
MIN_DAYS = 2          # < 2 distinct days is a unique event -> not reported

LO, HI = dtime(9, 0), dtime(10, 0)
#: The trailing detector is warmed from 08:00 so the 09:00 baseline is not
#: starved at the open. Only episodes whose PEAK lands at/after 09:00 report.
WARMUP_FROM = dtime(8, 0)


def load():
    """Load bars for every usable session from shared/population.py.

    Returns (sessions, prov, days): sessions maps date-string -> bar list,
    prov is the usable_sessions provenance dict, days is the usable date
    list. Population is never hardcoded; callers use len(days).
    """
    con = duckdb.connect(str(DB), read_only=True)
    try:
        days, prov = usable_sessions(con, 'bars_1min')
        assert days, "usable_sessions returned no days"
        rows = con.execute(
            "select cast(bucket as date) d,bucket,open,high,low,close,volume "
            "from bars_1min order by d,bucket").fetchall()
    finally:
        con.close()
    by = defaultdict(list)
    for d, ts, o, h, l, c, v in rows:
        by[str(d)].append((ts, o, h, l, c, v or 0))
    # restrict to the usable population; rollover days are not sessions
    usable = set(days)
    sessions = {d: b for d, b in by.items() if d in usable}
    return sessions, prov, days


def trailing_episodes(sessions: dict[str, list[tuple]]) -> dict:
    """Trailing-baseline 1-minute episodes, warmed from 08:00 (LIVE view).

    A trailing baseline at the open is STARVED: at 09:00 there are no prior
    bars inside a 09:00-10:00 slice, so every early bar is judged against
    almost nothing. Warming from 08:00 gives the 09:00 bars a full 30-minute
    denominator, which is why this table and the retired 5b table disagree.

    Only episodes whose PEAK lands at or after 09:00 are kept - an episode
    that merely runs into the window is not a 09-10am event.

    `episodes()` (shared/spike_recurrence) reproduces the retired local body
    exactly for `contiguous=True`; this function only adds the peak bar and
    the 09:00 gate.
    """
    cfg = SpikeConfig(baseline_minutes=30, spike_ratio=1.3)
    kept = []
    for date_string, bars in sorted(sessions.items()):
        warm = [b for b in bars if WARMUP_FROM <= b[0].time() < HI]
        if not warm:
            continue
        for ep in episodes(warm, cfg, contiguous=True):
            inside = [b for b in warm
                      if ep["start_utc"] <= b[0].isoformat() <= ep["end_utc"]]
            if not inside:
                continue
            # FIRST max wins: iterate in bucket order and only replace on a
            # strictly larger volume, so a tie keeps the earlier bar.
            peak = inside[0]
            for b in inside[1:]:
                if b[5] > peak[5]:
                    peak = b
            peak_minute = peak[0].hour * 60 + peak[0].minute
            if peak_minute < 9 * 60:
                continue
            kept.append({"session_date": date_string, **ep,
                         "peak_utc": peak[0].isoformat()})
    kept.sort(key=lambda e: (e["session_date"], e["start_utc"]))
    return {
        "config": {"baseline_minutes": 30, "spike_ratio": 1.3,
                   "warmup_from": "08:00", "contiguous": True},
        "episodes": kept,
    }


def main():
    sessions, prov, days = load()
    built = build_spike_events(sessions, lo=LO, hi=HI, pre_roll=WARMUP_FROM,
                               section_range=(LO, HI))
    trailing = trailing_episodes(sessions)
    n_sessions = len(days)
    snap = {
        "population": {
            "sessions": n_sessions,
            "n_sessions": n_sessions,
            "dates": sorted(days),
            "first": min(days), "last": max(days),
            "bars_1min": sum(len(b) for b in sessions.values()),
            "provenance": prov,
        },
        "config": {
            "window": "09:00-10:00", "floor": FLOOR, "spike_x": SPIKE_X,
            "near_min": NEAR, "leg_bars": LEG_BARS,
            "tolerance": TOL, "min_days": MIN_DAYS,
            "linkage": "complete",
            "section_range_window": "09:00-10:00",
            "significance": (
                f"SMC-calibrated: leg >= {MIN_LEG_BARS} bars AND >= "
                f"{LEG_RANGE_FRAC:.0%} of the section's own range"),
        },
        "totals": built["totals"],
        "consumption": built["consumption"],
        "length": built["length"],
        "clusters": built["clusters"],
        "trailing_episodes": trailing,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "why": (
            "baseline is cross-day leave-one-out (same clock minute on "
            "OTHER days), NOT trailing: a trailing baseline at round hours "
            "manufactures false positives"),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    OUT.write_text(json.dumps(snap, indent=2), encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"sessions={snap['population']['sessions']} "
          f"events={snap['totals']['events']} "
          f"BOTH={snap['totals']['BOTH']} "
          f"VOL_ONLY={snap['totals']['VOL_ONLY']} "
          f"PRICE_ONLY={snap['totals']['PRICE_ONLY']}")
    print(f"trailing_episodes={len(trailing['episodes'])} "
          f"(08:00 warm-up, peak>=09:00)")
    if prev:
        print(f"(previous snapshot: sessions={prev['population']['sessions']})")


if __name__ == "__main__":
    raise SystemExit(main())
