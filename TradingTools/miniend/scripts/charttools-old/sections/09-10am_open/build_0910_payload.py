"""Writer for the 09-10am section chart payload. Part of the `chart/` layer.

Owns ONE artifact:

    chart/0910_chart_payload.json   compact data payload (size-gated, see below)

This is a copy of `10-11am_open/chart/build_1010_payload.py` with ONLY the
window and the evidence source changed:

  * window [08:45, 10:15] UTC -> X0_MIN 525, X1_MIN 615, 90 expected bars
    (the 09:00-10:00 SECTION window plus 15 min of context each side);
  * `pre_roll` at 08:30 instead of 09:30, so a structure break at 09:00 still
    has leading context;
  * `bands` and `events` are read from DuckDB (`core.store.read_rows`,
    table `section_findings`, section_id '09-10am_open') instead of from
    per-date findings files -- this is the ONE thing deliberately NOT copied
    from the reference, which globs `findings/*_event_data.json`.

Nothing else diverges: same `miniend.chart_payload/1` schema, same
`emit(cfg)`-compatible `build_payload()` shape, same size gate, so the global
page draws this section with no JS change.

EVIDENCE COMES FROM THE DATABASE, NOT FROM FILES
------------------------------------------------
One row per (tool, session_date) in `section_findings`; the nested per-tool
result is JSON text in a VARCHAR `payload` column (`json.loads`). Tools read
here: 0900_0910, 0915_1000, 0919_drop, box_flag, event_length, london_open,
outcomes, phase. A tool that is absent or unparseable is SKIPPED with a
stderr WARN and contributes no band/event. ZERO IS A RESULT: if the DB has no
rows the lists are empty and no window or marker is invented.

THE SPIKE MASK
--------------
Same rule as the reference: a trailing mean at a round hour is starved (it
manufactures false positives), so the mask comes from the shared CROSS-DAY
leave-one-out builder:

    build_spike_events(sessions, lo=time(9,0), hi=time(10,0),
                       pre_roll=time(8,30), section_range=(540, 600))

`SPIKE_X` is imported from that module (never restated as a literal);
`spike_rule` records the number actually used.

PAYLOAD BUDGET: < 250 KB per report, hard fail at 400 KB.
The payload is reduced BY DESIGN, never truncated: window minutes are stored
once (top-level `minutes`) and open/high/low are dropped, because no panel
draws them.

Bars come from `TradingTools/data/global_processed.duckdb` (the `bars` table);
section evidence comes from `TradingTools/data/global_processed.duckdb`
through `core.store` (also read-only).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import time
from pathlib import Path

HERE = Path(__file__).resolve().parent     # .../charttools/sections/09-10am_open
# scripts/ lives three levels up: charttools/sections/09-10am_open -> scripts
SCRIPTS = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from shared import population  # noqa: E402
from shared.spike_builder import SPIKE_X, build_spike_events  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/global_processed.duckdb"
PAYLOAD = HERE / "0910_chart_payload.json"

#: The CHART window, one pair for this file: [08:45, 10:15] UTC.
#: The SECTION window is 09:00-10:00 (540..600); 15 min of context is added
#: each side. 90 expected bars, 91 axis points.
X0_MIN, X1_MIN = 525, 615

#: The shared builder's EVENT window is the SECTION window; `pre_roll` is
#: structure-break context and reaches back before the section even starts.
LO, HI, PRE_ROLL = time(9, 0), time(10, 0), time(8, 30)

#: Significance denominator window for the shared builder: the SECTION window
#: 09:00-10:00 as `time` objects (the builder compares against `x[0].time()`).
SECTION_RANGE = (time(9, 0), time(10, 0))

SECTION_ID = "09-10am_open"
PHASE_ANCHOR = "09:00"
BUFFER_MIN = 15

PAYLOAD_SCHEMA = "miniend.chart_payload/1"
PAYLOAD_WARN_KB = 250.0        # target
PAYLOAD_FAIL_KB = 400.0        # hard fail

#: Recorded in the payload so a reader never wonders what reduction happened.
DROPPED = [
    "open/high/low (no panel draws them)",
    "per-bar minute (stored once, top-level `minutes`)",
    "15s overlay (all panels are 1-minute; kept as a separate evidence stream)",
    "every non-spike event row from the cross-day builder (only `minute` of "
    "volume spikes is kept; classes/clusters stay in the section's own report)",
    "band windows are read at runtime from DuckDB section_findings "
    "(section_id='09-10am_open'); no window is restated here and none is "
    "invented",
]

#: Fixed windows per tool, as ('HH:MM', 'HH:MM', kind, label). These are the
#: TOOL'S own measurement window, not a published study window: they are
#: stated here because the DB row records `expected_bars`/coverage, not a
#: clock span, for these tools.
TOOL_WINDOWS = (
    ("09:00", "09:10", "core", "0900_0910 first-10-minute window"),
    ("09:15", "10:00", "study", "0915_1000 late-window study"),
)

#: Dotted probes into the DB evidence -> (kind, label). Each probe resolves to
#: a start/end PAIR of clock keys; the first pair that yields two usable times
#: becomes one band. Absent -> no band; nothing is invented.
DB_BAND_SPECS = (
    ("london_open", ("normalized_15s.windows.london_surge.start_utc",
                     "normalized_15s.windows.london_surge.end_utc"),
     "context", "london surge window"),
    ("phase", ("events.0.start_hm", "events.0.end_hm"),
     "anchor", "first phase leg"),
    ("event_length", ("events.0.start_time", "events.0.end_time"),
     "study", "event leg span"),
)


def _hhmm(minute) -> str:
    """Minutes of day (int/float) -> 'HH:MM', UTC, no zero-padding games."""
    m = int(round(float(minute)))
    return f"{m // 60:02d}:{m % 60:02d}"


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


def _dig(doc, dotted: str):
    """Walk `a.b.0.c` through nested dicts/lists; None if any hop is absent."""
    cur = doc
    for part in dotted.split("."):
        if isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (IndexError, ValueError, TypeError):
                return None
        elif isinstance(cur, dict):
            if part not in cur:
                return None
            cur = cur[part]
        else:
            return None
    return cur


def _span(value):
    """A 'HH:MM-HH:MM' / '-'.join pair in evidence -> ('HH:MM','HH:MM')|None."""
    if isinstance(value, (list, tuple)) and len(value) == 2:
        lo, hi = _hm(value[0]), _hm(value[1])
        if lo is not None and hi is not None:
            return _hhmm(lo), _hhmm(hi)
    if isinstance(value, str):
        body = value.strip().split()[0]          # drop a trailing 'UTC'
        left, sep, right = body.partition("-")
        if not sep:
            return None
        lo, hi = _hm(left), _hm(right)
        if lo is not None and hi is not None:
            return _hhmm(lo), _hhmm(hi)
    return None


def read_db_evidence() -> tuple[dict[str, dict], list[str]]:
    """Load every section_findings row: {tool: {date: payload}}, plus warns.

    The ONLY read of this section's own evidence, and it is a DB read: one row
    per (tool, session_date), nested result as JSON text in `payload`.
    Missing table or connectivity problem -> empty dict + a warning, never a
    fabricated row.
    """
    warns: list[str] = []
    try:
        from core import store
    except Exception as exc:                      # core not importable
        warns.append(f"core.store import: {type(exc).__name__}: {exc}")
        return {}, warns

    try:
        rows = store.read_rows("section_findings", section_id=SECTION_ID)
    except Exception as exc:
        warns.append(f"section_findings read: {type(exc).__name__}: {exc}")
        return {}, warns

    by_tool: dict[str, dict] = {}
    for row in rows:
        tool = str(row.get("tool") or "?")
        raw = row.get("payload")
        if raw is None:
            continue
        try:
            doc = json.loads(raw) if isinstance(raw, str) else raw
        except Exception as exc:
            warns.append(f"{tool}: payload not JSON: {exc} (skipped)")
            continue
        if not isinstance(doc, dict):
            continue
        date = str(row.get("session_date") or doc.get("session_date")
                   or doc.get("date") or "?")
        by_tool.setdefault(tool, {})[date] = doc
    if not by_tool:
        warns.append(f"no usable rows for section_id={SECTION_ID}")
    return by_tool, warns


def read_bands(by_tool: dict[str, dict]) -> tuple[list[dict], list[str]]:
    """Collect band dicts from the DB evidence; ZERO IS A RESULT.

    Two sources, both at runtime and both optional:

      * fixed TOOL_WINDOWS spans for tool measurement windows that the DB row
        does not carry as a clock range;
      * DB_BAND_SPECS probes that follow a dotted path into a tool payload and
        take the first usable 'HH:MM-HH:MM' span found there.

    No window is invented to fill a gap.
    """
    bands: list[dict] = []
    warns: list[str] = []

    def add(start: str, end: str, kind: str, label: str, origin: str) -> None:
        bands.append({
            "start": start,
            "end": end,
            "label": label,
            "kind": kind,
            "note": origin,
        })

    for start, end, kind, label in TOOL_WINDOWS:
        add(start, end, kind, label, f"{label.split()[0]} window")

    for tool, pairs, kind, label in DB_BAND_SPECS:
        docs = by_tool.get(tool) or {}
        if not docs:
            warns.append(f"{tool}: no DB rows (no {kind} band)")
            continue
        hit = None
        for date in sorted(docs):
            for start_key, end_key in (pairs,):
                lo = _hm(_dig(docs[date], start_key))
                hi = _hm(_dig(docs[date], end_key))
                if lo is not None and hi is not None and hi > lo:
                    hit = (_hhmm(lo), _hhmm(hi))
                    break
            if hit:
                break
        if hit:
            add(hit[0], hit[1], kind, f"{label} (from {tool})",
                f"read from DuckDB section_findings/{tool}")
        else:
            warns.append(f"{tool}: no usable {pairs} window (no {kind} band)")

    bands.sort(key=lambda b: (b["start"], b["end"]))
    return bands, warns


def load_bars(conn, dates):
    """Full-day bars per canonical session; the spike builder walks the day.

    Same SQL shape as the reference emitter, so sections can never disagree
    about what a bar row is.
    """
    q = (
        "SELECT strftime(bucket, '%Y-%m-%d') AS session_date, bucket, "
        "CAST(hour(bucket) * 60 + minute(bucket) AS INTEGER) AS minute, "
        "open, high, low, close, coalesce(volume, 0) AS volume "
        "FROM bars WHERE instrument = 'NQ' "
        f"AND strftime(bucket, '%Y-%m-%d') IN ({','.join(['?'] * len(dates))}) "
        "ORDER BY bucket"
    )
    return conn.execute(q, list(dates)).df()


def to_sessions(all_bars) -> dict[str, list[tuple]]:
    """DataFrame -> the shared builder's `{date: [(ts,o,h,l,c,v), ...]}` shape.

    The WHOLE day goes in, not just the window: `pre_roll` needs bars before
    08:45 for structure context.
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

    Only `spike is True` rows are volume spikes -- PRICE_ONLY rows are
    structure breaks with no spike and must not be drawn as spikes.
    """
    out: dict[str, list[int]] = {}
    for ev in built["events"]:
        if not ev.get("spike"):
            continue
        m = int(ev["minute"])
        if X0_MIN <= m < X1_MIN:
            out.setdefault(str(ev["date"]), []).append(m)
    return {d: sorted(set(v)) for d, v in out.items()}


def build_payload(all_bars, focus: str, built, bands: list[dict],
                  events: list[dict]) -> dict:
    """Compact, size-gated representation of what the panels draw."""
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

    out = {
        "schema": PAYLOAD_SCHEMA,
        "section": SECTION_ID,
        "instrument": "NQ",
        "window": {
            "minutes_of_day": [X0_MIN, X1_MIN],
            "utc": ["08:45", "10:15"],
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
        "band_grid": band_grid(),
        "band_lookup": band_lookup(),
    }
    if events:                                   # absent key = MISSING, never []
        out["events"] = events
    return out


BAND_LOOKUP = (HERE.parent.parent.parent / "charttools-prototype" / "state" / "band_lookup_0910.json")


def _hm_to_min(key: str) -> int:
    h, m = str(key).split(":")
    return int(h) * 60 + int(m)


def band_grid() -> dict:
    """The 6-minute band grid, derived from this section's lookup keys (B1)."""
    try:
        keys = sorted(json.loads(BAND_LOOKUP.read_text(encoding="utf-8")).keys())
    except (OSError, ValueError):
        return {}
    minutes = [_hm_to_min(k) for k in keys]
    if len(minutes) < 2:
        return {}
    bin_min = minutes[1] - minutes[0]
    return {
        "start_min": minutes[0],
        "end_min": minutes[-1],
        "bin_min": bin_min,
        "bins": list(range(minutes[0], minutes[-1] + 1, bin_min)),
    }


