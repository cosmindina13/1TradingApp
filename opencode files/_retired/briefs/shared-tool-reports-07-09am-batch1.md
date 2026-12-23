> **RETIRED 2026-12-23** — moved into `_retired/briefs/` (superseded; section now in `TradingTools v2/scripts/sections/07-09am_open/`; see TRIM_LOG-20261223.md).
Task: build the first 3 shared-tool reports for the 07-09am section

Read first (in this order, do not skip):
  1. Organising reports/PLAN_shared_tool_report_integration.md
     -> §2 (the pattern), §3 steps 3-5 (renderer contract), §8.1 (window buffer),
        §8.2 (naming), §8.5 (order)
  2. 11-12am_open/run_section.py  lines 55-93  -> the STAGES/EVIDENCE/REPORTS/COMPOSED contract
  3. 11-12am_open/reports/event_1100_smc.md    -> the flattened report style to copy
  4. 07-09am_open/reports/07-09am_large_event_french_market_v4.md  -> reference for A/B/C flattening

WINDOW (decided, do not re-litigate): 07-09am nominal 07:00-09:00, BUFFERED to
06:45-09:15. Use 06:45-09:15 for every report you write.

NAMING: reports/shared_<tool>.md  (prefix is mandatory)

Do these three, in this order:

--- 1. shared_window_registry.md  (~80 LOC, easiest, do it first) ---
   shared/window_registry.py already has a CLI. Run it, capture --sql output, render.
   Sections: A. Windows (the 6-section catalog) / B. This section's buffered window / C. Data quality (--check result).
   One blockquote max per section.

--- 2. shared_coverage.md  (~90 LOC) ---
   shared/coverage.py. Pure data-quality: expected vs observed vs missing per session.
   Use shared.population.usable_sessions for the 17 usable dates.
   Sections: A. Coverage per session / B. Missing bars (if any) / C. Duplicate check.

--- 3. shared_market_features.md  (~150 LOC, MOST IMPORTANT - see PLAN §8.4) ---
   shared/market_features.py. This is the section's OWN product, not a foreign tool.
   07-09am owns 4 of its 15 30m windows (07:00-07:30, 07:30-08:00, 08:00-08:30, 08:30-09:00)
   and the europe_open + london_open regimes.
   Sections: A. Feature rows for the 4 owned windows / B. Regime comparison (europe_open vs london_open) / C. Coverage (expected vs observed bars).

HARD RULES (each one cost the coordinator a turn - violating them fails the run):
  - Render after EVERY file you write. The command must print "wrote <path>" and exit 0.
    NEVER report a file as done without pasting that command's real output.
  - NEVER use write_file over a file you have not just read in this session - it silently
    discards functions. Prefer patch, or read-then-write.
  - ONE blockquote per section maximum. Long caveats go in the MODULE DOCSTRING.
  - Never let None become 0. Use shared.measurements.summary_stats for count/mean/median/min/max.
  - Flat tables only: one lead line + one table per lettered section. No per-day dumps -
    per-day rows live in JSON and are referenced by path in one line.
  - Do NOT edit shared/*.py. Read-only. If a shared tool is missing something you need,
    say so in the REVIEW instead of patching it.
  - UTC only, never convert.
  - Do NOT touch: shared/, 07-09am_open/reports/07-09am_large_event_french_market_v4.md,
    or any other section.

SCOPE: may create/edit ONLY:
  07-09am_open/renderers/render_shared_window_registry.py
  07-09am_open/renderers/render_shared_coverage.py
  07-09am_open/renderers/render_shared_market_features.py
  07-09am_open/reports/shared_window_registry.md
  07-09am_open/reports/shared_coverage.md
  07-09am_open/reports/shared_market_features.md

ACCEPTANCE (run these, paste real output):
  cd 07-09am_open && for f in window_registry coverage market_features; do
    E:/1TradingApp/.venv/Scripts/python.exe renderers/render_shared_$f.py || echo "FAIL $f"
  done
  ls -la reports/shared_*.md
  E:/1TradingApp/.venv/Scripts/python.exe -m pytest ../shared/tests/ -q

REVIEW format (end your run with exactly this):
  DONE: <what you built>
  FILES: <paths>
  VERIFIED: <the literal commands you ran + their real output>
  UNCERTAIN: <anything you could not verify>
  NEXT: <what a follow-up run should do>