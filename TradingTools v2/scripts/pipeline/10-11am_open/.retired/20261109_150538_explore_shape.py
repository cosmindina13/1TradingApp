from __future__ import annotations

import json
import math
import statistics
from datetime import datetime, timedelta

import duckdb
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
TICK = 0.25


def q(values, p):
    values = sorted(values)
    if not values:
        return None
    pos = (len(values) - 1) * p
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return values[lo]
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def metrics(rows):
    def sub(start, end):
        return [r for r in rows if start <= r[0].strftime("%H:%M") < end]

    def path(rs):
        if not rs:
            return {}
        closes = [r[4] for r in rs]
        highs = [r[2] for r in rs]
        lows = [r[3] for r in rs]
        net = (closes[-1] - rs[0][1]) / TICK
        excursion_up = (max(highs) - rs[0][1]) / TICK
        excursion_down = (rs[0][1] - min(lows)) / TICK
        path_len = sum((r[2] - r[3]) / TICK for r in rs)
        return {
            "net_t": round(net, 1),
            "up_t": round(excursion_up, 1),
            "down_t": round(excursion_down, 1),
            "path_t": round(path_len, 1),
            "range_t": round((max(highs) - min(lows)) / TICK, 1),
        }

    initial = sub("09:50", "09:55")
    response = sub("09:55", "09:56")
    follow = sub("09:56", "10:07")
    counter = sub("10:06", "10:10")
    bridge = sub("10:10", "10:15")
    late = sub("10:15", "10:20")
    all_rows = sub("09:50", "10:20")
    bars = []
    for r in all_rows:
        body = abs(r[4] - r[1]) / TICK
        rng = max((r[2] - r[3]) / TICK, 0.01)
        bars.append({"range": rng, "body": body, "body_pct": body / rng})
    return {
        "date": rows[0][0].date().isoformat(),
        "initial": path(initial),
        "response": path(response),
        "follow": path(follow),
        "counter": path(counter),
        "bridge": path(bridge),
        "late": path(late),
        "median_bar_range_t": round(statistics.median(b["range"] for b in bars), 2),
        "q75_bar_range_t": round(q([b["range"] for b in bars], 0.75), 2),
    }


validated_dates = {
    datetime.strptime(value, "%Y-%m-%d").date()
    for value in (
        "2026-07-30", "2026-08-03", "2026-08-04", "2026-08-06",
        "2026-08-07", "2026-08-10", "2026-08-12", "2026-08-13",
        "2026-08-14", "2026-08-17", "2026-08-18", "2026-08-19",
        "2026-08-20", "2026-08-21", "2026-09-01", "2026-09-02",
        "2026-09-15",
    )
}

conn = duckdb.connect(DB, read_only=True)
try:
    rows_by_date = {}
    rows = conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument='NQ' AND bucket >= ? AND bucket < ? ORDER BY bucket",
        ["2026-07-30 09:45:00", "2026-09-16 10:25:00"],
    ).fetchall()
finally:
    conn.close()
for row in rows:
    if row[0].date() in validated_dates and datetime.strptime("09:45:00", "%H:%M:%S").time() <= row[0].time() < datetime.strptime("10:25:00", "%H:%M:%S").time():
        rows_by_date.setdefault(row[0].date(), []).append(row)
results = []
for session_date in sorted(validated_dates):
    session_rows = rows_by_date.get(session_date, [])
    if len(session_rows) != 40:
        raise RuntimeError(f"{session_date}: expected 40 context bars, got {len(session_rows)}")
    results.append(metrics(session_rows))

fields = {
    "initial_net_t": [r["initial"]["net_t"] for r in results],
    "initial_path_t": [r["initial"]["path_t"] for r in results],
    "initial_range_t": [r["initial"]["range_t"] for r in results],
    "response_range_t": [r["response"]["range_t"] for r in results],
    "follow_net_t": [r["follow"]["net_t"] for r in results],
    "follow_path_t": [r["follow"]["path_t"] for r in results],
    "counter_net_t": [r["counter"]["net_t"] for r in results],
    "counter_path_t": [r["counter"]["path_t"] for r in results],
    "bridge_net_t": [r["bridge"]["net_t"] for r in results],
    "bridge_path_t": [r["bridge"]["path_t"] for r in results],
    "late_net_t": [r["late"]["net_t"] for r in results],
    "late_path_t": [r["late"]["path_t"] for r in results],
    "median_bar_range_t": [r["median_bar_range_t"] for r in results],
}
summary = {k: {f"p{int(p*100)}": round(q(v, p), 2) for p in (0.1, 0.25, 0.5, 0.75, 0.9)} for k, v in fields.items()}
print(json.dumps({"summary": summary, "sessions": results}, indent=2))
