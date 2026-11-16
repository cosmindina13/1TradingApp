# Restructure 2.0 — Final Chunks (D1, D2, E)

**Task ID:** `20261116-1400-restructure2-final`
**Date:** 2026-11-16
**Resume point:** Chunks A, B, and C are DONE. Only the report rendering, chart, docs, and final gates remain.

---

## What's Already Done (Do Not Redo)

| Chunk | Status | Evidence |
|---|---|---|
| A (12-1pm pilot) | ✅ DONE | `store_adapter.py`, `section_findings` 17+17 rows |
| B (skeleton + prefix) | ✅ DONE | All dirs, `run_section.py` with `780/870` |
| C (evidence stage) | ✅ DONE | `build_event_data.py` (33 KB), 17 day files in `findings/`, `manifest.json` 4 keys |

---

## Chunk D1: 8 Chapters — `deepseek`

**Goal:** Write the 8 chapter modules in `render_parts/report_parts_v2/` and render `reports/1-230pm.md`.

**Context for the worker:**
- The section's evidence is in `1-230pm_open/findings/<date>_event_data.json` (17 files).
- The manifest is at `1-230pm_open/event_data/manifest.json` with modules: `1300_open`, `1330_mid`, `1400_hour`, `1425_close`.
- The renderer is `1-230pm_open/renderers/compose_report.py` — it walks `ORDER` over the chapter modules.
- **The 8 chapters (mandatory order, chapters 7 and 8 mandatory even when empty):**
  1. `c1_scope.py` — Scope & Coverage (defines denominators: 17 sessions, 90 bars each)
  2. `c2_opening.py` — 13:00 Opening
  3. `c3_legs_phase.py` — Legs & Phase (uses `shared/event_phase.decompose` output)
  4. `c4_drop.py` — (placeholder; no 09:19-style drop in this window — state that explicitly)
  5. `c5_volume_spikes.py` — Volume & Spikes (cross-day hour-slot baseline, NOT trailing)
  6. `c6_cross_event.py` — Cross-event Combination
  7. `c7_parked.py` — Parked / Low-confidence (MANDATORY — even if empty, state "no parked work")
  8. `c8_rules.py` — Reading Rules & Limits (MANDATORY, LAST — state the settlement ramp exclusion, the round-hour artifact guard, and the cross-day hour-slot baseline rule)

**Carry-over from previous run:**
- `render_parts/report_parts_v2/common.py` is a 09-10am clone with old prefixes — **rewrite it** for 1-230pm's module set (`1300_open`, `1330_mid`, `1400_hour`, `1425_close`).
- `renderers/render_spike_measurements.py` is 09-10am-specific — **delete it** (it is untracked) or rewrite for the new spike names. The spike measurements are now part of `c5_volume_spikes.py`.

**Rules:**
- Every rate carries count + denominator in the same paragraph.
- UTC only. Never convert to ET.
- `ticks = points / 0.25`; dollars annotation only.
- The section's question is Q1: "Does the afternoon extend or retrace the 12:00 move?" (71% continuation measured). Chapter 6 or 8 should reference this.
- 14:25–14:29 settlement ramp is **excluded from event rates** — state this in chapter 8.
- 13:30 and 14:00 are round hours — use cross-day hour-slot baseline, never trailing.

**Gate:**
```bash
# 8 chapter headings in the rendered report
grep -c '^## ' TradingTools/miniend/scripts/1-230pm_open/reports/1-230pm.md   # 8

# The report must exist and have the 8 chapter titles
head -20 TradingTools/miniend/scripts/1-230pm_open/reports/1-230pm.md
```

---

## Chunk D2: Chart + Docs — `dex`

**Goal:** Write the chart config, inventory docs, and feature matrix.

**Tasks:**
1. **Chart** — `chart/build_1230_chart.py`:
   - One pair of constants: `X0_MIN, X1_MIN = 780, 870` (already set in `run_section.py`)
   - Payload budget: < 250 KB (hard fail at 400 KB)
   - Read from `findings/<date>_event_data.json`
   - Write to `reports/1-230pm_chart.html` (chart-only page)
   - Also write the entry-page renderer `chart/render_report_html.py` that combines chapters + chart into `reports/1-230pm.html`

2. **Docs** — `docs/INVENTORY.md`:
   - Every identifier, window, definition, threshold, owner
   - Window: `[780, 870)` = 13:00–14:30 UTC
   - Population: 17 usable sessions (07-31, 08-05, 08-11 excluded — rollover days)
   - Baseline: cross-day hour-slot, leave-one-out
   - Settlement: 14:25–14:29 excluded from event rates
   - Ticks: 0.25 pt

3. **Docs** — `docs/FEATURE_MATRIX.md`:
   - Feature → owner (shared/ vs local) → verdict
   - Spike measurement: `shared/spike_builder.build_spike_events`
   - Phase: `shared/event_phase.decompose` (with 1-230pm windows)
   - Consumption: `shared/consumption.detect_event7`
   - Volume: `shared/volume.py` (caller-side SPIKE_RATIO)

**Gate:**
```bash
# Chart payload < 250 KB
ls -la TradingTools/miniend/scripts/1-230pm_open/reports/1-230pm*.html   # each < 250 KB

# Docs exist and name the key tools
test -f TradingTools/miniend/scripts/1-230pm_open/docs/INVENTORY.md && echo "INVENTORY OK"
test -f TradingTools/miniend/scripts/1-230pm_open/docs/FEATURE_MATRIX.md && echo "FEATURE_MATRIX OK"
```

---

## Chunk E: Prove Green — `traderwork`

**Goal:** Run the final acceptance gates.

**Tasks:**
1. Run `run_section.py --check` → exit 0
2. Run `pytest tests/ -q` → all pass (write tests if none exist — at minimum `test_run_section_cli.py` with 8 tests for the CLI contract)
3. Report results

**Gate:**
```bash
python TradingTools/miniend/scripts/1-230pm_open/run_section.py --check    # exit 0
python -m pytest TradingTools/miniend/scripts/1-230pm_open/tests/ -q       # all pass
```

---

## Dispatch Order

| Order | Chunk | Worker | Why |
|---|---|---|---|
| 1 | **D1** | `deepseek` | Meatiest remaining task — 8 chapters + rewrite common.py |
| 2 | **D2** | `dex` | Mechanical — chart config + docs |
| 3 | **E** | `traderwork` | Verification — run gates |

---

## Hard Rules

- Do NOT touch `opencode.json`, `opencode files/`, or `.opencode/team/*.md` — config is off-limits.
- Do NOT touch `replaydata.duckdb` — it is ETL-owned.
- Do NOT delete any JSON file.
- Do NOT create a colon variant of the directory name (`1-2:30pm` is illegal on Windows).
- UTC only. Never convert to ET.
- `07-31 / 08-05 / 08-11` have only 300 bars → `usable=false`, excluded, not missing.
- Window is half-open `[13:00, 14:30)` = `X0_MIN=780, X1_MIN=870` = 90 one-minute bars.
- `14:25–14:29` settlement ramp is excluded from event rates.
- Baseline is cross-day hour-slot, leave-one-out — not trailing-30min.
- Reports are output-only; evidence lives in `findings/`; charts in `chart/`.
- `run_section.py` is the ONLY root entrypoint.