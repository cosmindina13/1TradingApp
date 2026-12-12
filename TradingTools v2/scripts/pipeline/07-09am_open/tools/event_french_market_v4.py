"""
pre_london_scanner_v4.py — HYBRID: 1-min trend + 15-sec resistance tag.

CHANGES vs v3:
- SAME 1-min bars for trend buildup / peak / sell detection (v3 logic, unchanged)
- ADDS 15-sec bars fetched in parallel for the resistance-tag window (07:16-07:19)
- Resistance tag uses v2's 15-sec logic: body_pct, wick_up_ticks, vol_ratio per 15-sec bar
- Phase classification unchanged from v3 (BUILDUP -> RESISTANCE_TAG -> COORDINATED_SELL)
- Window: 06:45-07:50 UTC

WHY HYBRID:
- v3's 1-min trend detection is solid (buildup_ticks, peak, progressive-low sell scan)
- v2's 15-sec resistance tag catches wick signatures that 1-min averages away
- Running both in one query pair is cheap; no need for two scripts or manual merging

USAGE:
    /e/1TradingApp/.venv/Scripts/python.exe scripts/pre_london_scanner_v4.py --date 2026-08-10 --to 07:50
    /e/1TradingApp/.venv/Scripts/python.exe scripts/pre_london_scanner_v4.py --aggregate "2026-07-30,2026-08-03,..."
    /e/1TradingApp/.venv/Scripts/python.exe scripts/pre_london_scanner_v4.py --date 2026-08-10 --now 07:45
"""

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
import duckdb
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)

WINDOW_START = "06:45:00"
WINDOW_END = "07:50:00"

RESISTANCE_WINDOW_START = "07:16:00"
RESISTANCE_WINDOW_END = "07:19:00"
RESISTANCE_BODY_PCT_MAX = 0.40
RESISTANCE_VOL_RATIO_MIN = 1.3
RESISTANCE_WICK_MIN_TICKS = 4

# --------------------------------------------------------------------------
# LIVE THRESHOLDS
# --------------------------------------------------------------------------
# Every knob this detector actually applies. There used to be a THRESHOLDS
# dict of EIGHT keys, and SEVEN of them were never read by any code path.
#
# They were v3 leftovers. The worst was `SELL_BAR_VOL_RATIO_MIN: 2.0`: it reads
# like the sell gate, but the sell bar was gated by a bare `1.5` literal three
# functions away, so editing that key to tune the detector changed NOTHING
# while looking like it worked.
#
# They were deleted rather than wired up, deliberately:
#   * enforcing them would re-gate detection and silently retune every rate in
#     this section, on thresholds that were never validated against v4's logic;
#   * `SELL_BAR_ERASE_PCT_MIN` / `RECOVERY_MIN_PCT_OF_BUILDUP` duplicate
#     `shared/consumption.py`, which already measures aftermath and recovery.
#
# The rule this file now follows: if it is not read, it does not exist here.
# Adding a threshold means adding a measurement that consumes it.

#: a buildup must move this many ticks to count as a buildup at all
# SINGLE-SOURCE owner of BUILDUP_MIN_TICKS (see docs/p4_1a.md) — the copies in
# render_parts/report_parts/common.py and 09-10am_open/tools/event_london_opening.py
# must track this value
BUILDUP_MIN_TICKS = 40

#: a candidate sell bar must clear BOTH of these against the buildup means
SELL_BAR_RANGE_RATIO_MIN = 1.5
SELL_BAR_VOL_RATIO_MIN = 1.5

#: the progressive-low scan: how far price must fall inside a window to keep
#: the event alive, and how many bars that window spans
MIN_DROP_TICKS = 10
WINDOW_MIN = 6

#: 15s "momentum" bar -- high volume and a wide range, regardless of shape.
#: These can open a resistance zone even when no rejection wick forms.
MOMENTUM_VOL_RATIO_MIN = 1.3
MOMENTUM_RANGE_MIN_TICKS = 20

#: --date must be a bare calendar date; the session clock is appended later.
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

#: --now / --to are clock times on that same session date.
TIME_RE = re.compile(r"^\d{2}:\d{2}$")


