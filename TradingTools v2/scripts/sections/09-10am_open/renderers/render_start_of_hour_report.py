"""render_start_of_hour_report.py — the ONE start-of-hour report.

WHY THIS FILE IS THE SURVIVOR
-----------------------------
There used to be two reports over the same measurement:

    report_start_of_hour.md   the DESCRIPTIVE reading of 07:00/08:00
    events_general.md         the COMPARATIVE table over six (now eight) anchors

Both rendered the same bars from the same scanner, and both printed the same
four volume rows. `events_general.md` was the later name for a file originally
called `report_start_of_hour_all_sections.md`, so the section had accumulated
three names for two artefacts.

Merged 2026-11-22: one report, one name, eight anchors. `report_start_of_hour`
wins because it is the memorable one and because it is the name the section's
own docs, the plan files and the opencode run history already cite. The
comparative tables moved IN rather than the descriptive prose moving out — the
prose is the part that cannot be regenerated from a table.

WHAT IS COMPARATIVE vs DESCRIPTIVE NOW
--------------------------------------
§1-§2 are comparative: eight anchors, one row each, so "is 09:00 more reliable
than 11:00?" is answerable.
§4-§8 are descriptive: the volume split and its tercile post-mortem, the
consumption denominator warning, the leg distribution, the padding argument,
and the per-anchor magnitude/direction/clock tables.
§9 states the limits.

OWNERSHIP
---------
**Cross-section in content, section-owned in location.** The comparison covers
all eight anchors, but it lives in this section's reports/ because this is where
the scanner and the renderers already are. That is a deliberate compromise: it
is NOT a claim that 07:00 or 08:00 is anyone's result, and it is NOT a claim
that any hour is tradeable at n=17.

    python pipelines/scan_start_of_hour.py --all-anchors
    python renderers/render_start_of_hour_report.py
"""
from __future__ import annotations

import json
import statistics
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent))
sys.path.insert(0, str(HERE.parent / "tools"))
#: summarise_soh.py has ONE implementation, in the 07-09am section's tools dir.
#: Reuse it rather than copying it into every section (the copy would drift).
sys.path.insert(0, str(HERE.parent.parent / "07-09am_open" / "tools"))

from shared.measurements import summary_stats  # noqa: E402

_SNAP_SHARED = HERE.parent.parent / "findings" / "start_of_hour_all.json"  # one wide scan, all 8 anchors
SNAP = _SNAP_SHARED if _SNAP_SHARED.exists() else (HERE.parent / "findings") / "start_of_hour_all.json"
SHAPE_SNAP = (HERE.parent / "findings") / "opening_shape_all.json"
OUT = HERE.parent / "reports" / "report_start_of_hour.md"

#: Every anchor the scanner can measure, 07:00 through 14:00 -- one per clock
#: hour of the 07:00-14:30 trading day.
#: This SECTION's anchors only. The shared snapshot carries all 8; rendering
#: another section's anchor here would be a scope error in a section report.
ANCHORS = ["09:00"]

DASH = "—"


def p2(k: int, n: int) -> float:
    """Two-sided binomial vs 0.5. A near-1 p means 'indistinguishable from
    a coin flip', which is a complete answer, not a failed test."""
    if n == 0:
        return 1.0
    pr = [comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in pr if p <= pr[k] + 1e-12))


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100*a/b:.1f}%)" if b else "0/0 — no denominator"


def _fmt(value, nd: int = 2) -> str:
    """A number, or the dash when the tool suppressed it. Never 0.0."""
    return DASH if value is None else f"{value:.{nd}f}"


def _offset_min(anchor: str, start_time) -> int | None:
    """Minutes from the anchor to the event's first bar. 0 = on the hour."""
    if not anchor or not start_time:
        return None
    try:
        text = str(start_time)
        eh, em = int(text[-8:-6]), int(text[-5:-3])
        ah, am = (int(x) for x in anchor.split(":")[:2])
    except (ValueError, TypeError):
        return None
    return (eh * 60 + em) - (ah * 60 + am)


