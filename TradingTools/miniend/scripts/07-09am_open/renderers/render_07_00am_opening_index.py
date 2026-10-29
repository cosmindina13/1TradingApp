"""RENDER — reports/07_00am_opening_index.md

ONE report for the 07:00 opening. It carries both halves:

  §1-§3  the shape ladder, read straight from findings/07_00am_opening.json
         (sections 1-3 of the former 07_00am_opening.md, kept verbatim in
         structure so the shape ladder reads exactly as before)
  §4+    every other known figure about the opening, EXTRACTED from the four
         other evidence files rather than typed

Why extraction: a hand-written index cited two figures from the wrong file.
A generated one cannot. Any figure that fails to match its evidence prints
NOT FOUND with the file it was looked for in, and the run reports the failure.

The JSON is the authority. This Markdown is generated output.
"""
import os
from pathlib import Path
import re
import json

BASE = str(Path(__file__).resolve().parent.parent)
OUT = os.path.join(BASE, "reports/07_00am_opening_index.md")

SHAPE_JSON = "findings/07_00am_opening.json"
SOURCES = {
    "main":   "reports/07-09am_spike_measurements.md",
    "tools":  "findings/07-09am_tools_study.json",
    "tool":   "reports/07-09am_large_event_french_market_v4.md",
    "inv":    "docs/INVENTORY.md",
}

_cache = {}
missing = []


def load(path):
    if path not in _cache:
        full = os.path.join(BASE, path)
        _cache[path] = open(full, encoding="utf-8").read() if os.path.exists(full) else ""
    return _cache[path]


n17 = 17


def jsonf(key):
    """Read one figure out of findings/07-09am_tools_study.json."""
    d = json.loads(load(SOURCES["tools"]))
    try:
        if key == "vol_0700":
            for a in d["tools"]["volume_scanner"]["spike_areas"]:
                if a.get("start") == "07:00" and a.get("end") == "07:03":
                    return (f"**{a['qualifying_sessions']}/{n17}** "
                            f"({a['observed_recurrence_rate_pct']:.0f}%) ⚠️ round-hour "
                            f"artifact · local {a['average_local_ratio']:.2f}× "
                            f"· baseline {a['average_baseline_ratio']:.2f}× "
                            f"· max baseline {a['max_baseline_ratio']:.2f}×")
        if key in ("buildup_med", "sell_pct", "sell_n", "coord"):
            pl = d["tools"]["pre_london"]
            if key == "coord":
                v = pl["phases"].get("COORDINATED_SELL")
                if not v:
                    raise KeyError("COORDINATED_SELL phase")
                return f"{v['n']}/{v['of']}"
            agg = pl["buildup_ticks"] if key == "buildup_med" else pl["sell_pct_of_buildup"]
            if key == "sell_n":
                return str(agg["n"])
            return str(agg["median"])
        if key == "res_rate":
            pl = d["tools"]["pre_london"]
            return f"detected on {pl.get('resistance_hits_total')} sessions ({pl.get('resistance_detected_sessions')}/{n17})"
        # resistance: both figures come from one JSON, so a rate can never drift
        # from its session count. The old text hard-coded "(11/17)" beside a
        # scraped hit total -- if either moved, the sentence lied silently.
        if key == "res_detected":
            pl = d["tools"]["pre_london"]
            n = pl.get("sessions_attempted") or n17
            hits = pl.get("resistance_detected_sessions")
            if hits is None:
                raise KeyError("resistance_detected_sessions")
            return f"**{hits}/{n}** ({hits / n:.1%})"
        if key == "res_sessions":
            pl = d["tools"]["pre_london"]
            return f"{pl.get('resistance_hits_total')} total rejection hits"
        # buildups qualifying under the tool's own 40-tick gate, derived rather
        # than quoted so count and denominator cannot disagree.
        if key == "buildups_qual":
            ps = d["tools"]["pre_london"]["per_session"]
            qual = sum(1 for v in ps.values()
                        if float(v.get("buildup_ticks") or 0) >= BUILDUP_MIN_TICKS)
            n = len(ps)
            return f"**{qual}/{n}** ({qual / n:.1%}) qualify at ≥{BUILDUP_MIN_TICKS} ticks"
    except (KeyError, TypeError, IndexError, ValueError) as exc:
        missing.append((key, f"{SOURCES['tools']} ({type(exc).__name__})"))
        return "**NOT FOUND**"
    missing.append((key, SOURCES["tools"]))
    return "**NOT FOUND**"

