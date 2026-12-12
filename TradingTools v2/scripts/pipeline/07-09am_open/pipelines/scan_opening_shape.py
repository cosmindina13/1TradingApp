"""scan_opening_shape.py -- opening shape + resistance/flow for all 8 anchors.

Writes findings/opening_shape_all.json. The measurement is shared/opening_shape.py
(clock-free); this file only supplies the anchor list and the bars.

    python pipelines/scan_opening_shape.py
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE.parent))

import duckdb  # noqa: E402
from shared.anchors import ANCHORS  # noqa: E402
from shared.opening_shape import aggregate, measure_opening_shape  # noqa: E402
from shared.population import usable_sessions  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
OUT = HERE.parent / "findings" / "opening_shape_all.json"
WINDOW_MIN = 10  # the shape window is 10 minutes: 5 FH + 5 SH


def fetch(conn, day: str, anchor: int) -> list[tuple]:
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument='NQ' AND bucket >= ? AND bucket < ? ORDER BY bucket",
        [f"{day} {anchor // 60:02d}:{anchor % 60:02d}:00",
         f"{day} {(anchor + WINDOW_MIN) // 60:02d}:{(anchor + WINDOW_MIN) % 60:02d}:00"],
    ).fetchall()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default=str(OUT))
    a = ap.parse_args()

    con = duckdb.connect(DB, read_only=True)
    try:
        days, prov = usable_sessions(con, table="bars_1min")
        doc: dict = {"population": {"n_sessions": len(days), "dates": days,
                                    "source": "shared.population.usable_sessions"},
                     "window_minutes": WINDOW_MIN, "anchors": {}}
        for label in ANCHORS:
            cfg = ANCHORS[label]
            rows = [measure_opening_shape(fetch(con, d, cfg.anchor_minute),
                                          cfg.anchor_minute)
                    for d in days]
            doc["anchors"][label] = aggregate(rows)
            doc["anchors"][label]["per_session"] = [r for r in rows if r]
    finally:
        con.close()

    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"opening_shape -> {a.output} ({len(doc['anchors'])} anchors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
