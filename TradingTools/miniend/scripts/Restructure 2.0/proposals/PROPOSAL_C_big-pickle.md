## 0. Prior proposals — what I adopt, what I refute

Adopted verbatim from A and B:

- **A §2 "A new day with ZERO code change" — drop directory plus `windows` row.**
  A day = a folder under `data/incoming/<YYYY-MM-DD>/`; a window = one insert `('open_6','13:00','14:30')`.
  So `1-2:30pm` is a catalogue row and a coverage query, never a sixth section folder with its own `event_data/`.
- **A §2 "Tables and primary keys" — the table set, the keys, the name rule.**
  The principle is adopted: a store whose only measurement source is the bars, keys that make a double-insert impossible, "no table may be named after a section", and a section writing only its own interpretation rows. The literal names were re-derived in §2 — what survives is `windows`, `section_views`, `event_instances`, `manifest`, plus `load_ledger(source_path, content_hash)` for the one-time import.
  That last sentence is the only thing standing between a designed schema and one chosen by file count.
- **A §2 "Invariants enforced in the schema, not in review".**
  `event_instances` refuses the insert when the date is absent from `sessions` (rollover days are absent rows, so 07-31/08-05/08-11 cannot grow fake instances); `windows` soft-retires by inserting a new spec, never by deleting the row, so old features still resolve; a `section_views` key that does not resolve is a **load failure, not a warning**.
- **B §4 Phase 0 — data-source lock as a gate, not a feature.**
  Exact acceptance `[(19161, datetime(2026, 9, 15, 23, 59))]` with "any other pair = stop", plus `DATA_SOURCE.md` naming the three rollover days as *excluded, not missing*. Cheapest real gate in either document.
- **A §3(d) — the template schema, adopted as the only one.**
  `{version, name, lines[{id,t,price,color,scope}], peak, units:"ticks"}` with `scope: shared | day:<YYYY-MM-DD>` and "unknown higher version = refuse". Adopted against B §3(d), which has no per-day scope — B's level-anchored line at 20145.25 would silently apply to days that never traded there.

Where I materially differ, and why:

- **Delivery is neither one inline payload nor `fetch()`.**
  I ship `analysis/reports/<section>.html` (shell, ≤ 200 KB) plus classic-script sidecars: `analysis/reports/<section>.manifest.js` (`window.__MANIFEST = {rev, section, window, days:[…]}`) and one `analysis/state/days/<YYYY-MM-DD>.js` per loaded day (`window.__DAYS["<date>"] = {bars, meta}`), injected as `<script src>` in manifest order. The same payload bytes are also written to `analysis/reports/<section>.payload.json` for the agent — a dual write whose byte equality the build asserts. A classic script is neither a fetch nor a module, so it loads under `file://` on a double-click, the HTML stays O(1) in size, and cost is O(days loaded).
  B's "JSON files as the only data contract" (B §3) dies on B's own §5 admission that `fetch()` of a sibling JSON is "commonly blocked" under `file://` — an untested data path is not a design, and `python -m http.server` is a debugging contingency, never a delivery mode the user must start.
  A's inline payload dies arithmetically on A's own figures: 90 bars × ~70 B = **6.3 KB/day**, so 39 days = 245.7 KB passes and **day 40 = 252.0 KB trips A's 250 KB gate** — exactly the 40 dates A schedules as its Phase 7 rehearsal. A discovers its ceiling instead of designing it.
- **The 294 JSON files are a build product, not a migration input.**
  A §2 "Migration and back-compat" backfills all 294 as "the only moment JSON is read as a source of truth"; B §4 Phase 1 promotes the `09-10am` manifest to "the schema". Both make hand-shaped JSON an authority.
  I load from `bars_1min` (19,161 rows) + `windows` and *regenerate* `event_data/normalized/**`; the sole exception is interpretation no bar can produce (signals, flagged windows), loaded row-by-row into `section_views`.
  Reason: 9.6 MB of hand-shaped JSON has no grain and no keys to validate against, so a provenance-stamped backfill imports unknown semantics and then calls the import ground truth; and a manifest is a file list — it can say a file exists, never what a row means.
- **Render split is hybrid, not one or the other.**
  Per-pane `<canvas>` for bars, plus **one** SVG overlay per pane-stack for lines, labels and measurement handles. Picking stays free via `pointer-events`, bar paint stays O(1) per pane, and the overlay remains a shared object, so a line is never a per-pane pixel.
  A's canvas-only means hand-rolling hit-testing for draggable lines — which is the entire interaction. B's SVG-everything puts ~4 nodes per bar × 90 bars × 50 days ≈ **18,000 elements** in the DOM (arithmetic: 50×90×4) and reflows on every drag frame.
- **The tick size is a table row, not a constant — and B's number is wrong.**
  One `instrument_spec` row (`NQ, 0.25 pt/tick`), read at export and asserted once, replacing A's `TICKS_PER_POINT` constant: a constant survives one instrument and silently mis-scales the second.
  B §3(b) states "1 tick = 0.5 index points" — a 2× error in the exact unit the user measures direction in. Not stylistic: a 2× unit error has no visual tell on a chart and surfaces only as a tick count that is double.
- **The state round-trip target is a drop folder, not "the one file".**
  A §3(e) writes `state/chart_state.json` through a Blob download and asks the human to move it — but the browser lands it in Downloads with `(1)`, `(2)` suffixes, so "one file, always current, no timestamped pile" is unenforceable with the only write a `file://` page is permitted; B §3(e) asks for a write beside the HTML that a `file://` page cannot perform at all.
  I emit `state/inbox/<section>__<YYYYMMDDTHHMMSSZ>__<hash8>.json`, hash over payload so a stale or duplicate drop is detectable without trusting mtime, print the destination path as literal text beside the button, and read back the newest file whose hash matches the payload shipped.
  Reason: fact 10, the agent has no screen — a state file never dropped is an invisible failure, and a silently stale one is a wrong answer with a plausible timestamp.

VERDICT ON A: partly sound — the data layer is the right layer with the right keys and write rule, but its tool delivery is one inline payload whose own 250 KB gate breaks at day 40, so it fixes storage and re-creates the growth problem in presentation.

VERDICT ON B: partly sound — it diagnoses discovery more sharply than A and contributes the one gate worth keeping, but its load-bearing read path is self-refuted twice: `fetch()` is blocked under the `file://` origin B itself concedes, and "1 tick = 0.5 index points" is a 2× error in the user's unit.
## 1. Verdict on the global layer

**YES — one global processed-data layer, one DuckDB file, is the right call, and the only argument against it is sentiment about the existing JSON tree.**

**Decision rule (apply it as one question):** *would two independent consumers ever have to return the same number for the same `(instrument, window)`?* If yes → global. If two consumers may legitimately disagree → per section. The ambiguous middle — a value computed for one section today, wanted by a second tomorrow — **migrates to global, one-way and permanently.** The reverse move is banned, because it can only be justified by deleting the second consumer, which is strictly rarer than acquiring one; a monotone, append-only scope is the only direction that stays auditable. The resolution of the middle is in *where the disagreement lives*: the **derivation** (`bars_1min` → windowed features) is global and may never differ between sections — they may not disagree about what price did; the **interpretation** (this window is a resistance attempt, threshold 0.4 efficiency) is per section and may differ freely — they may disagree about what it means. That split is the whole design; everything below is its mechanical consequence.

