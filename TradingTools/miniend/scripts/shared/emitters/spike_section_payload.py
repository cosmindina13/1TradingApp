"""One config-driven chart-payload emitter for every section.

This is the generic half of the section emitters (e.g.
`07-09am_open/chart/build_0700_payload.py`). A section supplies a
`SectionCfg` with the values that actually differ between sections -- the
window, the named windows (bands), the focus date, the paths to the section's
scan and band-lookup files -- and everything else is shared here.

The section-specific half (window minutes, band-grid range, section name,
paths) is frozen into `SectionCfg`; the generic half (session population,
spike-event building, series alignment, AVG pseudo-day, cross-day ratio,
band grid / lookup, scan events, payload dump) lives in this module.

The DB connection, size gate and dump all come from `_shared.payload_core`
(reused, not re-implemented).

The payload keys, in order, are:
  schema, section, instrument, window, spike_rule, sessions, focus, minutes,
  dropped, series, ratio, bands, band_grid, band_lookup, events
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import time
from pathlib import Path
from typing import Optional

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402

from shared import population  # noqa: E402
from shared.spike_builder import SPIKE_X, build_spike_events  # noqa: E402
from _shared.payload_core import DB, dumps_payload  # noqa: E402

PAYLOAD_SCHEMA = "miniend.chart_payload/1"

AVG_DATE = "AVG"

#: Long-band threshold for the chart's 3-class thickness channel.
BAND_LONG_MIN = 15

DROPPED_DEFAULT = [
    "open/high/low (no panel draws them)",
    "per-bar minute (stored once, top-level `minutes`)",
    "15s overlay (all panels are 1-minute; kept as event_data/normalized_15s/)",
]


def _hm_to_min(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


@dataclass(frozen=True)
class SectionCfg:
    """The section-specific values for a chart payload.

    Everything that differs between sections lives here so that a new section
    needs a config line, not a copy of the emitter.
    """
    # --- identity / paths ------------------------------------------------
    section: str                                  # e.g. "07-09am_open"
    scan_path: Path                               # findings/<section>_scan.json
    band_lookup_path: Path                        # state/band_lookup.json
    out_path: Path                                # where the payload is written

    # --- the window (one pair per section) -------------------------------
    # minutes of day, half-open [x0, x1)
    x0_min: int
    x1_min: int
    # clock times for the shared builder (lo/hi) and structure-break pre-roll
    lo: time
    hi: time
    pre_roll: time
    # the window as reported in the payload
    utc_start: str
    utc_end: str
    expected_bars: int
    # minimum bars a day needs inside the window to be a usable session
    min_bars: int = 115

    # --- the section's published clock windows (bands) -------------------
    # (start, end, label, kind, days, of); kind is one of the registry's five.
    named_windows: tuple = ()

    # --- the focus date ---------------------------------------------------
    focus: str = "2026-09-15"

    # --- dropped list (shared by default, overridable) --------------------
    dropped: tuple = tuple(DROPPED_DEFAULT)   # DROPPED_DEFAULT is a list; tuples are immutable
    # --- data source (default = legacy raw store; new sections use global_processed) ---
    db: str = DB
    bars_table: str = "bars_1min"

    # --- the axis, derived, not per-section -------------------------------
    axis: Optional[list] = None  # list(range(x0_min, x1_min + 1))


def _axis(cfg: SectionCfg) -> list:
    """The FULL axis: both window ends, one point per one-minute bar + the end."""
    return list(range(cfg.x0_min, cfg.x1_min + 1))


def _clock_bands(cfg: SectionCfg) -> list:
    """Named windows transcribed into payload form.

    artifact bands (round hours) are excluded: they only add clutter.
    """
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
        for s, e, label, kind, days, of in cfg.named_windows
        if kind != "artifact"
    ]


def _band_grid(cfg: SectionCfg) -> dict:
    """The band-lookup grid, derived from the band_lookup.json keys so the page
    can derive bins from the payload instead of reading that file itself."""
    keys = sorted(json.loads(cfg.band_lookup_path.read_text(encoding="utf-8")).keys())
    minutes = [_hm_to_min(k) for k in keys]
    start_min = minutes[0]
    end_min = minutes[-1]
    bin_min = minutes[1] - minutes[0]
    bins = list(range(start_min, end_min + 1, bin_min))
    return {"start_min": start_min, "end_min": end_min, "bin_min": bin_min, "bins": bins}


def _band_lookup(cfg: SectionCfg) -> dict:
    """The per-bin hover statistics, emitted INTO the payload.

    Missing file degrades to {} (hover shows MISSING), never a dead page.
    """
    try:
        data = json.loads(cfg.band_lookup_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _size_bucket(mean_move: float, max_move: float) -> str:
    """Dot colour class: unique >= 75 pt max, large >= 40 pt mean, else average."""
    if max_move >= 75.0:
        return "unique"
    if mean_move >= 40.0:
        return "large"
    return "average"


def _scan_events(cfg: SectionCfg) -> list:
    """Measured event dots from the section scan's clusters.

    One dot per cluster per day it fired on, at the cluster's start minute.
    """
    scan = json.loads(cfg.scan_path.read_text(encoding="utf-8"))
    events = []
    for family, clusters in scan["clusters"].items():
        for cl in clusters:
            kind = _size_bucket(cl["mean_move_pts"], cl["max_move_pts"])
            start = _hm_to_min(cl["start"])
            for d in cl["dates"]:
                events.append({
                    "date": d, "minute": start, "family": family,
                    "kind": kind, "in_frame": True,
                    "end": cl["end"],
                    "mean_move_pts": cl["mean_move_pts"],
                    "max_move_pts": cl["max_move_pts"],
                    "n_days": cl["n_days"],
                })
    events.sort(key=lambda e: (e["date"], e["minute"], e["family"]))
    return events


def _load_session_bars(cfg: SectionCfg) -> dict:
    """Every usable session's 1-minute bars, keyed by date string.

    Population is `shared.population.usable_sessions` -- the ONE shared session
    rule. The fetch then keeps every bar of the surviving dates.
    """
    con = duckdb.connect(cfg.db, read_only=True)
    try:
        days, _prov = population.usable_sessions(
            con, cfg.bars_table, window_utc=(cfg.lo, cfg.hi), min_bars=cfg.min_bars)
        marks = ",".join("?" * len(days))
        rows = con.execute(
            "select cast(bucket as date) d,bucket,open,high,low,close,volume "
            "from " + cfg.bars_table + " where cast(bucket as date) in (" + marks + ") "
            "order by d,bucket", list(days)).fetchall()
    finally:
        con.close()
    by = defaultdict(list)
    for d, ts, o, h, l, c, v in rows:
        by[str(d)].append((ts, o, h, l, c, v or 0))
    return dict(by)


def _series_row(date: str, bars: list, spike_minutes: list, axis: list) -> dict:
    """One session aligned to the FULL axis: a missing bar is a NULL, not a shift."""
    minute_bar = {(ts.hour * 60 + ts.minute): (close, volume)
                  for ts, _o, _h, _l, close, volume in bars}
    close_col, volume_col = [], []
    for m in axis:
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


def _spike_minutes_for(events: list, date: str, cfg: SectionCfg) -> list:
    """Spike minutes for one day, inside the axis, sorted."""
    return sorted({ev["minute"] for ev in events
                   if ev["date"] == date and ev.get("spike")
                   and cfg.x0_min <= ev["minute"] < cfg.x1_min})


def _average_series(series_rows, minutes):
    """The AVG pseudo-day: per clock-minute mean across every real session."""
    closes, vols = [], []
    for i in range(len(minutes)):
        cs = [r["close"][i] for r in series_rows if r["close"][i] is not None]
        vs = [r["volume"][i] for r in series_rows if r["volume"][i] is not None]
        closes.append(round((sum(cs) / len(cs)) * 4) / 4 if cs else None)
        vols.append(int(round(sum(vs) / len(vs))) if vs else None)
    # The AVG pane carries the cross-day RECURRENCE dots -- minutes where
    # >= 2 real sessions spiked. A mean of days fires no spike of its own.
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


def _ratio_block(cfg: SectionCfg, axis: list) -> dict:
    """Cross-day hour-slot spike RATIO layers (leave-one-out).

    The section's own loader (same DB, same population rule) so the ratio
    covers the full axis, including any tail past the core window.
    """
    con = duckdb.connect(cfg.db, read_only=True)
    df = con.execute(
        "SELECT CAST(bucket AS DATE) AS date, bucket, "
        "CAST(EXTRACT(epoch FROM bucket) AS BIGINT) AS t, "
        "open, high, low, close, volume FROM " + cfg.bars_table + " "
        "WHERE instrument = 'NQ' ORDER BY bucket").fetchdf()
    con.close()
    df = df[df["volume"].notna() & df["close"].notna()]
    tod_all = (df["t"] % 86400) // 60
    complete = df[(tod_all >= cfg.x0_min) & (tod_all < cfg.x1_min)].groupby("date").size()
    df = df[df["date"].isin(complete[complete >= cfg.min_bars].index)]
    w = df[(df["t"] % 86400) // 60 >= cfg.x0_min].copy()
    w["tod"] = (w["t"] % 86400) // 60
    w = w[w["tod"] < cfg.x1_min]
    grp = w.groupby("tod")["volume"]
    tot, cnt = grp.transform("sum"), grp.transform("count")
    w["ratio"] = w["volume"] / ((tot - w["volume"]) / (cnt - 1).clip(lower=1)).replace(0, pd.NA)
    g = w.groupby("tod")["ratio"]
    return {
        "spike_x": 2.0,
        "baseline": "cross-day hour-slot, leave-one-out (same rule as spike_minutes)",
        "minutes": axis,
        "max": [round(float(g.max().get(m, 1.0)), 3) for m in axis],
        "median": [round(float(g.median().get(m, 1.0)), 3) for m in axis],
        "min": [round(float(g.min().get(m, 1.0)), 3) for m in axis],
    }


def emit(cfg: SectionCfg, out_path: Path) -> dict:
    """Build the section's chart payload and write it to out_path.

    Returns the payload dict. The JSON is written to `out_path` (never over
    the section's real payload unless out_path is that file).
    """
    axis = cfg.axis if cfg.axis is not None else _axis(cfg)

    sessions = _load_session_bars(cfg)
    built = build_spike_events(sessions, lo=cfg.lo, hi=cfg.hi, pre_roll=cfg.pre_roll)

    series = [_series_row(date, sessions[date],
                          _spike_minutes_for(built["events"], date, cfg), axis)
              for date in sorted(sessions)]

    real_n = len(series)
    series.append(_average_series(series, axis))

    ratio_block = _ratio_block(cfg, axis)

    payload = {
        "schema": PAYLOAD_SCHEMA,
        "section": cfg.section,
        "instrument": "NQ",
        "window": {
            "minutes_of_day": [cfg.x0_min, cfg.x1_min],
            "utc": [cfg.utc_start, cfg.utc_end],
            "half_open": True,
            "expected_bars": cfg.expected_bars,
        },
        "spike_rule": {
            "x": SPIKE_X,
            "baseline": "hour_slot",
            "scope": "cross-day leave-one-out mean of the SAME clock minute on other days",
        },
        "sessions": len(series),
        "focus": cfg.focus,
        "minutes": axis,
        "dropped": list(cfg.dropped),
        "series": series,
        "ratio": ratio_block,
        "bands": _clock_bands(cfg),
        "band_grid": _band_grid(cfg),
        "band_lookup": _band_lookup(cfg),
        "events": _scan_events(cfg),
    }

    blob = dumps_payload(payload)
    out_path.write_text(blob, encoding="utf-8")
    kb = len(blob.encode("utf-8")) / 1024.0
    avg = series[-1]
    print(f"wrote {out_path} ({kb:.1f} KB, {len(series)} sessions, "
          f"{len(payload['events'])} event dots, {len(payload['bands'])} bands) "
          f"+ {AVG_DATE} ({avg['bars']} pts, mean of {real_n} sessions)")
    return payload


if __name__ == "__main__":
    pass
