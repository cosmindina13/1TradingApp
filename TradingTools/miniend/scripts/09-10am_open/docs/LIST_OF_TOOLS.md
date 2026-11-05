# List of Tools — 09–10am Open

**Status:** Living doc — keep current with the section.

> **Reports live here:** `reports/` at the section root, holding the generated
> projections written by `run_section.py` (both are also mirrored into
> `event_data/reports/`). Add this folder note if a report lives outside.

## Available tools in this section

Detector and structure-analyzer modules live in `tools/`. `utility_price_normalizer.py`
is the one script that stays at the section root (caller-supplied window, reused by
the pipelines).

### Event detectors (they answer "did this happen?")

| Script | Window (UTC) | Bars | What it does |
|---|---|---|---|
| `tools/event_0900_0910_patterns.py` | 09:00–09:10 | 1min | First-half / second-half direction split. Event ids: `OPEN_FH`, `OPEN_SH`, `OPEN_CONTINUATION`, `OPEN_V_SHAPE`, `OPEN_REV_V_SHAPE`, `OPEN_RESISTANCE`, `OPEN_FLOW` |
| `tools/event_0915_1000_patterns.py` | 09:15–10:00 | 1min | Continuation vs chop-recovery-drop structure. Event ids: `W1`–`W9`, `A_TREND_CONTINUATION`, `B_CHOP_RECOVERY_DROP`, `C_STRONG_TREND`, `D_REVERSAL` |
| `tools/event_0919_drop_scanner.py` | 09:19 | 1min | Drop-bar category, range, aftermath. Event ids: `DROP_0919`, `NARROW_ABSORPTION`, `WIDE_INITIATIVE`, `AFTERMATH_0919`, `EARLY_AFTERMATH_HYPOTHESIS` |
| `tools/event_box_pattern_scanner.py` | 09:15–10:00 | 1min | Drop → shelf → recover (flag/box pattern). Event id: `BOX_FLAG` |
| `tools/event_london_opening.py` | 08:45–09:15 (sell to 09:35) | **15sec** | London-open surge → progressive fade. Event id: `LONDON_OPEN_PEAK` |

### Structure analyzers (segment a window that already happened)

| Script | Window (UTC) | Bars | What it does |
|---|---|---|---|
| `tools/event_leg_segmenter.py` | 08:45–10:00 | 1min | Splits the window into directional legs, buckets each by start time. Phase ids: `EARLY_LEG`, `LATE_LEG`, `OVERLAP_ZONE`, `OTHER` |
| `tools/event_directional_run_counter.py` | 09:00–10:00 | 1min | Counts sustained runs of 3+ bars ≥15 ticks from the 09:00 close. `SUSTAINED_LEG` |

### Utilities (not event detectors)

| Script | What it does |
|---|---|
| `utility_price_normalizer.py` | Rescales any UTC window's move to baseline 0% / peak 100% (caller-supplied window; reusable, not an event) |

### Reporting / build

| Script | What it does |
|---|---|
| `renderers/compose_all_days_report.py` | Composes the all-available-days primary report |
| `renderers/compose_event_report.py` | Composes the per-event report |
| `renderers/compose_secondary_report.py` | Composes the secondary analyzer report |
| `run_section.py` | **The one command** — `STAGES`/`RENDERERS` maps, build → compose → check; `--all/--only/--date(read-only)/--reports-only/--check/--skip-check` |
| `pipelines/build_event_data.py` | Writes normalized per-session event data to `event_data/normalized/<module>/<day>.json` |
| `pipelines/analyze_context_diagnostics.py` | Global volume-spike / context diagnostics; feeds the primary report |
| `pipelines/build_spike_recurrence.py` | Cross-day spike recurrence evidence |

Reports are written to **`reports/`** at the section root, mirrored into
`event_data/reports/`. Both are regenerated every run — never hand-edit them.

## Cross-references

- Inventory / thresholds / fixed defects: `docs/INVENTORY.md`
- Feature classification & reuse decisions: `docs/FEATURE_MATRIX.md`
- Data contract / normalized layout: `docs/DATA_CONTRACT.md`
- Section handoff / scope: `docs/retired_2026-10-26/SECTION_HANDOFF.md`
- Plan: `plan.md`

## What is NOT a tool here

- `chart/` **EXISTS** (`build_0910_chart.py`, `build_section_chart.py`, `report_parser.py`) and writes
  `reports/09-10am.html` — a plotly **chart page**, NOT a rendered report. The 8 chapters are markdown only.
- `tools/nt/` exists but is **EMPTY** — no NinjaTrader-read helpers (none needed for event-level analysis).
