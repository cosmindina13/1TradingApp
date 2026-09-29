"""
event_measurer.py — GENERAL event-measurement engine (template).

A lean, spec-driven engine that measures turning/decay events along the day
(Pre-London trap today; any future event = just another spec). Resolution-agnostic:
each event declares which bars it wants. `--bars` overrides the default for a
quick 1-min vs 15-sec comparison — precise re-measurement of an event without
editing any logic.

This REPLACES the need to clone & hand-tune per-event scripts. A new event is a
dict in EVENT_SPECS (or its own module). Run all registered events in one pass
with --all => one command per day instead of adjusting the same script repeatedly.

NOTE: pre_london_scanner_v4.py is intentionally left untouched (calibrated reference).
       This engine's `pre_london` spec reproduces v4's logic so results stay comparable.

USAGE:
    /e/1TradingApp/.venv/Scripts/python.exe event_measurer.py --date 2026-08-10 --event pre_london
    /e/1TradingApp/.venv/Scripts/python.exe event_measurer.py --date 2026-08-10 --event pre_london --bars 15sec
    /e/1TradingApp/.venv/Scripts/python.exe event_measurer.py --date 2026-08-10 --all
    /e/1TradingApp/.venv/Scripts/python.exe event_measurer.py --aggregate "2026-07-30,2026-08-03" --event pre_london
    /e/1TradingApp/.venv/Scripts/python.exe event_measurer.py --date 2026-08-10 --event pre_london --now 07:45
"""

import argparse
import json
import sys
from datetime import datetime
import duckdb

DB_PATH = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
TICK = 0.25  # NQ tick size in price points


def event_defaults():
    # Shared defaults so each event only overrides what differs.
    return {
        "window_start": "06:45:00",
        "window_end": "07:50:00",
        "peak_resolution": "1min",      # bars for buildup/peak/sell stage
        "resistance_resolution": "15sec",  # bars for resistance-tag stage
        "resistance_window": ["07:16:00", "07:19:00"],
        "resistance_trailing": ["07:11:00", "07:16:00"],  # vol baseline
        "resistance_body_pct_max": 0.40,
        "resistance_vol_ratio_min": 1.3,
        "resistance_wick_min_ticks": 4,
        "momentum_vol_ratio_min": 1.3,
        "momentum_range_min_ticks": 20,
        # peak/sell / build-up thresholds
        "BUILDUP_MIN_TICKS": 40,
        "BUILDUP_AVGVOL_MAX": 4000,
        "PEAK_BODY_PCT_OF_RANGE": 0.30,
        "PEAK_VOL_RATIO_MIN": 1.5,
        "PEAK_RANGE_RATIO_MIN": 2.0,
        "SELL_BAR_VOL_RATIO_MIN": 2.0,
        "SELL_BAR_ERASE_PCT_MIN": 0.80,
        "RECOVERY_MIN_PCT_OF_BUILDUP": 0.20,
    }


# ---------------------------------------------------------------------------
# RESOLUTION-AWARE THRESHOLD OVERLAYS
# Baseline = event_defaults() (calibrated for 15sec resistance bars).
# Finer bars (5sec) have smaller per-bar wicks/ranges; coarser (1min) have bigger.
# Vol ratios are self-normalizing (bar vol / trailing avg) so they stay baseline.
# ---------------------------------------------------------------------------
RES_THRESHOLDS = {
    "1min": {"resistance_wick_min_ticks": 8, "momentum_range_min_ticks": 40},
    "15sec": {},  # baseline
    "5sec": {"resistance_wick_min_ticks": 2, "momentum_range_min_ticks": 8},
}


# ---------------------------------------------------------------------------
# EVENT REGISTRY — one dict per event. A new event = one new entry; the engine
# and all measurement logic stay shared. Later, events can move to their own
# modules and be imported here (or loaded dynamically).
# ---------------------------------------------------------------------------
EVENT_SPECS = {
    "pre_london": {
        "name": "Pre-London liquidity trap",
        "desc": "Buildup -> peak -> resistance tag (15s) -> coordinated sell",
        **event_defaults(),
    },
    # === TEMPLATE for the next event — copy, rename, adjust window/resolution ===
    # "early_london": {
    #     "name": "Early London open move",
    #     "window_start": "07:50:00",
    #     "window_end": "09:00:00",
    #     "peak_resolution": "1min",
    #     "resistance_resolution": "15sec",
    #     "resistance_window": ["08:00:00", "08:05:00"],
    #     "resistance_trailing": ["07:55:00", "08:00:00"],
    #     **event_defaults(),
    # },
}


