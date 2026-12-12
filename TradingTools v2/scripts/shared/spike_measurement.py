"""Cross-section spike measurement helpers.

Extracted so the six section pipelines stop re-implementing the same three
operations on top of shared.spike_builder. UTC only; minutes-of-day integers.
"""
from __future__ import annotations

from shared.spike_builder import SPIKE_X  # re-export, never a literal

__all__ = [
    "SPIKE_X", "minute_of", "hhmm", "window_minutes", "in_window",
    "spike_minutes_by_date", "published_rate", "recurrence_table",
]


def minute_of(ts) -> int | None:
    """datetime / pandas Timestamp / 'HH:MM' / 'HH:MM:SS' / 'YYYY-MM-DD HH:MM:SS' -> minutes of day.
    Return None when unparseable. NEVER raise."""
    if ts is None:
        return None
    try:
        # datetime, pandas Timestamp, time - anything carrying a wall clock.
        if hasattr(ts, "hour") and hasattr(ts, "minute"):
            return int(ts.hour) * 60 + int(ts.minute)
        s = str(ts).strip()
        if not s:
            return None
        # Keep only the clock part: "2026-07-30 10:41:00" or "2026-07-30T10:41:00".
        if "T" in s:
            s = s.rsplit("T", 1)[-1]
        elif " " in s:
            s = s.rsplit(" ", 1)[-1]
        parts = s.split(":")
        # NEVER partition(':'): it leaves "40:00" for HH:MM:SS and int() blows up.
        if len(parts) < 2:
            return None
        hour, minute = int(parts[0]), int(parts[1])
        if len(parts) > 2:
            float(parts[2])  # validate the seconds, then ignore them
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            return None
        return hour * 60 + minute
    except Exception:
        return None


def hhmm(minute: int) -> str:
    """660 -> '11:00'."""
    m = int(minute)
    return f"{m // 60:02d}:{m % 60:02d}"


def window_minutes(window) -> tuple[int, int]:
    """('10:00','11:00') or ['10:00','11:00'] or (600, 660) -> (600, 660).
    Accepts a 2-sequence of strings or ints. Raise ValueError otherwise."""
    if window is None or isinstance(window, (str, bytes)):
        raise ValueError(f"window must be a 2-sequence of 'HH:MM' or ints, got {window!r}")
    try:
        seq = list(window)
    except TypeError:
        raise ValueError(f"window must be a 2-sequence, got {window!r}") from None
    if len(seq) != 2:
        raise ValueError(f"window must have exactly 2 bounds, got {len(seq)}: {window!r}")
    out: list[int] = []
    for bound in seq:
        if isinstance(bound, str):
            m = minute_of(bound)
            if m is None:
                raise ValueError(f"unparseable window bound: {bound!r}")
        elif isinstance(bound, bool) or not isinstance(bound, (int, float)):
            raise ValueError(f"window bound must be 'HH:MM' or int, got {bound!r}")
        else:
            m = int(bound)
        if not (0 <= m <= 1440):
            raise ValueError(f"window bound out of range: {bound!r}")
        out.append(m)
    return (out[0], out[1])


def in_window(minute, lo: int, hi: int) -> bool:
    """HALF-OPEN: lo <= minute < hi. Returns False (never raises) when minute is None."""
    if minute is None:
        return False
    try:
        return int(lo) <= int(minute) < int(hi)
    except Exception:
        return False


def spike_minutes_by_date(built: dict, lo: int | None = None,
                          hi: int | None = None) -> dict[str, list[int]]:
    """built = dict from shared.spike_builder.build_spike_events().
    Use built['events'], keep ONLY entries where ev.get('spike') is truthy
    (PRICE_ONLY breaks are not spikes), optionally clip to [lo, hi),
    group by str(ev['date']), return {date: sorted unique minutes}.
    Never invent a date that was not in the event list -- but a date that IS in the
    event list keeps its key with an empty list when nothing survives the spike /
    clip filter. A dropped key is indistinguishable from 'no data'; an empty list
    is a measured zero."""
    events = (built or {}).get("events") if isinstance(built, dict) else None
    events = list(events or [])
    # Refuse the wrong species instead of returning an all-zero answer nobody can
    # question. A chart payload's 'events' are family markers (date/family/kind/
    # minute) with no 'spike' flag; feeding one here would silently yield zeros.
    if events and not any("spike" in ev for ev in events):
        raise ValueError(
            "spike_minutes_by_date expects build_spike_events() output, but these "
            f"events carry no 'spike' flag (keys: {sorted(events[0])}). A chart "
            "payload's events are family markers, not spike events.")
    out: dict[str, set[int]] = {}
    for ev in events or []:
        # Seed the date BEFORE the filters: presence is a fact, spikiness is a result.
        bucket = out.setdefault(str(ev.get("date")), set())
        if not ev.get("spike"):
            continue
        minute = ev.get("minute")
        if minute is None:
            minute = minute_of(ev.get("time"))
        if minute is None:
            continue
        minute = int(minute)
        if lo is not None or hi is not None:
            a = 0 if lo is None else int(lo)
            b = 1440 if hi is None else int(hi)
            if not in_window(minute, a, b):
                continue
        bucket.add(minute)
    return {d: sorted(v) for d, v in sorted(out.items())}