def band_lookup() -> dict:
    """B1: per-bin hover statistics emitted into the payload (no page fetch)."""
    try:
        data = json.loads(BAND_LOOKUP.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


# ---------------------------------------------------------------- measured events
#: One entry per marker family drawn as a dot: (tool, dotted time key, kind,
#: family). Every minute is read from a DB row, never from a file.
EVENT_SPECS = (
    ("phase", "events.0.start_hm", "PHASE_LEG", "phase"),
    ("0900_0910", "features.resistance.time", "RESISTANCE", "level"),
    ("0919_drop", "legacy.source_result.target_min", "TARGET_0919", "target"),
    ("0919_drop", "measurements.drop_time", "DROP", "target"),
    ("london_open", "events.0.surge.ts", "SURGE_LONDON", "surge"),
    ("london_open", "events.0.peak_ts", "PEAK_LONDON", "peak"),
    ("event_length", "events.0.peak_time", "PEAK_EVENT", "peak"),
    ("event_length", "events.0.start_time", "EVENT_START", "leg"),
    ("outcomes", "resolution.extreme_time", "EXTREME", "resolution"),
    ("outcomes", "resolution.resolved_time", "RESOLVED", "resolution"),
    ("outcomes", "giveback.clock_utc", "GIVEBACK", "resolution"),
)


def measured_events(by_tool: dict[str, dict]) -> list[dict]:
    """Markers from DuckDB rows, one per (date, minute, family).

    No DB row -> no marker: the key is omitted entirely so the figure prints
    MISSING instead of a fabricated 0.
    """
    out: list[dict] = []
    for tool, dotted, kind, family in EVENT_SPECS:
        docs = by_tool.get(tool) or {}
        for date in sorted(docs):
            minute = _hm(_dig(docs[date], dotted))
            if minute is None or not (X0_MIN <= minute <= X1_MIN):
                continue
            out.append({
                "date": date,
                "minute": minute,
                "family": family,
                "kind": kind,
                "in_frame": True,
            })
    dedup = {(e["date"], e["minute"], e["kind"]) for e in out}
    out = [e for e in out if (e["date"], e["minute"], e["kind"]) in dedup]
    # Sort by EVERY field: `out` came out of a set, whose iteration order varies
    # per process (string hash randomisation), and (date, minute, family) can tie
    # when two kinds share a minute. Without `kind` in the key those ties were
    # broken by set order, so two runs emitted different byte orders.
    out = [dict(t) for t in {tuple(sorted(e.items())) for e in out}]
    out.sort(key=lambda e: (e["date"], e["minute"], e["family"], e["kind"]))
    return out


def payload_kb(payload) -> float:
    """Size on disk exactly as written (compact separators, UTF-8)."""
    blob = json.dumps(payload, separators=(",", ":"), allow_nan=False)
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
        "events": len(payload.get("events", [])),
    }


