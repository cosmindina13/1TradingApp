"""07-09am section runner: value-change timing, spike consumption, event length.

Answers three questions with ONE command, all built from `shared/` (never
copied, never forked):

  1. WHEN does price change value in 07:00-09:00?   -> SMC_BOS / SMC_CHOCH
     bucketed by clock minute, across every historical session.
  2. When a volume spike fires, is it CONSUMED?      -> shared/consumption
  3. How LONG do events run?                          -> length distribution

CONTRACT NOTES, carried deliberately:
  * half-open UTC windows [lo, hi);
  * every rate prints numerator AND denominator;
  * n < 30 is descriptive only, no recurrence claim;
  * a zero is a result, never a lowered threshold.

CLI dialects the orchestrator speaks: bare positional date, or nothing.
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime, time as dtime
from pathlib import Path
from typing import Any

import duckdb

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from shared import consumption as cons           # noqa: E402
from shared import returns as ret                 # noqa: E402
from shared import smc_events as sme              # noqa: E402
from shared import smc_structure as sms           # noqa: E402
from shared import spike_recurrence as srec       # noqa: E402

DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
INSTRUMENT = "NQ"
REPORTS = Path(__file__).resolve().parent / "reports"

#: the section. Half-open.
WIN_LO, WIN_HI = dtime(7, 0), dtime(9, 0)
#: pre-section reference, used as the SMC lookback so a break at 07:04 is not
#: blind to structure that formed overnight.
PRE_LO, PRE_HI = dtime(6, 0), dtime(7, 0)

MIN_SPIKE_RATIO = 2.0      # strict: only real expansions
SPIKE_TOLERANCE = 5
MIN_SESSIONS = 5


def hm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def to_minute(ts: datetime) -> int:
    return ts.hour * 60 + ts.minute


def load_sessions(db: Path) -> dict[str, list]:
    """Return {date_str: [(ts,o,h,l,c,v)]} for every session with real coverage."""
    con = duckdb.connect(str(db), read_only=True)
    rows = con.execute(
        "select cast(bucket as date) d, bucket, open, high, low, close, volume "
        "from bars_1min where instrument = ? order by d, bucket",
        [INSTRUMENT],
    ).fetchall()
    con.close()
    by_day: dict[Any, list] = defaultdict(list)
    for d, ts, o, h, l, c, v in rows:
        by_day[d].append((ts, o, h, l, c, v or 0))
    # a real session has a full morning; the three rollover days do not
    return {str(d): b for d, b in by_day.items()
            if sum(1 for t, *_ in b if WIN_LO <= t.time() < WIN_HI) >= 115}
# --------------------------------------------------------------------------
# 1. VALUE-CHANGE TIMING  (the causal layer)
# --------------------------------------------------------------------------
def value_change_map(sessions: dict[str, list]) -> dict[str, Any]:
    """Bucket SMC BOS/CHOCH break times by clock minute across all sessions.

    Structure is detected on [06:00, 09:00) so a break at 07:04 sees the
    swings that formed before it. Only breaks that LAND inside 07:00-09:00
    are counted, but the 06:00-07:00 bars are what make them real.
    """
    bos: dict[str, list[str]] = defaultdict(list)
    choch: dict[str, list[str]] = defaultdict(list)
    per_session: list[dict[str, Any]] = []
    errors: list[str] = []

    for d, bars in sorted(sessions.items()):
        sel = [b for b in bars if PRE_LO <= b[0].time() < WIN_HI]
        if not sel:
            continue
        try:
            st = sms.structure_breaks(sel, window=2, break_mode="close")
        except Exception as exc:                      # pyvsmc boundary cases
            errors.append(f"{d}: {type(exc).__name__}: {exc}")
            continue
        counts = {"bos": 0, "choch": 0}
        for field, sink in (("bos", bos), ("choch", choch)):
            for idx in st.get(field, []) or []:
                if not (0 <= idx < len(sel)):
                    continue
                m = to_minute(sel[idx][0])
                if WIN_LO.hour * 60 + WIN_LO.minute <= m < WIN_HI.hour * 60 + WIN_HI.minute:
                    sink[hm(m)].append(d)
                    counts[field] += 1
        per_session.append({"date": d, **counts,
                            "bars_used": len(sel)})

    total = len(per_session)
    rows = []
    for sink, kind in ((bos, "BOS"), (choch, "CHOCH")):
        for minute, days in sink.items():
            rows.append({
                "kind": kind,
                "minute": minute,
                "n_days": len(set(days)),
                "n_sessions": total,
                "rate_pct": round(len(set(days)) / total * 100, 1) if total else None,
                "dates": sorted(set(days)),
            })
    rows.sort(key=lambda r: (-r["n_days"], r["minute"]))
    return {"sessions": total, "events": rows, "per_session": per_session,
            "errors": errors}


# --------------------------------------------------------------------------
# 2. SPIKE -> CONSUMPTION
# --------------------------------------------------------------------------
def spike_consumption(sessions: dict[str, list]) -> dict[str, Any]:
    """For each 07:00-09:00 volume spike, was the move given back?

    The user asked this directly: 'detect if the price gets consumed after a
    price spike'. `consumption.measure_wipe` answers it for a whole event;
    here the event is the window from the spike to the end of the section,
    so the answer is 'did the post-spike run survive to 09:00'.
    """
    cfg = srec.SpikeConfig(spike_ratio=MIN_SPIKE_RATIO,
                           baseline_minutes=30,
                           tolerance_minutes=SPIKE_TOLERANCE,
                           min_sessions=MIN_SESSIONS)
    out: list[dict[str, Any]] = []
    graded = defaultdict(int)
    ladder = defaultdict(int)
    n_sessions = 0

    for d, bars in sorted(sessions.items()):
        n_sessions += 1
        section = [b for b in bars if WIN_LO <= b[0].time() < WIN_HI]
        if not section:
            continue
        for sp in srec.session_spikes(section, cfg):
            i = sp["_idx"] if "_idx" in sp else None
            # session_spikes reports clock strings; re-find the bar index.
            idx = next((k for k, b in enumerate(section)
                        if b[0].strftime("%H:%M") == sp["peak_utc"]), None)
            if idx is None or idx >= len(section) - 1:
                continue
            res_idxs = list(range(idx, len(section)))
            try:
                ev = cons.find_wide_event(section, res_idxs, min_minutes=1,
                                          max_lookback=len(res_idxs))
            except Exception:
                continue
            if not ev:
                continue
            wipe = cons.measure_wipe(section, ev, res_idxs)
            g = cons.grade_wipe(wipe.get("wipe_pct") or 0.0)
            graded[g.get("status", "?")] += 1
            for th in (20, 40, 50, 60, 67, 80, 100):
                if (wipe.get("wipe_pct") or 0.0) >= th:
                    ladder[th] += 1
            out.append({
                "date": d,
                "peak_utc": sp["peak_utc"],
                "peak_ratio": sp.get("peak_ratio"),
                "direction": ev.get("direction"),
                "move_pts": ev.get("move_pts"),
                "event_minutes": ev.get("minutes"),
                "wipe_pct": wipe.get("wipe_pct"),
                "wipe_pts": wipe.get("wipe_pts"),
                "grade": g.get("status"),
                "post_consumption_drift_pts": wipe.get("post_consumption_drift_pts"),
            })

    total = max(1, len(out))
    return {
        "spikes_measured": len(out),
        "sessions": n_sessions,
        "grades": {k: {"n": v, "of": total,
                       "pct": round(v / total * 100, 1)} for k, v in sorted(graded.items())},
        "ladder": {f"{t}pct_given_back": {"n": ladder[t], "of": total,
                                          "pct": round(ladder[t] / total * 100, 1)}
                   for t in (20, 40, 50, 60, 67, 80, 100)},
        "events": out,
    }
# --------------------------------------------------------------------------
# 3. EVENT LENGTH
# --------------------------------------------------------------------------
def event_lengths(sessions: dict[str, list]) -> dict[str, Any]:
    """How long do 07:00-09:00 events actually run?

    Two independent measures, because they answer different questions:
      * spike duration  - how many minutes volume stays expanded;
      * structure event - how many minutes a directional run holds before
        it is given back.
    """
    spike_lens: list[int] = []
    struct_lens: list[int] = []
    per_session: list[dict[str, Any]] = []
    cfg = srec.SpikeConfig(spike_ratio=MIN_SPIKE_RATIO, baseline_minutes=30,
                           tolerance_minutes=SPIKE_TOLERANCE, min_sessions=MIN_SESSIONS)

    for d, bars in sorted(sessions.items()):
        section = [b for b in bars if WIN_LO <= b[0].time() < WIN_HI]
        if not section:
            continue
        sdurs = [sp["duration_bars"] for sp in srec.session_spikes(section, cfg)]
        spike_lens.extend(sdurs)
        evs: list[int] = []
        try:
            res = sme.analyse(section, window=2, box_pct=50.0)
            for s in res.get("structures", []) or []:
                leg = s.get("leg", {})
                if leg.get("named"):
                    evs.append(int(leg.get("bars", 0)))
        except Exception:
            evs = []
        struct_lens.extend(evs)
        per_session.append({"date": d, "spike_durations": sdurs,
                            "named_event_bars": evs})

    def dist(vals: list[int]) -> dict[str, Any]:
        if not vals:
            return {"n": 0}
        return {
            "n": len(vals),
            "min": min(vals), "max": max(vals),
            "median": statistics.median(vals),
            "mean": round(sum(vals) / len(vals), 1),
            "values": sorted(vals),
        }

    return {"spike_duration_bars": dist(spike_lens),
            "named_event_bars": dist(struct_lens),
            "per_session": per_session}


# --------------------------------------------------------------------------
# REPORT
# --------------------------------------------------------------------------
def build_report(db: Path) -> dict[str, Any]:
    sessions = load_sessions(db)
    return {
        "section": "07-09am",
        "window": f"{hm(WIN_LO.hour * 60 + WIN_LO.minute)}-{hm(WIN_HI.hour * 60 + WIN_HI.minute)}",
        "database": str(db),
        "instrument": INSTRUMENT,
        "sessions_used": len(sessions),
        "value_change": value_change_map(sessions),
        "spike_consumption": spike_consumption(sessions),
        "event_lengths": event_lengths(sessions),
        "note": ("Descriptive at n<30. Rates carry numerator and denominator. "
                 "A zero is a result. Round-hour volume readings are data "
                 "artifacts - see INVENTORY.md 3.4."),
    }


def render_markdown(rep: dict[str, Any]) -> str:
    L: list[str] = []
    n = rep["sessions_used"]
    L.append(f"# 07-09am report - {rep['window']} UTC")
    L.append("")
    L.append(f"sessions used: **{n}**   db: `{rep['database']}`")
    L.append(f"config: spike_ratio>={MIN_SPIKE_RATIO}, tolerance {SPIKE_TOLERANCE}min, "
             f"min {MIN_SESSIONS} sessions")
    L.append("")

    vc = rep["value_change"]
    L.append("## 1. WHEN PRICE CHANGES VALUE (SMC_BOS / SMC_CHOCH)")
    L.append("")
    if not vc["events"]:
        L.append("**ZERO events across all sessions.** A zero is a result.")
    else:
        L.append(f"{'minute':<8}{'BOS':>10}{'CHOCH':>10}")
        bos = {e["minute"]: e for e in vc["events"] if e["kind"] == "BOS"}
        cho = {e["minute"]: e for e in vc["events"] if e["kind"] == "CHOCH"}
        for m in sorted(set(bos) | set(cho), key=lambda x: -max(
                bos.get(x, {}).get("n_days", 0), cho.get(x, {}).get("n_days", 0)))[:20]:
            b = bos.get(m)
            c = cho.get(m)
            L.append(f"{m:<8}"
                     f"{(str(b['n_days'])+'/'+str(n)) if b else '-':>10}"
                     f"{(str(c['n_days'])+'/'+str(n)) if c else '-':>10}")
    L.append("")

    sc = rep["spike_consumption"]
    L.append("## 2. SPIKE -> CONSUMPTION")
    L.append("")
    tot = sc["spikes_measured"]
    L.append(f"spikes measured: **{tot}**")
    if tot:
        L.append("")
        L.append("| grade | n | of | % |")
        L.append("|---|---:|---:|---:|")
        for k, v in sc["grades"].items():
            L.append(f"| {k} | {v['n']} | {v['of']} | {v['pct']} |")
        L.append("")
        L.append("ladder (cumulative, % of move given back):")
        L.append("")
        L.append("| threshold | n | of | % |")
        L.append("|---|---:|---:|---:|")
        for k, v in sc["ladder"].items():
            L.append(f"| {k} | {v['n']} | {v['of']} | {v['pct']} |")
    L.append("")

    el = rep["event_lengths"]
    L.append("## 3. EVENT LENGTH (bars = 1 minute)")
    L.append("")
    for key, label in (("spike_duration_bars", "spike duration"),
                       ("named_event_bars", "named structure event")):
        d = el[key]
        L.append(f"**{label}**: " + (
            f"n={d['n']} min={d['min']} median={d['median']} mean={d['mean']} max={d['max']}"
            if d.get("n") else "n=0 - no events"))
    L.append("")
    L.append(f"> {rep['note']}")
    return "\n".join(L)


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("date", nargs="?", help="reserved; this report is cross-session")
    ap.add_argument("--db", type=Path, default=DB_PATH)
    ap.add_argument("--output", type=Path, default=REPORTS / "07-09am.json")
    args = ap.parse_args()

    rep = build_report(args.db)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(rep, indent=2, default=str), encoding="utf-8")
    print(render_markdown(rep))
    print(f"\nwrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
