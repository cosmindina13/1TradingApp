# PLAN — flatten `09-10am_open`

**Written:** 2026-11-26 · **Revised:** 2026-11-27 — **Phases 0,2,3,5 + emitter done**
**Status:** **flat except the chart handoff** · Phase 4's deletion half is blocked on charttools B1.
**Sequence:** first section flattened, before the charttools restructure.
**Procedure:** `scripts/docs/SECTION_RESTRUCTURE_PLAYBOOK.md` — this plan fills that
playbook's per-section slots. Do not re-derive the sequence; run the playbook.
**Source:** `docs/PLAN_flatten_09-10am.md` (SUPERSEDED; kept as the *why*).
**Checkpoint:** commit `24ff7f7`, tags `pre-charttools-restructure` + `charttools-plan-ready`.
**Superseded copy of v1:** `$TMPDIR/PLAN_0910_v1_backup.md` (pre-decision draft).

---

## 1. Measured starting state

| measure | 09-10am now | 07-09am (reference) | delta |
|---|---|---|---|
| total files (excl `.retired`, `__pycache__`) | **253** | ~85 | 3× |
| `docs/*.md` | **14** | 1 | 14× |
| `event_data/**/*.json` | **180** | 0 (uses `findings/`) | 180 files |
| `findings/*.json` | 2 | 11 | −9 |
| `*.html` in section | **3** | 3 (2 named legacy + 1 overlay) | — |
| `tools/*.py` | 7 | 7 (incl `nt/`) | — |
| `chart/` files | 6 | 7 | — |
| `renderers/*.py` | 7 | 8 (one `.retired`) | — |
| root files | 3 ✓ | 3 | **already correct** |

**The 180 JSON breakdown** (71% of the whole section):

```
event_data/normalized/<family>/<date>.json   8 families × ~20 dates = 157
  ├─ 0900_0910 (20)   0915_1000 (20)   0919_drop (20)   box_flag (20)
  ├─ event_length (20) london_open (20) outcomes (17)    phase (20)
event_data/normalized_15s/                    20
event_data/{context_buffer,context_diagnostics,manifest}.json   3
event_data/reports/09-10am.md                ← a report living in an evidence folder
```

Root files are already right: `run_section.py`, `README.md`, `section.meta.json`. The
section does not need re-organising at the root — it needs its **evidence moved into the
DB** and its **docs evicted**. Mostly ready, needs cleaning.

---

## 2. Decisions — RESOLVED 2026-11-26

| id | question | decision |
|---|---|---|
| **D-A** | evidence store | **`global_processed.duckdb` → `section_findings`** via `core/store.py` (the single writer). Most evidence goes in; keep local only where 07-09am keeps local |
| **D-B/C** | §2c 15-sec + §2d London engine | **ONE engine, kept local**, optimised and out of the way; retire later if the data earns nothing |
| **D-D** | documentation | **`scripts/docs/` is the home**; each section keeps `README.md` + `docs/REPORT_INDEX.md` only |

### D-B/C · §2c and §2d are the SAME measurement — measured, not inferred

```
tools/event_london_opening.py:279   def analyze_event_0900(date_str, resolution="15sec")
      WINDOW_START 08:45:00 · WINDOW_END 09:15:00 · sell scan → 09:35
      RES_CONFIG default 15sec → table bars_15sec

pipelines/build_event_data.py:202   resolution = "15sec"
pipelines/build_event_data.py:203   result = module.analyze_event_0900(day, "15sec")
      writes event_data/normalized/london_open/<date>.json
      AND    event_data/normalized_15s/<date>.json        ← same run, two families

render_parts/report_parts_v2/c2_opening.py:31   norm15 = complete["normalized_15s"]      → §2c
render_parts/report_parts_v2/c2_opening.py:94   london[…].measurements.surge.vol_ratio    → §2d
```

**One engine produces both families; two adjacent report sections publish two slices of
one run.** Consequences:

- There is **ONE tool** to keep and optimise, not two: `tools/event_london_opening.py`.
- **§2c is a view of §2d's data**, not an independent feature.
- If the data proves valueless, retiring that one engine removes **both** sections in a
  single cut — a bonus, not a cost. Decide with
  `python tools/event_london_opening.py --all-dates --bars 15sec --aggregate` first.