def check_window(date: str, clock: str | None, flag: str) -> None:
    """Reject a bad clock before it reaches DuckDB.

    The window is half-open [WINDOW_START, WINDOW_END), so the end clock is
    exclusive and a caller asking to review past the window is asking for
    something this tool never measured. Either way it gets a message and
    exit 2 instead of a converter traceback.
    """
    if clock is None:
        return
    if not TIME_RE.match(clock):
        print(f"ERROR: {flag} must be HH:MM UTC, got {clock!r}")
        sys.exit(2)
    if clock > WINDOW_END[:5]:
        print(f"ERROR: {flag} {clock} is past the measured window end "
              f"{WINDOW_END[:5]} (window is half-open)")
        sys.exit(2)
    if clock < WINDOW_START[:5]:
        print(f"ERROR: {flag} {clock} is before the measured window start "
              f"{WINDOW_START[:5]}")
        sys.exit(2)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--date", help="YYYY-MM-DD UTC")
    p.add_argument("--now", help="HH:MM UTC - lock clock")
    p.add_argument("--to", help="HH:MM UTC - review end time")
    p.add_argument("--instrument", default="NQ")
    p.add_argument("--aggregate", help="Comma-separated dates")
    return p.parse_args()


def fetch_bars_1min(conn, instrument, date, start, end, lock_time=None):
    """Half-open [start, end). An inclusive upper bound double-counted the
    boundary minute, so a bar at exactly 07:50 landed in the review window
    it was supposed to be excluded from."""
    end_ts = f"{date} {end}"
    start_ts = f"{date} {start}"
    if lock_time:
        # The lock clock is a review cut-off, so the cut minute itself is
        # still observable and the bound stays INCLUSIVE. This is the one
        # place an upper bound is correct.
        end_ts = f"{date} {lock_time}"
        upper = "<= ?"
    else:
        upper = "< ?"
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume "
        "FROM bars_1min "
        "WHERE instrument = ? "
        "  AND bucket >= ? "
        f"  AND bucket {upper} "
        "ORDER BY bucket",
        [instrument, start_ts, end_ts]
    ).fetchall()


def fetch_bars_15sec(conn, instrument, date, start, end, lock_time=None):
    end_ts = f"{date} {end}"
    start_ts = f"{date} {start}"
    if lock_time:
        end_ts = f"{date} {lock_time}"
        upper = "<= ?"
    else:
        upper = "< ?"
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume "
        "FROM bars_15sec "
        "WHERE instrument = ? "
        "  AND bucket >= ? "
        f"  AND bucket {upper} "
        "ORDER BY bucket",
        [instrument, start_ts, end_ts]
    ).fetchall()


def detect_trend_buildup(bars_1m):
    """REMOVED - 5% over 20min was not accurate (0/14 hits). Kept as stub."""
    return None


