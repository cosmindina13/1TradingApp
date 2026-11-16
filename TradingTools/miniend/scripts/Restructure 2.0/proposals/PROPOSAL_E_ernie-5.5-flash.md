# Proposal E — three-tier architecture, browser selects / Python measures

## 0. Prior proposals — what I adopt, what I refute

**Adopted verbatim**
- **A §1 decision rule** — "if a datum is a market fact → global, written ONCE; if it is a section's reading → local, referencing a global record by key" is the correct rule and I keep it unchanged. It is the only formulation of the four that survives contact with a sixth section.
- **A's ≤250 KB inline payload budget (hard fail 400 KB)** — correct instinct, correct number. 17 days × 90 bars ≈ 107 KB. I keep the budget but change what goes in it (see §3, order flow).
- **C's "disposable cache" framing** — per-section JSON is allowed *only* as a materialized view regenerated from the global layer, never hand-edited. That single sentence resolves the migration question.
- **D's ">1 consumer → global"** test — same idea as A's, phrased as a cardinality check. Equivalent; no conflict.

**Refuted**
- **B's "JSON files are the only data contract between Python and the browser" is FALSE as written, and I measured it.** B assumed `fetch()` works over `file://`. It does not:
  `strict file:// → TypeError: Failed to fetch`, and with `--allow-file-access-from-files` **still blocked**. The same probe over `http://127.0.0.1` returns the payload. So a sidecar-only design opens to a blank page for the user, on the user's actual workflow (double-click an HTML file). B's §3 must be re-based on either inlining or a server.
- **A's payload schema `{t,o,h,l,c,v,tick_delta}` throws away the store's best data.** `bars_1min` has **25 columns, 100% populated on all 19,161 rows** — `delta`, `cvd`, `buy_volume`, `sell_volume`, `spread`, `spread_bps`, `book_imbalance_0_5`, `bid/ask_depth_0_5`, `liquidity_score_0_10`, `vwap_dev_bps`, `large_trade_count`, `max_trade_size`. Plotting only price is a 25-column table used as a 7-column one.
- **A's "Python computes stats, JS recomputes live, flag drift > 1 tick" is an admission of a design flaw, not a safeguard.** Two implementations of one formula, reconciled by a warning, is a permanent tax. The browser should never compute a measurement at all (§3).
- **B's "build Variant 2 first, Variant 1 falls out" is right but backwards on risk.** Variant 1 (all sections stacked) needs no persistence and no state; it is the cheap win that proves the render path. Variant 2 is where all the risk lives. Sequencing the risky one first buys nothing.

**VERDICT ON A:** sound on Q1–Q2, wrong on §3 measurement authority.
**VERDICT ON B:** sound on stack simplicity, wrong on the file:// contract — the load-bearing assumption is falsified.
**VERDICT ON C:** soundest on migration, thinnest on the hard parts.
**VERDICT ON D:** correct but shallow; 19 lines of §3 for six hard questions.

---

## 1. Verdict on the global layer

**YES.** One global processed-data layer, one DuckDB file, written once, read by every section. Keep A's decision rule; add the cardinality test as the operational form:

> A derived fact is **global** iff two independent consumers could ever have to return the same number for it. Everything else is a **materialized view** of the global layer and is disposable.

**What breaks between now and 30–50 days — measured, not projected**

| signal | today | at 50 days × 6 sections |
|---|---|---|
| files under `scripts/` | **294** (9.6 MB) | **~2,400+** at the same grain (`event × date` × 6) |
| worst offender | **182 of 294 in `09-10am_open` alone** | one section owning a quarter of the tree |
| date coverage | 20 dates, **17 usable** | 50 usable |
| store columns that matter | `bars_1min`: **19,161 rows, 25 cols, 0 nulls** | unchanged — the data is already clean |
| output bloat precedent | `section_overlay_…avgvol.html` = **4.9 MB** vs `07-09am.html` = **50 KB** | repeats per section |

Three failure modes, in order of how much they cost:
1. **No adjudication.** Two sections parse the same minute bar, disagree by a tick, and nothing in the tree detects it. A single row per fact turns that from a debate into a failing test.
2. **The schema gets chosen by file count.** `09-10am_open` already has `event_data/manifest.json`; the sixth section will copy it. That is how a private section format becomes the public contract without a decision being made.
3. **The 4.9 MB lesson is only half-learned.** Output stopped inlining data. Input still inlines it per section — 294 files for 19,161 bars is a filing problem, not a volume problem.