# ---------------------------------------------------------------------------
# RESOLUTION-AGNOSTIC BAR FETCH
# ---------------------------------------------------------------------------
def fetch_bars(conn, instrument, date, start, end, resolution, lock_time=None):
    table = {"1min": "bars_1min", "1sec": "bars_1sec", "15sec": "bars_15sec",
             "5sec": "bars_5sec"}[resolution]
    end_ts = f"{date} {end}"
    start_ts = f"{date} {start}"
    if lock_time:
        end_ts = f"{date} {lock_time}"
    return conn.execute(
        f"SELECT bucket, open, high, low, close, volume FROM {table} "
        "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
        [instrument, start_ts, end_ts],
    ).fetchall()


# ---------------------------------------------------------------------------
# STAGE 1 — BUILD-UP & PEAK  (any resolution; operates on the passed bar list)
# ---------------------------------------------------------------------------
def find_peak(bars):
    """Return (peak_idx, peak_high) or (None, None) if peak is first bar."""
    if len(bars) < 2:
        return None, None
    peak_idx = 0
    peak_high = 0.0
    for i, b in enumerate(bars):
        if b[2] > peak_high:  # b[2] = high
            peak_high = b[2]
            peak_idx = i
    if peak_idx == 0:
        return None, None
    return peak_idx, peak_high


# ---------------------------------------------------------------------------
# STAGE 2 — PROGRESSIVE SELL SCAN  (post-peak; any resolution)
# ---------------------------------------------------------------------------
def scan_sell(bars, peak_idx, peak_high, thr, first_open):
    if peak_idx is None or peak_idx >= len(bars) - 1:
        return None

    buildup = bars[:peak_idx + 1]
    buildup_avgvol = max(sum(b[5] for b in buildup) / max(len(buildup), 1), 1)
    buildup_avgrange = max(
        sum((b[2] - b[3]) / TICK for b in buildup) / max(len(buildup), 1), 1)

    # find first sell bar: big range + high vol after peak
    sell_idx = None
    for i in range(peak_idx + 1, len(bars)):
        b = bars[i]
        rng = (b[2] - b[3]) / TICK
        if rng >= 1.5 * buildup_avgrange and b[5] >= 1.5 * buildup_avgvol:
            sell_idx = i
            break
    if sell_idx is None:
        return {"event_ended": False}

    MIN_DROP_TICKS = 10
    WINDOW_MIN = 6

    sell_low = bars[sell_idx][3]
    last_low = sell_low
    window_start = sell_idx + 1
    event_ended = False
    total_scan_min = 0
    scan_windows = []
    denom = max(peak_high - first_open, TICK)  # price units, NOT ticks

    while not event_ended and window_start < len(bars):
        window_end = min(window_start + WINDOW_MIN, len(bars))
        wb = bars[window_start:window_end]
        if not wb:
            break
        window_low = min(b[3] for b in wb)
        total_scan_min = window_end - sell_idx
        drop_ticks = (last_low - window_low) / TICK
        scan_windows.append({
            "window_start_utc": str(bars[window_start][0])[11:16],
            "window_end_utc": str(wb[-1][0])[11:16],
            "low": round(window_low, 2),
            "drop_ticks": round(drop_ticks, 1),
            "continued": drop_ticks >= MIN_DROP_TICKS,
        })
        if drop_ticks >= MIN_DROP_TICKS:
            last_low = window_low
            window_start = window_end
        else:
            event_ended = True

    return {
        "bar_utc": str(bars[sell_idx][0]),
        "sell_range_ticks": round((bars[sell_idx][2] - bars[sell_idx][3]) / TICK, 1),
        "sell_vol_ratio": round(bars[sell_idx][5] / buildup_avgvol, 2),
        "sell_low": round(sell_low, 2),
        "sell_pct_of_buildup": round((peak_high - sell_low) / denom * 100, 1),
        "total_scan_min": total_scan_min,
        "event_ended": event_ended,
        "scan_windows": scan_windows,
        "final_low": round(last_low, 2),
        "total_drop_ticks": round((sell_low - last_low) / TICK, 1),
        "final_pct_of_buildup": round((peak_high - last_low) / denom * 100, 1),
    }


