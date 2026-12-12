"""Standalone SMC structure-break report. INDEPENDENT of the census.

    "E:/1TradingApp/.venv/Scripts/python.exe" run_smc.py 2026-08-18 2026-08-14

Writes event_1100_smc.md. This tool reads NOTHING from the atom census and
shares no threshold with it, on purpose: if the two are merged before either
is trusted, agreement between them proves nothing. They are two independent
measurements of the same window, and they are only worth comparing AFTER
each has been checked against the chart on its own.

Output shape: for every detected break, the bar it happened on, the
direction, and the level that was broken - plus the per-session rate. Every
rate carries its own denominator. A day with no breaks is reported as zero,
never omitted.

- POPULATION: 17 usable sessions of 20 candidate dates via `shared/population.usable_sessions`; the three overnight-rollover days (2026-07-31, 2026-08-05, 2026-08-11) are excluded, never "missing". The old default was ONE literal date (2026-08-18) - that is why the artifact had a single key.
- AUTHORITY: `python run_section.py --only smc` (also runnable standalone).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import duckdb

# .../scripts/11-12am_open/event_1100_smc/run_smc.py
# tool dir = this file's dir; section root is one up; scripts root is two up.
_TOOL = Path(__file__).resolve().parent
SECTION = _TOOL.parent
SCRIPTS = _TOOL.parent.parent
sys.path.insert(0, str(SCRIPTS))
from shared.population import usable_sessions  # noqa: E402
from shared.smc_pyvsmc_package import structure_breaks, swings  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
REPORTS = SECTION / "findings"
OUT = SECTION / "reports" / "event_1100_smc.md"
SCAN_LO, SCAN_HI = 640, 750          # 10:40 - 12:30 UTC
MEASURED_LO, MEASURED_HI = 660, 720  # 11:00 - 12:00
WINDOWS = (1, 2, 3, 5)
KINDS = ("bos_bullish", "bos_bearish", "choch_bullish", "choch_bearish")
LABEL = {"bos_bullish": "BOS bull", "bos_bearish": "BOS bear",
         "choch_bullish": "CHOCH bull", "choch_bearish": "CHOCH bear"}
#: The ONE session rendered in the report. Every other session's numbers stay
#: in findings/event_1100_smc.json - rendering all 17 was noise (user, Phase 2).
EXAMPLE_DATE = "2026-08-18"


def fetch(date_str):
    hh, mm = divmod(SCAN_LO, 60)
    eh, em = divmod(SCAN_HI, 60)
    with duckdb.connect(DB, read_only=True) as con:
        return con.execute(
            "SELECT bucket, open, high, low, close FROM bars_1min "
            "WHERE instrument = 'NQ' AND CAST(bucket AS DATE) = ? "
            "AND bucket >= ? AND bucket < ? ORDER BY bucket",
            [date_str, f"{date_str} {hh:02d}:{mm:02d}:00",
             f"{date_str} {eh:02d}:{em:02d}:00"]).fetchall()


def in_frame(idx, bars):
    t = bars[idx][0]
    m = t.hour * 60 + t.minute
    return MEASURED_LO <= m < MEASURED_HI


def rate(counts, key, nbars):
    """`n events (x.x% of scanned bars)` - never events per single bar."""
    n = counts[key]
    return f"{n} ({100 * n / max(nbars, 1):.1f}%)"


def main() -> int:
    global SCAN_LO, SCAN_HI, MEASURED_LO, MEASURED_HI, WINDOWS
    ns = argparse.ArgumentParser(description=__doc__)
    ns.add_argument("dates", nargs="*", help="explicit YYYY-MM-DD sessions (default: shared population)")
    ns.add_argument("--windows", default="1,2,3,5", help="fractal window ladder (default 1,2,3,5)")
    ns.add_argument("--scan-lo", type=int, default=640)
    ns.add_argument("--scan-hi", type=int, default=750)
    ns.add_argument("--measured-lo", type=int, default=660)
    ns.add_argument("--measured-hi", type=int, default=720)
    ns = ns.parse_args()
    SCAN_LO, SCAN_HI = ns.scan_lo, ns.scan_hi
    MEASURED_LO, MEASURED_HI = ns.measured_lo, ns.measured_hi
    WINDOWS = tuple(int(x) for x in ns.windows.split(","))
    dates = list(ns.dates)
    if not dates:
        # Population is owned by shared/population.py, never restated as a
        # literal here. The rollover days (07-31, 08-05, 08-11) hold no
        # 10:40-12:30 session at all, so they are excluded rather than
        # reported as empty. `fetch()` still opens its own connection per
        # date; this lookup is separate and closes its own handle.
        con = duckdb.connect(DB, read_only=True)
        try:
            dates, _pop = usable_sessions(con, "bars_1min")
        finally:
            con.close()
    lines, store = [], {}
    a = lines.append

    a("# Tool 3 — `event_1100_smc` — structure breaks (BOS / CHOCH)")
    a("")
    a("**Independent of the atom census. Shares no threshold with it.**")
    a("")
    a("**Status: possible GLOBAL/SHARED tool — verify whether a shared SMC/structure implementation already exists before promoting this section-local copy.**")
    a("")
    a("| | |")
    a("|---|---|")
    a("| Engine | `pyvsmc` 0.3.7 (MIT) via `shared/smc_pyvsmc_package.py` |")
    a("| Data | `replaydata.duckdb`, `bars_1min`, NQ, 10:40–12:30 |")
    a("| Window | 10:40–12:30 scan, 11:00–12:00 tagged as in-frame |")
    a("| Break rule | `close` — a level must be **closed** through, not wicked |")
    a("| Scale knob | `window_size` (fractal lookback) |")
    a("")
    a("## Why this tool exists at all")
    a("")
    a("Every other tool in this section is **retrospective** — it describes a")
    a("stretch of bars *after* the fact. This one reports the **bar at which")
    a("the market actually broke structure**, which is the only signal we have")
    a("that answers \"is a leg starting right now?\"")
    a("")
    a("That was the open problem in `what_i_noticed.md` §5. If these breaks")
    a("land where the turn is visible on the chart, the retrospective tools")
    a("gain a real-time trigger. If they do not, we drop the idea.")
    a("")
    a("> **This is a test of that idea, not a finding.** n is small and every")
    a("> day here is a *named* example day — falsification only.")
    a("")

    # PASS 1 - measure. Rendering is a SEPARATE pass so the cross-day
    # aggregate can sit ABOVE the example (user ruling, Phase 2). The JSON
    # still carries all sessions; only the REPORT drops to one example.
    daily, summary_rows = {}, []
    for date_str in dates:
        bars = fetch(date_str)
        if not bars:
            daily[date_str] = None
            summary_rows.append([date_str, "0", "-", "-", "-", "-", "-", "-"])
            continue

        per_window = {}
        for w in WINDOWS:
            sw = swings(bars, window=w)
            st = structure_breaks(bars, window=w)
            events = []
            for kind in KINDS:
                for idx in st.get(kind, []):
                    events.append({
                        "kind": kind, "idx": idx,
                        "time": str(bars[idx][0])[11:16],
                        "in_frame": in_frame(idx, bars),
                        "level": st.get(f"{kind.split('_')[0]}_level", [None] * len(bars))[idx]
                        if kind.startswith("bos") else
                        st.get("choch_level", [None] * len(bars))[idx],
                    })
            events.sort(key=lambda e: e["idx"])
            per_window[w] = {
                "swings": len(sw.get("swing_high", [])) + len(sw.get("swing_low", [])),
                "events": events,
                "counts": {k: len(st.get(k, [])) for k in KINDS},
            }

        daily[date_str] = {"bars": len(bars), "per_window": per_window}
        c = per_window[2]["counts"]
        summary_rows.append([
            date_str, str(len(bars)), str(per_window[2]["swings"]),
            rate(c, "bos_bullish", len(bars)), rate(c, "bos_bearish", len(bars)),
            rate(c, "choch_bullish", len(bars)),
            rate(c, "choch_bearish", len(bars)), str(sum(c.values())),
        ])
        store[date_str] = {str(w): per_window[w] for w in WINDOWS}

    # PASS 2 - render. Aggregate first, one example second, prose last.
    a("## Cross-day summary (window=2)")
    a("")
    a("| date | bars | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total |")
    a("|---|---:|---:|---|---|---|---|---:|")
    for r in summary_rows:
        a("| " + " | ".join(r) + " |")
    a("")
    a("### How to read these columns")
    a("")
    a("```")
    a("swings        = swing highs + swing lows found (the turning points)")
    a("BOS bull      = upward breaks, trend CONTINUING")
    a("BOS bear      = downward breaks, trend CONTINUING")
    a("CHOCH bull    = upward breaks AGAINST a downtrend -> the trend FLIPPED")
    a("CHOCH bear    = downward breaks AGAINST an uptrend -> the trend FLIPPED")
    a("total         = every event above combined")
    a("```")
    a("")
    a("**A BOS means the trend kept going. A CHOCH means the trend turned.**")
    a("If you only care about reversals, read the two CHOCH columns.")
    a("")
    a("Rates below are printed as `n events (x.x% of scanned bars)`. A rate is")
    a("NEVER events per single bar — the percentage is of the whole scan window.")
    a("n is far below 30, so **nothing here is a recurrence claim.**")
    a("")

    a(f"One worked example follows — `{EXAMPLE_DATE}`. Every other session's")
    a("block is the same shape and lives in `findings/event_1100_smc.json`.")
    a("")
    ex = daily.get(EXAMPLE_DATE)
    if EXAMPLE_DATE not in daily:
        a(f"**{EXAMPLE_DATE} is not part of this run**, so no example is shown.")
        a("")
    elif ex is None:
        a(f"## {EXAMPLE_DATE} — NO DATA in scan window")
        a("")
    else:
        nbars, per_window = ex["bars"], ex["per_window"]

        a(f"## {EXAMPLE_DATE}")
        a("")
        a(f"- {nbars} bars, 10:40–12:30")
        a("")

        a("### Rate across the fractal window ladder")
        a("")
        a("| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |")
        a("|---:|---:|---:|---:|---:|---:|---:|---:|")
        for w in WINDOWS:
            d = per_window[w]
            c = d["counts"]
            total = sum(c.values())
            frame = sum(1 for e in d["events"] if e["in_frame"])
            a(f"| {w} | {d['swings']} | {c['bos_bullish']} | {c['bos_bearish']} "
              f"| {c['choch_bullish']} | {c['choch_bearish']} | {total} | {frame} |")
        a("")
        a("Larger `window` = coarser structure. Read the whole ladder, not one row.")
        a("")
        a("`in-frame` column: **Y** = the break happened between 11:00 and 12:00,")
        a("inside the section we actually measure. **.** = it happened in the scan")
        a("context (10:40-11:00 or 12:00-12:30), outside the section but kept so you")
        a("can see what led into it.")
        a("")

        w = 2
        d = per_window[w]
        if d["events"]:
            a(f"<details><summary>Every break at window={w}, in time order</summary>")
            a("")
            a("| # | time | event | level | in-frame |")
            a("|---:|---|---|---:|---|")
            for i, e in enumerate(d["events"], 1):
                lvl = e["level"]
                lvl = f"{lvl:.2f}" if isinstance(lvl, (int, float)) else "-"
                a(f"| {i} | {e['time']} | {LABEL[e['kind']]} | {lvl} "
                  f"| {'Y' if e['in_frame'] else '.'} |")
            a("")
            a("</details>")
            a("")
        else:
            a(f"**No structure breaks at window={w}.** A zero is a result. Do not")
            a("loosen the rules to force one.")
            a("")

    a("Full per-session rates for every session are in `findings/event_1100_smc.json`; request a date to have it rendered.")
    a("")

    a("## What to verify against the chart")
    a("")
    a("- Do the breaks land where you see the turn?")
    a("- **Especially the in-frame ones** — 11:00 to 12:00 is the section.")
    a("- Is a CHOCH earlier than your own read of the turn? That is the only")
    a("  thing that makes this worth having.")
    a("- Where it fires early and wrongly, is `break_mode=\"close\"` the wrong")
    a("  setting, or is `window` too small?")
    a("")
    a("## Known limits")
    a("")
    a("1. **No clock, no context.** pyvsmc never sees 11:00, the date, or the")
    a("   day before. Every window and tag here is ours.")
    a("2. **No day-relative yardstick.** It has no notion of what 'a big move'")
    a("   means today, so it cannot be trusted across a violent and a quiet day")
    a("   without the census's relative measures.")
    a("3. **Not a strategy.** It labels bars. It has no opinion about edges,")
    a("   entries or direction bias, and neither should anyone read into it.")
    a("4. **Still no candles at 11:20 or 11:30 are explained by this.** It finds")
    a("   breaks, not causes.")
    a("")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (REPORTS / "event_1100_smc.json").write_text(
        json.dumps(store, indent=2, default=str), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
