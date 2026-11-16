"""Writer for the 11-12am section chart payload. Part of the `chart/` layer.

Owns ONE artifact:

    chart/1110_chart_payload.json   compact data payload (size-gated, see below)

Same skeleton as `12-1pm_open/chart/build_1200_payload.py` and
`10-11am_open/chart/build_1010_payload.py` -- window [11:00, 12:00) UTC, 60
expected bars, `pre_roll` at 10:30 -- so the three payloads stay
interchangeable and one global figure draws any of them without a branch.

ONE EXTENSION: THE FIVE EVENT FAMILIES
--------------------------------------
This section owns five event families. A spike-only chart would hide four
fifths of it, so every marker carries `family`:

    consumption   findings/event_1100_consumption.json       one bundle, rows[]
    ladder        findings/event_1100_ladder_<DATE>.json     segments[] per date
    opening       findings/event_1100_opening.json           sessions[] summary
    smc           findings/event_1100_smc.json               {date: {depth: ...}}
    structures    findings/event_1100_structures.json        {date: {depth: ...}}

FRACTAL DEPTHS, NOT SESSIONS
----------------------------
In `event_1100_smc.json` and `event_1100_structures.json` the INNER keys are
integer-like strings ("1", "2", ...). They are FRACTAL DEPTHS of the same
session, not session indices and not windows. Reading them as sessions
multiplies one day into several and inflates every count. Each depth row is
therefore emitted with its `depth` recorded, and the summary is keyed by DATE.

A family whose evidence file is missing or unparseable contributes NO markers
and is named in `sources_missing` -- a zero is a result, and no marker is
invented to fill the gap.

THE SPIKE MASK
--------------
A trailing mean at a round hour is starved and manufactures positives, so the
mask comes from the shared CROSS-DAY leave-one-out builder:

    build_spike_events(sessions, lo=time(11,0), hi=time(12,0),
                       pre_roll=time(10,30))

`SPIKE_X` is imported from that module (never restated as a literal here);
`spike_rule` records the number that was actually used.

PAYLOAD BUDGET: < 250 KB per report, hard fail at 400 KB.
The payload is reduced BY DESIGN, never truncated: window minutes stored once,
`open`/`high`/`low` dropped, the 15s overlay absent (every panel is
1-minute), and event rows reduced to (minute, family, kind, in_frame).

Bars come from `TradingTools/data/replaydata.duckdb`, opened READ-ONLY.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import time
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # .../11-12am_open/chart
SECTION = HERE.parent                                  # .../11-12am_open
# scripts/shared lives two levels up from chart/: .../scripts/shared
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from shared import population  # noqa: E402
from shared.spike_builder import SPIKE_X, build_spike_events  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
PAYLOAD = HERE / "1110_chart_payload.json"

#: THE window, one pair for this file: [11:00, 12:00) UTC, minutes of day.
X0_MIN, X1_MIN = 660, 720

#: The shared builder's window; `pre_roll` is structure-break context.
LO, HI, PRE_ROLL = time(11, 0), time(12, 0), time(10, 30)

PAYLOAD_SCHEMA = "miniend.chart_payload/1"
PAYLOAD_WARN_KB = 250.0        # plan step 8: target
PAYLOAD_FAIL_KB = 400.0        # plan step 8: hard fail

FAMILIES = ("consumption", "ladder", "opening", "smc", "structures")

#: Recorded in the payload so a reader never wonders what reduction happened.
DROPPED = [
    "open/high/low (no panel draws them)",
    "per-bar minute (stored once, top-level `minutes`)",
    "15s overlay (all panels are 1-minute; kept as event_data/normalized_15s/)",
    "event price levels, extents and levels: markers carry (minute, family, kind, "
    "in_frame) only -- the numbers stay in findings/",
    "smc/structures swing counts and leg geometry: kept as a per-date summary, "
    "not per-row",
    "inner integer-like keys of smc/structures are FRACTAL DEPTHS, not sessions; "
    "each row records its depth instead of multiplying the session count",
]


def _hhmm(minute) -> str:
    """Minutes of day (int/float) -> 'HH:MM', UTC."""
    m = int(round(float(minute)))
    return f"{m // 60:02d}:{m % 60:02d}"


def _minute_of(text) -> int | None:
    """'10:58' / '2026-07-30 10:58:00' -> minutes of day. None if unparseable."""
    if text is None:
        return None
    body = str(text).strip()
    if " " in body:                       # 'YYYY-MM-DD HH:MM:SS'
        body = body.split(" ", 1)[1]
    parts = body.split(":")
    if len(parts) < 2:
        return None
    try:
        return int(parts[0]) * 60 + int(parts[1])
    except ValueError:
        return None


def _in_window(minute: int | None) -> bool:
    return minute is not None and X0_MIN <= minute < X1_MIN


def _load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# family readers -- each returns (rows, band_dicts, note)
# --------------------------------------------------------------------------
def read_consumption(section_dir: Path):
    """consumption rows -> markers + the four windows it publishes."""
    rel = "findings/event_1100_consumption.json"
    doc = _load_json(section_dir / rel)
    rows, bands = [], []
    for win_key, pair in (doc.get("windows") or {}).items():
        lo, hi = pair
        bands.append({
            "start": _hhmm(lo), "end": _hhmm(hi), "kind": win_key,
            "label": f"consumption {win_key} {_hhmm(lo)}-{_hhmm(hi)}",
            "note": f"read from {rel}",
        })
    for r in doc.get("rows") or []:
        m = _minute_of(r.get("start"))
        if not _in_window(m):
            continue
        rows.append({
            "date": str(r.get("date")), "minute": m, "family": "consumption",
            "kind": str(r.get("status") or "consumption"),
            "in_frame": True,
        })
    return rows, bands, rel


def read_ladder(section_dir: Path):
    """Ladder segments per date; `label` (LEG_UP/LEG_DOWN/...) is the kind."""
    rows, seen = [], set()
    files = sorted((section_dir / "findings").glob("event_1100_ladder_*.json"))
    for path in files:
        doc = _load_json(path)
        date = str(doc.get("date") or path.stem.rsplit("_", 1)[-1])
        for seg in doc.get("segments") or []:
            m = _minute_of(seg.get("start_time"))
            if not _in_window(m):
                continue
            key = (date, m, seg.get("label"))
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "date": date, "minute": m, "family": "ladder",
                "kind": str(seg.get("label") or "SEG"),
                "in_frame": bool(seg.get("in_frame", True)),
            })
    return rows, [], f"findings/event_1100_ladder_*.json ({len(files)} files)"


def read_opening(section_dir: Path):
    """Per-session direction summary + the published event window as a band."""
    rel = "findings/event_1100_opening.json"
    doc = _load_json(section_dir / rel)
    bands, summary = [], []
    win = doc.get("event_window_utc") or []
    if len(win) == 2:
        bands.append({
            "start": win[0], "end": win[1], "kind": "opening",
            "label": f"opening event window {win[0]}-{win[1]}",
            "note": f"read from {rel}",
        })
    for s in doc.get("sessions") or []:
        summary.append({
            "date": str(s.get("date")),
            "directions": s.get("directions") or {},
            "event_range_pts": s.get("event_range_pts"),
        })
    return [], bands, rel, summary


def read_depth_families(section_dir: Path):
    """smc + structures: {date: {depth: {...}}} -- DEPTHS ARE NOT SESSIONS."""
    out = {"smc": [], "structures": [], "notes": []}
    rel_smc = "findings/event_1100_smc.json"
    try:
        doc = _load_json(section_dir / rel_smc)
        for date in sorted(doc):
            for depth, body in (doc.get(date) or {}).items():
                for ev in (body or {}).get("events") or []:
                    if not ev.get("in_frame"):
                        continue
                    m = _minute_of(ev.get("time"))
                    if not _in_window(m):
                        continue
                    out["smc"].append({
                        "date": str(date), "minute": m, "family": "smc",
                        "kind": str(ev.get("kind") or "smc"),
                        "in_frame": True, "depth": str(depth),
                    })
    except Exception as exc:
        out["notes"].append(f"{rel_smc}: {type(exc).__name__}: {exc} (skipped)")

    rel_st = "findings/event_1100_structures.json"
    try:
        doc = _load_json(section_dir / rel_st)
        for date in sorted(doc):
            for depth, body in (doc.get(date) or {}).items():
                body = body or {}
                direction = body.get("direction") or {}
                ladder = body.get("ladder") or {}
                out["structures"].append({
                    "date": str(date), "depth": str(depth),
                    "status": body.get("status"),
                    "direction": direction.get("direction"),
                    "net_pts": direction.get("net_pts"),
                    "is_ladder": ladder.get("is_ladder"),
                    "max_same_direction_steps": ladder.get("max_same_direction_steps"),
                })
    except Exception as exc:
        out["notes"].append(f"{rel_st}: {type(exc).__name__}: {exc} (skipped)")
    return out


def read_events(section_dir: Path):
    """All five families -> (markers, bands, per-family counts, missing sources)."""
    markers: list[dict] = []
    bands: list[dict] = []
    counts = {f: 0 for f in FAMILIES}
    missing: list[str] = []
    summary: dict[str, list] = {"consumption": [], "opening": [], "structures": []}

    def note_missing(err: str) -> None:
        missing.append(err)

    try:
        rows, b, rel = read_consumption(section_dir)
        markers.extend(rows)
        bands.extend(b)
        counts["consumption"] = len(rows)
        doc = _load_json(section_dir / rel)
        for r in doc.get("rows") or []:
            summary["consumption"].append({
                "date": str(r.get("date")), "status": r.get("status"),
                "start": r.get("start"), "peak": r.get("peak"),
                "dir": r.get("dir"), "move": r.get("move"), "pct": r.get("pct"),
            })
    except Exception as exc:
        note_missing(f"consumption: {type(exc).__name__}: {exc}")

    try:
        rows, _b, _rel = read_ladder(section_dir)
        markers.extend(rows)
        counts["ladder"] = len(rows)
    except Exception as exc:
        note_missing(f"ladder: {type(exc).__name__}: {exc}")

    try:
        rows, b, _rel, summ = read_opening(section_dir)
        markers.extend(rows)
        bands.extend(b)
        # opening publishes a PER-SESSION direction summary, not timed markers:
        # its row count is the summary length, stated so a 0 never means
        # "silently dropped".
        counts["opening"] = len(summ)
        summary["opening"] = summ
    except Exception as exc:
        note_missing(f"opening: {type(exc).__name__}: {exc}")

    depth = read_depth_families(section_dir)
    markers.extend(depth["smc"])
    counts["smc"] = len(depth["smc"])
    summary["structures"] = depth["structures"]
    counts["structures"] = len(depth["structures"])
    missing.extend(depth["notes"])

    markers.sort(key=lambda r: (r["date"], r["minute"], r["family"], r["kind"]))
    return markers, bands, counts, missing, summary


# --------------------------------------------------------------------------
# bars
# --------------------------------------------------------------------------
def load_bars(conn, dates):
    """Full-day bars per canonical session; the spike builder walks the day."""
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
    """DataFrame -> the shared builder's `{date: [(ts,o,h,l,c,v), ...]}` shape."""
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
    """Volume-spike minutes per session (PRICE_ONLY breaks are not spikes)."""
    out: dict[str, list[int]] = {}
    for ev in built["events"]:
        if not ev.get("spike"):
            continue
        m = int(ev["minute"])
        if X0_MIN <= m < X1_MIN:
            out.setdefault(str(ev["date"]), []).append(m)
    return {d: sorted(set(v)) for d, v in out.items()}