**Cost of now:** one loader, one migration script, one `deprecated.json` per folder.
**Cost of later:** the same work against ~2,400 files with a sixth section already built on the wrong shape.

**What would change my verdict:** two sections provably needing conflicting definitions of the same market fact. That is a grain bug, not a licence for per-section copies.

---

## 2. Data layer design

**One DuckDB file. Three layers. One direction of truth.**

```
replaydata.duckdb  (EXISTING — raw truth, never rewritten)
        │  ingest (idempotent, per (instrument, session_date, resolution))
        ▼
global_processed.duckdb   (NEW — facts, immutable, one row per fact)
        │  emit / materialize
        ▼
per-day slice JSON + state JSON  (DISPOSABLE — browser contract + agent contract)
```

**Why a second DuckDB file and not new tables in `replaydata.duckdb`:** `replaydata.duckdb` is ETL-owned and rebuilt from source; processed facts must survive an ETL re-run and must be droppable without touching raw data. Separate file = separate blast radius. (Cheap to merge later if it proves unnecessary; not cheap to un-merge.)

**Schema — the minimum that answers §1's test**

| table | grain | key | notes |
|---|---|---|---|
| `bars` | 1 min × instrument × date | `(instrument, session_date, bucket)` PK | the 25 columns, verbatim from `bars_1min` — **do not re-shape**; this is the reuse of the existing store, not a copy |
| `sessions` | 1 × date | `session_date` PK | `usable` flag; `07-31/08-05/08-11` = rollover, **excluded, not missing** |
| `events` | 1 × event × date | `(section, event_name, session_date)` PK | the recurrence record: count, denominator, mean ratio, threshold config hash |
| `features` | 1 × feature × date | `(feature_name, session_date)` PK | replaces `market_features_30m`'s 5 thin columns; add OHLC-derived, tick-derived, order-flow-derived |
| `baselines` | 1 × baseline × date | `(baseline_name, session_date)` PK | already exists at 15 rows; keep grain |
| `measurements` | 1 × spec × day set | `(spec_id, session_date)` PK | **line-template evaluation results — see §3** |

**Rules that make it not-rot**
- **Immutable, append-only.** No `UPDATE`. A correction is a new row with a `revision` column; the reader takes `max(revision)` per key. Reproducibility is non-negotiable here — every report must be regenerable bit-for-bit.
- **Idempotent ingest.** `INSERT OR REPLACE` keyed on the PK above; re-running ingest for a date yields identical rows. Test: hash the table before/after a second ingest of the same date.
- **Every row carries provenance.** `source` (`bars_1min`/`event_scan`/`manual`), `derived_at_utc`, `tool_version`. When two sections disagree, the row says which script produced it.
- **No cross-section joins inside the global layer.** `bars` has no opinion about sections. Section semantics live in the *consumer*, which is what makes a sixth section a query instead of a migration.

