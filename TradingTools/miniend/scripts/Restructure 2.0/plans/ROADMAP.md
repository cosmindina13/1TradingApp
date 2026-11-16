# Restructure 2.0 — MASTER ROADMAP: the first next step

**Status: PHASES 1–4 PARTIALLY BUILT.**
**Date: 2026-11-12. Last measured 2026-11-16. Supersedes all sequencing in the individual plans.**

> **⚠️ READ `plans/README.md` FIRST.** It states which plans are live vs retired, and
> what is actually built. Several documents below say "PLAN ONLY. Nothing built." —
> that was true when they were written and is **stale**. Where this roadmap disagrees
> with `charttools/`, **`charttools/` wins** — the plans predate the build.

**Measured state, 2026-11-16:**

| phase | state |
|---|---|
| 1 — DB layer | ⚠️ PARTIAL — `core/store.py` + `core/parity.py` exist (`store.py --selftest` passes, 11 tables). `core/flatten.py` **absent**. 10 of 11 tables empty |
| 2 — shared tools | ⚠️ PARTIAL — `shared/spike_builder.py` exists and is used by 3 sections; no `spike_measurement.py`, no `core/tool_registry.py` |
| 3 — 1-230pm section | ✅ DONE — `--check` exits 0, tests present |
| 4 — analysis tool | ⚠️ PROTOTYPE DONE — 2 of 6 sections wired; Variant 1 not started |

**Next three things, in order:** (1) `core/flatten.py`, (2) Variant 1 with per-section
pagination, (3) emitters for `10-11am` and `11-12am` (which have no `chart/` at all).

**Read this first.** It is the single ordered path from today to a working analysis tool.
Everything else in `plans/` is reference; where a detail here disagrees with an older plan,
**this document wins on order and the older plan wins on detail.**

---

## 1. The order, and why

The user's own logic, made explicit:

| # | phase | why it is here |
|---|---|---|
| **1** | **Data pipeline** — `global_processed.duckdb` + shared tools write to it | the analysis tool needs data that is *accessible and reliable*. Nothing else can be trusted until this exists |
| **2** | **Shared tools across all sections** — spike measurement first | we must all work from the **same data**, or the analysis tool compares numbers that were computed differently |
| **3** | **1-230pm section** — from `proposals/SECTION_BLUEPRINT.md` | the last missing section; it is the **first consumer** of the new layer, so it proves the layer |
| **4** | **Analysis tool** — Variant 1 then Variant 2, per the documented proposals | last, because it is the hardest and it consumes everything above |

**Modular rule (user):** develop so we never have to plan everything at once. Each phase ends
with a runnable acceptance gate. A phase that fails its gate stops the line — it does not get
papered over.

---

## 2. PHASE 1 — Data pipeline

**Goal:** one new database that every section reads, written by shared tools, replacing per-section
JSON scatter.

**Deliverables**
1. `TradingTools/data/global_processed.duckdb` — new file. **`replaydata.duckdb` is never written to.**
3. `core/store.py` — the **only** writer. Sections get read-only handles.
4. `core/flatten.py` — the flatten round-trip tool, with proof (measured 2026-11-16: 394 files → 97 family shapes).
5. `core/parity.py` — every numeric field in existing JSON must match its global row.

**Measured basis**
- 394 JSON files collapse into **97 family shapes** (149 distinct structural signatures); 34-file date runs collapse to one shape each. Verified 2026-11-16 by `python -m core.flatten --audit` → exit 0.
- 7 shapes account for 249 files. Biggest: `09-10am/event_data/normalized/*` = **177 files → 8 tables**.
- At 50 dates: **~56,355 rows** — trivial for DuckDB. *Size was never the problem; shape is.*

**Rules**
- one row per fact; **no table named after a section** (a section-named table is a design leak)
- immutable, append-only; a correction is a new row with a `revision`
- every row carries `source_tool`, `tool_version`, `config_hash`, `derived_at_utc`
- the DB is **disposable** — rebuildable from `replaydata.duckdb`
- **no dual-write**: never write the same fact to JSON and the DB