# ---------------------------------------------------------------------------
# STAGE 3 — RESISTANCE TAG / ZONE  (finer bars; rejection + momentum layers)
# ---------------------------------------------------------------------------
def find_resistance_tag(bars_fine, spec, date):
    ws, we = spec["resistance_window"]
    start_ts = f"{date} {ws}"
    end_ts = f"{date} {we}"
    in_window = [b for b in bars_fine if start_ts <= str(b[0]) <= end_ts]
    if not in_window:
        return None

    ts_, te_ = spec["resistance_trailing"]
    trailing = [b for b in bars_fine
                if f"{date} {ts_}" <= str(b[0]) <= f"{date} {te_}"]
    trailing_avgvol = max(sum(b[5] for b in trailing) / max(len(trailing), 1), 1)

    candidates, hits = [], []
    for b in in_window:
        rng = max(b[2] - b[3], 0.01)
        body_pct = abs(b[4] - b[1]) / rng
        vol_ratio = b[5] / trailing_avgvol
        wick_up = (b[2] - max(b[1], b[4])) / TICK
        c = {
            "ts": str(b[0]), "high": b[2], "low": b[3],
            "close": b[4], "open": b[1],
            "body_pct": round(body_pct, 2), "vol_ratio": round(vol_ratio, 2),
            "wick_up_ticks": round(wick_up, 1), "range_ticks": round(rng / TICK, 1),
            "is_resistance": (body_pct <= spec["resistance_body_pct_max"]
                              and vol_ratio >= spec["resistance_vol_ratio_min"]
                              and wick_up >= spec["resistance_wick_min_ticks"]),
        }
        candidates.append(c)
        if c["is_resistance"]:
            hits.append(c)

    momentum = [c for c in candidates
                if c["vol_ratio"] >= spec["momentum_vol_ratio_min"]
                and c["range_ticks"] >= spec["momentum_range_min_ticks"]]
    momentum = [{**c, "is_momentum": True} for c in momentum]

    all_sig = hits + momentum
    zone = {"detected": len(all_sig) > 0, "start_utc": None, "end_utc": None,
            "bar_count": len(all_sig), "high": None, "low": None,
            "range_ticks": 0, "best_vol_ratio": 0, "best_body_pct": 100,
            "rejection_hits": len(hits), "momentum_bars_count": len(momentum)}
    if all_sig:
        zone["start_utc"] = min(s["ts"] for s in all_sig)[11:19]
        zone["end_utc"] = max(s["ts"] for s in all_sig)[11:19]
        zone["high"] = round(max(s["high"] for s in all_sig), 2)
        zone["low"] = round(min(s["low"] for s in all_sig), 2)
        zone["range_ticks"] = round((zone["high"] - zone["low"]) / TICK, 1)
        zone["best_vol_ratio"] = round(max(s["vol_ratio"] for s in all_sig), 2)
        zone["best_body_pct"] = round(min(s["body_pct"] for s in all_sig), 2)

    best = max(candidates, key=lambda c: c["vol_ratio"]) if candidates else None
    return {
        "window_bars_count": len(candidates),
        "trailing_avgvol": round(trailing_avgvol, 0),
        "candidates": candidates, "hits": hits,
        "resistance_detected": len(hits) > 0,
        "best_ts": best["ts"][11:16] if best else None,
        "best_vol_ratio": best["vol_ratio"] if best else None,
        "momentum_bars": momentum, "zone": zone,
    }


# ---------------------------------------------------------------------------
# RUNTIME BAR SELECTION  (handles --bars override + setup for a stage)
# ---------------------------------------------------------------------------
def select_resolutions(spec, override):
    """Return (peak_res, fine_res, do_resistance) honoring --bars override."""
    peak_res = spec.get("peak_resolution", "1min")
    fine_res = spec.get("resistance_resolution", "15sec")
    if override == "1min":
        return "1min", None, False
    if override == "15sec":
        return "15sec", "15sec", True
    if override == "5sec":
        return "5sec", "5sec", True
    if override == "hybrid":  # default per event
        return peak_res, fine_res, True
    return peak_res, fine_res, True  # 'auto' -> event default


