# D.1 — Global Processed Data Layer

## 1. Verdict on the global layer

**Verdict: YES (CONDITIONAL on a strict “raw vs derived” boundary and idempotent ingest keys).**

**Decision rule (apply, no exceptions):**
- **YES** if derived artifacts are (a) keyed by `(instrument, session_date, event/window, resolution)` with a stable schema version, (b) produced by a single ingest/compute pipeline from `bars_1min` as the canonical raw store, and (c) consumed read-only by all sections (07-09, 09-10, 10-11, 11-12, 12-1, future 13:00-14:30, etc.).
- **NO** only if a section requires bespoke, non-reproducible manual annotations that cannot be expressed as deterministic transforms; those must live as an *annotation* table keyed to the same global keys, not as ad-hoc JSON trees.

**Why this is the right call now:** 294 JSON files / 9.6 MB (182 in `09-10am_open` alone) and `event_data/normalized/<event>/<YYYY-MM-DD>.json` (≈20 dates × 8+ events) is already scatter with duplicated schemas, implicit joins by filename/date, and no transactional ingest. Sections `07-09am,09-10am,10-11am,11-12am,12-1pm` exist but `1-2pm/1-2:30pm` does not yet — adding it under the current pattern multiplies per-event JSON fanout and guarantees drift.

**What specifically breaks between now and 30–50 days of data (17 usable today; 07-31/08-05/08-11 excluded as overnight-rollover, no session):**
1. **Join/consistency breakage:** per-date JSONs cannot enforce referential integrity or a single “day complete” state; partial writes leave silent gaps and sections will disagree on the same bucket/window.
2. **Schema/version drift:** each section/script can evolve its JSON shape independently; at ~30–50 days the cost of backfilling/re-normalizing N events × M days becomes O(N×M×scripts) with no single migration point.
3. **Performance & I/O churn:** hundreds→thousands of small JSON reads for cross-section reports; directory scans replace indexed seeks. 9.6 MB today scales linearly in files, not just bytes.
4. **Idempotent re-runs become fragile:** without primary keys/upserts, reprocessing a corrected day means “find and overwrite the right files” across scattered paths — easy to miss (manifest + normalized + section-local copies).
5. **Richer microstructure unusable:** `bars_1min` already carries 25 fully-populated columns (delta, cvd, spread, spread_bps, weighted_mid, buy/sell_volume, book_imbalance_0_5, bid/ask_depth_0_5, liquidity_score_0_10, vwap_dev_bps, large_trade_count, max_trade_size; median range 10.75 pts, max 210.25). Scatter JSONs cannot cheaply/selectively serve these; sections will either duplicate extracts or ignore signal.

**Non-negotiable:** `bars_1min` in `TradingTools/data/replaydata.duckdb` remains the **raw source of truth** (19,161 NQ rows, max bucket `2026-09-15 23:59`, 90/90 bars for 13:00-14:30 UTC on all 17 usable dates). `historicaldata.duckdb` is NOT a session store. All UTC, taken literally.

## 2. Data layer design

**Store:** **DuckDB** as the single processed-data store, co-located in `TradingTools/data/replaydata.duckdb` (same file as raw) under a clear schema namespace (e.g. `processed.*`) to keep raw (`bars_1min`, existing `market_features_30m` 255 rows/17 dates with volume_total, net_points, range_points, path_points, efficiency only; `baselines` 15 rows) and derived data transactional and joinable. One DB set, read by every section. JSON remains **export-only** (optional debug snapshots), never a read dependency.

