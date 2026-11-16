## 1. Verdict on the global layer

**YES.** One global processed-data layer — a single DuckDB store of normalized, immutable records — read by every section, replacing the per-section scatter of `event_data/normalized/<event>/<YYYY-MM-DD>.json`. Not "eventually". Now, before the sixth section owner writes a schema of their own.

**Decision rule:** if a datum is a fact about the market — a bar, an open, a move, a session boundary — it is written ONCE to the global layer and never re-derived per section; if it is a fact about a section's *reading* of the market — a signal, an overlay, a flagged window — it is written per section and must reference a global record by key. The test is one question: *would two sections ever disagree about this value?* Yes means global. No means local.

### What breaks between now and 30-50 days

- **File count goes superlinear, not linear.**
  Today: **294 JSON files** under `TradingTools/miniend/scripts`, **9.6 MB**, already lopsided — **182 of them inside `09-10am_open` alone**.
  The scatter is `event_data/normalized/<event>/<YYYY-MM-DD>.json`, so growth is `sections x dates`.
  At 20 dates x 8+ events the current shape survives by accident. At 6 sections x 50 dates x 8 events you cross **2,400 files**, and one section owns a quarter of the tree.
- **The multiplication has not finished happening yet.**
  Sections built: `07-09am`, `09-10am`, `10-11am`, `11-12am`, `12-1pm`. There is **NO 1-2pm / 1-2:30pm section directory**.
  Every day you wait, the sixth section inherits the scatter instead of the store — and the scatter roughly doubles.
- **Rebuild cost turns from seconds into a chore.**
  Rebuilding one section today means reading its own JSON. Once the same date's facts live in eight section folders, an honest rebuild of one section is a fan-in across the whole tree.
  A full rebuild becomes a re-parse of 9.6 MB growing to ~100 MB of hand-shaped JSON with no index, no types, no referential integrity, and no answer to "which copy is right".
- **`09-10am_open`'s JSON becomes the de-facto schema by accident.**
  It is the largest folder and the only one where the manifest concept started — `09-10am_open/event_data/manifest.json` exists.
  Whoever builds `1-2pm` next will copy it. That is how a private section format becomes the project's public contract without a single decision being made.
  **This is the whole argument: the schema will be chosen by file count unless you choose it.**
- **DuckDB already proves the point in the negative.**
  `market_features_30m` holds **255 rows across 17 dates** but only `volume_total, net_points, range_points, path_points, efficiency` — **no OHLC, no per-minute**.
  A global store with the wrong grain is worse than no store: every section that needs a price goes back to JSON, so you pay for both.
- **Row counts stay cheap; the shape is what hurts.**
  `bars_1min` for `instrument='NQ'` is **19,161 rows**, max bucket `2026-09-15 23:59`; `baselines` is **15 rows**. That is a few MB in a columnar store.
  The data was never the problem. **294 files for 19,161 bars is a filing problem, not a volume problem.**
- **Coverage is not the blocker — do not let it become the excuse.**
  The 1-2:30pm window (`13:00-14:30` UTC) has **90/90 bars on ALL 17 usable dates** — complete, zero gaps.
  The reason to build the layer now is that the sixth section can be built on day one from data that already sits in the store.
- **17 of 20 dates, not 20.**
  `07-31`, `08-05`, `08-11` are overnight-rollover days with NO session. Excluded, not missing.
  A per-section JSON tree cannot express "this date does not exist for this section" except by an absent file — which is indistinguishable from a failed write. A store can, with one column.
- **The 4.9 MB lesson is already learned on the output side.**
  `07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` is **4.9 MB** and was rejected as "a blob of data"; `07-09am_open/reports/07-09am.html` is **50 KB**.
  Output learned that inlining data is not presentation. The input layer has not learned the same lesson: inlining data per section is not storage.
- **The counter-argument, and why it loses.** "Sections are independent, so isolation is a feature."
  Isolation of *reading* is a feature; isolation of *facts* is duplication. Two sections parsing the same minute bar independently will eventually print two different numbers for it, and nothing in the tree detects the disagreement.
- **What the store actually buys, in one word:** adjudication.
  One row per fact makes two sections quoting different opens a failing test instead of a debate.
- **The 182-file asymmetry is the tell.**
  A layer that were genuinely per-section would scatter evenly. It does not: `09-10am_open` holds 182 of 294 files because the work piled up there. Uneven structure is what you get when structure is emergent rather than designed.