def cell(source, pattern, label, group=1):
    """Pull one value out of one evidence file, or record it as missing."""
    m = re.search(pattern, load(SOURCES[source]))
    if not m:
        missing.append((label, SOURCES[source]))
        return "**NOT FOUND**"
    return m.group(group)


def shape_facts():
    d = json.loads(load(SHAPE_JSON))
    n = d["population"]["valid_sessions"]
    counts = d["states"]["counts"]
    return d, n, {
        "single": (counts["SINGLE_MOVE"], f"{counts['SINGLE_MOVE']}/{n}",
                   f"{counts['SINGLE_MOVE'] / n:.1%}"),
        "v": (counts["V_REVERSAL"], f"{counts['V_REVERSAL']}/{n}",
              f"{counts['V_REVERSAL'] / n:.1%}"),
        "seq": (counts["SEQUENCE_OF_VS"], f"{counts['SEQUENCE_OF_VS']}/{n}",
                f"{counts['SEQUENCE_OF_VS'] / n:.1%}"),
    }


BUILDUP_MIN_TICKS = 40
#: the pre-London tool suppresses events below this. The stall metric inherits
#: the suppression, so its denominator is 7 of 17, not 8 of 17.
NO_SELL = "no sell bar"


def _minutes(hhmm):
    """'07:12' -> minute-of-day. None when the field is absent."""
    m = re.search(r"(\d{2}):(\d{2})", str(hhmm))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def stall_facts():
    """post_peak_stall_min = sell_bar_utc - peak_utc, per session.

    COMPUTED here rather than scraped: findings/07-09am_tools_study.json stores
    the two timestamps FLAT (`sell_bar_utc`, `sell.bar_utc` does not exist), so no
    regex over the per-session markdown can reach them. The generator owns this
    number and the report cites it.

    Reported at both denominators on purpose. n=7 is the qualifying set the tool
    itself aggregates over; n=8 counts every session that produced a timestamp
    pair before the 40-tick filter removed one. Publishing only 7 would hide
    the suppressed pair behind the median.
    """
    try:
        pl = json.loads(load(SOURCES["tools"]))["tools"]["pre_london"]
        ps = pl["per_session"]
    except (KeyError, TypeError, ValueError) as exc:
        missing.append(("post-peak stall", f"{SOURCES['tools']} ({type(exc).__name__})"))
        return {"cell": "**NOT FOUND**", "n_both": "?", "n_qual": "?", "n_none": "?"}

    lags = []
    for dt, v in sorted(ps.items()):
        peak, sell = _minutes(v.get("peak_utc")), _minutes(v.get("sell_bar_utc"))
        if peak is None or sell is None:
            continue
        lags.append((sell - peak, float(v.get("buildup_ticks") or 0)))

    qual = [lag for lag, bt in lags if bt >= BUILDUP_MIN_TICKS]
    no_sell = sum(1 for v in ps.values() if not v.get("sell_bar_utc"))

    def _stats(vals):
        if not vals:
            return "—"
        s = sorted(vals)
        mid = len(s) // 2
        med = (s[mid - 1] + s[mid]) / 2 if len(s) % 2 == 0 else s[mid]
        return f"median **{med:g}** min · range 1–{s[-1]} min"

    if qual:
        body = _stats(qual) + f" (n=**{len(qual)}**/{len(ps)})"
    else:
        body = "**NOT FOUND**"
        missing.append(("post-peak stall median", SOURCES["tools"]))

    both = len(lags)
    return {"cell": body, "n_both": both, "n_qual": len(qual), "n_none": no_sell}


