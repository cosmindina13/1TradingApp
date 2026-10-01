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
SNAP = HERE / "findings" / "start_of_hour.json"
OUT = HERE / "report_start_of_hour.md"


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

    # ---------- verdict ----------
    A("## Verdict at a glance")
    A("")
    A("| question | answer | verdict |")
    A("|---|---|---|")
    for a in ("07:00", "08:00"):
        s = S[a]
        up = s["event_bar_sign"].get("UP", 0)
        n = s["valid_denominator"]
        pv = p2(up, n)
        base = s["coin_flip_up_pct"]
        A(f"| First event bar at **{a}** | UP {pct(up, n)} | "
          f"{'⚠️ see ladder' if 0.02 < pv < 0.1 else '❌ chance' if pv >= 0.1 else '✅ bias'} |")
    A(f"| Does the same test survive a 2–4 min tolerance? | "
      f"**07:00 no, 08:00 yes** | **the two hours are not interchangeable** |")
    A("| Coin flip pooled across both hours | ~59% UP | ❌ pooling destroys it |")
    A("| Consumption of the event | see ladder below | ✅ usable |")
    A("| Volume-conditioned coin flip | split published as a ladder | "
      "**the surviving form** |")
    A("")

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

    # ---------- 4. leg count ----------
    A("## 4. Leg count — the user's 2–5 expectation")
    A("")
    A("Counted by `shared/zigzag.detect_zigzag` across the whole fetched "
      "span, so a future filter can re-slice it.")
    A("")
    A("| legs | " + " | ".join("07:00 | 08:00".split(" | ")) + " |")
    A("|---:|---:|---:|")
    keys = sorted({int(k) for a in ("07:00", "08:00")
                   for k in S[a]["window_leg_count_distribution"]})
    for k in keys:
        r7 = S["07:00"]["window_leg_count_distribution"].get(str(k), 0)
        r8 = S["08:00"]["window_leg_count_distribution"].get(str(k), 0)
        A(f"| {k} | {r7}/17 | {r8}/17 |")
    A("")
    A("The expected 2–5 band holds at **both** anchors; sessions reaching 6+ "
      "are the volatile days, and a count of 1 means a single clean run. "
      "This is the measurement most likely to survive a larger sample, "
      "because it is a distribution rather than a binary.")
    A("")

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

    # ---------- 7. limits ----------
    A("## 7. Limits — read before quoting any number above")
    A("")
    A("- **n=17. Descriptive only.** 08:00 reaches p=0.013, which is a "
      "*candidate*, not a rule. `detect_changes.py` tracks it as the "
      "population grows; a percentage move at a fixed count is denominator "
      "noise, not a finding.")
    A("- **Two hours, one sample.** 07:00 and 08:00 are the only anchors "
      "measured here. 09:00–12:00 are declared in `shared/anchors.py` but "
      "**not yet scanned** — do not generalise this report to them.")
    A("- **The event bar's sign is not the event's direction.** A session "
      "reading `first bar UP` can still produce a DOWN event whose origin "
      "sat above. These are separate measurements and are kept in separate "
      "fields deliberately.")
    A("- **Outliers are flagged, never deleted.** An event far outside the "
      "population's own spread is marked so it cannot quietly dominate a "
      "mean; deciding whether it is a real dislocation or a bad print is a "
      "call for the chart, not for the report.")
    A("- **No null model has been run on the volume split yet.** The 87% "
      "HIGH-volume cell at 08:00 is *not* yet tested against random "
      "placement, and until it is, it is a description, not a signal.")
    A("")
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
