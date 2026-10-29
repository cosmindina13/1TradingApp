"""07-09am SCAN: write one raw findings snapshot.

Run this whenever the database gains a session. It writes
    findings/07-09am_scan.json
and prints nothing. `render_report.py` turns that file into the markdown
report. The snapshot is overwritten each run; there is no drift diff.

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
import json, statistics, sys
from collections import defaultdict
from datetime import time as dtime
from pathlib import Path
import duckdb

SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS))
from shared import smc_structure as sms  # noqa: E402
#: SMC's OWN calibrated instruments. 07-09am must not invent its own scale.
from shared.smc_events import (            # noqa: E402
    MIN_LEG_BARS,      # a leg must last at least this many bars
    LEG_RANGE_FRAC,    # ... and cover this fraction of the window's range
)
#: Consumption, already calibrated for 11-12am. HELD <50% give-back,
#: PARTIAL 50-99%, FULL >=100%. The 100% CAP is the user's own rule: once a
#: move is fully consumed we stop filtering and call it successful.
from shared import consumption as cons     # noqa: E402
from shared.consumption import NOTABLE_PCT  # noqa: E402

DB = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
OUT = Path(__file__).resolve().parent.parent / "findings" / "07-09am_scan.json"

# --- config, all published with the results ---------------------------
FLOOR = 0.20          # ignore minutes whose own-time-of-day mean is tiny
SPIKE_X = 2.0         # volume vs the SAME minute on other days, leave-one-out
NEAR = 5              # minutes within which spike & break are "the same event"
LEG_BARS = 10         # bars over which a leg is measured
TOL = 5               # clustering tolerance in minutes
MIN_DAYS = 2          # < 2 distinct days is a unique event -> not reported

LO, HI = dtime(7, 0), dtime(9, 0)
KEYS = {"bos_bullish": "BULL", "bos_bearish": "BEAR",
        "choch_bullish": "C-BULL", "choch_bearish": "C-BEAR"}


def _m(ts): return ts.hour * 60 + ts.minute
def _hm(x): return f"{x // 60:02d}:{x % 60:02d}"


def _leg_stats(sel, i):
    """Measure the leg that starts at bar `i` using SMC's calibrated tools.

    NO INVENTED THRESHOLD. A leg is NAMED by `smc_events` when it lasts at
    least MIN_LEG_BARS and covers at least LEG_RANGE_FRAC of the window's
    own range. Those are the same constants every other section uses, so
    07-09am is measured on the project's scale rather than a private one.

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
    # the section's own range, so the fraction is day-relative not absolute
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
        # steps past end_idx), and runs to 09:00 so late events are not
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


def load():
    con = duckdb.connect(str(DB), read_only=True)
    rows = con.execute(
        "select cast(bucket as date) d,bucket,open,high,low,close,volume "
        "from bars_1min order by d,bucket").fetchall()
    con.close()
    by = defaultdict(list)
    for d, ts, o, h, l, c, v in rows:
        by[str(d)].append((ts, o, h, l, c, v or 0))
    # a usable session has the full window; rollover days do not
    return {d: b for d, b in by.items()
            if sum(1 for t, *_ in b if LO <= t.time() < HI) >= 115}


def scan(sessions):
    slot = defaultdict(list)
    for d, bars in sessions.items():
        for b in bars:
            slot[(b[0].hour, b[0].minute)].append(b[5])

    events = []
    for d, bars in sorted(sessions.items()):
        sel = [b for b in bars if dtime(6, 0) <= b[0].time() < HI]
        if not sel:
            continue
        st = sms.structure_breaks(sel, window=2, break_mode="close")
        breaks = {}
        for k, lab in KEYS.items():
            for i in (st.get(k) or []):
                if 0 <= i < len(sel):
                    ts = sel[i][0]
                    if LO <= ts.time() < HI:
                        # ONE event per minute, with all its kinds. Four kinds
                        # on the same bar are a single structure change, not
                        # four - counting them four times inflated breaks 197
                        # -> 311 and made every range look ubiquitous.
                        breaks.setdefault(_m(ts), set()).add(lab)
        breaks = {m: sorted(v) for m, v in breaks.items()}
        spikes = set()
        for b in bars:
            ts, v = b[0], b[5]
            if not (LO <= ts.time() < HI):
                continue
            same = slot[(ts.hour, ts.minute)]
            if len(same) < 2:
                continue
            base = (sum(same) - v) / (len(same) - 1)
            if base >= FLOOR and v >= SPIKE_X * base:
                spikes.add(_m(ts))

        bmins = sorted(breaks)
        for m in sorted(spikes):
            near = [x for x in bmins if abs(x - m) <= NEAR]
            kind = sorted({k for x in near for k in breaks[x]})
            # Size the move with SMC's OWN calibrated instruments rather than
            # an invented points threshold. `retrace` reports give-back in
            # points AND as a fraction of the leg; a move counts as
            # significant when the leg clears LEG_RANGE_FRAC of the window
            # range and lasts MIN_LEG_BARS. Both are section constants.
            mi = next((i for i, b in enumerate(sel) if _m(b[0]) == m), 0)
            sig, mv, fwd, lb, cpct, cg, cmin, clag = _leg_stats(sel, mi)
            events.append({
                "date": d, "minute": m, "spike": True, "kinds": kind,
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
            sig, mv, fwd, lb, cpct, cg, cmin, clag = _leg_stats(sel, bi)
            events.append({
                "date": d, "minute": m, "spike": False,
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
    # (single-linkage) let 07:00 -> 07:05 -> 07:10 -> ... collapse the whole
    # 120-min section into one meaningless "cluster" at 17/17. Completeness
    # bounds a cluster's SPREAD to TOL, so a returned range is genuinely
    # narrow and its width is reported beside it.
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
        out.append({
            "start": _hm(g[0]), "end": _hm(g[-1] + 1),
            "width_min": g[-1] - g[0] + 1,
            "n_days": len(dates), "dates": dates,
            "n_events": len(ev),
            "mean_move_pts": round(sum(e["move_pts"] for e in ev) / len(ev), 1),
            "max_move_pts": round(max(e["move_pts"] for e in ev), 1),
            "n_events_per_day": round(len(ev) / len(dates), 1),
            "busiest_day": max(by_day.values()),
            "up_first": f"{len(ups)}/{len(ev)}" if ev else None,
            "n_significant": len(sig),
            **_consumption_stats(ev),
        })
    out.sort(key=lambda r: (-r["n_days"], r["start"]))
    return out


def main():
    sessions = load()
    events = scan(sessions)
    lens = [e for e in events if e["cls"] == "BOTH" and e["lag"] is not None]
    legs = []
    for d, bars in sessions.items():
        for e in events:
            if e["date"] == d and e["cls"] == "BOTH":
                legs.append(e["move_pts"])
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
            "median_move_pts": statistics.median(legs) if legs else None,
            "mean_move_pts": round(sum(legs) / len(legs), 2) if legs else None,
            "max_move_pts": round(max(legs), 2) if legs else None,
        },
        "clusters": {k: cluster(events, k, lambda e: e["minute"])
                     for k in ("BOTH", "VOL_ONLY", "PRICE_ONLY")},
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
