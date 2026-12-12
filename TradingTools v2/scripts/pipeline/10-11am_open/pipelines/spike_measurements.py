"""10-11am SCAN: write one raw spike-measurements snapshot.

Run this whenever the database gains a session. It writes
    findings/spike_measurements_1011.json
and prints the written path. `render_spike_measurements.py` turns that file
into the markdown report. The snapshot is overwritten each run; there is no
drift diff.

THE WINDOW IS THIS SECTION'S OWN
--------------------------------
Everything here is measured over the 10:00-11:00 UTC section, with a 09:00
pre-roll supplying structure-break context before the section opens. The
significance denominator is the section's own 10:00-11:00 range, not the
pre-roll selection and not another section's window. Detection is
`shared.spike_builder.build_spike_events`, and NO window default is passed:
`lo`, `hi` and `pre_roll` are required keyword arguments in the shared
builder precisely so one section cannot silently inherit another's clock.

THE CROSS-DAY DETECTOR IS NOT A TRAILING BASELINE
-------------------------------------------------
    spike = volume >= 2.0 * leave-one-out mean of the SAME clock minute on
            OTHER days (cross-day baseline, needs >= 2 samples, floor 0.20).
            NOT a trailing baseline - a trailing baseline at round hours
            manufactures false positives.
    spike + structure break within 5 minutes = ONE event (kind set merged).
    significant leg = 10 bars forward, >= MIN_LEG_BARS bars AND
            >= LEG_RANGE_FRAC of the SECTION's own range.
    consumption via shared/consumption.py, anchored on the leg's own origin
            extreme, resolution runs to 11:00.
    clustering: tolerance 5 minutes complete-linkage, min 2 distinct days.

A separate TRAILING LIVE VIEW is reported beside it (`trailing_episodes`):
a 30-minute trailing baseline at ratio 1.3 that a live trader could compute
in real time, warmed from 09:00 so the 10:00 baseline is not starved. Only
episodes whose peak minute lands inside [10:00, 11:00) are kept. It is a
different question from the cross-day detector and is labelled as such; it
must never be read as the cross-day baseline.

EVERY WINDOW VALUE IS CLI-OVERRIDABLE
-------------------------------------
`--lo`, `--hi`, `--pre-roll` and `--section-range` are all flags. They are
recorded verbatim in the artifact's `window` block, so a report can never
quote a window other than the one actually measured.

THREE EVENT CLASSES, all clustered on the clock with `tolerance` so two
events minutes apart on different days count as the SAME recurring pattern,
never a unique event:
    BOTH      volume spike + structure break within `NEAR` minutes,
              with a significant leg after it
    VOL_ONLY  spike with no significant price move after it
    PRICE_ONLY break with no spike within `NEAR` minutes,
              with no significant leg

EVERYTHING is keyed by cluster, and every cluster carries its own n_days,
dates, and population denominator. A cluster with n_days < 2 is DROPPED -
we only report repeated patterns, not unique events.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, time as dtime, timezone
from pathlib import Path

import duckdb

# From pipelines/ the scripts dir is pipelines -> 10-11am_open -> scripts/.
SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))

from shared.population import usable_sessions  # noqa: E402
#: SMC's OWN calibrated instruments. 10-11am must not invent its own scale.
from shared.smc_events import (  # noqa: E402
    LEG_RANGE_FRAC,    # ... and cover this fraction of the section's range
    MIN_LEG_BARS,      # a leg must last at least this many bars
)
from shared.spike_builder import (  # noqa: E402
    FLOOR, LEG_BARS, MIN_DAYS, NEAR, SPIKE_X, TOL,
    build_spike_events,
)
from shared.spike_recurrence import SpikeConfig, episodes  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))
OUT = Path(__file__).resolve().parent.parent / "findings" / "spike_measurements_1011.json"

# --- defaults, all published with the results and all CLI-overridable -----
LO = dtime(10, 0)
HI = dtime(11, 0)
#: Structure-break context starts one hour before the section, and the live
#: trailing view is warmed from here so the 10:00 baseline is not starved.
PRE_ROLL = dtime(9, 0)
SECTION_RANGE = (dtime(10, 0), dtime(11, 0))

# Trailing LIVE view configuration (NOT the cross-day detector).
BASELINE_MINUTES = 30
TRAILING_RATIO = 1.3


def _hm(t: dtime) -> str:
    """A `time` as the artifact's fixed HH:MM string."""
    return f"{t.hour:02d}:{t.minute:02d}"


def _parse_hm(value: str) -> dtime:
    """Parse an HH:MM CLI literal; a bare hour is rejected, never guessed."""
    try:
        hour, minute = value.split(":")
        return dtime(int(hour), int(minute))
    except (ValueError, TypeError) as exc:
        raise argparse.ArgumentTypeError(
            f"expected HH:MM (got {value!r})") from exc


