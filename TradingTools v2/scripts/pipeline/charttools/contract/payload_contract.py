"""Contract assertions for the section chart payload.

WHY THIS EXISTS: a Plotly canvas asserts nothing. If `build_1230_chart.py`
drops `volume` from one session, or writes a close that is not on the NQ tick
grid, the HTML still renders -- a slightly wrong line, no error, no trace.
The figure cannot be the test; the *payload* is the testable artifact. It is
plain JSON, it is what the figure consumes, and every claim the figure makes
about the data (this many bars, these spike minutes, all prices on-grid) is
already stated in it. So we assert the payload and let the canvas fall out.

The size gate lives here too: the 250 KB target is a budget on this artifact,
so the artifact is what gets measured (same formula the builder uses).

Stdlib only, and `validate()` never raises -- it returns problems. A validator
that throws on malformed input hides the other nine problems behind the first.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCHEMA = "miniend.chart_payload/1"
PAYLOAD_WARN_KB = 250.0
PAYLOAD_FAIL_KB = 400.0

#: NQ full tick. Every drawn close must be a multiple of this.
TICK = 0.25
GRID_EPS = 1e-6

TOP_KEYS = (
    "schema", "section", "instrument", "window", "spike_rule",
    "sessions", "focus", "minutes", "dropped", "series",
)

#: Optional top-level keys. Their PRESENCE is a measurement; their ABSENCE is not a
#: zero — the figure must report MISSING rather than draw nothing and call it empty.
#: `bands`  -> measured clock windows {start,end,kind,label[,note]} in "HH:MM"
#: `events` -> measured markers {date,minute,family,kind,in_frame}
OPTIONAL_TOP_KEYS = (
    "bands", "events",
    # 11-12am publishes its five detector families explicitly: what was measured,
    # how many rows each produced, and which sources were missing (never a silent 0).
    "families", "family_counts", "family_summary", "sources_missing",
    # cross-day hour-slot spike-ratio layers {spike_x, baseline, minutes, max, median, min}
    "ratio",
)
SERIES_KEYS = ("date", "bars", "close", "volume", "spike_minutes")
#: Optional per-series keys. `spike_single` = minutes where exactly ONE session
#: spiked (the AVG pane's dim-dot layer); absence is a measured zero, not an error.
SERIES_OPTIONAL_KEYS = ("spike_single",)


def payload_kb(payload: Any) -> float:
    """Size on disk exactly as the builder writes it (compact, UTF-8)."""
    blob = json.dumps(payload, separators=(",", ":"), allow_nan=False)
    return len(blob.encode("utf-8")) / 1024.0


def _on_grid(value: float) -> bool:
    """True when `value` sits on the 0.25 tick grid, tolerant of float noise."""
    ticks = value / TICK
    return abs(ticks - round(ticks)) <= GRID_EPS


def validate(payload: Any) -> list[str]:
    """Return human-readable problems. Empty list == the payload is valid."""
    problems: list[str] = []

    if not isinstance(payload, dict):
        return [f"payload is {type(payload).__name__}, expected dict"]

    # 1. required top-level keys
    missing = [k for k in TOP_KEYS if k not in payload]
    if missing:
        problems.append(f"missing top-level keys: {missing}")
    extra = sorted(set(payload) - set(TOP_KEYS) - set(OPTIONAL_TOP_KEYS))
    if extra:
        problems.append(f"unexpected top-level keys: {extra}")

    # 2. schema
    if payload.get("schema") != SCHEMA:
        problems.append(f"schema is {payload.get('schema')!r}, expected {SCHEMA!r}")

    minutes = payload.get("minutes")
    if not isinstance(minutes, list):
        problems.append("minutes is not a list")
        minutes = []
    elif not all(isinstance(m, int) and not isinstance(m, bool) for m in minutes):
        problems.append("minutes contains non-int entries")
    elif minutes != sorted(set(minutes)):
        problems.append("minutes is not strictly increasing")

    minute_set = set(minutes)

    # 2b. optional measurement layers. Present == measured; absent == MISSING, which is
    # a legitimate state the figure renders as text. An empty list here would be a
    # fabricated "we looked and found none", so it is allowed but never defaulted to.
    def _as_minute(value: Any):
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        parts = str(value if value is not None else "").split(":")
        if len(parts) < 2:
            return None
        try:
            return int(parts[0]) * 60 + int(parts[1])
        except ValueError:
            return None

    bands = payload.get("bands")
    if bands is not None:
        if not isinstance(bands, list):
            problems.append("bands is not a list")
            bands = []
        for i, band in enumerate(bands):
            if not isinstance(band, dict):
                problems.append(f"bands[{i}] is not a dict")
                continue
            for k in ("start", "end", "kind", "label"):
                if k not in band:
                    problems.append(f"bands[{i}] missing {k!r}")
            for k in ("start", "end"):
                if k in band and _as_minute(band[k]) is None:
                    problems.append("bands[%d].%s is not HH:MM: %r"
                                    % (i, k, band.get(k)))
            # `width` is the renderer's 3-class thickness channel: 1 tool /
            # 2 short-medium / 3 long. OPTIONAL -- older payloads predate it and
            # stay valid; when present it must be an int in {1,2,3}.
            if "width" in band:
                w = band.get("width")
                if not isinstance(w, int) or isinstance(w, bool) or w not in (1, 2, 3):
                    problems.append(
                        f"bands[{i}].width must be 1..3, got {band.get('width')!r}")

    events = payload.get("events")
    if events is not None:
        if not isinstance(events, list):
            problems.append("events is not a list")
            events = []
        for i, ev in enumerate(events):
            if not isinstance(ev, dict):
                problems.append(f"events[{i}] is not a dict")
                continue
            for k in ("date", "minute", "family"):
                if k not in ev:
                    problems.append(f"events[{i}] missing {k!r}")
            minute = ev.get("minute")
            if not isinstance(minute, int) or isinstance(minute, bool):
                problems.append(f"events[{i}].minute is not an int: {minute!r}")
            elif minute_set and minute not in minute_set:
                problems.append(f"events[{i}].minute {minute} is outside the axis")

    # 3. minute axis width == expected_bars + 1 (both window ends are present)
    window = payload.get("window")
    expected_bars = window.get("expected_bars") if isinstance(window, dict) else None
    if not isinstance(expected_bars, int):
        problems.append("window.expected_bars missing or not an int")
    elif len(minutes) != expected_bars + 1:
        problems.append(
            f"len(minutes)={len(minutes)} != expected_bars+1={expected_bars + 1}"
        )

    # 10. spike_rule shape
    spike_rule = payload.get("spike_rule")
    if not isinstance(spike_rule, dict):
        problems.append("spike_rule is not a dict")
    else:
        for key in ("x", "baseline"):
            if key not in spike_rule:
                problems.append(f"spike_rule missing {key!r}")

    series = payload.get("series")
    if not isinstance(series, list):
        problems.append("series is not a list")
        series = []
    if payload.get("sessions") != len(series):
        problems.append(
            f"sessions={payload.get('sessions')!r} != len(series)={len(series)}"
        )

    seen_dates: set[str] = set()
    for i, s in enumerate(series):
        where = f"series[{i}]"
        if not isinstance(s, dict):
            problems.append(f"{where} is not a dict")
            continue

        # 4. exact series keys
        have = set(s)
        absent = [k for k in SERIES_KEYS if k not in have]
        surplus = sorted(have - set(SERIES_KEYS) - set(SERIES_OPTIONAL_KEYS))
        if absent:
            problems.append(f"{where} missing keys: {absent}")
        if surplus:
            problems.append(f"{where} unexpected keys: {surplus}")

        date = s.get("date")
        if isinstance(date, str):
            where = f"series[{i}] ({date})"
            if date in seen_dates:
                problems.append(f"{where} duplicate session date")
            seen_dates.add(date)

        close = s.get("close")
        volume = s.get("volume")

        # 5. per-minute alignment
        for name, column in (("close", close), ("volume", volume)):
            if not isinstance(column, list):
                problems.append(f"{where} {name} is not a list")
            elif len(column) != len(minutes):
                problems.append(
                    f"{where} len({name})={len(column)} != len(minutes)={len(minutes)}"
                )

        if not isinstance(close, list):
            continue

        # 6. bars == non-null closes (nulls are gaps, not bars)
        filled = sum(1 for v in close if v is not None)
        if s.get("bars") != filled:
            problems.append(f"{where} bars={s.get('bars')!r} != non-null closes={filled}")

        # 8. closes on the tick grid
        off = [v for v in close if v is not None and not _on_grid(float(v))]
        if off:
            problems.append(f"{where} {len(off)} close(s) off the 0.25 grid, e.g. {off[:3]}")

        # 7. spike minutes must be actual minutes in this payload's axis
        spikes = s.get("spike_minutes")
        if not isinstance(spikes, list):
            problems.append(f"{where} spike_minutes is not a list")
        else:
            stray = [m for m in spikes if m not in minute_set]
            if stray:
                problems.append(f"{where} spike_minutes outside the axis: {stray[:5]}")
            if spikes != sorted(spikes):
                problems.append(f"{where} spike_minutes is not sorted")

    # 9. size budget
    try:
        kb = payload_kb(payload)
    except (TypeError, ValueError) as exc:  # NaN / non-serialisable
        problems.append(f"payload is not JSON-serialisable: {exc}")
    else:
        if kb >= PAYLOAD_WARN_KB:
            problems.append(f"payload {kb:.1f} KB >= target {PAYLOAD_WARN_KB:.0f} KB")

    return problems


def validate_file(path: str | Path) -> list[str]:
    """Load JSON from `path`, then run `validate()` on it."""
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read payload {path}: {exc}"]
    return validate(payload)
