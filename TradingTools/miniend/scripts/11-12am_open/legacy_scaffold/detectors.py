"""Rudimentary 11-12am event detectors.

Five independent measurements, all clock-parameterised. Built deliberately
rudimentary: every threshold is a parameter, every result carries its own
denominator, and a zero result is a reported outcome rather than a silent drop.

These are the building blocks named in what_i_noticed.md:

  D1  spike_gate        volume expansion at 11:00 relative to the run-up before
  D2  consumption       how much of the 11:00-11:30 move is given back
  D3  midday_event      the 12:00 volume expansion
  D4  slot_displacement magnitude of movement in each clock slot (no direction
                        claim -- 11:25 is 11/17 up, which is a coin flip)
  D5  v_shape           two-leg V / reverse-V over the opening split

Bar row contract: `(bucket, open, high, low, close, volume)`, points, UTC.

All thresholds are FIRST ESTIMATES from a 17-day probe. Results carry
`status: unvalidated`. Nothing here predicts direction.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

TICK = 0.25


def _min_of(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def _slice(bars: Sequence[Sequence[Any]], lo: int, hi: int) -> list[Sequence[Any]]:
    """Half-open minute-of-day window [lo, hi)."""
    return [b for b in bars if lo <= _min_of(b[0]) < hi]


# ---------------------------------------------------------------------------
# D1 - 11:00 volume spike gate
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class SpikeGateConfig:
    event_min: int = 660            # 11:00
    baseline_lo: int = 655          # 10:55
    baseline_hi: int = 660
    threshold: float = 1.3          # x baseline mean volume
    strong_threshold: float = 1.5


def detect_spike_gate(bars: Sequence[Sequence[Any]], cfg: SpikeGateConfig = SpikeGateConfig()
                      ) -> dict[str, Any]:
    """Compare the event bar's volume against the preceding baseline window.

    This is a GATE, not a parallel detector: downstream rates should be reported
    conditioned on `fired`, with both denominators shown.
    """
    base = _slice(bars, cfg.baseline_lo, cfg.baseline_hi)
    ev = _slice(bars, cfg.event_min, cfg.event_min + 1)
    if not base or not ev:
        return {"fired": False, "status": "INSUFFICIENT_DATA",
                "event_volume": None, "baseline_volume": None, "ratio": None,
                "grade": "UNKNOWN", "denominator": 0,
                "cfg": {"threshold": cfg.threshold, "status": "unvalidated"}}

    bmean = sum(b[5] for b in base) / len(base)
    ratio = ev[0][5] / bmean if bmean > 0 else None
    if ratio is None:
        return {"fired": False, "status": "ZERO_BASELINE", "ratio": None,
                "event_volume": ev[0][5], "baseline_volume": bmean,
                "grade": "UNKNOWN", "denominator": len(base),
                "cfg": {"threshold": cfg.threshold, "status": "unvalidated"}}

    grade = ("STRONG" if ratio >= cfg.strong_threshold else
             "MODERATE" if ratio >= cfg.threshold else "NONE")
    return {
        "fired": ratio >= cfg.threshold,
        "status": "OK",
        "event_utc": ev[0][0].strftime("%H:%M"),
        "event_volume": ev[0][5],
        "baseline_volume": round(bmean, 1),
        "baseline_bars": len(base),
        "ratio": round(ratio, 3),
        "grade": grade,
        "denominator": len(base),
        "cfg": {"threshold": cfg.threshold, "strong": cfg.strong_threshold,
                "status": "unvalidated"},
    }


# ---------------------------------------------------------------------------
# D2 - consumption of the 11:00-11:30 move
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ConsumeConfig:
    move_lo: int = 660              # 11:00
    move_hi: int = 690              # 11:30
    resolve_hi: int = 720           # measure giveback out to 12:00
    min_move_pts: float = 10.0      # floor; below this a ratio is meaningless
    half_pct: float = 50.0
    full_pct: float = 100.0


def detect_consumption(bars: Sequence[Sequence[Any]], cfg: ConsumeConfig = ConsumeConfig()
                       ) -> dict[str, Any]:
    """How much of the 11:00-11:30 displacement is given back by 12:00.

    MEASURE NOTE, important and previously got wrong:
    The instrument is the adverse EXCURSION from the 11:30 close, not the net
    displacement of 11:30-12:00. A continued trend plus a partial giveback nets
    to "same sign" and hides consumption entirely.

    The divide by move size is why `min_move_pts` exists: 7 of 17 days have a
    near-zero 11:00-11:30 move, and a 0.5pt move giving back 2pt would otherwise
    score 400%. Days under the floor are reported as EXCLUDED, not as zeros.
    """
    mv = _slice(bars, cfg.move_lo, cfg.move_hi)
    after = _slice(bars, cfg.move_hi, cfg.resolve_hi)
    if len(mv) < 2 or not after:
        return {"status": "INSUFFICIENT_DATA", "eligible": False, "denominator": 0,
                "giveback_pct": None, "grade": "UNKNOWN",
                "cfg": {"min_move_pts": cfg.min_move_pts, "status": "unvalidated"}}

    move = mv[-1][4] - mv[0][4]
    if abs(move) < cfg.min_move_pts:
        return {"status": "BELOW_MOVE_FLOOR", "eligible": False, "denominator": 0,
                "move_pts": round(move, 2), "giveback_pct": None, "grade": "UNKNOWN",
                "cfg": {"min_move_pts": cfg.min_move_pts, "status": "unvalidated"}}

    if move > 0:
        adverse = min(b[3] for b in after)
        given = mv[-1][4] - adverse
    else:
        adverse = max(b[2] for b in after)
        given = adverse - mv[-1][4]

    pct = max(0.0, given) / abs(move) * 100.0
    grade = ("CONSUMED" if pct >= cfg.full_pct else
             "MOSTLY_CONSUMED" if pct >= cfg.half_pct else "HELD")
    return {
        "status": "OK",
        "eligible": True,
        "denominator": 1,
        "move_pts": round(move, 2),
        "move_direction": "UP" if move > 0 else "DOWN",
        "origin_close": round(mv[0][4], 2),
        "turn_close": round(mv[-1][4], 2),
        "adverse_extreme": round(adverse, 2),
        "adverse_utc": next(b[0].strftime("%H:%M") for b in after
                            if b[3] == adverse) if move > 0 else
                       next(b[0].strftime("%H:%M") for b in after
                            if b[2] == adverse),
        "given_back_pts": round(max(0.0, given), 2),
        "giveback_pct": round(pct, 1),
        "grade": grade,
        "cfg": {"min_move_pts": cfg.min_move_pts, "half": cfg.half_pct,
                "full": cfg.full_pct, "status": "unvalidated"},
    }


# ---------------------------------------------------------------------------
# D3 - the 12:00 volume event
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class MiddayConfig:
    event_lo: int = 720             # 12:00
    event_hi: int = 730             # 12:10
    baseline_bars: int = 30         # trailing 30 minutes
    threshold: float = 1.5
    strong_threshold: float = 1.8


def detect_midday_event(bars: Sequence[Sequence[Any]], cfg: MiddayConfig = MiddayConfig()
                        ) -> dict[str, Any]:
    """Volume expansion across 12:00-12:10 against the trailing 30 minutes.

    A probe found 1.91x here while the whole preceding hour ran at 0.94-0.95x.
    Note this window extends past the section's 11:00-12:00 frame by design:
    the event is only identifiable with the bars that follow it.
    """
    ev = _slice(bars, cfg.event_lo, cfg.event_hi)
    if not ev:
        return {"fired": False, "status": "INSUFFICIENT_DATA", "denominator": 0,
                "ratio": None, "grade": "UNKNOWN",
                "cfg": {"threshold": cfg.threshold, "status": "unvalidated"}}

    lo = cfg.event_lo - cfg.baseline_bars
    base = _slice(bars, max(lo, 0), cfg.event_lo)
    if not base:
        return {"fired": False, "status": "NO_BASELINE", "denominator": 0,
                "ratio": None, "grade": "UNKNOWN",
                "cfg": {"threshold": cfg.threshold, "status": "unvalidated"}}

    bmean = sum(b[5] for b in base) / len(base)
    emean = sum(b[5] for b in ev) / len(ev)
    ratio = emean / bmean if bmean > 0 else None
    if ratio is None:
        return {"fired": False, "status": "ZERO_BASELINE", "ratio": None,
                "denominator": len(base), "grade": "UNKNOWN",
                "cfg": {"threshold": cfg.threshold, "status": "unvalidated"}}

    grade = ("STRONG" if ratio >= cfg.strong_threshold else
             "MODERATE" if ratio >= cfg.threshold else "NONE")
    return {
        "fired": ratio >= cfg.threshold,
        "status": "OK",
        "event_utc": f"{cfg.event_lo // 60:02d}:{cfg.event_lo % 60:02d}",
        "event_bars": len(ev),
        "event_mean_volume": round(emean, 1),
        "baseline_mean_volume": round(bmean, 1),
        "baseline_bars": len(base),
        "ratio": round(ratio, 3),
        "grade": grade,
        "denominator": len(base),
        "cfg": {"threshold": cfg.threshold, "strong": cfg.strong_threshold,
                "status": "unvalidated"},
    }


# ---------------------------------------------------------------------------
# D4 - per-slot displacement MAGNITUDE
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class SlotConfig:
    slot_minutes: int = 5
    window_lo: int = 660            # 11:00
    window_hi: int = 720            # 12:00


def measure_slots(bars: Sequence[Sequence[Any]], cfg: SlotConfig = SlotConfig()
                  ) -> dict[str, Any]:
    """Displacement per fixed clock slot, as close-to-close movement.

    Reports magnitude AND direction counts, but the section must read it as
    MAGNITUDE ONLY. A probe found 11:25 at 11/17 up -- 65%, barely above a coin
    flip -- so "11:25 goes up" is not a supportable claim even though the median
    is positive.
    """
    slots: list[dict[str, Any]] = []
    a = cfg.window_lo
    while a < cfg.window_hi:
        b = a + cfg.slot_minutes
        cur = _slice(bars, a, b)
        prev = _slice(bars, a - 1, a)
        if len(cur) >= 2 and prev:
            net = cur[-1][4] - prev[0][4]
            rng = max(x[2] for x in cur) - min(x[3] for x in cur)
            path = sum(x[2] - x[3] for x in cur)
            slots.append({
                "slot": f"{a // 60:02d}:{a % 60:02d}-{b // 60:02d}:{b % 60:02d}",
                "start_min": a,
                "net_pts": round(net, 2),
                "abs_pts": round(abs(net), 2),
                "range_pts": round(rng, 2),
                "path_pts": round(path, 2),
                "direction": "UP" if net > 0 else "DOWN" if net < 0 else "FLAT",
                "bars": len(cur),
            })
        a = b
    return {
        "slots": slots,
        "slot_count": len(slots),
        "status": "OK" if slots else "NO_SLOTS",
        "note": "read as magnitude; direction counts are descriptive only",
        "cfg": {"slot_minutes": cfg.slot_minutes, "status": "unvalidated"},
    }


# ---------------------------------------------------------------------------
# D5 - V / reverse-V over the opening split
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class VShapeConfig:
    lo: int = 660                   # 11:00
    split: int = 665                # 11:05
    hi: int = 670                   # 11:10
    flat_pts: float = 6.0
    min_half_pts: float = 6.0


def detect_v_shape(bars: Sequence[Sequence[Any]], cfg: VShapeConfig = VShapeConfig()
                   ) -> dict[str, Any]:
    """Classify the first ten minutes as V, reverse-V, flat, or mixed.

    A V is two halves of equal-and-opposite sign around the 11:05 midpoint. The
    MIXED bucket is reported with the same prominence as the clean labels: a
    probe found 10 of 17 days mixed at a 6pt band, and hiding that would make
    the detector look far better than it is.
    """
    seg = _slice(bars, cfg.lo, cfg.hi)
    if len(seg) < 2:
        return {"label": "UNKNOWN", "status": "INSUFFICIENT_DATA", "denominator": 0,
                "cfg": {"flat_pts": cfg.flat_pts, "status": "unvalidated"}}

    mid = _slice(bars, cfg.lo, cfg.split)
    tail = _slice(bars, cfg.split, cfg.hi)
    if not mid or not tail:
        return {"label": "UNKNOWN", "status": "SPLIT_EMPTY", "denominator": 0,
                "cfg": {"flat_pts": cfg.flat_pts, "status": "unvalidated"}}

    first = mid[-1][4] - mid[0][4]
    second = tail[-1][4] - mid[-1][4]

    if abs(first) < cfg.flat_pts and abs(second) < cfg.flat_pts:
        label = "FLAT"
    elif (abs(first) >= cfg.min_half_pts and abs(second) >= cfg.min_half_pts
          and (first > 0) != (second > 0)):
        label = "V" if first < 0 else "REV_V"
    else:
        label = "MIXED"

    return {
        "label": label,
        "status": "OK",
        "denominator": 1,
        "first_half_pts": round(first, 2),
        "second_half_pts": round(second, 2),
        "midpoint_close": round(mid[-1][4], 2),
        "clean": label in ("V", "REV_V"),
        "cfg": {"flat_pts": cfg.flat_pts, "min_half_pts": cfg.min_half_pts,
                "split": f"{cfg.split // 60:02d}:{cfg.split % 60:02d}",
                "status": "unvalidated"},
    }
