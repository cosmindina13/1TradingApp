"""volume_context.py — the 09–10am context stage: retained context only.

This module no longer computes 1-minute spike episodes. Spike measurement lives
in ONE place: `pipelines/spike_measurements.py` -> `reports/09-10am_spike_measurements.md`.
Chapter 5 of the main report is a POINTER to that report, so a second copy of the
episode arithmetic here would be a duplicate number with no reader.

What this stage still produces (retained context, descriptive only):

  1. **Prior-day direction/pattern associations** and their Spearman correlations.

RETIRED (spec 20261107-1838-0910-volume-restructure, 2026-11-07): the 30-minute
regime ratio rows (read off `market_features_30m` / `market_regime_baselines_30m`)
and the cross-day recurrence block with its second output file
`event_data/normalized/spike_recurrence/0910.json`.

RETIRED (spec 20261107-1921-0910am-merge, phase 3, 2026-11-07): the
`one_minute_spikes` key and its `one_minute_spikes()` computation. Nothing in the
report tree reads it; the 5b chapter is a pointer to the spike-measurements report.

The 1.3x review boundary now lives only in the spike-measurements pipeline,
never in `shared/`.

Outputs (one file):
    findings/context_diagnostics.json

    python volume_context.py [--output PATH]
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/ -- core/
from core import store  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = Path(str(_paths.REPLAY_DB))
DB = DB_PATH  # run_section.check_consistency() imports this name
SECTION = Path(__file__).resolve().parent.parent
SECTION_ID = "09-10am_open"
REPOSITORY = SECTION / "findings"


# ---------------------------------------------------------------------------
# context diagnostics (prior-day associations)
# ---------------------------------------------------------------------------
def direction(value: float) -> str:
    return "UP" if value > 0 else "DOWN" if value < 0 else "FLAT"


def day_move(conn: duckdb.DuckDBPyConnection, day: date) -> dict[str, Any]:
    row = conn.execute(
        "SELECT MIN(open) FILTER (WHERE CAST(bucket AS TIME) >= TIME '09:00:00' AND CAST(bucket AS TIME) < TIME '10:00:00'), "
        "MAX(close) FILTER (WHERE CAST(bucket AS TIME) >= TIME '09:00:00' AND CAST(bucket AS TIME) < TIME '10:00:00') "
        "FROM bars_1min WHERE instrument='NQ' AND CAST(bucket AS DATE)=?",
        [day],
    ).fetchone()
    # Close-minus-open requires ordered first/last values; query directly.
    values = conn.execute(
        "SELECT open, close FROM bars_1min WHERE instrument='NQ' AND CAST(bucket AS DATE)=? "
        "AND CAST(bucket AS TIME) >= TIME '09:00:00' AND CAST(bucket AS TIME) < TIME '10:00:00' ORDER BY bucket",
        [day],
    ).fetchall()
    if not values:
        return {"session_date": day.isoformat(), "status": "MISSING", "net_points": None, "direction": "MISSING"}
    net = float(values[-1][1] - values[0][0])
    return {"session_date": day.isoformat(), "status": "COMPLETE", "net_points": round(net, 2), "direction": direction(net)}


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    def ranks(values: list[float]) -> list[float]:
        order = sorted(range(len(values)), key=lambda i: values[i])
        result = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i + 1
            while j < len(order) and values[order[j]] == values[order[i]]:
                j += 1
            rank = (i + 1 + j) / 2
            for k in range(i, j): result[order[k]] = rank
            i = j
        return result
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    numerator = sum((x - mx) * (y - my) for x, y in zip(rx, ry))
    denominator = math.sqrt(sum((x - mx) ** 2 for x in rx) * sum((y - my) ** 2 for y in ry))
    return round(numerator / denominator, 4) if denominator else None


def structure_records(repository: Path) -> dict[str, dict[str, Any]]:
    result = {}
    for path in (repository / "normalized" / "0915_1000").glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("coverage", {}).get("status") == "COMPLETE":
            result[record["session_date"]] = record
    return result


def run(repository: Path = REPOSITORY, db_path: Path = DB_PATH) -> dict[str, Any]:
    """The context-diagnostics record (was analyze_context_diagnostics.run)."""
    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        days = [row[0] for row in conn.execute("SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min WHERE instrument='NQ' ORDER BY 1").fetchall()]
        moves = {day: day_move(conn, day) for day in days}
    finally:
        conn.close()
    structures = structure_records(repository)
    associations = []
    for index, day in enumerate(days):
        record = structures.get(day.isoformat())
        if not record or index == 0:
            continue
        previous = moves[days[index - 1]]
        current = moves[day]
        if previous["status"] != "COMPLETE" or current["status"] != "COMPLETE":
            continue
        associations.append({"session_date": day.isoformat(), "previous_available_date": previous["session_date"], "previous_direction": previous["direction"], "current_direction": current["direction"], "pattern": record.get("labels", {}).get("pattern")})
    table = Counter((a["previous_direction"], a["current_direction"], a["pattern"]) for a in associations)
    numeric = [(a["previous_direction"], a["current_direction"], a["pattern"], float(a["previous_direction"] == "UP") - float(a["previous_direction"] == "DOWN"), float(a["current_direction"] == "UP") - float(a["current_direction"] == "DOWN")) for a in associations]
    return {"schema": "miniend.09_10_context/1", "prior_day_associations": associations, "association_table": [{"previous_direction": k[0], "current_direction": k[1], "pattern": k[2], "count": v} for k, v in sorted(table.items())], "association_spearman": {"previous_vs_current": spearman([x[3] for x in numeric], [x[4] for x in numeric]) if numeric else None, "previous_up_vs_pattern_A": spearman([x[3] for x in numeric], [float(x[2] == "A_TREND_CONTINUATION") for x in numeric]) if numeric else None}, "limitations": ["17 complete pattern sessions is a small descriptive sample.", "Previous direction uses the immediately previous available replay session.", "Association and correlation are not predictive probability.", "1.3x is a visible candidate boundary for review, not a tuned filter."]}


def write_context(result: dict[str, Any], output: Path | None = None) -> Path:
    out = output or (REPOSITORY / "context_diagnostics.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, default=str) + "\n", encoding="utf-8")
    return out


# ---------------------------------------------------------------------------
# entrypoint
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=REPOSITORY / "context_diagnostics.json")
    args = parser.parse_args()
    out = write_context(run(), args.output)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
