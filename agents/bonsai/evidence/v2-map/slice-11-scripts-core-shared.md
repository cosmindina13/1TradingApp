# Slice S11 — census of `TradingTools v2/scripts/core/` + `TradingTools v2/scripts/shared/`

- Slice: S11
- Area: `TradingTools v2/scripts/core/` and `TradingTools v2/scripts/shared/` (the folders directly under `scripts/`, NOT `scripts/pipeline/core/` or `scripts/pipeline/shared/`)
- Date: 2026-12-12 UTC
- Status: **COORDINATOR VERIFIED 2026-12-12** (core 6 files/no-.role exact; shared 24 files+3 subdirs exact; .role "41 files" vs 42 recursive drift confirmed; quotes spot-checked verbatim)
- Depth limit: root files + immediate entries of each subdirectory; no recursion below one level.
- Note: `scripts/core/` has no `.role` file (its purpose comes from its own `README.md`); `scripts/shared/` has a `.role` but no README.

## Folder: `TradingTools v2/scripts/core/`

### Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `__init__.py` | file | NO SOURCE FOUND (empty file, 0 bytes, no docstring) | file is empty |
| `flatten.py` | file | Flattens legacy per-date evidence JSON into a lossless flat column map | docstring: "Flatten legacy per-date evidence JSON into a lossless flat column map." |
| `parity.py` | file | Read-only proof that the DB reproduces the on-disk evidence JSON (gate before any JSON deletion) | docstring: "core.parity — read-only proof that the DB reproduces the on-disk evidence JSON."; README: "the DB must reproduce the legacy JSON before any JSON is deleted" |
| `README.md` | file | Area entry doc: the global processed layer — one new DuckDB, one writer, five rules, 11 tables, commands, rollback | README.md: "`core/` — the global processed layer"; "One new DuckDB, one writer." |
| `store.py` | file | The ONLY writer for `TradingTools/data/global_processed.duckdb`; sections get read-only handles via `store.readonly()` | docstring: "core.store — the ONLY writer for ``TradingTools/data/global_processed.duckdb``."; README: "the **only** module that opens the DB for writing" |
| `tool_registry.py` | file | Tool registry for the global (all-sections) figure; part of the `core/` layer | docstring: "Tool registry for the global (all-sections) figure. Part of the `core/` layer." |

### Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `__pycache__` | dir | NO SOURCE FOUND (auto-generated Python bytecode cache — evident from `.pyc` names only, not from any in-dir source) | `__init__.cpython-314.pyc`, `flatten.cpython-314.pyc`, `parity.cpython-314.pyc`, `store.cpython-314.pyc`, `tool_registry.cpython-314.pyc` |

## Folder: `TradingTools v2/scripts/shared/`

### Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker: "41 files from scripts/shared/ (P9 inventory)" | `.role`: "41 files from scripts/shared/ (P9 inventory)" |
| `__init__.py` | file | Approved shared measurement primitives for miniend adapters | docstring: "Approved shared measurement primitives for miniend adapters." |
| `anchors.py` | file | Per-section start-of-hour anchor declarations | docstring: "Per-section start-of-hour anchor declarations." |
| `consumption.py` | file | E7 consumption: was the 11-12 move taken back? | docstring: "E7 consumption: was the 11-12 move taken back?" |
| `coverage.py` | file | Shared half-open UTC coverage helpers | docstring: "Shared half-open UTC coverage helpers." |
| `event_phase.py` | file | 11:00 event phase decomposition — the four-phase reading, scale-free | docstring: "11:00 event phase decomposition — the four-phase reading, scale-free." |
| `event_zigzag.py` | file | Zigzag leg segmentation with wick suppression and shape classification | docstring: "Zigzag leg segmentation with wick suppression and shape classification." |
| `LEG_SCHEMA.md` | file | Leg/segment measurement schema v1 (ACTIVE, enforced 2026-11-18, owner `shared/`): scope = every tool that segments bars into legs/runs/segments and returns a list of dicts | header: "# Leg / Segment Measurement Schema — v1"; "Scope: every tool that segments bars into legs/runs/segments and returns a list of dicts." |
| `measurements.py` | file | Small shared measurement primitives; event thresholds remain caller-owned | docstring: "Small shared measurement primitives; event thresholds remain caller-owned." |
| `opening_shape.py` | file | Opening shape + resistance/flow timing — ONE clock-free engine, every anchor | docstring: "Opening shape + resistance/flow timing -- ONE clock-free engine, every anchor." |
| `population.py` | file | Session population — ONE query, shared by every section tool | docstring: "Session population — ONE query, shared by every section tool." |
| `query_market_features_30m.py` | file | Read helpers for the derived market-feature tables only | docstring: "Read helpers for the derived market-feature tables only." |
| `render_event_phase.py` | file | The event-phase report — shared by every section that has an event anchor | docstring: "The event-phase report - shared by every section that has an event anchor." |
| `render_smc_events.py` | file | The SMC-structure report — shared by every section with a buffered window | docstring: "The SMC-structure report - shared by every section with a buffered window." |
| `returns.py` | file | Return-to-origin and range-containment primitives | docstring: "Return-to-origin and range-containment primitives." |
| `smc_events.py` | file | SMC-defined structures: legs, boxes, ladders, direction | docstring: "SMC-defined structures: legs, boxes, ladders, direction." |
| `smc_pyvsmc_package.py` | file | Thin boundary to pyvsmc for the miniend event sections | docstring: "Thin boundary to pyvsmc for the miniend event sections." |
| `spike_builder.py` | file | ONE cross-day spike builder for every session window | docstring: "ONE cross-day spike builder for every session window." |
| `spike_measurement.py` | file | Cross-section spike measurement helpers | docstring: "Cross-section spike measurement helpers." |
| `spike_recurrence.py` | file | Cross-day volume-spike recurrence | docstring: "Cross-day volume-spike recurrence." |
| `start_of_hour.py` | file | Start-of-hour measurement — ONE clock-free engine, every section | docstring: "Start-of-hour measurement — ONE clock-free engine, every section." |
| `structure.py` | file | Window-agnostic structural detectors shared across market sections | docstring: "Window-agnostic structural detectors shared across market sections." |
| `trend.py` | file | Market-trend primitives — clock-free and instrument-agnostic | docstring: "Market-trend primitives — clock-free and instrument-agnostic." |
| `window_registry.py` | file | The one place a session window is defined | docstring: "The one place a session window is defined." |

### Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `.retired/` | dir | Retired/superseded shared tools kept for provenance (each sub-dir has a `NOTE.md` recording the retirement, e.g. code moved verbatim to a live `shared/` module or dropped as unused) | `20261117_price_normalizer`, `20261118_band_box`, `20261118_pivot_separation`, `20261118_volume` — evidence: `.retired/20261117_price_normalizer/NOTE.md`: "Retired 2026-11-17: split — `normalize_surge` moved verbatim to `shared/measurements.py`"; `.retired/20261118_volume/NOTE.md`: "Retired 2026-11-18: constants — `DEFAULT_WINDOWS_30M` and `DEFAULT_REGIMES` … moved verbatim to `shared/market_features.py`" (no .role/README in dir; sourced from NOTE.md files — see Discrepancies) |
| `emitters/` | dir | Shared, config-driven chart-payload emitter used by every section | `spike_section_payload.py` — evidence: docstring: "One config-driven chart-payload emitter for every section." (no .role/README in dir; sourced from the module docstring — see Discrepancies) |
| `tests/` | dir | Unit tests, one file per shared module (no .role/README in dir; sourced from file names) | `test_consumption.py`, `test_event_phase.py`, `test_leg_schema.py`, `test_measurements.py`, `test_population.py`, `test_returns.py`, `test_smc_events.py`, `test_smc_pyvsmc_package.py`, `test_spike_builder_parity.py`, `test_start_of_hour.py` |

## Discrepancies / uncertain

- **`scripts/core/` has no `.role`** — folder purpose sourced from its own `README.md` only (no other in-area source states it). `scripts/shared/` has no README — folder purpose is not stated in any in-area source except the `.role` count line; module-level purposes are sourced from each module's docstring.
- **`scripts/shared/` vs `scripts/pipeline/shared/`**: the S10 census already covered `pipeline/shared/`, which contains a near-identical file set (same module names). No in-area source in either folder states whether `scripts/shared/` and `scripts/pipeline/shared/` are the same code (copied) or the canonical/original one. Listed neutrally; do not conflate.
- **`scripts/shared/.retired/`**: no `.role`/README in the dir; purpose sourced from the per-subdir `NOTE.md` files (all begin "Retired 2026-11-XX").
- **`scripts/shared/emitters/`**: no `.role`/README in the dir; purpose sourced from `spike_section_payload.py` docstring. Note the docstring says "the generic half of the section emitters (e.g. `07-09am_open/chart/build_0700_payload.py`)" — i.e. sections keep their own emitter halves.
- **`scripts/shared/tests/`**: no `.role`/README in the dir; purpose inferred from test file names (each matches a module in the dir).
- **`.role` count (41)**: the visible top-level file count in `scripts/shared/` is 23 files + 3 subdirs (`.retired`, `emitters`, `tests`); "41 files" likely counts files recursively (e.g. includes `.retired/` contents). Not verified — do not treat the count as a top-level file count.
- **`scripts/core/__init__.py`** is empty (0 bytes) — no docstring; purpose left as NO SOURCE FOUND.
