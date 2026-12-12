"""Compose a human-readable .md report from census JSONs.

    "E:/1TradingApp/.venv/Scripts/python.exe" render_ladder_report.py
    "E:/1TradingApp/.venv/Scripts/python.exe" render_ladder_report.py --dates 2026-08-18 2026-08-14 --out event_1100_ladder.md

Reads every census JSON found with glob("event_1100_ladder_*.json") unless
--dates restricts it, and writes reports/event_1100_ladder.md. The report carries
the cross-day summary plus ONE worked example session (EXAMPLE_DATE) - full
per-session detail for every date stays in findings/event_1100_ladder_<date>.json
and is rendered on request, so the report does not grow with the session count.
It reads only the JSON records - it never touches the market, so the report can
be regenerated from storage at any time without re-querying the database.

WINDOW: half-open minute-of-day UTC, supplied by the caller via run_section.py
(10:40–12:30 scan; 11:00–12:00 measured frame). This module holds no clock.
POPULATION: every session that has a census JSON (the 17 usable sessions of 20
candidate dates via shared/population.usable_sessions; the three overnight-
rollover days 2026-07-31, 2026-08-05, 2026-08-11 are excluded, never "missing").
AUTHORITY: python run_section.py --only ladder_ab (also runnable standalone).
"""

from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

SECTION = Path(__file__).resolve().parent.parent
REPORTS = SECTION / "findings"
OUT = SECTION / "reports" / "event_1100_ladder.md"

ATOM_ORDER = ("LEG_UP", "LEG_DOWN", "FLAT", "CONFLICT")

# The single session rendered in full in the report. Every other session's detail
# lives in findings/event_1100_ladder_<date>.json and is rendered on request.
EXAMPLE_DATE = "2026-08-18"


def load(date_str: str) -> dict | None:
    path = REPORTS / f"event_1100_ladder_{date_str}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


