# Proposal A — Independent architecture proposal for Restructure 2.0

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

## 3. Analysis tool technology + architecture

### Stack

**Decision: single-file HTML + inline JSON payload, vanilla JS + Canvas, no framework, no build step beyond a Python emitter that inlines the slice.**

- The Python side already computes everything (`bars_1min`, 19,161 NQ rows, max bucket 2026-09-15 23:59) — the browser is a *viewer*, not a compute layer. A framework buys nothing and costs a toolchain.
- Canvas over SVG/DOM: N stacked panes × 90–390 bars each is thousands of nodes in SVG; one canvas per pane, one shared draw loop, 60fps dragging, zero dependency.
- Vanilla JS keeps the file openable in five years with no `npm install` and no supply-chain surface.
- One stack, one path: `python emits HTML -> human opens file:// -> AI reads the JSON sidecar`. No second runtime to keep alive.

**The `file://` constraint is the load-bearing decision, so it is resolved explicitly.** Over `file://` a browser blocks `fetch()` of local JSON (opaque origin, CORS) and blocks ES module imports (`type="module"` needs a real origin). Two honest routes exist: a tiny local server, or inline-the-payload. **We choose inline.**

- A local server means a second process the human must start and keep alive; it dies with the terminal and the tool becomes "broken" at the worst moment. Rejected.
- So the emitter writes one HTML file with a single `<script id="payload" type="application/json">` block. `JSON.parse(document.getElementById('payload').textContent)` — no fetch, no modules, works on double-click.
- **This does not recreate the rejected 4.9 MB blob.** `07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` was 4.9 MB because it inlined *every bar of every day at full fidelity*; the human called it unreadable and it was. The 50 KB `07-09am.html` is the shape we keep.
- **Payload budget: ≤ 250 KB inline JSON per page, hard fail at 400 KB.** Concretely: only the selected window (default 13:00–14:30 UTC — the window that has 90/90 bars on ALL 17 usable dates, zero gaps) for only the checked days, at 1-minute resolution, fields trimmed to `{t, o, h, l, c, v, tick_delta}`. 17 days × 90 bars × ~70 bytes ≈ 107 KB. Anything larger is a request to narrow the window, never a reason to inline more.
- If a future view genuinely needs full-fidelity ticks, that view gets a server; it does not get a bigger inline blob.

### (a) Shared vertical lines across per-day stacked charts

One line model, N panes, one transform.

```js
const model = {
  domain: { t0, t1 },        // shared x domain, ms UTC, identical for all panes
  panes: [ {day, yMin, yMax, canvas, yScale} ],   // y differs per day
  lines: [ {id, t, label, color, scope} ]         // ONE array, shared
};
```

- **Shared x, independent y.** Every pane maps time through the *same* `xScale(domain)`; price maps through its own `yScale`. That is what makes a vertical line at 10:00 land at 10:00 on all 17 days even though each day traded a different range. One transform, one source of truth.
- **Draw once, appears everywhere.** Interaction mutates `model.lines[i].t` only; the render loop walks every pane and strokes the same array. No per-pane line copies, therefore no drift.
- **Interaction semantics:**
  - Click on empty canvas = create line at `xScale.invert(mouseX)`, snapped to the minute grid.
  - Drag any instance = update `model.lines[i].t` = same object; all panes follow on the same frame (single `requestAnimationFrame` redraw). Dragging in *any* pane is equivalent — there is no "owner" pane.
  - Hover shows a shared readout: the time label plus, per pane, the tick delta at that instant, so one drag reads all days at once.
  - Delete affects the model index, all panes at once. No selection ambiguity.
- **Snap grid = 1 minute**, because the store is `bars_1min`; sub-minute lines would imply precision the data does not carry.

### (b) Measuring an interval between lines

Worked example the human actually asked for: the **avg tick spike 09:50–10:10 with the peak marked at 10:00**. Two lines: `A=09:50`, `B=10:10`, plus a peak marker at `10:00`.

**Units first, because this is the whole point:** the human measured market **direction in ticks, not dollars**. NQ moves in **0.25 points per tick**, so `ticks = |price_delta| / 0.25` and `dollars = ticks × $5`. Every delta in this tool is reported in **ticks**; dollars appear only as a secondary annotation, never as the measurement.