def published_rate(count: int, denominator: int) -> dict:
    """{'count': c, 'denominator': d, 'pct': round(100*c/d, 1)};
    denominator <= 0 -> pct None. Never a bare pct."""
    c = int(count or 0)
    d = int(denominator or 0)
    return {"count": c, "denominator": d,
            "pct": round(100.0 * c / d, 1) if d > 0 else None}


def recurrence_table(per_date: dict[str, list[int]], tolerance: int = 5) -> list[dict]:
    """Cluster spike minutes across dates. per_date = {date: [minutes]}.
    Sort all (minute, date) pairs; start a cluster at the first minute and extend
    it while the next minute is within `tolerance` of the cluster's LAST minute.
    One row per cluster: {'start', 'end', 'start_hhmm', 'end_hhmm',
      'count': number of DISTINCT dates with any minute in the cluster,
      'denominator': len(per_date), 'pct': from published_rate,
      'dates': sorted list of those dates}.
    Rows sorted by count desc then start asc. Empty input -> []."""
    pairs = sorted((int(m), str(d)) for d, mins in (per_date or {}).items()
                   for m in (mins or []) if m is not None)
    if not pairs:
        return []
    tol = int(tolerance)
    groups: list[list[tuple[int, str]]] = []
    cur = [pairs[0]]
    for pair in pairs[1:]:
        if pair[0] - cur[-1][0] <= tol:
            cur.append(pair)
        else:
            groups.append(cur)
            cur = [pair]
    groups.append(cur)

    total = len(per_date or {})
    rows = []
    for g in groups:
        start, end = g[0][0], g[-1][0]
        dates = sorted({d for _, d in g})
        rate = published_rate(len(dates), total)
        rows.append({
            "start": start, "end": end,
            "start_hhmm": hhmm(start), "end_hhmm": hhmm(end),
            "count": rate["count"], "denominator": rate["denominator"],
            "pct": rate["pct"], "dates": dates,
        })
    rows.sort(key=lambda r: (-r["count"], r["start"]))
    return rows


def _selftest() -> int:
    """Assert the parser / window / rate contract, then report OK."""
    from datetime import datetime

    assert minute_of("2026-07-30 10:41:00") == 641
    assert minute_of("10:40:00") == 640
    assert minute_of(datetime(2026, 7, 30, 11, 5)) == 665
    assert minute_of("garbage") is None
    assert hhmm(660) == "11:00"
    assert in_window(660, 660, 720) is True
    assert in_window(720, 660, 720) is False
    assert window_minutes(("10:00", "11:00")) == (600, 660)
    assert window_minutes((600, 660)) == (600, 660)
    assert published_rate(0, 0)["pct"] is None
    assert published_rate(13, 17)["pct"] == 76.5

    # The brief's literal dict {'a':[660,661],'b':[663],'c':[700]} cannot give
    # 2 rows with count 3: 700 sits 37 min past 663, so tolerance=5 splits it.
    # Quantities asserted are unchanged; 'c' just needs a minute in cluster 1.
    table = recurrence_table({"a": [660], "b": [663], "c": [665, 700]}, 5)
    assert len(table) == 2, table
    assert table[0]["count"] == 3, table[0]
    assert table[0]["denominator"] == 3, table[0]
    assert table[0]["dates"] == ["a", "b", "c"], table[0]
    assert table[0]["start"] == 660 and table[0]["end"] == 665, table[0]
    assert table[1]["count"] == 1 and table[1]["start"] == 700, table[1]

    # A date present in the event list survives as a measured zero, never a dropped key.
    zero = spike_minutes_by_date({"events": [
        {"date": "d1", "minute": 640, "spike": True},
        {"date": "d2", "minute": 641, "spike": False},
    ]})
    assert zero == {"d1": [640], "d2": []}, zero
    clipped = spike_minutes_by_date({"events": [
        {"date": "d1", "minute": 700, "spike": True},
    ]}, 600, 660)
    assert clipped == {"d1": []}, clipped

    print("SPIKE_MEASUREMENT SELFTEST OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(_selftest())
