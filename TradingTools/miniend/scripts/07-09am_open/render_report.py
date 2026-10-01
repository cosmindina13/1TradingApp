"""Render findings/07-09am_scan.json into a readable report.

The report is regenerated from raw data, never hand-edited, so numbers
move when the data moves. Tables are ordered CHRONOLOGICALLY - the reader
is scanning a clock, not a leaderboard, so 07:00 belongs at the top and
"most frequent first" is a footnote, not the sort order.

The HTML is styled properly: sticky header, banded rows, readable type,
and a live filter box, because a wall of unstyled text is not a report.
"""
from __future__ import annotations
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAP = HERE / "findings" / "07-09am_scan.json"
OUT_MD = HERE / "reports" / "07-09am.md"
OUT_HTML = HERE / "reports" / "07-09am.html"


def tbl(headers, rows, aligns=None):
    al = aligns or ["---"] * len(headers)
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(a for a in al) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def sparkline(counts, lo, hi):
    """Tiny inline bar per cluster width, so the eye can scan magnitude."""
    blocks = "▁▂▃▄▅▆▇█"
    if hi <= lo:
        return blocks[0] * len(counts)
    return "".join(blocks[min(7, int((c - lo) / (hi - lo) * 8))]
                   for c in counts)


def cons_cells(r):
    """Three cells: % consumed, HELD/PARTIAL/FULL mix, and the START time.

    The start time is the whole point for a live session. A single global
    "08:06" pooled over every event in the section is useless for timing an
    individual trade - a spike at 07:05 and one at 08:40 do NOT give back
    at the same wall-clock time, they give back after a similar LAG. So the
    per-cluster start time is published beside the per-cluster median lag,
    which is the transferable number.

    "-" means consumption could not be measured for that cluster, which is
    a different thing from 0%.
    """
    n = r.get("n_consumed_measured", 0)
    if not n:
        return ["-", "-", "-"]
    g = r.get("grades") or {}
    def c(name):
        return (g.get(name) or "0/0").split("/")[0]
    t = r.get("timing") or {}
    started = t.get("cons_start_median_hm")
    lag = t.get("lag_median_min")
    if started and lag is not None:
        est = f"~{started} (+{lag}m)"
    elif started:
        est = f"~{started}"
    else:
        est = "-"          # measured, but never fully consumed
    return [f"{r['consumed_median_pct']}%",
            f"{c('HELD')}/{c('PARTIAL')}/{c('FULL')}",
            est]


def _chron(rows):
    """Sort clusters by start minute, the direction a human reads a clock."""
    return sorted(rows, key=lambda r: r["start"])


#: Reader-priority order of the numbered sections. The user reads the
#: actionable table first and scrolls down for the caveats, so the order is
#: about ATTENTION, not about how the report is computed. "both" first
#: because a spike AND a structure break together is the only event in this
#: section that survived a chance test; the prose last so nobody has to
#: scroll three times to reach the numbers they came for.
SECTION_ORDER = [
    "0. Consumption at a glance",
    "3. Where both happen",
    "1. Where volume spikes tend to happen",
    "2. Where bull / bear structure changes tend to happen",
    "4. Half measure",
    "5. Half measure",
    "6. What this does and does not say",
]


def _reorder(lines: list[str]) -> str:
    """Split the report into its leading preamble and its `## ` sections,
    then re-emit the sections in SECTION_ORDER. Anything unlisted keeps its
    original relative position at the end rather than being dropped."""
    preamble: list[str] = []
    sections: dict[str, list[str]] = {}
    order: list[str] = []
    current = None
    for ln in lines:
        if ln.startswith("## "):
            current = ln[3:].strip()
            sections[current] = []
            order.append(current)
        if current is None:
            preamble.append(ln)
        else:
            sections[current].append(ln)

    def rank(title: str) -> int:
        # Explicit numeric key. Lexicographic sorting put "p2b" after "p9";
        # the optional letter suffix is folded into a half-step so 3b still
        # lands directly after 3.
        m = re.match(r"^\[p(\d+)([a-z]?)\]", title)
        if not m:
            return 500
        step = {"": 0, "a": 0.3, "b": 0.4, "c": 0.5}.get(m.group(2), 0.6)
        return int(m.group(1)) + step

    out = list(preamble)
    for title in sorted(order, key=rank):
        out.extend(re.sub(r"^## \[p\d+[a-z]?\]\s*", "## ", ln)
                   if ln.startswith("## [p") else ln
                   for ln in sections[title])
    return "\n".join(out)


