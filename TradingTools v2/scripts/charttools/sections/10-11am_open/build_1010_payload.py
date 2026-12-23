"""Writer for the 10-11am section chart payload. Part of the `charttools/` layer.

Owns ONE artifact:

    1010_chart_payload.json   compact data payload (size-gated, see below),
                              written BESIDE this emitter in
                              `charttools/sections/10-11am_open/`

This is a copy of `12-1pm_open/chart/build_1200_payload.py` with ONLY the
window changed: [10:00, 11:00) UTC instead of [12:00, 13:00), 60 expected bars
instead of 60, `pre_roll` at 09:30 instead of 11:30 -- so the two payloads stay
interchangeable and the figure can draw either without a branch.

ONE EXTENSION: THE `bands` LIST
-------------------------------
The reference payload records only the window pair. This section owns several
findings artifacts that each define their OWN time windows (a core/context
shape study, a start-of-hour anchor/search/resolution study, a late-hour
movement study). Rather than restating those windows here -- which would drift
the moment a finding is re-run -- `bands` is read AT RUNTIME from the section's
own evidence files:

    findings/shape_0950_1020_both_all.json          core, context
    findings/start_of_hour_all.json                 anchor, search, resolution
    context/findings/late_hour_movement_all.json    study

A source file that is missing or unparseable is SKIPPED with a stderr WARN and
contributes NO band. If nothing is readable the list is empty -- a zero is a
result, never a reason to invent a window.

THE SPIKE MASK
--------------
Same divergence as the reference: a TRAILING mean at a round hour is starved
(it manufactures false positives), so the mask comes from the shared CROSS-DAY
leave-one-out builder instead:

    build_spike_events(sessions, lo=time(10,0), hi=time(11,0),
                       pre_roll=time(9,30))

`SPIKE_X` is imported from that module (never restated as a literal here);
`spike_rule` records the number that was actually used.

PAYLOAD BUDGET: < 250 KB per report, hard fail at 400 KB.
The payload is reduced BY DESIGN, never truncated:
  * window minutes are stored once (top-level `minutes`), not per bar;
  * `open`/`high`/`low` are dropped: no panel draws them (price panel =
    close, volume panel = volume);
  * the 15-second overlay is NOT in the payload: all three panels are
    1-minute, so 15s would add ~4x the rows and change nothing that is
    drawn. It stays a separate evidence stream (`event_data/normalized_15s/`).
What is kept: per session `close`, `volume`, and the spike minutes the
shared cross-day builder flags -- exactly what the figure draws.

Bars come from `TradingTools v2/data/duckdb/replaydata.duckdb`, opened READ-ONLY.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import time
from pathlib import Path

HERE = Path(__file__).resolve().parent     # .../charttools/sections/10-11am_open
# scripts/ lives three levels up: charttools/sections/10-11am_open -> scripts
SCRIPTS = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(HERE))
# The SECTION directory (findings/, context/) is a SIBLING of charttools/, not
# HERE.parent -- HERE.parent is charttools/sections and would silently look for
# findings/ in the wrong place.
SECTION = SCRIPTS / "10-11am_open"

import duckdb  # noqa: E402

from shared import population  # noqa: E402
from shared.spike_builder import SPIKE_X, build_spike_events  # noqa: E402

from _shared.payload_core import DB, PAYLOAD_WARN_KB, PAYLOAD_FAIL_KB, dumps_payload  # noqa: E402
PAYLOAD = HERE / "1010_chart_payload.json"

#: THE window, one pair for this file: [10:00, 11:00) UTC, minutes of day.
X0_MIN, X1_MIN = 600, 660

#: The shared builder's window. `pre_roll` is structure-break context: the
#: builder needs bars BEFORE 10:00 to judge a break at 10:00.
LO, HI, PRE_ROLL = time(10, 0), time(11, 0), time(9, 30)

PAYLOAD_SCHEMA = "miniend.chart_payload/1"

#: Recorded in the payload so a reader never wonders what reduction happened.
DROPPED = [
    "open/high/low (no panel draws them)",
    "per-bar minute (stored once, top-level `minutes`)",
    "15s overlay (all panels are 1-minute; kept as event_data/normalized_15s/)",
    "every non-spike event row from the cross-day builder (only `minute` of "
    "volume spikes is kept; classes/clusters stay in the section's own report)",
    "band windows are read at runtime from this section's own findings "
    "(findings/shape_0950_1020_both_all.json, findings/start_of_hour_all.json, "
    "context/findings/late_hour_movement_all.json); no window is restated here "
    "and none is invented",
]

#: Section-relative evidence paths the `bands` list reads, with the prose that
#: says what each study is. The WINDOWS come from the files, never from here.
BAND_SOURCES = (
    "findings/shape_0950_1020_both_all.json",
    "findings/start_of_hour_all.json",
    "context/findings/late_hour_movement_all.json",
)


def _hhmm(minute) -> str:
    """Minutes of day (int/float) -> 'HH:MM', UTC, no zero-padding games."""
    m = int(round(float(minute)))
    return f"{m // 60:02d}:{m % 60:02d}"


def _load_json(path: Path):
    """Read one evidence file; raise on missing/unparseable (caller warns)."""
    return json.loads(path.read_text(encoding="utf-8"))


def read_bands(section_dir: Path) -> tuple[list[dict], list[str]]:
    """Collect the section's study windows as band dicts; ZERO IS A RESULT.

    Every band is read from the section's OWN evidence at runtime:

      * `findings/shape_0950_1020_both_all.json` -> `window.core` (kind core)
        and `window.context` (kind context); the file states both as
        "HH:MM:SS-HH:MM:SS UTC" strings.
      * `findings/start_of_hour_all.json` -> `window.pre_lo`/`pre_hi` (kind
        anchor), `window.search_lo`/`search_hi` (kind search) and
        `window.resolution_hi` paired with `resolution_lo` (defaults to
        `search_lo`) (kind resolution); minutes of day.
      * `context/findings/late_hour_movement_all.json` -> `study_window_utc`
        (kind study), stated as "HH:MM-HH:MM".

    A source that is missing or unparseable contributes NO band and is
    reported in the returned warnings list -- the caller prints them to
    stderr. If nothing is readable the band list is empty: a zero is a result
    and no window may be invented to fill the gap.
    """
    bands: list[dict] = []
    warns: list[str] = []

    def add(start: str, end: str, kind: str, label: str, rel: str) -> None:
        bands.append({
            "start": start,
            "end": end,
            "label": label,
            "kind": kind,
            "note": f"read from {rel}",
        })

    def span_from_minutes(lo, hi) -> tuple[str, str]:
        return _hhmm(lo), _hhmm(hi)

    def span_from_text(text: str) -> tuple[str, str]:
        """'09:50:00-10:20:00 UTC' / '10:15-11:15' -> ('09:50', '10:20')."""
        body = str(text).strip().split()[0]          # drop a trailing 'UTC'
        left, _, right = body.partition("-")
        return left[:5], right[:5]

    # (1) core / context shape study -------------------------------------
    rel = BAND_SOURCES[0]
    try:
        doc = _load_json(section_dir / rel)
        win = doc["window"]
        start, end = span_from_text(win["core"])
        add(start, end, "core",
            f"core window {start}-{end} (both-direction 10:00 shape study)",
            rel)
        start, end = span_from_text(win["context"])
        add(start, end, "context",
            f"context window {start}-{end} (wide bracket around the core)",
            rel)
    except Exception as exc:                     # missing or unparseable
        warns.append(f"{rel}: {type(exc).__name__}: {exc} (skipped)")

    # (2) start-of-hour anchor / search / resolution ---------------------
    rel = BAND_SOURCES[1]
    try:
        doc = _load_json(section_dir / rel)
        win = doc["window"]
        start, end = span_from_minutes(win["pre_lo"], win["pre_hi"])
        add(start, end, "anchor",
            f"pre-anchor ruler {start}-{end} (bars before the 10:00 anchor)",
            rel)
        start, end = span_from_minutes(win["search_lo"], win["search_hi"])
        add(start, end, "search",
            f"search window {start}-{end} (where the anchor event is looked for)",
            rel)
        res_lo = win.get("resolution_lo", win["search_lo"])
        start, end = span_from_minutes(res_lo, win["resolution_hi"])
        add(start, end, "resolution",
            f"resolution window {start}-{end} (how far the anchor event runs)",
            rel)
    except Exception as exc:
        warns.append(f"{rel}: {type(exc).__name__}: {exc} (skipped)")

    # (3) late-hour movement study ---------------------------------------
    rel = BAND_SOURCES[2]
    try:
        doc = _load_json(section_dir / rel)
        start, end = span_from_text(doc["study_window_utc"])
        add(start, end, "study",
            f"study window {start}-{end} (late-hour movement recurrence)",
            rel)
    except Exception as exc:
        warns.append(f"{rel}: {type(exc).__name__}: {exc} (skipped)")

    return bands, warns


def load_bars(conn, dates):
    """Full-day bars per canonical session; the spike builder walks the day.

    Same SQL shape as `1-230pm_open/chart/build_1230_chart.py`, so the two
    sections can never disagree about what a bar row is.
    """
    q = (
        "SELECT strftime(bucket, '%Y-%m-%d') AS session_date, bucket, "
        "CAST(hour(bucket) * 60 + minute(bucket) AS INTEGER) AS minute, "
        "open, high, low, close, coalesce(volume, 0) AS volume "
        "FROM bars_1min WHERE instrument = 'NQ' "
        f"AND strftime(bucket, '%Y-%m-%d') IN ({','.join(['?'] * len(dates))}) "
        "ORDER BY bucket"
    )
    return conn.execute(q, list(dates)).df()


def to_sessions(all_bars) -> dict[str, list[tuple]]:
    """DataFrame -> the shared builder's `{date: [(ts,o,h,l,c,v), ...]}` shape.

    The WHOLE day goes in, not just the window: `pre_roll` needs the bars
    before 10:00 for structure context.
    """
    sessions: dict[str, list[tuple]] = {}
    for row in all_bars.sort_values("bucket").itertuples(index=False):
        ts = row.bucket
        ts = ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts
        sessions.setdefault(str(row.session_date), []).append(
            (ts, float(row.open), float(row.high), float(row.low),
             float(row.close), float(row.volume or 0))
        )
    return sessions


def spike_minutes_by_date(built) -> dict[str, list[int]]:
    """Volume-spike minutes per session, from the shared builder's events.

    The events expose `minute` (minutes of day) and `spike` (bool). Only
    `spike is True` rows are volume spikes -- PRICE_ONLY rows are structure
    breaks with no spike and must not be drawn as spikes.
    """
    out: dict[str, list[int]] = {}
    for ev in built["events"]:
        if not ev.get("spike"):
            continue
        m = int(ev["minute"])
        if X0_MIN <= m < X1_MIN:
            out.setdefault(str(ev["date"]), []).append(m)
    return {d: sorted(set(v)) for d, v in out.items()}


def build_payload(all_bars, focus: str, built, bands: list[dict]) -> dict:
    """Compact, size-gated representation of what the three panels draw."""
    disp = all_bars[all_bars["minute"].between(X0_MIN, X1_MIN)]
    minutes = list(range(X0_MIN, X1_MIN + 1))
    spikes_by_date = spike_minutes_by_date(built)

    series = []
    for date in sorted(disp["session_date"].astype(str).unique()):
        g = disp[disp["session_date"].astype(str) == date].set_index("minute")
        close = [None if v is None else round(float(v), 2)
                 for v in g["close"].reindex(minutes).tolist()]
        volume = [None if v != v else int(v)
                  for v in g["volume"].reindex(minutes).tolist()]
        series.append({
            "date": date,
            "bars": int(sum(1 for v in close if v is not None)),
            "close": close,
            "volume": volume,
            "spike_minutes": spikes_by_date.get(date, []),
        })

    return {
        "schema": PAYLOAD_SCHEMA,
        "section": "10-11am_open",
        "instrument": "NQ",
        "window": {
            "minutes_of_day": [X0_MIN, X1_MIN],
            "utc": ["10:00", "11:00"],
            "half_open": True,
            "expected_bars": X1_MIN - X0_MIN,
        },
        "spike_rule": {
            "x": float(SPIKE_X),
            "baseline": "hour_slot",
            "scope": "cross-day leave-one-out mean of the SAME clock minute "
                     "on other days",
        },
        "sessions": len(series),
        "focus": focus,
        "minutes": minutes,
        "dropped": DROPPED,
        "series": series,
        "bands": bands,
    }


# ---------------------------------------------------------------- measured events
# The authority for these markers is the DB, not the old per-date files: the
# `length` rows of `section_findings` (written by
# `10-11am_open/pipelines/migrate_1011_findings.py` from
# `tools/event_length_measurer.py`) carry the surge (`event1`/`event2`:
# start_time + direction + length_minutes) and `abs_peak_time` with
# `volume_ratio_peak_to_avg`. The date is the ROW's `session_date` -- the
# migration keyed it off the file name, never off a payload that could lie.
# TRAP: `phase` in that payload is a STATUS STRING ("BUILDING"), not a detector
# block — reading it as a dict raises AttributeError (unlike 1-230pm, where
# `phase` IS a nested result).
SECTION_ID = "10-11am_open"
LENGTH_TOOL = "length"


def _hm(value):
    """'HH:MM[:SS]' -> minute of day, or None. Never guesses a missing time."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value
    parts = str(value).strip().split(":")
    if len(parts) < 2:
        return None
    try:
        return int(parts[0]) * 60 + int(parts[1])
    except ValueError:
        return None