**Acceptance**
```
python -m core.store --selftest                 # exit 0
python -m core.flatten --shape 0900_0910        # ROUNDTRIP OK 20/20
python -m core.parity --all                     # PARITY OK 34/34
```

**Kill test first:** fingerprint the 09-10am families (177 files). If the round-trip fails, the
whole DB approach is wrong and we stop here.

---

## 3. PHASE 2 — Shared tools across all sections

**Goal:** every section calls the **same** tools with **explicit** configs, and the differences are
recorded rather than hidden.

**Deliverables**
1. `shared/spike_measurement.py` — **first tool, do this one first.** Most-used, easiest to verify.
2. `core/tool_registry.py` — every tool declares `requires` / `produces` / `config_schema`.
3. Per-section adapter: `pipelines/store_adapter.py` (template, copied per section).

**The rule that makes this safe**
> store **per `(tool, session_date, config_hash)`**, not per tool.
> Two sections running the same tool with different thresholds get **different rows**, so the
> difference is visible instead of silently merged.

**Why this matters:** measured today, the same tool runs with different constants —
07-09am uses `SpikeConfig(30, 1.3)`, 09-10am `SpikeConfig(30, 1.3)`, 10-11am uses its own
`BASELINE_MINUTES`/`TRAILING_RATIO`. A single "canonical spike" would impose one section's config
on all five.

**Known landmines**
- `shared/event_phase.py` **hardcodes 11:00** (`FLOW_LO/HI=640,660`, `EVENT_MIN=660`) → parameterize before reuse
- `shared/volume.py` has **no ratio/threshold** → `SPIKE_RATIO` stays caller-side
- `shared/consumption.py` **is** clock-free → safe
- tick size is a **row**, not a constant: `instrument_spec('NQ', 0.25, 20.00, 4)` (measured: 0/19,161 off the 0.25 grid)

**Acceptance**
```
python -m pytest shared/tests/ -q               # all pass
# a section's report reproduces its JSON numbers from the DB alone
python 09-10am_open/run_section.py --date 2026-09-15 --check   # exit 0
```

---

## 4. PHASE 3 — The 1-2:30pm section

**Goal:** the last missing section, built **on** the layer from Phase 1–2 as a consumer.

**Blueprint:** `proposals/SECTION_BLUEPRINT.md` (the port contract, 10-step checklist).
Full plan: `plans/FINAL_PLAN_1-230pm_SECTION.md`.

| item | value |
|---|---|
| directory | **`1-230pm_open`** (a colon is illegal on Windows) |
| window | **`[780, 870)`** half-open = 13:00–14:30 UTC |
| bars | **90 × 1-min × 17 dates** (0 gaps); 360 × 15-sec also available |
| chapters | **8**, chapters 7 and 8 mandatory even when empty |
| population | **17** sessions (07-31 / 08-05 / 08-11 are rollover — excluded, not missing) |

**Measured case for building it:** the window's mean range is **140.8 pts** vs 09:00–10:00's
97.3 pts — **145% of the morning**. It is the loudest 90 minutes of the day.

**Two traps the data contains**
1. **settlement ramp** 14:25–14:29 is **1.65× the body** (median), >1.5× on **11/17** dates → exclude from event rates
2. **round-hour artifacts**: 13:30 = **2.34×**, 14:00 = **1.90×** → same class 07-09am proved fake; use the **cross-day hour-slot** baseline, never trailing

**Still open (yours):** the section's QUESTION. Four candidates with falsifiers already run
(`plans/FINAL_PLAN_1-230pm_SECTION.md` §7): Q1 continuation **71%** ← strongest; Q2 decay **−0%** ←
measurably empty; Q3 artifact guard; Q4 settlement ramp.

