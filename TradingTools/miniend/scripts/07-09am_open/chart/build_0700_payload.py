"""Writer for the 07-09am section chart payload. Part of the `chart/` layer.

Mirrors `12-1pm_open/chart/build_1200_payload.py` key-for-key -- the payloads
must be interchangeable so `charttools/pages/spike_chart.html` draws either
without a branch -- and changes ONLY what the window changes:
[07:00, 09:00) UTC, 120 expected bars instead of 60.

THE SPIKE MASK is the shared cross-day hour-slot builder (never the legacy
trailing 1.3x mask -- it manufactures round-hour artifacts; see
charttools/sections/registry.json spike_rule_of_record).

Optional keys carried (both already rendered/declared by the global tool):
  * bands[]  -- NAMED_WINDOWS from build_section_chart.py (the section's
                published clock windows; the emitter below is the authority,
                this file only transcribes them into payload form)
  * events[] -- measured markers {date,minute,family,kind,in_frame}, built
                from findings/07-09am_scan.json clusters:
                  family = BOTH | VOL_ONLY | PRICE_ONLY
                  kind   = mean_move_pts bucket: average (<40), large (>=40),
                           unique (max_move_pts >= 75)
                Cluster start minute is used; `in_frame` is always true
                (clusters are inside the window by construction).

Bars come from `TradingTools/data/replaydata.duckdb`, opened READ-ONLY.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import time
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # .../07-09am_open/chart
SECTION = HERE.parent                                  # .../07-09am_open
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from shared import population  # noqa: E402
from shared.spike_builder import SPIKE_X, build_spike_events  # noqa: E402

from _shared.payload_core import DB, PAYLOAD_WARN_KB, PAYLOAD_FAIL_KB, dumps_payload  # noqa: E402
PAYLOAD = HERE / "0700_chart_payload.json"
SCAN = SECTION / "findings" / "07-09am_scan.json"
BAND_LOOKUP = (SECTION.parent / "charttools-prototype" / "state" / "band_lookup.json")

#: THE window, one pair for this file: [06:45, 09:15) UTC, minutes of day.
#: 2026-11-25: widened +15 min each side (was 07:00-09:00) so the buffer shows
#: how events develop before/after the core window. Half-open, 150 bars.
X0_MIN, X1_MIN = 405, 555

#: The FULL axis: both window ends, 121 points for 120 one-minute bars.
AXIS = list(range(X0_MIN, X1_MIN + 1))

LO, HI, PRE_ROLL = time(6, 45), time(9, 15), time(6, 30)

PAYLOAD_SCHEMA = "miniend.chart_payload/1"

DROPPED = [
    "open/high/low (no panel draws them)",
    "per-bar minute (stored once, top-level `minutes`)",
    "15s overlay (all panels are 1-minute; kept as event_data/normalized_15s/)",
]

#: NAMED_WINDOWS transcribed from build_section_chart.py (the published
#: windows of record for this section). kind is one of the registry's five.
NAMED_WINDOWS = [
    ("06:55", "07:15", "OPENING SHAPE LADDER", "tool", 15, 17),
    ("06:45", "07:50", "pre-London event window", "tool", 17, 17),
    ("07:00", "07:03", "round hour", "artifact", 17, 17),
    ("07:24", "07:30", "strongest early cluster", "both", 14, 17),
    ("07:29", "07:31", "volume ramp", "signal", 16, 17),
    ("07:55", "08:01", "08:00 setup", "both", 13, 17),
    ("07:58", "07:59", "pre-08:00 ramp", "signal", 14, 17),
    ("08:00", "08:03", "round hour", "artifact", 17, 17),
    ("08:20", "08:26", "late cluster", "both", 13, 17),
    ("08:32", "08:37", "late cluster", "both", 10, 17),
    ("08:56", "08:59", "section decay", "decay", 5, 17),
]


def _hm_to_min(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


#: Long-band threshold for the chart's 3-class thickness channel (short / medium /
#: long). `kind == "tool"` windows are window DEFINITIONS, not events, so they stay
#: thin -- see charttools/PLAN_leg_integration.md §3.
BAND_LONG_MIN = 15


def clock_bands() -> list:
    # artifact bands (the 07:00/08:00 round hours) are EXCLUDED by decision
    # 2026-11-25: they only add clutter; the honest cross-day rule already
    # shows the round hours fire ~0-1/17, so the control band is not needed.
    def width_of(kind: str, start: str, end: str) -> int:
        """1 = tool (exact window), 3 = long (> BAND_LONG_MIN), 2 = short/medium."""
        if kind == "tool":
            return 1
        return 3 if (_hm_to_min(end) - _hm_to_min(start)) > BAND_LONG_MIN else 2

    return [
        {
            "start": s, "end": e, "label": label, "kind": kind,
            "width": width_of(kind, s, e),
            "days": days, "of": of,
        }
        for s, e, label, kind, days, of in NAMED_WINDOWS
        if kind != "artifact"
    ]


def band_grid() -> dict:
    """The 6-minute band-lookup grid, derived from the prototype's
    state/band_lookup.json keys so the page can derive bins from the
    payload instead of reading that file itself."""
    keys = sorted(json.loads(BAND_LOOKUP.read_text(encoding="utf-8")).keys())
    minutes = [_hm_to_min(k) for k in keys]
    start_min = minutes[0]
    end_min = minutes[-1]
    bin_min = minutes[1] - minutes[0]
    bins = list(range(start_min, end_min + 1, bin_min))
    return {"start_min": start_min, "end_min": end_min, "bin_min": bin_min, "bins": bins}


def band_lookup() -> dict:
    """B1: the per-bin hover statistics, emitted INTO the payload.

    The page used to fetch state/band_lookup.json at load. Shipping it here makes the
    payload self-describing - one artifact, no fetch, and no chance of a section reading
    another section's bins. Missing file degrades to {} (hover shows MISSING), never a
    dead page.
    """
    try:
        data = json.loads(BAND_LOOKUP.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def size_bucket(mean_move: float, max_move: float) -> str:
    """Dot colour class: unique >= 75 pt max, large >= 40 pt mean, else average."""
    if max_move >= 75.0:
        return "unique"
    if mean_move >= 40.0:
        return "large"
    return "average"


def scan_events() -> list:
    """Measured event dots from the section scan's clusters.

    One dot per cluster per day it fired on, at the cluster's start minute.
    family = BOTH / VOL_ONLY / PRICE_ONLY (what the scan measured);
    kind   = average / large / unique (how big it was, per size_bucket).
    """
    scan = json.loads(SCAN.read_text(encoding="utf-8"))
    events = []
    for family, clusters in scan["clusters"].items():
        for cl in clusters:
            kind = size_bucket(cl["mean_move_pts"], cl["max_move_pts"])
            start = _hm_to_min(cl["start"])
            for d in cl["dates"]:
                events.append({
                    "date": d, "minute": start, "family": family,
                    "kind": kind, "in_frame": True,
                    # measured cluster facts, so a tooltip can state the real size
                    # and the window instead of a legend colour with no number
                    "end": cl["end"],
                    "mean_move_pts": cl["mean_move_pts"],
                    "max_move_pts": cl["max_move_pts"],
                    "n_days": cl["n_days"],
                })
    events.sort(key=lambda e: (e["date"], e["minute"], e["family"]))
    return events


def load_session_bars() -> dict:
    """Every usable session's 1-minute bars, keyed by date string.

    Population is `shared.population.usable_sessions` -- the ONE shared session
    rule (rollover days are not sessions; a day needs >=115 bars inside
    [07:00, 09:00)). The fetch then keeps every bar of the surviving dates,
    because the structure-break context and the spike warm-up start before
    07:00.

    Same query shape as `07-09am_open/pipelines/scan_07_09am.py::load` -- the
    scan and this payload must measure the SAME sessions or the dots and the
    line would describe different days.
    """
    con = duckdb.connect(DB, read_only=True)
    try:
        days, _prov = population.usable_sessions(
            con, "bars_1min", window_utc=(LO, HI), min_bars=115)
        marks = ",".join("?" * len(days))
        rows = con.execute(
            "select cast(bucket as date) d,bucket,open,high,low,close,volume "
            "from bars_1min where cast(bucket as date) in (" + marks + ") "
            "order by d,bucket", list(days)).fetchall()
    finally:
        con.close()
    by = defaultdict(list)
    for d, ts, o, h, l, c, v in rows:
        by[str(d)].append((ts, o, h, l, c, v or 0))
    return dict(by)


def series_row(date: str, bars: list, spike_minutes: list) -> dict:
    """One session aligned to the FULL axis: a missing bar is a NULL, not a shift.

    Dropping a bar and shortening the array (the old emitter) silently moved
    every later minute one slot left, so a 119-bar day drew a 119-point line
    against a 121-point axis and every spike marker landed on the wrong clock.
    """
    minute_bar = {(ts.hour * 60 + ts.minute): (close, volume)
                  for ts, _o, _h, _l, close, volume in bars}
    close_col, volume_col = [], []
    for m in AXIS:
        got = minute_bar.get(m)
        if got is None or got[0] is None:
            close_col.append(None)
            volume_col.append(None)
        else:
            close_col.append(got[0])
            volume_col.append(got[1])
    return {
        "date": date,
        "bars": sum(1 for c in close_col if c is not None),
        "close": close_col,
        "volume": volume_col,
        "spike_minutes": spike_minutes,
    }


def spike_minutes_for(events: list, date: str) -> list:
    """Spike minutes for one day, inside the axis, sorted."""
    return sorted({ev["minute"] for ev in events
                   if ev["date"] == date and ev.get("spike")
                   and X0_MIN <= ev["minute"] < X1_MIN})


#: the AVG pseudo-day: per clock-minute mean across every real session (nulls skipped).
#: close is rounded to the 0.25 tick grid because the payload contract requires every
#: drawn close to sit on it; volume is rounded to a whole contract.
AVG_DATE = "AVG"


def average_series(series_rows, minutes):
    closes, vols = [], []
    for i in range(len(minutes)):
        cs = [r["close"][i] for r in series_rows if r["close"][i] is not None]
        vs = [r["volume"][i] for r in series_rows if r["volume"][i] is not None]
        closes.append(round((sum(cs) / len(cs)) * 4) / 4 if cs else None)
        vols.append(int(round(sum(vs) / len(vs))) if vs else None)
    # R5: the AVG pane carries the cross-day RECURRENCE dots -- minutes where
    # >= 2 real sessions spiked -- so the average shows the same dot field the
    # old avgvol report drew. A mean of days fires no spike of its own; this is
    # the cross-day memory layer, not a per-day claim.
    counts = {}
    for r in series_rows:
        for m in r["spike_minutes"]:
            counts[m] = counts.get(m, 0) + 1
    recurrence = sorted(m for m, n in counts.items() if n >= 2)
    return {
        "date": AVG_DATE,
        "bars": sum(1 for c in closes if c is not None),
        "close": closes, "volume": vols,
        "spike_minutes": recurrence,
    }


def main() -> None:
    sessions = load_session_bars()
    built = build_spike_events(sessions, lo=LO, hi=HI, pre_roll=PRE_ROLL)

    series = [series_row(date, sessions[date],
                         spike_minutes_for(built["events"], date))
              for date in sorted(sessions)]

    # Step 5 (D4): ONE synthetic pseudo-day, the cross-session mean, appended AFTER
    # the real days so `sessions == len(series)` stays contract-true and the page can
    # tell the pseudo-day apart by its date alone. It carries no spikes: a mean of
    # days is not a day that fired, so spike_minutes is empty by construction.
    real_n = len(series)
    series.append(average_series(series, AXIS))

    # Cross-day hour-slot spike RATIO layers (imported from the avgvol report's
    # own machinery: build_section_chart.load + add_cross_day_ratio -- the same
    # leave-one-out rule, never restated). Its own top-level block, NOT a fake
    # price series: ratios are not prices and must never sit on the tick grid.
    import build_section_chart as B  # noqa: E402  (chart/ is on sys.path)
    from shared.population import usable_sessions  # noqa: E402
    import pandas as pd  # noqa: E402
    # B.load() caps at 09:00 (its completeness window is 07:00-09:00), which
    # would leave the 09:00-09:15 tail at the 1.0 default. Use the section's
    # own loader (same DB, same population rule) so the ratio covers the axis.
    con = duckdb.connect(DB, read_only=True)
    df = con.execute(
        "SELECT CAST(bucket AS DATE) AS date, bucket, "
        "CAST(EXTRACT(epoch FROM bucket) AS BIGINT) AS t, "
        "open, high, low, close, volume FROM bars_1min "
        "WHERE instrument = 'NQ' ORDER BY bucket").fetchdf()
    con.close()
    df = df[df["volume"].notna() & df["close"].notna()]
    tod_all = (df["t"] % 86400) // 60
    complete = df[(tod_all >= X0_MIN) & (tod_all < X1_MIN)].groupby("date").size()
    df = df[df["date"].isin(complete[complete >= 115].index)]
    w = df[(df["t"] % 86400) // 60 >= X0_MIN].copy()
    w["tod"] = (w["t"] % 86400) // 60
    w = w[w["tod"] < X1_MIN]
    grp = w.groupby("tod")["volume"]
    tot, cnt = grp.transform("sum"), grp.transform("count")
    w["ratio"] = w["volume"] / ((tot - w["volume"]) / (cnt - 1).clip(lower=1)).replace(0, pd.NA)
    g = w.groupby("tod")["ratio"]
    ratio_block = {
        "spike_x": 2.0,
        "baseline": "cross-day hour-slot, leave-one-out (same rule as spike_minutes)",
        "minutes": AXIS,
        "max": [round(float(g.max().get(m, 1.0)), 3) for m in AXIS],
        "median": [round(float(g.median().get(m, 1.0)), 3) for m in AXIS],
        "min": [round(float(g.min().get(m, 1.0)), 3) for m in AXIS],
    }

    payload = {
        "schema": PAYLOAD_SCHEMA,
        "section": "07-09am_open",
        "instrument": "NQ",
        "window": {
            "minutes_of_day": [X0_MIN, X1_MIN],
            "utc": ["06:45", "09:15"],
            "half_open": True,
            "expected_bars": 150,
        },
        "spike_rule": {
            "x": SPIKE_X,
            "baseline": "hour_slot",
            "scope": "cross-day leave-one-out mean of the SAME clock minute on other days",
        },
        "sessions": len(series),
        "focus": "2026-09-15",
        "minutes": AXIS,
        "dropped": DROPPED,
        "series": series,
        "ratio": ratio_block,
        "bands": clock_bands(),
        "band_grid": band_grid(),
        "band_lookup": band_lookup(),
        "events": scan_events(),
    }

    blob = dumps_payload(payload)
    kb = len(blob.encode("utf-8")) / 1024.0
    PAYLOAD.write_text(blob, encoding="utf-8")
    avg = series[-1]
    print(f"wrote {PAYLOAD} ({kb:.1f} KB, {len(series)} sessions, "
          f"{len(payload['events'])} event dots, {len(payload['bands'])} bands) "
          f"+ {AVG_DATE} ({avg['bars']} pts, mean of {real_n} sessions)")


if __name__ == "__main__":
    main()