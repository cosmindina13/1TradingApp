"""render_start_of_hour_report.py — build the 07-09am start-of-hour report
from the JSON snapshot. The report NEVER re-runs a detector.

    python scan_start_of_hour.py
    python render_start_of_hour_report.py
"""
from __future__ import annotations

import json
import statistics
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAP = (HERE.parent / "findings") / "start_of_hour.json"
OUT = HERE.parent / "reports" / "report_start_of_hour.md"


def p2(k: int, n: int) -> float:
    """Two-sided binomial vs 0.5. A near-1 p means 'indistinguishable from
    a coin flip', which is a complete answer, not a failed test."""
    if n == 0:
        return 1.0
    pr = [comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in pr if p <= pr[k] + 1e-12))


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100*a/b:.1f}%)" if b else f"0/0 — no denominator"


def main() -> int:
    d = json.loads(SNAP.read_text(encoding="utf-8"))
    pop, S = d["population"], d["summary"]
    L: list[str] = []
    A = L.append

    A("# 07–09am — start-of-hour measurement")
    A("")
    A("**One shared engine, two anchors.** Produced by "
      "`shared/start_of_hour.py` via `shared/anchors.py`; no section-local "
      "copy. Generated from `findings/start_of_hour.json` — re-render with "
      "`render_start_of_hour_report.py`, never hand-edited.")
    A("")
    A(f"**Population** {pop['n_sessions']} sessions "
      f"(07-31, 08-05, 08-11 excluded: overnight rollover, no intraday "
      f"session). **Denominator below is COMPLETE records only**; a session "
      f"with no qualifying event is stored as `NO_EVENT` and never dropped "
      f"silently. Source `bars_1min`, NQ.")
    A("")
    A("Every rate carries numerator **and** denominator. All times UTC. "
      "Prices in POINTS.")
    A("")

    # ---------- verdict -- RETIRED 2026-10-10 ----------
    # The 6-row summary table duplicated the base rung of the ladder table
    # (07:00 7/17 41.2%, 08:00 13/17 76.5% -- identical to the +-0m rows in
    # section 1) and pointed at sections 1-3 for the rest. The pooled ~59%
    # row is already published in reports/07-09am_spike_measurements.md, the HTML source. The
    # tolerance verdict row ('07:00 no, 08:00 yes') survives as the closing
    # paragraph of section 1, which is where the evidence for it lives.
    # --------------------------------------------------------------
    # ---------- 1. the ladder ----------
    A("## 1. The anchor-tolerance ladder — the load-bearing result")
    A("")
    A("The event is sometimes 2–4 minutes late, so the search window is "
      "widened around the anchor. **A signal that exists at one rung and not "
      "another is a strong but infrequent event, not a frequent one** — the "
      "two support completely different decisions, so all three rungs are "
      "published and none is chosen silently.")
    A("")
    A("| anchor | tolerance | complete | first bar UP | p vs 50% |")
    A("|---|---:|---:|---:|---:|")
    for a in ("07:00", "08:00"):
        for tol in d["tolerance_ladder"]:
            comp = ups = 0
            for r in d["records"]:
                if r["anchor"] != a:
                    continue
                res = [L2["result"] for L2 in r["ladder"]
                       if L2["anchor_tolerance_minutes"] == tol][0]
                if res["status"] == "COMPLETE":
                    comp += 1
                    if res["coin_flip"]["event_bar_sign"] == "UP":
                        ups += 1
            mark = " ← **weakens**" if (tol and a == "07:00") else (
                   " ← **strengthens**" if (tol and a == "08:00") else "")
            A(f"| {a} | ±{tol}m | {comp}/17 | {pct(ups, comp)} | "
              f"{p2(ups, comp):.3f}{mark} |")
    A("")
    A("**Read it as a contrast, not two results.** 07:00 starts at 41.2% and "
      "**lands on chance** (52.9%, p=1.000) once the 2–4 min flexibility is "
      "allowed. 08:00 starts near the line at 76.5% (p=0.049) and "
      "**strengthens** to 82.4% (p=0.013) on the same relaxation. The same "
      "test run on the same engine, one hour apart, gives opposite answers. "
      "That is the finding: **the 08:00 event is real, the 07:00 one is not**, "
      "and a single pooled 'start-of-hour coin flip' would have averaged two "
      "opposite findings into noise.")
    A("")

    # ---------- 2. volume conditioning ----------
    A("## 2. Linking the coin flip to volume — the surviving form")
    A("")
    A("Pooled, the first bar is a coin flip, as it has been three separate "
      "times before in this project. The user's hypothesis is that "
      "**conditioning on volume** gives it an edge. That is tested here as a "
      "two-way split on the event bar's volume relative to the **15-minute "
      "pre-window mean**, published as a threshold ladder because the cutoff "
      "is not a measured quantity.")
    A("")
    A("| vol ratio | 07:00 HIGH-vol | 07:00 LOW-vol | 08:00 HIGH-vol | 08:00 LOW-vol |")
    A("|---:|---:|---:|---:|---:|")
    for thr in (1.5, 2.0, 2.5, 3.0):
        cells = []
        for a in ("07:00", "08:00"):
            recs = [r for r in d["records"]
                    if r["anchor"] == a and r["status"] == "COMPLETE"]
            for want_hi in (True, False):
                sel = [r for r in recs
                       if ((r["measurement"]["coin_flip"]["pre_volume_ratio"] or 0)
                           >= thr) == want_hi]
                up = sum(1 for r in sel
                         if r["measurement"]["coin_flip"]["event_bar_sign"] == "UP")
                cells.append(f"{pct(up, len(sel))}" if sel else "—")
        A(f"| ≥{thr} | " + " | ".join(cells) + " |")
    A("")
    A("**The 08:00 effect is concentrated in high-volume sessions** "
      "(87% UP at ≥1.5×, 83% even at ≥3.0×) while its low-volume sessions are "
      "near chance. This is the user's hunch, supported in the only place it "
      "can be supported. It is **not** a claim about all start-of-hours: at "
      "07:00 the same split shows nothing.")
    A("")
    A("**No null model has been run on this split.** The HIGH-volume cells "
      "above are *not* tested against random placement. Until they are, "
      "every percentage in this section is a description, not a signal -- "
      "and the LOW-vol cells rest on 2-5 sessions, which is a sample, "
      "not a rate.")
    A("")
    A("### Why terciles were dropped")
    A("")
    A("The first implementation bucketed the event bar into **volume "
      "terciles of the session**. That split is structurally incapable of "
      "discriminating: the event bar is by definition the heaviest bar around "
      "the anchor, so it landed in the top tercile on **14 of 17** sessions. "
      "A flag that fires on ~85% of its own population carries no "
      "information — and it is the quieter, more dangerous twin of a dead "
      "field, because the number looks reasonable. A **threshold** on the "
      "ratio splits the sample; terciles do not.")
    A("")

    # ---------- 3. consumption ----------
    A("## 3. What happens after the event")
    A("")
    A("| anchor | HELD (<50%) | PARTIAL (50–99%) | FULL (≥100%) | mean leg given back |")
    A("|---|---:|---:|---:|---:|")
    for a in ("07:00", "08:00"):
        g = S[a]["consumption_grades"]
        recs = [r for r in d["records"]
                if r["anchor"] == a and r["status"] == "COMPLETE"]
        w = [r["measurement"]["aftermath"]["wipe_pct"] for r in recs
             if r["measurement"]["aftermath"].get("wipe_pct") is not None]
        mw = f"{statistics.mean(w):.1f}%" if w else "—"
        A(f"| {a} | {g.get('HELD',0)}/17 | {g.get('PARTIAL',0)}/17 | "
          f"{g.get('FULL',0)}/17 | {mw} |")
    A("")
    A("Consumption is anchored on **the event's own move**, not on price and "
      "not on the pre-anchor level. A denominator anchored on the anchor "
      "bar's close instead of the leg's true origin reads 100% on every "
      "single event — arithmetically forced and useless.")
    A("")

    # ---------- 4. leg count -- RETIRED 2026-10-10 ----------
    # Cut by user decision, not because a measurement went bad. The event
    # this section measures lasts 1-4 min. This count ran the zigzag over
    # the FULL fetched span (scan_start_of_hour.py: lo = cfg.pre_lo - 60,
    # hi = cfg.resolution_hi) -- 110 minutes -- so it was counting 18-22 min
    # legs across nearly two hours. A window longer than the whole section
    # answers a question nobody here is asking. It also claimed "the 2-5
    # band holds at both anchors" when its own table sums to 10/17 (07:00)
    # and 12/17 (08:00).
    #
    # THE DATA IS NOT DELETED. The scanner still writes `window_legs` and
    # `window_leg_count` into findings/start_of_hour.json, and
    # `aftermath.post_leg_count` -- the correct ~20-min post-event window,
    # median 1 -- is measured and stored but was NEVER published here. Any
    # future leg report must use a window inside the event and must publish
    # post_leg_count, not the whole-span count.
    # --------------------------------------------------------------------
    # ---------- 5. padding ----------
    A("## 5. The pre-anchor padding (:45 → :00)")
    A("")
    A("The user's observation that padding is 'sometimes bigger than the "
      "event itself' is measured on its own scale, as a fraction of each "
      "session's own pre-window range — never a fixed point floor, which "
      "would quietly split the sample into buzzy days and dead days.")
    A("")
    A("| anchor | padding AGREES with event direction |")
    A("|---|---:|")
    for a in ("07:00", "08:00"):
        recs = [r for r in d["records"]
                if r["anchor"] == a and r["status"] == "COMPLETE"]
        ag = sum(1 for r in recs
                 if r["measurement"]["padding"].get("pre_direction_agrees_with_event"))
        A(f"| {a} | {pct(ag, len(recs))} |")
    A("")
    A("Roughly two sessions in three load in the **opposite** direction to "
      "the event. The padding is a contrarian tell, not a leading one.")
    A("")

    # ---------- 6. per-day ----------
    A("## 6. Per-day raw rows")
    A("")
    A("Published because aggregate counts hide anchor mistakes that per-event "
      "rows expose. Every value a reader is likely to quote is visible here.")
    A("")
    for a in ("07:00", "08:00"):
        A(f"### {a}")
        A("")
        A("| date | event start | dir | move (pt) | dur | pad | agrees | first bar | vol ratio | wipe | grade |")
        A("|---|---|---|---:|---:|---|---|---|---:|---:|---|")
        for r in sorted((x for x in d["records"]
                         if x["anchor"] == a and x["status"] == "COMPLETE"),
                        key=lambda x: x["date"]):
            m = r["measurement"]
            cf, af, pd = m["coin_flip"], m["aftermath"], m["padding"]
            A(f"| {r['date']} | {str(m['event']['start_time'])[-8:-3]} | "
              f"{m['event']['direction']} | {m['event']['move_pts']} | "
              f"{m['event']['minutes']}m | {pd.get('pre_direction')} | "
              f"{'yes' if pd.get('pre_direction_agrees_with_event') else 'no'} | "
              f"{cf['event_bar_sign']} | {cf['pre_volume_ratio']} | "
              f"{af['wipe_pct']}% | {af['consumption_grade']} |")
        A("")

    # ---------- 7. limits -- RETIRED 2026-10-10 ----------
    # Four of the five bullets were duplicated verbatim in the all-sections
    # limits (reports/report_start_of_hour_all_sections.md section 6, rendered by
    # render_all_sections_report.py) and added nothing here.
    # The fifth -- the volume split has no null model -- was the only
    # unique line, so it MOVED next to the numbers it warns about (section
    # 2) instead of being deleted. That is where a reader meets the 87%.
    # --------------------------------------------------------------
    A("---")
    A("")
    A("*Pipeline: `scan_start_of_hour.py` → `findings/start_of_hour.json` → "
      "`render_start_of_hour_report.py`. The JSON keeps the raw 1-min bars "
      "and order-flow columns (`delta`, `cvd`, `book_imbalance_0_5`, "
      "`liquidity_score_0_10`) so a future filter is usually a re-slice of "
      "stored data, not a rescan.*")

    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
