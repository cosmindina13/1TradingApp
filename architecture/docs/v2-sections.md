---
kind: v2-sections
status: active
last_audited: 2026-12-20
root: E:/TradingApp
---

# v2 sections: decision aid for `TradingTools v2/scripts/sections/`

This is a section-oriented decision aid for the six time-window section packages under
`TradingTools v2/scripts/sections/`: which UTC window each one owns, what it measures, how
to run it, and what it shares with the other five. It is an orientation document, not a
file inventory: it does not enumerate package contents, and it is not a duplicate of
`TradingTools v2/miniend/docs/INDEX.md` or of any section's own `README.md` / `docs/REPORT_INDEX.md`.

**How to use it.** Pick the UTC window you care about, read its row in the table below,
then open that section's `README.md` and its declared section index (`docs/REPORT_INDEX.md`,
`docs/EVENT_INVENTORY.md` or `docs/INVENTORY.md`, depending on the section) for the
authoritative detail. Come back here only when you need to compare sections or find the
shared spine they all lean on.

## The six sections

| Section | UTC window | bars/date | Stages (count + names) | Census (pipeline/tool/renderer/report/finding/test) | Chart | Promotion |
|---|---|---|---|---|---|---|
| `07-09am_open` | 07:00-09:00 | 150 | 11 - scan, study_tools, soh, opening_shape, pre_london, opening, coverage, spike_recurrence, smc_events, event_phase, legs | 10/5/8/9/11/2 | chart_dir=true, payload_emitter | promotion.promoted = true |
| `09-10am_open` | 09:00-10:00 | 90 | 3 - build, volume_context, outcomes | 6/6/8/8/5/5 | chart_dir=false, payload_emitter | promotion.promoted = true |
| `10-11am_open` | 10:00-11:00 | 60 | 5 - length, phase, shapes, late_hour, start_of_hour | 3/6/2/3/60/5 | chart_dir=true, payload_emitter | promotion.promoted = true |
| `11-12am_open` | 11:00-12:00 | 60 | 6 - opening, consumption, structures, smc, ladder, ladder_ab | 6/1/1/7/22/0 | chart_dir=true, payload_emitter | promotion.promoted = true |
| `12-1pm_open` | 12:00-13:00 | 60 | 2 - events, moves | 3/0/2/2/0/2 | chart_dir=true, payload_emitter | promotion.promoted = true |
| `1-230pm_open` | 13:00-14:30 | 90 | 1 - build | 1/0/1/4/17/2 | chart_dir=true, payload_emitter | promotion.promoted = true |

All six are `promotion.promoted = true`, `time_basis` UTC, `instrument` NQ, `resolution`
1min. Note the two gates: **"promoted" (section pipeline gate) is a DIFFERENT gate from
"adopted" (artifact-contract gate)** - state both, never merge them; see the disagreement
list (D3) below.

### 07-09am_open

What it measures: README calls it the quiet 7-9am NQ period - nominal 07:00-09:00, measured
06:45-09:15 with a 15-minute buffer on each side, "because a major event usually sits at an
hour boundary". Half-open windows `[lo, hi)`; prices in POINTS, thresholds in TICKS;
evidence authority `findings/07-09am_scan.json`, every `reports/*` a projection.

Run: `run_section.py` is the only root entrypoint; documented usage line
`python run_section.py --check` ("verify only, exit 2 on drift"). Flags: `--date`, `--only`,
`--reports-only`, `--check`.

Chart: status `payload_emitter`; source `07-09am_open/chart/build_0700_payload.py` - window
widened to 06:45-09:15 UTC (150 bars) with buffer dots, rendered by
`charttools/pages/spike_chart.html`.

### 09-10am_open

What it measures: detects and measures recurring market structure in the 09:00-10:00 UTC
window on NQ. Population: 20 candidate dates, 17 usable sessions (2026-07-31 / 08-05 /
08-11 are overnight-rollover days with no intraday session - excluded, never called
missing). Evidence authority: per-date family payloads in `global_processed.duckdb` ->
`section_findings` (`section_id='09-10am_open'`).

Run: `run_section.py` is the only root entrypoint; documented usage line
`python run_section.py --check` (docstring words it "verify only, writes nothing"). Flags:
`--all`, `--date`, `--reports-only`, `--check`, `--only`, `--skip-check` (`--all` and
`--date` are a mutually-exclusive group).

Chart: status `payload_emitter`, but `chart_dir=false` - the section owns NO chart folder
and NO html; source `charttools/sections/09-10am_open/build_0910_payload.py`, window
08:45-10:15 (90 bars = 60 section minutes + 2x15 buffer), bands read from DuckDB
`section_findings`.

### 10-11am_open