```js
const measurement = {
  id: "m1",
  lineA: {t: "09:50"}, lineB: {t: "10:10"},
  peak:  {t: "10:00"},                    // user-marked, optional
  stats: {
    duration_min: 20,
    tick_delta_A: -14, tick_delta_B: 6,   // ticks vs prior close at each line
    max_ticks: 31, min_ticks: -9,
    mean_ticks_per_min: 3.4,              // over the interval, all bars
    side_of_peak: "before",               // peak at 10:00, so 10 min either side
    ticks_before_peak: 61, ticks_after_peak: 8
  }
};
```

- `side_of_peak` is computed as `sign(peak - midpoint)` plus the two leg sums — that is the "which side of the peak did the move happen" answer, and it is the reason the peak marker exists at all.

| quantity | unit | conversion |
|---|---|---|
| price delta | points | NQ = 0.25 points/tick |
| reported delta | **ticks** | `ticks = points / 0.25` |
| optional $ annotation | dollars | `ticks × $5` |
- **Where computed: both, deliberately split.** Python computes `stats` once at emit time and inlines it (authoritative, reproducible, identical on every open). The client recomputes the *same* formulas live while the human drags, so feedback is instant. On save, the client writes its live values and Python re-derives on read; a mismatch > 1 tick is flagged as drift rather than silently trusted.
- The shared formula lives in one place — `tick_stats(bars, tA, tB)` — mirrored in Python and JS. It is the only logic that is allowed to be duplicated, and it is covered by a golden-file test.

### (c) The front end knowing which days are ACTUALLY on screen

Requested ≠ rendered, and the difference is a real bug class (a day toggled off silently stays in the template).

- Each pane registers itself in `model.panes` **only after** its canvas has a non-zero `clientHeight` and has completed one draw. `IntersectionObserver` flips `pane.onScreen` true/false as the human scrolls the stack.
- The truth set is therefore `renderedDays = model.panes.filter(p => p.onScreen && p.drawn).map(p => p.day)` — derived from the DOM, never from the checkbox state or the URL.
- Written out on every save as `manifest.rendered_days` **alongside** `manifest.requested_days`, so a mismatch is visible in the file rather than inferred later. If they differ, `manifest.drift: true`.
- This is how the agent learns what the human was actually looking at — a day scrolled out of view is not evidence.

### (d) Persisting and reloading line templates from disk

- **Format: JSON, one file per template set**, at `TradingTools/miniend/scripts/Restructure 2.0/templates/<name>.json`. JSON over YAML because it round-trips through `json.load`/`JSON.parse` with zero ambiguity and no indentation traps under `file://`.
- Schema — every line must carry a **price/time anchor** and a **scope**, or it is unreproducible:

```json
{ "version": 2, "name": "avg_tick_spike",
  "lines": [ {"id":"A","t":"09:50","price":null,"color":"#e5484d","scope":"shared"},
             {"id":"B","t":"10:10","price":null,"color":"#e5484d","scope":"shared"},
             {"id":"P","t":"10:00","price":20145.25,"color":"#f5a524","scope":"day:2026-09-15"} ],
  "peak": "P", "units": "ticks" }
```

- `t` is **UTC, taken literally** — never converted to ET, matching the store. `price` is null for a pure time line and set when the line is anchored to a level. `scope` is `shared` (all days) or `day:<YYYY-MM-DD>` (that day only).
- **Versioning:** integer `version`; loader accepts `<= 2` and migrates v1 by defaulting `scope:"shared"`, `units:"ticks"`. Unknown higher version = refuse and say so; never guess.
- **Reload path:** template file -> Python emitter reads it -> injects into the same inline payload as `templates[]` -> client renders it on load. Drop a `.json` into `templates/` and re-emit; no UI import step, no fetch.

### (e) Front end -> file -> agent read-back, no screenshots

The AI agent **has no screen**. It must read the human's chart state from a saved file, never a screenshot. So the UI's primary output is a machine-readable session file, and screenshots are explicitly out of the contract.