def find_peak_and_sell(bars_1m):
    if len(bars_1m) < 5:
        return None, None, None

    peak_idx = 0
    peak_high = 0.0
    for i, b in enumerate(bars_1m):
        if b[2] > peak_high:
            peak_high = b[2]
            peak_idx = i

    if peak_idx == 0:
        return None, None, None

    buildup_bars = bars_1m[:peak_idx + 1]
    buildup_avgvol = sum(b[5] for b in buildup_bars) / max(len(buildup_bars), 1)
    buildup_avgrange = sum((b[2] - b[3]) / 0.25 for b in buildup_bars) / max(len(buildup_bars), 1)
    if buildup_avgvol < 1:
        buildup_avgvol = 1
    if buildup_avgrange < 1:
        buildup_avgrange = 1

    sell_idx = None
    for i in range(peak_idx + 1, len(bars_1m)):
        b = bars_1m[i]
        rng = (b[2] - b[3]) / 0.25
        if (rng >= SELL_BAR_RANGE_RATIO_MIN * buildup_avgrange
                and b[5] >= SELL_BAR_VOL_RATIO_MIN * buildup_avgvol):
            sell_idx = i
            break

    if sell_idx is None:
        return peak_idx, peak_high, None

    sell_low = bars_1m[sell_idx][3]
    last_recorded_low = sell_low
    window_start = sell_idx + 1
    event_ended = False
    total_scan_min = 0
    scan_windows = []

    while not event_ended and window_start < len(bars_1m):
        window_end = min(window_start + WINDOW_MIN, len(bars_1m))
        window_bars = bars_1m[window_start:window_end]
        if not window_bars:
            break
        window_low = min(b[3] for b in window_bars)
        total_scan_min = window_end - sell_idx
        drop_from_last = last_recorded_low - window_low
        drop_from_last_ticks = drop_from_last / 0.25

        if drop_from_last_ticks >= MIN_DROP_TICKS:
            last_recorded_low = window_low
            window_start = window_end
            scan_windows.append({
                "window_start_utc": str(bars_1m[window_start - WINDOW_MIN][0])[11:16],
                "window_end_utc": str(bars_1m[window_end - 1][0])[11:16] if window_end > 0 else "N/A",
                "low": round(window_low, 2),
                "drop_ticks": round(drop_from_last_ticks, 1),
                "continued": True,
            })
        else:
            event_ended = True
            scan_windows.append({
                "window_start_utc": str(bars_1m[window_start][0])[11:16] if window_start < len(bars_1m) else "N/A",
                "window_end_utc": str(bars_1m[window_end - 1][0])[11:16] if window_end > 0 else "N/A",
                "low": round(window_low, 2),
                "drop_ticks": round(drop_from_last_ticks, 1),
                "continued": False,
            })

    sell_metrics = {
        "bar_utc": str(bars_1m[sell_idx][0]),
        "sell_range_ticks": round((bars_1m[sell_idx][2] - bars_1m[sell_idx][3]) / 0.25, 1),
        "sell_vol_ratio": round(bars_1m[sell_idx][5] / buildup_avgvol, 2),
        "sell_low": round(sell_low, 2),
        "sell_pct_of_buildup": round((peak_high - sell_low) / max(peak_high - bars_1m[0][1], 0.25) * 100, 1),
        "total_scan_min": total_scan_min,
        "event_ended": event_ended,
        "scan_windows": scan_windows,
        "final_low": round(last_recorded_low, 2),
        "total_drop_ticks": round((sell_low - last_recorded_low) / 0.25, 1),
        "final_pct_of_buildup": round((peak_high - last_recorded_low) / max(peak_high - bars_1m[0][1], 0.25) * 100, 1),
    }

    return peak_idx, peak_high, sell_metrics