def _length_docs() -> list[tuple[str, dict]]:
    """[(session_date, payload)] for the `length` rows; WARN + [] if unreadable.

    One DB read, no glob: a missing table or an absent DB is a reported
    condition (stderr), never a traceback and never a fabricated row.
    """
    try:
        from core import store
        rows = store.read_rows("section_findings", section_id=SECTION_ID,
                               tool=LENGTH_TOOL)
    except Exception as exc:                      # absent DB / missing table
        print(f"WARN: section_findings read (section_id={SECTION_ID}, "
              f"tool={LENGTH_TOOL}): {type(exc).__name__}: {exc}", file=sys.stderr)
        return []
    out: list[tuple[str, dict]] = []
    for row in rows:
        raw = row.get("payload")
        try:
            doc = json.loads(raw) if isinstance(raw, str) else raw
        except Exception as exc:
            print(f"WARN: {row.get('session_date')}: payload is not JSON: {exc}",
                  file=sys.stderr)
            continue
        if isinstance(doc, dict):
            out.append((str(row.get("session_date") or "?"), doc))
    return out


def measured_events() -> list[dict]:
    """Surge + peak markers from the `length` rows in `section_findings`.

    No evidence -> no events: the caller omits the key entirely so the figure prints
    MISSING instead of a fabricated 0.
    """
    out: list[dict] = []
    for date, rec in _length_docs():
        if rec.get("status") != "OK":
            continue
        for slot in ("event1", "event2"):
            ev = rec.get(slot)
            if not isinstance(ev, dict):
                continue
            minute = _hm(ev.get("start_time"))
            if minute is None:
                continue
            out.append({
                "date": date, "minute": minute, "family": "surge",
                "kind": "SURGE_%s_%smin" % (str(ev.get("direction") or "?"),
                                            ev.get("length_minutes") or "?"),
                "in_frame": True,
            })
        peak = _hm(rec.get("abs_peak_time"))
        if peak is not None:
            out.append({
                "date": date, "minute": peak, "family": "peak",
                "kind": "PEAK_%sx" % (rec.get("volume_ratio_peak_to_avg") or "?"),
                "in_frame": True,
            })
    out = [e for e in out if X0_MIN <= int(e["minute"]) <= X1_MIN]
    out.sort(key=lambda e: (e["date"], e["minute"], e["family"]))
    return out