**What specifically breaks, with arithmetic.** Today 294 JSON files / 9.6 MB over 20 dates = **14.7 files and 0.48 MB per date**. At 50 dates: **735 files, 24 MB** — a size that is fine, which is exactly why the failure is not "it gets messy". The failure is a specific moment: *someone asks a question the store cannot be queried for.*

1. **The grid is undescribed.** 294 files against a floor of 20 dates × 8 events = 160 `(event,date)` cells means **134 files belong to event types only some sections define.** The join key is a directory name, so "which dates have a 09:50 spike recorded?" is `ls` across 8-9 directories × N dates and cannot be a `WHERE`. At 50 dates × 9 events that is **450 unwritten-or-written cells with no oracle** — you cannot distinguish "no spike" from "section never ran".
2. **The only structured table can't answer window questions.** `market_features_30m` is 255 rows = **17 dates × exactly 15 buckets**, columns `volume_total, net_points, range_points, path_points, efficiency`: no OHLC, no per-minute, and **no `window_id` column** — the 15 windows are positional, encoded by row order against a hardcoded list. The moment an analyst asks for the 09:50-10:10 tick spike with the peak marked at 10:00 (a 20-minute interval, fact pattern (b) of the spec), the table returns nothing and the answer must come from a JSON file that exists only if that section's script was run.
3. **The 6th section is free today and expensive later.** 13:00-14:30 UTC has **90/90 bars on all 17 dates = 1,530 bars already sitting in `bars_1min`**, and **zero** section-6 JSON files. Adding it now costs a registry row; adding it after 50 dates costs 50 × ~9 = **~450 backfilled files** (derived from 182 files / 20 dates = 9.1 per date in `09-10am_open`). The cheapest possible moment is the one where the section's row count is 0 — this one.
4. **Duplication is already 62% in one directory.** 182 of 294 files live in `09-10am_open` alone. That is not scatter, it is a section that grew its own private store, and the second one to do so will not agree with the first.
5. **The output side has the same disease.** `section_overlay_2026-09-15_avgvol.html` is 4.9 MB against `07-09am.html` at 50 KB — **100×**. That is data inlined into presentation because there was no store to read from. A global layer is what lets the HTML go back to being 50 KB of markup over a query.

No conditions. If a future maintainer needs a section-local number, they get a table with an FK to the global block — never a private file tree.

## 2. Data layer design

**Store: DuckDB at `TradingTools/data/replaydata.duckdb`.** It already holds `bars_1min` (19,161 rows) and both thin feature tables, so the source of truth and the derived layer share one transaction boundary — no export step, no sync bug. Single file, no daemon, readable over `file://` alongside the existing static HTML, and columnar enough that a 1,127-row-per-date scan (19,161 / 17) is free. `historicaldata.duckdb` is not the session store and is not touched.

Alternatives, each killed in one line: **(i) more JSON** — no transaction, no NOT NULL, no FK, no way to enforce one row per `(instrument, bucket)`; the 182-file `09-10am_open` directory is the observed steady state of that approach, not a risk of it. **(ii) SQLite** — row store, no columnar scan, no window functions over typed columns at per-minute granularity, and it buys nothing DuckDB does not already provide *in the file we already query*. **(iii) parquet** — correct for immutable bar export, wrong for mutable per-section interpretation rows: you cannot `UPDATE`, `CHECK`, or FK a parquet file, so every section edit rewrites a whole file and "who is right" degrades to comparing mtimes. **(iv) Postgres** — a service, a port, a password, and a backup story installed on a Windows dev box to serve ~19k rows; pure operational surface, zero query benefit.

**Tables and keys (11 tables — implementable as written).**

```sql
-- ============ GLOBAL: ETL-owned, written once, sections hold read-only handles
CREATE TABLE sessions (                       -- replaces the hardcoded 17-date list
  instrument VARCHAR, d DATE,
  session_open TIMESTAMP, session_close TIMESTAMP,
  PRIMARY KEY (instrument, d),
  CHECK (session_close > session_open));

CREATE TABLE bars_1min (                      -- exists today, 19,161 rows
  instrument VARCHAR, bucket TIMESTAMP,
  open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume BIGINT,
  PRIMARY KEY (instrument, bucket),
  CHECK (high >= low AND low <= open AND low <= close AND high >= open AND high >= close AND volume >= 0));

CREATE TABLE instrument_spec (                -- tick size is a ROW, never a constant in code
  instrument VARCHAR PRIMARY KEY, tick_size_pt DECIMAL(10,4) NOT NULL,
  point_value DECIMAL(10,2) NOT NULL, ticks_per_point INT NOT NULL,
  CHECK (tick_size_pt > 0 AND ticks_per_point > 0));
-- seeded: ('NQ', 0.2500, 20.00, 4). A constant survives one instrument and silently mis-scales the second.

CREATE TABLE windows (                        -- window specs are DATA, not Python
  window_id VARCHAR PRIMARY KEY, label VARCHAR NOT NULL,
  t_start TIME NOT NULL, t_end TIME NOT NULL,
  bars_expected INTEGER NOT NULL,             -- 90 for 13:00-14:30; windows are half-open [t_start, t_end)
  CHECK (bars_expected > 0 AND t_end > t_start));

CREATE TABLE event_defs (                     -- event identity + owning window + declarative predicate
  event_id VARCHAR PRIMARY KEY,
  window_id VARCHAR NOT NULL REFERENCES windows(window_id),
  predicate VARCHAR NOT NULL,                 -- SQL fragment, not a function reference
  CHECK (event_id <> '' AND predicate <> ''));

CREATE TABLE event_instances (                -- the <event>/<date> join that is currently directory names
  event_id VARCHAR NOT NULL REFERENCES event_defs(event_id),
  instrument VARCHAR NOT NULL, d DATE NOT NULL,
  peak_bucket TIMESTAMP, peak_ticks INTEGER,
  PRIMARY KEY (event_id, instrument, d),
  FOREIGN KEY (instrument, d) REFERENCES sessions(instrument, d));

CREATE TABLE window_features (                -- supersedes market_features_30m (255 rows) and generalises it
  instrument VARCHAR NOT NULL, d DATE NOT NULL,
  window_id VARCHAR NOT NULL REFERENCES windows(window_id),
  volume_total BIGINT NOT NULL, net_points DOUBLE NOT NULL,
  range_points DOUBLE NOT NULL, path_points DOUBLE NOT NULL,
  efficiency DOUBLE NOT NULL, bars_seen INTEGER NOT NULL,
  PRIMARY KEY (instrument, d, window_id),
  CHECK (efficiency BETWEEN 0 AND 1 AND bars_seen > 0 AND volume_total >= 0
         AND range_points >= abs(net_points) AND path_points >= abs(net_points)));

CREATE TABLE baselines (                      -- 15 rows today = 15 windows x 1 kind x 1 as_of
  instrument VARCHAR, window_id VARCHAR REFERENCES windows(window_id),
  baseline_kind VARCHAR, as_of_date DATE, value DOUBLE NOT NULL,
  PRIMARY KEY (instrument, window_id, baseline_kind, as_of_date));

CREATE TABLE load_ledger (                    -- idempotent one-time JSON import, auditable
  source_path VARCHAR PRIMARY KEY, content_hash VARCHAR NOT NULL,
  rows_loaded INT NOT NULL, loaded_at TIMESTAMP NOT NULL);
-- makes the import a no-op on re-run: same (path, hash) already loaded means skipped, not re-inserted.

-- ============ PER SECTION: the only two tables a section writer may touch
CREATE TABLE section_views (                  -- the section's READING of the market
  section_id VARCHAR, window_id VARCHAR REFERENCES windows(window_id),
  threshold DOUBLE, flag VARCHAR, overlay VARCHAR,
  PRIMARY KEY (section_id, window_id));

CREATE TABLE manifest (                       -- replaces hand-maintained manifest.json
  section_id VARCHAR, artifact_path VARCHAR, sha256 VARCHAR, built_at TIMESTAMP,
  PRIMARY KEY (section_id, artifact_path));
```

