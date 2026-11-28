<!-- doc-ref-status: historical -->
> **Historical document.** File references here describe a layout that no longer exists and are
> kept as written. Do not update them to match the current tree; see
> `agents/bonsai/evidence/doc-ref-provenance.json` for when each cited file was removed.

# 09–10am Open — V2 DESIGN (report + script consolidation)

**NOTE: design record — module names below are PROPOSALS from design time.** Several were never created under those names (the shipped tree is described in `INVENTORY.md`).

**Date:** 2026-10-29
**Inputs:** `reports/report_09am_30days_part1.md`, `reports/report_09am_30days_part2.md`, `Stuff that i see.md`, `docs/REVIEW_RESPONSE.md` (ownership table), `docs/{INVENTORY,FEATURE_MATRIX}.md`, `../07-09am_open/` (reference architecture), `../shared/`, `../30min_map_prototype/`
**Type:** REFERENCE — a design list, not a decision record. No code changed here.

**STATUS 2026-11-07: built, then extended.** The report shipped as the 8 chapters below and now has **11** (the outcomes layer merged in as chapters 9–10, reading rules as 11). The 30-minute regime ratio (D6/§2b), the 1-minute episode block and the 15-second overlay are **RETIRED**; chapter 5 is a pointer to `reports/09-10am_spike_measurements.md`. All counts below are the design-time figures.

---

## 0. The one-sentence problem

Both reports re-derive the **same four measurements** (coverage, volume, legs/phase, opening shape) in different places with different denominators, so a reader has to reconcile 16 sections that are really **8 chapters** — and 3 of those measurements already have a global owner that the section ignores.

---

## 1. Duplication map — where the repeats are

| # | Repeated idea | Appears as | Count | Resolution |
|---|---|---|---|---|
| D1 | **Coverage / denominator** | `part1 §Coverage`, `part1 §Data-quality notes`, `part2 §Coverage`, `part1 §15-second comparison availability` | **4** | ONE `Scope & Coverage` chapter |
| D2 | **Legs & phase** | `part1 §09:15–10:00 structure` (W1–W9, A/B/C/D), `part2 §Sustained legs` (15-tick), `part2 §Phase classifier` (20-tick, EARLY/LATE) | **3** | ONE `Legs & Phase` chapter, ONE segmenter, caller-owned thresholds |
| D3 | **09:00 opening** | `part1 §09:00–09:10 opening` (FH/SH), `part1 §15-second normalized surge`, `part2 §London-open engine` | **3** | ONE `09:00 Opening` chapter (3 resolutions of one event) |
| D4 | **Volume / spikes** | `part1 §Global volume-spike context`, `part1 §Exact 1-minute spike episodes`, `part2 §Recurring volume windows` | **3** | ONE `Volume & Spikes` chapter, 3 sub-blocks |
| D5 | **Interpretation limits** | `part2 §Interpretation limits` + inline "Interpretation:" notes in part1 (×4) | **5** | ONE `Reading Rules & Limits` appendix |
| D6 | **Volume ratio arithmetic** | `analyze_context_diagnostics.py:100-102` re-divides `market_features_30m.volume_average` ÷ `market_regime_baselines_30m.mean_volume` | **1** | **REDUNDANT — delete the join, read the global layer** |

**Not duplicated — keep as-is:** `§09:19 Drop`, `§Cross-event combinations` (genuinely joint views of two events).

---

## 2. New list of features → the v2 `.py` set

### 2a. Detectors & measurement (section-owned)