**Tables/keys (illustrative, versioned):**
- `processed.ingest_state` — `PRIMARY KEY (instrument, session_date, pipeline_version)` plus `status`, `source_max_bucket`, `row_counts_hash`, `ingested_at_utc`. Gates “day complete”.
- `processed.features_window` — `PRIMARY KEY (instrument, session_date, window_id, schema_version)`; columns: OHLC-derived aggregates, range/path/efficiency/net, volume_total, and **selected richer `bars_1min` aggregates** (see use/defer). `window_id` examples: `07:00-09:00`, `09:00-10:00`, `10:00-11:00`, `11:00-12:00`, `12:00-13:00`, `13:00-14:30` (UTC) — covers existing sections and the not-yet-built 1-2:30pm with zero code fork.
- `processed.features_event` — `PRIMARY KEY (instrument, session_date, event_id, schema_version)` for event-scoped facts (replaces `event_data/normalized/<event>/<date>.json` and folds `manifest` semantics into queryable rows: `event_id`, `window_start_utc`, `window_end_utc`, `present bool`).
- `processed.features_bar_derived` (optional/materialized) — `PRIMARY KEY (instrument, bucket_utc, schema_version)` for per-minute derived metrics when needed; otherwise compute on-the-fly from `bars_1min`.
- `processed.annotations` — `PRIMARY KEY (instrument, session_date, scope_type, scope_id, key)` for any non-deterministic/manual notes, separated from deterministic features.
- `processed.schema_registry` — tracks `schema_version`, column set, and migration notes per table.

**Written once globally vs per section:**
- **Global (write-once per day/ingest run):** all `processed.features_*` rows computed from `bars_1min` for every configured window/event; `ingest_state`. No section writes processed facts.
- **Per section (read-only consumers):** queries/views and report rendering only. Section-specific logic = parameterized `window_id/event_id` + view definitions, not data copies. A new section is a new `window_id` config row/view, not a new store.

**`bars_1min` richer columns — use or explicitly defer:**
- **Use now (global aggregates per window/event):** `delta`, `cvd` (end/start & extrema), `buy_volume`/`sell_volume`, `volume_total` consistency, `spread`/`spread_bps` stats, `vwap_dev_bps` stats, `large_trade_count`, `max_trade_size`, `book_imbalance_0_5`/`bid_depth_0_5`/`ask_depth_0_5`/`liquidity_score_0_10` summaries, `weighted_mid` vs close where relevant. These are cheap group-bys over 90-bar windows (e.g. 13:00-14:30).
- **Explicitly defer (keep raw-only until a concrete consumer exists):** tick-level reconstructions, full per-bar microstructure replay in processed tables, and any second-by-second inference. Rationale: `bars_1min` already holds them at 100% population; materializing everything up front bloats schema/migrations without a proven section need. Access via views over `bars_1min` on demand.

**Migration and back-compat:**
1. **Introduce `processed.*` alongside existing tables**; do not drop/mutate `market_features_30m` or `baselines` initially. Backfill 17 usable dates from `bars_1min`.
2. **Dual-read period:** sections prefer `processed.*`; fall back to legacy JSON/`market_features_30m` only via an adapter layer that logs misses (to drive cutover).
3. **One-time importers:** deterministic scripts read `event_data/normalized/**` and `09-10am_open/event_data/manifest.json`, normalize into `features_event`/`annotations`, record `schema_version` and source path in metadata.
4. **Cutover gate:** per section, flip to processed-only when parity checks pass for all 17 dates; then archive/remove JSON reads (files may be retained as cold export). No “big bang” required.

**Idempotency:**
- All writes are **`INSERT ... ON CONFLICT DO UPDATE` (upsert)** on the declared primary keys; recomputing a day/window/event yields identical rows for the same `schema_version` + source `source_max_bucket`.
- Ingest runs in a transaction per `(instrument, session_date)` (or per batch) and updates `processed.ingest_state` only on success; partial failure leaves prior committed state intact.
- Exclude non-session days (07-31/08-05/08-11) explicitly in the calendar/config so “missing” is never fabricated.

**How a new day is ingested with zero code change:**
1. **Detect:** query `bars_1min` for `instrument='NQ'` sessions/dates where `max(bucket)` exceeds `processed.ingest_state.source_max_bucket` (or date not present) and the day has a valid session (not in exclusion list) — e.g. the 13:00-14:30 window reaches 90/90 bars.
2. **Compute:** a single parameter-driven pipeline iterates configured `window_id`/`event_id` definitions (data/config, not code forks) and computes `features_window`/`features_event` from `bars_1min`.
3. **Upsert + mark complete:** write derived rows and set `ingest_state` with `source_max_bucket = max(bucket)` for that session. Re-running is a no-op when hashes/buckets match.
4. **Consume:** all existing and future sections (including 1-2:30pm once configured) read by `window_id`/date — no per-section JSON creation, no script edits per new day. UTC-only throughout; NQ tick = 0.25 points (`ticks = points / 0.25`) applied consistently in derived metrics.