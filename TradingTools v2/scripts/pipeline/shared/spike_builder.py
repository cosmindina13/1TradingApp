"""ONE cross-day spike builder for every session window.

LIFTED, not rewritten, from `09-10am_open/pipelines/spike_measurements.py`
(itself a mirror of `07-09am_open/pipelines/scan_07_09am.py`). The two
pipelines carried ~330 lines of duplicated `_leg_stats` / `scan` /
`_consumption_stats` / `cluster`; the only real differences between them
were the window literals. Those are now arguments.

Method (identical for every section):

    spike = volume >= SPIKE_X * leave-one-out mean of the SAME clock
            minute on OTHER days (cross-day baseline, needs >=2 samples,
            floor FLOOR). NOT a trailing baseline - a trailing baseline at
            round hours manufactures false positives.
    spike + structure break within NEAR minutes = ONE event (one event
            per minute, kinds merged as a set).
    significant leg = LEG_BARS bars forward, >= MIN_LEG_BARS bars AND
            >= LEG_RANGE_FRAC of the SECTION's own range.
    consumption via shared/consumption.py, anchored on the leg's own
            origin extreme, resolution runs to `hi`.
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

WHY THE WINDOW IS REQUIRED AND KEYWORD-ONLY
-------------------------------------------
`lo`, `hi` and `pre_roll` have NO defaults. A default window is how one
section silently inherits another section's clock: `shared/event_phase.py`
hardcoded 11:00 windows and every caller that reused it measured 11:00.
Omitting a window here must raise TypeError, not quietly measure the
wrong hours.
"""
from __future__ import annotations
import statistics
from collections import defaultdict
from datetime import time

from . import smc_pyvsmc_package as sms
#: SMC's OWN calibrated instruments. No section may invent its own scale.
from .smc_events import (
    MIN_LEG_BARS,      # a leg must last at least this many bars
    LEG_RANGE_FRAC,    # ... and cover this fraction of the section's range
)
#: Consumption, already calibrated for 11-12am. HELD <50% give-back,
#: PARTIAL 50-99%, FULL >=100%. The 100% CAP is the user's own rule: once a
#: move is fully consumed we stop filtering and call it successful.
from . import consumption as cons

# --- config, all published with the results ---------------------------
FLOOR = 0.20          # ignore minutes whose own-time-of-day mean is tiny
SPIKE_X = 2.0         # volume vs the SAME minute on other days, leave-one-out
NEAR = 5              # minutes within which spike & break are "the same event"
LEG_BARS = 10         # bars over which a leg is measured
TOL = 5               # clustering tolerance in minutes
MIN_DAYS = 2          # < 2 distinct days is a unique event -> not reported

KEYS = {"bos_bullish": "BULL", "bos_bearish": "BEAR",
        "choch_bullish": "C-BULL", "choch_bearish": "C-BEAR"}


def _m(ts): return ts.hour * 60 + ts.minute
def _hm(x): return f"{x // 60:02d}:{x % 60:02d}"