# ---------------------------------------------------------------------------
# ANALYZE ONE EVENT FOR ONE DAY
# ---------------------------------------------------------------------------
def analyze_event(date, instrument, event_name, lock_time=None, bars_override=None):
    spec = EVENT_SPECS[event_name]
    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        peak_res, fine_res, do_res = select_resolutions(spec, bars_override)
        # Resolution-aware thresholds: overlay fine-res tuning on the spec for the
        # resistance stage (baseline 15sec stays untouched).
        eff_spec = {**spec, **RES_THRESHOLDS.get(fine_res, {})} if fine_res else spec
        bars_peak = fetch_bars(conn, instrument, date,
                               spec["window_start"], spec["window_end"],
                               peak_res, lock_time)
        bars_fine = (fetch_bars(conn, instrument, date,
                                spec["window_start"], spec["window_end"],
                                fine_res, lock_time)
                     if do_res and fine_res and fine_res != peak_res else
                     (bars_peak if do_res and fine_res else None))
    finally:
        conn.close()

    if not bars_peak:
        return {"date": date, "event": event_name, "error": f"no {peak_res} bars"}

    thr = {k: v for k, v in eff_spec.items() if k in {
        "BUILDUP_MIN_TICKS", "BUILDUP_AVGVOL_MAX", "PEAK_BODY_PCT_OF_RANGE",
        "PEAK_VOL_RATIO_MIN", "PEAK_RANGE_RATIO_MIN", "SELL_BAR_VOL_RATIO_MIN",
        "SELL_BAR_ERASE_PCT_MIN", "RECOVERY_MIN_PCT_OF_BUILDUP"}}

    peak_idx, peak_high = find_peak(bars_peak)
    first_open = bars_peak[0][1]

    base = {
        "date": date, "event": event_name,
        "spec_name": spec["name"],
        "resolution": bars_override or _spec_reso(spec),
        "bar_count": len(bars_peak),
    }
    if peak_idx is None:
        base.update({"phase": "NEUTRAL", "confidence": "NONE"})
        base["error"] = "no peak after first bar"
        return base

    buildup = bars_peak[:peak_idx + 1]
    buildup_ticks = (peak_high - first_open) / TICK
    buildup_start_idx = peak_idx
    for i, b in enumerate(bars_peak):
        if (b[2] - first_open) / TICK >= 4:
            buildup_start_idx = i
            break
    buildup_duration = peak_idx - buildup_start_idx
    buildup_avgvol = sum(b[5] for b in buildup) / max(len(buildup), 1)
    buildup_avgrange = sum((b[2] - b[3]) / TICK for b in buildup) / max(len(buildup), 1)
    peak_bar = bars_peak[peak_idx]
    peak_body_pct = abs(peak_bar[4] - peak_bar[1]) / max((peak_bar[2] - peak_bar[3]) / TICK, 0.01)
    peak_vol_ratio = peak_bar[5] / max(buildup_avgvol, 1)

    sell = scan_sell(bars_peak, peak_idx, peak_high, thr, first_open)
    resistance = find_resistance_tag(bars_fine, eff_spec, date) if do_res else None

    phase, conf = "NEUTRAL", "NONE"
    if buildup_ticks >= thr["BUILDUP_MIN_TICKS"]:
        if resistance and resistance.get("resistance_detected"):
            phase = "RESISTANCE_TAG"
            conf = "WATCH"
            if sell and sell.get("event_ended"):
                phase = "COORDINATED_SELL"
                conf = "HIGH"
        elif sell and sell.get("event_ended"):
            phase = "COORDINATED_SELL"
            conf = "PARTIAL"
        else:
            phase = "BUILDUP"
            conf = "WATCH"

    base.update({
        "peak_utc": str(bars_peak[peak_idx][0])[11:16],
        "buildup_ticks": round(buildup_ticks, 1),
        "buildup_duration_min": buildup_duration,
        "buildup_avgvol": round(buildup_avgvol, 0),
        "buildup_avgrange": round(buildup_avgrange, 1),
        "peak_body_pct": round(peak_body_pct * 100, 0),
        "peak_vol_ratio": round(peak_vol_ratio, 2),
        "sell": sell,
        "resistance": resistance,
        "phase": phase, "confidence": conf,
    })
    return base


def _spec_reso(spec):
    return f"{spec.get('peak_resolution')}" + (f"+{spec.get('resistance_resolution')}"
                                               if spec.get("resistance_resolution") else "")