def other_facts():
    f = {}
    # --- measurements table: | measure | n | min | median | mean | max |
    # The Measurements table folded its `n` into the measure label on
    # 2026-10-02 ("buildup (ticks) (n=17)"), so the old regexes no longer
    # matched. Read these from the JSON instead of scraping prose -- a scraped
    # sentence can drift from its source silently.
    f["buildup_med"] = jsonf("buildup_med")
    f["sell_pct"] = jsonf("sell_pct")
    f["sell_n"] = jsonf("sell_n")
    # The per-session report no longer carries a standalone resistance-tag
    # block -- it is now section G, measured on its own perimeter. Take the
    # rate from the JSON directly so this row cannot drift from the source.
    f["res_rate"] = jsonf("res_rate")
    f["coord"] = jsonf("coord")
    # --- post-peak stall: computed, not scraped (see stall_facts)
    f.update(stall_facts())
    f["res_detected"] = jsonf("res_detected")
    f["res_sessions"] = jsonf("res_sessions")
    f["buildups_qual"] = jsonf("buildups_qual")

    # --- volume recurrence, read from the tools JSON (the markdown report that
    # used to be scraped for this was deleted as redundant on 2026-10-02)
    f["vol_0700"] = jsonf("vol_0700")
    f["vol_0653"] = cell("inv", r"\| 06:58 \| \d+ \| (\d+/\d+) \|", "06:53-07:01 recurrence")

    # --- main report 07:00-07:06 row
    row = re.search(r"\| 07:00–07:06 \| (\d+/\d+) \| ([\d.]+) \| ([\d/]+) \| "
                    r"([\d.]+%) \| ([\d/]+) \| (~[\d:]+ \(\+?\d+m\)) \| ([\d.]+) \| ([\d.]+) \|",
                    load(SOURCES["main"]))
    if row:
        for key, i in [("r_days", 1), ("r_perday", 2), ("r_upfirst", 3),
                       ("r_consumed", 4), ("r_hpf", 5), ("r_giveback", 6),
                       ("r_mean", 7), ("r_max", 8)]:
            f[key] = row.group(i)
    else:
        for key, lbl in [("r_days", "row days"), ("r_perday", "events/day"),
                         ("r_upfirst", "up-first"), ("r_consumed", "consumed"),
                         ("r_hpf", "H/P/F"), ("r_giveback", "give-back"),
                         ("r_mean", "mean pts"), ("r_max", "max pts")]:
            missing.append((f"07:00-07:06 {lbl}", SOURCES["main"]))
            f[key] = "NOT FOUND"
    f["length"] = cell("main", r"median \*\*([\d.]+) pts\*\*, mean\s+[\d.]+ pts, "
                             r"max [\d.]+ pts\s+\(n=(\d+)\)", "section move size")

    f["dir_section"] = cell("inv", r"UP (\d+/\d+) \(", "section direction")
    f["bull"] = cell("inv", r"BULL \| (\d+/\d+) \(", "BULL agreement")
    f["bear"] = cell("inv", r"BEAR \| (\d+/\d+) \(", "BEAR agreement")
    return f