def load():
    """Load bars for every usable session from shared/population.py.

    Returns (sessions, prov, days): sessions maps date-string -> bar list,
    prov is the usable_sessions provenance dict, days is the usable date
    list. Population is never hardcoded; callers use len(days). A usable
    date with no bars is NOT dropped silently - `main` records it in
    `population.sessions_without_bars`.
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


def trailing_live_view(sessions: dict[str, list[tuple]], *, lo: dtime,
                       hi: dtime, pre_roll: dtime) -> dict:
    """Trailing-baseline 1-minute episodes, warmed from `pre_roll` (LIVE view).

    This is the number a live trader can actually compute at 10:00: a
    30-minute trailing mean at ratio 1.3. It is NOT the cross-day detector
    and is reported in its own block so the two are never confused.

    A trailing baseline at a round hour is STARVED: at 10:00 there are no
    prior bars inside a 10:00-11:00 slice, so every early bar would be
    judged against almost nothing. Warming from `pre_roll` (09:00) gives the
    10:00 bars a full 30-minute denominator.

    Only episodes whose PEAK minute lands inside [lo, hi) are kept - an
    episode that merely runs into the window is not this section's event.

    `episodes()` (shared/spike_recurrence) with `contiguous=True` is the
    project's single 1-minute grouping implementation; this function only
    adds the peak bar and the [lo, hi) gate.
    """
    cfg = SpikeConfig(baseline_minutes=BASELINE_MINUTES,
                      spike_ratio=TRAILING_RATIO)
    lo_minute = lo.hour * 60 + lo.minute
    hi_minute = hi.hour * 60 + hi.minute
    kept = []
    for date_string, bars in sorted(sessions.items()):
        warm = [b for b in bars if pre_roll <= b[0].time() < hi]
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
            if not (lo_minute <= peak_minute < hi_minute):
                continue
            kept.append({"session_date": date_string, **ep,
                         "peak_utc": peak[0].isoformat()})
    kept.sort(key=lambda e: (e["session_date"], e["start_utc"]))
    return {
        "rules": {
            "baseline_minutes": BASELINE_MINUTES,
            "spike_ratio": TRAILING_RATIO,
            "contiguous": True,
            "warmup_from": _hm(pre_roll),
            "peak_gate": f"[{_hm(lo)}, {_hm(hi)})",
        },
        "n_episodes": len(kept),
        "episodes": kept,
    }


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description=("Measure cross-day spike events in the 10:00-11:00 UTC "
                     "section and write findings/spike_measurements_1011.json."))
    p.add_argument(
        "--all-dates", action="store_true", default=True,
        help="use the full usable population (the default; there is no "
             "single-date mode here)")
    p.add_argument("--lo", type=_parse_hm, default=LO, metavar="HH:MM",
                   help=f"first minute that can produce an event (default {_hm(LO)})")
    p.add_argument("--hi", type=_parse_hm, default=HI, metavar="HH:MM",
                   help=f"exclusive end of the event window (default {_hm(HI)})")
    p.add_argument("--pre-roll", type=_parse_hm, default=PRE_ROLL, metavar="HH:MM",
                   help=("structure-break context start / trailing-view warm-up "
                         f"(default {_hm(PRE_ROLL)})"))
    p.add_argument("--section-range", default=None, metavar="HH:MM-HH:MM",
                   help=("significance denominator window, single string split "
                         "on '-' (default: the --lo/--hi window, 10:00-11:00)"))
    return p.parse_args(argv)


def _section_range(value: str) -> tuple[dtime, dtime]:
    """Split the single `--section-range` string on '-' into two times."""
    parts = value.split("-")
    if len(parts) != 2:
        raise SystemExit(
            f"--section-range must be HH:MM-HH:MM (got {value!r})")
    return _parse_hm(parts[0].strip()), _parse_hm(parts[1].strip())


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    lo, hi, pre_roll = args.lo, args.hi, args.pre_roll
    # The significance denominator defaults to the event window itself, so
    # overriding --lo/--hi moves the denominator with it; --section-range is
    # only needed when the two must differ deliberately.
    sec_lo, sec_hi = (_section_range(args.section_range) if args.section_range
                      else (lo, hi))

    sessions, prov, days = load()
    built = build_spike_events(sessions, lo=lo, hi=hi, pre_roll=pre_roll,
                               section_range=(sec_lo, sec_hi))
    trailing = trailing_live_view(sessions, lo=lo, hi=hi, pre_roll=pre_roll)

    n_sessions = len(days)
    totals = built["totals"]
    snap = {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "window": {
            "lo": _hm(lo), "hi": _hm(hi), "pre_roll": _hm(pre_roll),
            "section_range": [_hm(sec_lo), _hm(sec_hi)],
        },
        "instrument": "NQ",
        "database": str(DB),
        "near_min": NEAR,
        "population": {
            "n_sessions": n_sessions,
            "dates": sorted(days),
            "excluded_rollover": prov.get("excluded_rollover", []),
            "sessions_without_bars": sorted(
                d for d in days if not sessions.get(d)),
        },
        "totals": {
            "by_class": {
                "BOTH": totals["BOTH"],
                "VOL_ONLY": totals["VOL_ONLY"],
                "PRICE_ONLY": totals["PRICE_ONLY"],
            },
            "n_events": totals["events"],
        },
        "clusters": built["clusters"],
        "events": built["events"],
        "consumption": built["consumption"],
        "length": built["length"],
        "trailing_episodes": trailing,
        "rules": {
            "floor": FLOOR,
            "spike_ratio": SPIKE_X,
            "near_min": NEAR,
            "tolerance": TOL,
            "min_days": MIN_DAYS,
            "leg_bars": LEG_BARS,
            "significance": (
                f"SMC-calibrated: leg >= {MIN_LEG_BARS} bars AND >= "
                f"{LEG_RANGE_FRAC:.0%} of the section's own range"),
            "baseline": (
                "cross-day leave-one-out volume of the SAME clock minute on "
                "OTHER days; trailing baseline is NOT used for the cross-day "
                "detector"),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, indent=2), encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"sessions={n_sessions} events={totals['events']} "
          f"BOTH={totals['BOTH']} VOL_ONLY={totals['VOL_ONLY']} "
          f"PRICE_ONLY={totals['PRICE_ONLY']}")
    print(f"trailing_episodes={trailing['n_episodes']} "
          f"(pre_roll={_hm(pre_roll)}, peak gate [{_hm(lo)}, {_hm(hi)}))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
