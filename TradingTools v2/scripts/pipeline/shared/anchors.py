"""Per-section start-of-hour anchor declarations.

WHY THIS FILE EXISTS
--------------------
`shared/start_of_hour.py` is clock-FREE: it measures a start-of-hour event
around whatever anchor minute the caller supplies. This file is where a
SECTION declares its own anchor, pre/post padding and thresholds.

The split is the project rule (README "Building a new section — reuse first"):
    clock-free algorithm   -> shared/start_of_hour.py
    window parameters      -> this file
    labels, fixed windows  -> the owning section

THE TRAP THIS AVOIDS
--------------------
`shared/event_phase.py` hardcodes its clock:

    FLOW_LO, FLOW_HI = 640, 660      # 10:40 - 11:00
    EVENT_MIN = 660                   # 11:00
    POST_LO, POST_HI = 661, 687       # 11:01 - 11:27
    PRIMING_LO = 655

Those literals are why that module cannot be deployed to another section
without editing it. Nothing in the core may do this. An anchor is always
passed in, never baked in.

DEFAULTS ARE THE NEWEST LONDON TOOL'S
-------------------------------------
`event_london_opening.py` (09-10am) is the surviving copy of a pair that had
been duplicated into 10-11am as `event_london_open_v1.py`. The 09-10am copy
is newer and carries two documented fixes the older one lacks:
`find_peak_after` (peak detection 0/17 -> 17/17) and an explicit `NO_PEAK`
status. Its WINDOW_START 08:45 / WINDOW_END 09:15 is exactly the ":45 -> :15"
padding idea 1 asks for, so it is the right source for the defaults.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any


@dataclass(frozen=True)
class StartOfHourConfig:
    """Every threshold the start-of-hour measurement uses.

    All clock values are MINUTES-OF-DAY UTC. No module-level literals.
    """
    # --- the anchor and its padding ---------------------------------------
    #: the hour-start under study, minutes-of-day UTC (09:00 == 540)
    anchor_minute: int
    #: padding BEFORE the anchor, where the market loads itself (:45 -> :00)
    pre_minutes: int = 15
    #: padding AFTER the anchor, the event + its reaction (:00 -> :15)
    post_minutes: int = 15
    #: the event sometimes arrives 2-4 min late. Search is WIDENED by this
    #: on BOTH sides of the anchor. PUBLISH AS A LADDER (0 / 2 / 4), never as
    #: a single chosen value -- the answer is allowed to change with it.
    anchor_tolerance_minutes: int = 0

    # --- what counts as the event ----------------------------------------
    #: minimum event duration in bars. Derived, not guessed: see the density
    #: note in start_of_hour.measure() before raising it.
    event_min_minutes: int = 3
    #: a pre-anchor run must exceed this fraction of the pre-window RANGE to
    #: count as "loading" rather than drift. Day-relative by construction --
    #: the denominator is this session's own pre-window, never a point floor.
    pre_load_min_frac: float = 0.15

    # --- zigzag / leg counting (shared/event_zigzag.py) ------------------------
    reversal_pts: float = 10.0
    confirm_bars: int = 2
    wick_max_frac: float = 0.5
    min_leg_pts: float = 5.0
    min_leg_bars: int = 1

    # --- consumption (shared/consumption.py) -----------------------------
    #: how far past the anchor to keep watching for give-back
    resolution_extra_minutes: int = 20
    #: consumption is capped at 100% (user: 100% == event successful)
    wipe_cap_pct: float = 100.0

    # --- volume join (shared/spike_recurrence.py) ------------------------
    spike_ratio: float = 1.3
    baseline_minutes: int = 30
    #: volume tercile boundaries are PER SESSION, not absolute counts
    use_day_relative_volume: bool = True

    #: provenance, echoed into every stored record
    section: str = ""
    status: str = "default-from-event_london_opening"

    @property
    def pre_lo(self) -> int:
        return self.anchor_minute - self.pre_minutes

    @property
    def pre_hi(self) -> int:
        return self.anchor_minute

    @property
    def search_lo(self) -> int:
        return self.anchor_minute - self.anchor_tolerance_minutes

    @property
    def search_hi(self) -> int:
        return self.anchor_minute + self.post_minutes

    @property
    def resolution_hi(self) -> int:
        return self.anchor_minute + self.post_minutes + self.resolution_extra_minutes

    def with_tolerance(self, minutes: int) -> "StartOfHourConfig":
        """The tolerance LADDER rung. Used to publish 0/2/4 side by side."""
        return replace(self, anchor_tolerance_minutes=minutes)

    def as_dict(self) -> dict[str, Any]:
        return {
            "anchor_minute": self.anchor_minute,
            "pre_window": f"{self.pre_lo:04d}-{self.pre_hi:04d}",
            "search_window": f"{self.search_lo:04d}-{self.search_hi:04d}",
            "resolution_hi": f"{self.resolution_hi:04d}",
            "anchor_tolerance_minutes": self.anchor_tolerance_minutes,
            "event_min_minutes": self.event_min_minutes,
            "pre_load_min_frac": self.pre_load_min_frac,
            "reversal_pts": self.reversal_pts,
            "min_leg_pts": self.min_leg_pts,
            "spike_ratio": self.spike_ratio,
            "baseline_minutes": self.baseline_minutes,
            "wipe_cap_pct": self.wipe_cap_pct,
            "section": self.section,
            "status": self.status,
        }


def _hm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


#: The ladder every report publishes. A signal that exists at one rung and
#: not another is a STRONG INFREQUENT event, not a frequent one -- the two
#: support completely different decisions, so the ladder is not optional.
TOLERANCE_LADDER = (0, 2, 4)


#: Declared anchors. The 09:00 one reproduces event_london_opening.py's
#: 08:45-09:15 window, which is where the defaults came from.
ANCHORS: dict[str, StartOfHourConfig] = {
    "07:00": StartOfHourConfig(
        anchor_minute=420, section="07-09am_open",
        status="ported-unvalidated"),
    "08:00": StartOfHourConfig(
        anchor_minute=480, section="07-09am_open",
        status="ported-unvalidated"),
    "09:00": StartOfHourConfig(
        anchor_minute=540, section="09-10am_open",
        status="defaults-from-event_london_opening"),
    "10:00": StartOfHourConfig(
        anchor_minute=600, section="10-11am_open",
        status="ported-unvalidated"),
    "11:00": StartOfHourConfig(
        anchor_minute=660, section="11-12am_open",
        status="ported-unvalidated"),
    "12:00": StartOfHourConfig(
        anchor_minute=720, section="12-1pm_open",
        status="ported-unvalidated"),
    # 13:00 and 14:00 close the 07:00-14:30 day so the report covers every
    # section's clock hour. 14:00 is the last anchor that still has a full
    # pre-window (13:45-14:00) and post-window inside the data: the last
    # 1-min bar of a normal session is 23:59, so 14:35 is well inside.
    "13:00": StartOfHourConfig(
        anchor_minute=780, section="1-230pm_open",
        status="default-from-event_london_opening"),
    "14:00": StartOfHourConfig(
        anchor_minute=840, section="1-230pm_open",
        status="default-from-event_london_opening"),
}


def anchor_for(hhmm: str) -> StartOfHourConfig:
    """`anchor_for("09:00")`. Unknown anchors raise rather than default silently."""
    if hhmm not in ANCHORS:
        raise KeyError(
            f"no declared anchor {hhmm!r}; declared: {sorted(ANCHORS)}")
    return ANCHORS[hhmm]