**Acceptance**
```
python TradingTools/miniend/scripts/1-230pm_open/run_section.py --check   # exit 0
python -m pytest TradingTools/miniend/scripts/1-230pm_open/tests/ -q     # all pass
```

---

## 5. PHASE 4 — The analysis tool

**Goal:** the documented proposals, built. Hardest phase, so it is last and it consumes Phases 1–3.

**Status (2026-11-16): UNBLOCKED — ready to build.**

### What changed since this section was written

| Item | Then | Now (measured) |
|---|---|---|
| **File-write test** (§6.1 blocker) | ⚠️ UNKNOWN — "could not confirm downloads in the preview" | ✅ **PASSED** — all three mechanisms work: Blob download (`state_test.json` landed in Downloads), `showSaveFilePicker`, and `POST /api/state` (HTTP 200). Test page: `Restructure 2.0/chart_test/file_write_test.html`, sink: `chart_test/serve_state.py` |
| Library versions | lightweight-charts 5.2.1, v-line plugin 1.0.0 | **5.3.0** and plugin **1.0.1** on the registry — use the live versions |
| npm required? | assumed yes | ❌ **No.** The ESM bundle fetches standalone (189,919 B, HTTP 200 from unpkg). No `package.json` needed for a single-page chart |
| Server needed? | "only if downloads are blocked" | Optional. `starlette 1.6.0` + `uvicorn 0.52.4` already in the venv; CORS verified from a `file://` origin (`Origin: null` → 200) |
| cdn.plot.ly | assumed available | ❌ **HTTP 403** — the Plotly fallback must vendor or inline its bundle, not CDN-link it |

### Prototype scope — 1-230pm + 12-1pm only

Build against **two sections**, not six:

| Section | Window | Data source | Why |
|---|---|---|---|
| `1-230pm` | 13:00–14:30 UTC, 90 bars/date, 17 dates | `findings/*.json` (17) + `chart/1230_chart_payload.json` | Spike-rich (31 spike mentions in its report), already has a working chart |
| `12-1pm` | 12:00–13:00 UTC, 60 bars/date, 17 dates | `section_findings` in `global_processed.duckdb` (34 rows) | Proves the DB read path works too |

**The other four sections are deliberately out of scope.** They keep their own
JSON and get a variant later *if the prototype proves the interaction model*.

### Data pipeline — deferred until the prototype works

The 11 tables in `global_processed.duckdb` exist but are **empty** except
`section_findings` (34 rows from 12-1pm). That is fine for a prototype:

- the chart reads bars from `replaydata.duckdb` (read-only) — no migration needed
- spike evidence comes from per-section `findings/` JSON — no migration needed
- **do NOT migrate the other sections before the prototype is judged.** If the
  chart design changes after the first drag test, a migration done first is wasted.

Rule: **prototype first, migrate after the interaction is proven.**

**Stack (agreed, market-first)**
- `lightweight-charts` 5.2.1 (Apache-2.0) — **native panes**
- **`@tradingview/lwc-plugin-vertical-line` 1.0.0** — **draggable**, `snap:"exact"`, axis label
- `lwc-plugin-brushable-area-series` — range select
- fallback: **plotly 6.9.0, already in the venv**

**Build order**
1. **the file-write test** — can a page save a file inside the Hermes preview? *(1 hour; the only
   item that can change the design rather than fill a detail)*
2. spike: LWC + v-line plugin, 17 panes, one draggable line — `timeChanged()` → `setTime()` on all
3. `lines[]` model with `role` (delimiter / marker) → N plugin instances
4. interval = `b - a` on the clock axis; duration = row count — **trivial, verified**
5. spike baseline field so round-hour artifacts render differently
6. export `state.json`; template = same schema minus `measurements` plus `name`
7. optional `miniend serve` (starlette + uvicorn **already installed**) for live reload

**Then:** Variant 1 (`plans/PLAN5_VARIANT1_ALL_SECTIONS.md` — all sections in one window) and
Variant 2 (`plans/PLAN2` + `PLAN4` — one section × many days, lines, measurement).