| v2 file | Replaces | Window / basis | Change |
|---|---|---|---|
| `tools/opening_0900.py` | `event_0900_0910_patterns.py` + `utility_price_normalizer.py` surge path | 09:00–09:10, 1min + 15s | Merge FH/SH shape, resistance/flow, **and** normalized surge timing into one owner (surge path retired 2026-11-17 - `normalize_surge` now in `shared/measurements.py`) |
| `tools/london_open.py` | `event_london_opening.py` | 08:45–09:15 (sell→09:35), 15s | Keep; consume shared coverage |
| `tools/legs.py` | `event_directional_run_counter.py` **+** `event_leg_segmenter.py` | 09:00–10:00, 1min | **ONE segmenter**, thresholds caller-supplied; emits legs + phase sequence via `shared/event_phase` |
| `tools/structure_0915.py` | `event_0915_1000_patterns.py` | 09:15–10:00, 1min | Keep the W1–W9/A-B-C-D grammar but read legs from `legs.py` (no second segmentation) |
| `tools/drop_0919.py` | `event_0919_drop_scanner.py` | 09:19 ±context, 1min | Keep; use `shared/measurements` for net/range (kill inline math at `:185`) |
| `tools/consumption_0910.py` | *(new, kept)* | via `shared/consumption` | Keep |
| `tools/phase_decompose.py` | *(new, kept)* | via `shared/event_phase` | Keep |
| `tools/box_flag.py` | `event_box_pattern_scanner.py` | 09:15–10:00 | **PARKED** — known band-tracking defect; do not repair during migration |

**Tool count: 8** (was 8: 7 detectors + normalizer). Net: −1 normalizer (folded), −1 segmenter (merged), +0 new.

### 2b. Pipelines (build)

| v2 file | Replaces | Change |
|---|---|---|
| `pipelines/build_event_data.py` | same | Import `shared/measurements` (kill inline net/range at `event_0919:185`, `event_leg_segmenter:208`) and `shared/coverage` (kill hand-rolled at `:78`) |
| `pipelines/volume_context.py` | `analyze_context_diagnostics.py` **+** `build_spike_recurrence.py` | **RETIRED BLOCKS 2026-11-07** — the 30-min regime ratio, the 1-min episodes and the cross-day recurrence are gone; the stage now writes prior-day associations only (`context_diagnostics.json`). |

**Pipeline count: 2** (was 3). `SPIKE_RATIO=1.3` stays caller-side here.

### 2c. Renderers

| v2 file | Replaces | Change |
|---|---|---|
| `renderers/compose_report.py` | `compose_all_days_report.py` **+** `compose_secondary_report.py` **+** `compose_event_report.py` | **ONE renderer** as a thin orchestrator; sections live in `render_parts/report_parts_v2/`; order in `ORDER` — the 07–09am rule |

**Renderer count: 1** (was 3, +1 package dir).

### 2d. Entrypoint / chart / tests

| v2 file | Change |
|---|---|
| `run_section.py` | `STAGES` = `build` → `volume_context`; `RENDERERS` = `report`. `--date` stays read-only |
| `chart/build_chart.py` | Keep standalone (07–09am registers no chart stage either — verified) |
| `tests/` | Keep; add `test_legs.py` (merge-proof), `test_volume_context.py` (byte-identity vs global) |

---

## 3. Combining the old list + global assets + new reports

This is the "one tool, one owner" table. **GLOBAL** = already exists in `shared/` or a global layer; **ADAPTER** = section file that imports it; **LOOP** = genuinely local, no global.

| Measurement | Old local owner | Global asset (import target) | v2 action |
|---|---|---|---|
| usable-session population | 7 tools inline | `shared/population.py::usable_sessions` | ✅ done — keep importing |
| spike recurrence | `build_spike_recurrence.py` | `shared/spike_recurrence.py` | ✅ done — keep |
| consumption / give-back | — | `shared/consumption.py::detect_event7` | ✅ done (P2.3) |
| phase decomposition | — | `shared/event_phase.py::{PhaseWindows,decompose}` | ✅ done (P2.2) |
| 30-min volume windows | `analyze_context_diagnostics.py:100-102` | `market_features_30m` / `market_regime_baselines_30m` (via `shared/volume.py::DEFAULT_WINDOWS_30M`) | 🔧 P2.1 done; **D6 delete the local join** |
| net / range / path / efficiency | inline ×2 | `shared/measurements.py::segment_metrics` | ⬜ **P1-flagged DUPLICATE — import it** |
| coverage | hand-rolled `build_event_data.py:78` | `shared/coverage.py::coverage` | ⬜ **P1-flagged DUPLICATE — import it** |
| normalized surge | `utility_price_normalizer.py` | *(caller-window tool → promote to `shared/`)* | ✅ DONE — promoted to `shared/price_normalizer.py` with the original 2 consumers (opening + London); then relocated 2026-11-17 into `shared/measurements.py::normalize_surge`, old file retired to `shared/.retired/20261117_price_normalizer/` |
| 1-min spike episode | local trailing 30-min | **none** | 🔒 LOOP — keep (global layer never materialises it) |
| 15-sec overlay | local | **none** | 🔒 LOOP — keep |
| opening shape / FH-SH grammar | local | **none** (07–09am is a *different* grammar) | 🔒 LOOP — keep |
| chop / A-B-C-D grammar | local | `shared/smc_events.py` family (different grammar) | 🔒 LOOP — keep |
| BOX/FLAG | local, defective | none | 🔒 PARKED |
| 09:19 drop, cross-event | local | none | 🔒 LOOP — keep |