- **Sequencing risk is the real cost, not disk.**
  Every section built on the scatter is a section that must later be migrated; five are built, one is pending — and the pending one is the one with 90/90 coverage already waiting.
- **Cost of doing it now:** one loader, one migration script, one `deprecated.json` per folder.
  Cost in 30-50 days: the same work, against 2,400 files and a sixth section already built on the wrong shape.
- **What would make me reverse this verdict:** nothing short of two sections provably needing conflicting definitions of the same market fact.
  That is a schema bug to fix at the grain, not a licence to keep per-section copies.

## 2. Data layer design

**Store:** `TradingTools/data/replaydata.duckdb`. This is the session store.
`historicaldata.duckdb` is NOT the session store and gets no new section tables.
One file, one writer path, one backup, one place where "what do we know about `2026-09-15`" has exactly one answer.

Design principle: **global grain is the bar and the session; section grain is the reading.**
No table in this store may be named after a section. If a table name contains `07-09am`, `09-10am`, `10-11am`, `11-12am`, `12-1pm`, or any future `1-2pm`, the design has leaked.

### Tables and primary keys

| table | grain | primary key | written |
|---|---|---|---|
| `bars_1min` | one instrument-minute | `(instrument, bucket)` | ONCE globally — exists; 19,161 rows, max `2026-09-15 23:59` |
| `sessions` | one tradable date | `(instrument, trade_date)` | ONCE globally — carries open/close and `has_session` |
| `window_catalog` | one named window definition | `(window_id)` | ONCE globally — the only place a window exists |
| `session_windows` | one window per date | `(instrument, trade_date, window_id)` | ONCE globally — `window_id` is a name, never a path |
| `window_features` | one window per date, computed | `(instrument, trade_date, window_id)` | ONCE globally — successor to `market_features_30m`, with OHLC |
| `baselines` | one window, aggregate | `(instrument, window_id, baseline_version)` | ONCE globally — exists at 15 rows; versioned |
| `section_findings` | one section's reading of one window | `(section_id, instrument, trade_date, window_id, finding_version)` | PER SECTION |
| `section_overlays` | one section's rendered view | `(section_id, instrument, trade_date, overlay_id)` | PER SECTION — path + hash, body on disk |
| `load_ledger` | one ingested source file | `(source_path, content_hash)` | ONCE globally — provenance, never read by sections |

**Written ONCE globally:** everything that would survive a section being deleted — bars, session boundaries, window definitions, window features, baselines.
Delete `09-10am_open` entirely and the store loses nothing but its findings.

**Written PER SECTION:** only interpretation.
`section_findings` rows point at `(instrument, trade_date, window_id)` — a reference into global grain, not a copy of it.
`section_overlays` stores a path and a hash for the HTML, never the HTML. Nothing at 4.9 MB ever enters a column.

**The rule that keeps it honest:** a section may read any global table; a section may write only its own `section_findings` and `section_overlays` rows.
No section ever writes a price, a bar, or a window definition. That single sentence is what prevents the accidental schema.

### Invariants enforced in the schema, not in review

- `bars_1min` is append-only per `(instrument, bucket)`; a correction is an upsert of the full row, logged in `load_ledger` — never an in-place edit by a section.
- `window_catalog` rows are never deleted, only given `active_from` / `active_to`; a retired window stops being selected while its history stays interpretable.
- `session_windows` cannot exist for a `trade_date` whose `sessions.has_session = false` — a check on insert, so `07-31`, `08-05`, `08-11` cannot silently grow fake windows.
- `section_findings.window_id` must resolve in `window_catalog`, and `(instrument, trade_date, window_id)` must resolve in `session_windows`; a finding pointing at a non-existent window is a load failure, not a warning.

### Migration and back-compat

- **Phase 0 — freeze.** No new section folder gets a bespoke JSON schema. Existing folders keep working, unchanged, until Phase 3 passes.
- **Phase 1 — backfill.** Load the 294 JSON files into the global tables with a one-shot loader that records provenance — source path, file mtime, content hash — into `load_ledger`. This is the only moment JSON is read as a source of truth.
- **Phase 2 — dual read, store wins.** Readers query the store first; on a miss for a given `(instrument, trade_date, window_id)` they fall back to the per-section JSON and emit a `PROVENANCE: json-fallback` marker into the artifact. No silent fallback: a fallback count that does not trend to zero is a migration that is not happening.
- **Phase 3 — JSON becomes cache.** Existing `event_data/normalized/<event>/<YYYY-MM-DD>.json` stays on disk, read-only and unmodified, marked by a sibling `deprecated.json` that points at the store table superseding it. Nothing is deleted; the 4.9 MB overlay stays exactly where it is.
- **`manifest.json` is promoted, not forked.** `09-10am_open/event_data/manifest.json` keeps its path and its readers, but its role changes from "the section's manifest" to a **generated export view** of the store restricted to that section: file list, hashes, and the store keys each came from.
  The store is the manifest's source; the manifest is a report of the store. Generating it makes every section's manifest identical in shape — precisely what a hand-written one cannot guarantee.
