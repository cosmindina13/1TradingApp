# Slice S12 — census of `TradingTools v2/tests/` + v2 root files + `data/` subdirs + `docs/`

- Slice: S12 (FINAL slice of the v2 map)
- Areas: `TradingTools v2/tests/`, `TradingTools v2/` root files, `TradingTools v2/data/` immediate subdirectories (.role only), `TradingTools v2/docs/`
- Date: 2026-12-12 UTC
- Status: **COORDINATOR VERIFIED 2026-12-12** (tests 18/18, v2 root 5/5 excl. _paths, docs 17/17 exact vs disk; data/ subdirs confirmed .role-less, no DB opened). Coordinator-added discrepancy: root_manifest.json role texts (e.g. miniend/raw "S7 Tier0 RAW: incoming drops + backlog + verbatim fills + archive (immutable)") have drifted from on-disk .role texts ("S7 consolidation 2026-12-10: miniend/raw") — freeze test checks non-empty/no-TODO only, so this drift is invisible to the gate.
- Depth limit: one level everywhere; no database/`.db` file was opened or read in any case.

## Folder: `TradingTools v2/tests/`

### Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker for the tests area | `.role`: "C4: guards at ROOT (was miniend/tests/)" |
| `_probe_paths.py` | file | P1.2 probe: which `_paths.py` / `etl.config.py` constants exist on disk right now | docstring: "P1.2 probe: which _paths.py / etl.config.py constants exist on disk right now?" |
| `_scan_context.py` | file | P1.2: sample the actual context lines for each literal so the sweep is surgical | docstring: "P1.2: sample the actual context lines for each literal so the sweep is surgical." |
| `_scan_kinds.py` | file | P1.2: classify each literal occurrence as CODE (sweep) vs PROSE (leave) | docstring: "P1.2: classify each literal occurrence as CODE (sweep) vs PROSE (leave)." |
| `_scan_literals.json` | file | NO SOURCE FOUND (JSON data file — no docstring or head comment) | file is JSON data (no docstring) |
| `_scan_literals.py` | file | P1.2 scan: inventory every absolute `E:/` literal inside TradingTools v2 `.py` files | docstring: "P1.2 scan: inventory every absolute E:/ literal inside TradingTools v2 .py files." |
| `test_assemble_stage.py` | file | Stage test for assemble — per-section archived docs (BUILD_LOG 40), hand-derived expectations | docstring: "test_assemble_stage — per-section archived docs (BUILD_LOG 40)." |
| `test_foundation.py` | file | Foundation self-test for the TradingTools v2 miniend tree — path resolution (6 tests, stdlib + pytest, READ-ONLY) | docstring: "Foundation self-test for the TradingTools v2 miniend tree — path resolution." |
| `test_handoff_stage.py` | file | Stage test: handoff (end-prep stage 10, BUILD_LOG 48) | docstring: "Stage test: handoff (end-prep stage 10, BUILD_LOG 48)." |
| `test_legacy_index_pipeline.py` | file | End-to-end gate: legacy Trading_Index round-trip (parse → write → roundtrip → db commit/census) | docstring: "test_legacy_index_pipeline.py — end-to-end gate: legacy Trading_Index round-trip." |
| `test_load_predictions_stage.py` | file | Gate for the `load_predictions` stage (markdown → predictions) | docstring: "test_load_predictions_stage.py — gate for the `load_predictions` stage (markdown -> predictions)." |
| `test_paths_resolve.py` | file | P1.2 — prove that every path constant resolves to something that EXISTS on disk | docstring: "P1.2 — PROVE that every path constant resolves to something that EXISTS on disk." |
| `test_render_trades_stage.py` | file | Gate for the `render` stage (leaf zero of the tracer) | docstring: "test_render_trades_stage.py — gate for the `render` stage (leaf zero of the tracer)." |
| `test_segment_predictions_stage.py` | file | Gate for the `segment_predictions` stage (trade → prediction linking) | docstring: "test_segment_predictions_stage.py — gate for the `segment_predictions` stage (trade→prediction linking)." |
| `test_sweep_stage.py` | file | Stage test: sweep (final auto-grid sweep, BUILD_LOG 49) | docstring: "Stage test: sweep (final auto-grid sweep, BUILD_LOG 49)." |
| `test_tree_frozen.py` | file | Gate P2.4: prove the v2 tree matches the frozen spec | docstring: "test_tree_frozen.py — gate P2.4: prove the v2 tree matches the frozen spec." |
| `test_verify_stage.py` | file | Stage test: verify ladder (BUILD_LOG 49) | docstring: "Stage test: verify ladder (BUILD_LOG 49)." |
| `test_wrap_predictions_stage.py` | file | Gate for the `wrap_predictions` stage (Predictions block) | docstring: "test_wrap_predictions_stage.py — gate for the `wrap_predictions` stage (Predictions block)." |

### Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `__pycache__` | dir | NO SOURCE FOUND (auto-generated Python bytecode cache — evident from `.pyc` names only, not from any in-dir source) | (pycache artifacts) |
| `fixtures/` | dir | NO SOURCE FOUND (no `.role`/README in dir) — names only, per task scope | `fragments`, `predictions_2026-11-26_all.json`, `predictions_2026-11-26_first_event.json` |