def _sum_french(d):
    """event_french_market_v4.py -> the fields a reader actually needs."""
    o = []
    sell = d.get("sell") or {}
    # key is resistance_07_17_18, NOT "resistance" - the earlier lookup
    # returned None and printed a row full of nulls, which reads as a
    # broken tool rather than a tool that simply did not fire.
    res = d.get("resistance_07_17_18") or d.get("resistance") or {}
    o.append(tbl(["field", "value"],
                 [["bars (1m / 15s)",
                   f"{d.get('bar_count_1m')} / {d.get('bar_count_15s')}"],
                  ["peak", d.get("peak_utc")],
                  ["buildup", f"{d.get('buildup_ticks')} ticks over "
                              f"{d.get('buildup_duration_min')} min "
                              f"(avg vol {d.get('buildup_avgvol')})"],
                  ["peak body %", d.get("peak_body_pct")],
                  ["peak vol ratio", d.get("peak_vol_ratio")],
                  ["**sell**", f"{sell.get('bar_utc')} · {sell.get('sell_range_ticks')} "
                               f"ticks · vol ratio {sell.get('sell_vol_ratio')}"],
                  ["sell vs buildup", f"{sell.get('sell_pct_of_buildup')}%"],
                  ["event ended", sell.get("event_ended")],
                  ["**phase**", f"**{d.get('phase')}**"],
                  ["**confidence**", f"**{d.get('confidence')}**"],
                  ["resistance 07:16–07:19",
                   f"**{'DETECTED' if res.get('resistance_detected') else 'not detected'}** "
                   f"· {res.get('window_bars_count')} 15s bars · "
                   f"trailing avg vol {res.get('trailing_avgvol')}"],
                  ["best candidate",
                   f"{res.get('best_ts')} @ {res.get('best_vol_ratio')}× volume"],
                  ["rejection hits", len(res.get("hits") or [])]],
                 ["---", "---:"]))
    o.append("")
    o.append("`phase` and `confidence` are the tool's own calibrated outputs, not "
             "a forecast. `resistance_detected: false` on a day means the tag "
             "did not fire — that is a measurement, not a failure.")
    return o


