# Restructure 2.0 — Feasibility Assessment + 3 Plans

**Source:** `E:/1TradingApp/TradingTools/miniend/scripts/Restructure 2.0/Restructure 2.0.md` (89 lines)
**Status:** Needs revision — uncertainty about feasibility is blocking continuation

---

## Executive Summary

Restructure 2.0 is **feasible but currently unfocused**. It conflates four distinct concerns:

1. **Build section 1-2:30pm** (Phase 0) — straightforward, follows existing blueprint
2. **Global data layer / scaling** (Phases 1-2, HTML Step 0) — needs architecture decision before code
3. **HTML analysis tool Variant 1** (all sections stacked) — straightforward, single-page report
4. **HTML analysis tool Variant 2** (one section × multiple days, vertical lines) — complex, interactive, needs frontend decisions

The existing infrastructure (shared/ 17 modules, GLOBAL_FEATURES.md, RESULT_CONTRACT.md, SECTION_BLUEPRINT.md) already answers most of the data-layer questions. The plan should proceed in 3 separate tracks.

---

## Track 1: Build Section 1-2:30pm (Phase 0 of Restructure 2.0)

**Scope:** Create `TradingTools/miniend/scripts/1-2pm_open/` (or `1-3pm_open/` — the doc says 1-2:30pm) from scratch using `SECTION_BLUEPRINT.md` as the port contract, with `09-10am_open/` as the reference section.

**Feasibility:** **High.** The blueprint exists, `shared/` has 17 modules, the 09-10am port is measured and green.

**Key reuse candidates from shared/:**
- `shared/population.py::usable_sessions` — population rule (17/20, rollover exclusions)
- `shared/returns.py` — `containment`, `return_to_origin`, `minute_census`
- `shared/smc_events.py` — `build_legs`, `retrace`, `analyse`, `market_direction`
- `shared/consumption.py` — `detect_event7`, `measure_wipe`
- `shared/spike_builder.py` — `build_spike_events`
- `shared/spike_recurrence.py` — `episodes`
- `shared/volume.py` — `DEFAULT_WINDOWS_30M` (30-min windows from 06:00-13:30)

**Not reusable (window-specific, must stay in section):**
- All clock literals, anchors, thresholds
- Section-specific detectors

**Plan (10 steps, same as SECTION_BLUEPRINT.md port checklist):**
1. Create skeleton (`run_section.py`, `tools/`, `pipelines/`, `renderers/`, `render_parts/report_parts_v2/`, `chart/`, `findings/`, `event_data/`, `reports/`, `docs/`, `tests/`)
2. Replace prefix literals (`1-2pm` or `1-3pm`)
3. Move window/anchor constants into section's own `tools/` and `pipelines/`
4. Write chapter titles in parts, not renderer
5. Set report filenames and register in `run_section.py`
6. Set chart window (minutes-of-day)
7. Register stages and renderers in `run_section.py`
8. Update section docs (`INVENTORY.md`, `FEATURE_MATRIX.md`, `DATA_CONTRACT.md`, `LIST_OF_TOOLS.md`)
9. Prove green (`--check` exit 0, `pytest` passing)
10. Only then delete/supersede anything

**Gate:** `--check` exit 0 + `pytest tests/ -q` all pass + 8 chapter headings in report.

---

## Track 2: Global Data Layer (Phases 1-2 of Restructure 2.0)

**Scope:** Answer the scaling/data-storage questions before building more sections or the HTML tool.

**The 4 questions from Restructure 2.0, answered from existing infrastructure:**

| Question | Current state | Answer |
|----------|--------------|--------|
| Does testing scale automatically or restructure per new day? | `shared/population.py::usable_sessions` reads dates from DuckDB dynamically | **Scales automatically** — no per-day restructure needed. Tests use `usable_sessions`, not hardcoded dates. |
| Second layer of storing info for shared tools? | `GLOBAL_FEATURES.md` describes `market_features_30m` + `market_regime_baselines_30m` DuckDB tables | **Already exists.** One row per session × 30-min window (255 rows for 17 sessions). Sections query only their window. |
| Unify JSONs per shared tool? | `RESULT_CONTRACT.md` (`miniend.result/1.0`) defines common envelope; `contract_validator.py` enforces it | **Yes, but via contract, not file unification.** Each section keeps its own `findings/` + `event_data/normalized/`, but adapters map to `miniend.result/1.0` envelope. |
| One/few DBs for processed info, local scripts request data? | `shared/query.py` queries DuckDB; `GLOBAL_FEATURES.md` has materialized tables | **Already the design.** `market_features_30m` + `baselines` are the processed layer. Sections query via `shared/query.py`. |

**Feasibility:** **High — mostly already built.** No new architecture needed. What's missing:
- Adapters mapping legacy scanner JSON to `miniend.result/1.0` envelope (mentioned in RESULT_CONTRACT.md as "follow-up work")
- Validation tests for adapters

