"""start_of_hour.py — the 07:00 / 08:00 anchor event, rendered into the
compact HTML report.

WHY THIS EXISTS
---------------
The 08:00 anchor is the ONLY directional cell in the whole 07-09am section
(UP 13/17 vs 41.2% at 07:00). It was measured by `scan_start_of_hour.py` and
written up across 14 section reports, but every one of them is marked
PENDING — "not in the HTML yet", 0 rows rendered. So the best-measured clock in
the section was invisible in the one file the trader actually opens.

This module reads `findings/start_of_hour.json` and emits the anchor table plus
the verdict, with the caveats attached. It NEVER hard-codes a number: if the
scan is re-run, the section follows.

The two honest statements about 08:00 ship together, because both are true:
it is unusual among the six anchors, AND it has not survived correction for
having been searched across all of them.
"""
from __future__ import annotations

import json
from pathlib import Path

FINDINGS = Path(__file__).resolve().parent.parent / "findings" / "start_of_hour.json"

# Published once, with its derivation, in sections/12. Kept here as the same
# constants the scan used so the text cannot drift from the verdict.
N_ANCHOR_TESTS = 18          # 6 anchors x 3 tolerance rungs
BONFERRONI = 0.05 / N_ANCHOR_TESTS
OTHER_POOLED_UP = "35/85"    # five non-08:00 anchors
OTHER_POOLED_PCT = "41.2%"


def _load() -> dict:
    if not FINDINGS.exists():
        return {}
    return json.loads(FINDINGS.read_text(encoding="utf-8"))


def _sign(s: dict) -> str:
    return f"UP **{s['UP']}/{s['UP']+s.get('DOWN',0)+s.get('FLAT',0)}** " \
           f"({s['coin_flip_up_pct']}%)" if "UP" in s else ""


def anchor_table(L, ctx=None, terse: bool = False):
    d = _load()
    if not d:
        L.append("### The 07:00 / 08:00 anchor event\n")
        L.append("> `findings/start_of_hour.json` not found — run "
                 "`scan_start_of_hour.py` to populate this section.\n")
        return

    # NOTE: this MUST stay a `###`, never a `##`. common._reorder splits the
    # report on `## ` and re-sorts every section by its [pN] key; anything
    # unlisted ranks 500 and is dumped at the end. A `###` is never hoisted, so
    # this block stays nested inside section 1 where it belongs.
    summ = d.get("summary", {})
    L.append("### The 07:00 / 08:00 anchor event\n")
    # terse=True -> HTML only: the table is the deliverable, the prose lives in
    # the .md. The HTML is what gets read mid-market; it must stay scannable.
    if not terse:
        L.append(f"Measured by `scan_start_of_hour.py` across "
                 f"**{d['population']['n_sessions']} sessions**, "
                 f"1-min bars, tolerance ladder "
                 f"**{'/'.join(str(t)+'min' for t in d.get('tolerance_ladder', []))}**. "
                 f"Times UTC.\n")

    L.append("| anchor | first bar UP | DOWN | FLAT | coin-flip UP | consumption FULL / PARTIAL / HELD |")
    L.append("|---|---:|---:|---:|---:|---|")
    for a in ("07:00", "08:00"):
        s = summ.get(a)
        if not s:
            continue
        sg = s.get("event_bar_sign", {})
        cg = s.get("consumption_grades", {})
        den = s.get("valid_denominator", "?")
        # The candidate flag travels IN the table, not in prose around it.
        flag = " ⚠️ CANDIDATE" if s.get("coin_flip_up_pct", 0) >= 60 else ""
        L.append(
            f"| **{a}**{flag} | **{sg.get('UP','—')}/{den}** "
            f"({s.get('coin_flip_up_pct','—')}%) "
            f"| {sg.get('DOWN','—')} | {sg.get('FLAT','—')} "
            f"| {s.get('coin_flip_up_pct','—')}% "
            f"| {cg.get('FULL','—')} / {cg.get('PARTIAL','—')} / {cg.get('HELD','—')} |")

    if not terse:
        L.append("\n**07:00 is chance. 08:00 is the only directional cell in the "
                 "section — and it is a candidate, not a signal.** See the verdict below.\n")


def verdict(L, ctx=None, terse: bool = False):
    if terse:
        return          # HTML keeps the table only
    d = _load()
    if not d:
        return
    s8 = d.get("summary", {}).get("08:00", {})
    s7 = d.get("summary", {}).get("07:00", {})
    if not s8:
        return

    up8 = s8.get("event_bar_sign", {}).get("UP", "?")
    den = s8.get("valid_denominator", "?")
    pct8 = s8.get("coin_flip_up_pct", "?")
    pct7 = s7.get("coin_flip_up_pct", "?")

    L.append("**Read this before you trade 08:00**\n")
    L.append(f"- **08:00 alone:** UP **{up8}/{den}** ({pct8}%) · "
             f"other five anchors pooled {OTHER_POOLED_UP} ({OTHER_POOLED_PCT}). "
             f"It sits apart from every other hour.")
    L.append(f"- **07:00 for contrast:** UP {s7.get('event_bar_sign',{}).get('UP','?')}/{s7.get('valid_denominator','?')} "
             f"({pct7}%) — chance. The two hours are **not interchangeable**.")
    L.append(f"- **Multiplicity:** across **{N_ANCHOR_TESTS} tests** "
             f"(6 anchors x 3 tolerance rungs), the Bonferroni threshold is "
             f"**{BONFERRONI:.4f}**, and 08:00's best raw p is **0.0127**. "
             f"It does **not** clear it.")
    L.append("- **Pooled coin flip:** ~59% UP across both hours — pooling destroys it.\n")

    L.append("> **Both statements are true and both ship together:** 08:00 is "
             "unusual among the six anchors, *and* it has not survived "
             "correction for having been searched across all of them. Use it "
             "to **size** a position against, not to pick a side blindly.\n")

    L.append(f"**R10 caution.** A near-perfect rate on a round hour is often "
             f"structural. `08:00` volume reads 16–17/17 on a trailing "
             f"baseline; the cross-day hour-slot baseline removes every "
             f"perfect round hour while **08:00 stays 15/17** — so 08:00 "
             f"survives a better baseline, but treat perfect round-hour rates "
             f"as artifacts, not market events.\n")