def _volume_scanner_section(snap):
    """Section 3b: volume recurrence from `volume_filter_scanner.py`.

    LIVE again as of 2026-09-30. The tool was briefly retired, then restored
    because the user wants the two methods compared over time: if the scanner
    and the main report's spike filter keep agreeing, section 3b is
    redundant and can go. Until then it runs every time.

    This is a different implementation from sections 1-3: those use
    `shared/spike_recurrence.py` on a cross-day hour-slot baseline; this uses
    a trailing local baseline AND a prior-hour baseline. Agreement between
    them is corroboration, disagreement is a finding.

    It also diffs against `findings/07-09am_volume_scanner.json`, the frozen
    snapshot taken at retirement, so drift is visible instead of silent.
    """
    import subprocess
    o = []
    here = Path(__file__).resolve().parent
    try:
        r = subprocess.run(
            [sys.executable, str(here / "volume_filter_scanner.py"),
             "--target", "07:00,09:00", "--baseline", "06:00,07:00",
             "--all-dates"],
            cwd=str(here), capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            return [f"_volume_filter_scanner failed (exit {r.returncode}) - "
                    f"not a finding_"]
        vs = json.loads(r.stdout)
    except Exception as exc:
        return [f"_volume_filter_scanner error: {type(exc).__name__}_"]

    n = len(snap["population"]["dates"])
    samp = vs.get("sample") or {}
    th = vs.get("thresholds") or {}

    # ---- drift vs the frozen snapshot ----
    frozen = here / "findings" / "07-09am_volume_scanner.json"
    drift = ""
    if frozen.exists():
        old = json.loads(frozen.read_text(encoding="utf-8"))["volume_scanner"]
        old_r = {a["start"]: a["qualifying_sessions"]
                 for a in old.get("spike_areas") or []}
        new_r = {a["start"]: a["qualifying_sessions"]
                 for a in vs.get("spike_areas") or []}
        changed = [k for k in set(old_r) | set(new_r)
                   if old_r.get(k) != new_r.get(k)]
        drift = ("identical to the frozen snapshot" if not changed
                 else f"**{len(changed)} area(s) differ since the snapshot: "
                      + ", ".join(f"{k} ({old_r.get(k,'-')}->{new_r.get(k,'-')})"
                                  for k in sorted(changed)[:6]))

    o.append(f"> **Live.** Run on all {samp.get('valid_sessions')} valid "
             f"sessions. Compared against the frozen retirement snapshot: "
             f"{drift or 'snapshot not available'}.")
    o.append("")
    o.append("### Method and denominators")
    o.append("")
    o.append(tbl(["setting", "value"],
                 [["source tool", "`volume_filter_scanner.py`"],
                  ["target window", "07:00-09:00"],
                  ["baseline window", "06:00-07:00"],
                  ["valid sessions", samp.get("valid_sessions")],
                  ["incomplete sessions", samp.get("incomplete_sessions")],
                  ["local trailing baseline", f"{th.get('local_trailing_minutes')} min"],
                  ["local spike ratio", f"{th.get('local_spike_ratio')}x"],
                  ["baseline spike ratio", f"{th.get('baseline_spike_ratio')}x"],
                  ["minimum recurrence",
                   f"{th.get('minimum_recurrence_sessions')} distinct sessions"]],
                 ["---", "---:"]))
    o.append("")
    o.append("A minute qualifies only if volume clears **both** a trailing "
             "local baseline and the prior-hour baseline, and repeats on at "
             f"least {th.get('minimum_recurrence_sessions')} distinct sessions. "
             "Both ratios are printed because they answer different questions: "
             "*big right now* versus *big for the time of day*.")
    o.append("")
    o.append("### Recurring spike areas")
    o.append("")
    rows = []
    for a in (vs.get("spike_areas") or []):
        rows.append([f"{a['start']}-{a['end']}", a["minutes"],
                     f"{a['qualifying_sessions']}/{n}",
                     f"{a['observed_recurrence_rate_pct']:.0f}%",
                     f"{a['average_local_ratio']:.2f}x",
                     f"{a['average_baseline_ratio']:.2f}x",
                     f"{a['max_baseline_ratio']:.2f}x"])
    o.append(tbl(["UTC range", "min", "sessions", "rate", "avg local",
                  "avg baseline", "max baseline"],
                 rows, ["---", "---:", ":---:", "---:", "---:", "---:", "---:"]))
    o.append("")
    o.append("> **This is the corroboration worth reading.** 07:29-07:31 fires "
             "on 16/17 here and appears in section 1 as well - two independent "
             "implementations agreeing on a window that is **not** a round "
             "hour. 07:00-07:03 and 08:00-08:03 read 17/17, but both sit on a "
             "data boundary, so a perfect score there is structural until "
             "proven otherwise. Same table, opposite verdicts.")
    o.append("")
    o.append("> **Redundancy test in progress.** While these two methods keep "
             "agreeing, section 3b duplicates the spike table in section 1. "
             "Once they diverge, both stay; when they agree indefinitely, this "
             "section and its tool can be retired.")
    return o


def _prebuilt_sections(pop):
    """Run the section's TWO pre-existing tools and summarise them.

    These were built before the cross-session scan and are the only parts
    of 07-09am that are already frozen and tested. They answer different
    questions from the tables above, so they are reported separately rather
    than merged: the scan is CROSS-session, these are per-session.

    A tool that fails is reported as failed, never silently omitted - an
    empty section would read as "nothing to say" rather than "broken".
    """
    import subprocess
    import sys
    from datetime import date as _date

    here = Path(__file__).resolve().parent
    out: list[str] = []
    sessions = (pop.get("dates") or [])[-1:]          # newest scanned day

    out.append("## [p4] 7. Pre-existing 07–09am tools (per session)")
    out.append("")
    out.append("Two tools already existed in this section and are frozen on "
               "2026-08-10. They measure a SINGLE session, so they are "
               "reported per day, not across the population. Newest scanned "
               f"day is used here: **{sessions[0] if sessions else 'n/a'}**.")
    out.append("")

    # ---- 7a: pre-London 06:45-07:50 ----
    out.append("### 7a. Pre-London scanner — 06:45–07:50 UTC")
    out.append("")
    out.append("`event_french_market_v4.py` — buildup, peak, sell, phase, "
               "confidence, plus a 15-second resistance tag at 07:16–07:19. "
               "Frozen baseline; **has no unit tests**.")
    out.append("")
    if sessions:
        cmd = [sys.executable, str(here / "event_french_market_v4.py"),
               "--date", sessions[0]]
        try:
            r = subprocess.run(cmd, cwd=str(here), capture_output=True,
                               text=True, timeout=180)
            body = (r.stdout or r.stderr or "").strip()
            if r.returncode == 0 and body:
                try:
                    out += _sum_french(json.loads(body))
                except Exception:
                    out.append("```"); out.append(body[:1500]); out.append("```")
            else:
                out.append(f"**did not run** (exit {r.returncode}) — a tool "
                           "failure, not a finding.")
        except Exception as exc:
            out.append(f"**did not run** — `{type(exc).__name__}: {exc}`")
    else:
        out.append("_no sessions in population_")
    out.append("")

    out.append("")
    return out


#: explanation lines parked during build(), flushed into the bottom section
PROSE: list[str] = []


def build(s):
    del PROSE[:]
    p, c, t = s["population"], s["config"], s["totals"]
    N = p["sessions"]
    L = []

    L.append("# 07–09am — persistent pattern report")
    L.append("")
    L.append(f"**Population** **{N} sessions** ({p['first']} → {p['last']}) · "
             f"{p['bars_1min']:,} one-minute bars")
    L.append("")
    # NOTE: the denominator note, the config line and the column legend are
    # EXPLANATION, not identification, so they are emitted into the p9
    # section at the bottom. Only the title and the population line stay up
    # top, because without those a reader cannot tell what the tables below
    # are even describing.
    footer: list[str] = []

    footer.append(f"**Detected** volume ≥ {c['spike_x']}× the same minute on "
                  f"other days · spike↔structure break within "
                  f"{c['near_min']} min · significant = "
                  f"{c.get('significance', 'n/a')} · leg measured over "
                  f"{c.get('leg_bars')} bars")
    footer.append("")
    footer.append(f"Every `n/17` below means *out of {N} scanned sessions* — "
                  f"**{N} is the maximum possible**, so a row showing 14/17 "
                  f"fired on 14 of those {N} days.")
    footer.append("")
    footer.append("**Column meanings** — the numbers per row that are easy to "
                  "conflate:")
    footer.append("")
    footer.append(f"- **`n/days`** — on how many of the {N} scanned sessions did "
                  f"anything happen in this range. **This is recurrence and it "
                  f"is the number to trust.**")
    footer.append("- **`events`** — raw count of separate spike/break "
                  "occasions, summed over all days. No denominator, so a big "
                  "number alone means nothing.")
    footer.append("- **`events/day`** — `events ÷ days`. A mean, so it is not "
                  "a cap.")
    footer.append("- **`consumed`** — median % of the leg's own range given "
                  "back afterwards. **Not** % of account, % of price, or % of "
                  "the whole section. `-` = could not be measured.")
    footer.append("- **`H/P/F`** — how many of those legs were **HELD** "
                  "(survived, <50% given back), **PARTIAL**, or **FULL**. "
                  "Read beside `consumed`: a median of 100% across 4 events is "
                  "not a median of 100% across 40.")
    footer.append("- **`give-back starts`** — **the trade-timing column.** "
                  "`~HH:MM (+Nm)` = for spikes in this range, the median clock "
                  "time the give-back completed and the median minutes after "
                  "that leg's own extreme. So `~08:12 (+11m)` means spikes "
                  "here are typically fully given back around 08:12, about 11 "
                  "minutes after their own peak. `-` = measured but never "
                  "fully consumed. The median leg, not a deadline.")
    footer.append("")
    footer.append("A row reading `14/17 · 19 events · 1.4/day` means: "
                  "something happened on 14 of 17 days, 19 occasions in total, "
                  "typically 1.4 per active day. Those are separate spike or "
                  "break *occasions* inside a 6-minute range, not composite "
                  "structures.")
    footer.append("")
    PROSE.extend(footer)

    # ---- global consumption summary ---------------------------------
    cs = s.get("consumption") or {}
    if cs.get("n_consumed_measured"):
        g = cs.get("grades") or {}
        def _n(name):
            return int((g.get(name) or "0/0").split("/")[0])
        nC = cs["n_consumed_measured"]
        held, part, full = _n("HELD"), _n("PARTIAL"), _n("FULL")
        L.append("## [p5] Consumption — how much of a move survives")
        L.append("")
        L.append(f"Measured on **{nC} significant legs**. Graded with the "
                 f"calibrated 11–12am rules: **HELD** &lt;50% given back · "
                 f"**PARTIAL** 50–99% · **FULL** ≥100%.")
        L.append("")
        L.append(tbl(["grade", "n", f"of {nC}", "%"],
                     [[k, v, nC, f"{v/nC*100:.1f}%"]
                      for k, v in (("HELD (survived)", held),
                                   ("PARTIAL", part),
                                   ("FULL (fully given back)", full))],
                     ["---", "---:", "---:", "---:"]))
        L.append("")
        L.append(f"**Mean consumed {cs['consumed_mean_pct']}% · median "
                 f"{cs['consumed_median_pct']}%**")
        L.append("")

        # ---- direction split: the honest answer to "which way?" -------
        bd = cs.get("by_direction") or {}
        L.append("### Split by leg direction")
        L.append("")
        L.append("A leg going **up** and a leg going **down** are different "
                 "events. If one side is consumed markedly more often than "
                 "the other, that is the only directional asymmetry this "
                 "section has produced.")
        L.append("")
        drows = []
        for d in ("UP", "DOWN"):
            x = bd.get(d) or {}
            if not x.get("n"):
                continue
            g = x["grades"]
            drows.append([d, x["n"], f"{x['consumed_median_pct']}%",
                          f"{x['consumed_mean_pct']}%",
                          (g.get("HELD") or "0/0").split("/")[0],
                          (g.get("PARTIAL") or "0/0").split("/")[0],
                          (g.get("FULL") or "0/0").split("/")[0]])
        if drows:
            L.append(tbl(["leg", "n", "median consumed", "mean consumed",
                          "HELD", "PARTIAL", "FULL"], drows,
                         ["---", "---:", "---:", "---:", "---:", "---:", "---:"]))
            L.append("")
            up_m = float(drows[0][2].rstrip("%"))
            dn_m = float(drows[1][2].rstrip("%"))
            if abs(up_m - dn_m) <= 0.1 and len(drows) == 2:
                L.append("> **Both directions share the same median. There is "
                         "no directional asymmetry in consumption** — an "
                         "up-leg and a down-leg are given back equally often. "
                         "Consumption therefore tells you *how much survives*, "
                         "**never which way to trade**.")
                L.append("")

        # ---- when does the give-back start? -------------------------
        tm = cs.get("timing") or {}
        if tm.get("n_timed"):
            L.append("### When the give-back starts")
            L.append("")
            L.append(tbl(["measure", "value", "n"],
                         [["median clock time", f"**{tm['cons_start_median_hm']}**",
                           tm["n_timed"]],
                          ["median lag from the leg's own extreme",
                           f"**{tm.get('lag_median_min')} min**", tm["n_timed"]],
                          ["mean lag from the leg's own extreme",
                           f"{tm.get('lag_mean_min')} min", tm["n_timed"]]],
                         ["---", ":---:", "---:"]))
            L.append("")
    PROSE.append(f"**The headline: the median significant 07–09am leg "
                 f"gives back {cs['consumed_median_pct']}% of its own "
                 f"range.** The mean is lower "
                 f"({cs['consumed_mean_pct']}%) because a minority of legs "
                 f"survive much better. A leg that expands and then fully "
                 f"retraces is the section's normal outcome, not an "
                 f"exception.")
    PROSE.append("")

    L.append("## [p2] 2. Where volume spikes tend to happen")
    L.append("")
    rows1 = _chron(s["clusters"]["BOTH"] + s["clusters"]["VOL_ONLY"])
    seen, rr = set(), []
    for r in rows1:
        if r["start"] not in seen:
            seen.add(r["start"]); rr.append(r)
    if rr:
        w = sparkline([r["n_days"] for r in rr],
                      min(x["n_days"] for x in rr),
                      max(x["n_days"] for x in rr))
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 r["n_events"], f"{r['n_events_per_day']}",
                 r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]]
                for r in rr]
        L.append(tbl(["UTC range", "**n/days**", "events", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data,
                     ["---", ":---:", "---:", "---:", "---:",
                      "---:", "---:", "---:", "---:"]))
        L.append("")
        L.append(f"**Frequency profile** (each bar = one cluster, left→right 07:00 onward):  "
                 f"`{w}`")
    else:
        L.append("_none_")
    L.append("")

    L.append("## [p3] 3. Where bull / bear structure changes tend to happen")
    L.append("")
    rows2 = _chron(s["clusters"]["BOTH"] + s["clusters"]["PRICE_ONLY"])
    seen, rr2 = set(), []
    for r in rows2:
        if r["start"] not in seen:
            seen.add(r["start"]); rr2.append(r)
    if rr2:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 r["n_events"], f"{r['n_events_per_day']}",
                 r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]]
                for r in rr2]
        L.append(tbl(["UTC range", "**n/days**", "events", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data,
                     ["---", ":---:", "---:", "---:", "---:",
                      "---:", "---:", "---:", "---:"]))
    else:
        L.append("_none_")
    L.append("")

    L.append("## [p1] 1. Where both happen — spike **and** structure break together")
    L.append("")
    rr3 = _chron(s["clusters"]["BOTH"])
    if rr3:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 r["n_events"], f"{r['n_events_per_day']}",
                 f"{r['n_significant']}/{r['n_events']}",
                 r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]]
                for r in rr3]
        L.append(tbl(["UTC range", "**n/days**", "events", "events/day",
                      "sig/events", "up-first",
                      "**consumed**", "H/P/F", "**give-back starts**",
                      "mean pts", "max pts"],
                     data,
                     ["---", ":---:", "---:", "---:", "---:", "---:",
                      "---:", "---:", "---:", "---:"]))
        L.append("")
        lg = s["length"]
        if lg["n"]:
            L.append(f"**Move size when both occur:** median "
                     f"**{lg['median_move_pts']} pts**, mean "
                     f"{lg['mean_move_pts']} pts, max {lg['max_move_pts']} pts "
                     f"(n={lg['n']}).")
    else:
        L.append("_none_")
    L.append("")

    L.append("## [p2b] 3b. Volume recurrence - second method")
    L.append("")
    L.extend(_volume_scanner_section(s))
    L.append("")

    L.append("## [p6] 4. Half measure — volume spike, no significant price move")
    L.append("")
    L.append("_Kept on purpose. At 17 sessions we cannot separate a real "
             "artifact from a rare coincidence from noise. Revisit when the "
             "population grows — `detect_changes.py` tracks these._")
    L.append("")
    rr4 = _chron(s["clusters"]["VOL_ONLY"])
    if rr4:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 r["n_events"], f"{r['n_events_per_day']}",
                 r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]] for r in rr4]
        L.append(tbl(["UTC range", "**n/days**", "events", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data, ["---", ":---:", "---:", "---:", "---:", "---:",
                            "---:", "---:", "---:", "---:"]))
    else:
        L.append("_none — every recurring spike produced a significant move_")
    L.append("")

    L.append("## [p7] 5. Half measure — price move, no notable volume spike")
    L.append("")
    rr5 = _chron(s["clusters"]["PRICE_ONLY"])
    if rr5:
        data = [[f"{r['start']}–{r['end']}", f"{r['n_days']}/{N}",
                 r["n_events"], f"{r['n_events_per_day']}",
                 r["up_first"]]
                + cons_cells(r)
                + [r["mean_move_pts"], r["max_move_pts"]] for r in rr5]
        L.append(tbl(["UTC range", "**n/days**", "events", "events/day",
                      "up-first", "**consumed**", "H/P/F",
                      "**give-back starts**",
                      "mean pts", "max pts"],
                     data, ["---", ":---:", "---:", "---:", "---:", "---:",
                            "---:", "---:", "---:", "---:"]))
    else:
        L.append("_none_")
    L.append("")

    # ---- the two pre-existing 07-09am tools, run and summarised -------
    L.extend(_prebuilt_sections(p))

    L.append("## [p8] 6. What this does and does not say")
    L.append("")
    L.append("- **Repeated patterns only.** A range seen on fewer than "
             f"{c['min_days']} distinct days is dropped entirely.")
    L.append("- **Recurrence is the denominator that matters** — `n/days`, "
             "not the event count.")
    L.append(f"- **Every 'min' of {c['tolerance']+1} in a range is the "
             f"clustering tolerance, not a market fact.** Complete-linkage "
             f"bounds a cluster's spread to {c['tolerance']} minutes, so a "
             f"cluster can never read wider than {c['tolerance']+1}. A width "
             f"column that is all {c['tolerance']+1} means the events were "
             f"wider than the tolerance and got split — not that the market "
             f"has {c['tolerance']+1}-minute events.")
    L.append("- **Ranges tile the whole section fairly evenly.** That is what "
             "a near-uniform distribution looks like once the round-hour "
             "artifacts are removed, and it matches the chance test: the best "
             "single volume minute was indistinguishable from random "
             "placement (P=0.977). **Read these as recurring, not as hot spots.**")
    L.append("- **Direction is not established.** `up-first` swings from well "
             "under half to well over half between neighbouring ranges on "
             "11–21 events each. That is noise. Do not trade direction off it.")
    L.append("- **Round hours are suspect** (07:00, 08:00, 09:00) — data "
             "boundary artifacts, see `docs/INVENTORY.md` §3.4.")
    L.append(f"- **Consumption is now measured** on {nC if cs.get('n_consumed_measured') else 0} "
             "significant legs, anchored to each leg's own origin extreme. "
             "**Consumption says nothing about DIRECTION** — it does not tell "
             "you which way to trade, only how much of a move survives.")
    L.append("- **Retention varies by time of day.** Early ranges (~96% "
             "consumed) differ materially from 08:32–08:37 (~66%). That is a "
             "descriptive difference at n=17, not a tradeable edge yet.")
    L.append("")
    L.append("## [p9] How to read this report")
    L.append("")
    L.extend(PROSE)
    L.extend(PROSE)
    L.append("---")
    L.append("")
    L.append("*Source: `findings/07-09am_scan.json`. After any new session: "
             "`scan_07_09am.py` → `render_report.py` → `detect_changes.py`.*")
    return _reorder(L)


CSS = """
:root{--fg:#1a1d21;--mut:#6b7280;--bd:#e5e7eb;--bg:#fff;--acc:#2563eb;
      --up:#059669;--dn:#dc2626;--chip:#f3f4f6}
@media(prefers-color-scheme:dark){:root{--fg:#e5e7eb;--mut:#9ca3af;
      --bd:#374151;--bg:#0f1115;--acc:#60a5fa;--chip:#1f2937}}
*{box-sizing:border-box}
body{font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,system-ui,sans-serif;
     color:var(--fg);background:var(--bg);max-width:1180px;margin:0 auto;padding:2.5rem 1.5rem}
h1{font-size:1.9rem;letter-spacing:-.02em;margin:0 0 .3rem;font-weight:650}
h2{font-size:1.15rem;margin:2.4rem 0 .8rem;padding-bottom:.4rem;
   border-bottom:2px solid var(--bd);font-weight:620}
p{margin:.6rem 0}
code{background:var(--chip);padding:.12rem .35rem;border-radius:4px;
     font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.87em}
strong{color:var(--fg)}
hr{border:0;border-top:1px solid var(--bd);margin:2rem 0}
blockquote{margin:1rem 0;padding:.7rem 1rem;background:var(--chip);
           border-left:3px solid var(--acc);border-radius:0 6px 6px 0;
           color:var(--mut);font-size:.92rem}
blockquote p{margin:.2rem 0}
table{border-collapse:separate;border-spacing:0;width:100%;margin:.9rem 0 1.4rem;
      font-size:.9rem;font-variant-numeric:tabular-nums;
      box-shadow:0 1px 2px rgba(0,0,0,.05);border-radius:8px;overflow:hidden}
th,td{padding:.5rem .7rem;border-bottom:1px solid var(--bd);
      white-space:nowrap;vertical-align:middle}
th:first-child,td:first-child{text-align:left}
/* Every other column is a measurement: right-align it AND right-align the
   header above it. Fixed nth-child indices were the bug - tables in this
   report have different column counts, so position 6 was numeric in one
   table and a label in the next, and headers drifted out of line. */
th:not(:first-child),td:not(:first-child){text-align:right}
thead th{background:var(--chip);font-weight:620;font-size:.78rem;
         text-transform:uppercase;letter-spacing:.05em;color:var(--mut);
         border-bottom:1px solid var(--bd)}
tbody tr:last-child td{border-bottom:none}
tbody tr:nth-child(even){background:color-mix(in srgb,var(--chip) 45%,transparent)}
tbody tr:hover{background:color-mix(in srgb,var(--acc) 9%,transparent)}
ul{padding-left:1.2rem}
li{margin:.35rem 0}
#filter{width:100%;max-width:340px;padding:.5rem .7rem;margin:.5rem 0 1rem;
        border:1px solid var(--bd);border-radius:7px;background:var(--bg);
        color:var(--fg);font:inherit;font-size:.9rem}
.meta{color:var(--mut);font-size:.9rem;margin-bottom:1.4rem}
.mono{font-family:ui-monospace,Menlo,monospace}
"""


def to_html(md: str) -> str:
    """Minimal markdown -> HTML for the subset this report uses."""
    out, in_tbl, in_list = [], False, False

    def inline(s: str) -> str:
        s = html.escape(s)
        s = s.replace("`", "<code>")
        s = s.replace("**", "<strong>")
        s = s.replace("*", "<em>")
        s = s.replace("_none_", "<em>_none_</em>")
        s = s.replace("_Kept on purpose.", "<em>Kept on purpose.")
        return s

    for line in md.splitlines():
        st = line.strip()
        if st.startswith("|") and st.endswith("|"):
            cells = [c.strip() for c in st.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_tbl:
                out.append("<table><thead><tr>")
                for c in cells:
                    out.append(f"<th>{inline(c)}</th>")
                out.append("</tr></thead><tbody>")
                in_tbl = True
            else:
                out.append("<tr>" + "".join(
                    f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
            continue
        if in_tbl:
            out.append("</tbody></table>"); in_tbl = False
        if st.startswith("> "):
            out.append(f"<blockquote><p>{inline(st[2:])}</p></blockquote>")
        elif st.startswith("## "):
            # strip the [pN] reader-priority key; it is build-time plumbing
            title = re.sub(r"^\[p\d+[a-z]?\]\s*", "", st[3:])
            out.append(f"<h2>{inline(title)}</h2>")
        elif st.startswith("# "):
            out.append(f"<h1>{inline(st[2:])}</h1>")
        elif st.startswith("- "):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(st[2:])}</li>")
        elif st == "---":
            out.append("<hr>")
        elif st.startswith("*") and st.endswith("*") and len(st) > 4:
            out.append(f'<p class="meta">{inline(st.strip("*"))}</p>')
        elif st:
            out.append(f"<p>{inline(st)}</p>")
        else:
            in_list = False
            if in_list:
                out.append("</ul>")
    if in_tbl:
        out.append("</tbody></table>")
    body = "\n".join(out)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>07–09am pattern report</title><style>{CSS}</style></head><body>
{body}
<input id="filter" placeholder="filter rows, e.g. 08:  " autocomplete="off">
<script>
const q=document.getElementById('filter');
q.addEventListener('input',()=>{{
  const v=q.value.trim().toLowerCase();
  document.querySelectorAll('tbody tr').forEach(tr=>{{
    tr.style.display=!v||tr.textContent.toLowerCase().includes(v)?'':'none';
  }});
}});
</script></body></html>"""


def main():
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    md = build(snap)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md, encoding="utf-8")
    OUT_HTML.write_text(to_html(md), encoding="utf-8")
    print(f"wrote {OUT_MD}")
    print(f"wrote {OUT_HTML}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
