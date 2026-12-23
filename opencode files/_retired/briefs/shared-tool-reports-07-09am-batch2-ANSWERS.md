> **RETIRED 2026-12-23** — moved into `_retired/briefs/` (superseded; section now in `TradingTools v2/scripts/sections/07-09am_open/`; see TRIM_LOG-20261223.md).
COORDINATOR ANSWERS — batch 2, 2026-11-19

The supervisor was right on all three counts. These are defects in MY brief,
not in the codebase. Answers below; proceed immediately, do not re-ask.

═══════════════════════════════════════════════════════════════
ANSWER 1 — SCOPE: you were right, my brief contradicted itself.

WIRE THESE TWO FILES INTO SCOPE. Add to your "may create/edit ONLY" list:

  07-09am_open/run_section.py          <- EDIT (wiring)
  07-09am_open/docs/REPORT_INDEX.md    <- EDIT (status column only)

The "Do NOT touch ... 07-09am_open/docs/" line in my hard rules was WRONG.
It is now WAIVED for REPORT_INDEX.md only. Every other file in docs/ stays
off-limits. The three batch-1 .md reports also stay off-limits (read-only;
you only change their status text in REPORT_INDEX).

═══════════════════════════════════════════════════════════════
ANSWER 2 — COUNT: add SEVEN, not four. My "three batch-1 reports" line
was describing a state that does not exist.

VERIFIED FACT (I checked, do not assume): batch 1's three renderers are
NOT in STAGES. `grep -n "shared_" run_section.py` returns nothing.
STAGES currently holds exactly six keys: scan, study_tools, soh, soh_all,
pre_london, opening.

So:
  - Add SEVEN new STAGES entries (window_registry, coverage, market_features,
    spike_recurrence, smc_events, event_phase, legs).
  - REPORT_SOURCES: the three batch-1 reports are ⚠️ UNGUARDED today.
    Do NOT add them to REPORT_SOURCES. Reason: REPORT_SOURCES maps a report
    to ONE evidence JSON, and those three are generated from DuckDB /
    charttools, not from a findings/*.json. Adding them would make --check
    fail on a missing evidence path. Leave them out and note them as
    ungated in your REVIEW.
  - STAGES entries must point at the .md as their output, matching the
    shape of the existing entries exactly:

      "window_registry": ("renderers/render_shared_window_registry.py",
                          "window catalog, all six sections",
                          ["reports/shared_window_registry.md"]),

    Note: existing STAGES values list findings/*.json, but yours have no
    JSON — a renderer-only stage whose output is the .md is the correct
    shape here. --check will therefore not gate them; that is expected
    and correct, not a failure.

═══════════════════════════════════════════════════════════════
ANSWER 3 — STOP: report PARTIAL and CONTINUE. Do not abort the run.

If the spike_recurrence numbers differ from REPORT_INDEX §6.1/§6.2:
  1. Print both sets side by side in your REVIEW (yours vs the doc's).
  2. Write the report with YOUR numbers, and say so in the report's
     module docstring + one line in the REVIEW.
  3. Continue with steps 2, 3, 4. Do NOT stop before writing any file.

Reason: a numeric mismatch is exactly the kind of finding I want surfaced,
not a blocker. The doc may be stale (it was written 2026-09-29, seven
weeks ago) — or the tool's defaults may have changed. Either way I want
the other three reports written, then I will adjudicate the discrepancy
myself.

ONE EXCEPTION: if spike_recurrence throws an exception or returns zero
rows, THAT is a blocker — report BLOCKED and stop, because it means the
tool cannot run at all in this window.

═══════════════════════════════════════════════════════════════
ALSO CONFIRMING (things you may have been unsure about):

  * shared/ stays READ-ONLY. Still true. If a shared tool lacks something,
    report it, do not patch it.
  * opencode.json / opencode files/ / .opencode/team/*.md — still OFF-LIMITS.
  * 11-12am_open/run_section.py:55-93 is a REFERENCE for the STAGES shape
    only. Read it, do not edit it.
  * renderers/render_shared_*.py — the three batch-1 files all expose
    `main()`. I verified. Match that: every renderer needs a `main()`
    returning int, so run_section.py can load it as a stage.
  * If `python run_section.py --check` exits 2 after wiring, that is
    EXPECTED for the ungated reports — report the exact output, do not
    try to make it pass by inventing evidence paths.

GO. Write the four renderers first, render each, then wire, then run
--check and --reports-only and paste the real output.