## Folder: `TradingTools v2/` (root files)

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.gitignore` | file | Tracks the v2 build output deliberately while keeping data and caches untracked ("Track the build, keep the data out") | comment: "# TradingTools v2 build output — tracked deliberately."; "# Track the build, keep the data out." |
| `.role` | file | Role marker for the v2 root | `.role`: "target_root" |
| `NEXT_SESSION.md` | file | Build handoff doc for the next session (2026-12-08 → 2026-12-09 UTC) | title: "# NEXT SESSION — TradingTools v2 build handoff" |
| `OPEN_ISSUES.md` | file | Open issues for the TradingTools v2 data layer (deferred during the 2026-12-08 population run) | title: "# OPEN ISSUES — TradingTools v2 data layer" |
| `root_manifest.json` | file | Frozen v2 tree manifest — nodes with `path`/`role`/`source` per S1_FINAL.md §2 (checked by `test_tree_frozen.py`) | JSON: `"spec": "S1_FINAL.md §2"`; `"nodes": [{"path": ..., "role": ..., "source": ...}]` |

Note: `_paths.py` excluded per task (already mapped in S01); directories skipped per task.

## Folder: `TradingTools v2/data/` (immediate subdirectories, `.role` only)

| name | type | purpose (one line) | evidence |
|---|---|---|---|
| `duckdb/` | dir | NO SOURCE FOUND (no `.role` file in dir) | no `.role` present |
| `parquet/` | dir | NO SOURCE FOUND (no `.role` file in dir) | no `.role` present |
| `raw/` | dir | NO SOURCE FOUND (no `.role` file in dir) | no `.role` present |
| `staging/` | dir | NO SOURCE FOUND (no `.role` file in dir) | no `.role` present |

## Folder: `TradingTools v2/docs/`

### Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker: v2-root archive; preserved/ holds foundational plan history exported at the 2026-12-12 S7 split; canonical working docs live in `miniend/docs/` | `.role`: "docs/ — v2-root archive: preserved/ holds foundational plan history exported at the 2026-12-12 S7 split. Canonical working docs live in miniend/docs/ (INDEX.md there is the map)." |
| `normalized_fills_staging.md` | file | Normalized fills staging — explicitly not canonical | title: "# Normalized fills staging — NOT CANON" |
| `p0_1.md` | file | P0.1 — DB-root pin (FREEZE) | title: "# P0.1 — DB-root pin (FREEZE)" |
| `p0_2.md` | file | P0.2 — One CSV parser, session_id fingerprint, corpus root | title: "# P0.2 — One CSV parser, session_id fingerprint, corpus root" |
| `p0_3.md` | file | P0.3 — Plan-drift patch | title: "# P0.3 — Plan-drift patch" |
| `p1_1.md` | file | Gate P1.1 — Code Copy (MATERIAL) | title: "# P1.1 — Code Copy (MATERIAL)" |
| `p1_2.md` | file | P1.2 — Path sweep | title: "# P1.2 — Path sweep" |
| `p1_3.md` | file | P1.3 — Legacy proof-of-equivalence | title: "# P1.3 — Legacy proof-of-equivalence" |
| `p2_2.md` | file | P2.2 — Pointer audit before freeze | title: "# P2.2 — Pointer audit before freeze" |
| `p2_4.md` | file | P2.4 — Tree freeze | title: "# P2.4 — Tree freeze" |
| `p3_3.md` | file | P3.3 — Template + schema freeze (S1-G6) | title: "# P3.3 — Template + schema freeze (S1-G6)" |
| `p4_1a.md` | file | P4.1a — BUILDUP_MIN_TICKS: single-source declaration | title: "# P4.1a — BUILDUP_MIN_TICKS: single-source declaration" |
| `p4_1b_schema.md` | file | P4.1b — bars_1min schema documentation + constant-column census | title: "# P4.1b — bars_1min schema documentation + constant-column census" |
| `p4_1c.md` | file | P4.1c — Sell-gate two-owner record + examples census | title: "# P4.1c — Sell-gate two-owner record + examples census" |
| `p4_2_delete_plan.md` | file | P4.2 — Delete gate (`S1-G10`) — PLAN ONLY, NOT EXECUTED | title: "# P4.2 — Delete gate (`S1-G10`) — PLAN ONLY, NOT EXECUTED" |
| `s6_g0h.md` | file | S6-G0h — Provenance Fields for 9 Skills | title: "# S6-G0h — Provenance Fields for 9 Skills" |
| `trade_format_filter.md` | file | Trade format filter — sign-off that nothing was uploaded | title: "# Trade format filter — nothing uploaded, this is the sign-off" |

### Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `preserved/` | dir | NO SOURCE FOUND (no `.role`/README in dir; `.role` in `docs/` only says "preserved/ holds foundational plan history exported at the 2026-12-12 S7 split") — names only, per task scope | `active_EDITING_SCRIPTS_LOOP.md`, `Archive`, `BUILD_LOG.md`, `PIPELINE_ORGANISER_SIMPLE.md`, `REFERENCE_INDEX.md`, `STEP9_SESSION_STORAGE_PLAN.md`, `TEMPLATES.md`, `UPDATE_5_5_PLAN.md` |

## Discrepancies / uncertain

- **`data/` subdirectories have no `.role` files** — all four immediate subdirs (`duckdb/`, `parquet/`, `raw/`, `staging/`) lack a `.role`; per the rule, purposes are written as NO SOURCE FOUND and no `.db`/database file was opened.
- **`docs/preserved/`** has no `.role`/README of its own; the only in-area statement of its purpose is the parent `docs/.role` line (quoted, not treated as the dir's own source).
- **`tests/_scan_literals.json`** is a data file with no docstring — left as NO SOURCE FOUND.
- **`tests/fixtures/` and `docs/preserved/`**: listed by name only, per task scope (no per-file purposes).
- **`root_manifest.json`**: purpose inferred from its own JSON structure (`spec: "S1_FINAL.md §2"`, nodes with `path`/`role`/`source`) and cross-referenced by `test_tree_frozen.py` docstring ("gate P2.4: prove the v2 tree matches the frozen spec"); no separate docstring exists in the file itself.