def find_resistance_tag(bars_15s, date):
    start_ts = f"{date} {RESISTANCE_WINDOW_START}"
    end_ts = f"{date} {RESISTANCE_WINDOW_END}"

    # Half-open [start, end): a bar stamped exactly at the end clock belongs
    # to the next window, not to this one.
    in_window = [b for b in bars_15s
                 if start_ts <= str(b[0]) < end_ts]
    if not in_window:
        return None

    # The trailing baseline is half-open at BOTH ends. It used to be
    # inclusive at the end, so the 07:16:00 bar -- the first bar of the very
    # window being judged -- was counted in its own baseline. One loud bar
    # then inflated the denominator it was about to be measured against.
    trailing_start = f"{date} 07:11:00"
    trailing_end = f"{date} {RESISTANCE_WINDOW_START}"
    trailing = [b for b in bars_15s
                if trailing_start <= str(b[0]) < trailing_end]
    if not trailing:
        return None
    trailing_avgvol = sum(b[5] for b in trailing) / len(trailing)
    trailing_avgvol = max(trailing_avgvol, 1)

    candidates = []
    for b in in_window:
        body = abs(b[4] - b[1])
        rng = b[2] - b[3]
        body_pct = body / max(rng, 0.01)
        vol_ratio = b[5] / trailing_avgvol
        wick_up = (b[2] - max(b[1], b[4])) / 0.25
        candidates.append({
            "ts": str(b[0]),
            "high": b[2], "low": b[3], "close": b[4], "open": b[1],
            "body_pct": round(body_pct, 2),
            "vol_ratio": round(vol_ratio, 2),
            "wick_up_ticks": round(wick_up, 1),
            "range_ticks": round(rng / 0.25, 1),
            "is_resistance": (body_pct <= RESISTANCE_BODY_PCT_MAX and
                              vol_ratio >= RESISTANCE_VOL_RATIO_MIN and
                              wick_up >= RESISTANCE_WICK_MIN_TICKS),
        })

    hits = [c for c in candidates if c["is_resistance"]]
    best = max(candidates, key=lambda c: c["vol_ratio"]) if candidates else None

    # === MOMENTUM BAR DETECTION (second pass) ===
    # Bars that are high-volume + big-range regardless of body/wick.
    # These are the "trending" bars that can start a resistance zone
    # (e.g. 07:17:15 on 2026-08-10: vol 1.44x, range 27t - the signal's beginning).
    momentum_bars = []
    for c in candidates:
        if c["vol_ratio"] >= MOMENTUM_VOL_RATIO_MIN and c["range_ticks"] >= MOMENTUM_RANGE_MIN_TICKS:
            momentum_bars.append({
                "ts": c["ts"],
                "high": c["high"],
                "low": c["low"],
                "close": c["close"],
                "open": c["open"],
                "body_pct": c["body_pct"],
                "vol_ratio": c["vol_ratio"],
                "wick_up_ticks": c["wick_up_ticks"],
                "range_ticks": c["range_ticks"],
                "is_momentum": True,
            })

    # === ZONE SUMMARY ===
    # A resistance ZONE is the full 07:16-07:19 sequence.
    # Flagged if there are ANY rejection hits OR momentum bars.
    all_significant = hits + momentum_bars
    zone_detected = len(all_significant) > 0

    zone_start_ts = None
    zone_end_ts = None
    if all_significant:
        zone_start_ts = min(s["ts"] for s in all_significant)
        zone_end_ts = max(s["ts"] for s in all_significant)

    # Zone-level aggregate metrics
    if all_significant:
        zone_high = max(s["high"] for s in all_significant)
        zone_low = min(s["low"] for s in all_significant)
        zone_range_ticks = (zone_high - zone_low) / 0.25
        zone_best_vol = max(s["vol_ratio"] for s in all_significant)
        zone_best_body = min(s["body_pct"] for s in all_significant)
    else:
        zone_high = None
        zone_low = None
        zone_range_ticks = 0
        zone_best_vol = 0
        zone_best_body = 100

    return {
        "window_bars_count": len(candidates),
        "trailing_avgvol": round(trailing_avgvol, 0),
        "candidates": candidates,
        "hits": hits,
        "resistance_detected": len(hits) > 0,
        "best_ts": best["ts"][11:16] if best else None,
        "best_vol_ratio": best["vol_ratio"] if best else None,
        "momentum_bars": momentum_bars,
        "zone": {
            "detected": zone_detected,
            "start_utc": zone_start_ts[11:19] if zone_start_ts else None,
            "end_utc": zone_end_ts[11:19] if zone_end_ts else None,
            "bar_count": len(all_significant),
            "high": round(zone_high, 2) if zone_high else None,
            "low": round(zone_low, 2) if zone_low else None,
            "range_ticks": round(zone_range_ticks, 1),
            "best_vol_ratio": round(zone_best_vol, 2),
            "best_body_pct": round(zone_best_body, 2),
            "rejection_hits": len(hits),
            "momentum_bars_count": len(momentum_bars),
        },
    }


def _expected_bars(start: str, end: str, seconds: int, lock_time=None) -> int:
    """How many bars a COMPLETE session must hold in [start, end).

    The lock clock is a review cut-off that stays inclusive, so a locked run
    expects one bar more than the plain half-open count.
    """
    sh, sm = (int(x) for x in start.split(":")[:2])
    eh, em = (int(x) for x in end.split(":")[:2])
    start_min = sh * 60 + sm
    end_min = eh * 60 + em
    if lock_time:
        lh, lm = (int(x) for x in lock_time.split(":")[:2])
        cut = lh * 60 + lm
        if cut < end_min:
            # The cut minute itself is still observable: 06:45..07:30 is 46
            # bars, not 45.
            return (cut - start_min + 1) * 60 // seconds
    return (end_min - start_min) * 60 // seconds


def _coverage_status(coverage: dict) -> str:
    """COMPLETE / PARTIAL / MISSING, using the project's vocabulary."""
    for leg in ("bars_1min", "bars_15sec"):
        c = coverage[leg]
        if c["observed"] == 0:
            return "MISSING"
        if c["missing"] or c["duplicates"]:
            return "PARTIAL"
    return "COMPLETE"


