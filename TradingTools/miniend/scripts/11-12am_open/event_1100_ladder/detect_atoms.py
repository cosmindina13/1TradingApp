"""Qualitative structure census for the 11:00-12:00 window.

This is TOOL 2 of the 11-12am section: a census of the ATOMS the hour is made of,
before any taxonomy is agreed. It answers "what is the market doing here" with a
bare label per segment and nothing else.

Design rules this file obeys:

1. **Census, not classifier.** It labels; it never discards. Every bar in the scan
   window belongs to exactly one segment, and the segments partition the window.
   There is no "noise" bucket and no minimum-size filter.
2. **Labels are qualitative. The thresholds that produce them are provisional
   and are not findings.** `AtomConfig.status` says so in the output. Refining
   them later is a re-run, not a rewrite.
3. **Reachability.** Per KNOWN_ISSUES #1, a label that cannot fire is a design
   bug, not a finding. `verify()` checks all four are reachable.
4. **Prices are POINTS.** Per KNOWN_ISSUES #2, units live in the field names.

Windows are half-open [lo, hi) in minute-of-day UTC. KNOWN_ISSUES #12.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

# bar tuple layout: SELECT bucket, open, high, low, close FROM bars_1min
B_TIME, B_OPEN, B_HIGH, B_LOW, B_CLOSE = 0, 1, 2, 3, 4

# --- labels -----------------------------------------------------------------
LEG_UP = "LEG_UP"
LEG_DOWN = "LEG_DOWN"
FLAT = "FLAT"
CONFLICT = "CONFLICT"
LABELS = (LEG_UP, LEG_DOWN, FLAT, CONFLICT)
DIRECTIONAL = (LEG_UP, LEG_DOWN)
#: Directions that count as "the market went nowhere in a specific way".
PASSIVE = (FLAT, CONFLICT)

# --- windows (minute-of-day UTC, half-open) ---------------------------------
SCAN_LO, SCAN_HI = 640, 750       # 10:40 - 12:30, context on both sides
MEASURED_LO, MEASURED_HI = 660, 720   # 11:00 - 12:00, the section frame
ZONES = (
    ("SCAN_PRE", SCAN_LO, MEASURED_LO),
    ("EARLY_LEG", MEASURED_LO, 690),
    ("LATE_LEG", 690, MEASURED_HI),
    ("SCAN_POST", MEASURED_HI, SCAN_HI),
)


@dataclass(frozen=True)
class AtomConfig:
    """Provisional thresholds. NOT calibrated - see PLAN.md section 12."""

    #: |close-open| below this fraction of the bar's own range is indecision.
    conflict_body_frac: float = 0.30
    #: a bar whose whole range is under this many points is doing nothing.
    #: An ABSOLUTE floor only - it catches genuine dojis. It is not what
    #: decides "flat" on a volatile day; `relative_flat_frac` does that.
    flat_range_pts: float = 2.0
    #: A bar that travelled less than this fraction of the day's own typical
    #: bar range is FLAT. This is the day-relative yardstick: it is what makes
    #: FLAT reachable on a quiet day without making it fire on a violent one.
    relative_flat_frac: float = 0.60
    #: a composed pattern longer than this is reported, not named.
    max_pattern_bars: int = 15
    #: A DIRECTIONAL atom is not committed as a leg until it has been held this
    #: many bars. This is the anti-noise rule, and it is deliberately NOT an
    #: average: averaging a 5-min block over 1-min bars invents values that
    #: were never traded and leaves half the library undefined. Here every bar
    #: keeps its own label and is still counted - the segment is just marked
    #: `confirmed: false` and may not OPEN a named pattern. Nothing is lost.
    #:
    #: SET TO 2, NOT 3, and the reason is measured, not guessed. The Aug-18
    #: census runs at 1.38 bars/segment, so a 3-bar gate confirmed only 4 of
    #: 80 segments and suppressed 19 of 22 named structures. The gate can
    #: never exceed what the measured density allows. A/B against the pivot
    #: legs (which found 3.4 bars/leg at depth 3) is the calibration story:
    #: 2 is the coarsest gate the density can actually support.
    min_run_bars: int = 2
    status: str = "provisional"


def day_scale(bars: Sequence[Sequence[Any]]) -> dict[str, float]:
    """The day's own yardstick, from the scan window's bar ranges.

    Uses the MEDIAN, not the mean: one 30pt candle would drag a mean far above
    what a typical bar on that day actually looked like, and every bar would
    then read as FLAT. The median is the range the day usually traded.
    """
    ranges = sorted(b[B_HIGH] - b[B_LOW] for b in bars)
    n = len(ranges)
    if n == 0:
        return {"median_range_pts": 0.0, "p90_range_pts": 0.0, "bars": 0}
    mid = n // 2
    median = ranges[mid] if n % 2 else (ranges[mid - 1] + ranges[mid]) / 2
    return {"median_range_pts": round(median, 2),
            "p90_range_pts": round(ranges[int(n * 0.9) - 1], 2),
            "bars": n}


def _minute_of_day(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def _zone_for(minute: int) -> str:
    for name, lo, hi in ZONES:
        if lo <= minute < hi:
            return name
    return "OUT_OF_SCAN"


def classify_bar(bar: Sequence[Any], cfg: AtomConfig,
                 scale_pts: float = 0.0) -> str:
    """One bar -> one label. The only place a threshold touches a price.

    Two INDEPENDENT axes, never one combined number:

      CONVICTION = |close-open| / (high-low)   "how much travel was kept?"
      TRAVEL     = (high-low) / scale_pts      "how big was it for THIS day?"

    A bar is FLAT when it barely travelled RELATIVE TO THE DAY - that is what
    makes FLAT reachable on a quiet day without it firing on a violent one. It
    is CONFLICT when it travelled a lot but gave most of it back inside its own
    range: a real fight with no winner. Those are different things and are kept
    apart. A confident bar on a quiet day is still a leg.

    `scale_pts` is the day's median bar range. Passing 0 falls back to the
    absolute floor, which is the pre-relative behaviour.
    """
    rng = bar[B_HIGH] - bar[B_LOW]
    floor = cfg.flat_range_pts
    if scale_pts > 0:
        floor = max(floor, cfg.relative_flat_frac * scale_pts)
    if rng <= floor:
        return FLAT
    body = abs(bar[B_CLOSE] - bar[B_OPEN])
    if body < cfg.conflict_body_frac * rng:
        return CONFLICT
    return LEG_UP if bar[B_CLOSE] > bar[B_OPEN] else LEG_DOWN


def segment_bars(bars: Sequence[Sequence[Any]], cfg: AtomConfig,
                 scale_pts: float = 0.0) -> list[dict[str, Any]]:
    """Collapse the per-bar labels into maximal runs of one label.

    `extent_pts` is reported for reference only. It is NOT used to filter, to
    name, or to order anything - per rule 1 the census keeps every segment.
    """
    segments: list[dict[str, Any]] = []
    for bar in bars:
        label = classify_bar(bar, cfg, scale_pts)
        if segments and segments[-1]["label"] == label:
            seg = segments[-1]
            seg["bars"] += 1
            seg["end_time"] = bar[B_TIME]
            seg["end_price"] = bar[B_CLOSE]
        else:
            segments.append({
                "label": label,
                "start_time": bar[B_TIME],
                "end_time": bar[B_TIME],
                "bars": 1,
                "start_price": bar[B_OPEN],
                "end_price": bar[B_CLOSE],
                "first_idx": len(segments),
            })
    for seg in segments:
        window = [b for b in bars
                  if seg["start_time"] <= b[B_TIME] <= seg["end_time"]]
        seg["extent_pts"] = round(
            max(b[B_HIGH] for b in window) - min(b[B_LOW] for b in window), 2)
        seg["duration_min"] = seg["bars"]
        seg["zone"] = _zone_for(_minute_of_day(seg["start_time"]))
        seg["in_frame"] = MEASURED_LO <= _minute_of_day(seg["start_time"]) < MEASURED_HI
        # A directional atom counts as a leg only once it has been HELD. It is
        # still recorded and still counted either way - this gates NAMING, not
        # the census.
        seg["confirmed"] = (seg["label"] in DIRECTIONAL
                            and seg["bars"] >= cfg.min_run_bars)
    return segments


def compose(segments: Sequence[dict[str, Any]], cfg: AtomConfig) -> list[dict[str, Any]]:
    """Name the composed shapes the atoms form. Greedy, left to right.

    A composed pattern is only worth a name if it is SHORT (rule 2: no number is
    settled yet, so the only defensible bound is "clearly local"). Long runs are
    still reported, as UNNAMED, so nothing disappears.

    Order matters and is deliberate:
      1. BOX    - direction, a passive pause, then the opposite direction.
      2. V      - direction, then immediately the opposite direction.
      3. LADDER - a sustained same-direction run with no opposing leg after it.
    A V is a BOX with a zero-length pause, so BOX is tested first and the
    shorter shape is only reached when no pause bars were consumed.

    BOX and V are tested BEFORE LADDER on purpose. A 3-bar directional run
    satisfies both "a leg" and "a sustained run", and whichever is tested first
    wins. A two-legged shape is the more informative description, so it takes
    precedence; LADDER is reserved for a run that has no opposing leg to pair
    with. (The tests caught this collision on the first run.)

    The two legs of a BOX or V must BOTH be `confirmed`; an unconfirmed leg
    cannot open or close a named shape, and the whole span falls through to
    UNNAMED. Unconfirmed atoms are still emitted, so nothing disappears - a
    structure the detector could not yet confirm is visible as UNNAMED rather
    than as an invented name.
    """
    out: list[dict[str, Any]] = []
    i, n = 0, len(segments)

    def emit(pattern: str, start: Any, end: Any, bars: int,
             atoms: int, named: bool, **extra: Any) -> None:
        out.append({"pattern": pattern, "start": start, "end": end,
                    "bars": bars, "atoms": atoms, "named": named, **extra})

    while i < n:
        seg = segments[i]
        label, bars = seg["label"], seg["bars"]
        side = "UP" if label == LEG_UP else "DOWN"
        ok = seg["confirmed"]

        # 1/2. BOX or V - both need a direction, then the opposite direction.
        #    Tested before LADDER; see the docstring.
        if ok and label in DIRECTIONAL:
            j, passive = i + 1, 0
            while j < n and segments[j]["label"] in PASSIVE:
                passive += segments[j]["bars"]
                j += 1
            if j < n and segments[j]["label"] != label and segments[j]["confirmed"]:
                span = sum(s["bars"] for s in segments[i:j + 1])
                if span <= cfg.max_pattern_bars:
                    if passive:
                        emit(f"BOX_{side}", seg["start_time"], segments[j]["end_time"],
                             span, j - i + 1, True, pause_bars=passive)
                    else:
                        emit(f"V_{side}", seg["start_time"], segments[j]["end_time"],
                             span, 2, True)
                    i = j + 1
                    continue

        # 3. LADDER - a sustained run with no opposing leg to pair with.
        if ok and label in DIRECTIONAL and 3 <= bars <= cfg.max_pattern_bars:
            emit(f"LADDER_{side}", seg["start_time"], seg["end_time"],
                 bars, bars, True)
            i += 1
            continue

        # 3. anything left is a single atom, reported but not named
        emit("UNNAMED", seg["start_time"], seg["end_time"], bars, 1, False,
             unconfirmed=bool(label in DIRECTIONAL and not ok))
        i += 1
    return out


def verify(bars: Sequence[Sequence[Any]], segments: Sequence[dict[str, Any]],
           cfg: AtomConfig) -> dict[str, Any]:
    """Invariants. A failure here is a bug, never a market observation."""
    covered = sum(s["bars"] for s in segments)
    assert covered == len(bars), f"segments cover {covered} of {len(bars)} bars"
    seen = {s["label"] for s in segments}
    unknown = seen - set(LABELS)
    assert not unknown, f"unknown labels: {unknown}"
    return {
        "bars": len(bars),
        "bars_covered": covered,
        "partition_exact": covered == len(bars),
        "labels_present": sorted(seen),
        "labels_unreachable": sorted(set(LABELS) - seen),
    }


def census(bars: Sequence[Sequence[Any]], cfg: AtomConfig | None = None) -> dict[str, Any]:
    """The whole pass-1 measurement for one session, as a record.

    The day-relative yardstick is derived HERE, from this session's own bars,
    and recorded in the output. It is never carried over from another day: a
    scale borrowed from Aug-18 applied to Aug-14 is the same class of error as
    importing a calibrated threshold (KNOWN_ISSUES adaptation step 5).
    """
    cfg = cfg or AtomConfig()
    scale = day_scale(bars)
    scale_pts = scale["median_range_pts"]
    segments = segment_bars(bars, cfg, scale_pts)
    return {
        "config": {"conflict_body_frac": cfg.conflict_body_frac,
                   "flat_range_pts": cfg.flat_range_pts,
                   "relative_flat_frac": cfg.relative_flat_frac,
                   "max_pattern_bars": cfg.max_pattern_bars,
                   "status": cfg.status},
        "day_scale": scale,
        "coverage": verify(bars, segments, cfg),
        "segments": segments,
        "patterns": compose(segments, cfg),
    }
