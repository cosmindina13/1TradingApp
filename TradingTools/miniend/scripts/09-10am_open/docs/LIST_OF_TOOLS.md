# List of Tools — 09–10am Open

**Status:** Living doc — regenerated from disk on 2026-11-07 (final organisation pass).
**Authority for this file:** `ls tools/ pipelines/ renderers/ chart/ tests/` + `run_section.py`.

> **Reports live here:** `reports/` at the section root.
>
> | file | role |
> |---|---|
> | `reports/09-10am.md` | the 11-chapter report source (markdown), rendered by `renderers/compose_report.py`, mirrored to `event_data/reports/09-10am.md` |
> | `reports/09-10am.html` | **the readable ENTRY page** — 11 chapters + chart, rendered by `chart/render_report_html.py` |
> | `reports/09-10am_chart.html` | the chart-only plotly page (`chart/build_0910_chart.py`, standalone) |
> | `reports/09-10am_spike_measurements.md` | the separate spike-measurements report, rendered by `renderers/render_spike_measurements.py` from `findings/spike_measurements_0910.json` |
>
> `event_data/reports/` mirrors **only** `09-10am.md`. The main report and the
> entry page are regenerated every `run_section.py` run; the spike-measurements
> report is rebuilt by its standalone pair (`pipelines/spike_measurements.py` →
> `renderers/render_spike_measurements.py`) and is NOT part of `run_section.py`;
> `09-10am_chart.html` is rebuilt by its standalone builder. Never hand-edit
> any of them.

## Available tools in this section

Detector and structure-analyzer modules live in `tools/`. There is **no live `.py`
at the section root**: the one root entrypoint is `run_section.py`, and the surge
normalizer now lives in `shared/measurements.py` as `normalize_surge` (imported, never copied); its old home, `shared/price_normalizer.py`, was retired 2026-11-17 into `shared/.retired/20261117_price_normalizer/`.

### Event detectors (they answer "did this happen?")

| Script | Window (UTC) | Bars | What it does |
|---|---|---|---|
| `tools/event_0900_0910_patterns.py` | 09:00–09:10 | 1min | First-half / second-half direction split. Event ids: `OPEN_FH`, `OPEN_SH`, `OPEN_CONTINUATION`, `OPEN_V_SHAPE`, `OPEN_REV_V_SHAPE`, `OPEN_RESISTANCE`, `OPEN_FLOW` |
| `tools/event_0915_1000_patterns.py` | 09:15–10:00 | 1min | Continuation vs chop-recovery-drop structure. Event ids: `W1`–`W9`, `A_TREND_CONTINUATION`, `B_CHOP_RECOVERY_DROP`, `C_STRONG_TREND`, `D_REVERSAL` |
| `tools/event_0919_drop_scanner.py` | 09:19 | 1min | Drop-bar category, range, aftermath. Event ids: `DROP_0919`, `NARROW_ABSORPTION`, `WIDE_INITIATIVE`, `AFTERMATH_0919`, `EARLY_AFTERMATH_HYPOTHESIS` |
| `tools/event_box_pattern_scanner.py` | 09:15–10:00 | 1min | Drop → shelf → recover (flag/box pattern). Event id: `BOX_FLAG`. Box detection is an adapter over `shared/structure.py::detect_boxes` (`BoxConfig(-20, 15.0, 3, 20, 5, 15)`) |
| `tools/event_london_opening.py` | 08:45–09:15 (sell to 09:35) | **15sec** | London-open surge → progressive fade. Event id: `LONDON_OPEN_PEAK` |

### Additive evidence adapters (they publish no event and no rate)

| Script | Window (UTC) | Bars | What it does |
|---|---|---|---|
| `tools/consumption_0910.py` | 09:00–09:45 move, consumed by 10:30 | 1min | Supplies 09-10am windows to `shared/consumption.py::detect_event7` **unchanged**; returns HELD / PARTIAL / FULL. Findings-only unless the outcomes stage reads it |
| `tools/phase_decompose.py` | 09:00 open (11:00 grammar shifted 2h) | 1min | Reads the 09:00 open with `shared/event_phase.py::{PhaseWindows,decompose}` (FLOW → PRIMING → SPIKE → POST → RESIDUAL). Prints; owns no threshold |

### Structure analyzers (segment a window that already happened)

| Script | Window (UTC) | Bars | What it does |
|---|---|---|---|
| `tools/legs.py` | 08:45–10:00 | 1min | **The one leg owner, TWO caller-owned threshold sets** (see below). Phase labels: `EARLY_LEG`, `LATE_LEG`, `OTHER` |

`legs.py` is one module with two measurements that must never be collapsed:

| set | function | thresholds (caller-supplied) | question | normalized module |
|---|---|---|---|---|
| Sustained leg (15-tick) | `measure_session()`, `detect_events()` | ≥15 ticks from the 09:00 close, settle 10 ticks, ≥3 bars | how was the session built? | `event_length` |
| Phase leg (20-tick) | `classify_session()`, `detect_legs()` | >20 ticks signed net, >3 same-direction bars, ends on 3 opposite bars | what structure does a reader see? | `phase` |