- **The 20 `normalized_15s/*.json` are derived and safe to drop**: the source bars are
  already in the DB — `main.bars_15sec`, **76,422 rows**. Nothing is lost.

### D-A · The store already exists — `global_processed.duckdb`, **not** `replaydata`

**Two databases, two roles. Naming the wrong one was my error; this is the measured split:**

| db | size | role | access |
|---|---|---|---|
| `TradingTools/data/replaydata.duckdb` | 322 MB | **raw bars only** — bars_1min 19,161 · bars_5sec 228,759 · bars_15sec 76,422 · bars_1sec 1,195,544 · l2_snapshots_1sec 940,186 (＋ `_raw` twins) · market_regime_baselines_30m | **read-only, never written** (`shared_features/features.py:23`: *"Raw bars stay in `replaydata.duckdb` and are only ever read"*) |
| `TradingTools/data/global_processed.duckdb` | 17 MB | **processed / derived** — `section_findings` **465 rows**, market_features 663, market_features_30m 255, market_features_sub 765, spike_recurrence 679, structure 820, market_grades 255, market_transitions 93, market_nulls 1 | written by **`core/store.py`** — *"The single writer for TradingTools/data/global_processed.duckdb"* (`core/store.py:748`) |

**`section_findings` already exists. Do not create it.** Real schema (measured):

```
PK (section_id, tool, session_date, window_name)
payload VARCHAR · source_tool · tool_version · config_hash · derived_at_utc
```

Note the grain: **one row per session, payload nested** — not one row per family. An earlier
sketch in this plan proposed `(section, family)`; that was both wrong and a duplicate of a
live, populated table.

**07-09am already does exactly what this section must copy:**

- `07-09am_open/pipelines/coverage_check.py:139` — *"One `section_findings` row per session,
  via the one section-facing write"*; then it **gates** on it
  (`COVERAGE GATE FAIL -- no {TOOL} rows for {SECTION_ID} in section_findings`).
- `07-09am_open/pipelines/scan_range_episodes.py:235` · `scan_volume_episodes.py:122` —
  one row per session, episodes nested.
- `07-09am_open/pipelines/migrate_soh_findings.py` — **the migration template**: move
  per-day rows from files into `section_findings` (PK has no anchor column, which the file
  documents explicitly).

### ⚠️ So the prerequisite is NOT a new accessor — it is `core/store.py`

`core/store.py` is already the single writer and already exposes
`read_rows("section_findings", section_id=…, tool=…)` and `row_hash(...)`. Phase 2 **uses**
it; it does not re-implement it. A `shared/evidence.py` of my own invention would have been
a second writer for the same table — the exact class of defect this whole restructure exists
to remove.

### Evidence shape — "manage it like 07-09am"

- **Most evidence → `section_findings`**, one row per `(section_id, tool, session_date)`,
  payload nested. The per-date `event_data/normalized/<family>/<date>.json` tree is what
  disappears: one DB row replaces each family's 20 files.
- **Keep local only where 07-09am keeps local** — this is not a 100% mandate. Anything 07-09am
  retains as a file may stay a file; record what stayed and why.
- Mapping: `(section_id='09-10am_open', tool=<family>, session_date=<date>)`. The 8 families
  map to 8 `tool` values; `normalized_15s` is the `london_open` run at 15-sec and should not
  be a 9th tool.


### D-D · Docs

`scripts/docs/` is the home. A section keeps `README.md` + `docs/REPORT_INDEX.md` and
nothing else. Historical docs are **moved** to `scripts/docs/archive/<section>/`, never
deleted — except where a generated artifact already supersedes them.

---

## 3. Phase 0 — baseline (read-only, do first)

**RUN 2026-11-27, recorded here as the plan requires:**

| gate | baseline exit | note |
|---|---|---|
| `run_section.py --check` | **0** | reports matched evidence |
| `pytest 09-10am_open/tests/ -q` | **1** | ONE pre-existing failure: `test_normalize_result_separates_measurements_and_labels`, `KeyError: '0900_0910'` at `pipelines/build_event_data.py:148` |