**Score: 5 integrated · 3 pending import · 2 promote · 4 confirmed local · 1 parked.**

---

## 4. V2 report structure — old → new mapping

**ONE report** (`reports/09-10am.md` + `.html`), **8 chapters as designed / 11 as built** (+ consumption, resolution, roster), replacing the current 16-section two-report split.

| # | v2 chapter | Absorbs (old) |
|---|---|---|
| 1 | **Scope & Coverage** | `p1 §Coverage` + `p1 §Data-quality` + `p2 §Coverage` + `p1 §15-sec availability` |
| 2 | **09:00 Opening** | `p1 §09:00–09:10` (shape + resistance/flow) + `p1 §15-sec normalized surge` + `p2 §London-open engine` |
| 3 | **Legs & Phase** | `p1 §09:15–10:00 structure` + `p2 §Sustained legs` + `p2 §Phase classifier` |
| 4 | **09:19 Drop** | `p1 §09:19 drop` *(kept 1:1)* |
| 5 | **Volume & Spikes** | `p1 §Global volume-spike` + `p1 §1-min spike episodes` + `p2 §Recurring windows` |
| 6 | **Cross-event Combination** | `p1 §Cross-event combinations` *(kept 1:1)* |
| 7 | **Parked / Low-confidence** | `p1 §BOX/FLAG` + `p1 §Prior-session association` |
| 8 | **Reading Rules & Limits** | `p2 §Interpretation limits` + 4 inline part1 notes |

---

## 5. The short count list (what you asked for)

| Metric | Now | V2 |
|---|---:|---:|
| **Report chapters** | **16** (10 in part1 + 6 in part2) | **8 designed / 11 as built** |
| **.py tools (detectors/measurement)** | 8 | **8** (net flat: −2 merged, −1 folded, +0 new) |
| **.py pipelines** | 3 | **2** |
| **.py renderers** | 3 | **1** (+1 parts package) |
| **Old sections folded into a new chapter** | — | **14 of 16** |
| **Old sections kept 1:1 (standalone)** | — | **2** (09:19 Drop, Cross-event) |
| **Old sections now REDUNDANT (delete)** | — | **1 measurement** (30-min local ratio join, D6) + **2 folded coverage/quality statements** |
| **Old sections demoted LOW-PRIORITY / parked** | — | **2** (BOX/FLAG — defect; Prior-session association — Spearman 0.098 ≈ noise) |
| **Measurements integrated to global** | 0 (before this task) | **5** (population, recurrence, consumption, phase, 30m-volume) |
| **Duplicates still to import** | — | **2** (`shared/measurements`, `shared/coverage`) |
| **Local loops kept (no global twin)** | — | **4** |

**Reading of the numbers:** 16 → 8 chapters (50% fewer), with **zero measurement loss** — every removed section is either folded (content preserved elsewhere), deleted (genuinely redundant with a global owner), or parked (kept but demoted). Nothing measurable is thrown away.

---

## 6. Migration order (so nothing breaks)

