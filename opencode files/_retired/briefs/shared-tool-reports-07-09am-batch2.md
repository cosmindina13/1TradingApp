> **RETIRED 2026-12-23** — moved into `_retired/briefs/` (superseded; section now in `TradingTools v2/scripts/sections/07-09am_open/`; see TRIM_LOG-20261223.md).
Task: build the remaining shared-tool reports for the 07-09am section (batch 2)

Read first (in this order):
  1. Organising reports/PLAN_shared_tool_report_integration.md
     -> §2 (pattern), §3 steps 3-5 (renderer contract), §8.1 (window buffer),
        §8.2 (naming), §8.5 (order)
  2. 07-09am_open/docs/REPORT_INDEX.md  -> §1 (what exists), §6 (verified facts)
  3. The THREE reports batch 1 already built - MATCH THEIR STYLE EXACTLY:
       07-09am_open/renderers/render_shared_window_registry.py    (99 LOC, simplest)
       07-09am_open/renderers/render_shared_coverage.py           (169 LOC)
       07-09am_open/renderers/render_shared_market_features.py    (248 LOC)
     and their outputs in 07-09am_open/reports/shared_*.md

WINDOW (decided, do not re-litigate): nominal 07:00-09:00, BUFFERED to
06:45-09:15. Use 06:45-09:15 unless the tool's own config dictates otherwise,
and say so if it does.

NAMING: reports/shared_<tool>.md  (prefix mandatory)

Do these four, in this order:

--- 1. shared_spike_recurrence.md  (~120 LOC) ---
   shared/spike_recurrence.py. Already imported by the section but never rendered.
   API: SpikeConfig, session_spikes(bars, cfg), episodes(...),
        find_recurring_windows(per_session, ...), build(bars_by_session, cfg)
   Run the DEFAULT config, then the STRICT config (ratio 2.0, tolerance 5, min 5
   days) - REPORT_INDEX §6.1/§6.2 has the expected numbers; if yours differ,
   STOP and report the discrepancy rather than "fixing" it.
   Sections: A. Default config - recurring windows / B. Strict config / C. The round-hour caveat (one blockquote)
   CRITICAL: you MUST reproduce the §6.4 round-hour artifact honestly - a perfect
   rate at a round hour is a data artifact, not an event. State it.

--- 2. shared_smc_events.md  (~140 LOC) ---
   shared/smc_events.py. Template to copy:
   11-12am_open/reports/event_1100_smc.md  (read it first)
   API: analyse(bars, window, box_pct), build_legs, classify, market_direction,
        ladder_count
   NOTE: analyse() TAKES the window as an argument - no module edit needed.
   Sections: A. Structure mix (BOX/V/LADDER counts) / B. Market direction /
             C. Ladder counts (a count, not a label) / D. Per-phase legs

--- 3. shared_event_phase.md  (~120 LOC) ---
   shared/event_phase.py. API: decompose(bars, windows, cfg), PhaseWindows, PhaseConfig
   IMPORTANT: the module-level defaults hardcodes 11:00 (FLOW_LO=640). The FUNCTION
   takes `windows` from the caller - so pass PhaseWindows for 06:45-07:50.
   Do NOT edit the module to do this.
   Sections: A. Phase windows present / B. Phase outcome / C. Phase sequence

--- 4. shared_legs.md  (~160 LOC) ---
   TWO grammars, ONE file, zigzag is the SMALLER section (user decision 2026-11-19).
   Primary: shared/structure.py::detect_legs (LegConfig) - leads the report.
   Secondary (small): shared/event_zigzag.py::detect_zigzag (ZigzagConfig).
   API: detect_legs(bars, LegConfig(...)) + bucket_by_start
   Size bands MUST come from shared.measurements.leg_size_counts (small/medium/large)
   - do NOT reimplement 20/40pt thresholds.
   Sections: A. Structure legs (primary) / B. Leg size bands / C. Bucket by start
             / D. Zigzag comparison (SMALL - a few rows, not a full section)

HARD RULES (violating any of these fails the run):
  - Render after EVERY file. The command must print "wrote <path>" and exit 0.
    NEVER report a file done without pasting that command's real output.
  - NEVER write_file over a file you have not read in this session - it silently
    discards functions. Prefer patch, or read-then-write.
  - ONE blockquote per section max. Long caveats go in the MODULE DOCSTRING.
  - Never let None become 0. Use shared.measurements.summary_stats.
  - Flat tables: one lead line + one table per lettered section. No per-day dumps.
  - Do NOT edit shared/*.py - read-only. If a shared tool lacks something, say so.
  - Do NOT touch: shared/, 07-09am_open/docs/, 07-09am_open/reports/shared_window_registry.md,
    shared_coverage.md, shared_market_features.md, or any other section.
  - Do NOT touch opencode.json, opencode files/, or .opencode/team/*.md - config is OFF-LIMITS.
  - UTC only, never convert.

SCOPE: may create/edit ONLY:
  07-09am_open/renderers/render_shared_spike_recurrence.py
  07-09am_open/renderers/render_shared_smc_events.py
  07-09am_open/renderers/render_shared_event_phase.py
  07-09am_open/renderers/render_shared_legs.py
  07-09am_open/reports/shared_spike_recurrence.md
  07-09am_open/reports/shared_smc_events.md
  07-09am_open/reports/shared_event_phase.md
  07-09am_open/reports/shared_legs.md

ACCEPTANCE (run these, paste real output):
  cd 07-09am_open && for f in spike_recurrence smc_events event_phase legs; do
    E:/1TradingApp/.venv/Scripts/python.exe renderers/render_shared_$f.py || echo "FAIL $f"
  done
  ls -la reports/shared_*.md
  E:/1TradingApp/.venv/Scripts/python.exe -m pytest ../shared/tests/ -q

ALSO DO (PLAN steps 6-7) - wiring, do this LAST:
  - Add the SEVEN shared_* renderers to 07-09am_open/run_section.py STAGES
    (one entry each: key, module path, human label, [output .md path])
    and to REPORTS. Match the existing STAGES dict shape exactly (see
    11-12am_open/run_section.py:55-93 for the contract).
  - Do NOT add them to REPORT_SOURCES if they have no JSON evidence - note in the
    REVIEW which ones are ungated.
  - Update 07-09am_open/docs/REPORT_INDEX.md §1 table: the three batch-1 reports
    are listed as ⚠️ unguarded; after wiring, update their status column.
  - Then run: python run_section.py --check ; python run_section.py --reports-only
    and paste the result. If --check exits 2, report exactly what drifted.

REVIEW format (end your run with exactly this):
  DONE: <what you built>
  FILES: <paths>
  VERIFIED: <the literal commands you ran + their real output>
  UNCERTAIN: <anything you could not verify>
  NEXT: <what a follow-up run should do>