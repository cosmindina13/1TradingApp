# PROPOSAL B — Restructure 2.0 architecture (glm-5.3-flash, assembled 2026-11-12)

One model family's opinion. Facts cited were pre-measured 2026-11-12 and are stated, not re-verified. Sections 1-6 follow.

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

---

## 3. Analysis tool technology + architecture

**Stack (decision, not a debate):** Python 3 stdlib + DuckDB (`replaydata.duckdb`) for all compute;
static HTML + vanilla JS + SVG (D3 v7 for scales/axes only) for the front end; JSON files as the only
data contract between the two. No web server, no Node, no React/build chain, no Plotly/bokeh —
everything must open over `file://` because that is how the user consumes output today.
Justification: (1) the only consumer is one user on one machine, so client-side interactivity
(line dragging, interval selection) beats server-side rendering and its latency; (2) Python already
owns the ETL path and DuckDB queries, and rewriting that in JS gains nothing; (3) static files are
agent-readable, which is a hard requirement (see (e)); (4) zero build steps means a tool never breaks
because a dependency drifted. All times UTC. All price deltas in **ticks**, never dollars.

**Target shape = the spec's Variant 2:** one section on screen, stacked per-day panes, navigation
panel to add/remove days, vertical lines crossing every pane, line templates saved/loaded from disk.
Variant 1 (all sections listed top-to-bottom) is the degenerate case of the same shell with
`visible_days` fixed to one day per section — build Variant 2 first, Variant 1 falls out.
On the Phase-1 "unify the JSON vs centralize in DuckDB" question: do not force one store. Keep
per-day JSON as the read path for the browser (it is already the working unit — 294 files, 9.6 MB,
182 in `09-10am_open`) and DuckDB as the write-side source of truth; Python regenerates the day
files from DuckDB, the browser never queries DuckDB. That gives the Phase-1 "add a day and it just
appears" property: add the day to DuckDB, rerun the per-day exporter, the manifest and charts
pick it up.

**Data layout the stack assumes (facts, already measured):** 294 JSON files under
`TradingTools/miniend/scripts` (9.6 MB, 182 inside `09-10am_open` alone), one per day per event:
`event_data/normalized/<event>/<YYYY-MM-DD>.json`. Per-day-per-event files are the unit of loading:
a chart pane loads exactly the files it needs, never a monolith. DuckDB
`market_features_30m` (255 rows, 17 dates) holds only the 30m features
(volume_total, net_points, range_points, path_points, efficiency) — no OHLC, no per-minute there;
per-minute comes from `bars_1min` NQ (19,161 rows, max bucket 2026-09-15 23:59) and the
13:00-14:30 UTC window is present on all 17 usable dates (90/90 bars each), so a 1-2:30pm section is
buildable now — no section exists for it yet (built sections: 07-09am, 09-10am, 10-11am, 11-12am,
12-1pm). `baselines` has 15 rows. The one anti-pattern already in the tree that this stack kills:
`07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` is 4.9 MB of data baked into markup
(the blob the user rejected) while `07-09am_open/reports/07-09am.html` is 50 KB — data lives in
JSON, markup stays small.

**(a) Vertical lines shared across per-day stacked charts.** One line-set object, rendered once,
referenced by every pane. All panes share the identical time domain (UTC), so a single SVG overlay
positioned over the stacked-chart column can draw the lines once, on top, instead of duplicating a
line element per pane. Rule: a line is `{id, time_utc, label, color}` — never a pane-relative x
pixel. Panes stay in sync by construction; a dragged line updates one object and one SVG re-render.
No per-pane line lists, ever — that is how drift between "the same" line on two days starts.