**Variant 1 measured basis:** the 6 windows abut **gaplessly 07:00→14:30**, same clock, same 17
dates, complete bars (120/60/60/60/60/90). Stacked panes, shared x — **not** one continuous chart
(the afternoon would flatten the morning). Payload must **paginate per section** (450×17 ≈ 448 KB
> the 250 KB budget).

**Acceptance**
```
python chart/shell.py all_sections --date 2026-09-15   # 6 panes, shared x, <250 KB
# payload.json diff is the test — the canvas has no assertions, so the payload is the artifact
```

---

## 6. The one-line dependency chain

```
store.py + flatten + parity        (Phase 1)
        ↓
spike_measurement in the DB        (Phase 2)
        ↓
1-230pm_open as first consumer     (Phase 3)
        ↓
analysis tool reads the layer      (Phase 4)
```

**A phase may not start until the previous one's acceptance command passes.**

---

## 7. Do these three first, in this order

| # | action | cost | why |
|---|---|---|---|
| **1** | **the file-write test** — a 40-line page that drags a line and tries to save | **1 hour** | it is the only item that can change the *design*; if the preview blocks writes, the server moves to day one |
| **2** | **flatten fingerprint** on the 09-10am families (177 files) | ~30 min | proves the DB approach on the worst case before any table exists |
| **3** | **pick the 1-230pm question** (Q1–Q4, all falsifiers already run) | one decision | Q1 has the strongest signal (71%); **Q2 is measurably empty** |

Everything after those three is mechanical and gated.

---

## 8. What is deliberately NOT planned yet

Modular by design (user's rule) — each is added when its phase is reached:

- the full 11-table schema (only the tables Phase 2's tools need)
- the HTML tool's exact chart types (Phase 4)
- deleting any JSON (only after every section reads from the DB)
- the other sections' migrations (Phase 2, one section at a time)

---

## 9. Document map

| file | what it is |
|---|---|
| `Restructure 2.0.md` | the spec (source of truth) |
| `RESTRUCTURE_2_0_PLAN.md`, `VARIANT2_PLAN.md` | the original pre-session proposals |
| `proposals/PROPOSAL_A…E` | the 5 model proposals (deepseek, glm, big-pickle, iceman, ernie) |
| `proposals/SECTION_BLUEPRINT.md` | **the port contract for 1-230pm** |
| `plans/ROADMAP.md` | **this file — read first** |
| `plans/PHASE1b_FLATTEN_FIRST_PLAN.md` | Phase 1 — flatten round-trip (394→97) |
| `plans/PHASE1_IMPLEMENTATION_PLAN.md` | Phase 1 — the DB + adapter template |
| `plans/FINAL_PLAN_1-230pm_SECTION.md` | Phase 3 — build the section |
| `plans/SECTION_1230_PLANNING_INPUTS.md` | Phase 3 — disagreements + evidence |
| `plans/PLAN1_CHART_RENDERING.md` | Phase 4 — charts, payload, layers |
| `plans/PLAN2_ANALYSIS_TOOL_LINES.md` | Phase 4 — lines, roles, templates |
| `plans/PLAN3_REVISION_MARKET_FIRST.md` | Phase 4 — vendor evidence |
| `plans/PLAN3_TECHNOLOGY_AND_STATE.md` | Phase 4 — tech/state (partly superseded) |
| `plans/PLAN4_AGREED_AND_GAPS.md` | **the agreed decisions** + open gaps |
| `plans/PLAN5_VARIANT1_ALL_SECTIONS.md` | Phase 4 — all sections, one window |
| `plans/PLAN6_COVERAGE_AUDIT.md` | the coverage audit |
| `plans/EVALUATION_MATRIX.md` | the 5-proposal comparison |
| `plans/FINAL_PLAN_Phase0_Phase1.md` | early combined Phase 0+1 plan |