def analyze_day(date, instrument, lock_time=None):
    conn = duckdb.connect(DB_PATH, read_only=True)

    bars_1m = fetch_bars_1min(conn, instrument, date, WINDOW_START, WINDOW_END, lock_time)
    bars_15s = fetch_bars_15sec(conn, instrument, date, WINDOW_START, WINDOW_END, lock_time)

    conn.close()

    if not bars_1m:
        return {"date": date, "error": "no 1-min bars"}

    # COVERAGE. A session with holes used to be analysed exactly like a
    # complete one, so a missing run of minutes could shorten the buildup,
    # hide the peak, or invent an "event ended". The counts travel with the
    # result so a caller can refuse a PARTIAL session instead of trusting it.
    expected_1m = _expected_bars(WINDOW_START, WINDOW_END, 60, lock_time)
    expected_15s = _expected_bars(WINDOW_START, WINDOW_END, 15, lock_time)
    seen_1m = {str(b[0]) for b in bars_1m}
    seen_15s = {str(b[0]) for b in bars_15s}
    coverage = {
        "window_utc": f"{WINDOW_START}/{WINDOW_END}",
        "lock_utc": lock_time,
        "bars_1min": {
            "expected": expected_1m,
            "observed": len(seen_1m),
            "duplicates": len(bars_1m) - len(seen_1m),
            "missing": max(expected_1m - len(seen_1m), 0),
        },
        "bars_15sec": {
            "expected": expected_15s,
            "observed": len(seen_15s),
            "duplicates": len(bars_15s) - len(seen_15s),
            "missing": max(expected_15s - len(seen_15s), 0),
        },
    }
    coverage["status"] = _coverage_status(coverage)

    trend = detect_trend_buildup(bars_1m)
    peak_idx, peak_high, sell_metrics = find_peak_and_sell(bars_1m)

    if peak_idx and peak_idx > 0:
        base_price = bars_1m[0][1]
        buildup_ticks = (peak_high - base_price) / 0.25
        buildup_start_idx = 0
        for i, b in enumerate(bars_1m):
            if (b[2] - base_price) / 0.25 >= 4:
                buildup_start_idx = i
                break
        buildup_duration = peak_idx - buildup_start_idx
        buildup_bars = bars_1m[:peak_idx + 1]
        buildup_avgvol = sum(b[5] for b in buildup_bars) / max(len(buildup_bars), 1)
        buildup_avgrange = sum((b[2] - b[3]) / 0.25 for b in buildup_bars) / max(len(buildup_bars), 1)
        peak_bar = bars_1m[peak_idx]
        peak_body_pct = abs(peak_bar[4] - peak_bar[1]) / max((peak_bar[2] - peak_bar[3]) / 0.25, 0.01)
        peak_vol_ratio = peak_bar[5] / max(buildup_avgvol, 1)
    else:
        buildup_ticks = 0
        buildup_duration = 0
        buildup_avgvol = 0
        buildup_avgrange = 0
        peak_body_pct = 0
        peak_vol_ratio = 0
        peak_bar = None

    resistance = find_resistance_tag(bars_15s, date)

    phase = "NEUTRAL"
    confidence = "NONE"
    if buildup_ticks >= BUILDUP_MIN_TICKS:
        if resistance and resistance["resistance_detected"]:
            phase = "RESISTANCE_TAG"
            confidence = "WATCH"
            if sell_metrics and sell_metrics["event_ended"]:
                phase = "COORDINATED_SELL"
                confidence = "HIGH"
        elif sell_metrics and sell_metrics["event_ended"]:
            phase = "COORDINATED_SELL"
            confidence = "PARTIAL"
        else:
            phase = "BUILDUP"
            confidence = "WATCH"

    return {
        "date": date,
        "coverage": coverage,
        "bar_count_1m": len(bars_1m),
        "bar_count_15s": len(bars_15s),
        "peak_utc": str(bars_1m[peak_idx][0])[11:16] if peak_idx and bars_1m[peak_idx] else None,
        "buildup_ticks": round(buildup_ticks, 1),
        "buildup_duration_min": buildup_duration,
        "buildup_avgvol": round(buildup_avgvol, 0),
        "buildup_avgrange": round(buildup_avgrange, 1),
        "peak_body_pct": round(peak_body_pct * 100, 0),
        "peak_vol_ratio": round(peak_vol_ratio, 2),
        "sell": sell_metrics,
        "resistance_07_17_18": resistance,
        "phase": phase,
        "confidence": confidence,
    }

