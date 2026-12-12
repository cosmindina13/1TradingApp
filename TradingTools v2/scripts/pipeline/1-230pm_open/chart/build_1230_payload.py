"""1-230pm chart payload emitter — adds the `bands` and `events` layers.

WHY THIS FILE EXISTS
--------------------
`charttools` renders all six sections from per-section JSON payloads and reports an
ABSENT key as MISSING. `build_1230_chart.py` (this section's original emitter) writes
every key except `bands` and `events`, so the 1-230pm pane drew no windows and no
markers. This module is the payload emitter of record for the section: it delegates the
EXISTING keys to `build_1230_chart.build_payload` unchanged (same trailing 30-bar 1.3x
spike mask -- verified identical spike set), then adds only the two missing layers.

BANDS  <- 1-230pm_open/event_data/normalized/<module>/<date>.json
          `windows.utc` + `windows.label` (4 module windows, identical in all 17
          session files) and `excluded_minutes`/`excluded_note` (865-869 = 14:25-14:29
          settlement ramp, never a rate denominator).

EVENTS <- 1-230pm_open/findings/<date>_event_data.json
          `phase.result.spike.utc` (the 13:00 event, direction + is_real_spike) and
          `consumption.wipe.wipe_time` (the consumption wipe).
          plus `event_data/normalized/<module>/<date>.json`
          `features.round_hour_spike_minutes` (measured round-hour spike minutes).

Nothing is invented: every band is a `windows.utc`/`excluded_minutes` pair and every
event minute comes from a timestamp field in those files. Minutes outside this pane's
[13:00, 14:30] frame are dropped rather than drawn.

RUN
    E:/1TradingApp/.venv/Scripts/python.exe 1-230pm_open/chart/build_1230_payload.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # .../1-230pm_open/chart
SECTION = HERE.parent                                  # .../1-230pm_open
PAYLOAD = HERE / "1230_chart_payload.json"
FINDINGS = SECTION / "findings"
NORMALIZED = SECTION / "event_data" / "normalized"

X0_MIN, X1_MIN = 780, 870                              # 13:00 - 14:30 UTC frame

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))   # .../scripts, so _shared/ resolves
import build_1230_chart as base                        # noqa: E402  the original emitter
from _shared.payload_core import dumps_payload  # noqa: E402


def _hm(value) -> int | None:
    """'HH:MM' (or an int minute-of-day) -> minute-of-day. None when unparseable."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and ":" in value:
        try:
            hh, mm = value.split(":")[:2]
            return int(hh) * 60 + int(mm)
        except ValueError:
            return None
    return None


def _iso_min(value) -> int | None:
    """'2026-07-30T13:01:00Z' -> 781. None when unparseable."""
    if not isinstance(value, str) or "T" not in value:
        return None
    return _hm(value.split("T", 1)[1][:5])


def _mmss(minute: int) -> str:
    return "%02d:%02d" % (minute // 60, minute % 60)


def bands() -> list[dict]:
    """Published module windows, read from this section's normalized evidence."""
    seen: dict[tuple, int] = {}
    excluded: dict[tuple, int] = {}
    for path in sorted(NORMALIZED.glob("*/*.json")):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        win = rec.get("windows") or {}
        utc = win.get("utc") or []
        if len(utc) == 2:
            key = (str(rec.get("module") or path.parent.name), str(win.get("label") or ""),
                   utc[0], utc[1])
            seen[key] = seen.get(key, 0) + 1
        ex = rec.get("excluded_minutes") or []
        if len(ex) == 2:
            key = (int(ex[0]), int(ex[1]), str(rec.get("excluded_note") or ""))
            excluded[key] = excluded.get(key, 0) + 1

    out: list[dict] = []
    for (module, label, start, end), n in sorted(seen.items(), key=lambda kv: kv[0][2]):
        out.append({
            "start": start,
            "end": end,
            "label": module,
            "kind": "module",
            "note": "%s (%d/%d session files, event_data/normalized/%s/)"
                    % (label, n, len(list(FINDINGS.glob("*_event_data.json"))), module),
        })
    for (lo, hi, note), n in sorted(excluded.items()):
        out.append({
            "start": _mmss(lo),
            "end": _mmss(hi),
            "label": "settlement ramp",
            "kind": "excluded",
            "note": "%s (%d/%d session files)" % (note, n, len(list(FINDINGS.glob("*_event_data.json")))),
        })
    out.sort(key=lambda b: _hm(b["start"]) or 0)
    return out


def events() -> list[dict]:
    """Measured event minutes, strictly inside [X0_MIN, X1_MIN]."""
    out: list[dict] = []
    for path in sorted(FINDINGS.glob("*_event_data.json")):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        date = str(rec.get("session_date") or path.name[:10])

        spike = ((rec.get("phase") or {}).get("result") or {}).get("spike") or {}
        minute = _iso_min(spike.get("utc"))
        if minute is not None:
            direction = str(spike.get("direction") or "?").upper()
            out.append({
                "date": date, "minute": minute, "family": "1300_phase",
                "kind": "%s_SPIKE" % direction,
                "in_frame": True,
                "is_real_spike": bool(spike.get("is_real_spike")),
            })

        wipe = ((rec.get("consumption") or {}).get("wipe") or {})
        minute = _iso_min(wipe.get("wipe_time"))
        if minute is not None:
            out.append({
                "date": date, "minute": minute, "family": "consumption",
                "kind": "WIPE",
                "in_frame": True,
                "consumed_in_frame": bool(wipe.get("consumed_in_frame")),
            })

    for path in sorted(NORMALIZED.glob("*/*.json")):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        feat = rec.get("features") or {}
        for minute in feat.get("round_hour_spike_minutes") or []:
            if not isinstance(minute, int):
                continue
            out.append({
                "date": str(rec.get("session_date") or path.stem),
                "minute": minute,
                "family": "round_hour_spike",
                "kind": str(rec.get("module") or path.parent.name),
                "in_frame": True,
            })

    out = [e for e in out if X0_MIN <= int(e["minute"]) <= X1_MIN]
    out.sort(key=lambda e: (e["date"], e["minute"], e["family"]))
    return out


def add_layers(payload: dict) -> dict:
    """Add ONLY the two missing keys -- every existing key/value is left untouched."""
    payload["bands"] = bands()
    payload["events"] = events()
    return payload


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    rc = base.main(argv)                      # writes every pre-existing key, unchanged
    if rc not in (0, None):
        return int(rc)
    payload = json.loads(PAYLOAD.read_text(encoding="utf-8"))
    payload = add_layers(payload)
    PAYLOAD.write_text(
        dumps_payload(payload), encoding="utf-8"
    )
    print("bands: %d  events: %d  (%.1f KB)"
          % (len(payload["bands"]), len(payload["events"]),
             PAYLOAD.stat().st_size / 1024.0))
    print("wrote: %s" % PAYLOAD)
    return 0


if __name__ == "__main__":
    sys.exit(main())