**(b) Measuring an interval between lines.** An interval is `{name, t0_utc, t1_utc}` derived from
two lines (or free-drawn and then snapped to lines). On measurement the front end fetches the
already-loaded per-day JSON for each visible day, slices to `[t0, t1]`, and computes per-interval
stats per day: mean/peak of the chosen series, peak timestamp, and tick deltas —
e.g. interval `09:50→10:10`, avg tick spike with the peak marked at 10:00. The peak marker is drawn
at the peak's actual timestamp, not the interval midpoint. Units are ticks: normalize every price
difference by the instrument tick size (NQ = 2.0 points... i.e. 1 tick = 0.5 index points —
whatever the tick table says) **before** display; no dollar formatting anywhere in the tool layer.
Rule: measurement results are computed client-side from data the pane already has; if the needed
per-minute data is not in the day file, the tool requests a Python precompute — never fetches DuckDB
directly from the browser.

**(c) The front end knows which days are ACTUALLY on screen.** The day list is not inferred from
scroll position, canvas bounds, or "whatever loaded" — the shell holds one explicit
`visible_days: [YYYY-MM-DD, ...]` array, populated when the user picks days/section and updated on
every add/remove/scroll-in/scroll-out. That array is the single source of truth for:
which day files are loaded, which days any measurement aggregates over, and what gets written to
the state file in (e). Rule: every aggregation states its day list from `visible_days`, never from
"all files in the folder" — silent inclusion of off-screen days is the failure mode this prevents.

**(d) Persisting/reloading line templates from disk.** Line sets and intervals save to
`<section>/line_templates/<name>.json` next to the data (not localStorage — localStorage is
invisible to the agent and machine-bound). Template file = `{name, created_utc, lines[], intervals[]}`.
Load = pick template from a dropdown, shell applies it to all panes. Save = explicit write of the
current line set. Rule: chart state is a file or it does not exist; there is no in-browser-only
state worth keeping.

**(e) Front end -> file -> agent read-back, no screenshots.** The shell's Save/Export writes
`chart_state.json` (visible_days, active template, current lines/intervals, last measurement
results) beside the HTML. The agent reads that file — it has no screen and never takes screenshots;
the chart's user-visible state is fully encoded in the file. Python can then diff two state files,
re-aggregate over the recorded day list, or regenerate a report the state describes. Rule: if an
agent-facing fact is not in `chart_state.json`, the agent does not know it — so put every
agent-relevant fact in it (day list, intervals, tick-unit stats), and nothing that requires seeing
pixels.

**(f) Scaling to many future tools without one giant file.** One directory per tool, two shared
modules, hard line-count ceiling. Layout:

```
TradingTools/miniend/scripts/Restructure 2.0/tools/
  chart_core.js      # panes, shared line overlay (a), time scales — imported by all tools
  state_io.js        # chart_state.json read/write (e), template load/save (d)
  <tool_name>/       # e.g. open_interval_tool/: index.html + tool.js + tool.py
```

Rules: a tool ships `index.html` + `tool.js` + `tool.py` and imports the shared modules; a tool that
grows past ~400 lines of its own JS must split or shed features into a new tool; no cross-tool
copy-paste of the line overlay or state IO — those live only in the shared modules. The 294-file
JSON scatter and the 4.9 MB HTML blob are the two past failures this structure is sized against:
per-day JSON files scale horizontally, shared core keeps tool #10 as cheap as tool #2.

---

# B.3 — Build order, disagreement with prior art, risks

Scope: sections 4–6 of the Restructure 2.0 proposal. Facts below are pre-measured
(2026-11-12) and treated as ground truth; nothing here re-measures or edits code.

## 4. Build order

Rule: each phase ships one artifact a human can open, and one command that fails
loudly if the phase regresses. No phase starts until the previous acceptance
command passes. All commands run from repo root; DB is always
`TradingTools/data/replaydata.duckdb` (never `historicaldata.duckdb`), times UTC.

### Phase 0 — Data source lock (gate, not a feature)

Freeze the single DB and write the invariant down. Everything later reads
`replaydata.duckdb`; nothing reads `historicaldata.duckdb`.