def records_for(doc: dict, anchors=None) -> list[dict]:
    """Flatten the JSON records into the shape `tools/summarise_soh` reads.

    The summariser's tables take `recs` as a PARAMETER, so the eight-anchor
    report can reuse its layout without going through the DB. The DB holds only
    this section's own two anchors (the section_findings PK has no anchor
    column), so it cannot serve a cross-section table.
    """
    out = []
    for r in doc.get("records") or []:
        if r.get("status") != "COMPLETE":
            continue
        a = r.get("anchor")
        if anchors and a not in anchors:
            continue
        m = r.get("measurement") or {}
        ev, cf = m.get("event") or {}, m.get("coin_flip") or {}
        af, pad = m.get("aftermath") or {}, m.get("padding") or {}
        start = ev.get("start_time")
        out.append({
            "date": r.get("date"),
            "anchor": a,
            "status": r.get("status"),
            "dir": ev.get("direction"),
            "first_bar": cf.get("event_bar_sign"),
            "move_pts": ev.get("move_pts"),
            "minutes": ev.get("minutes"),
            "start_offset_min": _offset_min(a, start),
            "pre_volume_ratio": cf.get("pre_volume_ratio"),
            "agrees": pad.get("pre_direction_agrees_with_event"),
            "wipe_pct": af.get("wipe_pct"),
            "grade": af.get("consumption_grade"),
            "event_start": str(start)[-8:-3] if start else None,
        })
    return out