def _leg_stats(sel, i, *, section_range=None):
    """Measure the leg that starts at bar `i` using SMC's calibrated tools.

    NO INVENTED THRESHOLD. A leg is NAMED by `smc_events` when it lasts at
    least MIN_LEG_BARS and covers at least LEG_RANGE_FRAC of the section's
    own range. Those are the same constants every other section uses, so
    every section is measured on the project's scale rather than a private
    one.

    ALSO MEASURES CONSUMPTION, with `consumption.measure_wipe`. The anchor is
    the leg that ORIGINATED at this bar - its own extreme and origin price -
    NOT a later unrelated move. An earlier version searched for "the widest
    run after the spike" and re-anchored on it, which reported 100%
    consumption on every single event because the anchor always moved.

    Returns (significant, range_pts, net_pts, leg_bars, consumed_pct, grade).
    """
    win = sel[i:i + LEG_BARS + 1]
    if len(win) < 2:
        return False, 0.0, 0.0, 0, None, None, None, None
    mv = max(x[2] for x in win) - min(x[3] for x in win)
    fwd = win[-1][4] - win[0][4]
    # the section's own range (the section window only, not the pre-roll
    # structure-break context), so the fraction is day-relative not absolute
    if section_range is None:
        sec = list(sel)
    else:
        sec = [x for x in sel
               if section_range[0] <= x[0].time() < section_range[1]]
    if sec:
        whole_hi = max(x[2] for x in sec); whole_lo = min(x[3] for x in sec)
    else:
        whole_hi = max(x[2] for x in sel); whole_lo = min(x[3] for x in sel)
    whole = whole_hi - whole_lo
    frac = (mv / whole) if whole > 0 else 0.0
    legbars = LEG_BARS
    sig = (legbars >= MIN_LEG_BARS) and (frac >= LEG_RANGE_FRAC)

    # ---- consumption, anchored to THIS leg --------------------------
    consumed_pct, grade = None, None
    cons_start_min, lag_min = None, None
    if sig:
        # The anchor must be the leg's TRUE ORIGIN EXTREME - the high before
        # a low (or the low before a high) - not the anchor bar's close.
        # Anchoring on the close made the denominator SMALLER than the real
        # leg (24pt measured against a true 38pt leg in the verified trace),
        # and a denominator smaller than the leg guarantees 100% give-back.
        # Every event read FULL, which is exactly the artifact it looked like.
        if fwd >= 0:
            direction = "UP"
            peak_i = max(range(len(win)), key=lambda k: win[k][2])
            peak_price = win[peak_i][2]
            # origin = lowest LOW seen up to and including the peak
            origin_i = min(range(peak_i + 1), key=lambda k: win[k][3])
            origin_price = win[origin_i][3]
        else:
            direction = "DOWN"
            peak_i = min(range(len(win)), key=lambda k: win[k][3])
            peak_price = win[peak_i][3]
            # origin = highest HIGH seen up to and including the trough
            origin_i = max(range(peak_i + 1), key=lambda k: win[k][2])
            origin_price = win[origin_i][2]
        leg_pts = abs(peak_price - origin_price)
        event = {
            "start_idx": i + origin_i, "end_idx": i + peak_i,
            "start_time": sel[i + origin_i][0], "peak_time": sel[i + peak_i][0],
            "direction": direction, "move_pts": round(leg_pts, 2),
            "origin_price": origin_price, "peak_price": peak_price,
            "minutes": peak_i - origin_i,
            "lookback_bars": peak_i - origin_i,
        }
        # Resolution starts AFTER the leg's own extreme (measure_wipe already
        # steps past end_idx), and runs to `hi` so late events are not
        # truncated and short-circuited into a fake 100%.
        res_idxs = list(range(i + peak_i, len(sel)))
        if len(res_idxs) > 1 and leg_pts > 0:
            try:
                wipe = cons.measure_wipe(sel, event, res_idxs)
                g = cons.grade_wipe(wipe.get("wipe_pct"))
                consumed_pct = wipe.get("wipe_pct")
                grade = g.get("status")
                # WHEN consumption starts, in minutes past midnight. This is
                # the number that lets a live session time a trade: not "was
                # it consumed" but "on the days it was consumed, when did
                # the give-back begin". Measured from the leg's own extreme.
                cat = wipe.get("consumed_at_time")
                if cat is not None:
                    cons_start_min = cat.hour * 60 + cat.minute
                    lag_min = cons_start_min - (sel[i + peak_i][0].hour * 60
                                                + sel[i + peak_i][0].minute)
                else:
                    cons_start_min, lag_min = None, None
            except Exception:
                consumed_pct, grade = None, None
                cons_start_min, lag_min = None, None
    return (sig, round(mv, 2), round(fwd, 2), legbars, consumed_pct, grade,
            cons_start_min, lag_min)


