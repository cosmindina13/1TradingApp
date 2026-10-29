# 09–10am Open — Tomorrow’s Review / Action List

**Date:** 2026-10-26
**Status:** Coding phase closed (9/9 cross-section green); tomorrow is review + testing.

## Pending item to add tomorrow — Phase C4: Feature Transfer

- [ ] **Phase C4 — Feature transfer (decided, not yet implemented)**
  - [ ] Transfer `shared/volume.py` into 09–10am (import, not copy).
  - [ ] Transfer `shared/event_phase.py` into 09–10am (import, not copy).
  - [ ] Transfer `shared/consumption.py` into 09–10am (import, not copy).
  - **Order decided:** `volume` → `event_phase` → `consumption`.

## Full tool / feature chain — ordered from first runnable .py to last report-printing .py

1. **Entry / one command**
   - `run_section.py`
   - Canonical: `STAGES` + `RENDERERS` maps.
   - Flags: no-arg / `--all`, `--date <d>` (read-only), `--only {build,context,recurrence}`, `--reports-only`, `--check`, `--skip-check`.

2. **Stage A — build**
   - `pipelines/build_event_data.py`
   - Measures via `tools/` detectors + `utility_price_normalizer.py`.
   - Writes evidence to `event_data/` (normalized + manifest + context).

3. **Stage B — context diagnostics**
   - `pipelines/analyze_context_diagnostics.py`
   - Writes `event_data/context_diagnostics.json`.

4. **Stage C — spike recurrence**
   - `pipelines/build_spike_recurrence.py`
   - Uses shared `population` + `spike_recurrence`.
   - Writes findings.

5. **Renderer A — primary report**
   - `renderers/compose_all_days_report.py`
   - Reads `event_data/` + context.
   - Writes primary report: `reports/report_09am_30days_part1.md`.

6. **Renderer B — secondary report**
   - `renderers/compose_secondary_report.py`
   - Writes secondary report: `reports/report_09am_30days_part2.md`.

## 09–10am tools / features inventory

- `tools/event_0900_0910_patterns.py`
- `tools/event_0915_1000_patterns.py`
- `tools/event_0919_drop_scanner.py`
- `tools/event_box_pattern_scanner.py`
- `tools/event_directional_run_counter.py`
- `tools/event_leg_segmenter.py`
- `tools/event_london_opening.py`
- `utility_price_normalizer.py` (section root)
- `tools/nt/` (empty — candidate for future NT helpers)

## Ordered review list for tomorrow

1. `run_section.py`
2. `pipelines/build_event_data.py` + 7 detectors + normalizer
3. `pipelines/analyze_context_diagnostics.py`
4. `pipelines/build_spike_recurrence.py`
5. `renderers/compose_all_days_report.py` → primary report
6. `renderers/compose_secondary_report.py` → secondary report
7. Cross-cutting: `run_section.py --check` + `tests/` (27 green)

## Tomorrow’s testing mantra

For each tool / feature, check / test:

1. **What they measure**
2. **What they produce**
3. **What secondary .py is using them**
4. **What reports they produce at the end**

## Optional cleanups / context

- Empty dirs in 09–10am: `chart/`, `render_parts/report_parts/`, `tools/nt/`.
- INVENTORY naming decision for 09–10am: `INVENTORY.md` is canonical; `EVENT_INVENTORY.md` naming kept only for not-yet-migrated sections (11–12pm, 12–1pm).
- Cross-section status: `orchestrator/run_reports.py --all` → **9/9 OK** after 07–09am renderer sys.path fix.

**Next:** tomorrow — Phase C4 feature transfer + full tool/feature review/testing.