A pre-existing red stays pre-existing — it is not repaired by this restructure, and
acceptance was therefore **no NEW failures**, not exit 0.

```bash
cd TradingTools/miniend/scripts
../../.venv/Scripts/python.exe 09-10am_open/run_section.py --check > "$TMPDIR/b_check.log" 2>&1; echo "CHECK_EXIT=$?"
../../.venv/Scripts/python.exe -m pytest 09-10am_open/tests/ -q   > "$TMPDIR/b_test.log"  2>&1; echo "TEST_EXIT=$?"
```

Note for the next section: the venv is at the REPO root, so from `scripts/` it is
`../../../.venv/Scripts/python.exe`, not `../../`.

---

## 4. Phase 2 — evidence → DuckDB  (**the big phase**)

| # | step | detail | gate |
|---|---|---|---|
| 2a | **read `core/store.py` first** | confirm the single-writer API (`write`/`read_rows`/`row_hash`) and the `section_findings` PK grain **before writing a line** | a no-op read round-trip returning 07-09am's existing rows |
| 2b | **migrate, copied from `migrate_soh_findings.py`** | new `09-10am_open/pipelines/migrate_0910_findings.py`: `event_data/normalized/<family>/<date>.json` → **one `section_findings` row per `(section_id, tool=family, session_date)`**, payload nested; `manifest.json` → delete (generated metadata) | rows per family == source file count; **07-09am rows untouched** |
| 2c | **keep local where 07-09am keeps local** | not a 100% mandate — anything 07-09am retains as a file may stay a file. Record what stayed and why in `docs/REPORT_INDEX.md` | a written list of what stayed local |
| 2d | **repoint the readers** | 5 pipelines (`build_event_data`, `outcomes`, `spike_measurements`, `volume_context`, `build_context_buffer`) + `render_parts/report_parts_v2/*` + `run_section.py` → `store.read_rows("section_findings", …)` | full rebuild exit 0 and **every report's session count non-zero** |
| 2e | **retire `event_data/`** | delete after 2d proves clean; `event_data/reports/09-10am.md` → `reports/` or delete if superseded | `find 09-10am_open -type d -name event_data` → absent |
| 2f | 07-09am later | already on the DB for 4 of its tools; no change needed here | — |

**The silent-empty trap:** a reader left pointing at `event_data/` will not raise — it
`continue`s and writes a plausible empty result. After 2d, assert non-zero session counts
in the rebuilt reports; a green exit code proves nothing about content.

`bars_15sec` stays the engine's source. The 15-sec path becomes: engine → DB → report.
No JSON on disk.

---

## 5. Phase 3 — docs: 14 → 2, everything else into `scripts/docs/`

**Home rule:** `scripts/docs/` is the single documentation place, so nobody hunts six
sub-folders. A section keeps `README.md` (local scripts + local issues) and
`docs/REPORT_INDEX.md` (its generated reports). Nothing else.

| file | verdict | destination |
|---|---|---|
| `docs/INVENTORY.md` | **REPLACE** | `docs/REPORT_INDEX.md` (drop `section_index_layout: legacy`) |
| `docs/FEATURE_MATRIX.md` | **DELETE** | superseded by `charttools/sections/registry.json`; one of the 113 dead-path files |
| `docs/LIST_OF_TOOLS.md` | **DELETE** | `section.meta.json` census + `run_section.py` `RENDERERS` are authoritative |
| `docs/WIP_CHART_REDESIGN.md` | **DELETE** | charttools owns the chart; it targets a page being removed |
| `docs/DATA_CONTRACT.md` | **ABSORB** | shared schema → `scripts/docs/SHARED_DATA_SCHEMA.md`; section families → `README.md` |
| `docs/PLAN_flatten_09-10am.md` | **MOVE** | `scripts/docs/archive/09-10am/` |
| `docs/PLAN_report_restructure_2026-11-07.md` | **MOVE** | `scripts/docs/archive/09-10am/` |
| `docs/V2_DESIGN.md`, `docs/V2_MIGRATION_PLAN.md` | **MOVE** | `scripts/docs/archive/09-10am/` |
| `docs/FINAL_GAP_AUDIT.md`, `docs/GAP_ANALYSIS_vs_07-09am.md` | **MOVE** | `scripts/docs/archive/09-10am/` |
| `docs/SPIKE_DATA_AUDIT.md`, `docs/SPIKE_MEASUREMENTS_IMPACT.md` | **MOVE** | `scripts/docs/archive/09-10am/` |
| `docs/BOX_FLAG_VARIANTS.md` | **MOVE** | `scripts/docs/archive/09-10am/` |

