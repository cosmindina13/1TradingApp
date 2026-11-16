## 0. Prior proposals — what I adopt, what I refute

**Adopt (verbatim/explicit):**
- **A§1–§2, B§1–§2:** One global processed-data layer in `TradingTools/data/replaydata.duckdb` (session store; not `historicaldata.duckdb`) — global facts derived once, per-section interpretations separate; `bars_1min` remains the raw source of truth.
- **A§2 “A new day, with ZERO code change”:** day = drop under `data/incoming/<YYYY-MM-DD>/`; window = data row in a window/catalog table (so `1-2:30pm` is a registry row, not a bespoke folder/schema).
- **A§2 invariants/idempotency, B§2:** schema-enforced keys/constraints (no section-named tables for global facts), PK-keyed idempotent loads (delete-then-insert or conflict-upsert scoped per date/window), and `load_ledger`/hash provenance so reruns are no-ops or auditable rebuilds.
- **B§4 Phase 0 (gate, not feature):** lock data source first with exact acceptance `[(19161, datetime(2026, 9, 15, 23, 59))]` on `bars_1min` (`instrument='NQ'`) and record 07-31/08-05/08-11 as excluded rollover days, not missing (facts pre-measured 2026-11-12).
- **A§3(d), C§0:** line/template schema carries stable ids, `t` (UTC, literal), `kind/scope`, optional `price`, `units:"ticks"`, versioned; refuse unknown higher versions (no silent coercion). UI/agent state must be file-based (agent has no screen).

**Materially differ (improve/refute):**
- **Delivery (vs A§3, B§3/§5):** reject A’s single inline-payload-only page and B’s `fetch()`-primary sibling-JSON / `http.server` fallback. Ship `file://`-safe dual-write: small HTML shell + classic `<script src>` sidecars for browser plus `.payload.json` for agent with byte-equality assert and hard size budgets (avoids A’s day-40 inline ceiling and B’s blocked `file://` read path).
- **Migration authority (vs A§2, B§4):** reject “294 JSON as source of truth” and “promote 09-10am manifest as schema”. Canonical derivation is `bars_1min` + window defs; regenerate/replace scattered normalized JSON as exports. Import only irreducible interpretation (signals/flags) into section-scoped rows with provenance — manifests/file lists cannot define grain/meaning.
- **Units/tick spec (vs A§3 constant, B§3(b)):** reject hardcoded tick constants and B’s incorrect “1 tick = 0.5 index points”. Use `instrument_spec`-driven conversion at compute boundary (NQ 0.25 pt/tick, 4 ticks/pt); report/measure in ticks (integers) only — prevents silent 2× unit drift.
- **State handshake (vs A§3(e), B§3(e)):** reject “single `chart_state.json` moved from Downloads” and unverifiable beside-HTML writes. Use explicit commit + hashed drop/inbox (`rev`, `payload_rev`, UTC timestamp) with stale/duplicate refusal so the agent reads the newest valid state, never infers from HTML/viewport/screenshots.
- **Build/scale (vs A§4, B§4, C§4):** build `1-2:30pm` early on the global layer (data proven 90/90 bars × 17 dates) but only after schema+window contract and renderer budgets are fixed; prove a second consumer before mass deletion/migration; enforce per-tool/page budgets and registry modularity to prevent 4.9 MB blob/scatter recurrence.

VERDICT ON A: partly sound — strongest data-layer/keys/idempotency framing, but inline-only delivery and JSON-as-migration-authority recreate scale and trust failures.
VERDICT ON B: partly sound — useful gate/discovery diagnosis, but its core read path and unit claim are self-refuting (`file:// fetch` fragility, wrong NQ tick size).
VERDICT ON C: partly sound — corrects A/B on delivery, units, and state trust, but over-specifies mechanisms; keep its principles, not every artifact/layout choice.# D.1 — Data layer (global processed store)

## 1. Verdict on the global layer

**Verdict: YES — adopt a global processed-data layer now (conditional only on keeping legacy JSON as read-only fallback during migration).**

