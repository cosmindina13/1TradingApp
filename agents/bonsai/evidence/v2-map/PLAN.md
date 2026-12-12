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
- [ ] S12 `TradingTools v2/tests/` + v2 root files + `data/` directory purposes (.role only, never DB contents) + `docs/` gate docs

## Rules for every dispatch
- xhigh via provider config (already set); do not flip reasoning off mid-run
- Brief names: exact area path, template above, exact output path, "do not edit any other file"
- If a slice returns thin/wrong output: re-dispatch SAME slice with correction (never continue a polluted session)
- Coordinator verifies before checking the box; unverified slices stay unchecked