Acceptance:
```
python -c "import duckdb; c=duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True); print(c.sql(\"SELECT count(*), max(bucket) FROM bars_1min WHERE instrument='NQ'\").fetchall())"
```
Expected exactly: `[(19161, datetime(2026, 9, 15, 23, 59))]`. Any other pair = stop.

Smallest shippable artifact: one-page `DATA_SOURCE.md` in `Restructure 2.0/`
stating: DB path, 19,161 NQ 1-min rows, max bucket 2026-09-15 23:59, 17 usable
session dates, the three rollover days (07-31, 08-05, 08-11) are *excluded*, not
missing. This is the doc every later phase cites instead of re-arguing.

### Phase 1 — Manifest-first migration of the JSON scatter

Current state: 294 JSON files, 9.6 MB, scattered as
`event_data/normalized/<event>/<YYYY-MM-DD>.json`; 182 of them sit inside
`09-10am_open` alone. Only `09-10am_open/event_data/manifest.json` exists.
Decision: the 09-10am manifest becomes the **schema**; replicate it to the other
four built sections (07-09am, 10-11am, 11-12am, 12-1pm). Per-file glob discovery
is retired — manifests become the only index.

Acceptance (per section directory):
```
python "TradingTools/miniend/scripts/Restructure 2.0/tools/check_manifest.py" "TradingTools/miniend/scripts/09-10am_open"
```
Expected: `OK manifest=182 files=182 orphans=0` for 09-10am; same OK pattern for
the other four sections with their own counts. Any orphan (file not in manifest)
or dangling manifest entry fails the phase.

Smallest shippable artifact: `check_manifest.py` + the five completed manifests.
Ship this before touching any HTML — it is the safety net for Phase 2 deletion.

### Phase 2 — Kill the 4.9 MB blob

`07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` is 4.9 MB of
inline data — the exact "blob of data" the user rejected. The 50 KB
`07-09am_open/reports/07-09am.html` proves the section pattern works. Decision:
overlay reports become thin HTML shells that reference sibling JSON files from
the (Phase 1) manifests; the HTML itself must stay under 200 KB. Data files
outside the HTML are also what makes the reports readable by the AI agent, which
has no screen and reads saved files, never screenshots.

Acceptance:
```
find TradingTools/miniend/scripts -name "section_overlay_*.html" -size +200k
```
Expected output: empty. Any hit fails the phase.

Smallest shippable artifact: the rebuilt `section_overlay_2026-09-15_avgvol`
pair (HTML shell + JSON sidecars) for one date, visually confirmed identical to
the blob version. One date, not all twenty — parity proof first, batch later.

### Phase 3 — Build the missing 1–2:30pm section

Coverage is already proven: 90/90 bars (13:00–14:30 UTC) on **all 17 usable
dates**. There is no section directory yet. This is the only phase that adds
new analysis surface, and it is unblocked by data — so it goes last, not first.

Acceptance:
```
python "TradingTools/miniend/scripts/Restructure 2.0/tools/check_manifest.py" "TradingTools/miniend/scripts/1-2-30pm_open"
```
Expected: `OK manifest=17 files=17 orphans=0` (one normalized event file per
date), plus a `1-2-30pm.html` section report under 200 KB.

Smallest shippable artifact: the section manifest + one-date event report for
13:00–14:30. Do not build the overlay until the one-date report is reviewed.

### Phase 4 — Feature table completeness (explicit non-goal until here)

`market_features_30m` has 255 rows over 17 dates but only five columns
(volume_total, net_points, range_points, path_points, efficiency) — no OHLC
snapshots, no per-minute structure. `baselines` has 15 rows. Decision: extend
the feature table only after Phases 1–3 land, because the manifest + thin-HTML
structure determines which aggregates are worth computing. Do not pre-build
features nobody reads.

Acceptance:
```
python -c "import duckdb; c=duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True); print(c.sql('SELECT count(*) FROM market_features_30m WHERE volume_total IS NULL OR efficiency IS NULL').fetchall())"
```
Expected: `[(0,)]` on existing cols, and the new columns return non-null for all
255 rows.