**Decision rule**
- If a derived fact is computed from `bars_1min`/session data and consumed by >1 section, report, or future agent workflow, it is **global** and must live in one canonical store.
- If an artifact is a presentation-specific render (static HTML/markdown/chart payload for one section view), it is **per-section output** and may be materialized, but never be the source of truth.
- Per-section scattered JSON is acceptable only as a disposable cache/materialized view regenerated from the global layer; it must not be hand-edited or treated as authoritative.

**What breaks between now and 30–50 days of data (current state → failure modes)**
- **File scatter and duplication:** 294 JSON files / 9.6 MB today, with 182 inside `09-10am_open` alone and `event_data/normalized/<event>/<YYYY-MM-DD>.json` spread across ~20 dates × 8+ events. At 30–50 usable days this trends toward ~500–900+ small files and growing maintenance cost: discovery, globbing, partial reads, and merge logic get slower and more error-prone.
- **No single source of truth / drift risk:** per-section manifests (`09-10am_open/event_data/manifest.json` exists; pattern is only starting) will diverge in schema, naming, and completeness. Cross-section comparisons (07-09am, 09-10am, 10-11am, 11-12am, 12-1pm, future 1-2pm/1-2:30pm) become join problems over files instead of queries.
- **Incomplete global feature store:** `market_features_30m` has only 255 rows / 17 dates and 5 aggregate columns (`volume_total, net_points, range_points, path_points, efficiency`) with no OHLC and no per-minute detail, while `bars_1min` is rich (19,161 rows, 25 cols, 100% populated: delta, cvd, spread, spread_bps, weighted_mid, buy/sell volume, book imbalance/depth, liquidity_score_0_10, vwap_dev_bps, large_trade_count, max_trade_size; median range 10.75 pts, max 210.25). Analysis will keep bypassing the “global” table and re-deriving from raw bars or ad-hoc JSON.
- **Artifact bloat hides data issues:** outputs like `07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` (4.9 MB) vs `07-09am.html` (50 KB) show presentation weight; without a canonical processed layer, fixing/regenerating views means re-reading scattered inputs.
- **Operational fragility:** only 17/20 dates have intraday sessions (07-31/08-05/08-11 are overnight-rollover days with NO session) and `bars_1min` max bucket is 2026-09-15 23:59 (instrument NQ). A global layer makes “usable date” and completeness explicit (e.g. 13:00–14:30 UTC has 90/90 bars on all 17 usable dates) instead of rediscovered per script.

**Conclusion:** centralize processed, queryable facts in DuckDB; keep file outputs as regenerated views. This is required before adding the missing 1-2pm/1-2:30pm section and scaling to 30–50 days.

## 2. Data layer design

**Store choice (decisive): DuckDB `TradingTools/data/replaydata.duckdb` as the canonical processed store.**
- Rationale: session data already lives in `replaydata.duckdb` (not `historicaldata.duckdb`); `bars_1min` (NQ, 19,161 rows, 25 cols) is the measured raw fact table; DuckDB supports idempotent upserts/merges, fast window aggregates, and single-file portability for `file://` workflows. Static HTML/markdown remain output-only; AI/chart state must be readable from saved data files/tables, never screenshots.

