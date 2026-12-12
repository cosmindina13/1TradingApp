"""Shared helpers for the 07-09am_spike_measurements.md section parts.

Copied VERBATIM from render_report.py during the 2026-10-02 split. They are
not rewritten: an earlier attempt replaced two of these with simplified stubs,
which would have silently changed the report. If a helper's behaviour is
wrong, fix it here deliberately and re-diff the output.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECTION_DIR = HERE.parent.parent   # up past render_parts/ -> the section root
SNAP = SECTION_DIR / "findings" / "07-09am_scan.json"

#: explanation lines parked during the build, flushed at the end
PROSE: list[str] = []


class Ctx:
    """The locals the original build() exposed, rebuilt for every section.

    The old build() defined p, c, t and N once and every section closed over
    them. Modules cannot close over a function's locals, so each part asks for
    the same four values from the snapshot instead of inventing them.
    """

    def __init__(self, s):
        self.s = s
        self.p = s["population"]
        self.c = s["config"]
        self.t = s["totals"]
        self.N = s["population"]["sessions"]
        #: explanatory lines parked by the header for the end of the report.
        #: A local of the original build(), so a module cannot reach it.
        self.footer: list[str] = []
        #: consumption aggregate, published by the consumption section and
        #: read by the limits section. The original build() shared this
        #: through one function scope; the split needs an explicit channel.
        self.cons: dict = {}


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
    """Section 3c: volume recurrence from `volume_filter_scanner.py`.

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
    here = SECTION_DIR   # report_parts_main/ is one level down; the
                       # scanner lives beside this package, not inside it
    try:
        r = subprocess.run(
            [sys.executable, str(SECTION_DIR / "tools" / "volume_filter_scanner.py"),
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
    frozen = SECTION_DIR / "findings" / "07-09am_volume_scanner.json"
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
    o.append("> **3b is NOT redundant with section 1 — do not retire it.** "
             "This note previously claimed it duplicated section 1's spike "
             "table and could be retired once the two agreed. That is wrong, "
             "and it was measured wrong on 2026-11-22: the two are different "
             "detectors over the same bars. Section 1 needs a spike AND a "
             "structure break within 5 min and calibrates on a CROSS-DAY "
             "hour-slot baseline (2.0x); 3b needs volume only and calibrates "
             "on a TRAILING 30-bar baseline (1.3x). On 2026-07-30 section 1's "
             "07:24-07:30 cluster is real while 3b's episodes that day start "
             "at 07:00, 07:10 and 07:59 — zero overlap. 3b is the only "
             "reactive (\"big right now\") view in this report; section 1 is "
             "the structural (\"big for this time of day\") one. Keep both.")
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

    here = SECTION_DIR   # see _volume_scanner_section: the section root,
                       # not report_parts_main/
    out: list[str] = []
    sessions = (pop.get("dates") or [])[-1:]          # newest scanned day

    out.append("## [p4] 7. Pre-existing 07–09am tools (per session)")
    out.append("")
    out.append("Two tools already existed in this section and are frozen on "
               "2026-08-10. They measure a SINGLE session, so they are "
               "reported per day, not across the population. Newest scanned "
               f"day is used here: **{sessions[0] if sessions else 'n/a'}**.")
    out.append("")

    # ---- 7a REMOVED 2026-10-02 ----
    # The pre-London scanner (event_french_market_v4.py) used to render here
    # as a single-session summary. It now lives in one place instead:
    #   reports/07-09am_large_event_french_market_v4.md
    # carrying the phase/confidence decoder, the pre-peak and post-peak
    # per-session tables, the post-peak stall distribution and the metric
    # glossary. This summary re-ran the tool on ONE day and dropped it in a
    # report that reads across all 17, so it was the weaker copy.
    out.append("### 7a. Pre-London scanner \u2014 moved")
    out.append("")
    out.append("`event_french_market_v4.py` (buildup, peak, sell, phase, "
               "confidence, 15s resistance tag at 07:16\u201307:19) is no "
               "longer summarised here. It has one home: "
               "`reports/07-09am_large_event_french_market_v4.md` "
               "\u2014 all 17 sessions, both phases, the decoder and the "
               "glossary.")
    out.append("")
    return out


#: explanation lines parked during build(), flushed into the bottom section
PROSE: list[str] = []