def _scan(sessions, *, lo, hi, pre_roll, section_range):
    """Build the per-event rows for one section window.

    `pre_roll` is the structure-break context start: structure_breaks needs
    lookback to judge a break at `lo`, so the selection starts earlier than
    the section. Only breaks/spikes inside [lo, hi) become events, and the
    significance denominator comes from `section_range` (or the whole
    selection when it is None).
    """
    slot = defaultdict(list)
    for d, bars in sessions.items():
        for b in bars:
            slot[(b[0].hour, b[0].minute)].append(b[5])

    # Section's OWN average volume (the "rest of that section" baseline the
    # spike column is measured against). One mean per section, so a section
    # that defines "average" differently stays self-consistent.
    sec_vols = [b[5] for bars in sessions.values() for b in bars
                if lo <= b[0].time() < hi]
    section_mean = (sum(sec_vols) / len(sec_vols)) if sec_vols else 0.0

    events = []
    for d, bars in sorted(sessions.items()):
        # pre-roll context before the window: structure_breaks needs lookback
        # to judge a break at `lo`, and the section range itself is computed
        # over `section_range` only inside _leg_stats.
        sel = [b for b in bars if pre_roll <= b[0].time() < hi]
        if not sel:
            continue
        st = sms.structure_breaks(sel, window=2, break_mode="close")
        breaks = {}
        for k, lab in KEYS.items():
            for i in (st.get(k) or []):
                if 0 <= i < len(sel):
                    ts = sel[i][0]
                    if lo <= ts.time() < hi:
                        # ONE event per minute, with all its kinds. Four kinds
                        # on the same bar are a single structure change, not
                        # four - counting them four times inflated breaks 197
                        # -> 311 and made every range look ubiquitous.
                        breaks.setdefault(_m(ts), set()).add(lab)
        breaks = {m: sorted(v) for m, v in breaks.items()}
        spikes = set()
        for b in bars:
            ts, v = b[0], b[5]
            if not (lo <= ts.time() < hi):
                continue
            same = slot[(ts.hour, ts.minute)]
            if len(same) < 2:
                continue
            base = (sum(same) - v) / (len(same) - 1)
            if base >= FLOOR and v >= SPIKE_X * base:
                spikes.add(_m(ts))

        bmins = sorted(breaks)
        for m in sorted(spikes):
            v = next((b[5] for b in bars if _m(b[0]) == m), 0)
            near = [x for x in bmins if abs(x - m) <= NEAR]
            kind = sorted({k for x in near for k in breaks[x]})
            # Size the move with SMC's OWN calibrated instruments rather than
            # an invented points threshold. `retrace` reports give-back in
            # points AND as a fraction of the leg; a move counts as
            # significant when the leg clears LEG_RANGE_FRAC of the section
            # range and lasts MIN_LEG_BARS. Both are section constants.
            mi = next((i for i, b in enumerate(sel) if _m(b[0]) == m), 0)
            sig, mv, fwd, lb, cpct, cg, cmin, clag = _leg_stats(
                sel, mi, section_range=section_range)
            events.append({
                "date": d, "minute": m, "spike": True, "kinds": kind,
                "spike_volume": v, "section_mean_volume": round(section_mean, 1),
                "has_break": bool(near),
                "lag": (min(near, key=lambda x: abs(x - m)) - m) if near else None,
                "move_pts": round(mv, 2), "net_pts": round(fwd, 2),
                "up_first": (fwd > 0) if sig else None,
                "significant": sig, "leg_bars": lb,
                "leg_dir": ("UP" if fwd > 0 else "DOWN") if sig else None,
                "consumed_pct": cpct, "consumed_grade": cg,
                "cons_start_min": cmin, "cons_lag_min": clag,
                "cls": "BOTH" if (near and sig) else "VOL_ONLY",
            })
        for m in bmins:
            if any(abs(m - s) <= NEAR for s in spikes):
                continue
            bi = next(i for i, b in enumerate(sel) if _m(b[0]) == m)
            sig, mv, fwd, lb, cpct, cg, cmin, clag = _leg_stats(
                sel, bi, section_range=section_range)
            events.append({
                "date": d, "minute": m, "spike": False,
                "spike_volume": None, "section_mean_volume": round(section_mean, 1),
                "kinds": breaks[m], "has_break": True, "lag": None,
                "move_pts": round(mv, 2), "net_pts": round(fwd, 2),
                "up_first": (fwd > 0) if sig else None,
                "significant": sig, "leg_bars": lb,
                "leg_dir": ("UP" if fwd > 0 else "DOWN") if sig else None,
                "consumed_pct": cpct, "consumed_grade": cg,
                "cons_start_min": cmin, "cons_lag_min": clag,
                "cls": "BOTH" if sig else "PRICE_ONLY",
            })
    return events