**Tables / keys (global, normalized, UTC-literal)**
| Table | Grain / Primary key | Purpose | Written by |
|---|---|---|---|
| `usable_trading_days` | `(instrument, trade_date_utc)` | Explicit calendar of dates with intraday session; excludes rollover/no-session days (07-31/08-05/08-11 pattern). Flags completeness windows (e.g. `complete_1300_1430`). | Global ingest/validation |
| `bars_1min` (existing raw) | `(instrument, bucket)` | Immutable raw minute bars; source for all derivations. Never overwritten except controlled raw reload. | Raw ingest only |
| `event_daily` | `(instrument, event_name, trade_date_utc)` | Normalized per-day event facts replacing `event_data/normalized/<event>/<YYYY-MM-DD>.json`. Stores timestamps (UTC text/timestamp), key prices/levels, metrics, and `source_version/hash`. | Global compute |
| `section_window_features` | `(instrument, section_name, trade_date_utc, window_start_utc, window_end_utc)` | Canonical per-section/day aggregates (OHLC from bars, volume/delta/cvd, range/path/efficiency, spread/liquidity/vwap stats) derived from `bars_1min`. Replaces reliance on scattered per-section JSON and thin `market_features_30m`. | Global compute |
| `baselines` (existing, evolved) | `(instrument, section_name, metric_name, window_spec)` | Stable baseline stats; versioned rows or `as_of` metadata for reproducibility. | Global compute (after sufficient days) |
| `ingest_runs` | `(run_id)` + unique `(instrument, source_max_bucket, pipeline_version)` | Idempotency/audit: what was ingested, row counts, dates added/skipped, checksum/version. | Global ingest |
| `artifact_manifest` (optional but recommended) | `(instrument, section_name, trade_date_utc, artifact_type, artifact_path)` | Index of generated reports/HTML/MD outputs; outputs stay file-based but discoverable. | Render step |

**What is written once globally vs per section**
- **Global (canonical, write-once per day/run, upserted):** usable-day detection; validation/completeness flags; all derived event and window features computed from `bars_1min`; baselines; ingest/run metadata. This is the only source another script/agent must trust.
- **Per section (non-canonical):** report templates, static HTML/markdown renders, and any legacy JSON emitted for compatibility. These are pure functions of global tables + template/version and can be deleted/regenerated without data loss. Per-section `manifest.json` may remain as a pointer/cache but must reference global keys (`instrument,event/section,trade_date_utc,source_version`) rather than own facts.
- **Never per section:** raw bar storage, tick/point conversion logic, or duplicated normalized event facts.

**Migration and back-compat (incremental, no flag day)**
1. **Introduce schema additively** in `replaydata.duckdb` (`CREATE TABLE IF NOT EXISTS` + views) without breaking existing readers of `bars_1min`, `market_features_30m`, `baselines`.
2. **Dual-read compatibility layer:** readers prefer `event_daily` / `section_window_features`; if missing for a requested key/date, fall back to legacy `event_data/normalized/.../*.json` and per-section manifests, then log/record a backfill candidate. Existing scripts continue to work.
3. **Backfill idempotently:** one-off importer scans legacy JSON/manifests and upserts by natural keys with `source_path` + content hash; reruns produce no duplicates.
4. **Parity checks before cutover:** for sampled dates/sections, compare legacy JSON values vs global tables (counts, timestamps UTC, price/point metrics). Cut a section to “global-first” only when parity passes.
5. **Deprecate writes, then reads:** stop producing new scattered normalized JSON once global writes are verified; keep read fallback for a bounded period, then remove.

**Idempotency**
- All global writes use deterministic natural keys and `INSERT ... ON CONFLICT DO UPDATE` (or delete+insert within a transaction per key batch) keyed by `(instrument, event_name/section_name, trade_date_utc[, window])`.
- Store `pipeline_version`, `computed_at`, and `source_max_bucket`/input hash; a rerun with same inputs is a no-op or identical overwrite.
- Raw completeness is derived from `bars_1min` (e.g. expect 90/90 for 13:00–14:30 UTC on usable days); ingest never fabricates missing sessions (overnight-rollover no-session days remain excluded).

**New day ingestion with zero code change**
- **Trigger:** scheduled/manual run of a single ingest command/script reads `SELECT max(bucket) FROM bars_1min WHERE instrument='NQ'` and compares against `ingest_runs`/`usable_trading_days`.
- **Discover:** detect new `trade_date_utc` partitions present in raw bars; evaluate session/usability rules (include only dates with intraday session; mark known completeness windows like 13:00–14:30 = 90/90 when satisfied).
- **Compute:** for each new usable date, run the same configured set of event/section definitions (including newly added sections such as 1-2pm/1-2:30pm once defined in config/data, not code branches per day) to populate `event_daily` and `section_window_features` from `bars_1min`’s rich 25-column data.
- **Upsert + record:** write results and an `ingest_runs` row; regenerate affected per-section artifacts/manifests from global tables. Re-running the same day is safe (idempotent). No per-date code edits, no new JSON folders, no manual manifest wiring.