1. **D6 delete** — remove the 30-min local join, read the global tables. Prove `part1` byte-identical.
2. **Import `shared/measurements` + `shared/coverage`** — kill the two inline duplicates. Prove byte-identical.
3. **Merge pipelines** `analyze_context_diagnostics` + `build_spike_recurrence` → `volume_context.py`.
4. **Merge legs** → `legs.py`; repoint `structure_0915`.
5. **Merge renderers** → `compose_report.py` + `render_parts/report_parts_v2/`; collapse to 8 chapters.
6. Promote `utility_price_normalizer` → `shared/` (2 consumers). — DONE; itself retired 2026-11-17 into `shared/measurements.py`.
7. Park BOX/FLAG; demote prior-session association to chapter 7.

Each step: `run_section.py --check` (exit 0) + `pytest tests/ -q` + `git diff` of the affected report **before** the next step. Byte-identity is the acceptance for steps 1–2.

---

## 7. DECISIONS (locked 2026-11-05)

| Question | Decision |
|---|---|
| One report or two? | **ONE report.** 8 chapters as designed, **11 as built**. Split later only if it grows too large — and v2 makes that cheap (see §9). |
| Buffer zone? | **ADD IT.** Spec-only module (±15 min context, 08:45–10:15), a NEW separate evidence file. Never a widened detector. |
| BOX/FLAG? | **PARK.** Keep the scripts as-is, keep a mention in the global tools index, and start a variant census (`docs/BOX_FLAG_VARIANTS.md`) so all 3–4 variants get designed ONCE, later. Do not repair now. |
| `utility_price_normalizer` → `shared/`? | **PROMOTE** — but see §8 for the honest caveat (1 consumer today, not 2). *(Done: promoted as `shared/price_normalizer.py`; retired 2026-11-17, `normalize_surge` now in `shared/measurements.py`.)* |

---

## 8. Replace vs adapt — the rule

**The shared modules are HOW, not WHAT.** They are calculation primitives that take parameters. A section keeps its own `.py` as the *event owner* (its window, its thresholds, its labels) and calls the shared math.

| Situation | Action | Example |
|---|---|---|
| Local file only re-implements **HOW** (same math, no unique perspective) | **REPLACE + DELETE** | 30-min volume ratio join (`analyze_context_diagnostics.py:100-102`); inline net/range (`event_0919:185`, `event_leg_segmenter:208`); hand-rolled `coverage()` (`build_event_data.py:78`) |
| Local file defines **WHAT/WHEN** but needs the shared HOW | **ADAPT — keep the file, import the primitive** | `consumption_0910.py` supplies 09–10am windows to `shared/consumption.detect_event7`; `phase_decompose.py` supplies the 09:00 anchor to `PhaseWindows` |
| Local file holds an **event grammar** nothing else has | **KEEP LOCAL, unchanged** | `OPEN_*`, `A/B/C/D`, `DROP_0919`, `BOX_FLAG`, `LONDON_OPEN_PEAK` |

**Test to apply to each file:** *"If I deleted this file and called the shared module, would any number, window, threshold, or label change?"*
- **No** → it is duplication. Delete it.
- **Yes** → the difference IS the section's perspective. Keep the file, import the HOW.

---

## 9. Deletion policy (git is a safety net, not a permission slip)

Delete only when **all three** hold:
1. The replacement import is wired and running.
2. Output is proven identical (byte-diff of the evidence JSON, or byte-identical report).
3. `run_section.py --check` exits 0 and `pytest` is green.

Then delete **in the same commit as the replacement**, so `git revert` restores both halves together. Never delete "because git has it" — the 07–09am precedent (`reports/sections/`, `render_pending_sections.py`) was deleted only after a measured **0 unique lines** check.

**Keep (do not delete)**: anything parked (BOX/FLAG) and anything whose unique perspective is unreplaced.

---

## 10. Splitting a large report later — already cheap

The section-splitting generator (`render_pending_sections.py` → `reports/sections/`) was **removed 2026-10-10**, but that costs us nothing: the v2 renderer is **part-based** (`render_parts/report_parts_v2/` + an `ORDER` list). Splitting into N files later = rendering subsets of `ORDER`, a few lines, no restructuring. **One report now is not a one-way door.**
