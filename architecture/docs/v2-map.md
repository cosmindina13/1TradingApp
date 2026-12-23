---
kind: v2-map
status: active
last_audited: 2026-12-20
root: E:/TradingApp
---

# TradingTools v2 -- whole-area map

This is the whole-area orientation map of `TradingTools v2/`, the map you read
BEFORE opening the canonical plan. It tells you what each top-level area owns, how
work moves through the tree, and where the boundaries are. It is NOT `S1_FINAL.md`,
NOT the `miniend/docs/INDEX.md` documentation home, and NOT a file inventory. Two
things it points at instead of duplicating: the canonical v2 map at
`TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md`
(+ MANIFEST in the same folder), and the documentation home at
`TradingTools v2/miniend/docs/INDEX.md`.

## Top-level areas

| Path | Owns | What lives there | What it is NOT |
|---|---|---|---|
| `_foundation/` | Build evidence / the record of the extraction | 13 entries: `06_datasource.json`, `06_datasource.tsv`, `COPY_MANIFEST.md`, `COPY-PROBE-RESULT.md`, `DEAD-PATH-FOUND.md`, `fills-census.md`, `OWNER-RULINGS.md`, `path-audit.md`, `pointer-audit.md`, `role-audit.md`, `root_manifest.json`, `TOOLING-GAP-MEASURED.md`, `tooling-inventory-gap.md` | A frozen record, not live code |
| `_loop/` | Loop bookkeeping only | 2 files: `loop_state.py`, `loop_state.json` | Not a section pipeline |
| `_plan/` | Plan artefacts | `briefs/`, `manifests/` (TSVs 00-08: source inventory, fill sources, clock offsets, verbatim packages, survivor map, datasource, path ledger, overlay; plus `manifests/03_reconciliation/`), `13_STRUCTURE_CONTRACT.md` (survives G10); `.role` present | Not runtime; not the canonical `S1_FINAL.md` map |
| `data/` | Output store | `duckdb/`, `parquet/`, `raw/`, `staging/`; `duckdb/` holds `global_processed.duckdb` (20,721,664 B), `perf.db` (557,056 B), `perf.db.bak_20261209_002755`, `historicaldata.duckdb`, `news_sentiment.duckdb`, `_obv_test.duckdb`; `raw/` holds `_out/`, `sessions-11_26/`, `sessions-12_04/`, `TradingWorkflow/` | Not part of the frozen tree: git-ignored (`TradingTools v2/**/data/`) |
| `docs/` | v2-root archive | `preserved/` (foundational plan history exported at the 2026-12-12 S7 split); phase notes `p0_1.md` ... `p4_2_delete_plan.md`, `s2_*.md`, `s5_g1_script_census.md`, `s6_g0h.md`, `section_docs_import.md`, `trade_format_filter.md`, `LOOP_PLAN_ALIGNMENT.md`, `normalized_fills_staging.md`; `.role` says canonical working docs live in `miniend/docs/` | Not the documentation home (that is `miniend/docs/`) |
| `etl/` | ETL code at ROOT | `config.py`, `build_obv_mfi.py`, `_run_obv_test.py`, `trades_report/` (the 12-stage tracer: `parse_grid_csv.py`, `csv_to_index_md.py`, `create_trades_schema.py`, `serialize.py`, `session_aggregator.py`, `session_queries.py`, `commit_trades.py`, `review_trades.py`, `upload_reports.py`, `upload_session.py`, `export_normalized_fills.py`, `trade_format_filter.py`, `migrate_index_md.py`, `stages/`, `config.yaml`, `PLAN.md`, `README.md`) | Not a section pipeline; not `scripts/` |
| `index/` | Declared node ("NEW rewritten master index: Trading_Index.md + generated sessions.tsv") | Contains ONLY `.role` -- declared, empty today | Not built |
| `miniend/` | "4 grains + nested rules/evidence, ONE store (O4)" | `docs/`, `processed/`, `raw/`, `reports/`, `rules/`, `trading_sessions/` (matches the manifest's S7 consolidation) | Not the whole of v2; not v1's `TradingTools/miniend` |
| `Plans/` | Plan history and the canonical v2 map | `Approved plan (not started)/`, `Archive/`, `completed plans/`, `Instruction_short_term.md`, `New folder/`, `TRADING_SESSION_SKILLS.md`; canonical map `Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md` (+ MANIFEST beside it) | Not runtime; do not duplicate its content here |
| `reference/` | "ONE node, THREE typed children (A5)" | `lookup/` (pointer stubs + lookup tables, C8: pattern-log, perf-db-schema, trading-reference, trade-analysis), `content-library/`, `pointer-map/` (`skill-pointer-map.json` -- 12 dead pointers, I7 -- + `junction-registry.json`) | Not live code |
| `scripts/` | "extracted scripts: live/, shared/, shared_features/, charttools/, sections/, pipeline/, tests/, docs/" | orchestrator, pipeline, sections, shared, shared_features, core, charttools, live, tools, `docs/` (empty), `tests/` (empty), `_shared/`, `_bootstrap.py`, `skills-canon/` -- see line-level map below | Not ETL (that is `etl/` at root) |
| `tests/` | "C4: guards at ROOT (was miniend/tests/)" | `test_foundation.py`, `test_assemble_stage.py`, `test_card_projection.py`, `test_checkability.py`, `test_citation_shape.py`, `fixtures/`, `_probe_paths.py`, `_scan_context.py`, `_scan_kinds.py`, `_scan_literals.py` + `_scan_literals.json`; includes the P2.4 gate `test_tree_frozen.py` | Not section tests (those live under `scripts/sections/<window>/tests/`) |
| `_paths.py` | Root path resolver module (single import for v2 paths) | One module at v2 root | Not a package |
| `root_manifest.json` | Frozen-tree manifest | `count` 50, `spec` "S1_FINAL.md §2", `generated_utc` 2026-12-08T23:54:23Z, `amended_utc` "2026-12-10 (S7 consolidation: miniend = raw/processed/reports/rules/templates)" | Not a complete inventory (see the blind spot below) |
| `.role` | The frozen-tree marker at v2 root | The marker file; `.role` also sits in `docs/`, `etl/`, `index/`, `miniend/`, `reference/`, `scripts/`, `tests/`, `_plan/` | Not configuration |
| `.gitignore` | Build-output tracking policy | Comment "TradingTools v2 build output -- tracked deliberately."; re-includes `!TradingTools v2/`, `!TradingTools v2/miniend/`, `!TradingTools v2/miniend/**`, `!TradingTools v2/Plans/`; then re-ignores `TradingTools v2/**/*.duckdb`, `**/*.parquet`, `**/__pycache__/`, `**/*.pyc`, `TradingTools v2/**/data/` | Not a directory marker |

### Frozen-tree mechanics

`root_manifest.json` lists 50 nodes under `spec` "S1_FINAL.md §2", generated
2026-12-08T23:54:23Z and amended 2026-12-10 for the S7 consolidation. Its top-level
roles are quoted verbatim in the table above. The frozen-tree enforcement is three
things together: `.role` markers, `root_manifest.json`, and the P2.4 gate
`TradingTools v2/tests/test_tree_frozen.py`.

`.role` markers are present in the root and in `docs/`, `etl/`, `index/`, `miniend/`,
`reference/`, `scripts/`, `tests/`, `_plan/`, and ABSENT in `_foundation/`, `_loop/`,
`data/`, `Plans/`.

The manifest's blind spot (D8): it does not mention `_foundation`, `_loop`, `data`,
`docs`, `Plans` or the root files. Several manifest nodes are declared-but-empty on
disk today: `index/`, `scripts/docs/`, and `scripts/tests/` hold only `.role`.
Separately, `data/` is git-ignored by design -- `.gitignore` re-ignores
`TradingTools v2/**/data/`, `*.duckdb`, `*.parquet`, `__pycache__`, `*.pyc` -- so it
is not part of the frozen tree.

## Line-level map of `scripts/`

| Child | Owns | Real entry files / contents |
|---|---|---|
| `orchestrator/` | Section orchestration | `__init__.py`, `run.py`, `run_all.py`, `run_reports.py` |
| `pipeline/` | "278 copied pipeline scripts (P1.1)": per-section dirs `07-09am_open`, `09-10am_open`, `10-11am_open`, `11-12am_open`, `12-1pm_open`, `1-230pm_open` + `core/`, `shared/`, `shared_features/`, `scribe_v1/`, `docs/`, `findings/`, `tests/`, notes and testing dirs | `contract_validator.py`, `parse_day_file.py`, `verify_section_compiles.py`, `_render_census.py` + `_census_sites.json` |
| `sections/` | "6 section-packages, VERBATIM, 493 non-pyc -- IN10": the six window packages + `findings/` (`start_of_hour_all.json`). Each package: `run_section.py`, `section.meta.json`, `README.md`, `pipelines/`, `renderers/`, `reports/`, `docs/` (and varies: `tools/`, `tests/`, `chart/`, `findings/`, `render_parts/`, `schemas/`, `context/`, `event_data/`, `event_1100_*`) | `sections/<window>/run_section.py` is the ONLY root entrypoint in each package |
| `shared/` | Shared analysis spine (41 files, P9): anchors, consumption, coverage, event phase, measurements, opening shape, population, SMC events, spikes, start of hour, structure, trend, window registry | `population.py`, `window_registry.py`, `spike_builder.py`, `smc_events.py`, `emitters/spike_section_payload.py`, `LEG_SCHEMA.md` |
| `shared_features/` | Shared features and grading (77 files, P9); its own `run_section.py`; registered in `contracts.toml` as `[sections."shared_features"]` -- also unadopted | `run_section.py`, `features.py`, `grading.py`, `coverage.py`, `migrate.py`, `nulls.py`, `renderers/`, `reports/`, `tests/`, `news_sentiment/`, `DECISIONS.md`, `README.md` |
| `core/` | Shared core: payload/card projection, checkability, citation shape, commits, EOD/T4 writes, facets, parity, store, tool registry | `tool_registry.py`, `card_project.py`, `checkability.py`, `citation_shape.py`, `store.py`, `parity.py`, `facet_query.py`, `flatten.py`, `eod_write.py`, `t4_write.py` |
| `charttools/` | "The global tool is one page. A section contributes a PAYLOAD and a FEATURE LIST, never a page." (76 files, P9) | `open_chart.py`, `serve.py`, `shell.py`, `pages/spike_chart.html`, `pages/vendor_smoke_http.html`, `sections/registry.json`, `sections/check_registry.py`, `sections/METADATA.json`, `CONTRACT.md`, `EDITING.md`, `SERVE.md`, `TOOLING.md` |
| `live/` | "A2 -- extracted at G1 BEFORE any archive": live query and classification tools | `query-ai/` (`_raccoon_query.py`, `session_startup.py` + 2 delete candidates), `event-classifier/`, `scribe/`, `event-list.md` |
| `tools/` | Migration, manifest, doc and audit utilities | `migrate_bars.py`, `migrate_derived.py`, `migrate_findings.py`, `migrate_shared_features.py`, `build_manifest.py`, `build_market_feature_baselines.py`, `apply_doc_ref_status.py`, `check_doc_claims.py`, `check_instructions.py`, `close_audit.py`, `doc_ref_provenance.py`, `fix_market_features_pk.py` |
| `docs/` | Declared node | Declared-but-empty: contains ONLY `.role` |
| `tests/` | Declared node | Declared-but-empty: contains ONLY `.role` |
| `_shared/` | Shared bootstrap helpers for scripts | `__init__.py`, `payload_core.py` |
| `_bootstrap.py` | Root script bootstrap (import path setup for section packages) | One module |
| `skills-canon/` | Canonical skill/rule namespace and pointer map | `rule-namespace.json`, `pointer-map/` |

## Data flow

```
raw drop                  ETL                          store                      analysis / scanners          renderers                    reports
------------------------  ---------------------------  -------------------------  ---------------------------  ---------------------------  ---------------------------
miniend/raw/incoming/     etl/trades_report/           data/duckdb/               scripts/sections/            renderers/                   sections/<window>/reports/
  (Grid CSV / user-note     parse_grid_csv.py            perf.db                    <window>/run_section.py     + scripts/charttools/        miniend/reports/
   drop zone, per-date      csv_to_index_md.py           global_processed.duckdb      (leans on                  pages/spike_chart.html       (day grain)
   subfolders)              serialize.py                   section_findings)            scripts/shared/)
miniend/raw/backlog/        session_aggregator.py        historicaldata.duckdb
miniend/raw/fills/raw/      commit_trades.py               news_sentiment.duckdb
  (15 byte-verbatim CSVs)   review_trades.py               (present, not the
miniend/raw/archive/        upload_reports.py               v2 evidence path)
                            upload_session.py --through all
```

1. Raw drops land in `TradingTools v2/miniend/raw/incoming/`, the live Grid CSV /
   user-note drop zone with per-date subfolders; `raw/backlog/`, `raw/fills/raw/`
   (15 byte-verbatim CSVs) and `raw/archive/` sit beside it.
2. ETL is `TradingTools v2/etl/trades_report/`, the 12-stage tracer:
   `parse_grid_csv.py` -> `csv_to_index_md.py` -> `serialize.py` ->
   `session_aggregator.py` -> `commit_trades.py` -> `review_trades.py` ->
   `upload_reports.py`, driven by `upload_session.py --through all`.
3. The store is `TradingTools v2/data/duckdb/`: `perf.db` (trades/metrics) and
   `global_processed.duckdb` (`section_findings` etc.); `historicaldata.duckdb` and
   `news_sentiment.duckdb` are present but are not the v2 evidence path.
4. Analysis and scanners are the section packages in
   `TradingTools v2/scripts/sections/<window>/`, entered only through
   `run_section.py` and leaning on `scripts/shared/`.
5. Renderers are `renderers/` in the section packages plus `scripts/charttools/`,
   which serves ONE global page `pages/spike_chart.html` and accepts payloads only.
6. Reports are rendered Markdown in each section's `reports/`, with the day grain in
   `miniend/reports/`.

## Where v2 evidence lives

v2 evidence is **DuckDB rows + rendered Markdown, NOT JSON artifacts**.

- `architecture/STATUS.md` (2026-12-12): `--section v2-miniend` is **NOT ADOPTED** --
  "v2 evidence is DuckDB rows + rendered MD, no JSON artifacts".
- `architecture/PLAN.md`: `v2-miniend` registered unadopted 2026-12-12; v2 adoption
  only when a v2 section starts emitting evidence JSON.
- `architecture/config/contracts.toml` `[sections."v2-miniend"]`: `evidence_dir = ""`,
  empty `ids`, and a note marking it **UNADOPTED** (evidence in DuckDB `perf.db` +
  rendered MD, no JSON artifacts). `--section v2-miniend` exits 2 cleanly by design.

No v2 JSON evidence schema gate exists today; do not claim one does.

## Boundaries and non-goals

- v2 is built beside frozen v1 (`TradingTools/`) for parity and rollback; it does not
  replace v1 in place.
- `Plans/` is plan history and holds the canonical `S1_FINAL.md` map; it is not
  runtime code.
- `_foundation/` is a frozen record of the extraction, not live code.
- `data/` is git-ignored output, not part of the frozen tree.
- `docs/` at the v2 root is archive; the canonical working docs live in
  `miniend/docs/`.
- v1's `miniend.*` schema registry governs v1 areas only, until a v2 section emits
  evidence artifacts.