- **Save target:** `TradingTools/miniend/scripts/Restructure 2.0/state/chart_state.json` — written on every meaningful interaction (debounced 400ms) **and** on an explicit "Save" click. One file, always current, no timestamped pile to reconcile.
- **Format** (single document, the human's whole view):

```json
{ "version": 2, "saved_utc": "2026-11-12T10:22:31Z",
  "window": {"t0":"13:00","t1":"14:30"},
  "manifest": {"requested_days":["2026-09-15"],"rendered_days":["2026-09-15"],"drift":false},
  "lines": [...], "measurements": [...], "selected_template": "avg_tick_spike" }
```

- **How the UI writes it without a server:** `Blob` + `URL.createObjectURL` + a synthetic `<a download>` click, landing in Downloads; a nudge to move it to `state/`. That is the only file-write a `file://` page is allowed, and it is one click. If the human prefers zero friction, the alternate sink is the clipboard (same JSON, paste-saved by the agent) — both paths exist because `file://` gives us no `fs`.
- **Exact agent read command/path:** `read TradingTools/miniend/scripts/Restructure 2.0/state/chart_state.json` — that is the whole protocol. The agent parses `window`, `rendered_days`, `lines`, `measurements` and answers in ticks.

| file | written by | read by | role |
|---|---|---|---|
| `state/chart_state.json` | human UI / agent | agent / emitter | the only live view state |
| `templates/<name>.json` | agent / human | emitter | reusable line sets |
| `reports/<name>.html` | emitter | human browser | rendered view, output-only |

- **Never**: the agent asks for a screenshot, or infers state from `reports/*.html` (output-only). If `chart_state.json` is missing, the agent says so and asks for a save — it does not guess the window.
- **Edit round-trip:** the agent writes the *same* file (bump `version` only on schema change; new `saved_utc`), adding or moving entries in `lines`/`measurements`. The human re-opens the HTML pointing at that state — the emitter inlines `chart_state.json` as the initial payload — and the edit appears. One file both directions, no merge, last-writer-wins with `saved_utc` as the tiebreak. If `saved_utc` on disk is newer than the payload's, the page shows a "stale view" banner instead of silently overwriting the human's work.

### (f) Scaling to many future tools without one giant file

The failure mode is a single `tool.html` that grows every feature until nobody can read it — the same disease as the 4.9 MB blob, expressed in code. The cure is a registry boundary.

- **Core stays tiny and frozen:** `core/` owns the pane transform, line model, save/load, and the registry. It knows nothing about any specific tool. It does not import tools; tools register themselves into it.
- **A new tool implements exactly this contract** (five members, no exceptions, no core edits):

```js
export const tool = {
  id: "avg_tick_interval",
  init(ctx) {},                 // ctx = {model, payload, save, onSave}
  render(ctx, pane) {},         // draw into a pane canvas
  onPointer(ctx, ev) {},        // interaction; mutates ctx.model only
  serialize() { return {}; },   // -> measurement schema from (b)
  describe() { return "..."; }  // one line shown in the tool list
};
```

- **Adding a tool = one file + one registry line.** The emitter scans `tools/*/tool.js` and inlines each as a name-keyed object (not a module — `file://` blocks ES modules, so "export" is a build-time transform to a registry map). Nothing in `core/` is touched, so the blast radius of a new tool is one file and its own tests.
- **The registry is a manifest, not a convention:** `tools/registry.json` lists `{id, file, order, enabled}`. The emitter fails loudly if a listed file is missing or a discovered file is unlisted — a tool cannot half-exist.
- **Budget carries over per tool:** each tool's inline payload is budgeted individually against the same ≤ 250 KB page cap, so tool N+1 cannot quietly starve tool 1. A tool that needs more data than the cap is told to request a narrower window — the cap is the enforcement, not a suggestion.
- **Shared primitives, not shared state:** a tool may use `core` helpers (`xScale`, `ticksFromPoints`, `tick_stats`) but may never write another tool's state. Bug in one tool cannot corrupt another's measurements.

## 4. Build order

Seven phases. Each ships something that runs, and each has a command whose output I compare
against a number written down before starting. A phase is done when the command prints the
expected value, not when it "looks right". Nothing before Phase 5 may modify
`replaydata.duckdb` — the section build is zero-risk, the schema work is not, and schema work
that lands before a single chart exists is unverifiable. Paths are relative to repo root
`E:/1TradingApp` (Windows bash). `$DB` is `TradingTools/data/replaydata.duckdb`.

### Phase 1 — Build the 1-2:30pm section (the zero-risk one)

Smallest shippable artifact: `TradingTools/miniend/scripts/1-2:30pm/` with `run_section.py`,
one markdown report and one report surface, modeled on `12-1pm`, window hard-coded to
13:00-14:30 UTC. No schema work, no shared-loader refactor.

First because **90/90 bars on all 17 usable dates** — there is no data risk to discover here,
so any failure is a code failure, and code failures are cheap. Every other phase can burn a
day on a surprise; this one cannot.

```bash
cd "E:/1TradingApp" && python - <<'PY'
import duckdb
con = duckdb.connect("TradingTools/data/replaydata.duckdb", read_only=True)
print(con.execute("""
  SELECT count(DISTINCT CAST(bucket AS DATE)), min(n), max(n) FROM (
    SELECT CAST(bucket AS DATE) d, count(*) n FROM bars_1min
    WHERE instrument='NQ'
      AND CAST(bucket AS TIME) >= TIME '13:00:00'
      AND CAST(bucket AS TIME) <  TIME '14:30:00'
    GROUP BY 1)
""").fetchone())
PY
ls "TradingTools/miniend/scripts/1-2:30pm" && grep -c "13:00" "TradingTools/miniend/scripts/1-2:30pm"/*.md
```

Exit: prints `(17, 90, 90)`, directory exists, report mentions `13:00`. Anything other than
90/90: STOP, the premise of every later phase is wrong.

### Phase 2 — Freeze the global schema as a migration file (no data yet)

Smallest shippable artifact: `TradingTools/data/migrations/001_core.sql` — `CREATE TABLE` with
explicit primary keys for `window_catalog`, `session_windows`, `window_features`, `section_findings`, plus a seed
`INSERT` for the known windows. Creates a fresh `TradingTools/data/schema_dev.duckdb`; never
touches `replaydata.duckdb`. The schema must be reviewable as text before any row exists.

```bash
cd "E:/1TradingApp" && python -c "import duckdb,pathlib; p='TradingTools/data/schema_dev.duckdb'; pathlib.Path(p).unlink(missing_ok=True); c=duckdb.connect(p); c.execute(open('TradingTools/data/migrations/001_core.sql').read()); print(c.execute(\"SELECT count(*) FROM duckdb_tables()\").fetchone()[0])" && duckdb TradingTools/data/schema_dev.duckdb -c "SELECT table_name FROM duckdb_constraints() WHERE constraint_type='PRIMARY KEY' ORDER BY 1"
```

Exit: table count >= 4 and every date-bearing table has a PK covering
`(instrument, trade_date, window_id)` or equivalent. A table without a PK grows
duplicates on the first re-run.

### Phase 3 — PK-keyed upsert ingest, idempotent by construction

Smallest shippable artifact: `TradingTools/miniend/scripts/etl/load_window.py` reading
`TradingTools/data/incoming/<YYYY-MM-DD>/<instrument>_1min_<YYYY-MM-DD>.csv`, normalizing, then
`INSERT ... ON CONFLICT DO UPDATE`. Plus the `window_catalog` seed so a new window is a row
insert, not a code change.

```bash
cd "E:/1TradingApp" && python TradingTools/miniend/scripts/etl/load_window.py --window 09-10am --date 2026-09-10 && duckdb $DB -c "SELECT count(*) FROM bars_1min" > /tmp/a.txt && python TradingTools/miniend/scripts/etl/load_window.py --window 09-10am --date 2026-09-10 && duckdb $DB -c "SELECT count(*) FROM bars_1min" > /tmp/b.txt && diff /tmp/a.txt /tmp/b.txt && echo IDEMPOTENT
```

Exit: prints `IDEMPOTENT`. If the count drifts the upsert is an insert, and the "global
layer" claim from sections 1-2 is false. This is the most load-bearing command in the plan.

### Phase 4 — One generated export replaces hand-maintained JSON

Smallest shippable artifact: `TradingTools/miniend/scripts/etl/export_slice.py` writing
`state/slices/<section>__<date>.json` from `bars_1min`, plus a `manifest.json` that is
generated and never hand-edited. No page consumes it yet.

```bash
cd "E:/1TradingApp" && python TradingTools/miniend/scripts/etl/export_slice.py --section 1-2:30pm --date 2026-09-10 && ls -l "state/slices/1-2:30pm__2026-09-10.json" && python -c "import json; print(len(json.load(open('state/slices/1-2:30pm__2026-09-10.json'))['bars']))"
```

Exit: prints `90`. 91 means the end bound is inclusive (`<= 14:30` instead of `< 14:30`) —
the classic off-by-one and the one that quietly poisons every downstream count.

### Phase 5 — The renderer: one page, one section, one day

Smallest shippable artifact: one static HTML file, inline JSON for exactly one date, vanilla
JS/Canvas, shared vertical-line model, measurements in TICKS (NQ = 0.25 points/tick). One day
proves the transform; multiple days only prove layout, so multi-day waits.

```bash
cd "E:/1TradingApp" && f="state/pages/1-2:30pm.html" && test -f "$f" && grep -c "TICKS_PER_POINT" "$f" && grep -c "fetch(" "$f"; echo "size=$(wc -c < "$f")"
```

Exit: `TICKS_PER_POINT` present, `fetch(` count `0`, size <= 250000. A `fetch()` here is a
regression, not an improvement; if a fallback is ever added it goes behind a flag and this
check becomes `== 1` with a comment explaining why.

### Phase 6 — Stacked per-day panes, shared line model, saved-state handshake

Smallest shippable artifact: same page extended to N days stacked vertically, one shared
vertical-line model across panes, `state/chart_state.json` written on interaction, and
line-template files the agent can read back with no screenshot.

```bash
cd "E:/1TradingApp" && python -c "import json; print(sorted(json.load(open('state/chart_state.json')).keys()))" && grep -c "selected_template" "state/chart_state.json" && ls "TradingTools/miniend/scripts/Restructure 2.0/templates" | wc -l
```

Exit: JSON parses, contains `selected_template`, templates directory non-empty. If it will not
round-trip through `json.load`, the read-back contract from section 3 is decorative.

### Phase 7 — Scale rehearsal: 40 dates, then decide

Smallest shippable artifact: a synthetic fan-out of the 17 dates to 40 (shifted dates, rows
marked `synthetic=true`) and a rebuilt page set. Ships no feature — ships two numbers: bytes
per page and seconds to rebuild.

```bash
cd "E:/1TradingApp" && python TradingTools/miniend/scripts/etl/rehearse_scale.py --dates 40 && ls state/pages/*.html | wc -l && du -sh state/pages && time python TradingTools/miniend/scripts/etl/export_slice.py --all
```

Exit: 40 dates of pages, `du -sh` under 50 MB, full export under 90 s. Any single page past
250 KB means the inline-slice decision from section 3 must be revisited *before* the human has
40 days of habit built on it.

## 5. Where I disagree with prior art

Agreements, one line each:

- **RESTRUCTURE_2_0_PLAN.md — "Track 1: Build Section 1-2:30pm"**: agree, and it goes first;
  90/90 coverage is measured, not hoped for.
- **RESTRUCTURE_2_0_PLAN.md — "Track 2: Global Data Layer (Phases 1-2)"**: agree with the
  destination, disagree on the route (below).
- **VARIANT2_PLAN.md — "1. Technology Proposal" / "Why pure HTML/JS"**: agree. No server, no
  build step, one file you double-click is correct for one human analyst.
- **VARIANT2_PLAN.md — "5. Most Difficult Parts" difficulty 1 (syncing vertical lines)**:
  agree it is the hard part, disagree that it is hard *in itself* — it is one shared model.
- **VARIANT2_PLAN.md — ticks, not dollars**: agree, and it must be enforced in code, not
  convention (the Phase 5 `TICKS_PER_POINT` check).

Disagreements, each with what the prior art says, what I do, and the failure it prevents:

**1. "What already exists (no new infrastructure needed)" — VARIANT2_PLAN.md §2.**
Says the JSON files plus `market_features_30m` are enough. I build a real schema with explicit
primary keys, `window_catalog`, and a migration file before any page renders. Why:
`market_features_30m` is 255 rows / 17 dates with only `volume_total`, `net_points`,
`range_points`, `path_points`, `efficiency` — **no OHLC, no per-minute**. A chart off that
table is five aggregates cosplaying as a price chart. "No new infrastructure" holds only if
you never need a price; you do.

**2. Pure HTML/JS with a `fetch()` fallback — VARIANT2_PLAN.md §1 "Fallback if `fetch()` from
`file://` is blocked".**
Says keep a fetch fallback for blocked local reads. I inline the slice, hard-fail the build on
any `fetch(`, and make the *exporter* the fallback path. Why: two data paths means two bug
surfaces and a `file://` path that fails differently in every browser. Failure prevented: the
human double-clicks the page on a locked-down machine, gets a blank chart, and concludes the
tool is broken — while the agent's HTTP-based headless check passed.

**3. Inline-all-data per page — the <=250 KB budget treated as a target, not a ceiling.**
Says inline the slice, <=250 KB. I make 250 KB a build-time gate that fails the export, and
shrink the slice before shrinking the day count. Why: 294 JSON files / 9.6 MB already exist,
182 of them inside `09-10am_open` alone, scattered as
`event_data/normalized/<event>/<YYYY-MM-DD>.json` (20 dates x 8+ events). "Inline everything"
is 9.6 MB on one page — 38x the budget. Failure prevented: a page loading in 200 ms at day 17
and 8 s at day 40, discovered only after the habit is built.

**4. Variant 1 (all sections stacked) vs Variant 2 — RESTRUCTURE_2_0_PLAN.md "Track 3: HTML
Analysis Tool (HTML Steps 0-1)".**
Says pick one of two variants; Variant 1 stacks all sections on one page. I ship Variant 2 as
the product and Variant 1 only as a script-generated diagnostic page, never hand-edited. Why:
in Variant 1 a vertical line means "same clock time" across panes with *different windows* —
09:00 in the 09-10am pane and 09:00 in the 1-2:30pm pane are different events. Failure
prevented: a measurement between two lines that compares two different sessions and reports a
plausible, wrong tick count.

**5. Phased plan ordering — VARIANT2_PLAN.md §6 (MVP -> vertical lines -> measurement ->
section selector).**
I order: section build -> schema -> idempotent ingest -> export -> renderer -> stacked panes ->
scale rehearsal, with the section selector second-to-last, not last. Why: the prior order puts
a measurement UI on data whose idempotency was never tested. Failure prevented: the human
measures three days, the second ETL run double-inserts, and every one of those measurements
quietly doubles. Numbers that were wrong yesterday are worse than numbers that were missing.

**6. Section directories owning their own per-day JSON — VARIANT2_PLAN.md §2 "Data format per
day (suggested)".**
I demote `event_data/normalized/**` to input-only; the export writes
`state/slices/<section>__<date>.json` from DuckDB and section directories keep zero data
files. Why: 294 files with no single owner become six dialects of the same date by month
three. Failure prevented: one section tool diverging from the global schema and producing a
subtly wrong chart for exactly one window — a bug that survives review because it looks like
the others.

**7. Day-selection state and time-axis alignment as "most difficult" — VARIANT2_PLAN.md §5
difficulties 3 and 4.**
I treat both as settled design: one `timeToX(t)` derived from `window_catalog` bounds, one
`state/chart_state.json`. Roughly 20 lines total; neither is a research problem. They are hard
only if each pane owns its own axis and its own selection state — centralize the transform
and the difficulty is deleted rather than solved. Failure prevented: six panes with six
slightly different x-scales where a line at 13:45 lands 4 px off in pane 3 and every
measurement silently absorbs the error.

## 6. Risks, open questions, what I would verify first

Phases 1-5 are low risk because they are gated by numbers. Phases 6-7 hold the assumptions,
and most of them are assumptions about *the human*, not the code. Each row: the assumption I
cannot verify from here, and the cheapest experiment that kills it.

| # | Risk | Unverifiable assumption | Cheapest falsifying experiment | Cost |
|---|---|---|---|---|
| 1 | 30-50 day scale | Page bytes grow sub-linearly past 17 dates | `python TradingTools/miniend/scripts/etl/rehearse_scale.py --dates 40` then `du -sh state/pages` and `ls -l state/pages/*.html \| sort -k5 -n \| tail -3`; largest page > 250 KB kills inline slicing | ~30 min |
| 2 | DuckDB single-writer contention | The human's tool and my ETL never write at the same instant | Run `duckdb $DB -c "SELECT count(*) FROM bars_1min"` while their replay export is mid-write; a lock error is the answer. Also `ls -l TradingTools/data/*.wal` | 5 min |
| 3 | `file://` payload limits | 250 KB inline + canvas draws instantly in their real browser | Open the Phase 5 page by double-click (not `http://`) in Edge; chart must draw with `grep -c "fetch(" == 0`. Their default browser is not mine | 10 min |
| 4 | Human uses saved state instead of eyeballing | `state/chart_state.json` actually gets written and read | Stamp `last_modified` on every write; after one real session run `ls -l --time-style=full-iso state/chart_state.json` and compare to their stated session time. No stamp = the handshake is theatre | 1 session |
| 5 | Tick-vs-dollar unit errors | Every surface reports ticks, none silently reports points | `grep -rn "points" state/pages/ \| grep -v "TICKS_PER_POINT"`; any hit that renders a human-visible number is a defect. `net_points`/`range_points` are points, so a join across `market_features_30m` is the likely leak | 15 min |
| 6 | Rollover dates | Excluding 07-31/08-05/08-11 is a rule, not a manual skip | `duckdb $DB -c "SELECT count(*) FROM bars_1min WHERE instrument='NQ' AND CAST(bucket AS DATE) IN (DATE '2026-07-31', DATE '2026-08-05', DATE '2026-08-11')"`; non-zero means "no session" is a judgment baked into code that pretends to be data | 5 min |
| 7 | Section tool diverges from global schema | Six section dirs will not each invent a slice format | `grep -rl "json.load" TradingTools/miniend/scripts --include=*.py \| wc -l` and `ls TradingTools/miniend/scripts/*/event_data/manifest.json \| wc -l`; more than one raw-JSON loader is the divergence already starting | 10 min |
| 8 | Off-by-one window boundary | `13:00-14:30` means 90 bars, not 91 | Phase 4 acceptance on `2026-09-10`; 91 means the end bound is inclusive | 2 min |
| 9 | Spec drift between section builds | The first report's shape is the shape all six keep | `diff <(grep -o "^# .*" "TradingTools/miniend/scripts/12-1pm"/*.md) <(grep -o "^# .*" "TradingTools/miniend/scripts/1-2:30pm"/*.md)`; a diff now beats six bespoke formats | 10 min |

**Verify before writing any of Phases 2-5, in this order:**

1. **The window boundary.** `< 14:30:00` vs `<= 14:30:00` decides whether every count in this
   proposal is 90 or 91. One query, and it invalidates every acceptance number downstream.
2. **That `replaydata.duckdb` is writable by me.** Read-only access is proven; write access is
   not — that is exactly why Phase 2 targets `schema_dev.duckdb`. `ls -l
   TradingTools/data/replaydata.duckdb` plus one `CREATE TABLE ... AS SELECT` against a copy
   answers it in a minute.
3. **Whether the human's workflow is "look at the chart" or "read the numbers."** If the
   chart, Phases 4 and 6 are the product and `chart_state.json` is a nice-to-have; if the
   numbers, the renderer is decoration and the export is the deliverable. I have been assuming
   the chart. It is the largest unverified assumption here and no command can settle it — ask
   before Phase 5, not after Phase 7.
4. **The dates.** `bars_1min` has 19,161 rows, max bucket `2026-09-15 23:59`, but only 17 of
   20 dates carry a session. Any code treating a dateless session as an error fails on those
   three forever; the exclusion rule belongs in `window_catalog`, not in a comment.
