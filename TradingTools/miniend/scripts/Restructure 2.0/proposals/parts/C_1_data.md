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
