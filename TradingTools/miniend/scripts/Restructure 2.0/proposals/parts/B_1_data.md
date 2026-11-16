# B.1 — Data layer: verdict and design

Facts this section stands on (pre-measured 2026-11-12, not re-verified): 294 JSON files under
`miniend/scripts` (9.6 MB, 182 in `09-10am_open` alone), scatter pattern
`event_data/normalized/<event>/<YYYY-MM-DD>.json` across 20 dates x 8+ events. DuckDB
`market_features_30m`: 255 rows / 17 dates, only volume_total, net_points, range_points,
path_points, efficiency — no OHLC, no per-minute. `baselines`: 15 rows. `bars_1min` NQ:
19,161 rows, max bucket 2026-09-15 23:59. The 13:00–14:30 UTC window has 90/90 bars on ALL
17 usable dates (zero gaps). Five sections exist (07-09am, 09-10am, 10-11am, 11-12am,
12-1pm); no 1-2pm/1-2:30pm section yet. `09-10am_open/event_data/manifest.json` exists —
the per-section manifest concept already started organically. All times UTC, literally.

## 1. Verdict on the global layer

**Verdict: YES** — one global processed-data layer (one DB set) read by every section,
replacing per-section scattered JSON. Not CONDITIONAL. The conditions people usually attach
("wait until we have more sections") resolve in favor of YES, not against it:

- The evidence for fragmentation hurting us is already in hand at 17 usable dates, not
  hypothetical: 294 JSON files, 9.6 MB, and 62% of them (182) live in ONE section. That is
  not "each section owns its data"; that is one section having accreted a private blob while
  four other sections re-derive the same per-day aggregates locally. The scatter pattern
  `event_data/normalized/<event>/<date>.json` is a file-per-(event,day) join key encoded as
  directory names — a two-column database table, done badly.
- The existing global tables prove the concept but are too thin to carry sections:
  `market_features_30m` has 17 coarse rows/date with five scalar columns and no OHLC, no
  per-minute shape. `baselines` has 15 rows. Every section therefore re-reads `bars_1min`
  raw (19,161 rows) and re-computes the same windows. A global layer that only stores
  what `market_features_30m` stores today is not the decision being made; the decision is
  to make the global layer carry *section-grade* derived tables.

**Decision rule (explicit):** a table goes into the global layer iff the same computation
is (or will be) needed by two or more sections, OR it is computed over the whole session
rather than a section window (daily rollups, baselines, session spans). A table stays
section-local iff it encodes a section-private interpretation (event definitions, overlay
view state, section-specific thresholds). Anything in the second category that later turns
out to be shared gets promoted — one migration, one time, not a rewrite.

The proof the rule already fires: every section needs 30-minute window rollups, session
span, and baselines; every section re-implements them over `bars_1min` today. That is ≥2
consumers by definition, so those tables are global under the rule.

**What specifically breaks between now and 30–50 days of data.** Name the mechanisms, not
vibes:

1. **JSON fan-out is O(events × dates) in files.** At 20 dates × 8+ events we already have
   294 files. At 50 dates the same event set is ~700+ files; every "read all days for event
   X" becomes a directory walk over hundreds of small files, and every schema tweak (one new
   field in one event's JSON) forks the corpus into old-shape and new-shape files with no
   migration path. DuckDB gives the migration (`ALTER TABLE` / backfill) for free; file
   scatter gives silent heterogeneity.
2. **The manifest is already being reinvented per section.** `09-10am_open/event_data/
   manifest.json` exists; the other sections will each grow their own. Three sections in,
   we have three manifests with drifting keys and no cross-section query. At 30–50 days the
   cross-section comparison tooling (the whole point of Variant 1/2 analysis HTML) has to
   reconcile N ad-hoc manifests before it can draw a single graph.
3. **Per-section recomputation diverges.** Today five sections each compute window
   statistics over `bars_1min`; nothing guarantees section A's "net points in the hour" and
   section B's agree on the overlap minute. At 17 dates a human can eyeball it; at 50 days
   nobody can, and the cross-section comparisons in the new analysis tool become
   comparisons of locally-diverged formulas. One global table = one formula, computed once,
   versioned.