def _consumption_stats(ev):
    """Aggregate consumption for a set of events.

    Consumed % is reported ONLY over events where a consumption figure
    exists, and that denominator is published beside every number. A mean
    of a graded field is meaningless on its own, so HELD / PARTIAL / FULL
    counts are always shown with their own n.
    """
    got = [e for e in ev if e.get("consumed_pct") is not None]
    if not got:
        return {"n_consumed_measured": 0, "consumed_mean_pct": None,
                "consumed_median_pct": None, "grades": {}}
    vals = [e["consumed_pct"] for e in got]
    grades = defaultdict(int)
    for e in got:
        grades[e.get("consumed_grade") or "?"] += 1
    n = len(got)

    # --- direction split: UP legs and DOWN legs are DIFFERENT questions ---
    by_dir = {}
    for d in ("UP", "DOWN"):
        sub = [e for e in got if e.get("leg_dir") == d]
        if not sub:
            by_dir[d] = {"n": 0}
            continue
        g2 = defaultdict(int)
        for e in sub:
            g2[e.get("consumed_grade") or "?"] += 1
        by_dir[d] = {
            "n": len(sub),
            "consumed_mean_pct": round(sum(e["consumed_pct"] for e in sub) / len(sub), 1),
            "consumed_median_pct": round(statistics.median([e["consumed_pct"] for e in sub]), 1),
            "grades": {k: f"{v}/{len(sub)}" for k, v in sorted(g2.items())},
        }

    # --- when does the give-back START? (the timing number) ---
    starts = [e["cons_start_min"] for e in got if e.get("cons_start_min") is not None]
    lags = [e["cons_lag_min"] for e in got if e.get("cons_lag_min") is not None]
    timing = {"n_timed": len(starts)}
    if starts:
        timing["cons_start_median_hm"] = _hm(round(statistics.median(starts)))
        timing["cons_start_mean_min"] = round(sum(starts) / len(starts))
        timing["cons_start_median_min"] = round(statistics.median(starts))
        if lags:
            timing["lag_median_min"] = round(statistics.median(lags))
            timing["lag_mean_min"] = round(sum(lags) / len(lags), 1)
    return {
        "n_consumed_measured": n,
        "consumed_mean_pct": round(sum(vals) / n, 1),
        "consumed_median_pct": round(statistics.median(vals), 1),
        "grades": {k: f"{v}/{n}" for k, v in sorted(grades.items())},
        "by_direction": by_dir,
        "timing": timing,
    }


