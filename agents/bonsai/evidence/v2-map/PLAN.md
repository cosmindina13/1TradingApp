# V2 MAP — Bonsai census slices (started 2026-12-12, coordinator: Hermes)

Method: opencode `bonsai` agent (local 27B, reasoning xhigh, 20 steps, fresh session per
slice, NO --continue). Each slice = ONE folder/area. Bonsai writes ONLY its candidate file
under `agents/bonsai/evidence/v2-map/`. Coordinator verifies claims against disk (paths,
.role texts, docstrings) before marking a slice done; verified facts may later graduate into
architecture hub pointers. Benchmark basis: BONSAI_OPERATIONS.md 2026-12-12 (47 s xhigh).

## Template (every slice file)
1. Header: slice id, area path, date (UTC), "candidate — coordinator verification pending"
2. Table: `path | type (dir/file) | purpose (one line) | evidence (where the claim came from: .role text / docstring / README, quoted short)`
3. `## Discrepancies / uncertain` — anything that contradicts expectations or couldn't be sourced. Never guess a purpose without evidence; write `NO SOURCE FOUND` instead.

## Slices
- [x] S01 `TradingTools v2/miniend/` — root + _paths module + subdir census (raw/ processed/ trading_sessions/ reports/ rules/ docs/) — VERIFIED 2026-12-12
- [x] S02 `TradingTools v2/etl/trades_report/` — folder-root files only (stages/ already benchmark-mapped 2026-12-12) — VERIFIED 2026-12-12
- [x] S03 `TradingTools v2/etl/` — top-level files outside trades_report — VERIFIED 2026-12-12
- [x] S04 `TradingTools v2/scripts/live/` (scribe, query-ai, event-classifier, others if present) — VERIFIED 2026-12-12
- [x] S05 `TradingTools v2/scripts/sections/07-09am_open/` — VERIFIED 2026-12-12
- [x] S06 `TradingTools v2/scripts/sections/09-10am_open/` — VERIFIED 2026-12-12
- [x] S07 `TradingTools v2/scripts/sections/10-11am_open/` — VERIFIED 2026-12-12
- [x] S08 `TradingTools v2/scripts/sections/11-12am_open/` — VERIFIED 2026-12-12
- [x] S09 `TradingTools v2/scripts/sections/12-1pm_open/` + `1-230pm_open/` — VERIFIED 2026-12-12
- [x] S10 `TradingTools v2/scripts/pipeline/` (incl. shared_features/news_sentiment) — VERIFIED 2026-12-12
- [x] S11 `TradingTools v2/scripts/core/` + `scripts/shared/` — VERIFIED 2026-12-12
- [x] S12 `TradingTools v2/tests/` + v2 root files + `data/` directory purposes (.role only, never DB contents) + `docs/` gate docs — VERIFIED 2026-12-12

## Rules for every dispatch
- xhigh via provider config (already set); do not flip reasoning off mid-run
- Brief names: exact area path, template above, exact output path, "do not edit any other file"
- If a slice returns thin/wrong output: re-dispatch SAME slice with correction (never continue a polluted session)
- Coordinator verifies before checking the box; unverified slices stay unchecked

## MAP COMPLETE 2026-12-12 (12/12 slices verified, zero re-dispatches)
All slices committed individually (a3bcd26, 413f5a2, e54ff10, 59c8264, 4aa58bf, 7ac88ac,
128d68c, 440baec, 57df902, fed4637, 6fe1f6f + S12). Method proven: opencode bonsai agent
(xhigh, 20 steps, fresh session per slice) + evidence-column template + coordinator disk
verification per slice. Verified facts may graduate into architecture hub pointers;
candidate slices themselves stay here as the census record.

## Discrepancy backlog (truth-up candidates — coordinator work, NOT Bonsai)
- Stale README paths/layouts: 09-10am (legacy cd path + chart/ quick-map line), 10-11am
  (legacy cd path; README 09:45-11:15 buffered window vs meta 10:00-11:00; README 4 stages
  vs meta/REPORT_INDEX 5), 11-12am (layout lists 4 event_1100_* dirs that are EMPTY on disk,
  code in pipelines/+tools/; .retired/legacy_scaffold/reports/findings don't exist)
- Empty/placeholder dirs: 09-10am tools/nt (empty), 12-1pm archive/ (empty),
  1-230pm schemas/ + tools/ (.gitkeep only), data/{duckdb,parquet,raw,staging} (no .role)
- Count/registry drifts: scripts/shared/.role says 41 files (disk: 42 recursive);
  1-230pm meta promoted:true vs README "not promoted" gap (FEATURE_MATRIX exists);
  root_manifest.json role texts drifted from on-disk .role texts (freeze test blind to it)
- Docstring issues: upload_reports.py docstring stage list predates sweep/verify/handoff;
  parse_grid_csv/session_aggregator/session_queries have import-looking text inside
  docstrings; tools/event_french_market_v4.py docstring names pre_london_scanner_v4.py
- Terse .role texts stating provenance not purpose: miniend/raw, miniend/processed,
  scripts/live (docs/areas/*.md carry the fuller purposes — refresh .role lines from them)
- Missing .role where template expects one: scripts/live/scribe/, scripts/core/