def counts(items, key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for it in items:
        out[it[key]] = out.get(it[key], 0) + 1
    return out


def table(rows: list[list[str]], header: list[str]) -> list[str]:
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return out


def render_session(lines: list[str], d: str, r: dict) -> None:
    """Render ONE session in full: metadata, atoms, named structures, timeline.

    Appends to `lines` in place. Every number comes straight from the census
    record - this function formats, it never measures.
    """
    a = lines.append
    cov, segs, pats = r["coverage"], r["segments"], r["patterns"]
    scale = r["day_scale"]
    c = counts(segs, "label")
    tot = len(segs)

    a(f"## Example session — {d}")
    a("")
    a(f"- day median bar range: **{scale['median_range_pts']}pt** "
      f"(p90 {scale['p90_range_pts']}pt, {scale['bars']} bars)")
    a(f"- partition exact: **{cov['partition_exact']}** · "
      f"unreachable labels: {cov['labels_unreachable'] or 'none'}")
    a("")

    a("### Atom distribution")
    a("")
    lines += table(
        [[k, f"{c.get(k,0)}/{tot}", f"{100*c.get(k,0)/max(tot,1):.0f}%"]
         for k in ATOM_ORDER if c.get(k)],
        ["atom", "count", "share"])
    a("")

    a("### Named structures")
    a("")
    named = [p for p in pats if p["named"]]
    if not named:
        a("**None.** A zero is a result — do not lower thresholds to force a fire.")
        a("")
    else:
        nc = counts(named, "pattern")
        lines += table(
            [[k, f"{v}/{len(named)}", f"{100*v/len(named):.0f}%"]
             for k, v in sorted(nc.items(), key=lambda kv: -kv[1])],
            ["structure", "count", "share"])
        a("")
        a("### Every named structure, in time order")
        a("")
        lines += table(
            [[p["pattern"], str(p["start"])[11:16], str(p["end"])[11:16],
              str(p["bars"]), str(p.get("pause_bars", "-"))]
             for p in named],
            ["structure", "start", "end", "bars", "pause"])
        a("")

    a("### Full atom timeline")
    a("")
    lines += table(
        [[str(s["start_time"])[11:16], str(s["end_time"])[11:16],
          s["label"], str(s["bars"]), f"{s['extent_pts']:.2f}",
          s["zone"], "Y" if s["in_frame"] else ".",
          "Y" if s.get("confirmed") else "n"]
         for s in segs],
        ["start", "end", "atom", "bars", "extent", "zone", "frame", "confirmed"])
    a("")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dates", nargs="*", default=[],
                    help="explicit YYYY-MM-DD sessions (default: every census JSON found)")
    ap.add_argument("--out", default=str(OUT),
                    help=f"output Markdown path (default: {OUT})")
    ns = ap.parse_args()
    if ns.dates:
        dates = list(ns.dates)
    else:
        dates = sorted(
            Path(p).name[len("event_1100_ladder_"):-len(".json")]
            for p in glob.glob(str(REPORTS / "event_1100_ladder_*.json")))
    loaded = [(d, load(d)) for d in dates]
    loaded = [(d, r) for d, r in loaded if r]
    if not loaded:
        print("no census records found - run run_pilot.py first")
        return 1

    lines: list[str] = []
    a = lines.append
    a("# Tool 2 — `event_1100_ladder` — Stage 1 qualitative census")
    a("")
    a("**Read this before trusting any number below.**")
    a("")
    a("| | |")
    a("|---|---|")
    a("| Status | **PROVISIONAL.** Thresholds are first estimates, never calibrated |")
    a("| Days | Named example days. Per `PLAN.md` §4 these can **falsify** only — they cannot calibrate |")
    a("| n | Small. Descriptive only; **no recurrence claim at n<30** |")
    a(f"| Source | `replaydata.duckdb`, `bars_1min`, NQ |")
    a("| Scan window | 10:40–12:30 UTC, half-open. Frame 11:00–12:00 tagged separately |")
    a("")
    a("## What this tool measures")
    a("")
    a("Every 1-minute bar gets one of four **atoms**, then consecutive equal atoms")
    a("are merged into **segments**, then segments are composed into named shapes.")
    a("")
    a("| Atom | Meaning |")
    a("|---|---|")
    a("| `LEG_UP` / `LEG_DOWN` | travelled and kept it — directional |")
    a("| `CONFLICT` | travelled a lot, gave most of it back — a fight with no winner |")
    a("| `FLAT` | barely travelled **relative to this day** |")
    a("")
    a("Two independent axes, never one combined number:")
    a("")
    a("```")
    a("CONVICTION = |close-open| / (high-low)    how much travel was kept?")
    a("TRAVEL     = (high-low)    / day_median   how big was it for THIS day?")
    a("```")
    a("")
    a("A leg is **confirmed** only once held ≥ `min_run_bars`. Confirmation gates")
    a("*naming* only — every bar stays in the census, so nothing is discarded.")
    a("")

    # --- cross-day summary ---
    a("## Cross-day summary")
    a("")
    rows = []
    for d, r in loaded:
        cov, segs = r["coverage"], r["segments"]
        c = counts(segs, "label")
        tot = len(segs)
        conf = sum(1 for s in segs if s.get("confirmed"))
        named = sum(1 for p in r["patterns"] if p["named"])
        rows.append([
            d, str(r["n_bars"]), f"{r['day_scale']['median_range_pts']:.2f}",
            str(tot), f"{r['n_bars']/max(tot,1):.2f}",
            f"{c.get('LEG_UP',0)}/{c.get('LEG_DOWN',0)}",
            f"{c.get('FLAT',0)}", f"{c.get('CONFLICT',0)}",
            f"{conf}/{tot}", f"{named}/{len(r['patterns'])}",
        ])
    lines += table(rows, ["date", "bars", "day med range", "segments",
                          "bars/seg", "UP/DN", "FLAT", "CONFLICT",
                          "confirmed", "named"])
    a("")
    a("`bars/seg` is the health metric. **1.0–1.5 means the census is too fine** —")
    a("re-labelling nearly every candle. 2.0+ means segments are real objects.")
    a("")

    a("Full per-session detail for all 17 usable sessions lives in "
      "`findings/event_1100_ladder_<YYYY-MM-DD>.json` — ask for a date and it can be "
      "rendered. The JSON is the storage; this report is the reading layer, so it "
      "stays the same length as the session count grows.")
    a("")

    # --- one worked example; every other session stays in findings/*.json ---
    by_date = dict(loaded)
    example = by_date.get(EXAMPLE_DATE)
    if example is None:
        msg = (f"example session {EXAMPLE_DATE} not in {REPORTS} - "
               f"no example section rendered "
               f"(run run_section.py --only ladder_ab to rebuild the census)")
        print(msg, file=sys.stderr)
        a(msg)
        a("")
    else:
        render_session(lines, EXAMPLE_DATE, example)

    a("## Known limits — do not promote past these")
    a("")
    a("1. **1-minute atoms may be too fine.** A bar-by-bar census is a very small")
    a("   ruler. Check `bars/seg` above before believing any structure count.")
    a("2. **`CONFLICT` is a large share of the market** and may just be what a 1-min")
    a("   NQ bar looks like. It needs its own calibration before it means anything.")
    a("3. **No numerical calibration has been done.** Every threshold is a guess.")
    a("4. **LADDER here is a same-direction *run*.** It is NOT your visual ladder —")
    a("   a staircase of advances separated by pullbacks is not representable yet.")
    a("5. **Both legs of a V/BOX must be confirmed**, so quiet two-legged shapes")
    a("   read UNNAMED. That is intended, not a gap.")
    a("")
    a("## What to verify against the chart")
    a("")
    a("- Do the named structures land where you see them?")
    a("- Where they are wrong, is the detector wrong, or the definition?")
    a("- Is the FLAT/CONFLICT split matching your sense of 'going nowhere'?")
    a("")

    written = Path(ns.out)
    written.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {written.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
