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
