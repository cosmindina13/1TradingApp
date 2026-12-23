"""scan_volume_episodes.py -- flatten + persist 3b's VOLUME episodes.

WHY THIS EXISTS
---------------
`report_start_of_hour`-style reports should carry AGGREGATES, not data points.
Section 3b used to print 163 volume rows (one per session per burst) inline.
The raw rows already exist in `findings/07-09am_scan.json` under
`trailing_episodes` -- this script does NOT rescan the bars. It:

  1. reads those episodes,
  2. clusters their START minutes on the clock (5-min tolerance, >=2 days)
     into UTC ranges -- the same rule section 1 and 3b-i use,
  3. writes one `section_findings` row per session (episodes nested),
  4. writes `findings/volume_episodes.json` for the renderer.

READ-ONLY ON THE SOURCE. It never touches replaydata.duckdb and never
rescans bars; the scan that produced these episodes is `scan_07_09am.py`.

    python scan_volume_episodes.py            # flatten + persist
    python scan_volume_episodes.py --dry-run  # flatten only
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent))

from core import store  # noqa: E402

SCAN = HERE.parent / "findings" / "07-09am_scan.json"
OUT = HERE.parent / "findings" / "volume_episodes.json"

SECTION_ID = "07-09am_open"
TOOL = "volume_episodes"
SOURCE_TOOL = "pipelines/scan_volume_episodes.py"
TOOL_VERSION = "volume_episodes/1"

#: Cluster tolerance and minimum days -- mirror section 1 and 3b-i so all
#: three tables line up when a reader compares them.
TOL = 5
MIN_DAYS = 2


def _hm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def build() -> dict:
    doc = json.loads(SCAN.read_text(encoding="utf-8"))
    te = doc.get("trailing_episodes") or {}
    episodes = te.get("episodes") or []
    n_sessions = (doc.get("population") or {}).get("sessions") or 17

    slots: dict[int, list[dict]] = defaultdict(list)
    for ep in episodes:
        h, mi = (int(x) for x in ep["start_utc"][11:16].split(":"))
        slots[h * 60 + mi].append(ep)

    keys = sorted(slots)
    clusters: list[dict] = []
    if keys:
        groups, cur = [], [keys[0]]
        for k in keys[1:]:
            if k - cur[0] <= TOL:
                cur.append(k)
            else:
                groups.append(cur)
                cur = [k]
        groups.append(cur)
        for g in groups:
            ev = [e for k in g for e in slots[k]]
            dates = sorted({e["session_date"] for e in ev})
            if len(dates) < MIN_DAYS:
                continue
            durs = [e["duration_minutes"] for e in ev]
            peaks = [e["peak_volume"] for e in ev]
            means = [e["mean_episode_volume"] for e in ev]
            bases = [e["baseline_average_volume"] for e in ev]
            clusters.append({
                "start": _hm(g[0]),
                "end": _hm(g[-1] + 1),
                "width_min": g[-1] - g[0] + 1,
                "n_days": len(dates),
                "n_episodes": len(ev),
                "per_day": round(len(ev) / len(dates), 1),
                "duration_median_min": round(st.median(durs), 1),
                "duration_max_min": max(durs),
                "peak_vol_mean": round(st.mean(peaks), 1),
                "peak_vol_max": round(max(peaks), 1),
                "mean_vol_mean": round(st.mean(means), 1),
                "baseline_vol_mean": round(st.mean(bases), 1),
                "peak_over_baseline": round(
                    st.mean(peaks) / st.mean(bases), 2) if st.mean(bases) else None,
                "dates": dates,
            })
    clusters.sort(key=lambda r: (-r["n_days"], r["start"]))

    return {
        "config": te.get("config") or {},
        "source": "findings/07-09am_scan.json :: trailing_episodes",
        "note": ("REACTIVE (trailing 30-bar baseline) -- 'big right now'. Not the "
                 "cross-day hour-slot view of section 1. Never report a "
                 "trailing-baseline round-hour spike as a market event."),
        "population": {"n_sessions": n_sessions},
        "totals": {
            "episodes": len(episodes),
            "sessions": len({e["session_date"] for e in episodes}),
            "clusters": len(clusters),
        },
        "clusters": clusters,
    }


def write(episodes: list[dict]) -> int:
    """One section_findings row per session, episodes nested."""
    cfg_hash = store.row_hash("section_findings", {
        "section_id": SECTION_ID, "tool": TOOL,
        "session_date": "1970-01-01",
        "payload": {"tool_version": TOOL_VERSION},
        "source_tool": SOURCE_TOOL, "tool_version": TOOL_VERSION,
    })
    now = store.now_utc()
    by_date: dict[str, list[dict]] = {}
    for ep in episodes:
        by_date.setdefault(ep["session_date"], []).append(ep)
    for day, eps in sorted(by_date.items()):
        store.write_finding(
            SECTION_ID, TOOL, day,
            {"n_episodes": len(eps), "episodes": eps},
            cfg_hash, SOURCE_TOOL, TOOL_VERSION, now,
        )
    return len(by_date)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="flatten; write nothing")
    a = ap.parse_args(argv)

    doc = build()
    print(f"[vol] {doc['totals']['episodes']} episodes across "
          f"{doc['totals']['sessions']} sessions -> {doc['totals']['clusters']} "
          f"UTC ranges")
    if a.dry_run:
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=2, default=str), encoding="utf-8")

    scan = json.loads(SCAN.read_text(encoding="utf-8"))
    n = write((scan.get("trailing_episodes") or {}).get("episodes") or [])
    print(f"[vol] wrote {n} row(s) to section_findings")
    print(f"[vol] wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())