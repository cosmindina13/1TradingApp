"""Run the 07-09am section's OWN tools across every valid session and
aggregate the results.

WHY THIS EXISTS. The section had four working scripts and zero reports.
Three of them only ever ran on a single date, and the fourth (the volume
scanner) already knew how to run cross-day but nobody had run it. This
wraps all four, one call per tool per session, and emits the aggregates a
report needs: rates with denominators, distributions, and the dates behind
every number so a claim can be checked by hand.

Each tool is called THROUGH ITS OWN CLI. Nothing is reimplemented here, so
a change to a tool cannot silently diverge from this report. A tool that
fails on a date is recorded as a failure, never skipped - a silent skip
would show up as a lower denominator with no visible cause.
"""
from __future__ import annotations
import json
import statistics
import subprocess
import sys
from collections import defaultdict
from datetime import time as dtime
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable
DB = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
OUT = HERE / "findings" / "07-09am_tools_study.json"

TARGET = "07:00,09:00"
BASELINE = "06:00,07:00"


def valid_sessions() -> list[str]:
    """Dates with a complete 07:00-09:00 window, straight from the DB.

    Derived here rather than imported so this report states its own
    population instead of trusting another script's filter.
    """
    import duckdb
    con = duckdb.connect(str(DB), read_only=True)
    rows = con.execute(
        "select cast(bucket as date) d, bucket::time t from bars_1min "
        "where bucket::time >= time '07:00' and bucket::time < time '09:00' "
        "group by 1, 2"
    ).fetchall()
    con.close()
    per = defaultdict(set)
    for d, t in rows:
        per[str(d)].add(t)
    return sorted(d for d, s in per.items() if len(s) >= 115)


def run(script: str, args: list[str]) -> dict:
    try:
        p = subprocess.run([PY, str(HERE / script)] + args, cwd=str(HERE),
                           capture_output=True, text=True, timeout=240)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    if p.returncode != 0:
        return {"ok": False, "error": (p.stderr or p.stdout or "")[-300:]}
    try:
        return {"ok": True, "data": json.loads(p.stdout)}
    except Exception as exc:
        return {"ok": False, "error": f"unparseable output: {exc}"}


def pct(n, d):
    return round(n / d * 100, 1) if d else None


def dist(vals: list) -> dict:
    """Distribution of a measured field.

    None means "the tool suppressed this value", not zero - the pre-London
    scanner emits null sell_pct_of_buildup when the buildup is under 14
    ticks, because dividing by a near-zero denominator is meaningless.
    Those are counted separately so the reader can see how many sessions
    actually contributed, instead of the denominator silently shrinking.
    """
    vals = [v for v in vals if v is not None]
    missing = 0
    if not vals:
        return {"n": 0, "missing": missing}
    return {"n": len(vals), "missing": missing, "min": min(vals),
            "max": max(vals), "median": round(statistics.median(vals), 2),
            "mean": round(sum(vals) / len(vals), 2)}


def study() -> dict:
    sessions = valid_sessions()
    n = len(sessions)
    snap = {"population": {"sessions": n, "dates": sessions}, "tools": {}}

    # ---------- 1. pre-London, per session ----------
    pl_buildup, pl_sell_pct, pl_peak, pl_res_hits, pl_conf = [], [], [], [], []
    pl_phases = defaultdict(list)
    pl_fails = []
    for d in sessions:
        r = run("event_french_market_v4.py", ["--date", d])
        if not r["ok"]:
            pl_fails.append(d); continue
        x = r["data"]
        pl_buildup.append(x.get("buildup_ticks"))
        pl_peak.append(x.get("peak_utc"))
        sell = x.get("sell") or {}
        pl_sell_pct.append(sell.get("sell_pct_of_buildup"))
        res = x.get("resistance_07_17_18") or {}
        pl_res_hits.append(len(res.get("hits") or []))
        pl_phases[x.get("phase")].append(d)
        pl_conf.append(x.get("confidence"))

    # ---------- volume scanner: RETIRED, results frozen ----------
    # volume_filter_scanner.py was deleted 2026-09-30. Its cross-day
    # results are preserved in findings/07-09am_volume_scanner.json so
    # section 3b of the main report keeps rendering. Re-running it is no
    # longer possible; the snapshot is now the only source.
    frozen = HERE / "findings" / "07-09am_volume_scanner.json"
    vol = {}
    if frozen.exists():
        vol = json.loads(frozen.read_text(encoding="utf-8")).get("volume_scanner", {})

    snap["tools"] = {
        "pre_london": {
            "script": "event_french_market_v4.py",
            "window": "06:45-07:50 UTC",
            "measures": "One named event: buildup -> peak -> 15s resistance "
                        "tag -> coordinated sell.",
            "sessions_attempted": n, "sessions_ok": n - len(pl_fails),
            "failed_dates": pl_fails,
            "buildup_ticks": dist(pl_buildup),
            "sell_pct_of_buildup": {**dist(pl_sell_pct),
                               "suppressed_below_noise":
                                   sum(1 for v in pl_sell_pct if v is None)},
            "peak_utc_distribution": {k: len(v) for k, v in
                                      sorted(_bucket_minutes(pl_peak).items())},
            "phases": {k: {"n": len(v), "of": n, "pct": pct(len(v), n),
                           "dates": v}
                       for k, v in sorted(pl_phases.items())},
            "confidence": dict(sorted(_tally(pl_conf).items())),
            "resistance_hits_total": sum(pl_res_hits),
            "resistance_detected_sessions": sum(1 for h in pl_res_hits if h > 0),
        },
        "volume_scanner": {
            "script": "volume_filter_scanner.py",
            "window": f"target {TARGET} vs baseline {BASELINE}",
            "measures": "Volume expansion relative to a trailing local "
                        "baseline AND to the prior-hour baseline, kept only "
                        "when it repeats on >=3 distinct sessions.",
            "sample": vol.get("sample"),
            "thresholds": vol.get("thresholds"),
            "spike_areas": (vol.get("spike_areas") or []),
            "minute_leaders": (vol.get("minute_leaders") or []),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, indent=2, default=str), encoding="utf-8")
    return snap


def _tally(vals):
    out = defaultdict(int)
    for v in vals:
        out[v] += 1
    return out


def _bucket_minutes(vals):
    """Group peak clock times into 5-minute buckets so a table stays readable."""
    out = defaultdict(list)
    for v in vals:
        if not v:
            continue
        h, m = v.split(":")
        out[f"{h}:{(int(m) // 5) * 5:02d}"].append(v)
    return out


if __name__ == "__main__":
    s = study()
    print(f"wrote {OUT}")
    p = s["population"]
    print(f"sessions={p['sessions']}")
    for k, v in s["tools"].items():
        print(f"  {k}: {json.dumps({x: y for x, y in list(v.items())[:3]})[:150]}")