def build_payload(all_bars, focus: str, built, markers, bands, counts, missing, summary) -> dict:
    """Compact, size-gated representation of what the figure draws."""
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
        "section": "11-12am_open",
        "instrument": "NQ",
        "window": {
            "minutes_of_day": [X0_MIN, X1_MIN],
            "utc": ["11:00", "12:00"],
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
        "families": list(FAMILIES),
        "family_counts": counts,
        "sources_missing": missing,
        "series": series,
        "events": markers,
        "family_summary": summary,
        "bands": bands,
    }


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
    stray_events = [e for e in payload["events"] if e["minute"] not in axis]
    known = set(payload["families"])
    bad_family = sorted({e["family"] for e in payload["events"]} - known)
    dates = {s["date"] for s in payload["series"]}
    stray_dates = sorted({e["date"] for e in payload["events"]} - dates)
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
        "events": len(payload["events"]),
        "events_in_axis": not stray_events,
        "events_known_family": not bad_family,
        "events_known_date": not stray_dates,
        "family_counts": payload["family_counts"],
        "sources_missing": len(payload["sources_missing"]),
        "bands": len(payload["bands"]),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Write the 11:00-12:00 UTC chart payload "
                    "(chart/1110_chart_payload.json).")
    ap.add_argument("--date", default=None,
                    help="focus session (default: the latest usable session)")
    ap.add_argument("--spike-x", type=float, default=None,
                    help=f"record a different volume multiple (default: the "
                         f"shared builder's SPIKE_X={SPIKE_X})")
    args = ap.parse_args(argv)

    markers, bands, counts, missing, summary = read_events(SECTION)
    for w in missing:
        print(f"WARN: event source {w}", file=sys.stderr)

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

    payload = build_payload(all_bars, focus, built, markers, bands, counts,
                            missing, summary)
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
        json.dumps(payload, separators=(",", ":"), allow_nan=False), encoding="utf-8"
    )

    checks = check_payload(payload)
    print(f"focus: {focus}")
    print(f"sessions: {len(dates)}")
    print(f"checks: {checks}")
    print(f"payload: {kb:.1f} KB (target <{PAYLOAD_WARN_KB:.0f}, cap {PAYLOAD_FAIL_KB:.0f})")
    print("bands:")
    for b in bands:
        print(f"  band {b['start']}-{b['end']} {b['kind']:12s} {b['label']}")
    print(f"wrote: {PAYLOAD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