**Measurement/units guardrail (global, enforced once):** store and compute in points/ticks consistently with measured NQ tick = 0.25 points (`ticks = points/0.25`, `$ = ticks*$5 = $20/point`); never assume 0.5 pt/tick. All timestamps stored/interpreted as UTC literals.
## 3. Analysis tool technology + architecture

### Stack (justified, <=5 lines)
- **Python 3 + DuckDB**: query `bars_1min`/session data, compute tick deltas (`ticks = points / 0.25`), and generate artifacts deterministically.
- **Static modular HTML + Plotly.js (file://)**: stacked per-day subplots with native shapes/rangeslider events; no server/runtime dependency, matches current static output model.
- **Vanilla ES modules (`chart_core/`) + JSON sidecars**: small shared JS libs for sync, measurement, persistence, and state export; scales by composition, not by one giant file.
- **Markdown/JSON read-back artifacts**: agent-consumed state files replace screenshots.

### Required behaviors
- **(a) Vertical lines shared across per-day stacked charts:** A single `annotations` model in shared state stores line definitions (`id`, `time_utc`, `label`, `scope=global|template`). On render/update, `chart_core/sync.js` applies the same x-shape to every day subplot (normalized to each day’s session axis) so one edit propagates everywhere.
- **(b) Measuring an interval between lines:** Two placed markers (e.g. `09:50`, `10:10`) define an interval object with `peak` marker (`10:00`). `chart_core/measure.js` computes span/offsets in bars and **ticks** (`(p2-p1)/0.25`, NQ tick=0.25pt, $20/pt informational only) plus avg tick spike over the window; results render in an overlay and are written to state.
- **(c) Front end knowing which days are ACTUALLY on screen:** Each day panel is a tracked container; `IntersectionObserver` + explicit include/exclude toggles maintain `active_days` (and `loaded_days`) in memory and persist it. Exports/read-back always include this visibility set so analysis reflects what the user sees.
- **(d) Persisting/reloading line templates from disk:** Templates are plain JSON files (e.g. `chart/templates/<tool_or_global>.json`) containing named line sets/interval presets. UI actions Save/Load read-write via generated/downloaded JSON (file://-safe export/import flow) and Python can pre-seed templates at generation time.
- **(e) Front end -> file -> agent read-back with no screenshots:** Every meaningful interaction updates and exports `state.json` (active days, cursor/viewport), `annotations.json` (lines/intervals/templates), and `summary.md` (human/agent-readable facts: interval ticks, peak, selected days). The AI reads these saved files only—never screenshots.
- **(f) Scaling to many future tools without one giant file:** Per-tool package: `tools/<tool>/generate.py` (data), `view.html`, `view.js`, `schema.json`, optional `summary.py`; all depend on shared `chart_core/` primitives and a tool manifest. New tools add folders/modules, not edits to a monolith.

### Direction units and rich order-flow columns
- **Direction is measured in ticks, not dollars** (`ticks = Δprice / 0.25`; NQ=0.25pt/tick). All interval/move readouts and saved summaries report ticks (points optional, dollars omitted).
- **§3 uses rich order-flow columns selectively, on-demand:** `bars_1min` fields (`delta`, `cvd`, `spread`, `buy/sell volume`, `book imbalance`, `depth`, `liquidity`, `vwap_dev_bps`, `large_trade_count`, `max_trade_size`) are available to tool data adapters and rendered as optional overlays/panels for context. Default view stays price+structure for direction/tick measurement to avoid clutter and blob-like pages; OF columns explain *why* a move occurred, not the measurement unit.
## 4. Build order

_TBD_

## 5. Where I disagree with prior art

_TBD_

## 6. Risks, open questions, what I would verify first

_TBD_