def payload_kb(payload) -> float:
    """Size on disk exactly as written (compact separators, UTF-8)."""
    blob = dumps_payload(payload)
    return len(blob.encode("utf-8")) / 1024.0


def check_payload(payload) -> dict:
    """Cheap structural checks, printed so a bad run is visible in the log."""
    minutes = payload["minutes"]
    axis = set(minutes)
    n_bars = sum(s["bars"] for s in payload["series"])
    stray = [m for s in payload["series"] for m in s["spike_minutes"]
             if m not in axis]
    misaligned = [s["date"] for s in payload["series"]
                  if len(s["close"]) != len(minutes)
                  or len(s["volume"]) != len(minutes)]
    offgrid = sum(1 for s in payload["series"] for v in s["close"]
                  if v is not None and abs(v / 0.25 - round(v / 0.25)) > 1e-6)
    return {
        "minutes": len(minutes),
        "expected_bars": payload["window"]["expected_bars"],
        "axis_ok": len(minutes) == payload["window"]["expected_bars"] + 1,
        "series": len(payload["series"]),
        "sessions_match": payload["sessions"] == len(payload["series"]),
        "bars_total": n_bars,
        "spikes_total": sum(len(s["spike_minutes"]) for s in payload["series"]),
        "spikes_in_axis": not stray,
        "aligned": not misaligned,
        "offgrid_closes": offgrid,
        "bands": len(payload["bands"]),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Write the 10:00-11:00 UTC chart payload "
                    "(chart/1010_chart_payload.json).")
    ap.add_argument("--date", default=None,
                    help="focus session (default: the latest usable session)")
    ap.add_argument("--spike-x", type=float, default=None,
                    help=f"record a different volume multiple (default: the "
                         f"shared builder's SPIKE_X={SPIKE_X})")
    args = ap.parse_args(argv)

    bands, band_warns = read_bands(SECTION)
    for w in band_warns:
        print(f"WARN: band source {w}", file=sys.stderr)

    conn = duckdb.connect(DB, read_only=True)
    try:
        dates, _provenance = population.usable_sessions(conn)
        dates = sorted(str(d) for d in dates)
        all_bars = load_bars(conn, dates)
    finally:
        conn.close()

    if all_bars.empty:
        print("FAIL: no bars for the usable population", file=sys.stderr)
        return 2

    focus = args.date if args.date else max(all_bars["session_date"].astype(str).unique())
    if focus not in set(dates):
        print(f"WARN: {focus} not a canonical session", file=sys.stderr)

    sessions = to_sessions(all_bars)
    built = build_spike_events(sessions, lo=LO, hi=HI, pre_roll=PRE_ROLL)

    payload = build_payload(all_bars, focus, built, bands)
    _events = measured_events()
    if _events:                                # absent key = MISSING, never a fake []
        payload["events"] = _events
    # --spike-x is a RECORD of the multiple in use; the mask above is the
    # shared builder's, so a mismatch is surfaced rather than silently drawn.
    if args.spike_x is not None and float(args.spike_x) != float(SPIKE_X):
        print(f"WARN: --spike-x {args.spike_x} != shared builder SPIKE_X "
              f"{SPIKE_X}; the mask still uses {SPIKE_X}", file=sys.stderr)

    kb = payload_kb(payload)
    if kb > PAYLOAD_FAIL_KB:
        print("FAIL: payload %.1f KB > hard cap %.0f KB" % (kb, PAYLOAD_FAIL_KB),
              file=sys.stderr)
        return 2
    if kb > PAYLOAD_WARN_KB:
        print("WARN: payload %.1f KB > target %.0f KB" % (kb, PAYLOAD_WARN_KB),
              file=sys.stderr)

    PAYLOAD.parent.mkdir(parents=True, exist_ok=True)
    PAYLOAD.write_text(
        dumps_payload(payload), encoding="utf-8"
    )

    checks = check_payload(payload)
    print(f"focus: {focus}")
    print(f"sessions: {len(dates)}")
    print(f"checks: {checks}")
    print(f"bands: {len(payload['bands'])}")
    for b in payload["bands"]:
        print(f"  band {b['start']}-{b['end']} {b['kind']} {b['label']}")
    print(f"events: {built['totals']}")
    print(f"payload: {kb:.1f} KB (target <{PAYLOAD_WARN_KB:.0f}, cap {PAYLOAD_FAIL_KB:.0f})")
    print(f"dropped: {'; '.join(DROPPED)}")
    print(f"wrote: {PAYLOAD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