`baselines` being **15 rows for 15 windows** is the tell that baselines were always per-window and only ever looked per-section: `as_of_date` in the PK turns a recompute into an append, so yesterday's baseline survives as an auditable row instead of being overwritten. `instrument_spec` supersedes any `TICKS_PER_POINT` constant in code — tick conversion (`px × 4` for NQ) is applied at the SQL boundary only, so no JS or report template ever multiplies by 4.

**Written once globally vs per section.**

| Global (`sessions`, `bars_1min`, `instrument_spec`, `windows`, `event_defs`, `event_instances`, `window_features`, `baselines`, `load_ledger`) | Per section (`section_views`, `manifest`) |
|---|---|
| Which dates are sessions — rollover days are **absent rows**, never a hardcoded exclusion list | `threshold` — where *this* section says a flag trips |
| The price fact, one row per `(instrument, bucket)` | `flag` — which windows this section marked |
| Time boxes and `bars_expected` | `overlay` — MA / avg-vol / shading choices |
| Event identity, owning window, predicate | `artifact_path` + `sha256` — what this section emitted |
| That an event occurred on a date | — |
| What price did inside a window | — |
| Typical values, versioned by `as_of_date` | — |

A per-section row **must** carry a FK into the global block (`window_id`, or `event_id`), so a section cannot invent a window or an event; the split is enforced at the connection — the section writer opens DuckDB with an explicit two-table write allowlist — not in code review.

**Invariants the schema enforces (not review):** PK uniqueness on all eleven tables → a double-insert is a `ConstraintException`, not a doubled `volume_total`. `NOT NULL` on every measured column → a section that failed to compute cannot write a NULL that later reads as zero. `CHECK (efficiency BETWEEN 0 AND 1)` plus `range_points >= abs(net_points)` and `path_points >= abs(net_points)` → the three geometric relations that review currently eyeballs, now rejected at insert. `FK event_instances(instrument, d) → sessions` → an **orphan event instance is impossible**, and an importer that tries to load a 07-31 / 08-05 / 08-11 file fails loudly instead of creating a phantom 18th date. One honest gap: window *completeness* (`bars_seen = bars_expected`) cannot be a `CHECK` because DuckDB `CHECK` does not subquery, so it stays an acceptance query — `SELECT count(*) FROM window_features f JOIN windows w USING (window_id) WHERE f.bars_seen <> w.bars_expected` must be 0.

**Migration and back-compat, order of operations.** (1) Freeze the JSON tree as a write target — the ETL stops emitting it, the file tree stays as-is and readable. (2) Populate `sessions` from the observed bar range (the 17 usable dates; absent rows are the rollover exclusion). (3) Seed `windows` and `event_defs` from the six sections (five existing + `13-230pm`). (4) Assert `bars_1min` untouched at 19,161 rows. (5) **One-time importer** walks `event_data/normalized/<event>/<YYYY-MM-DD>.json` and upserts `event_instances` + `window_features`, tagging the batch. (6) Load `market_features_30m`'s 255 rows into `window_features` under 30-minute `window_id`s (255 / 17 = 15, matching `baselines`). (7) Load `baselines`' 15 rows with `as_of_date = '2026-11-12'`. During the transition `run_section.py` reads through one thin loader that prefers the DB and falls back to JSON — one flag, one file, and the HTML keeps building.

**The JSON tree becomes a DEAD EXPORT, then is deleted — one milestone apart, and both halves are stated as rules.** Rule for the milestone: no reader may open `event_data/normalized/`; the tree is regenerated by a `--export-json` flag if anyone still wants it, never hand-edited. Rule for deletion: any file under that tree with an mtime newer than the cutover commit is a bug, and the `git rm -r` lands when that check stays clean for one milestone.

