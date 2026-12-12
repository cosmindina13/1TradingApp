"""Four phases, measured against the WHOLE event range (bounded 0-100%).

REPLACES the previous normalization, which was wrong in two ways the user found:

1. SPIKE was a SINGLE bar. Aug-19's 11:00 impulse is ~36pt, not the 8pt the
   report claimed. The initial impulse is several bars, not one.
2. The denominator was the 10:40-11:00 range, but the market keeps moving after
   11:00. POST could then exceed 100% of a range that was already stale, and the
   percentages were not comparable to each other.

THE FIX — one denominator for the whole event
---------------------------------------------
    event_range = high(10:40-11:27) - low(10:40-11:27)

Every phase's magnitude is |move| / event_range. This is bounded at 1.0 by
construction: no single phase can move more than the full event range, so the
number is always 0-100% and can never reach 600%. That is the property the
previous scheme lacked.

It also fixes the "one dominant section reads 90% and the rest 2%" worry only
partly -- that is still possible, and honestly it should be: a day where one
phase really does dominate SHOULD read 90%. The bound is what prevents nonsense,
not the skew.

TWO NUMBERS PER PHASE
---------------------
    magnitude   |move| / event_range, always 0..1, no sign
    direction   UP or DOWN, carries the sign

Averaging happens on the magnitude. Direction is counted separately and never
mixed into a mean, because averaging UP and DOWN signs to "0.1" is meaningless.

    python measure_four_directions.py

WINDOW
------
Event frame 10:40-11:27 UTC, inside section 11:00-12:00 UTC.

POPULATION
----------
17 usable sessions of 20 candidate dates (2026-07-30 ... 2026-09-15), resolved
by `shared/population.usable_sessions`. The three overnight-rollover days
(07-31, 08-05, 08-11) are EXCLUDED, never "missing": they hold no intraday NQ
session at all.

AUTHORITY
---------
    python run_section.py --only opening

is the authoritative run. The script also runs standalone; clock boundaries are
parameters (defaults are the module constants, so nothing moves unflagged).
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))

import duckdb  # noqa: E402
from shared.population import usable_sessions, stamp_population  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)

EVENT_LO, EVENT_HI = 640, 687      # 10:40 - 11:27, the whole event
FLOW_LO, FLOW_HI = 640, 660        # 10:40 - 11:00
SPIKE_LO = 660                      # 11:00
SPIKE_MAX_HI = 667                  # 11:07, hard cap on the spike phase
POST_LO, POST_HI = 664, 687        # 11:04 - 11:27, the aftermath

# A bar that REVERSES the spike by this fraction of the event range ENDS the
# spike phase. This is the fix for the clock-boundary problem.
#
# The bug the user found: a fixed 11:04 cut swallowed the reversal bar. Aug-18
# dropped 3 bars, then 11:03 closed ABOVE where the spike began, and 11:04 read
# +8% -- a small resistance bar recorded as if it were the whole phase. Sep-01's
# 11:03 bar was the reversal and got counted as the last viable spike bar
# instead of ending the phase.
#
# A clock boundary cannot fix this, because the reversal happens at a different
# minute every day. 15-second data would not fix it either: the reversal is
# still a reversal, it just has more bars to be spread across. The phase must be
# cut by PRICE -- by the first bar that gives back the move -- not by time.
REVERSAL_FRAC = 0.30               # 30% of the event range

PHASES = ("FLOW", "PRIMING", "SPIKE", "POST")


def _m(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def _win(bars, lo, hi):
    return [b for b in bars if lo <= _m(b[0]) < hi]


def _dir(v: float) -> str:
    return "UP" if v > 0 else "DOWN" if v < 0 else "FLAT"


def four_directions(bars: Sequence[Sequence[Any]]) -> dict[str, Any]:
    """Four phase directions plus bounded magnitudes, on one shared range."""
    event = _win(bars, EVENT_LO, EVENT_HI)
    flow = _win(bars, FLOW_LO, FLOW_HI)
    if len(event) < 20 or len(flow) < 10:
        return {"status": "INSUFFICIENT_DATA"}

    e_high, e_low = max(b[2] for b in event), min(b[3] for b in event)
    span = e_high - e_low
    if span < 5.0:
        return {"status": "UNSCALABLE", "event_range_pts": round(span, 2)}

    def phase(mv: float, note: str) -> dict[str, Any]:
        pct = abs(mv) / span * 100.0
        return {"direction": _dir(mv), "pts": round(mv, 2),
                # Bounded by construction, but clamp defensively: a rounding
                # artefact must never print 100.4% in a "0-100%" column.
                "pct": round(min(pct, 100.0), 1), "note": note}

    f_open, f_close = flow[0][1], flow[-1][4]
    f_high, f_low = max(b[2] for b in flow), min(b[3] for b in flow)

    # 1. FLOW - dominant excursion from the 10:40 open, not the net.
    up_exc, dn_exc = f_high - f_open, f_open - f_low
    flow_mv = up_exc if abs(up_exc) >= abs(dn_exc) else -dn_exc
    flow_extreme = f_high if flow_mv > 0 else f_low

    # 2. PRIMING - counter-move from the flow extreme into 11:00.
    priming_mv = f_close - flow_extreme

    # 3. SPIKE - the initial impulse, ended by PRICE not by the clock.
    #    Walk forward from 11:00 tracking the running extreme. The phase ends at
    #    the first bar that gives back REVERSAL_FRAC of the event range against
    #    that extreme, or at the hard cap, whichever comes first.
    prev = _win(bars, FLOW_HI - 1, FLOW_HI)
    base = prev[-1][4] if prev else flow[0][4]
    cand = [b for b in bars if SPIKE_LO <= _m(b[0]) < SPIKE_MAX_HI]
    if not cand:
        return {"status": "INSUFFICIENT_DATA"}

    s_hi = s_lo = base
    end_i = len(cand) - 1
    end_reason = "HARD_CAP"
    rev_thresh = REVERSAL_FRAC * span
    for i, b in enumerate(cand):
        # Test this bar's close against the extreme set by the PREVIOUS bars.
        # Testing against an extreme that already includes the current bar lets
        # the bar's own wick hide its own reversal.
        if b[4] <= s_hi - rev_thresh:
            end_i, end_reason = i, "REVERSED_DOWN"
            break
        if b[4] >= s_lo + rev_thresh:
            end_i, end_reason = i, "REVERSED_UP"
            break
        s_hi = max(s_hi, b[2])
        s_lo = min(s_lo, b[3])

    spike = cand[:end_i + 1] if end_reason == "HARD_CAP" else cand[:end_i]
    if not spike:
        spike = cand[:1]
    spike_end_close = spike[-1][4]

    # SPIKE is measured to its EXTREME, not to its closing price.
    #
    # The bug the user found twice: measuring to the close recorded a small
    # residual instead of the move. Sep-01 printed -1% for the spike even
    # though 11:00-11:02 ran +12%/+14%/+13% of the event range, because the
    # phase ended on the 11:03 reversal bar and the close-to-base distance from
    # there was ~0. Sep-02 printed -9% for four large bars because the same
    # arithmetic landed after the move was already given back.
    #
    # Measuring to the extreme is what the user asked for originally:
    # "determine direction for each portion of the event, so you can determine
    # extremes, so you can quantify them as %".
    s_ex_hi = max(b[2] for b in spike)
    s_ex_lo = min(b[3] for b in spike)
    if (s_ex_hi - base) >= (base - s_ex_lo):
        spike_mv = s_ex_hi - base
    else:
        spike_mv = s_ex_lo - base
    spike_extreme = base + spike_mv
    spike_end_utc = spike[-1][0].strftime("%H:%M")

    # 4. POST - from the spike's EXTREME to 11:27, so the walk continues from
    #    where the move actually ended rather than from a bar that already gave
    #    part of it back.
    post_from = cand[end_i][0]
    post = [b for b in bars if _m(b[0]) >= _m(post_from) and _m(b[0]) < POST_HI]
    if not post:
        return {"status": "INSUFFICIENT_DATA"}
    post_mv = post[-1][4] - spike_extreme
    pex = (max(b[2] for b in post) - spike_extreme if post_mv > 0
           else spike_extreme - min(b[3] for b in post) if post_mv < 0
           else post[-1][4] - spike_extreme)

    out = {
        "status": "OK",
        "event_range_pts": round(span, 2),
        "event_high": round(e_high, 2),
        "event_low": round(e_low, 2),
        "event_open_1040": round(f_open, 2),
        "event_close_1127": round(event[-1][4], 2),
        "FLOW": phase(flow_mv, "dominant excursion from the 10:40 open"),
        "PRIMING": phase(priming_mv, "counter-move from the flow extreme into 11:00"),
        "SPIKE": {**phase(spike_mv, "initial impulse, measured to its extreme"),
                  "end_utc": spike_end_utc,
                  "end_reason": end_reason,
                  "bars": len(spike),
                  "extreme": round(spike_extreme, 2)},
        "POST": phase(post_mv, f"from the spike extreme ({spike_end_utc}) to 11:27"),
    }
    out["post_extreme"] = {"direction": _dir(pex),
                            "pct": round(min(abs(pex) / span * 100.0, 100.0), 1)}
    out["sequence"] = " -> ".join(out[k]["direction"] for k in PHASES)

    # ---- CUMULATIVE WALK -------------------------------------------------
    # Each phase starts where the previous one ended, so the four signed values
    # trace the event's shape the way a chart does. 0% = the 10:40 open, and
    # the running total is the net displacement expressed in event-range units.
    #
    # Example the user gave: flow to +84, priming back -79 leaves +5, spike +42
    # leaves +47, post -77 finishes at -30.
    #
    # The running total is NOT bounded to 0-100. A market that travels to the
    # event high, back to the low, and back up again genuinely covers more than
    # one event range, and the walk must be allowed to say so. A final value
    # near zero means the event round-tripped; a large final value means it
    # trended. That distinction is the whole point and clamping would destroy it.
    run = 0.0
    walk: list[dict[str, Any]] = []
    for k in PHASES:
        signed = -out[k]["pct"] if out[k]["direction"] == "DOWN" else out[k]["pct"]
        start = run
        run += signed
        walk.append({
            "phase": k,
            "direction": out[k]["direction"],
            "signed_pct": round(signed, 1),
            "start_pct": round(start, 1),
            "end_pct": round(run, 1),
        })
    out["walk"] = walk
    out["final_pct"] = round(run, 1)
    return out


def fetch(con, date: str) -> list[tuple]:
    return con.execute(
        f"""SELECT bucket,open,high,low,close,volume FROM bars_1min
            WHERE instrument='NQ' AND CAST(bucket AS DATE)=DATE '{date}'
              AND bucket>=CAST('{date} 10:40:00' AS TIMESTAMP)
              AND bucket< CAST('{date} 12:00:00' AS TIMESTAMP)
            ORDER BY bucket""").fetchall()


def main() -> int:
    global EVENT_LO, EVENT_HI, FLOW_LO, FLOW_HI, SPIKE_LO, SPIKE_MAX_HI

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(
        HERE.parent / "reports" / "event_1100_opening.md"))
    ap.add_argument("--json", default=str(
        HERE.parent / "findings" / "event_1100_opening.json"))
    # Clock boundaries are parameters, not laws. Defaults are the module
    # constants, so an unflagged run reproduces every published number.
    ap.add_argument("--event-lo", type=int, default=EVENT_LO)
    ap.add_argument("--event-hi", type=int, default=EVENT_HI)
    ap.add_argument("--flow-lo", type=int, default=FLOW_LO)
    ap.add_argument("--flow-hi", type=int, default=FLOW_HI)
    ap.add_argument("--spike-lo", type=int, default=SPIKE_LO)
    ap.add_argument("--spike-max-hi", type=int, default=SPIKE_MAX_HI)
    args = ap.parse_args()

    EVENT_LO = args.event_lo
    EVENT_HI = args.event_hi
    FLOW_LO = args.flow_lo
    FLOW_HI = args.flow_hi
    SPIKE_LO = args.spike_lo
    SPIKE_MAX_HI = args.spike_max_hi

    con = duckdb.connect(DB, read_only=True)
    days, pop = usable_sessions(con, "bars_1min")
    rows = []
    for d in days:
        bars = fetch(con, d)
        if bars:
            rows.append({"date": d, **four_directions(bars)})
    con.close()

    ok = [r for r in rows if r.get("status") == "OK"]
    if not ok:
        print("no usable sessions")
        return 1
    n = len(ok)

    L: list[str] = []
    add = L.append
    add("# Event 11:00 opening — four-phase read")
    add("")
    add(f"**NQ · {n} of {len(rows)} sessions · all times UTC**")
    add("")
    add("Four phases, each with a direction and a magnitude. Magnitude is "
        "|move| divided by that session's own event range (10:40-11:27 "
        "high-low), so it is dimensionless and bounded 0-100% and can be "
        "averaged across days without one large session distorting the result.")
    add("")

    add("## The four phases")
    add("")
    add("| # | Phase | Window | Reads |")
    add("|---|---|---|---|")
    add("| 1 | FLOW | 10:40-11:00 | direction the market was going into 11:00 |")
    add("| 2 | PRIMING | flow extreme to 11:00 | counter-move into 11:00 that set up the event |")
    add("| 3 | SPIKE | 11:00 to first reversal | the initial impulse, measured to its extreme |")
    add("| 4 | POST | spike extreme to 11:27 | what the market did after the impulse |")
    add("")
    add(f"SPIKE ends on **price**, not the clock: the first bar that gives the move "
        f"back by {REVERSAL_FRAC:.0%} of the event range, or a hard cap at "
        f"{SPIKE_MAX_HI // 60}:{SPIKE_MAX_HI % 60:02d}. It is measured to its "
        "**extreme**, not its close. Per-day spike end times are in the JSON "
        "storage, not here.")
    add("")

    add("## Cumulative walk — the main result")
    add("")
    add("Each phase starts where the previous one ended. **0% is the 10:40 open.** "
        "The sign carries direction. The final column is the running total after "
        "all four phases: where the event left the market.")
    add("")
    add("| Date | FLOW | PRIMING | SPIKE | POST | **final** |")
    add("|---|---|---|---|---|---:|")
    for r in ok:
        cells = [f"{x['signed_pct']:+.0f}%" for x in r["walk"]]
        add(f"| {r['date']} | " + " | ".join(cells) + f" | **{r['final_pct']:+.0f}%** |")
    add("")
    add("The running total is deliberately **not** clamped. Each phase's own move "
        "is bounded 0-100% because it cannot exceed the event range, but the total "
        "can exceed that: a market that runs to the high, back to the low, and up "
        "again has genuinely travelled more than one event range. A final value "
        "near zero means the event round-tripped.")
    add("")

    add("## Final outcome distribution")
    add("")
    buckets = {"<-50%": 0, "-50..-20%": 0, "-20..+20%": 0, "+20..+50%": 0, ">+50%": 0}
    for r in ok:
        f_ = r["final_pct"]
        if f_ < -50: buckets["<-50%"] += 1
        elif f_ < -20: buckets["-50..-20%"] += 1
        elif f_ <= 20: buckets["-20..+20%"] += 1
        elif f_ <= 50: buckets["+20..+50%"] += 1
        else: buckets[">+50%"] += 1
    add("| Final | Days |")
    add("|---|---:|")
    for k, v in buckets.items():
        add(f"| {k} | {v} |")
    add(f"| **total** | **{n}** |")
    add("")

    add("## Raw points, for checking")
    add("")
    add("Points are shown so the percentages can be verified against price. They "
        "are never averaged.")
    add("")
    add("| Date | FLOW | PRIMING | SPIKE | POST | event range |")
    add("|---|---:|---:|---:|---:|---:|")
    for r in ok:
        add(f"| {r['date']} | " + " | ".join(f"{r[k]['pts']:+.1f}" for k in PHASES) +
            f" | {r['event_range_pts']:.1f} |")
    add("")

    add("## Direction counts")
    add("")
    add("| Phase | UP | DOWN | FLAT |")
    add("|---|---:|---:|---:|")
    for k in PHASES:
        u = sum(1 for r in ok if r[k]["direction"] == "UP")
        d = sum(1 for r in ok if r[k]["direction"] == "DOWN")
        f_ = sum(1 for r in ok if r[k]["direction"] == "FLAT")
        add(f"| {k} | {u} | {d} | {f_} |")
    add(f"| **denominator** | {n} | {n} | {n} |")
    add("")

    add("## Average percentage per phase")
    add("")
    add("| Phase | median | mean | min | max | mean when UP | mean when DOWN |")
    add("|---|---:|---:|---:|---:|---:|---:|")
    for k in PHASES:
        v = [r[k]["pct"] for r in ok]
        up = [r[k]["pct"] for r in ok if r[k]["direction"] == "UP"]
        dn = [r[k]["pct"] for r in ok if r[k]["direction"] == "DOWN"]

        def ms(x):
            return f"{statistics.mean(x):.0f}% (n={len(x)})" if x else "n/a (0 days)"

        add(f"| {k} | {statistics.median(v):.0f}% | {statistics.mean(v):.0f}% | "
            f"{min(v):.0f}% | {max(v):.0f}% | {ms(up)} | {ms(dn)} |")
    add("")

    add("## Stage 1 — up/down per session")
    add("")
    add("Direction only, one row per day, kept separate from the normalized "
        "magnitudes above.")
    add("")
    add("| Date | FLOW | PRIMING | SPIKE | POST |")
    add("|---|---|---|---|---|")
    for r in ok:
        add(f"| {r['date']} | " + " | ".join(r[k]["direction"] for k in PHASES) + " |")
    add("")

    add("## Limits")
    add("")
    add(f"- n={n}, descriptive only. The recurrence gate is 30.")
    add("- PRIMING's direction never varies across the available sessions, so a "
        "direction-conditioned average for it is not meaningful by construction.")
    add("- The event range is a definition, not a discovery. It is stable across "
        "these sessions but it is still a choice.")
    add("- No predictive claim is made anywhere in this report.")
    add("")

    out = Path(args.out)
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"report: {out}")

    # ---- JSON storage: the authoritative per-session record ----------------
    store = {
        "tool": "event_1100_opening",
        "instrument": "NQ",
        "generated_from": "measure_four_directions.py",
        "event_window_utc": ["10:40", "11:27"],
        "params": {
            "reversal_frac": REVERSAL_FRAC,
            "spike_max_utc": f"{SPIKE_MAX_HI // 60:02d}:{SPIKE_MAX_HI % 60:02d}",
            "event_lo_utc": f"{EVENT_LO // 60:02d}:{EVENT_LO % 60:02d}",
            "event_hi_utc": f"{EVENT_HI // 60:02d}:{EVENT_HI % 60:02d}",
            "normalizer": "pre+post event high-low (10:40-11:27)",
            "status": "unvalidated",
        },
        "sessions_total": len(rows),
        "sessions_usable": n,
        "sessions": [
            {
                "date": r["date"],
                "event_range_pts": r["event_range_pts"],
                "event_high": r["event_high"],
                "event_low": r["event_low"],
                "open_1040": r["event_open_1040"],
                "close_1127": r["event_close_1127"],
                "directions": {k: r[k]["direction"] for k in PHASES},
                "pct": {k: r[k]["pct"] for k in PHASES},
                "pts": {k: r[k]["pts"] for k in PHASES},
                "walk": {x["phase"]: {"signed_pct": x["signed_pct"],
                                      "start_pct": x["start_pct"],
                                      "end_pct": x["end_pct"]}
                         for x in r["walk"]},
                "final_pct": r["final_pct"],
                "spike_end_utc": r["SPIKE"].get("end_utc"),
                "spike_end_reason": r["SPIKE"].get("end_reason"),
                "spike_bars": r["SPIKE"].get("bars"),
                "spike_extreme": r["SPIKE"].get("extreme"),
                "post_extreme_pct": r["post_extreme"]["pct"],
                "post_extreme_dir": r["post_extreme"]["direction"],
            }
            for r in ok
        ],
        "excluded": [{"date": r["date"], "status": r.get("status")}
                     for r in rows if r.get("status") != "OK"],
    }
    jp = Path(args.json)
    jp.parent.mkdir(exist_ok=True)
    jp.write_text(json.dumps(stamp_population(store, pop), indent=2), encoding="utf-8")
    print(f"storage: {jp}")
    print(f"sessions: {n}/{len(rows)}")
    for r in ok:
        print(f"  {r['date']}: " + " ".join(f"{x['signed_pct']:+.0f}%" for x in r["walk"]) +
              f" -> {r['final_pct']:+.0f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