def cluster(events, cls, minutes_of):
    """Cluster ONE class of events on the clock. Keep n_days >= MIN_DAYS."""
    slots = defaultdict(list)
    for e in events:
        if e["cls"] != cls:
            continue
        slots[minutes_of(e)].append(e)
    keys = sorted(slots)
    if not keys:
        return []
    # COMPLETE-LINKAGE, same rule as shared/spike_recurrence. Chaining
    # (single-linkage) let 07:00 -> 07:05 -> 07:10 -> ... collapse a whole
    # section into one meaningless "cluster". Completeness bounds a
    # cluster's SPREAD to TOL, so a returned range is genuinely narrow and
    # its width is reported beside it.
    groups, cur = [], [keys[0]]
    for k in keys[1:]:
        if k - cur[0] <= TOL:
            cur.append(k)
        else:
            groups.append(cur); cur = [k]
    groups.append(cur)
    out = []
    for g in groups:
        ev = [e for k in g for e in slots[k]]
        dates = sorted({e["date"] for e in ev})
        if len(dates) < MIN_DAYS:
            continue
        sig = [e for e in ev if e["significant"]]
        # up-first is computed from EVERY event's net direction, so the column
        # is always populated. Restricted to significant events it was blank on
        # the VOL_ONLY / PRICE_ONLY tables, which is exactly where the reader
        # needs it most.
        ups = [e for e in ev if e["net_pts"] > 0]
        # Events per DAY, plus the busiest single day. The mean alone hides
        # whether a range fires once on 10 days or 5 times on 2.
        by_day = defaultdict(int)
        for e in ev:
            by_day[e["date"]] += 1
        ratios = [e["spike_volume"] / e["section_mean_volume"]
                  for e in ev
                  if e.get("spike_volume") and e.get("section_mean_volume")]
        out.append({
            "start": _hm(g[0]), "end": _hm(g[-1] + 1),
            "width_min": g[-1] - g[0] + 1,
            "n_days": len(dates), "dates": dates,
            "n_events": len(ev),
            "mean_move_pts": round(sum(e["move_pts"] for e in ev) / len(ev), 1),
            "max_move_pts": round(max(e["move_pts"] for e in ev), 1),
            "n_events_per_day": round(len(ev) / len(dates), 1),
            "spike_vs_section_mean": (round(sum(ratios) / len(ratios), 2)
                                      if ratios else None),
            "busiest_day": max(by_day.values()),
            "up_first": f"{len(ups)}/{len(ev)}" if ev else None,
            "n_significant": len(sig),
            **_consumption_stats(ev),
        })
    out.sort(key=lambda r: (-r["n_days"], r["start"]))
    return out


def build_spike_events(sessions, *, lo: time, hi: time, pre_roll: time,
                       section_range=None) -> dict:
    """Build every spike event, total, cluster, consumption and length stat.

    `sessions` maps a date-string to a bar list of
    `(ts, open, high, low, close, volume)` tuples - the caller owns the
    population (a section that filters its own sessions must keep doing so).

    Windows are REQUIRED keyword arguments with no defaults:
      lo            first minute that can produce an event
      hi            exclusive end of the event window (and of resolution)
      pre_roll      structure-break context start, earlier than `lo`
      section_range significance denominator window, or None to use the
                    whole selection including pre-roll (the 07-09am rule).
                    A `(a, b)` pair uses `a <= time < b` (the 09-10am rule).

    Returns exactly: `events`, `totals`, `clusters`, `consumption`, `length`.
    """
    events = _scan(sessions, lo=lo, hi=hi, pre_roll=pre_roll,
                   section_range=section_range)
    legs = [e["move_pts"] for e in events if e["cls"] == "BOTH"]
    return {
        "events": events,
        "totals": {
            "events": len(events),
            "spikes": sum(1 for e in events if e["spike"]),
            "breaks": sum(1 for e in events if e["has_break"]),
            "BOTH": sum(1 for e in events if e["cls"] == "BOTH"),
            "VOL_ONLY": sum(1 for e in events if e["cls"] == "VOL_ONLY"),
            "PRICE_ONLY": sum(1 for e in events if e["cls"] == "PRICE_ONLY"),
        },
        "consumption": _consumption_stats(events),
        "length": {
            "n": len(legs),
            "median_move_pts": round(statistics.median(legs), 1) if legs else None,
            "mean_move_pts": round(sum(legs) / len(legs), 2) if legs else None,
            "max_move_pts": round(max(legs), 2) if legs else None,
        },
        "clusters": {k: cluster(events, k, lambda e: e["minute"])
                     for k in ("BOTH", "VOL_ONLY", "PRICE_ONLY")},
    }