- **No dual-write, ever.** Never write one fact to both JSON and the store. One writer, one direction. A JSON file written today is a JSON file that will disagree tomorrow.

### Idempotency

- **Exact key:** the grain itself. `bars_1min` on `(instrument, bucket)`; `session_windows` and `window_features` on `(instrument, trade_date, window_id)`; `section_findings` on `(section_id, instrument, trade_date, window_id, finding_version)`.
- **Upsert semantics:** `INSERT ... ON CONFLICT (<pk>) DO UPDATE SET ...` where the update body is *the recomputed full row* — never a merge of partial columns. Recomputing a window replaces its row wholly, so a rerun cannot leave a stale column behind.
- **Versioning where a reading can legitimately change.** `baselines` keys on `baseline_version`; `section_findings` keys on `finding_version`. A new opinion becomes a new row; the old row stays, so "what did we believe on `2026-09-15`" remains answerable.
- **Rerun safety:** each ingest carries a `run_id` and writes `load_ledger` before and after. A rerun of the same `run_id` is a no-op; a rerun with a new `run_id` over unchanged content is a no-op by content hash; a partial failure resumes at the first key that does not match, not at the top of the day.
- **Kill test:** run every loader twice and diff the table. Identical row counts and identical content hashes, or the loader is not idempotent. This runs in CI against the store — it is a test, not an aspiration.
- **Deletion test:** dropping and rebuilding any single section's rows must leave every global row byte-identical. If it does not, that section was writing global grain.
- **Silent grain drift.** A loader writing `window_features` at 30-minute granularity while `session_windows` is 1-minute produces plausible rows that disagree.
  Guard: row-count identity per `(trade_date, window_id)` between the two tables, checked on every load.
- **Timezone re-entry.** Times are UTC, taken literally. The moment a loader converts to ET, `13:00-14:30` becomes `09:00-10:30` and collides with an existing window.
  Guard: reject any timestamp input carrying an offset.
- **Hash churn.** A file whose bytes moved but whose values did not would re-ingest forever.
  Guard: hash parsed rows for the no-op decision; keep the file hash for provenance only.

### A new day, with ZERO code change

The mechanism is a **drop directory plus a registered window catalogue**. Two moving parts, no branch, no date literal:

1. **`TradingTools/data/incoming/<YYYY-MM-DD>/`** — ingest scans this directory for the day's raw bars. The filename convention is fixed once: `<instrument>_1min_<YYYY-MM-DD>.csv` with fixed column order.
   A new day is "put the file there". The date comes from the directory name and the header, never from code.
2. **`window_catalog`** — the only place a window exists: `(window_id, start_utc, end_utc, baseline_ref, active_from)`.
   `1-2:30pm` is not a new directory, it is a row: `('open_6', '13:00', '14:30', ...)`. Adding it is a data insert; its windows and features are produced by the same window-driven loader that produced the other five.
   Coverage already exists — `13:00-14:30` UTC is 90/90 bars on all 17 usable dates — so the first run backfills 17 dates and that section has a complete record before anyone writes presentation code.

The loader loop is therefore fixed and date-free: for each directory under `incoming/`, parse the fixed CSV and upsert `bars_1min`; derive `sessions`; for each active row in `window_catalog`, compute and upsert `session_windows` and `window_features`.
Adding a **day** means adding a directory. Adding a **window** means adding a catalogue row. Neither touches Python, and neither can invent a schema, because the schema already lives in the table.

The rollover dates prove the design: `07-31`, `08-05`, `08-11` arrive as days with no session and land as `sessions.has_session = false`.
They are neither missing nor silently skipped, so a coverage query distinguishes "no session" from "not yet ingested" without a human remembering which is which.

### One consequence worth stating

Output stays Python-generated static HTML + markdown over `file://`; the agent still has no screen and still reads chart state from saved files, never screenshots.
The store changes what is read *before* rendering, not how rendering is delivered.
Because a section is now a query, the 4.9 MB inline-data pattern has no successor: a section page is 50 KB of presentation plus a key.