What it measures: detects and measures recurring market structure on NQ; README says the
09:45-11:15 UTC window but meta says 10:00-11:00 (see D2). 17 usable sessions of 20
candidates from `shared/population.py`. Evidence authority: JSON under `findings/`
(shapes, length, phase) and `context/findings/` (late hour, market movement, resistance
outcome).

Run: `run_section.py` is the only root entrypoint; documented usage line
`python run_section.py --check` ("verify only, exit 2 on drift"). Flags: `--date`, `--only`,
`--reports-only`, `--all`, `--check`.

Chart: status `payload_emitter`; source `charttools/sections/10-11am_open/build_1010_payload.py`
- window 10:00-11:00 UTC (60 bars, no buffer), bands read from the section's own findings at
runtime ("a zero is a result, never an invented window"); measured 2026-11-29: 20.7 KB
payload, 6 bands, 17 series.

### 11-12am_open

What it measures: five event families at the 11:00 event - opening shape, ladder, SMC (did
the trend keep going or turn), consumption (is the move given back / does it try again),
structures (BOX / V / direction - SMC decides). Data: `replaydata.duckdb`, `bars_1min`;
`historicaldata.duckdb` is NOT used. Status: 5 of 5 tools built; "NOTHING HERE IS
CALIBRATED" - every threshold is a first estimate, n < 30.

Run: `run_section.py` is the only root entrypoint; documented usage line
`python run_section.py --check` ("verify only, exit 2 on drift"). Flags: `--date`, `--only`,
`--reports-only`, `--check`.

Chart: status `payload_emitter`; source `11-12am_open/chart/build_1110_payload.py` - same
16-key `miniend.chart_payload/1`; measured 2026-11-16: 122.5 KB, 1072 family-tagged
markers, 5 bands, 81 in-window spikes over 17 sessions.

### 12-1pm_open

What it measures: two tools - `event_1200_major_moves` (LARGE 12:00-13:00 moves, which
way, and when one is concluded - the 40% rule) and `event_1200_events` (opening V, the
section reversal, the 12:45 close, direction-free census, containment). README declares the
section `SECTION COMPLETE`, checkpointed 2026-09-29; next work is live testing, not more
historical tuning.

Run: `run_section.py` is the only root entrypoint; documented usage line
`python run_section.py --check` ("verify only, exit 2 on drift"). Flags: `--date`, `--only`,
`--reports-only`, `--check`.

Chart: status `payload_emitter`; source `12-1pm_open/chart/build_1200_payload.py` - its
meta note calls it `REFERENCE IMPLEMENTATION`, "the pattern the other four sections copy".

### 1-230pm_open

What it measures: window 13:00-14:30 UTC, 90 bars, half-open `[13:00, 14:30)`; "a session
that returns 89 is short, not one minute of noise". One stage (`build`) producing
normalized per-session evidence + `event_data/manifest.json`.

Run: `run_section.py` is the only root entrypoint; documented usage line
`python run_section.py --check` (docstring words it "verify only, writes nothing"). Flags:
`--all`, `--date`, `--reports-only`, `--check`, `--only`, `--skip-check` (`--all` and
`--date` are a mutually-exclusive group).

Chart: status `payload_emitter`; sources `chart/build_1230_chart.py` (208 lines),
`build_section_chart.py`, `render_report_html.py` - emits the 10-key miniend.chart payload
(25,084 B) AND still builds the legacy plotly page.

### Stage ordering

Stage order is the dict insertion order of `STAGES` in each section's `run_section.py`, and
it matches `section.meta.json` `stages[]` for five of the six sections: 07-09am (11),
09-10am (3), 11-12am (6), 12-1pm (2) and 1-230pm (1). `1-230pm_open` has exactly one stage
(`build` -> `pipelines/build_event_data.py`, outputs `event_data/normalized`,
`event_data/manifest.json`). The one difference is `10-11am_open`: its runner carries seven
`STAGES` keys - `length`, `phase`, `shapes`, `shapes_1min`, `shapes_15sec`, `late_hour`,
`start_of_hour` - against the five names in `section.meta.json`, because the per-resolution
shape reports are produced by two extra invocations of the same `shapes` tool (see D9).

**`--through` does NOT exist in any section `run_section.py`.** It belongs to the
trading-session tracer `etl/trades_report/upload_reports.py` (`--through` default `render`,
stopping after the named stage), registered as
`ap.add_argument("--through", default="render", ...)` with the docstring
"wrap_predictions -> commit -> assemble -> render, stopping after the stage named by
`--through`", and it is driven by `etl/trades_report/upload_session.py` with
`targv = ["--date", args.date, "--through", "all"]`.

## Shared spine

The six section packages are thin shells; the heavy lifting lives in shared code.

- `scripts/shared/` - the cross-section analysis modules every section leans on:
  `population.py`, `spike_builder.py`, `spike_recurrence.py`, `window_registry.py`,
  `coverage.py`, `structure.py`, `smc_events.py`, `event_phase.py`, `start_of_hour.py`,
  `consumption.py`, `opening_shape.py`, and `emitters/spike_section_payload.py`.
