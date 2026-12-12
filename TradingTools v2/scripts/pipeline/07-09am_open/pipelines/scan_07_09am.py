"""07-09am SCAN: write one raw findings snapshot.

Run this whenever the database gains a session. It writes
    findings/07-09am_scan.json
and prints nothing. `render_report.py` turns that file into the markdown
report. The snapshot is overwritten each run; there is no drift diff.

Detection is `shared.spike_builder.build_spike_events` with the 07:00-09:00
window, a 06:00 pre-roll, and the whole selection as the significance
denominator.

FOUR EVENT CLASSES, all clustered on the clock with `tolerance` so two
events minutes apart on different days count as the SAME recurring
pattern, never a unique event:
    BOTH      volume spike + structure break within `NEAR` minutes
    VOL_ONLY  spike with no significant price move after it
    PRICE_ONLY break with no spike within `NEAR` minutes
    (a spike IS a break carrier unless a significant move followed)

EVERYTHING is keyed by cluster, and every cluster carries its own
n_days, dates, and population denominator. A cluster with n_days < 2 is
DROPPED - we only report repeated patterns, not unique events.
"""
from __future__ import annotations
import json, sys
from collections import defaultdict
from datetime import time as dtime
from pathlib import Path
import duckdb

SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))
#: SMC's OWN calibrated instruments. 07-09am must not invent its own scale.
from shared.smc_events import (            # noqa: E402
    MIN_LEG_BARS,      # a leg must last at least this many bars
    LEG_RANGE_FRAC,    # ... and cover this fraction of the window's range
)
from shared.spike_recurrence import SpikeConfig, episodes  # noqa: E402
from shared.spike_builder import build_spike_events  # noqa: E402
from shared.population import usable_sessions  # noqa: E402
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))
OUT = Path(__file__).resolve().parent.parent / "findings" / "07-09am_scan.json"

# --- config, all published with the results ---------------------------
FLOOR = 0.20          # ignore minutes whose own-time-of-day mean is tiny
SPIKE_X = 2.0         # volume vs the SAME minute on other days, leave-one-out
NEAR = 5              # minutes within which spike & break are "the same event"
LEG_BARS = 10         # bars over which a leg is measured
TOL = 5               # clustering tolerance in minutes
MIN_DAYS = 2          # < 2 distinct days is a unique event -> not reported

LO, HI = dtime(7, 0), dtime(9, 0)
#: The trailing detector is warmed from 06:00 so the 07:00 baseline is not
#: starved at the open. Only episodes whose PEAK lands at/after 07:00 report.
WARMUP_FROM = dtime(6, 0)


def load():
    con = duckdb.connect(str(DB), read_only=True)
    days, _prov = usable_sessions(con, "bars_1min",
                                  window_utc=(LO, HI), min_bars=115)
    marks = ",".join("?" * len(days))
    rows = con.execute(
        f"select cast(bucket as date) d,bucket,open,high,low,close,volume "
        f"from bars_1min where cast(bucket as date) in ({marks}) "
        f"order by d,bucket", list(days)).fetchall()
    con.close()
    by = defaultdict(list)
    for d, ts, o, h, l, c, v in rows:
        by[str(d)].append((ts, o, h, l, c, v or 0))
    # usable_sessions now applies the full-window rule (>=115 bars in
    # 07:00-09:00, rollover days are not sessions); the fetch keeps every
    # bar of the surviving dates because the episodes are warmed from 06:00.
    return dict(by)


def trailing_episodes(sessions):
    """Trailing-baseline 1-minute episodes, warmed from 06:00 (LIVE view).

    A trailing baseline at the open is STARVED: at 07:00 there are no prior
    bars inside a 07:00-09:00 slice, so every early bar is judged against
    almost nothing. Warming from 06:00 gives the 07:00 bars a full 30-minute
    denominator, which is why this table and a cold in-window baseline
    disagree.

    Only episodes whose PEAK lands at or after 07:00 are kept - an episode
    that merely runs into the window is not a 07-09am event.

    `episodes()` (shared/spike_recurrence) reproduces the retired local body
    exactly for `contiguous=True`; this function only adds the peak bar and
    the 07:00 gate.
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
            if peak_minute < 7 * 60:
                continue
            kept.append({"session_date": date_string, **ep,
                         "peak_utc": peak[0].isoformat()})
    kept.sort(key=lambda e: (e["session_date"], e["start_utc"]))
    return {
        "config": {"baseline_minutes": 30, "spike_ratio": 1.3,
                   "warmup_from": "06:00", "contiguous": True},
        "episodes": kept,
    }


def main():
    sessions = load()
    built = build_spike_events(sessions, lo=LO, hi=HI, pre_roll=WARMUP_FROM,
                               section_range=None)
    trailing = trailing_episodes(sessions)
    snap = {
        "population": {
            "sessions": len(sessions),
            "dates": sorted(sessions),
            "first": min(sessions), "last": max(sessions),
            "bars_1min": sum(len(b) for b in sessions.values()),
        },
        "config": {
            "window": "07:00-09:00", "floor": FLOOR, "spike_x": SPIKE_X,
            "near_min": NEAR, "leg_bars": LEG_BARS,
            "tolerance": TOL, "min_days": MIN_DAYS,
            "linkage": "complete",
            "significance": (
                f"SMC-calibrated: leg >= {MIN_LEG_BARS} bars AND >= "
                f"{LEG_RANGE_FRAC:.0%} of the section's own range"),
        },
        "totals": built["totals"],
        "consumption": built["consumption"],
        "length": built["length"],
        "clusters": built["clusters"],
        "trailing_episodes": trailing,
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
    if prev:
        print(f"(previous snapshot: sessions={prev['population']['sessions']})")


if __name__ == "__main__":
    raise SystemExit(main())