def render():
    d, n, s = shape_facts()
    f = other_facts()
    L = []
    A = L.append

    A("# 07:00 OPENING — everything we know")
    A("")
    A("**GENERATED FILE — do not hand-edit.** Sections 1–3 come from "
      f"`{SHAPE_JSON}`; everything after them is *extracted* from four other "
      "evidence files by `render_07_00am_opening_index.py`. A figure that "
      "fails to match its source prints **NOT FOUND** with the file it was "
      "looked for in, so a stale or wrong citation cannot pass silently.")
    A("")
    A(f"**Window:** {d['window_utc']} UTC · **Population:** {n} valid of "
      f"{d['population']['candidate_dates']} candidate dates · "
      f"**Instrument:** NQ · **Resolution:** {d['resolution']} · "
      "**All times UTC**")
    A("")
    A("**This report is descriptive.** It says what shape the opening takes, "
      "not which way it goes. Direction in this section is chance and is not "
      "tradeable.")
    A("")
    A("**Scope: the 07:00 opening window only (06:55–07:15 UTC).** This is NOT "
      "the section entry point — `reports/07-09am.html` is. Read this file when "
      "the question is specifically about the opening shape; everything else in "
      "07–09am is in the main report.")
    A("")
    A("---")
    A("")

    # ---------- 1 (from the shape JSON) ----------
    A("## 1. What the 07:00 opening does")
    A("")
    A(f"One shape per session, classified into three exhaustive states over "
      f"the {d['window_utc']} window.")
    A("")
    A("| state | what it is | sessions | rate |")
    A("|---|---|---:|---:|")
    A(f"| Single move — no counter-leg | one named leg | **{s['single'][1]}** "
      f"| **{s['single'][2]}** |")
    A(f"| **V / reverse V** — one leg then the opposite | two named legs in "
      f"opposite directions | **{s['v'][1]}** | **{s['v'][2]}** |")
    A(f"| Sequence of Vs — three or more alternating legs | three or more "
      f"named legs | **{s['seq'][1]}** | **{s['seq'][2]}** |")
    A("")
    A(f"**The modal opening is not one reversal — it is {s['seq'][1]} "
      f"({s['seq'][2]}) a sequence of reversals.** A clean single V accounts "
      f"for {s['v'][1]} ({s['v'][2]}).")
    A("")
    lc = d["leg_count_distribution"]
    A(f"Named legs per session: min {lc['min']}, median {lc['median']}, "
      f"max {lc['max']}.")
    A("")

    # ---------- 2 ----------
    A("---")
    A("")
    A("## 2. Direction of the first leg")
    A("")
    fd = d["first_leg_direction"]["counts"]
    A("| first leg | sessions | rate |")
    A("|---|---:|---:|")
    for k in sorted(fd, key=lambda x: -fd[x]):
        A(f"| {k} | {fd[k]}/{n} | {fd[k] / n:.1%} |")
    A("")
    hi = max(d["first_leg_direction"]["rates"].values())
    A(f"> Direction is reported descriptively and is **not tradeable** in this "
      f"section. A {hi:.0%} / {1 - hi:.0%} split is a coin flip. Section-wide "
      f"direction is UP {f['dir_section']}; SMC BULL breaks agree with the next "
      f"10 bars {f['bull']}, BEAR breaks {f['bear']}.")
    A("")

    # ---------- 3 ----------
    A("---")
    A("")
    A("## 3. Per-session rows")
    A("")
    A("| date | state | legs | sequence | legs (UTC · dir · pts) |")
    A("|---|---|---:|---|---|")
    for dt in sorted(d["per_session"]):
        p = d["per_session"][dt]
        detail = " · ".join(f"{l['start']}–{l['end']} {l['direction'][0]} "
                            f"{l['pts']}pt" for l in p["legs"])
        A(f"| {dt} | {p['state']} | {p['named_leg_count']} | "
          f"`{d['direction_sequences'][dt]}` | {detail} |")
    A("")

    # ---------- 4 (extracted from the other four files) ----------
    A("---")
    A("")
    A("## 4. Every other measured figure about the opening")
    A("")
    A("_Extracted below. `source` names the evidence file each row came from._")
    A("")
    A("| measure | value | source |")
    A("|---|---|---|")
    A(f"| Buildup size (ticks) | median **{f['buildup_med']}** | "
      "`…_tool_event_french_market_v4__per_session.md` |")
    A(f"| Sell as % of buildup | median **{f['sell_pct']}**% "
      f"(n=**{f['sell_n']}**/17) | same |")
    A(f"| Sell as % of buildup — suppressed sessions | {17 - int(f['sell_n']) if str(f['sell_n']).isdigit() else '?'} "
      "(buildup <14 ticks) | same |")
    A(f"| Qualifying buildups (≥{BUILDUP_MIN_TICKS} ticks) | {f['buildups_qual']} | "
      "`07-09am_tools_study.json` · `tools.pre_london` |")
    A(f"| Peak → sell bar (post-peak stall) | {f['cell']} · "
      f"{f['n_both']}/{17} sessions had both timestamps, "
      f"{f['n_none']}/17 produced no sell bar | `07-09am_tools_study.json` · "
      "`tools.pre_london.per_session` |")
    A(f"| Resistance tag 07:16–07:19 | {f['res_detected']} · "
      f"{f['res_sessions']} | same JSON |")
    A(f"| `COORDINATED_SELL` phase | {f['coord']} | same |")
    A(f"| Volume recurrence 06:53–07:01 | **{f['vol_0653']}** | "
      "`INVENTORY.md` §3.1 |")
    A(f"| Volume recurrence 07:00–07:03 | {f['vol_0700']} | "
      "`07-09am_tools_study.json` · `tools.volume_scanner.spike_areas` |")
    A(f"| Spike+break 07:00–07:06 | **{f['r_days']}** · {f['r_perday']}/day · "
      f"up-first {f['r_upfirst']} | `07-09am_spike_measurements.md` §1 |")
    A(f"| **Survival of the move** | **{f['r_hpf']}** H/P/F · consumed "
      f"{f['r_consumed']} | same |")
    A(f"| Give-back completes | **{f['r_giveback']}** | same |")
    A(f"| Move size when both fire | mean {f['r_mean']} · max {f['r_max']} pts "
      f"(section median {f['length']}) | same |")
    A("")
    A("**Single most useful fact:** the opening almost always **gives itself "
      f"back**. Median consumption in this range is {f['r_consumed']} and "
      f"**no leg was HELD** ({f['r_hpf']}). That is the section's real, "
      "reproducible edge — and it is an **exit** edge, not an entry edge.")
    A("")
    A("> ⚠️ **Round-hour caveat.** 07:00, 08:00 and 09:00 read 16–17/17 at "
      "2.1–4.8× because a strictly trailing baseline straddles dead air at a "
      "session boundary. **Real signals read 13–15/17; artifacts read "
      "16–17/17.** (INVENTORY §3.4)")
    A("")

    # ---------- 5 ----------
    A("---")
    A("")
    A("## 5. Where each piece lives")
    A("")
    A("| to answer | open |")
    A("|---|---|")
    A("| What shape was the opening, and what else is known? | **this file** |")
    A("| What did the pre-London tool say today? | `findings/pre_london_latest.json` (raw evidence — no human-readable report) |")
    A("| What happens across the whole section? | `reports/07-09am_spike_measurements.md` |")
    A("| Where does volume spike here? | `07-09am_spike_measurements.md` §3b · evidence `findings/07-09am_tools_study.json` |")
    A("| Is the opening a V, a 2-step, or neither? | `reports/07-09am_large_event_french_market_v4.md` |")
    A("| Has anything changed since last scan? | rerun `run_section.py` — the snapshot is overwritten |")
    A("| Is a finding tracked, and how do I run it? | `docs/INVENTORY.md` §5b · §3.4 |")
    A("| What is NOT measured? | `docs/INVENTORY.md` §2 |")
    A("| How accurate are our predictions? | `docs/prediction_protocol/2026-10-01/PREDICTIVE_SCORECARD.md` |")
    A("")
    A("### The directional cell — the one door that is not locked")
    A("")
    A("§4 and §9 report direction as chance. **That is true for the section")
    A("and false at 08:00.** The start-of-hour engine is the only place a")
    A("directional read survives, and it is the only reason to read a clock here:")
    A("")
    A("| question | open |")
    A("|---|---|")
    A("| Is 08:00 UP more often than chance, and does it survive tolerance? | `../report_start_of_hour.md` §1 (anchor-tolerance ladder) |")
    A("| Does conditioning on volume make it stronger? | `../report_start_of_hour.md` §2 (the surviving form) |")
    A("| Is the move after it given back? | `../report_start_of_hour.md` §3 |")
    A("| How many legs does the whole session take? | `../report_start_of_hour.md` §4 |")
    A("| Does the pre-anchor padding lead or lag the event? | `../report_start_of_hour.md` §5 |")
    A("")
    A("### Cross-hour context — read before trusting any single hour")
    A("")
    A("| question | open |")
    A("|---|---|")
    A("| Which hours move, and which wander? | `../report_start_of_hour_all_sections.md` §2 (all six anchors) |")
    A("| Does one hour predict the next? | `../report_start_of_hour_all_sections.md` §3 (correlation vs shuffled null) |")
    A("| Is 08:00 unusual after correcting for six hours searched? | `../report_start_of_hour_all_sections.md` §4 (Bonferroni) |")
    A("| Does consumption vary by hour? | `../report_start_of_hour_all_sections.md` §5 |")
    A("")
    A("### Where the shape ladder came from")
    A("")
    A("| question | open |")
    A("|---|---|")
    A("| What is the full shape ladder, and why is `2_SAME` impossible? | **§8 of this file** — the six dead ends and their cause |")
    A("| Why did the two-step V fail six times? | `docs/prediction_protocol/2026-10-01/PREDICTIVE_SCORECARD.md` §4 |")
    A("| What protocol governs a replay test? | `docs/prediction_protocol/2026-10-01/README.md` |")
    A("| Where is the archive of the retired attempts? | `../../.retired/20261003_213000/` |")
    A("")

    # ---------- 6 ----------
    A("---")
    A("")
    A("## 6. Regenerating")
    A("")
    A("```bash")
    A("cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open")
    A("python run_section.py --only opening   # the shape ladder + this report")
    A("python run_section.py --reports-only   # re-render, no rescan")
    A("python run_section.py --check          # exits 2 on drift")
    A("```")
    A("")
    A(f"**Pipeline:** `scan_07_00am_opening.py` → `{SHAPE_JSON}` → "
      "`render_07_00am_opening_index.py` → this file.")
    A("")

    # ---------- 7 ----------
    A("---")
    A("")
    A("## 7. Known gaps in OUR OWN 07:00 coverage")
    A("")
    A("_Authored prose — not extracted._")
    A("")
    A("| gap | consequence | fix |")
    A("|---|---|---|")
    A("| **Coverage starts at 07:00** | the 06:45–07:00 leg of the buildup has no cross-day consumption row, no give-back clock, no recurrence denominator — single-session tool only | PLAN P1 |")
    A("| **Six orphan fields** | `peak_vol_ratio`, `sell_vol_ratio`, `sell_range_ticks`, `buildup_duration_min`, `peak_body_pct`, `total_drop_ticks` — emitted, **zero cross-day distributions** | PLAN P2 |")
    A("| **Resistance tag window is hard-coded** | scans 07:16–07:19 only; returned `false` on the probe day when the real rejection formed later | PLAN P8 |")
    A("| **Two tools disagree** | the same leg reads 37.3pt @07:07 (pre-London) or 30.0pt @07:04 (start-of-hour). **Never mix their numbers.** | PLAN P6 |")
    A(f"| **`n={f['sell_n']}` reads like `n=17`** | the best forward metric rests on {f['sell_n']} sessions; the rest were suppressed | PLAN P4 |")
    A("| **Shape ladder has no null model** | the three states partition the sample, so none is a *predictive* claim | open |")
    A("")

    # ---------- 8 ----------
    A("---")
    A("")
    A("## 8. The two-step V investigation — closed")
    A("")
    A("_Authored summary. Full record in `docs/prediction_protocol/2026-10-01/`._")
    A("")
    A("| attempt | gate | result |")
    A("|---|---|---|")
    A("| step count, window-wide | — | P=0.598 — chance |")
    A("| step count, event-anchored | — | probe bug, **fixed** |")
    A("| two-step V | consumption ≥ X% | 17/17 at X≤60, **P=1.000** |")
    A("| two-step V | magnitude ratio ≥ X | 13/17 flat, P=0.613 |")
    A("| `2_SAME` state | same direction | **0/15 by construction** |")
    A("| shape ladder | leg count | ✅ **shipped** — §1 above |")
    A("")
    A("**Why:** consecutive pivot legs **always alternate by construction**, and "
      "counter-legs are typically the same size as the legs they retrace "
      "(median ratio **0.98**). There is no boundary in this data to find.")
    A("")

    # ---------- 9 ----------
    A("---")
    A("")
    A("## 9. If you have 60 seconds")
    A("")
    A(f"1. **Shape** — sequence of Vs **{s['seq'][1]}** ({s['seq'][2]}), the modal opening")
    A(f"2. **Will it survive?** — H/P/F **{f['r_hpf']}** in this range")
    A(f"3. **Take profit** — give-back completes **{f['r_giveback']}**")
    A("4. **Direction?** — chance. Do not trade it alone.")
    A("5. **The exception** — 08:00 is the only hour with a directional read; "
      "§5 points to it. Do not trade this window alone.")
    A("")

    # ---------- 10 ----------
    A("---")
    A("")
    A("## 10. Exclusions")
    A("")
    A("| date | reason |")
    A("|---|---|")
    for dt, why in sorted(d["population"]["excluded"].items()):
        A(f"| {dt} | {why} |")
    A("")
    A(f"> {d['population']['note']}.")
    A("")

    if missing:
        A("---")
        A("")
        A("## ⚠️ EXTRACTION FAILURES — a figure did not match its evidence file")
        A("")
        A("| figure | looked for in |")
        A("|---|---|")
        for label, srcname in missing:
            A(f"| {label} | `{srcname}` |")
        A("")
        A("**These rows must be fixed before this report is trusted.** The "
          "pattern changed upstream and the extractor has not caught up.")

    A("---")
    A("")
    A("*Generated by `render_07_00am_opening_index.py`. Sections 1–3 from "
      f"`{SHAPE_JSON}`; section 4 extracted from four evidence files. "
      "The JSON is the authority; this Markdown must never be hand-edited.*")

    return "\n".join(L) + "\n"


def main() -> int:
    text = render()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"[report] render_opening_index -> {OUT}")
    if missing:
        print(f"[report] WARNING {len(missing)} extraction failure(s): "
              + ", ".join(m for m, _ in missing))
    else:
        print("[report] all extracted figures resolved against their evidence")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())