9 moved · 3 deleted · 1 absorbed · 1 replaced → **2 remain.** Docs are **moved, never
deleted**, except where a generated artifact already supersedes them.

`section.meta.json` → `docs.required.section_index: "docs/REPORT_INDEX.md"`, drop
`section_index_layout`, null the `data_contract`/`list_of_tools` optional slots.
⚠️ `miniend.section_meta/1` is **schema-validated** — check
`architecture/contracts/schemas/` before changing `docs.required`; bump the schema if a
slot is removed rather than nulled.

---

## 6. Phase 4 — chart handoff (policy P-B)

| now | verdict |
|---|---|
| `chart/render_report_html.py` | **DELETE** — writes `reports/09-10am.html`, the page the chart tool replaces |
| `chart/build_0910_chart.py` | **DELETE LAST** — only after `?section=09-10am_open` renders |
| `chart/build_section_chart.py` | **DELETE LAST** |
| `chart/_prev/09-10am.html` | **DELETE** |
| `chart/report_parser.py` | **CHECK** — delete with the HTML writer if it was its only consumer |
| `chart/README_HOW_TO_EDIT.md` | **REWRITE** for the payload emitter |
| `reports/09-10am.html`, `reports/09-10am_chart.html` | **DELETE** |

Add `chart/build_0910_payload.py`: window **08:45–10:15** (X0 525, X1 615, 90 bars),
`buffer_min: 15`, `section: 09-10am_open`,
`layers: [bands, markers, legEvents, hover, recurrence]`, `phase_anchor: "09:00"`.

**Hard sequencing with charttools:** the emitter can land now and pass the contract test,
but `?section=` renders only **after charttools step B1** (`band_grid` into the payload).
Without B1 the hover box is empty for **09:10–10:15 — 66 of 90 bars**. Therefore:
**emit now, verify hover after B1, delete the legacy chart last.**

---

## 7. Phase 5 — tools: 7 files, one is the survivor