**Migration and back-compat**
1. Build the loader **read-only** against existing JSON (parse, don't move).
2. Load 17 dates; run a **parity gate**: for every JSON file, every numeric field it contains must match the corresponding global row exactly (0 tolerance for prices/ticks, `1e-9` for ratios).
3. Only when parity is green do consumers switch. Then each source folder gets `deprecated.json` (`{"superseded_by": "global_processed.duckdb", "at": "<utc>"}`) and its files are left in place, untouched, for rollback. **Nothing is deleted on suspicion** — deletion is a separate, later, measured step.
4. Rollback = delete `deprecated.json` and point the consumer back. Under a minute, no data loss.

**New day, zero code change:** `ingest` (new date) → `emit` (regenerate slices) → `render`. Three commands, no edits, no per-section work. The `sessions.usable` flag is what stops a rollover day from silently producing a 90-bar section with no session.

---

## 3. Analysis tool technology + architecture

### Stack

**Python (DuckDB + stdlib) for ALL compute and measurement. Static HTML + vanilla JS + Canvas for display ONLY. No framework, no build step, no Node.**

Justification in five lines:
1. **The browser is a viewer, not a computer.** Every number on screen is computed once in Python and shipped as data; the browser never derives a measurement, so there is exactly one implementation of every formula and zero drift.
2. **`file://` blocks `fetch()` — MEASURED tonight, not assumed.** Strict `file://` → `TypeError: Failed to fetch`; with `--allow-file-access-from-files` → still blocked; the identical page over `http://127.0.0.1` returns the payload. So any design that fetches a sidecar is dead on the user's actual double-click workflow. Inlining is not a preference, it is a constraint.
3. **Canvas, not SVG.** N panes × 90–390 bars is thousands of nodes in SVG. One canvas per pane, one shared draw loop.
4. **Vanilla JS keeps the file openable in five years** with no `npm install` and no supply-chain surface.
5. **One artifact the agent can read** — the same JSON that renders the chart is the JSON the agent parses. No second representation to keep in sync.

**Payload budget (keep A's number, change the contents):** ≤250 KB inline JSON per page, hard fail at 400 KB. 17 days × 90 bars × {t, o, h, l, c, v, delta, cvd, imbalance} ≈ 140 KB. **Order flow is in scope now** — that is the whole difference from A.

### The four hard parts, solved

**(a) Vertical lines shared across per-day stacked charts**

One line model, N panes, one x-transform:
```js
model = {
  domain: {t0, t1},                                  // shared x, ms UTC
  panes:  [ {day, yMin, yMax, canvas, yScale} ],     // y differs per day
  lines:  [ {id, t, label, color, role} ]            // ONE array, shared
}
```
Shared `xScale`, independent `yScale` — that is what makes 10:00 land at 10:00 on all 17 days despite different ranges. Drag mutates `lines[i].t`; one `requestAnimationFrame` redraws every pane from the same array. No per-pane copies → no drift. Snap = 1 minute (the store's grain; sub-minute implies precision that isn't there).

`role` is what makes measurement possible: a line is `delimiter` (09:50, 10:10) or `marker` (10:00, the peak). That single field encodes the user's own description — *"two lines delimit the event, the third sits where the peak happens"* — as data instead of conversation.

**(b) Measuring an interval between lines — and why Python owns it**

The browser sends `{spec_id, lines:[{id,t,role}], days:[...]}` to Python; Python returns the measurement; the browser displays it. The browser does not compute, so the number on screen and the number the agent reads are the same number.

Worked example the user asked for — avg tick spike 09:50–10:10 with the peak at 10:00:

| quantity | unit | derivation |
|---|---|---|
| price delta | points | close(t) − close(t−1) |
| **reported delta** | **TICKS** | `points / 0.25` — **measured: 0 of 19,161 closes off the 0.25 grid; 9,536 off a 0.50 grid → 0.25 is the tick** |
| optional $ | dollars | `ticks × $5.00` ($20/point) — annotation only, never the measurement |
| `ticks_before_peak` | ticks | Σ over [09:50, 10:00) |
| `ticks_after_peak` | ticks | Σ over [10:00, 10:10] |
| `peak_side` | enum | `sign(peak − midpoint)` — "which side of the peak did the move happen" |
| `order_flow_at_peak` | — | `cvd` slope, `book_imbalance_0_5`, `delta` at the marker bar |

That last row is the one none of the four proposals has: **the store already answers "was the spike bought or sold"**, at 100% population. A tick measurement without `delta`/`cvd` beside it is a direction with no cause.

**(c) The front end knowing which days are on screen**

Do not ask the DOM. The pane list is the state: `state.visible_days = [{day, order}]`, and it is the *only* input to both the renderer and the measurement request. Add a day → append to the array → re-render. Remove → splice → re-render. Measurement requests carry `visible_days`, so the agent can never be handed a number computed over days that aren't on screen — the failure mode where the user reads one thing and the agent reports another.

**(d) Persisting and reloading line templates**

```json
// line_templates/<name>.json  — hand-editable, git-trackable, agent-readable
{
  "schema": "miniend.line_template/1",
  "name": "open_drive_10am",
  "section": "09-10am",
  "domain": {"t0": "09:30", "t1": "10:30"},
  "lines": [
    {"id": "L1", "t": "09:50", "role": "delimiter", "label": "leg start"},
    {"id": "L2", "t": "10:10", "role": "delimiter", "label": "leg end"},
    {"id": "L3", "t": "10:00", "role": "marker",    "label": "peak"}
  ],
  "measure": {"between": ["L1","L2"], "peak": "L3", "unit": "ticks"}
}
```
Templates are **plain files, not browser storage** — `localStorage` is invisible to the agent, and the whole point is that the agent can read the same thing the user sees. Load = `fetch` fails on `file://`, so the emitter **inlines the template library** into the page as a `<select>`; the user picks a template, the page applies it, and any edit round-trips back to disk as a download (see (e)).

**(e) Front end → file → agent read-back, no screenshots**

Three routes, ranked by how much they cost the user:

| route | mechanism | verdict |
|---|---|---|
| **1. inline + download** | page writes `state.json`/`measure.json` via `Blob` + `a[download]`; user drops it in `state/inbox/` | **default.** Zero setup, works on double-click, agent reads a real file |
| 2. local server | `python -m miniend serve` on `127.0.0.1`; page `POST`s state, server writes the file | **when it exists.** Then `fetch` works, templates load live, and state lands on disk with no download step |
| 3. File System Access API | `showSaveFilePicker` | needs a secure context + a gesture; treat as an enhancement, not a dependency |

**Critical discipline for route 1:** the download is the *only* write path, so the file must be self-describing and complete in one shot — `state.json` carries `schema`, `generated_at_utc`, `visible_days`, `lines`, `templates`, and every `measurement` with its inputs. The agent then needs one read, not a conversation.

**Server is the endgame** because it also solves "live reload" — but ship route 1 first, since it has no process to keep alive, and a tool that dies with the terminal becomes "broken" at the worst moment.

**(f) Scaling to many future tools without one giant file**

Three seams, enforced by directory, not discipline:
```
analysis/
  core/        # schema, io, duckdb, measurement math      — shared, versioned
  charts/      # one renderer per view                     — additive
  templates/   # line templates (data, not code)           — user-editable
  state/       # inbox/ outbox/ archive/                   — agent contract
  render.py    # one entrypoint: render.py <view> <date-range> → one HTML
```
Rules: **no tool may import another tool's module** (only `core/`); every tool declares its own payload schema; the HTML shell is generated, never hand-edited (edit the emitter or the chart module). A new tool = a new `charts/*.py` + a template dir. Nothing in `core/` changes, so nothing else breaks.

---

## 4. Build order

| phase | deliverable | acceptance command (must pass) |
|---|---|---|
| **0 — section 1-2:30pm** | `13-1430_open/` built from the blueprint: `run_section.py` + pipelines + renderers, no new patterns | `python TradingTools/miniend/scripts/13-1430_open/run_section.py --date 2026-09-15 --check` exits 0; and `bars` for 13:00–14:30 = **90 rows on all 17 usable dates** |
| **1 — global loader (read-only)** | `analysis/core/loader.py` + `global_processed.duckdb` | `ingest --date 2026-09-15` twice → **row counts identical**, and `SELECT count(*) FROM bars` = `19,161` |
| **2 — parity gate** | `analysis/core/parity.py` | every numeric field in all **294** existing JSON files matches its global row (0 tolerance prices/ticks, `1e-9` ratios) → `PARITY OK 294/294` |
| **3 — first real view** | `analysis/charts/section_days.py` → one HTML, 17 days stacked, inline payload | payload **< 250 KB** (assert in the emitter, fail the build at 400 KB); page renders with **no console errors** over strict `file://` |
| **4 — lines + measurement** | lines array, role field, Python measurement endpoint | given template `open_drive_10am` over the 17 dates, `measure.json` returns `ticks_before_peak` + `ticks_after_peak` + `peak_side`, and **re-running yields byte-identical output** |
| **5 — persistence** | template library inlined + `state.json` download | user saves `state.json` → `python analysis/core/apply_state.py state.json` reproduces the same `measure.json` (**byte-diff = 0**) |
| **6 — server (optional)** | `miniend serve` on `127.0.0.1` | page fetches a sidecar successfully (control: the same request over `http://` already returns `OK`); state written to disk with no download step |
| **7 — cutover** | consumers read global; folders get `deprecated.json` | `git status` shows no deleted JSON; rollback = delete one file per folder and repoint |

Phase 3 is the cheapest proof of the whole render path and needs no persistence — that is why it precedes the risky Variant 2 work. **Variant 1 (all sections stacked) is phase 3 with `visible_days` fixed to one day per section**; it is the same code path, not a second build.

---

## 5. Where I disagree with prior art

**With `RESTRUCTURE_2_0_PLAN.md`**
1. It treats the 1-2:30pm section as the first task; I agree with the priority but it must land on the global layer's grain, not on a copy of `09-10am_open`'s folders — otherwise phase 0 creates the migration debt phase 1 exists to remove.
2. Its "recommended order for tomorrow" front-loads section-building over the schema decision. The schema decision is cheaper now and more expensive later; it should be same-day.

**With `VARIANT2_PLAN.md`**
1. Its "pure HTML/JS" stack assumed a fetch path that does not exist over `file://` — the measured result (`TypeError: Failed to fetch`, even with `--allow-file-access-from-files`) invalidates its data-loading section.
2. It puts measurement logic in JS. That guarantees two implementations and a reconciliation step; the browser should select, Python should measure.
3. Its difficulty list is right about *which* parts are hard (line sync, interval math, day selection) but wrong about *why* — the hard part is not the interaction, it is the authority boundary between what the browser decides and what Python computes. Get that boundary wrong and no amount of interaction polish fixes it.

**With `PROPOSAL_A_deepseek-v4.1-flash.md`**
- §1, §2, and the payload budget: adopted.
- §3's `{t,o,h,l,c,v,tick_delta}` and its "Python computes / JS recomputes / flag drift" split: rejected on both counts (§0).

**With `PROPOSAL_B_glm-5.3-flash.md`**
- Stack simplicity and "one user, one machine, client-side beats server-side latency": adopted.
- "JSON files are the only data contract": falsified by measurement.
- "Build Variant 2 first": rejected on risk sequencing.

**With `PROPOSAL_C_big-pickle.md`**
- "Disposable cache" framing: adopted, it is the cleanest migration sentence in any of the four.
- Its §3 never addresses (a)–(f) individually, so there is nothing to adopt there.

**With `PROPOSAL_D_iceman-free.md`**
- The ">1 consumer → global" test: adopted as the operational form.
- Its §3 is 19 lines for six hard questions; correct conclusions, no mechanism.

---

## 6. Risks, open questions, what I would verify first

**Verified tonight, not assumed**
| claim | result |
|---|---|
| `fetch()` works over `file://` | **FALSE.** Strict → `TypeError: Failed to fetch`; `--allow-file-access-from-files` → still blocked; same probe over `http://127.0.0.1` → `OK`. Chrome 10x on this host. |
| NQ tick size | **0.25 pt.** 0 of 19,161 closes off the 0.25 grid; 9,536 off 0.50. |
| `bars_1min` completeness | 25 columns, **0 nulls** in `delta`, `cvd`, `book_imbalance_0_5`, `spread` across all rows. |
| 1-2:30pm coverage | **90 bars × 17 usable dates**, zero gaps. |

**Unverified assumptions, cheapest falsifier for each**
1. **`Blob` + `a[download]` actually produces a file on the user's machine** (headless probe was inconclusive — it needs a real click). *Falsifier:* one manual double-click of a page that saves `state.json`, then `ls state/inbox/`. **Cost: 60 seconds. Blocks phase 5.**
2. **`replaydata.duckdb` is writable** from the project venv (only ever opened read-only here). *Falsifier:* `PRAGMA` a temp table create/drop. **Cost: 10 seconds. Blocks phase 1.**
3. **Window boundary `< 14:30` vs `<= 14:30`** — 90 vs 91 bars. *Falsifier:* `SELECT count(*) … WHERE bucket >= '13:00' AND bucket < '14:30'`. **Cost: 5 seconds. Changes every count in the new section.**
4. **Chart fidelity vs numbers** — whether a 1-min close series is what the user actually reads off the NT chart (tick-level vs bar-level). *Falsifier:* one overlay of the same session, chart beside report. **Cost: one session of eyeballing. Highest value per minute in this whole table.**
5. **Inline payload stays under budget at 50 days.** 50 × 90 bars ≈ 315 KB > the 250 KB target. *Falsifier:* emit a 50-day payload and measure. **This is the one that breaks the design later**, so the emitter must *paginate by window* from day one rather than "narrow the window later".
6. **Does the user want to edit a JSON file and hit refresh, or ask in chat?** D's closing question, and it is the right one. It decides whether phase 5 is a download or a server. **Cost: one question. Blocks nothing else.**

**Risks I would name out loud**
- **Over-engineering.** A global layer for 19,161 bars can look like a cathedral for a shed. The defence is the cardinality test: if it has one consumer, it does not go in the global layer. Apply it ruthlessly, per table.
- **The server becoming mandatory.** If route 2 (server) ships before route 1 (download) is proven, the tool has a process dependency and the user's "double-click and look" workflow dies. Order matters more than elegance here.
- **Schema churn at the grain.** Wrong grain in `features` (e.g. daily instead of per-minute) is worse than no store, because every consumer then routes around it — the `market_features_30m` failure, repeated. Verify grain against the *finest* consumer, not the coarsest.
- **Six sections of divergent event definitions.** `events` needs a `config_hash`; if two sections disagree on a threshold, that hash is the only way to see it.