4. **The analysis tool needs a single query surface.** The Variant 2 requirement ("select a
   section, stack N days, draw vertical lines, measure average tick spike at a delimited
   time") is, at bottom, a parameterized SQL query over per-minute data plus a user-saved
   annotation set. With JSON scatter the tool must load + parse hundreds of files per render;
   with a global per-minute/derived table it is one filtered query. The 4.9 MB
   `section_overlay_2026-09-15_avgvol.html` (vs. 50 KB for the section report) is exactly
   this failure mode: data inlined per-render into a blob because no queryable store sat
   behind the chart.
5. **New-day onboarding multiplies.** Today adding one day means running each section's
   pipeline by hand and hoping the JSON shapes stay aligned. At 50 days that is 5 sections ×
   re-runs × manual verification, per day. The zero-code-change ingestion path in §2 makes
   this one command.
6. **Storage is NOT the breaking reason.** 9.6 MB of JSON vs 19k bars — disk is a non-issue at
   any horizon. Do not argue this on size; argue it on queryability, consistency, and
   fan-out. Anyone who says "it's only 10 MB" is right and answering the wrong question.

**What we do NOT claim:** one layer does not fix report quality or event logic. Those are
section-local concerns and stay local (§2 draws the line).

## 2. Data layer design

**Store: one DuckDB file — `TradingTools/data/replaydata.duckdb` — extended in place.**
Not a new database, not a second format. `replaydata.duckdb` is the session store (Fact 9:
`historicaldata.duckdb` is NOT the session store — routing the restructure through it would
put section data in the wrong store from day one). DuckDB is already the project's canonical
store per `architecture/ARCHITECTURE.md`, already holds `bars_1min`, `market_features_30m`,
and `baselines`; the global layer is new tables in the file the sections already read. One
file keeps backup = copy-one-file, and keeps single-writer semantics simple (see idempotency).

**Tables and keys.** Three tiers, keyed uniformly by `trade_date` (DATE, UTC day) and
`bucket` (TIMESTAMP, UTC) — UTC-only, taken literally, never converted:

| Tier | Table | Key | Grain | Source |
|---|---|---|---|---|
| L0 raw (exists) | `bars_1min` | (instrument, bucket) | 1-min OHLCV | ETL |
| L1 global derived | `session_features_1m` | (trade_date, bucket) | 1-min derived columns: cum volume, cum net points, range so far, path, efficiency, rolling stats | computed from `bars_1min` |
| L1 global derived | `session_features_30m` | (trade_date, bucket) | 30-min window rollups, OHLC included (fixes the "no OHLC, no per-minute" gap in the current `market_features_30m`) | from `session_features_1m` |
| L1 global derived | `session_span` | (trade_date) | open/high/low/close time, session type, rollover flag | from `bars_1min` |
| L1 global derived | `baselines` (extended) | (metric, window, as_of_date) | rolling baseline per metric | from L1 |
| L2 event facts | `event_facts` | (trade_date, section, event) | one row per detected event: event, start/end bucket, magnitude, score | shared detectors |
| L3 annotations | `chart_annotations` | (session_id, trade_date, bucket, label) | user-saved vertical lines / zones from the analysis tool | analysis tool |

Key invariants:

- **`market_features_30m` is replaced, not extended.** Its schema (five scalars, no OHLC,
  no per-minute) is too narrow to serve the sections; the new `session_features_30m`
  supersedes it. Migration: backfill from `bars_1min`, keep the old table read-only until a
  diff proves column-parity on shared columns, then drop (the only permitted delete).
- **Sections never write to L0/L1.** Sections read. Sections write only their own L2/L3
  namespaces (section column or `section_id`). This rule is what makes "add a day with zero
  code change" true, because new-day logic lives in one place.
- **Event definitions stay section-local as *config*, not data.** An event = (name, detector
  params, section window). Detectors are shared code in the global layer; the event catalog
  is versioned config (TOML/JSON) naming detector + params per (section, event).
  `event_facts` rows record which catalog version produced them, so a detector change
  invalidates exactly its own rows on re-run.

**Written once globally vs per section.**

- *Global, once per day, one command:* L1 tables (`session_features_1m`, 30m, span,
  baselines) and, if the event catalog says the detector is shared, its `event_facts` rows.
  This is "the first layer of processing is consistent, local scripts only reshape it" —
  which is exactly the question the spec asks in Phase 1.
- *Per section, any time:* section-specific derived reshapes that are too presentation-bound
  to globalize (e.g. overlay-ready series) may be written into a section-scoped table or
  produced in-memory at report time. Default: in-memory at report time. A section only
  earns a persisted table if report generation from L1/L2 is measurably too slow — otherwise
  persistence is just JSON scatter with extra steps.
- *Per user action:* `chart_annotations` (vertical lines, saved templates — the Variant 2
  requirement that the tool save lines to disk and the agent read chart state from saved
  files, never screenshots, falls out of this table naturally: the saved state IS the table).

**Migration and back-compat.**

1. Create the new tables; move nothing. Old JSON and old reports keep working untouched
   during the transition.
2. Backfill L1 from `bars_1min` for all 17 usable dates (one script run, minutes). Backfill
   `event_facts` for events whose detectors exist as shared code; events still living as
   section-private JSON get an `event_facts` row *marked `source='legacy-json'`* pointing at
   the file path, so the fact is queryable before the detector is ported.
3. Flip each section's readers from JSON to SQL, section by section. A section is done when
   its reports render byte-comparable from the new store. Until flipped, a section is
   unaffected — the migration is per-section, not big-bang.
4. After all sections flip: move the JSON scatter to `data/archive/event_json/` (archive,
   not delete — per `architecture/ARCHITECTURE.md` legacy rule). The new manifest equivalent
   is a DuckDB view: `CREATE VIEW data_catalog AS SELECT ... FROM session_features_30m
   UNION event_facts ...` — a manifest always current because it is derived from the data,
   not maintained beside it.
5. `replaydata.duckdb` remains the single store; `historicaldata.duckdb` stays what it is
   (historical bars) and is never touched by this layer. ETL continues to write L0; the
   global layer only reads L0.

**Idempotency.** Every L1/L2 write is keyed upsert by its natural key: `INSERT OR REPLACE`
on (trade_date, bucket[, section, event]) or, cleaner in DuckDB, delete-then-insert inside
one transaction scoped to the date being rebuilt. Re-running the global layer for
2026-09-15 twice yields the identical table state — no duplicate rows, no double-counted
baselines. Rules: (a) a date rebuild recomputes that date's rows only and upserts them;
(b) baselines are derived from all L1 rows with `as_of_date <= run_date` and are fully
recomputed per run for the affected window, replacing prior rows for that (metric, window,
as_of_date); (c) event re-runs delete existing rows for (trade_date, section, event, catalog
version) before inserting, so a detector tweak can never leave stale + fresh rows mixed.
Idempotency is what makes "just re-run the whole global layer" always a safe recovery move,
so we never need to reason about partial state.

**New day, zero code change.** The pipeline for a new replay day is a fixed sequence, no
per-day or per-section code:

1. ETL ingests the replay CSV into `bars_1min` (existing `db-data-pipeline` flow, unchanged).
2. The global layer script (`miniend/global_layer/build.py --date YYYY-MM-DD`) reads the
   section windows from one config (`sections.toml`: name, start/end UTC, event catalog
   path) and writes L1 (+shared L2) for that date. Adding the 1-2:30pm section (the first
   built from scratch, per the spec's Phase 0) is then: add
   `[sections."1-2:30pm"] start = "13:00", end = "14:30"` and re-run. The 90/90-bar complete
   coverage on all 17 usable dates means the new section's backfill needs no special-casing,
   no gap logic — the cleanest possible first section for this pipeline.
3. Sections' readers need no change: they query by section window, not by date list.
   A section report for the new day renders on the next run, because its input is "the
   global tables, filtered to my window" — a query, not a file listing.

So: adding a day = ETL command + global-layer command + (optionally) a `sections.toml` line
if the day is the first for a new section. No script edits, no JSON reshapes, no manifest
maintenance. That is the Phase 1 question answered concretely: yes, testing and reporting
scale automatically once the shared layer owns the first pass of processing and local
scripts only model their report.

**Not decided here:** analysis-tool technology and the vertical-line protocol (Variant 1/2
design), section directory layout (C parts), detector porting order (Phase 0 tool inventory).
This part only fixes where data lives and who writes which tier; everything downstream can
assume the §2 schema.