Smallest shippable artifact: one added feature column consumed by exactly one
report. A column with zero readers does not ship.

## 5. Where I disagree with prior art

Both prior docs live in this directory: `RESTRUCTURE_2_0_PLAN.md` and
`VARIANT2_PLAN.md`. This section is written against what they propose; where
they are right, one line each. Disagreements are the substance.

Against `RESTRUCTURE_2_0_PLAN.md` (feasibility + 3 tracks) and
`VARIANT2_PLAN.md` (multi-day vertical-line tool). Agreements get one line each.

**Agreements (short):**
- VARIANT2_PLAN: "the browser never queries DuckDB; it reads pre-computed JSON" —
  correct and non-negotiable.
- VARIANT2_PLAN: store line positions as minute-of-day, not pixels — correct.
- RESTRUCTURE_2_0_PLAN: don't run the three tracks in parallel; Track 2's
  answers shape Track 3's data access — correct sequencing instinct.
- RESTRUCTURE_2_0_PLAN: Track 1 proves green via `--check` exit 0 + pytest +
  8 chapter headings — good gate, keep it in Phase 3 of my order.

**Disagreement 1 — RESTRUCTURE_2_0_PLAN puts Track 1 (build 1–2:30pm) FIRST.**
It argues the section is "self-contained" and gives a proof point. Wrong order.
The four existing sections already exhibit the two diseases we are curing: 182
of 294 scattered JSONs, and a 4.9 MB inline-data overlay. A section built today
by Section-blueprint port inherits both (blueprint renders inline-data HTML —
that's how the blob got made). Building section #5 before fixing the pattern
means migrating six sections instead of five. My order: manifest index (Phase
1) and thin-HTML output format (Phase 2) first, then build 1–2:30pm (Phase 3)
on the fixed pattern. The coverage is proven complete (90/90 bars on all 17
dates), so nothing is lost by waiting two phases; a week of deferred proof
point is cheaper than a second migration.

**Disagreement 2 — RESTRUCTURE_2_0_PLAN Track 2 answers "unify JSONs" with
"via contract, not file unification" (RESULT_CONTRACT `miniend.result/1.0`
envelope).** A schema envelope is not an index. The real problem is discovery:
294 files found only by globbing, one manifest in existence. Adapters tell you
what a file means once you've found it; they don't tell you it exists. The
cheap fix is per-section manifests (Phase 1) with `check_manifest.py` gating
orphans — a day of work. Track 2's gate ("all legacy outputs have adapters +
validation tests") is the expensive version of the same milestone. Do the
manifest first; write adapters only for files reports actually read.

**Disagreement 3 — VARIANT2_PLAN's `file://` fetch hedge.** It asserts
`fetch()` "works from `file://` on modern browsers for same-origin files, or
via a tiny Python HTTP server if CORS blocks it." Two problems: (a) Chrome
treats `file://` origins as opaque/null — relative `fetch()` of a sibling JSON
is commonly blocked, so "works on modern browsers" is asserted, not tested;
(b) the `python -m http.server 8787` fallback contradicts the stated
constraint that output is static HTML + markdown over `file://` — an
http.server is a server, and it silently becomes a dependency the user must
remember to start. Decision rule: the 5-minute falsifier in §6 risk 1 runs
*before* any variant2 MVP; if `fetch()` fails on `file://`, use `<script
src="data.js">` global-assignment sidecars (works everywhere, still zero
server), not an http.server. If neither works, the tool ships as Python-
generated static markdown+SVG, full stop — no server, no exceptions.

**Disagreement 4 — Track 3 Variant 1 reads `reports/*.md` as its data source.**
Markdown-as-database is string scraping; one heading rename breaks the page.
Reports are output-only (project rule); data lives in findings/ + manifests.
Variant 1 should read the Phase-1 manifests' JSON sidecars, same as the
overlay shells do — one data path for every HTML artifact, report or tool.

**Disagreement 5 (minor) — VARIANT2_PLAN's data-format proposal embeds raw
`bars` arrays per day in per-day JSON.** That recreates the blob at smaller
scale: the browser only needs what it renders. Precompute the render-ready
series (downsampled, with legs/events/spikes) at generation time; keep full
`bars_1min` (19,161 rows) in DuckDB where it belongs.

## 6. Risks, open questions, what I would verify first

Blunt list. Each risk names its unverifiable assumption and the cheapest
experiment that kills it. Run these in this order.

1. **`fetch()` on `file://` may be blocked by Chrome.** Assumption: Phase 2's
   thin-HTML + sibling-JSON split actually renders via `file://`. Chrome's
   CORS policy can block local `fetch()` of relative JSON — if so the whole
   output format dies. *Cheapest falsifier (5 min, before Phase 2):* hand-build
   one 20-line HTML shell that `fetch()`es one sibling JSON, open via
   `file://`, look at devtools. If blocked: fall back to `<script src>` JSONP
   style (`data.js` assigning a global) or small inline payloads, and re-price
   Phase 2 — do NOT adopt VARIANT2_PLAN's `python -m http.server` fallback; it
   contradicts the static-`file://` constraint (see §5, disagreement 3).
   **Verify this first — it is the only risk that can invalidate the core
   design, and prior art (VARIANT2_PLAN §1) asserts the answer without testing
   it.**
2. **Coverage ≠ signal for 13:00–14:30.** Assumption: complete 90/90 bar
   coverage means the window is worth a section. A complete but dead window
   ships a permanent maintenance cost. *Falsifier:* run the existing
   daily-events detection on one date's 13:00–14:30 bars; if nothing fires on
   3 sample dates, demote the section to a raw-data table, not an event section.
3. **The 182-file scatter in 09-10am is not all referenced.** Assumption: every
   JSON file under `event_data/normalized/` is reachable from a manifest or
   report. If a chunk is orphaned, Phase 1 manifests "adopt" dead files forever.
   *Falsifier:* run `check_manifest.py` against 09-10am as-is; read the orphan
   count before writing any migration code.
4. **`market_features_30m` row math.** Assumption: 255 rows / 17 dates is a
   consistent structure (≈15 per date) and not a half-written table. *Falsifier:*
   one group-by query — rows per date and null counts per column. If some dates
   have 12 rows and others 18, the table needs a rebuild, not an extension.
5. **`baselines` at 15 rows.** Assumption: baselines cover the 17 usable dates'
   events that reports actually reference. 15 < 17 is suspicious on its face.
   *Falsifier:* join baseline dates against the 17 session dates; diff in one
   query. Missing two baselines may silently zero out comparisons in reports.
6. **Concurrent writers on `replaydata.duckdb`.** Assumption: no live replay
   process writes while proposal phases run read-only checks. A checkpoint
   collision corrupts the one DB we have. *Falsifier:* confirm no NinjaTrader
   ETL job is scheduled before running any Phase 0+ command; open read_only
   always (as all acceptance commands above already do).
7. **Open question — what does the user want out of per-minute granularity?**
   The feature table has no per-minute columns today; maybe that is intentional
   (30m is the working resolution). Assumption that "more features = better" is
   exactly how the 4.9 MB blob happened. *Falsifier:* ask, don't build —
   Phase 4 stays closed until one concrete report names the column it needs.
8. **Open question — are the 3 rollover days (07-31, 08-05, 08-11) permanently
   excluded or pending re-import?** If a future ETL fills them, every manifest
   count, feature row count, and section report grows by 3. *Falsifier:* get a
   yes/no from the ETL owner before freezing `DATA_SOURCE.md` numbers as
   invariants in Phase 0.

First three actions, cheapest-first: (a) the `file://` fetch test from risk 1;
(b) run `check_manifest.py` against 09-10am as-is for the orphan count; (c) the
two one-line DuckDB queries from risks 4–5. All three together cost under 30
minutes and every one can change the plan.
