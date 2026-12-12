# V2 MAP — slice S01: `TradingTools v2/miniend/`

- **Slice:** S01
- **Area path:** `TradingTools v2/miniend/`
- **Date:** 2026-12-12 UTC
- **Status:** candidate — **COORDINATOR VERIFIED 2026-12-12** (all `.role` quotes verbatim vs disk; subdir census complete; `_paths.py` at v2 root confirmed). Caveats: raw/processed purposes rest on `docs/areas/*.md` (author-flagged); the rules/ row's "currently empty shells" went stale same-day (8 gathered files + INDEX landed 2026-12-12).

Paths below are relative to the repo root (`E:\1TradingApp`).

## Census

| path | type | purpose (one line) | evidence |
|---|---|---|---|
| `TradingTools v2/miniend/.role` | file | Area label for the miniend store (grain + store definition) | `.role`: "4 grains + nested rules/evidence, ONE store (O4)" |
| `TradingTools v2/miniend/raw` | dir | Untouched incoming evidence (Grid CSV exports + session notes); scripts read, never write | `docs/areas/raw.md` Purpose: "Untouched evidence entering the app: Grid CSV exports and session notes, exactly as received" |
| `TradingTools v2/miniend/raw/.role` | file | Area label for raw/ (consolidation note only, no purpose stated) | `.role`: "S7 consolidation 2026-12-10: miniend/raw" |
| `TradingTools v2/miniend/processed` | dir | Regenerable working/output area: tracer snapshots, TEST db copies, reconciliation, journal/findings | `docs/areas/processed.md` Purpose: "Working/output area between raw evidence and archived sessions: tracer snapshots, TEST database copies, reconciliation and test artifacts" |
| `TradingTools v2/miniend/processed/.role` | file | Area label for processed/ (consolidation note only, no purpose stated) | `.role`: "S7 consolidation 2026-12-10: miniend/processed" |
| `TradingTools v2/miniend/trading_sessions` | dir | Human-readable session docs: frozen 8-section template, per-date renders, sections/, archive day doc | `docs/areas/trading_sessions.md` Purpose: "Session documents in human-readable form: the frozen 8-section template, per-date working renders, per-section docs, and the ONE flattened archive day doc per session" |
| `TradingTools v2/miniend/trading_sessions/.role` | file | Area label for trading_sessions/ (consolidation + rename note, no purpose stated) | `.role`: "S7 consolidation 2026-12-10, renamed 2026-12-11 (owner): miniend/trading_sessions" |
| `TradingTools v2/miniend/reports` | dir | Legacy day-file prototypes (pre-trading_sessions format), kept until rules re-org decides archival | `docs/areas/reports.md` Purpose: "Day-file prototypes from before the trading_sessions format froze. Kept visible (not deleted) until the rules re-organisation decides their archival" |
| `TradingTools v2/miniend/reports/.role` | file | Area label for reports/ | `.role`: "S2 day grain: 2 day files" |
| `TradingTools v2/miniend/rules` | dir | Rule texts that live with the sessions that use them (S2 grain); data, not documentation; currently empty shells | `docs/areas/rules-data.md` Purpose: "Rule TEXTS that live with the sessions that use them (S2 grain) — trading/analysis rule content, as opposed to docs/rules/ which DOCUMENTS rules" |
| `TradingTools v2/miniend/rules/.role` | file | Area label for rules/ (data-rules location) | `.role`: "C1: rules live WITH the sessions that use them" |
| `TradingTools v2/miniend/docs` | dir | Permanent documentation home (INDEX.md is the map); subdirs operations/, rules/, archive/ | `.role`: "docs/ — permanent documentation home (INDEX.md is the map). Subdirs: operations/, rules/, archive/" |
| `TradingTools v2/miniend/docs/.role` | file | Area label for docs/ | `.role`: "docs/ — permanent documentation home (INDEX.md is the map). Subdirs: operations/, rules/, archive/" |
| `TradingTools v2/_paths.py` | file | Canonical path resolver for the TradingTools v2 tree (anchors, DB paths, decoy-root guard) | docstring: "Canonical path resolver for the TradingTools v2 tree" |

## Discrepancies / uncertain

- **`raw/` and `processed/` `.role` files do not state a purpose.** They only record S7 consolidation events ("S7 consolidation 2026-12-10: miniend/raw" / "…miniend/processed"). Their purposes above are sourced from `docs/areas/raw.md` and `docs/areas/processed.md` Purpose sections, not the `.role` text. If the coordinator intends the `.role` files alone as evidence, both are `NO SOURCE FOUND`.
- **`_paths.py` is at the v2 root, not under `miniend/`.** The task said "find it under TradingTools v2/"; the only `_paths.py` in the tree is `TradingTools v2/_paths.py` (parent of `miniend/`). Its docstring says "Every script under `miniend/` bootstraps this module from its own `__file__`".
- **`miniend/` root has no other files** besides `.role` — no README.md, no module files. Only the six subdirectories plus `.role` exist at the root level.
- **`rules/` (data) vs `docs/rules/` naming collision** is explicitly settled in `docs/INDEX.md`: `miniend/rules/` holds DATA rules used by sessions; `docs/rules/` holds DOCUMENTATION about rules.