def aggregate(results):
    valid = [r for r in results if r.get("buildup_ticks", 0) >= BUILDUP_MIN_TICKS]
    n = len(valid)
    if n == 0:
        return {"error": "no valid days"}

    # .get(), not []. A session that produced no measurable buildup has no
    # duration, and a missing key used to abort the whole aggregate instead
    # of removing one day from a rate.
    durations = [r["buildup_duration_min"] for r in valid
                 if isinstance(r.get("buildup_duration_min"), (int, float))]
    resist_hits = sum(1 for r in valid if r.get("resistance_07_17_18", {}).get("resistance_detected"))
    sell_hits = sum(1 for r in valid if r.get("sell") and r["sell"].get("event_ended"))
    sell_after_resist = sum(1 for r in valid
                            if r.get("resistance_07_17_18", {}).get("resistance_detected")
                            and r.get("sell") and r["sell"].get("event_ended"))
    # Post-peak stall = minutes between the peak minute and the sell bar.
    #
    # Both endpoints live in the SAME session, so the elapsed time is a
    # within-day minute offset, never a cross-date subtraction. The old
    # form parsed peak_utc ("07:18") with the pattern "%Y %H:%M", which read
    # "2026" as the YEAR and produced offsets of ~340,000 minutes -- a
    # number no one checked because nothing on the report page uses it.
    stalls = []
    for r in valid:
        if r.get("sell") and r["sell"].get("bar_utc") and r.get("peak_utc"):
            try:
                peak_h, peak_m = str(r["peak_utc"])[:5].split(":")
                sell_str = str(r["sell"]["bar_utc"])[:19]
                sh, sm = sell_str[11:13], sell_str[14:16]
                stalls.append((int(sh) * 60 + int(sm)) - (int(peak_h) * 60 + int(peak_m)))
            except Exception:
                pass

    return {
        "days_analyzed": len(results),
        "days_with_buildup": n,
        "resistance_detected": {"count": resist_hits, "denominator": n,
                                "rate_pct": round(resist_hits/n*100, 1)},
        "coordinated_sell_confirmed": {"count": sell_hits, "denominator": n,
                                       "rate_pct": round(sell_hits/n*100, 1)},
        "sell_after_resistance": {"count": sell_after_resist,
                                  "denominator": resist_hits,
                                  "rate_pct": (round(sell_after_resist/resist_hits*100, 1)
                                               if resist_hits else None)},
        "buildup_duration_min": {
            "avg": round(sum(durations)/len(durations), 1),
            "median": sorted(durations)[len(durations)//2] if durations else 0,
            "min": min(durations) if durations else 0,
            "max": max(durations) if durations else 0,
        },
        "post_peak_stall_min": {
            "avg": round(sum(stalls)/len(stalls), 1) if stalls else 0,
            "median": sorted(stalls)[len(stalls)//2] if stalls else 0,
            "min": min(stalls) if stalls else 0,
            "max": max(stalls) if stalls else 0,
        },
    }


def main():
    args = parse_args()

    if args.aggregate:
        dates = [d.strip() for d in args.aggregate.split(",")]
        bad = [d for d in dates if not DATE_RE.match(d)]
        if bad:
            print(f"ERROR: --aggregate entries must be YYYY-MM-DD UTC: {bad}")
            sys.exit(2)
        results = [analyze_day(d, args.instrument) for d in dates]
        agg = aggregate(results)
        # A day with no bars used to enter the population as a silent zero.
        # It is now named, so a rate can never quietly lose its denominator.
        skipped = [r["date"] for r in results if r.get("error")]
        agg["days_without_data"] = skipped
        print(json.dumps({
            "mode": "aggregate",
            "window": f"{WINDOW_START}-{WINDOW_END}",
            "aggregate": agg,
            "per_day": results,
        }, indent=2, default=str))
        return

    if not args.date:
        print("ERROR: --date or --aggregate required")
        sys.exit(1)

    # A malformed --date used to reach DuckDB and die with a converter
    # traceback. It is a user-input error, so it gets a message and exit 2.
    if not DATE_RE.match(args.date):
        print(f"ERROR: --date must be YYYY-MM-DD UTC, got {args.date!r}")
        sys.exit(2)
    check_window(args.date, args.now, "--now")
    check_window(args.date, args.to, "--to")

    lock_time = args.now or args.to
    if args.now and args.to and args.now != args.to:
        print(f"ERROR: --now {args.now} and --to {args.to} disagree; pass one")
        sys.exit(2)

    result = analyze_day(args.date, args.instrument, lock_time)
    if result.get("error"):
        print(f"ERROR: {args.date}: {result['error']}")
        sys.exit(1)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