# ---------------------------------------------------------------------------
# AGGREGATE (multi-day rollup for one event)
# ---------------------------------------------------------------------------
def aggregate(results, event_name):
    spec = EVENT_SPECS[event_name]
    thr = spec.get("BUILDUP_MIN_TICKS", 40)
    valid = [r for r in results if r.get("buildup_ticks", 0) >= thr]
    n = len(valid)
    if n == 0:
        return {"error": "no valid days"}

    durations = [r["buildup_duration_min"] for r in valid]
    resist_hits = sum(1 for r in valid if (r.get("resistance") or {}).get("resistance_detected"))
    sell_hits = sum(1 for r in valid if r.get("sell") and r["sell"].get("event_ended"))
    resist_then_sell = sum(1 for r in valid
                           if (r.get("resistance") or {}).get("resistance_detected")
                           and r.get("sell") and r["sell"].get("event_ended"))
    stalls = []
    for r in valid:
        s = r.get("sell")
        if s and s.get("bar_utc") and r.get("peak_utc"):
            try:
                rt = datetime.strptime(f"2026 {r['peak_utc']}", "%Y %H:%M")
                st = datetime.strptime(s["bar_utc"][:19], "%Y-%m-%d %H:%M:%S")
                stalls.append((st - rt).total_seconds() / 60)
            except Exception:
                pass

    def stats(vals):
        sv = sorted(vals)
        return {"avg": round(sum(sv) / len(sv), 1), "median": sv[len(sv) // 2],
                "min": sv[0] if sv else 0, "max": sv[-1] if sv else 0}

    return {
        "event": event_name,
        "days_analyzed": len(results), "days_with_buildup": n,
        "resistance_detected": f"{resist_hits}/{n} = {resist_hits/n*100:.1f}%",
        "coordinated_sell_confirmed": f"{sell_hits}/{n} = {sell_hits/n*100:.1f}%",
        "sell_after_resistance":
            f"{resist_then_sell}/{max(resist_hits,1)} = {resist_then_sell/max(resist_hits,1)*100:.1f}%",
        "buildup_duration_min": stats(durations),
        "post_peak_stall_min": stats(stalls),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args():
    p = argparse.ArgumentParser(description="General intraday event measurement engine")
    p.add_argument("--date", help="YYYY-MM-DD UTC")
    p.add_argument("--now", help="HH:MM UTC - lock clock")
    p.add_argument("--to", help="HH:MM UTC - review end time")
    p.add_argument("--event", help="Event name (see --events)")
    p.add_argument("--events", action="store_true", help="List registered events")
    p.add_argument("--all", action="store_true", help="Run every registered event for the date")
    p.add_argument("--bars", choices=["auto", "1min", "15sec", "5sec", "hybrid"],
                   default="auto", help="Override bar resolution for this run")
    p.add_argument("--instrument", default="NQ")
    p.add_argument("--aggregate", help="Comma-separated dates (multi-day rollup); needs --event")
    return p.parse_args()


def main():
    args = parse_args()

    if args.events:
        print(json.dumps({k: {"name": v["name"], "desc": v["desc"],
                              "window": f"{v['window_start']}-{v['window_end']}",
                              "resolution": _spec_reso(v)}
                          for k, v in EVENT_SPECS.items()}, indent=2))
        return

    if args.aggregate:
        if not args.event:
            print("ERROR: --aggregate requires --event"); sys.exit(1)
        dates = [d.strip() for d in args.aggregate.split(",")]
        results = [analyze_event(d, args.instrument, args.event, bars_override=args.bars)
                   for d in dates]
        print(json.dumps({"mode": "aggregate", "event": args.event, "window": "per-event",
                          "bars": args.bars, "aggregate": aggregate(results, args.event),
                          "per_day": results}, indent=2, default=str))
        return

    if not args.date:
        print("ERROR: --date (or --aggregate) required"); sys.exit(1)

    lock_time = args.now or args.to

    if args.all:
        out = {}
        for name in EVENT_SPECS:
            out[name] = analyze_event(args.date, args.instrument, name,
                                      lock_time, args.bars)
        print(json.dumps({"mode": "all_events", "date": args.date, "bars": args.bars,
                          "events": out}, indent=2, default=str))
        return

    if not args.event:
        print("ERROR: --event required (or --all / --events); "
              f"registered: {list(EVENT_SPECS)}"); sys.exit(1)

    result = analyze_event(args.date, args.instrument, args.event, lock_time, args.bars)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