| file | verdict |
|---|---|
| `tools/event_london_opening.py` | **KEEP — it is the engine behind §2c AND §2d.** Local, 15-sec default. Anchor: 08:45–09:35 (WINDOW_START/END + sell scan). Optimise: out of the rebuild path (a deliberate measurement, not a stage), aggregate run cached, invoked **once** per rebuild rather than once per family. Retire only if the aggregate proves valueless. |
| `tools/.retired_event_0900_0910_patterns.py` | **MOVED** into `.retired/retired_event_0900_0910_patterns.py` — already named retired, wrong folder. **RETIRED.** |
| `tools/check_doc_claims.py` | **LIFTED** to `scripts/tools/check_doc_claims.py` — a doc auditor with no section coupling. |
| `tools/consumption_0910.py` | **KEEP.** Windows at L47–53: SCAN 540–630, SEARCH 540–585, PRE 510–540, RES 585–630, FETCH 510–630. Not all anchors fall inside 540..600, but it is **imported by a live pipeline** (`pipelines/outcomes.py:53`), and it is an EXTENSION (imports `shared.consumption.detect_event7` at L42 and supplies this section's windows at L93–99), not a comparison. Its window escape is a **latent boundary defect, flagged not fixed** — do not retire it. |
| `tools/event_0915_1000_patterns.py` | **KEEP — retired in error once, restored byte-identical to HEAD.** Anchors 09:00–10:00 (fetch L69, early trend L81–83, 5-min windows from 09:15 L89) are inside 540..600. It has **zero `import` statements pointing at it** — and it is still live: `build_event_data.SCANNERS["0915_1000"]` loads it by `importlib.util.spec_from_file_location`. A grep for imports CANNOT see that; do not retire on a grep. |
| `tools/event_0919_drop_scanner.py` | **KEEP — same trap.** Anchors 09:15–09:21 (TARGET_MIN 09:19 L63, PRE 09:15 L64, POST 09:21 L65; early trend L95–97), all inside 540..600. Zero importers, but live via `SCANNERS["0919_drop"]` + `spec_from_file_location`. Imports only `shared.measurements.segment_metrics` (L49). |
| `tools/legs.py` | **KEEP — live leg owner behind two families.** WINDOW_START/END 09:00:00/10:00:00 (L67), SCAN 525–600 (L77), EARLY 540–564 (L78), LATE 565–599 (L79). Imported via `EVENT_MODULES` as both `event_length` and `phase`, loaded by `spec_from_file_location`. **Duplicate check MEASURED:** vs `renderers/render_shared_legs.py` there is **zero shared function name** (that renderer has only `_num/_share/_hm/_spread/_pair/_band_threshold/_status/render/main`; `legs.py` has `detect_events/measure_session/build_aggregate/fetch_bars/build_event/detect_legs/classify_start/is_persistent/classify_session`) — it is a consumer of the same shared primitive, a different layer. Arithmetic is delegated to `shared.measurements.segment_metrics` (L101, L337), so nothing is duplicated. |

**Verdicts: 5 KEEP · 1 RETIRED · 0 DELETED.** The lesson this section paid for: **grep for
`spec_from_file_location` before retiring any tool** — `build_event_data` loads three of
these by path, so "zero importers" is not evidence of being unused.

Boundary test per file, **before** writing anything: is every anchor inside
`window_min [540, 600]`; and is it an *extension* (imports a shared tool, runs it on this
section's anchors → KEEP) or a *comparison about* a shared tool (foreign anchor → DELETE).
Retire into `09-10am_open/.retired/` with a `SUPERSEDED`/`RETIRED` header.

---

## 8. Report-side open questions

| § | question | status after this revision |
|---|---|---|
| §2c | 15-sec surge keep local? | **CLOSED** — same engine as §2d, kept local |
| §2d | London-open engine keep local? | **CLOSED** — kept local, optimised |
| §7 | parked → on-demand tool | open, **content only** — `c7_parked.py`, no structural impact |
| §6 | cross-event descriptive only | open, content only — `c6_cross.py` |
| §10 | roster per-session | open, content only — `c10_roster.py` |

Only §2c/§2d touched files this plan moves; both are decided.

---

## 9. Acceptance — all 15 playbook ticks

| measure | target |
|---|---|
| total files | ~85 (from 253) |
| `docs/*.md` | 1 (`REPORT_INDEX.md`) |
| `event_data/` | **absent** |
| evidence in DB | `section_findings` rows for each of the 8 tools, `section_id='09-10am_open'` |
| `*.html` in section | **0** |
| `chart/` | emitter + payload + README only |
| `run_section.py --check` | exit 0 |
| `pytest tests/` | exit 0, count ≥ baseline |
| full rebuild | exit 0, exit code captured via file |
| idempotency | two renders byte-identical |
| session counts | **non-zero in every report** |
| sibling sections | `--check` still green |
| 07-09am | **untouched and still green** — the accessor's JSON fallback proves it |

---

## 10. Order of work

```
0   baseline (record exits)                                    ← now, read-only
↓
2a  read core/store.py (single writer API + PK grain)          ← do not write code yet
2b  migrate_0910_findings.py, copied from migrate_soh_findings.py
2c  event_data/<family>/<date>.json → section_findings rows (keep local where 07-09am does)
2d  repoint 5 pipelines + render_parts  → non-zero counts
2e  delete event_data/
↓
3   docs 14 → 2 · 9 archived to scripts/docs/archive/09-10am/
↓
5   tools boundary test (london engine = the survivor)
↓
4   build_0910_payload.py  (contract test only; renders after charttools B1)
↓
6   full rebuild → idempotency → 15 ticks
↓
7   commit (one section, one commit)
↓
DELETE legacy chart + the 3 html   ← LAST, once ?section=09-10am renders
```

🦝 *Raccoon note: the two "small pointless tools" turned out to be one engine wearing two
labels — so the thing we keep is a single file, and the twenty 15-second JSONs were
already sitting in `bars_15sec` the whole time. The dumpster was less full than it looked.
It was just badly labelled.*
