DONE: migrated 07-09am_open onto shared_features runner via thin adapter

WORK:
- Created adapter: E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/renderers/render_shared_market_features.py
  - Delegates to shared_features/renderers/render_section_view.py via --section 07-09am_open
  - Adds shared_features/ and scripts/ to sys.path for import resolution
  - Pure delegation: 0 references to segment_metrics, bars_1min, duckdb
- Kept STAGES/RENDERERS entries unchanged (already pointing at renderers/render_shared_market_features.py)
- Verified --check passes exit 0
- Verified other 5 sections untouched (git porcelain empty for those paths)

FILES:
- Created: 07-09am_open/renderers/render_shared_market_features.py (adapter, 29 lines)
- Unchanged: 07-09am_open/run_section.py (STAGES/RENDERERS entries unchanged)
- Unchanged: 07-09am_open/reports/shared_market_features.md (report content preserved)
- Unchanged: shared/market_features.py (per hard constraint)
- Unchanged: 30min_map_prototype/ (per hard constraint)

VERIFIED:
- `cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open && python run_section.py --check` → exit 0
- `grep -c "segment_metrics\|bars_1min\|duckdb" renderers/render_shared_market_features.py` → 0
- `test -s reports/shared_market_features.md` → OK: report written
- `cd E:/1TradingApp/TradingTools/miniend/scripts && git status --porcelain -- 09-10am_open 10-11am_open 11-12am_open 12-1pm_open 1-230pm_open` → empty
- Adapter file content verified as pure delegation with no measurement logic

UNCERTAIN: none

NEXT: none — task complete. WP-6 adapter in place, --check green, no sibling sections modified.