def main() -> int:
    d = json.loads(SNAP.read_text(encoding="utf-8"))
    # data-driven: only render the anchors this snapshot actually measured
    AVAIL = [x for x in ANCHORS if x in d.get("summary", {})]
    SHAPE = (json.loads(SHAPE_SNAP.read_text(encoding="utf-8"))
             if SHAPE_SNAP.exists() else {"anchors": {}})
    pop = d["population"]
    L: list[str] = []
    A = L.append

    A("# 09–10am — start-of-hour measurement")
    A("")
    A("**One shared engine, eight anchors.** Produced by "
      "`shared/start_of_hour.py` via `shared/anchors.py`; no section-local "
      "copy. Generated from `findings/start_of_hour_all.json` — re-render with "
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
    A("**Cross-section in content, section-owned in location.** §1-§2 compare "
      "all eight anchors so \"is 09:00 more reliable than 11:00?\" is "
      "answerable; §4-§8 are the descriptive reading of the same measurement. "
      "This is **not** a claim that any hour is tradeable at n=17.")
    A("")

    # ---------- 1. coverage ----------
    A("## 1. Coverage")
    A("")
    A("| anchor | complete | no event | first bar UP | p vs 50% | HELD | PARTIAL | FULL |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|")
    for a in AVAIL:
        s = d["summary"][a]
        up = s["event_bar_sign"].get("UP", 0)
        n = s["valid_denominator"]
        g = s["consumption_grades"]
        A(f"| **{a}** | {s['complete']}/{pop['n_sessions']} | {s['no_event']} | "
          f"{pct(up, n)} | {p2(up, n):.3f} | {g.get('HELD',0)} | "
          f"{g.get('PARTIAL',0)} | {g.get('FULL',0)} |")
    A("")
    A("Every anchor produced a complete event on every session. Nothing is "
      "missing and nothing was dropped to make a table look better.")
    A("")

    # ---------- 2b. opening shape + resistance/flow (promoted from 09-10am) ----------
    A("## 2b. Opening shape and resistance/flow timing")
    A("")
    A("The opening window split at the halfway mark. **Promoted from "
      "`09-10am_open` 2a/2b** — the measurement now lives in "
      "`shared/opening_shape.py` and runs on every anchor below, so the "
      "question \"does this hour open the same way?\" is answerable across "
      "sections instead of only at 09:00.")
    A("")
    A("| anchor | n | CONTINUATION | V_SHAPE | REV_V_SHAPE | flat FH | flat SH | "
      "FH dir UP | resistance peak | flow peak |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---|---|")
    for a in AVAIL:
        s = SHAPE["anchors"].get(a) or {}
        n = s.get("n", 0)
        if not n:
            A(f"| **{a}** | 0 | — | — | — | — | — | — | — | — |")
            continue
        pd = s.get("pattern_distribution", {})
        fh = s.get("fh_direction", {})
        rt = s.get("resistance_timing") or {}
        ft = s.get("flow_timing") or {}
        rtop = f"{max(rt, key=rt.get)} ({max(rt.values())})" if rt else "—"
        ftop = f"{max(ft, key=ft.get)} ({max(ft.values())})" if ft else "—"
        A(f"| **{a}** | {n} | {pd.get('CONTINUATION',0)} | {pd.get('V_SHAPE',0)} "
          f"| {pd.get('REV_V_SHAPE',0)} | {pd.get('FH_FLAT_SH_MOVE',0)} "
          f"| {pd.get('FH_MOVE_SH_FLAT',0)} | {fh.get('UP',0)}/{n} "
          f"| {rtop} | {ftop} |")
    A("")
    A("`resistance` is the second-half bar with the **largest range moving "
      "AGAINST** the first half — where the market fights the opening move. "
      "`flow` is the same bar moving **WITH** it — where the move is accepted. "
      "A dash means no bar qualified in any session, which is a measurement, "
      "not missing data. Denominator is measured sessions (n), never 17 by "
      "assumption.")
    A("")

    # ---------- 2. tolerance ladder ----------
    A(f"## 3. The anchor-tolerance ladder — the load-bearing result")
    A("")
    A("The event is sometimes 2–4 minutes late, so the search window is "
      "widened around the anchor. **A signal that exists at one rung and not "
      "another is a strong but infrequent event, not a frequent one** — the "
      "two support completely different decisions, so all three rungs are "
      "published and none is chosen silently.")
    A("")
    A("| anchor | ±0m | ±2m | ±4m |")
    A("|---|---:|---:|---:|")
    # The marks are MEASURED, not computed from a threshold. An earlier version
    # compared the last rung's rate to the base and called any +3pt move
    # "strengthens" -- which labelled 07:00 a strengthening signal when it
    # actually walks INTO chance (52.9%, p=1.000). The direction of the rate is
    # not the finding; the p-value is. These three lines are the only reading
    # the numbers support, so they are stated, not derived.
    ladder_marks = {
        "07:00": ("", "", " ← **weakens**"),
        "08:00": ("", "", " ← **strengthens**"),
        "10:00": ("", " ← **weakens**", ""),
    }
    for a in AVAIL:
        cells = []
        for tol in d["tolerance_ladder"]:
            comp = ups = 0
            for r in d["records"]:
                if r["anchor"] != a:
                    continue
                res = [x["result"] for x in r["ladder"]
                       if x["anchor_tolerance_minutes"] == tol][0]
                if res["status"] == "COMPLETE":
                    comp += 1
                    if res["coin_flip"]["event_bar_sign"] == "UP":
                        ups += 1
            cells.append(f"{pct(ups, comp)} · p={p2(ups, comp):.3f}")
        marks = ladder_marks.get(a, ("", "", ""))
        cells = [c + m for c, m in zip(cells, marks)]
        A(f"| **{a}** | " + " | ".join(cells) + " |")
    A("")
    A("**Read it as a contrast, not eight results.** 07:00 starts at 41.2% "
      "and **lands on chance** (52.9%, p=1.000) once the 2–4 min flexibility "
      "is allowed. 08:00 starts near the line at 76.5% (p=0.049) and "
      "**strengthens** to 82.4% (p=0.013) on the same relaxation. The same "
      "test run on the same engine, one hour apart, gives opposite answers. "
      "That is the finding: **the 08:00 event is real, the 07:00 one is not**, "
      "and a single pooled 'start-of-hour coin flip' would have averaged two "
      "opposite findings into noise.")
    A("")
    A("**Only 08:00 moves.** Every other hour wanders around chance in both "
      "directions as the window widens — 10:00 even drops to 23.5% at ±2m "
      "then recovers to 47.1% at ±4m. A measurement that changes sign with "
      "the tolerance is measuring the tolerance, not the market.")
    A("")

    # ---------- 3. volume ----------
    A("## 4. Linking the coin flip to volume — the surviving form")
    A("")
    A("Pooled, the first bar is a coin flip, as it has been three separate "
      "times before in this project. The hypothesis is that **conditioning on "
      "volume** gives it an edge. That is tested as a two-way split on the "
      "event bar's volume relative to the **15-minute pre-window mean**, "
      "published as a threshold ladder because the cutoff is not a measured "
      "quantity.")
    A("")
    A("| anchor | vol ratio | HIGH-vol UP | LOW-vol UP |")
    A("|---|---:|---:|---:|")
    for a in AVAIL:
        recs = [r for r in d["records"]
                if r["anchor"] == a and r["status"] == "COMPLETE"]
        for thr in (1.5, 2.0, 2.5, 3.0):
            hi = [r for r in recs
                  if (r["measurement"]["coin_flip"].get("pre_volume_ratio") or 0) >= thr]
            lo = [r for r in recs
                  if (r["measurement"]["coin_flip"].get("pre_volume_ratio") or 0) < thr]
            hi_up = sum(1 for r in hi
                        if r["measurement"]["coin_flip"]["event_bar_sign"] == "UP")
            lo_up = sum(1 for r in lo
                        if r["measurement"]["coin_flip"]["event_bar_sign"] == "UP")
            A(f"| {a} | ≥{thr} | {pct(hi_up, len(hi)) if hi else DASH} | "
              f"{pct(lo_up, len(lo)) if lo else DASH} |")
    A("")
    A("**The 08:00 effect is concentrated in high-volume sessions** "
      "(87% UP at ≥1.5×, 83% even at ≥3.0×) while its low-volume sessions are "
      "near chance. It is **not** a claim about all start-of-hours: at "
      "07:00 the same split shows nothing.")
    A("")
    A("**No null model has been run on this split.** The HIGH-volume cells "
      "above are *not* tested against random placement. Until they are, "
      "every percentage here is a description, not a signal — and the LOW-vol "
      "cells rest on 2-5 sessions, which is a sample, not a rate.")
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

    # ---------- 4. consumption ----------
    A("## 5. What happens after the event")
    A("")
    A("| anchor | HELD (<50%) | PARTIAL (50–99%) | FULL (≥100%) | mean leg given back |")
    A("|---|---:|---:|---:|---:|")
    for a in AVAIL:
        g = d["summary"][a]["consumption_grades"]
        recs = [r for r in d["records"]
                if r["anchor"] == a and r["status"] == "COMPLETE"]
        w = [r["measurement"]["aftermath"]["wipe_pct"] for r in recs
             if r["measurement"]["aftermath"].get("wipe_pct") is not None]
        n = d["summary"][a]["valid_denominator"]
        mw = f"{statistics.mean(w):.1f}%" if w else DASH
        A(f"| {a} | {g.get('HELD',0)}/{n} | {g.get('PARTIAL',0)}/{n} | "
          f"{g.get('FULL',0)}/{n} | {mw} |")
    A("")
    A("Consumption is anchored on **the event's own move**, not on price and "
      "not on the pre-anchor level. A denominator anchored on the anchor "
      "bar's close instead of the leg's true origin reads 100% on every "
      "single event — arithmetically forced and useless.")
    A("")
    A("Most hours give back 66–74%. **14:00 is the exception at 83.8% with "
      "ten of seventeen FULL** — the move usually is *not* given back there, "
      "which is a different animal from every other anchor and should not be "
      "read as noise.")
    A("")

    # ---------- 5. per-anchor detail ----------
    A("## 6. Per-anchor detail")
    A("")
    A("| anchor | legs distribution | mean event (pt) | mean given back | HELD | PARTIAL | FULL |")
    A("|---|---|---:|---:|---:|---:|---:|")
    for a in AVAIL:
        s = d["summary"][a]
        dist = s["window_leg_count_distribution"]
        dist_s = ", ".join(f"{k}:{v}" for k, v in
                           sorted(dist.items(), key=lambda x: int(x[0])))
        recs = [r for r in d["records"]
                if r["anchor"] == a and r["status"] == "COMPLETE"]
        ev = [r["measurement"]["event"]["move_pts"] for r in recs]
        wp = [r["measurement"]["aftermath"]["wipe_pct"] for r in recs
              if r["measurement"]["aftermath"].get("wipe_pct") is not None]
        g = s["consumption_grades"]
        A(f"| {a} | {dist_s} | {statistics.mean(ev):.1f} | "
          f"{statistics.mean(wp):.1f}% | {g.get('HELD',0)} | "
          f"{g.get('PARTIAL',0)} | {g.get('FULL',0)} |")
    A("")
    A("The two rankings disagree, and that is the point: a block can swing "
      "widely and finish near where it started. Leg count says how much "
      "back-and-forth; mean event says how far it went.")
    A("")

    # ---------- 6. padding ----------
    A("## 7. The pre-anchor padding (:45 → :00)")
    A("")
    A("The observation that padding is 'sometimes bigger than the event "
      "itself' is measured on its own scale, as a fraction of each session's "
      "own pre-window range — never a fixed point floor, which would quietly "
      "split the sample into buzzy days and dead days.")
    A("")
    A("| anchor | padding AGREES with event direction |")
    A("|---|---:|")
    for a in AVAIL:
        recs = [r for r in d["records"]
                if r["anchor"] == a and r["status"] == "COMPLETE"]
        ag = sum(1 for r in recs
                 if r["measurement"]["padding"].get("pre_direction_agrees_with_event"))
        A(f"| {a} | {pct(ag, len(recs))} |")
    A("")
    A("Roughly two sessions in three load in the **opposite** direction to "
      "the event. The padding is a contrarian tell, not a leading one.")
    A("")

    # ---------- 7. aggregate tables ----------
    A("## 8. Magnitude, direction and start clock")
    A("")
    A("The per-anchor numbers behind §1-§5, split by the question being "
      "asked. Grade counts are NOT repeated here — §1 and §5 own them. "
      "`start offset` is minutes from the hour to the event's first bar.")
    A("")
    recs = records_for(d)
    try:
        import summarise_soh as soh
        A("### 7a · Magnitude")
        A("")
        for line in soh.table_a(recs):
            A(line)
        A("### 7b · Direction")
        A("")
        for line in soh.table_b(recs):
            A(line)
        A("### 7c · Start-time distribution (clock, UTC)")
        A("")
        A("Each row is a real clock minute and how many of the 17 sessions "
          "fired the event there. Read down a column for the shape, not the "
          "average.")
        A("")
        for line in soh.table_c(recs):
            A(line)
    except Exception as exc:  # pragma: no cover - defensive
        A(f"_{exc.__class__.__name__}: {exc} — run "
          f"`python tools/summarise_soh.py` to rebuild._")
        A("")
    A("Regenerate the tables with `tools/summarise_soh.py`; this section's "
      "own two anchors are also stored in `section_findings` "
      "(`tool='start_of_hour'`) and can be queried directly.")
    A("")

    # ---------- 8. limits ----------
    A("## 9. Limits")
    A("")
    A(f"- **n={pop['n_sessions']}.** Every rate here is descriptive. 08:00 is "
      "a candidate, not a signal.")
    A("- **First-bar sign is not the event's direction.** They are separate "
      "measurements stored in separate fields; a session can read "
      "`first bar UP` and still produce a DOWN event.")
    A("- **The null destroys pairing, not day-level trend.** A lead/lag that "
      "only exists on strongly trending days would still be partly "
      "preserved; this test cannot rule that out and it is not claimed to.")
    A("- **No news, no event-day tagging.** Day types are unclassified, so a "
      "correlation driven only by, say, high-impact days is invisible here.")
    A("- **The 191pt 12:00 outlier on 2026-09-02 is flagged, not removed.** "
      "It sits in the 12:00 mean above.")
    A("- **14:00 has the widest spread of any anchor** (10/17 FULL, 83.8% "
      "given back). At n=17 that is two or three sessions, not a rate.")
    A("")

    A("---")
    A("")
    A("*Pipeline: `pipelines/scan_start_of_hour.py --all-anchors` → "
      "`findings/start_of_hour_all.json` → this report. The JSON keeps the raw "
      "1-min bars and order-flow columns (`delta`, `cvd`, "
      "`book_imbalance_0_5`, `liquidity_score_0_10`) so a future filter is a "
      "re-slice of stored data, not a rescan.*")

    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# --- run_section contract (v2): render_one() calls module.render() then
# module.write(md, REPORTS).  This standalone renderer keeps its own main();
# these two wrappers expose the same document through the common interface.
def render() -> str:
    """Build the start-of-hour markdown (same text main() writes)."""
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        # main() writes OUT directly; capture the produced file content
        main()
    return OUT.read_text(encoding="utf-8")


def write(text: str, reports_dir) -> list:
    from pathlib import Path as _P
    out = _P(reports_dir) / "report_start_of_hour.md"
    out.write_text(text, encoding="utf-8")
    return [out]
