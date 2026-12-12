"""11:00 event phase decomposition — the four-phase reading, scale-free.

Replaces the flat-threshold segmentation that was confusing the signal. The
user's actual reading is a SEQUENCE of phases, not a list of segments:

    FLOW      10:40-11:00, the prevailing direction going into the event
    PRIMING   the counter-move at the tail of the flow window, immediately
              before 11:00, that sets up the event
    SPIKE     the 11:00 bar itself, which is UP or DOWN
    POST      11:01-11:27, the reaction
    RESIDUAL  the market direction still standing at 11:27

The end is 11:27, not 11:20, because large movers routinely land in 11:21-11:27
and excluding them corrupts the reading.

THE SCALE PROBLEM AND ITS SOLUTION
----------------------------------
Points fail because 10pt is a lot on a slow day and nothing on a buzzy one.
Percentages fail because a flat period turns a 20pt move into 200%.

The normalizer used here is the **pre-11:00 window's own range**:

    norm = (price_move_pts) / (pre_window_range_pts)

It is the same unit on both sides, so it is dimensionless and bounded. Measured
over the 17 available sessions the pre-11:00 range spans 17.8 to 57.5 pt -- a
3.2x spread -- while net/range spans only -0.67 to +0.86 and never approaches
zero. That is exactly the stability a percentage-of-price lacks.

Every phase reports BOTH raw points and the normalized ratio. Points are kept so
the later strength bands (<15 LOW, 15-30 MEDIUM, >30 STRONG) can be applied in
stage 2.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

TICK = 0.25


@dataclass(frozen=True)
class PhaseWindows:
    """The phase windows in minutes-of-day UTC, as data instead of literals.

    The 11:00 event uses this default set. Another anchor (e.g. the 09:00 open)
    passes the SAME offsets shifted onto its own anchor -- see
    09-10am_open/tools/phase_decompose.py -- so the phase grammar is reusable
    without a second copy of the reading.
    """

    flow_lo: int = 640       # 10:40
    flow_hi: int = 660       # 11:00
    event_min: int = 660     # 11:00
    post_lo: int = 661       # 11:01
    post_hi: int = 687       # 11:27
    priming_lo: int = 655    # 10:55 - priming is the tail of the flow


#: The 11:00 event windows -- kept for external callers that import this name.
#: `decompose()` itself no longer defaults to this -- it requires an explicit
#: `windows=` argument. Sections that need the 11:00 clock pass this explicitly.
DEFAULT_WINDOWS = PhaseWindows()

# Back-compat aliases: external imports of these names keep working.
FLOW_LO = DEFAULT_WINDOWS.flow_lo
FLOW_HI = DEFAULT_WINDOWS.flow_hi
EVENT_MIN = DEFAULT_WINDOWS.event_min
POST_LO = DEFAULT_WINDOWS.post_lo
POST_HI = DEFAULT_WINDOWS.post_hi
PRIMING_LO = DEFAULT_WINDOWS.priming_lo


@dataclass(frozen=True)
class PhaseConfig:
    """All thresholds in normalized units (fraction of pre-11:00 range)."""

    # A move smaller than this fraction of the pre-window range is noise.
    noise_frac: float = 0.15
    # Priming = the tail move must oppose the flow by at least this much.
    priming_min_frac: float = 0.20
    # Post-event reaction must reach this fraction to count as a real reaction.
    post_min_frac: float = 0.25
    # The 11:00 bar must exceed this fraction of the pre-range to be a spike.
    spike_min_frac: float = 0.10
    # Guard against a degenerate pre-window (a near-zero range would make every
    # ratio explode). Below this the session is reported UNSCALABLE.
    min_pre_range_pts: float = 5.0


def _m(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def _win(bars: Sequence[Sequence[Any]], lo: int, hi: int) -> list[Sequence[Any]]:
    return [b for b in bars if lo <= _m(b[0]) < hi]


def _dir(v: float) -> str:
    return "UP" if v > 0 else "DOWN" if v < 0 else "FLAT"


def _hhmm(minute: int) -> str:
    """Minutes-of-day -> 'HH:MM' (UTC), for the human-readable window labels."""
    hh, mm = divmod(int(minute) % (24 * 60), 60)
    return f"{hh:02d}:{mm:02d}"


def decompose(bars: Sequence[Sequence[Any]], *, windows: PhaseWindows,
              cfg: PhaseConfig = PhaseConfig()) -> dict[str, Any]:
    """Read the event at `windows` as a phase sequence, normalized by the pre-range.

    `windows` is REQUIRED and keyword-only (no default). A default window is how
    one section silently measures another section's clock. Pass a `PhaseWindows`
    explicitly -- 09-10am_open/tools/phase_decompose.py passes a shifted window.
    """
    flow = _win(bars, windows.flow_lo, windows.flow_hi)
    post = _win(bars, windows.post_lo, windows.post_hi)
    spike = _win(bars, windows.event_min, windows.event_min + 1)
    if len(flow) < 10 or not post or not spike:
        return {"status": "INSUFFICIENT_DATA", "scalable": False, "denominator": 0}

    f_high, f_low = max(b[2] for b in flow), min(b[3] for b in flow)
    f_open, f_close = flow[0][1], flow[-1][4]
    f_range = f_high - f_low

    if f_range < cfg.min_pre_range_pts:
        return {"status": "UNSCALABLE", "scalable": False,
                "pre_range_pts": round(f_range, 2),
                "reason": f"pre-{_hhmm(windows.flow_hi)} range {f_range:.1f}pt "
                          f"below the {cfg.min_pre_range_pts}pt floor; "
                          f"ratios would explode",
                "denominator": len(flow)}

    def norm(v: float) -> float:
        return round(v / f_range, 3)

    # ---- FLOW: the DOMINANT excursion, not the net -----------------------
    # The net across 10:40-11:00 hides both halves of the move. Aug-18 closed
    # the window +2.25pt -- a dead flat net -- while falling 37pt and then
    # rallying 41pt inside it. Reading the net gave "UP, flat, nothing" where
    # the actual structure is a DOWN trend with an UP rally into the event.
    # So FLOW is the larger of the two excursions from the opening price, which
    # is what the eye reads as "the direction the market was going".
    up_exc = f_high - f_open
    dn_exc = f_open - f_low
    if abs(up_exc) >= abs(dn_exc):
        flow_dir, flow_pts, flow_extreme = "UP", up_exc, f_high
    else:
        flow_dir, flow_pts, flow_extreme = "DOWN", dn_exc, f_low
    f_net = f_close - f_open        # still reported, but not used for direction

    # ---- PRIMING: the counter-move into 11:00 ---------------------------
    # Measured from the flow extreme to the 10:59 close: the rally or pullback
    # that set up the event. Aug-18 rallied 41pt off the low into 11:00.
    priming_pts = f_close - flow_extreme
    priming_dir = _dir(priming_pts)
    priming_frac = norm(priming_pts)
    priming_opposes = (priming_dir != "FLAT" and flow_dir != "FLAT"
                       and priming_dir != flow_dir)
    priming_utc = flow[-1][0].strftime("%H:%M")

    # ---- SPIKE: the 11:00 bar -------------------------------------------
    s = spike[0]
    s_body = s[4] - s[1]
    s_range = s[2] - s[3]
    spike_dir = _dir(s_body) if abs(s_body) > 0 else _dir(s[4] - bars[[i for i, b in
              enumerate(bars) if _m(b[0]) < windows.event_min][-1]][4])
    spike_frac = norm(s_range)
    spike_real = spike_frac >= cfg.spike_min_frac

    # ---- POST: the reaction ---------------------------------------------
    # Signed excursion from the 11:00 close, in the spike's direction.
    anchor = s[4]
    if spike_dir == "UP":
        adv = max(b[2] for b in post)
        post_pts = adv - anchor
    elif spike_dir == "DOWN":
        adv = min(b[3] for b in post)
        post_pts = anchor - adv
    else:
        adv = post[-1][4]
        post_pts = adv - anchor
    post_frac = norm(post_pts)
    post_dir = _dir(post_pts)
    post_real = abs(post_frac) >= cfg.post_min_frac
    post_adv_utc = next(b[0].strftime("%H:%M") for b in post
                        if (b[2] if spike_dir == "UP" else b[3]) == adv)

    # ---- RESIDUAL: direction still standing at 11:27 ---------------------
    resid_net = post[-1][4] - f_close
    resid_dir = _dir(resid_net)
    resid_frac = norm(resid_net)

    # human-readable labels derived from `windows` -- the section's own clock.
    flow_label = f"{_hhmm(windows.flow_lo)}-{_hhmm(windows.flow_hi)}"
    post_label = f"{_hhmm(windows.post_lo)}-{_hhmm(windows.post_hi)}"
    resid_label = f"to {_hhmm(windows.post_hi)}"
    norm_name = f"pre_{_hhmm(windows.event_min).replace(':', '_')}_range_pts"

    # ---- Recovery attempts inside POST ------------------------------------
    # The user counts these explicitly on Aug-18 ("three separate occasions
    # where the market tries to recover but eventually goes down").
    attempts, recovery_holds = _count_recoveries(post, anchor, spike_dir,
                                                 f_range, cfg)

    return {
        "status": "OK",
        "scalable": True,
        "denominator": len(flow),
        "normalizer": {
            "name": norm_name,
            "value": round(f_range, 2),
            "rationale": "same unit on both sides; spans 17.8-57.5pt across "
                         "sessions while net/range stays within -0.67..+0.86",
        },
        "flow": {
            "window": flow_label,
            "direction": flow_dir,
            "pts": round(flow_pts, 2),
            "frac": norm(flow_pts),
            "extreme": round(flow_extreme, 2),
            "net_pts": round(f_net, 2),
            "net_frac": norm(f_net),
            "range_pts": round(f_range, 2),
            "open": round(f_open, 2), "close": round(f_close, 2),
            "high": round(f_high, 2), "low": round(f_low, 2),
        },
        "priming": {
            "direction": priming_dir,
            "opposes_flow": priming_opposes,
            "pts": round(priming_pts, 2),
            "frac": priming_frac,
            "detected": priming_opposes and abs(priming_frac) >= cfg.priming_min_frac,
            "last_bar_utc": priming_utc,
        },
        "spike": {
            "utc": s[0].strftime("%H:%M"),
            "direction": spike_dir,
            "body_pts": round(s_body, 2),
            "range_pts": round(s_range, 2),
            "range_frac": spike_frac,
            "is_real_spike": spike_real,
            "volume": s[5],
        },
        "post": {
            "window": post_label,
            "direction": post_dir,
            "pts": round(post_pts, 2),
            "frac": post_frac,
            "is_real_reaction": post_real,
            "adverse_utc": post_adv_utc,
            "recovery_attempts": attempts,
            "recovery_holds": recovery_holds,
        },
        "residual": {
            "window": resid_label,
            "direction": resid_dir,
            "net_pts": round(resid_net, 2),
            "frac": resid_frac,
        },
        "sequence": [flow_dir, priming_dir, spike_dir, post_dir, resid_dir],
        "cfg": {"noise_frac": cfg.noise_frac,
                "priming_min_frac": cfg.priming_min_frac,
                "post_min_frac": cfg.post_min_frac,
                "spike_min_frac": cfg.spike_min_frac,
                "status": "unvalidated"},
    }


def _count_recoveries(post: Sequence[Sequence[Any]], anchor: float,
                      spike_dir: str, f_range: float,
                      cfg: PhaseConfig) -> tuple[int, int]:
    """Count recovery attempts against the event, and how many held.

    An attempt is a counter-move of at least `noise_frac` of the pre-range that
    fails to sustain. `recovery_holds` counts attempts that were followed by a
    fresh extension in the event direction -- the difference between "tried to
    recover" and "recovered".
    """
    thresh = cfg.noise_frac * f_range
    attempts = holds = 0
    in_counter = False
    counter_start: float | None = None
    for b in post:
        delta = (b[4] - anchor) if spike_dir == "UP" else (anchor - b[4])
        adverse = delta < -thresh
        if adverse and not in_counter:
            in_counter = True
            attempts += 1
            counter_start = delta
        elif not adverse and in_counter:
            in_counter = False
            if counter_start is not None and delta <= counter_start:
                holds += 1
            counter_start = None
    return attempts, holds