The 15-tick set is **baseline-relative**; the 20-tick set is **leg-relative**. The
values arrive as parameters from `pipelines/build_event_data.py`, not as
module-level switches — changing either changes every published `/17` rate.
`detect_legs` is an adapter over `shared/structure.py::detect_legs`
(`LegConfig(20, 3, 3, 15.0)`); net/range/path come from
`shared/measurements.py::segment_metrics`.

### Reporting / build

| Script | What it does |
|---|---|
| `run_section.py` | **The one command.** `STAGES` = `build`, `volume_context`, `outcomes`; `OPTIONAL_STAGES` = `buffer`; `RENDERERS` = `report`, `report_html`; `PER_SESSION_RENDERERS` = `render_event`. Flags `--all / --only / --date(read-only) / --reports-only / --check / --skip-check` |
| `pipelines/build_event_data.py` | Writes normalized per-session evidence to `event_data/normalized/<module>/<day>.json`, `normalized_15s/`, and `manifest.json` |
| `pipelines/volume_context.py` | Retained context only: prior-day direction/pattern associations + Spearman (`event_data/context_diagnostics.json`, exactly 5 keys: schema, prior_day_associations, association_table, association_spearman, limitations) |
| `pipelines/outcomes.py` | Outcomes stage: consumption grade, post-09:35 resolution, give-back timing (`findings/outcomes_0910.json`, `normalized/outcomes/`) |
| `pipelines/spike_measurements.py` | Standalone scan → `findings/spike_measurements_0910.json` |
| `pipelines/build_context_buffer.py` | **OPTIONAL** read-only 08:45–10:15 context buffer (`context_buffer.json`). Never feeds a detector or a rate |
| `renderers/compose_report.py` | Assembles the 11 chapters of `reports/09-10am.md` from `render_parts/report_parts_v2/` (ORDER c1..c11); also the `--date` print-only mode |
| `renderers/render_spike_measurements.py` | Renders the `findings/spike_measurements_0910.json` snapshot to `reports/09-10am_spike_measurements.md` |

### `chart/` — 5 files (4 code + README)

| File | What it does |
|---|---|
| `chart/build_0910_chart.py` | The chart WRITER. Copies the previous chart page to the backup constant `_prev/09-10am_chart.html` (the file actually on disk is `chart/_prev/09-10am.html` — a name mismatch), then writes `reports/09-10am_chart.html` |
| `chart/build_section_chart.py` | Pure chart builder: `build(df, focus, spike_x=1.3) -> (focus, fig, checks)`. No IO, no DB |
| `chart/report_parser.py` | The only parser of `reports/09-10am.md` — spike labels come from it; the recurring-window table was retired 2026-11-07, so it yields 0 window rows and the page says so instead of drawing vacuous shading |
| `chart/render_report_html.py` | **The entry-page renderer.** Registered as `RENDERERS["report_html"]` (LAST), reads `reports/09-10am.md` (11 chapters) and writes `reports/09-10am.html` — 11 `<h2>` |

### `tests/` — 5 files, 30 `def test_`

| File | Tests | Guards |
|---|---|---|
| `tests/test_all_available_days.py` | 6 | the canonical 17-session population, per-detector day coverage |
| `tests/test_analyzer_regressions.py` | 10 | the fixed analyzer defects (column indices, post-09:00 peak, `NO_PEAK`, adapter field names) |
| `tests/test_build_event_data.py` | 3 | the normalized envelope + manifest keys |
| `tests/test_outcomes.py` | 3 | the outcomes stage's three blocks and its evidence file |
| `tests/test_run_section_cli.py` | 8 | the flag / exit-code contract and the exact `STAGES` / `RENDERERS` / `ALL_REPORTS` sets |

Reports are written to **`reports/`** at the section root; `event_data/reports/`
mirrors only `09-10am.md`. Both are regenerated every run — never hand-edit them.

## Cross-references

- Inventory / thresholds / fixed defects: `docs/INVENTORY.md`
- Feature classification & reuse decisions: `docs/FEATURE_MATRIX.md`
- Data contract / normalized layout: `docs/DATA_CONTRACT.md`
- Gap audit (what was still open at consolidation): `docs/FINAL_GAP_AUDIT.md`
- Design record (8-chapter origin, now 11): `docs/V2_DESIGN.md`

## What is NOT a tool here

- `tools/nt/` exists but is **EMPTY** — no NinjaTrader-read helpers (none needed for event-level analysis).
- `.retired/` holds five timestamped pre-fix scanner copies whose live successors are in `tools/` (the four merged leg/length/phase sources were removed 2026-11-07). Nothing there is imported by live code; nothing there is on the default chain.
- `render_parts/report_parts/` (v1) is **EMPTY** — the prose lives in `render_parts/report_parts_v2/`.
- `reports/*.html` are outputs, not sources. The only HTML the section writes is
  `09-10am.html` (entry page, from `chart/render_report_html.py`) and
  `09-10am_chart.html` (chart page, from `chart/build_0910_chart.py`).