**Importer acceptance test — counts *and* a checksum, because counts only catch dropped files, not dropped columns.**
```bash
find TradingTools/miniend/scripts -path '*/normalized/*' -name '*.json' ! -name 'manifest.json' | wc -l   # must equal the imported distinct (event,d) count
```
Expect 293 (294 minus the one `manifest.json`, per fact #8; assumption: exactly one). Then the byte-level check that actually proves no rows were lost: `SELECT sum(volume_total) FROM window_features WHERE batch='json_2026-11-12'` must equal the independently computed sum of `volume_total` over all 293 parsed files, and `SELECT count(*) FROM window_features WHERE batch='json_2026-11-12'` must equal 293 minus exact-duplicate `(event,date)` pairs (duplicates are the one legitimate shortfall and must be listed, not silently absorbed).

**Idempotency: delete-then-insert scoped to the date, inside one transaction.** Re-ingesting `2026-09-16` runs `DELETE FROM window_features WHERE instrument='NQ' AND d=?` and the same for `event_instances`, then inserts — because a PK `MERGE` fixes *duplicate* rows but not rows that **should have disappeared** (a window that no longer qualifies, an event that no longer fires). The state is then verified, not assumed: `SELECT md5(string_agg(window_id || ':' || volume_total || ':' || bars_seen, ',' ORDER BY window_id)) FROM window_features WHERE d=?` before and after a second run must be identical. The failure this prevents is specific: a double-ingest silently doubles `volume_total`, which silently doubles a section's average-volume baseline, which makes every "above average" flag wrong by 2× — and because `baselines` holds only 15 rows, the corruption reads as a plausible new baseline, not as an error.

**A new day, with zero code change.** (1) The existing ETL writes new bars into `bars_1min`; `max(bucket)` advances past `2026-09-15 23:59`. (2) One command — `python -m miniend ingest day --date 2026-09-16` (`run_section.py` stays the only root entrypoint; this is its module form). (3) Self-populating because the loops read tables, not literals: `sessions` gets one row derived from the bar range; `window_features` gets one row per `SELECT * FROM windows`; `event_instances` gets one row per `event_defs` row whose `predicate` fires. (4) Acceptance queries:
```sql
SELECT count(*) FROM window_features WHERE instrument='NQ' AND d='2026-09-16';   -- == (SELECT count(*) FROM windows)
SELECT count(*) FROM sessions WHERE instrument='NQ' AND d='2026-09-16';           -- == 1
SELECT count(*) FROM window_features f JOIN windows w USING (window_id)
  WHERE f.d='2026-09-16' AND f.bars_seen <> w.bars_expected;                     -- == 0
```
**The one step that still needs code today is `baselines`**, which is hand-seeded; the fix is to make it a `CREATE TABLE AS`-style recompute performed *inside* the same ingest, appending a new `as_of_date` — that removes the last edit and is the only change between "zero code change" and true zero.

**The 6th section (13:00-14:30 UTC) is the proof case.** It needs `bars_expected = 90`, and fact #6 says all 17 dates have 90/90 bars — so after one backfill it contributes **17 rows to `window_features` and 17 `(event, date)` cells if it declares events**, with **no new table, no new column, no new Python**. Compare the two paths: as data it is one `windows` row plus rows in `event_defs`, a one-time `--backfill 13-230pm`; as a new section directory it is a script, a `manifest.json`, and ~450 JSON files by day 50. The current `market_features_30m` cannot host this section *at all* without a schema change — it has no `window_id`, its 15 windows are positional, and 13:00-14:30 straddles its buckets. That table is the anti-pattern in miniature: a PK made of "ordinal position in a hardcoded list". `window_features` with `PK (instrument, d, window_id)` is the same 255 rows made addressable, and it is the reason a sixth section is a registry row and not a migration.
## 3. Analysis tool technology + architecture

### Stack

**Decision: Python 3 + DuckDB compute every number; one static HTML file renders them with hand-written vanilla JS over vendored uPlot (40 KB, inlined) — no framework, no build step, no Node.** The page is a *viewer plus a line editor*, never a calculator.

- No Node, no bundler, no `npm install` on a machine that only has Python and a browser: uPlot ships as one `file://`-loadable file, every script inlines, and nothing needs rebuilding when a dependency breaks a release.
- **Python owns truth** (bars, ticks, aggregates, `n`); **JS owns pixels** (panes, drag, hover). A tick number that exists only in JavaScript is a bug.
- `file://` is permanent: the agent has no screen, so the artifact must survive a human double-click.
- One user, one machine, one section at a time — no auth, no CDN, no multiuser, no offline-first cache layer. All cost, no buyer.

**The `file://` loading problem, decided.** Under a `file://` origin the page is opaque: `fetch()`/`XHR` of a sibling local file is blocked outright, and `<script type="module">` imports are blocked too (CORS on a null origin). "The browser loads JSON from disk" is therefore not a design — it is the failure that produces a page working when served and dying on double-click. Options weighed:

| option | verdict |
|---|---|
| Inline payload in the HTML (`<script id="payload" type="application/json">`) | **primary** — the only thing that works on a double-click, zero moving parts |
| Per-view JSON sidecar fetched by the page | impossible on `file://`; keep the sidecar, but as an **agent** artifact, not a browser input |
| Tiny local static server (`python -m http.server 8765`) | **fallback**, only if the payload busts the cap; needs a process, breaks double-click |
| File System Access API | Chrome-only, gesture-per-session, useless for auto-load; *template* files only, later |

Resolution: a **dual write of one identical payload**. `run_section.py` emits the payload bytes twice — inline into the HTML (browser reads it) and as `reports/<section>.payload.json` (agent reads it) — and the build asserts byte equality. Both properties are kept: the HTML is double-clickable *and* greppable as a data artifact.

**Byte budget (hard build assert, not advice).** A 1-2:30pm view is 90 bars/day (fact 6) × 17 days = 1,530 bars; as compact `[minute,o,h,l,c,v]` integer arrays with prices in ticks that is ≈45 KB (≈135 KB at 50 days). Budget: **inline payload ≤ 750 KB, total HTML ≤ 1.5 MB** — 30× the 50 KB `07-09am.html` (fact 4), one third of the rejected 4.9 MB blob. Over budget fails the build and drops that section to sidecar + server mode. The blob was 4.9 MB because it embedded every intermediate series for every event; this embeds only bars a pane can draw.

### (a) Vertical lines shared across per-day stacked charts

**A line is a time-of-day anchor in UTC** (`"t": "09:50"`), never a pixel x and never a date+bucket. That is why the feature works: the same line means 09:50 on every day, so 17 panes share one line set and one drag.

One model, N panels. Lines are painted into **one overlay canvas** absolutely positioned over the whole stack — not one canvas per pane. Per-pane x is derived at draw time: `x = panel.plotLeft + (minutes(t) - minutes(w.start)) / (minutes(w.end) - minutes(w.start)) * panel.plotWidth`. Because every pane opens on the same section window, `x` comes out numerically identical across panes — a *consequence* of the shared mapping, not an assumption baked into painting. A zoomed pane derives its own `x` from the same `t`; that is what makes the design survive zoom.

- **Dragging** one line moves it everywhere: one pointer handler on the overlay, hit-test within 4 px, snap to 1 minute, one repaint, one debounced state write. There is no per-pane drag code to drift.
- **A line outside a panel's window** renders as a 3 px edge tick plus a rotated label on that panel's border — never a dropped line, never a line painted at `x=−40`. A lost line reads as a deleted line and the user re-drags it.
- **Identity:** `id` is stable for the life of the view (survives drag, reload, template round-trip) and is how the agent maps a dragged line back to a named measurement. `t` sorts; `seq` breaks ties for two lines on one minute; `kind` is semantic, not cosmetic.
- **`peak` and `boundary` are the same object with different `kind`** — `kind ∈ {boundary, peak, reference}`, no second widget class. Only `boundary` bounds interval arithmetic; `peak` is a labelled marker locating an extremum inside the window; `reference` is inert scaffolding (session open, prior-day level).

A line: `{"id":"L3","label":"peak","kind":"peak","color":"#e0a020","width":1,"t":"10:00"}`. A set — the unit of save/load, stored sorted by `t`:

```json
{"version":1,"kind":"line_set","section":"09-10am","window":{"start":"09:00","end":"10:00"},
 "lines":[{"id":"L1","label":"spike start","kind":"boundary","t":"09:50"},
          {"id":"L3","label":"peak","kind":"peak","t":"10:00"},
          {"id":"L2","label":"spike end","kind":"boundary","t":"10:10"}]}
```

### (b) Measuring an interval between lines (avg tick spike 09:50-10:10, peak marked at 10:00)

Worked example, exactly three lines: 09:50 `boundary`, 10:00 `peak`, 10:10 `boundary`. **The window is `[min(t | kind=boundary), max(t | kind=boundary)]` = 09:50–10:10.** The marker must not shrink it: if 10:00 were allowed to bound the interval, the tool would answer 09:50–10:00 and report half the spike — the likeliest way this ships subtly wrong.

Per day `d`, from `bars_1min` in `replaydata.duckdb`:

- `open_tick` = close of the bar at 09:50 (first bar ≥ 09:50 if that minute is absent); `end_tick` = close at 10:10; `peak_tick` = **max(high)** over `[09:50, 10:00]`.
- `peak_at` = UTC bucket of that max and `marker_at` = the line's `t`; both are reported because they disagree exactly when the user's eye is right and the marker is late.
- `spike_ticks = peak_tick − open_tick`, `retrace_ticks = peak_tick − end_tick`, `gross_ticks = max(high) − min(low)` over the full window, `retrace_ratio = retrace_ticks / gross_ticks`.

**Units: ticks, integers, always.** Conversion is `px × 4` for NQ at 0.25 pt/tick, applied at the SQL boundary; `px` survives only in a `debug_px` field. Dollars never enter the tool — the user measures direction in ticks, and a `$` column is an invitation to misread P&L.

Aggregate over the days actually selected: `mean` and `stdev` of `spike_ticks`, `retrace_ticks`, `gross_ticks`, plus `mean(retrace_ratio)`, each with **`n = len(visible_days)`** and `n_days_missing_bars`. `n` is a first-class output because 17 today becomes ~50 later: an `n=4` mean must not look like an `n=17` mean, so the block carries `n` and `confidence:"thin"` when `n < 8` (assumption: 8 is where one outlier stops dominating a 20-minute mean). **The computation runs in Python/DuckDB** — `analysis_tools/measure_interval.py`, called by `run_section.py`: one `GROUP BY day` query with `bucket::TIME` filters and one `argmax`. The browser never sums ticks. The agent receives the finished JSON block plus a markdown table it can quote verbatim.

**The trap, handled.** If `marker.t` falls outside `[b0, b1]` the tool **refuses**: `{"ok":false,"error":"PEAK_OUTSIDE_INTERVAL","boundaries":["09:50","10:10"],"marker":"10:24"}`, and the panel paints the set red. Auto-re-sorting a line the user placed is worse than refusing, because it rewrites intent silently; the one permitted fix is an explicit button that names what it will do. Same refusal for `< 2` boundaries, two boundaries on one minute (`ZERO_WIDTH_INTERVAL`), and a window with zero bars on every visible day.

### (c) The front end knowing which days are ACTUALLY on screen

The failure to avoid: 4 panes open, agent answers about 17. **Rule: measurement scope == `visible_days`, never `SELECT * FROM days`.** `measure_interval` takes `visible_days` as a required argument with no default; empty or missing is a hard error, not "all".

Visibility is **state, not DOM**. `visible_days` is an ordered list of ISO dates; DOM order, scroll offset and viewport clipping are consequences. Each day carries a panel record:

```json
{"section":"09-10am","rev":41,"visible_days":["2026-08-14","2026-08-21","2026-09-02","2026-09-15"],
 "panels":[{"day":"2026-08-21","status":"ok","bar_count":60,"first_bucket":"2026-08-21 09:00"},
           {"day":"2026-09-02","status":"no_bars","bar_count":0}],
 "focused_day":"2026-09-15","lines_ref":"L_set_1"}
```

Written to `localStorage["nq.view.<section>"]` on every mutation, debounced 250 ms, plus a synchronous write on `beforeunload` — a reload restores panes and lines instead of a blank page and a re-drag. The agent never reads `localStorage`; it reads the exported state file (§e), which is the same object. **"On screen" ≠ "loaded".** Loaded = the day's bars are in the inline payload (all 17 are, cheaply); on screen = present in `visible_days`. Loaded-but-not-visible is the normal case: add/delete is a filter over the payload, no re-fetch.

- **Added then deleted:** delete removes the day from `visible_days` and `panels`, `rev++`. Add is guarded by `if (visible_days.includes(day)) return;` — a duplicate is a no-op plus a toast, so the list cannot hold a day twice and `n` cannot be inflated by a double-click.
- **Data missing for the window:** the day stays in `visible_days` with `status:"no_bars"`; the pane paints `NO BARS` across its body; it is excluded from aggregates and counted in `n_days_missing_bars`. Never silently dropped — a vanished pane looks like a bug, an empty pane looks like a flat market, and both are lies the user will trade on.
- **Pane scrolled out of the stack:** still on screen, because it is still in the stack. Collapsing is the explicit act that removes it. No auto-prune, because then a scroll would change a measurement.

### (d) Persisting and reloading line templates from disk

```json
{"version":1,"kind":"line_template","name":"avgvol-spike","section":"09-10am",
 "window":{"start":"09:00","end":"10:00"},"origin_date":"2026-09-15",
 "lines":[{"id":"L1","label":"spike start","kind":"boundary","t":"09:50"},
          {"id":"L3","label":"peak","kind":"peak","t":"10:00"},
          {"id":"L2","label":"spike end","kind":"boundary","t":"10:10"}],
 "created_at":"2026-11-12T03:05:00Z","source":"user"}
```

Templates live in `TradingTools/miniend/scripts/Restructure 2.0/templates/<slug>.json` — one file per named set, in the repo, version-controlled, greppable by the agent. That directory is canonical; the page is its client. Writing is the hard part: over `file://` the page cannot take a writable handle on that folder. Options weighed — `Blob` + `<a download>` (works everywhere, one gesture, lands in Downloads), File System Access `showSaveFilePicker` (Chrome-only, real overwrite, gesture per session), clipboard/textarea paste (works when downloads are blocked), a local server POST (needs a process, breaks double-click).

**Decision: `Blob` + `<a download>` primary**, filename `nq_template_<slug>.json`, plus a read-only `<textarea>` with the same JSON for clipboard copy as the zero-dependency fallback. **Load is `<input type="file">` primary** — the one picker that works on every browser from `file://`, with no permission model. File System Access rides on top as an accelerator, never as the only path. Server POST is rejected: saving a template must not require a running process. Download-then-move is real friction, accepted, because the alternative costs the double-click that lets the agent's output be opened at all. **Migration rule: a template that fails to parse, or whose `version` is not in `KNOWN_VERSIONS = {1}`, is REFUSED.** Nothing loads, the parse error and offending field are shown, current lines are untouched. No coercion, no default-filling a partial object, no best-effort line with a missing `t`. A future format is `version:2` plus an explicit `1→2` upgrader run only when both numbers are known. Silent coercion means the user's measurement silently becomes a different measurement.

### (e) Front end -> file -> agent read-back with no screenshots

The load-bearing requirement: the agent has no screen, so chart state must land in a file. Single canonical path: `TradingTools/miniend/scripts/Restructure 2.0/state/<section>.state.json`.

Handshake: user drags lines → page serialises the state object → it lands at that path → agent reads it, re-runs the authoritative numbers from DuckDB, answers in prose or emits a new generated report. The agent never edits the HTML and never writes back into it.

**Decision: an explicit "Hand off to agent" button is the commit; auto-export is a config flag, default OFF.** A debounced auto-export fires mid-drag and the agent reads a line at 09:53 the user was still moving to 09:56 — then answers about a window that never existed. The button marks a deliberate "measure this hypothesis" moment; `auto_export: true` exists for users who prefer flow, with the staleness checks below still enforced.

Transport is chosen at runtime: `location.protocol !== 'file:'` → `fetch('/state/<section>.state.json', {method:'POST'})` with no gesture; `file:` → `Blob` + `<a download>` into `state/`. Same serialiser, same bytes, two transports; the build ships `serve.cmd` (`python -m http.server 8765`) for the live path.

**Stale state is refused, not guessed.** Each file carries `rev` (monotonic int), `generated_at` (UTC ISO) and `payload_rev` (the data build's rev, echoed from the payload). The agent refuses with `STALE_STATE` naming the failed check when: `payload_rev` ≠ the current HTML's; `generated_at` is older than the HTML's mtime by > 30 min (assumption); or `rev` is below the rev in the agent's own last answer. Naming the check lets the user tell "drag more" from "the data was rebuilt under me".

**In the file:** `schema`, `rev`, `generated_at`, `section`, `window`, `payload_rev`, ordered `visible_days[]`, per-panel `{day, status, bar_count, first_bucket, last_bucket}`, `focused_day`, every line `{id,label,kind,color,t}`, `templates_loaded[]`, and `measurement` — the exact Python block from §b, echoed verbatim, or `null`. **Deliberately not in it:** pixel geometry, zoom, scroll offsets, hover state, the DOM, screenshots, any tick number computed in JavaScript (`measurement` is only ever an echo — `null` means the agent must re-run Python), and nothing about accounts or positions.

### (f) Scaling to many future tools without one giant file

The user's worry is right, and the answer is a registry, not discipline. The 4.9 MB overlay is what happens when every series is hand-stitched into one template.

```text
tool/
  shell.html.tpl              <=120 lines   layout, payload boot, registry loader, state bus
  assets/uplot.min.js         40 KB, vendored, inlined at build
  renderers/panel_price.js    <=250 lines   per-day candle/line panel
  renderers/panel_lines.js    <=250 lines   shared overlay + drag
  tools/measure_interval.js   <=250 lines   panel type, line slots, UI wiring
  tools/measure_interval.py   <=200 lines   SCHEMA + run(con, state) -> dict  (the truth)
  registry.json                             id -> {panel, line_slots, output_schema}
```

```json
{"measure_interval":{"panel":"price","line_slots":[{"kind":"boundary","n":2},{"kind":"peak","n":1}],
                     "output_schema":"schemas/measure_interval.v1.json"}}
```

**Adding a tool without touching the shell:** drop `tools/<id>.py` (schema + DuckDB query) and `tools/<id>.js` (panel wiring), add one `registry.json` row. The shell reads the registry at boot, instantiates the declared panel type, validates the current line set against `line_slots` (2 boundaries + 1 peak) and renders `output_schema` generically. A tool whose slots do not fit is disabled with a reason, not crashed. Python mirrors it via `analysis_tools/<id>.py` exposing `SCHEMA` and `run(con, state)`, so `run_section.py` enumerates tools the same way — one registry concept, two languages, no hardcoded list in either.

**Budgets are enforced by the build, not by review.** `tools/lint_budgets.py` (~40 lines: line counts over `tool/**`, `len(payload) <= 750_000`, `len(html) <= 1_500_000`) runs inside `run_section.py` and **fails the section**. A shell over 120 lines means a tool's logic leaked into the shell; that must fail the next build, not be discovered at 900 lines.

**Honest cost.** Three files plus a registry row per tool instead of one 150-line template: roughly 2× the writing effort for tools 1-2, and the indirection is pure overhead until several tools exist. If the user would only ever have two analyses, this is the wrong shape and a single 400-line template wins. It becomes right at 5+ tools, and the roadmap already implies more: 6 sections built or planned (fact 7), each with overlay, tick measure, volume, retrace and a session ladder. Paid once, up front, at the cheapest moment.
## 4. Build order

Seven phases. Each is a *thin* vertical slice: the phase that can be measured by one number
is the phase that ships. No phase depends on a later one. Everything below assumes the layer
in §2–§3; the point of the order is that each phase retires exactly one risk and produces a
file a stranger can `ls` and believe.

**Why the 1-2:30pm section is Phase 2 and not Phase 1.** It is the zero-risk *content* (90/90 bars
on 17/17 dates, no legacy JSON to migrate, and it is the first user of the new tool) — but it is
still a *consumer*. Dropping a one-file window view in front of it costs ~an hour and means the
section is born on the global layer instead of on per-section JSON that Phase 6 would have to
migrate a week later. First consumer, yes; first artifact, no.

**Phase 1 — Window registry + the 13:00–14:30 view (before any section)**
- **Goal:** one SQL file that declares named minute windows and exposes section-ready bars from `replaydata.duckdb`.
- **Artifact:** `TradingTools/data/sql/010_windows.sql` — a `windows(window_key, label, start_min, end_min, dir_name)` table + view `v_section_bars` joined on `bars_1min`. One row: `1-2:30pm_open, 780, 870`. **Windows are half-open `[start_min, end_min)`** — measured, not assumed: `BETWEEN 780 AND 870` returns 1547 rows = 17 × 91, one minute too many; `>= 780 AND < 870` returns 1530 = 17 × 90.
- **Accept:** `python -c "import duckdb;c=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True);print(c.execute(\"select count(*) from v_section_bars where window_key='1-2:30pm_open'\").fetchone()[0])"` → expected **1530** (17 × 90).
- **Retires:** that a *named window over the global store* is a real thing and not a naming convention. If this number is 1530 the "zero-risk section" claim is proven, not assumed.
- **Not yet:** no renderer, no `1-2:30pm_open/` directory, no HTML, no JSON migration, no chart.

**Phase 2 — `1-2:30pm_open/` born *on* the layer**
This is the first consumer, not the first artifact — see §5.
- **Goal:** a section whose only local files are clock/threshold config and prose; all bars come from `v_section_bars`.
- **Artifact:** `1-2:30pm_open/` with `run_section.py`, `docs/`, and a generated `reports/1-2:30pm.html` in the 50 KB class (compare `07-09am.html` = 50 KB).
- **Accept:** `find "TradingTools/miniend/scripts/1-2:30pm_open/event_data/normalized" -name '*.json' 2>/dev/null | wc -l` → expected **0**, plus `grep -o '<h2' "TradingTools/miniend/scripts/1-2:30pm_open/reports/1-2:30pm.html" | wc -l` → expected **8**.
- **Retires:** that a new section can be written *without* per-section JSON. A section that never emits `event_data/normalized/` is the counterfactual to the 294 files.
- **Not yet:** no interactivity, no vertical lines, no manifest, no second section port, no deletion of anything in `shared/`.

**Phase 3 — On-screen state contract (manifest → `state.json` → template store)**
Kill the "agent does not know what is on screen" risk *before* building lines, because lines are
useless if the agent cannot tell which days carry them.
- **Goal:** the renderer draws only what a file says is visible, and stamps that fact back into the HTML.
- **Artifact:** `TradingTools/miniend/scripts/analysis/state/current.json` (`section`, `window`, `days_visible[]`, `lines[]`) + `TradingTools/miniend/scripts/analysis/templates/lines/default.json`; `manifest.json` generalised from the `09-10am_open` precedent into one schema for all sections. One `analysis/` root, sibling to the section dirs — not one per section.
- **Accept:** set `days_visible` to 5 dates, re-run the section, then `python -c "import re;h=open('TradingTools/miniend/scripts/1-2:30pm_open/reports/1-2:30pm.html',encoding='utf-8').read();print(re.search(r'data-days-drawn=\"(\d+)\"',h).group(1))"` → expected **5**.
- **Retires:** the whole screenshot problem. The agent's read-back is one file and one regex; no vision model, no screen.
- **Not yet:** no drawing of lines yet, no line editing UI, no per-section template *editor*. Storage of templates only.

**Phase 4 — Static stacked overlay for 13:00–14:30 (lines from the template file)**
- **Goal:** N days stacked, shared x in minute-of-day, vertical lines at template minutes, all in one self-contained HTML (payload inlined — no `fetch`).
- **Artifact:** `TradingTools/miniend/scripts/1-2:30pm_open/reports/overlay_2026-09-15_avgvol.html`, target < 200 KB. Reference ceiling: the rejected `07-09am_open` blob is 4.9 MB ≈ 100× the normal report (derived).
- **Accept:** `grep -o 'class="vline"' "TradingTools/miniend/scripts/1-2:30pm_open/reports/overlay_2026-09-15_avgvol.html" | wc -l` → expected **15** (3 template lines × 5 visible days), and `wc -c` on the same file → expected **< 200000**.
- **Retires:** that "vertical lines across stacked per-day charts" is achievable without a server, and that the payload can be small when days *and* marks are both bounded.
- **Not yet:** no measurement tool, no live editing, no section switcher, no 40-day view.

**Phase 5 — Second consumer; the 4.9 MB blob dies here**
- **Goal:** `07-09am_open` renders its overlay through the same renderer/payload path; the old file is deleted in the same commit.
- **Artifact:** `TradingTools/miniend/scripts/07-09am_open/reports/overlay_*.html` regenerated at ≤ 200 KB; `section_overlay_2026-09-15_avgvol.html` removed (git baseline is enough — it is tracked).
- **Accept:** `find "TradingTools/miniend/scripts" -name '*.html' -size +1M | wc -l` → expected **0** (today it is 1). Then `git status --short` must show the deletion.
- **Retires:** the user's single loudest complaint — but only *after* a second section proves the renderer is general, not a one-section coincidence. Deleting it in Phase 4 would be deleting the only working overlay before the replacement has a second customer.
- **Not yet:** JSON consolidation is *not* part of this phase. The 294 files survive Phase 5 untouched.

**Phase 6 — Consolidate the 294 JSON files into the store (idempotent, reversible)**
- **Goal:** `event_data/normalized/<event>/<date>.json` becomes rows in `section_events`, loaded once, keyed `(section, event, session_date)`; manifests become generated, not hand-authored.
- **Artifact:** `TradingTools/data/sql/020_section_events.sql` + `tools/load_json_once.py` with a `(path, sha256)` ledger so a re-run is a no-op.
- **Accept:** `python -c "import duckdb;c=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True);print(c.execute(\"select count(*) from section_events\").fetchone()[0])"` → expected **294** while the JSON still exists, then `find "TradingTools/miniend/scripts" -path '*event_data/normalized*' -name '*.json' | wc -l` → expected **0** after the tree is pruned.
- **Retires:** the scatter risk and the "which copy is true" risk. Run the loader twice; if the count moves, idempotency is broken and you found it here, not at 45 dates.
- **Not yet:** no schema change for sub-minute data, no backfill of anything not already on disk, no rewriting of detector literals.

**Phase 7 — Scale rehearsal to ~45 dates**
- **Goal:** prove structure is invariant under 2.6× the dates. Never run against the real store.
- **Artifact:** `C:/Users/cosmin/AppData/Local/Temp/opencode/replaydata_rehearsal.duckdb` (a copy, plus a duplicated 28 fake dates with shifted-but-plausible buckets), and one rehearsal report.
- **Accept:** `cp TradingTools/data/replaydata.duckdb "C:/Users/cosmin/AppData/Local/Temp/opencode/replaydata_rehearsal.duckdb"` then `python -c "import duckdb;c=duckdb.connect('C:/Users/cosmin/AppData/Local/Temp/opencode/replaydata_rehearsal.duckdb',read_only=True);print(c.execute(\"select count(*) // 90, count(*) % 90 from v_section_bars where window_key='1-2:30pm_open'\").fetchone())"` → expected **(45, 0)**: 45 dates, zero partial days.
- **Retires:** every "it works at 17" claim at once — including the size of the stacked payload at 45 days (re-measure `wc -c`; if the overlay crosses ~200 KB at 45 days, the renderer needs downsampling and that is a Phase-4 bug you now have evidence for).
- **Not yet:** no new ingestion path, no real 45th date — this rehearses structure, not data truth. Say that out loud so nobody mistakes it for a data-quality test.

## 5. Where I disagree with prior art

- **DISAGREE:** `RESTRUCTURE_2_0_PLAN.md` "Recommended Order for Tomorrow" puts Track 1 (build 1-2:30pm from `SECTION_BLUEPRINT.md` + `shared/`) *before* Track 2 (data layer) — because it manufactures the migration it will undo five days later: Phase 1 costs one SQL file and turns the section into a consumer instead of a sixth JSON producer.
- **DISAGREE:** `RESTRUCTURE_2_0_PLAN.md` Track 1 step 1 copies the nine-directory skeleton (`pipelines/`, `renderers/`, `render_parts/report_parts_v2/`, `docs/`, `tests/`) into every new section — because that copy is the *cause* of the scatter (182 of 294 JSONs sit in `09-10am_open` alone); a new section should be config + prose over one shared renderer.
- **DISAGREE:** `RESTRUCTURE_2_0_PLAN.md` Variant 1 is sourced from "existing `reports/*.md` — no new data layer needed" — because markdown prose is not a queryable surface, cannot produce a numeric acceptance command, and leaves all 294 files in place.
- **DISAGREE:** `RESTRUCTURE_2_0_PLAN.md` Track 2 claims the four scaling questions are answered "from existing infrastructure" — because `market_features_30m` has 255 rows and only `volume_total, net_points, range_points, path_points, efficiency`: no OHLC, no per-minute, so it cannot back a 1-min chart or an intra-30m spike. New schema is required and the doc does not say so.
- **DISAGREE:** `VARIANT2_PLAN.md` §1 makes `fetch()`-from-`file://` the primary path with `python -m http.server` as the fallback — because the fallback silently changes the delivery contract (a server the user must remember to start, CWD-relative paths) and it is exactly the assumption that must be falsified in Phase 3 rather than discovered in Phase 4. Inline the payload; keep the fallback as a debugging tool only.
- **DISAGREE:** `VARIANT2_PLAN.md` §2 "What already exists — no new infrastructure needed" points workers at `reports/event_1200_events.json` / `event_1200_major_moves.json` — because no such file exists for the 1-2:30pm window (there is no `1-2pm`/`1-2:30pm` directory at all), so its own Phase 1 cannot run: the plan depends on a filename that only proves true for the section that already has it.
- **DISAGREE:** `VARIANT2_PLAN.md` Difficulty 2 defines the "average tick spike" as `max(high) - min(low)` averaged over days — because that is a *range*, not a spike: it cannot mark the peak minute, ignores volume, and answers a different question than "peak at 10:00 between 09:50 and 10:10".
- **DISAGREE:** `VARIANT2_PLAN.md` Difficulty 3 treats "checkbox per day" as sufficient state — because DOM state is invisible to the agent; the contract has to be a file that is written on change and read back (§3), or the whole no-screenshot requirement fails on the one screen that matters.
- **AGREE:** `RESTRUCTURE_2_0_PLAN.md` Track 1's gate — green `--check` + `pytest` before deleting anything. One line: yes.
- **AGREE:** `RESTRUCTURE_2_0_PLAN.md` reuse of `shared/population.py::usable_sessions` for the 17/20 rollover rule — never re-derive usable dates per section.
- **AGREE:** `VARIANT2_PLAN.md` "keep the frontend dumb; the browser never queries DuckDB" — right call; my only change is that the precomputed file comes from one global query, not from per-section reports.
- **AGREE:** `VARIANT2_PLAN.md` §1 choosing no-build-step HTML/JS over Flask/Streamlit for a `file://` deliverable.

## 6. Risks, open questions, what I would verify first

### Unverifiable assumptions

- **`file://` permits what the design needs.** Cheapest falsifier: one 2-file test page opened in the user's actual Chrome, watch the console for a CORS/`fetch` refusal — 1 file, ~5 minutes, and it can only be run by the human. My bet is it fails; that is why Phase 4 inlines the payload and never fetches.
- **17 dates is enough signal for a stacked view.** Falsifier: recompute the same average (e.g. 09:50–10:10 excursion) on 8 dates vs all 17 — 1 command, ~10 minutes. If the mean moves more than ~10% between the halves of the sample, a bare average line is a lie and Phase 4 must show per-day dispersion, not just the mean.
- **The 4.9 MB blob's problem was size, not chart density.** Falsifier: count the plot-marks in the blob vs the 50 KB report — 1 command, ~5 minutes. I expect ≈100× the marks, i.e. size was the *symptom* and density the disease. Consequence: Phase 4's real rule is marks-per-pixel (≈1 mark per 1–2 px) and day-count caps, not "keep the file small".
- **Thresholds are genuinely per-section.** Falsifier: `grep -n` the same literal in two sections' `tools/` and diff — 1 command, ~5 minutes. If three sections carry identical constants, "per-section thresholds" is a fiction and they belong in the global config with an `overrides` column; leaving them per-section guarantees silent drift.
- **The user will tolerate a state-file handshake instead of live chat.** Nothing in the repo can falsify this; cheapest test is one human round trip in a single session (edit `current.json` → re-render → agent reads back). This is the load-bearing assumption of the entire no-screenshot design and I cannot verify it from files. Fallback in the open-questions list.
- **A 1-min bar is fine enough for tick-spike measurement — it is not, and here is the honest answer.** One bar = one row/minute, so a 10-second liquidation burst inside a bar is invisible: you see `high`, `low`, `volume_total` and nothing about *when* inside those 60 seconds. So: (a) the tool reports a **1-min envelope** and the extremum is stamped with the minute, never sold as a tick-accurate peak; (b) every peak marker carries `±60s`; (c) the "average spike 09:50–10:10" is a mean of 20 bars per day — resolution = bar, not tick; (d) if the user needs true intra-minute peaks, that is not an analysis fix, it is a data-acquisition fix (second bars or trade prints), which the store does not have. Falsifier for "does the source even have it": `python -c "import duckdb;print(duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True).execute(\"select count(*) from information_schema.tables where table_name ilike '%tick%' or table_name ilike '%second%'\").fetchone()[0])"` → expect **0**, meaning the ceiling is real today and must be stated in the report, not hidden.

### Open questions, each with a deadline and a fallback

1. **Does `file://` allow multi-file reads in the user's browser?** Needed by **Phase 3** (state file load) and **Phase 4** (payload). Bad answer → single self-contained HTML with the payload and the state inlined; cost is KB and a re-render on every state change, which is acceptable at 45 dates.
2. **Is there any sub-minute data anywhere?** Needed by **Phase 4** (peak marking). Bad answer (expected) → label every extremum `±60s` and keep "spike" out of the field names until a second-bar table exists.
3. **Are the per-section clock/threshold literals actually distinct?** Needed by **Phase 1** (what goes in `windows`). Bad answer → global constants + explicit `overrides` JSON per window; a section gets a row, not a fork.
4. **What is the canonical name of the new section — `1-2pm_open`, `1-2:30pm_open`, `1-3pm_open`?** Needed by **Phase 1** (the `dir_name` column) and Phase 2 (directory creation). Prior art punts this twice. Decision: `dir_name` is *data* in the registry, so the name can change without touching code — but a human must pick one before Phase 2 lands, because a rename later touches every path in every doc.
5. **Will the user accept edit-file-then-re-render instead of asking in chat?** Needed by **Phase 3**, i.e. before the UI exists. Bad answer → provide a one-line "ask box" that appends to `current.json` and a `--pin` list the user can maintain; worst case the tool degrades to one-way (file → human) and the agent loses read-back, which is the failure mode this whole proposal exists to prevent. Escalate to the user rather than guess.

### What I would verify first

1. `python -c "import duckdb;c=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True);print(c.execute(\"select count(distinct cast(bucket as date)), count(*) from bars_1min where instrument='NQ' and hour(bucket)*60+minute(bucket) >= 780 and hour(bucket)*60+minute(bucket) < 870\").fetchone())"` → **measured today: `(17, 1530)`**. Use `BETWEEN 780 AND 870` and you get `(17, 1547)` — 91 bars/day, one duplicated boundary minute. The first thing to verify is that the window is half-open, because a ±1 minute error at the top of a 90-bar chart is invisible and permanent.
2. `find "TradingTools/miniend/scripts" -name '*.html' -size +1M | wc -l` → expect `1`, then count plot-marks inside that one file to settle size-vs-density (Phase 4's only real design constraint).
3. Diff the threshold literals of two existing sections' `tools/` (`grep -n` on the same constant, then `diff`) → decides whether Phase 1 is a registry or a fiction.
4. The sub-minute table check above → expect `0`; it fixes the wording of every peak label before any code is written.
5. One human question, no command: "will you edit a JSON file and hit refresh instead of asking me in chat?" Everything in §3 hangs on the answer.