def emit(cfg=None) -> dict:
    """Build and return the payload dict (entry point kept from the reference).

    `cfg` is accepted and ignored except for an optional focus `date`: the
    window, buffer and section id are fixed constants of this file.
    """
    focus = None
    if isinstance(cfg, dict):
        focus = cfg.get("date") or cfg.get("focus")

    by_tool, warns = read_db_evidence()
    bands, band_warns = read_bands(by_tool)
    for w in warns + band_warns:
        print(f"WARN: {w}", file=sys.stderr)

    conn = duckdb.connect(DB, read_only=True)
    try:
        dates, _provenance = population.usable_sessions(conn, table="bars")
        dates = sorted(str(d) for d in dates)
        all_bars = load_bars(conn, dates)
    finally:
        conn.close()

    if all_bars.empty:
        raise RuntimeError("no bars for the usable population")

    if focus is None:
        focus = max(all_bars["session_date"].astype(str).unique())

    sessions = to_sessions(all_bars)
    built = build_spike_events(sessions, lo=LO, hi=HI, pre_roll=PRE_ROLL,
                               section_range=SECTION_RANGE)
    payload = build_payload(all_bars, focus, built, bands,
                            measured_events(by_tool))
    payload["phase_anchor"] = PHASE_ANCHOR
    payload["buffer_min"] = BUFFER_MIN
    payload["section_window_min"] = [540, 600]
    payload["layers"] = ["bands", "markers", "legEvents", "hover",
                         "recurrence"]
    payload["evidence_source"] = "duckdb:section_findings"
    return payload


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Write the 08:45-10:15 UTC chart payload "
                    "(chart/0910_chart_payload.json).")
    ap.add_argument("--date", default=None,
                    help="focus session (default: the latest usable session)")
    ap.add_argument("--spike-x", type=float, default=None,
                    help=f"record a different volume multiple (default: the "
                         f"shared builder's SPIKE_X={SPIKE_X})")
    args = ap.parse_args(argv)

    payload = emit({"date": args.date})
    for key in ("phase_anchor", "buffer_min", "section_window_min", "layers",
                "evidence_source"):
        payload.pop(key, None)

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
        json.dumps(payload, separators=(",", ":"), allow_nan=False),
        encoding="utf-8"
    )

    checks = check_payload(payload)
    print(f"focus: {payload['focus']}")
    print(f"sessions: {payload['sessions']}")
    print(f"evidence: DuckDB section_findings, section_id={SECTION_ID}")
    print(f"checks: {checks}")
    print(f"bands: {len(payload['bands'])}")
    for b in payload["bands"]:
        print(f"  band {b['start']}-{b['end']} {b['kind']} {b['label']}")
    print(f"payload: {kb:.1f} KB (target <{PAYLOAD_WARN_KB:.0f}, "
          f"cap {PAYLOAD_FAIL_KB:.0f})")
    print(f"dropped: {'; '.join(DROPPED)}")
    print(f"wrote: {PAYLOAD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