- `scripts/core/` - section plumbing: `tool_registry.py`, `store.py`, `flatten.py`,
  `parity.py`, `checkability.py`.
- `scripts/charttools/` - the chart side: `sections/registry.json` (per-section chart
  declarations and the rule of record), `sections/check_registry.py`,
  `pages/spike_chart.html` (the one global page), `serve.py`, `open_chart.py`. Registry
  inheritance rule, verbatim: "The global tool is one page. A section contributes a PAYLOAD
  and a FEATURE LIST, never a page."
- `scripts/_shared/payload_core.py` - shared payload code under `scripts/_shared/`;
  `scripts/_bootstrap.py` - root script bootstrap (import path setup for section packages).

**Spike rule of record.** `charttools/sections/registry.json` fixes `spike_rule_of_record`:
value **2.0**, method "cross-day hour-slot baseline (loose-one-out),
shared/spike_builder.py", authority `PLAN_UPDATE.md decision D15`. The legacy `1.3x`
trailing mask (`legacy_default_spike_x: 1.3`) is recorded for `07-09am_open`,
`09-10am_open` and `1-230pm_open`; that mask manufactures spikes at round hours (13:30 =
2.34x, 14:00 = 1.90x are measured artifacts) and must NOT be inherited.

## Measured disagreements

Measured meta/measured values win; README prose is stale where noted.

- **D1 - 1-230pm stage count.** `README.md` says the stage table `STAGES` in
  `run_section.py` has "6 keys"; `run_section.py` has ONE key (`build`) and
  `section.meta.json` `stages` = `["build"]`. Meta wins: 1 stage. README is stale.
- **D2 - 10-11am window.** `README.md` says "the **09:45-11:15 UTC** window" and shows a
  v1 path; meta says `clock_utc` 10:00-11:00, `window_min` [600,660], 60 bars, and the
  chart note says "window 10:00-11:00 UTC (60 bars, no buffer)". Meta wins: 10:00-11:00
  (09:50-10:20 appears only as the `shapes` tool's measurement window).
- **D3 - 09-10am promotion vs adoption.** Meta `promotion.promoted = true`, but
  `architecture/STATUS.md` and `contracts.toml` record `--section 09-10am` as NOT ADOPTED
  (retired 2026-11-27 to DuckDB `section_findings`, 673 rows, row_hash not persisted). Two
  different gates: state both, do not merge them.
- **D4 - 09-10am chart ownership.** `census.chart_dir = false` while
  `chart.status = payload_emitter`; the emitter lives at
  `charttools/sections/09-10am_open/` and the section owns no chart folder and no html.
  Not a contradiction once stated.
- **D5 - 12-1pm census zeros.** `census` reports `findings_files = 0`, `tool_modules = 0`,
  yet README claims "2 tools built" with `pipelines/run_major_moves.py` and
  `pipelines/run_events.py` (`pipeline_modules = 3`). The census counts FILES IN THE NAMED
  DIRECTORIES, not capabilities - a section can be complete with zero `tools/` and zero
  `findings/`.
- **D6 - 11-12am has zero test files** (`census.test_files = 0`), the only section without
  tests; README's "5 of 5 tools built" is about tools, not coverage.
- **D7 - 12-1pm declares `optional.status = STATUS.md`**, the only section with a live
  STATUS.md; 11-12am and 12-1pm are the only two on the legacy `docs/EVENT_INVENTORY.md`
  layout (1-230pm legacy `docs/INVENTORY.md`).
- **D8 - manifest is not a full inventory.** `root_manifest.json` (50 nodes) does not
  mention `_foundation`, `_loop`, `data`, `docs`, `Plans`, or the root files; several
  manifest nodes are declared-but-empty on disk today (`index/`, `scripts/docs/`,
  `scripts/tests/` hold only `.role`).
- **D9 - 10-11am stage count.** `section.meta.json` lists five stages, but
  `run_section.py` `STAGES` carries seven keys: `shapes_1min` and `shapes_15sec` are two
  extra invocations of the same `shapes` tool (per-resolution shape reports), not new
  detectors. The runner is right about what it executes; meta is right about the concepts.
  Quote neither as the other.

## Where the rest of the truth lives

- `TradingTools v2/miniend/docs/INDEX.md` - the documentation home for the whole v2 area;
  this doc points there and does not duplicate it.
- `TradingTools v2/miniend/docs/operations/pipeline.md` - the trading-session tracer's
  fixed-order stage map ("--through stops after the named stage") and how to run one stage.
- `TradingTools v2/scripts/charttools/sections/registry.json` - measured per-section chart
  declarations, payload budgets, guards and the spike rule of record.
- `architecture/ARCHITECTURE.md` - house rules; "an orientation document, not a file
  inventory" applies here too.