**Plan:**
1. Audit existing `findings/` and `event_data/` across all sections for schema drift
2. Write adapters for legacy outputs to `miniend.result/1.0`
3. Add validation tests using `contract_validator.py`
4. Document the query pattern (`shared/query.py` + `query_prior_session_rows()`) so sections know how to request their window's data

**Gate:** All legacy outputs have adapters + validation tests; `contract_validator.py` passes on all adapted outputs.

---

## Track 3: HTML Analysis Tool (HTML Steps 0-1 of Restructure 2.0)

**Scope:** Two variants for visualizing section data.

### Variant 1: All sections stacked (single page, multiple graphs)

**Feasibility:** **High.** This is essentially `reports/09-10am.html` but cross-section. The existing `chart/build_0910_chart.py` + `chart/render_report_html.py` pattern can be extended to iterate sections.

**Plan:**
1. Create `chart/build_multi_section_chart.py` — iterates sections, pulls their `reports/*.md` or `findings/` data
2. Create `chart/render_multi_section_html.py` — stacks all section graphs on one page, one under another
3. Output to `reports/multi_section_overview.html` (or `analysis/`)
4. Verify: page loads, all sections present, no 5+ tabs needed

**Data source:** Existing `reports/*.md` per section (already generated). No new data layer needed.

### Variant 2: One section × multiple days, vertical lines

**Feasibility:** **Medium.** Requires interactive frontend (vertical lines that cross graphs, day selection, line positioning, event measurement between lines). This is a UI tool, not a static report.

**Key complexities:**
- Vertical lines at specific minutes (9:50, 10:00, 10:10) crossing all selected graphs
- Measure average tick spike between lines
- Day selection UI (don't select all days in DB)
- Stacked graphs over multiple days
- "Deleted button" to prevent duplicate day selection

**Plan (phased):**
1. **MVP:** Static HTML page showing one section over N days, stacked graphs, day checkboxes
2. **V2:** Add vertical line overlays (canvas/SVG) at user-specified minutes
3. **V3:** Measurement between lines (average tick spike in delimited range)
4. **V4:** Navigation panel to select section + days, dynamic re-render

**Frontend decision needed:** Pure HTML/JS (no build step) vs Python web framework. Given the existing stack (DuckDB + Python), a lightweight local HTML/JS page reading pre-computed JSON is simplest.

**Gate:** MVP shows 1 section × 3+ days stacked; vertical lines render at correct minutes; measurement between lines returns a number.

---

## Recommended Order for Tomorrow

When workers are back (free tier reset), do **Track 1 first** (build 1-2:30pm section). It's self-contained, uses existing blueprint, and gives a concrete "section built from scratch" proof point.

Then **Track 2** (global data layer audit + adapters) — answers the scaling questions that block confident expansion.

Then **Track 3** (HTML tool) — Variant 1 first (easy win), Variant 2 phased (needs frontend decisions).

**Do not** start all three in parallel — Track 2's answers affect Track 3's data access pattern.

---

## What the Workers Can Do Tomorrow

**Dispatch 1 — Track 1 (Section 1-2:30pm build):**
- Use `SECTION_BLUEPRINT.md` port checklist (10 steps)
- Reference `09-10am_open/` as the measured section
- Create section skeleton, register stages/renderers, prove green
- `--model opencode/deepseek-v4.1-flash-free` (A tier, reasoning)

**Dispatch 2 — Track 2 (Data layer audit):**
- Audit `findings/` + `event_data/` schemas across sections
- Write adapters to `miniend.result/1.0` envelope
- Add validation tests
- `--model opencode/glm-5.3-flash-free` (A tier, research/docs) or `mimo` (SIT, mechanical)

**Dispatch 3 — Track 3 (HTML tool Variant 1):**
- Multi-section stacked HTML page from existing `reports/*.md`
- `--model opencode/nemotron-super-vl-free` if chart/vision needed, else `deepseek`

**Forbidden:** `shared/` module changes (Track 2 only adds adapters, doesn't modify shared), `opencode.json`, `WORKERS.md` (already synced).

---

## Files to Reference

- `E:/1TradingApp/TradingTools/miniend/scripts/docs/SECTION_BLUEPRINT.md` — port contract
- `E:/1TradingApp/TradingTools/miniend/scripts/docs/GLOBAL_FEATURES.md` — 30-min feature layer
- `E:/1TradingApp/TradingTools/miniend/scripts/docs/RESULT_CONTRACT.md` — result envelope
- `E:/1TradingApp/TradingTools/miniend/scripts/shared/` — 17 measurement modules
- `E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/` — reference section (measured, green)

The raccoon's drawn 3 separate maps. Pick which track to start tomorrow. 🦝✨
