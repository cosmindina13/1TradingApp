# 09–10am EVENT INVENTORY — what is tracked, and what is not

**Status: AS-BUILT | as-of 2026-11-07**

All times UTC, half-open `[lo, hi)`. Prices in POINTS; thresholds in TICKS unless noted.

Population: **20 candidate dates, 17 usable sessions.** `2026-07-31`, `2026-08-05` and
`2026-08-11` are overnight-rollover days with **no intraday session** — excluded, not missing.
Every "17" in this file means those 17 usable sessions.

## 1. Tracked events and windows

| Identifier | Owner (file::entry) | Window (UTC) | Definition | Threshold / source | Run command | State |
|---|---|---|---|---|---|---|
| `OPEN_FH` | `../shared/opening_shape.py::measure_opening_shape` **[PROMOTED 2026-11-26]** | 09:00–09:10 | opening-window shape label `FH` (first-half open behaviour) | OPEN flat band 10 ticks; `EXPECTED_BARS["0900_0910"]` 10 | `python run_section.py` | tracked — JSON + `report_start_of_hour.md` §2b (all anchors) |
| `OPEN_SH` | `../shared/opening_shape.py::measure_opening_shape` **[PROMOTED 2026-11-26]** | 09:00–09:10 | opening-window shape label `SH` (second-half open behaviour) | same open window, 10 ticks; `EXPECTED_BARS["0900_0910"]` 10 | `python run_section.py` | tracked — JSON + `report_start_of_hour.md` §2b (all anchors) |
| `OPEN_CONTINUATION` | `../shared/opening_shape.py::measure_opening_shape` **[PROMOTED 2026-11-26]** | 09:00–09:10 | open direction continues out of the 10-minute window | same open window, 10 ticks | `python run_section.py` | tracked — JSON + `report_start_of_hour.md` §2b (all anchors) |
| `OPEN_V_SHAPE` | `../shared/opening_shape.py::measure_opening_shape` **[PROMOTED 2026-11-26]** | 09:00–09:10 | V-shaped open (down then recovered) | same open window, 10 ticks | `python run_section.py` | tracked — JSON + `report_start_of_hour.md` §2b (all anchors) |
| `OPEN_REV_V_SHAPE` | `../shared/opening_shape.py::measure_opening_shape` **[PROMOTED 2026-11-26]** | 09:00–09:10 | inverted-V open (up then given back) | same open window, 10 ticks | `python run_section.py` | tracked — JSON + `report_start_of_hour.md` §2b (all anchors) |
| `OPEN_RESISTANCE` | `../shared/opening_shape.py::measure_opening_shape` **[PROMOTED 2026-11-26]** | 09:00–09:10 | open stalls at a visible resistance level | same open window, 10 ticks | `python run_section.py` | tracked — JSON + `report_start_of_hour.md` §2b (all anchors) |
| `OPEN_FLOW` | `../shared/opening_shape.py::measure_opening_shape` **[PROMOTED 2026-11-26]** | 09:00–09:10 | open volume/flow character label | same open window, 10 ticks | `python run_section.py` | tracked — JSON + `report_start_of_hour.md` §2b (all anchors) |
| `W1`…`W9` | `tools/event_0915_1000_patterns.py::classify_session` | 09:15–10:00 | chop-run labels `W1`–`W9` over the post-open 45 minutes | chop 15 ticks; `EXPECTED_BARS["0915_1000"]` 45 | `python run_section.py` | tracked — JSON + report ch. 3 |
| `A_TREND_CONTINUATION` | `tools/event_0915_1000_patterns.py::classify_session` | 09:15–10:00 | full window continues the early direction | 15-tick chop gate; 45 expected bars | `python run_section.py` | tracked — JSON + report ch. 3 |
| `B_CHOP_RECOVERY_DROP` | `tools/event_0915_1000_patterns.py::classify_session` | 09:15–10:00 | chop → recovery → chop → drop (reverses early trend) | 15-tick chop gate; 45 expected bars | `python run_section.py` | tracked — JSON + report ch. 3 |
| `C_STRONG_TREND` | `tools/event_0915_1000_patterns.py::classify_session` | 09:15–10:00 | sustained strong trend through the window | 15-tick chop gate; 45 expected bars | `python run_section.py` | tracked — JSON + report ch. 3 |
| `D_REVERSAL` | `tools/event_0915_1000_patterns.py::classify_session` | 09:15–10:00 | full reversal of the early direction | 15-tick chop gate; 45 expected bars | `python run_section.py` | tracked — JSON + report ch. 3 |
| `DROP_0919` | `tools/event_0919_drop_scanner.py::classify_0919` | target 09:19; context 09:15–09:21 | drop into 09:19 measured against its 6-minute context | big 20 ticks / moderate 15 ticks; narrow↔wide 14 points; extreme-early 200 ticks; `EXPECTED_BARS["0919_drop"]` 7 | `python run_section.py` | tracked — JSON + report ch. 4 |
| `NARROW_ABSORPTION` | `tools/event_0919_drop_scanner.py::classify_0919` | 09:15–09:21 | narrow-range absorption into the drop | 14 points narrow–wide split | `python run_section.py` | tracked — JSON + report ch. 4 |
| `WIDE_INITIATIVE` | `tools/event_0919_drop_scanner.py::classify_0919` | 09:15–09:21 | wide-range initiative leg into the drop | 14 points narrow–wide split | `python run_section.py` | tracked — JSON + report ch. 4 |
| `AFTERMATH_0919` | `tools/event_0919_drop_scanner.py::classify_0919` | 09:19 → 09:21+ | what the tape does after the 09:19 drop | 7 expected bars; drop thresholds above | `python run_section.py` | tracked — JSON + report ch. 4 |
| `EARLY_AFTERMATH_HYPOTHESIS` | `tools/event_0919_drop_scanner.py::classify_0919` | 09:15–09:21 | "extreme-early move" hypothesis flag on the drop | extreme-early 200 ticks | `python run_section.py` | tracked — JSON + report ch. 4 |
| `BOX_FLAG` | `tools/event_box_pattern_scanner.py::find_boxes` (delegates to `shared/structure.py::detect_boxes`) | 09:15–10:00 | box → flag → resolution geometry after the open | drop −20 ticks, band 15.0 points, body min 3 bars, recover 20 ticks within 5 bars, cap 15 bars; `EXPECTED_BARS["box_flag"]` 46 | `python run_section.py` | tracked — JSON + report ch. 5 |
| `SUSTAINED_LEG` | `tools/legs.py::measure_session` / `detect_events` | 09:00–10:00 | leg measured from the 09:00 baseline and held | 15 ticks off the 09:00 baseline, settle 10 ticks, min 3 bars; `EXPECTED_BARS["event_length"]` 61 | `python run_section.py` | tracked — JSON + report |
| `PHASE_CLASSIFIER` | `tools/legs.py::classify_session` / `detect_legs` | 08:45–10:00 | session phase split into legs (trend vs balance) | >20 ticks net, >3 same-direction bars, ends on 3 opposite bars, `MIN_REPORT_PTS` 15.0; `EXPECTED_BARS["phase"]` 76 | `python run_section.py` | tracked — JSON + report |
| `LONDON_OPEN_PEAK` | `tools/event_london_opening.py::analyze_event_0900` | peak 08:45–09:15; sell scan to 09:35 | 15-second peak then sell-off at the London open | 10-bar trailing baseline, 1.5× range, 2.0× volume, 10-tick continuation over 6-minute steps; `EXPECTED_BARS["london_open"]` 120 | `python run_section.py` | tracked — JSON + report |
| `NORMALIZED_SURGE` | `shared/measurements.py::normalize_surge` | caller window 08:58–09:15; baseline 08:58 | range normalised against the 08:58 baseline | min range 14.0 ticks; statuses `COMPLETE` / `NO_SURGE` / `MISSING_DATA` | `python run_section.py` | tracked — status only, no report reader of its own (relocated 2026-11-17; old file archived in `shared/.retired/20261117_price_normalizer/`) |
| `CONSUMPTION` | `pipelines/outcomes.py::outcomes` + `tools/consumption_0910.py::analyse` | scan 09:00–10:30; search 09:00–09:45; peak window 09:00–09:35 | how much of the prior move the 09:00–09:45 advance consumes | peak window 09:00–09:35; `NO_PEAK` below 0.10% of origin; `NOTABLE_PCT` 50.0, `FULL_PCT` 100.0 (`shared/consumption.py`) | `python run_section.py --only outcomes` | tracked — JSON + report |
| `RESOLUTION` | `pipelines/outcomes.py::outcomes` | resolution 09:45–10:30 | post-search resolution; `HELD` / `PARTIAL` / `FULL` grade | `HELD` <50%, `PARTIAL` 50–99%, `FULL` ≥100% of the consumption target | `python run_section.py --only outcomes` | tracked — JSON + report |
| `GIVEBACK` | `pipelines/outcomes.py::outcomes` | pre 08:30–09:00 vs resolution 09:45–10:30 | points given back from the pre-open extreme | same grade bands (`shared/consumption.py`) | `python run_section.py --only outcomes` | tracked — JSON + report |
| `SPIKE_BOTH` | `pipelines/spike_measurements.py` → `shared.spike_builder.build_spike_events` | 09:00–10:00 (pre-roll 08:00) | price and volume both spike; cross-day leave-one-out | 2.0× same-minute volume, `FLOOR` 0.20, `NEAR` 5 min, `LEG_BARS` 10, `TOL` 5 complete-linkage, `MIN_DAYS` 2 | `python pipelines/spike_measurements.py` | tracked — separate report, **not** in `run_section.py` |
| `SPIKE_VOL_ONLY` | `pipelines/spike_measurements.py` → `shared.spike_builder.build_spike_events` | 09:00–10:00 (pre-roll 08:00) | volume spike without a price spike | same builder thresholds | `python pipelines/spike_measurements.py` | tracked — separate report, **not** in `run_section.py` |
| `SPIKE_PRICE_ONLY` | `pipelines/spike_measurements.py` → `shared.spike_builder.build_spike_events` | 09:00–10:00 (pre-roll 08:00) | price spike without a volume spike | same builder thresholds | `python pipelines/spike_measurements.py` | tracked — separate report, **not** in `run_section.py` |
| `TRAILING_EPISODES` | `shared/spike_recurrence.py::episodes` (`contiguous=True`) | warmed from 08:00; only peaks at/after 09:00 | live trailing-window episode list | `SpikeConfig(baseline_minutes=30, spike_ratio=1.3)` | `python run_section.py` | tracked — JSON |
| `PRIOR_DAY_ASSOCIATION` | `pipelines/volume_context.py::volume_context` | whole-session pattern vs the immediately previous available session | descriptive association table between previous day and today's pattern | 1.3× is a visible candidate boundary for review, not a tuned filter; n=17 | `python run_section.py --only volume_context` | tracked — JSON + report, explicitly non-predictive |

`EXPECTED_BARS` is the single coverage table at `pipelines/build_event_data.py:64`
(keyed by module key); every "expected bars" value in this table comes from there.

## 2. NOT TRACKED — say this out loud

| Not tracked | Why | What to say |
|---|---|---|
| Pre-09:00 overnight levels | the `context_buffer` stage stores context only; no reader scores or grades it | "the buffer is context, not a call" |
| 10:30 → close | outside this section's declared window | "that is a different section's hour" |
| L2 / book depth | the data exists; nothing in 09-10am reads it | "not read by any 09-10am artifact" |
| News / causal trigger | out of scope by decision | "we describe the tape, we do not attribute it" |
| Wick-rejection geometry | parked — no 09-10am tag window exists to hang it on | "parked, no window" |
| Minute-of-day volume-recurrence leaderboard | the cross-day recurrence table was retired 2026-11-07 | "retired 2026-11-07" |
| 30-minute regime ratio | retired 2026-11-07 | "retired 2026-11-07" |
| 15-second coverage overlay | retired 2026-11-07 | "retired 2026-11-07" |
| Predictions / trade calls | descriptive only | "descriptive, not a forecast" |

## 3. Stage, renderer and evidence map

| Artifact | Writer | Consumer |
|---|---|---|
| `event_data/normalized/0900_0910/<day>.json` | `pipelines/build_event_data.py` | `renderers/compose_report.py` ch. 2 |
| `event_data/normalized/0915_1000/<day>.json` | `pipelines/build_event_data.py` | `renderers/compose_report.py` ch. 3 |
| `event_data/normalized/0919_drop/<day>.json` | `pipelines/build_event_data.py` | `renderers/compose_report.py` ch. 4 |
| `event_data/normalized/box_flag/<day>.json` | `pipelines/build_event_data.py` | `renderers/compose_report.py` ch. 5 |
| `event_data/normalized/event_length/<day>.json` | `pipelines/build_event_data.py` | `renderers/compose_report.py` |
| `event_data/normalized/phase/<day>.json` | `pipelines/build_event_data.py` | `renderers/compose_report.py` |
| `event_data/normalized/london_open/<day>.json` | `pipelines/build_event_data.py` | `renderers/compose_report.py` |
| `event_data/normalized_15s/<day>.json` | `pipelines/build_event_data.py` | `event_london_opening`, HTML chart |
| `event_data/manifest.json` | `pipelines/build_event_data.py` | operators only (schema, sessions, generated_at_utc, modules) |
| `event_data/normalized/outcomes/<day>.json` | `pipelines/outcomes.py` | `renderers/compose_report.py` |
| `findings/outcomes_0910.json` | `pipelines/outcomes.py` | `renderers/compose_report.py` |
| `findings/spike_measurements_0910.json` | `pipelines/spike_measurements.py` | `renderers/render_spike_measurements.py` |
| `reports/09-10am_spike_measurements.md` | `renderers/render_spike_measurements.py` | human readers (md5 `c529aebe97c527f343e7488bcbc84614`) |
| `event_data/context_diagnostics.json` | `pipelines/volume_context.py` | `render_parts/report_parts_v2/c7_parked.py` |
| `event_data/context_buffer.json` | `pipelines/build_context_buffer.py` | nothing yet (optional stage, no report reader) |
| `reports/09-10am.md` | `renderers/compose_report.py` | human readers (11 chapters) |
| `event_data/reports/09-10am.md` | mirror of the above | byte-comparison |
| `reports/09-10am.html` | `chart/render_report_html.py` | human readers (11 chapters + chart) |
| `reports/09-10am_chart.html` | `chart/build_0910_chart.py` (standalone) | human readers |
| backup constant in `chart/build_0910_chart.py:26` (`_prev/09-10am_chart.html`) | `chart/build_0910_chart.py` | rollback only — **constant only, no such file on disk** |
| `chart/_prev/09-10am.html` | file currently on disk | rollback only — the name does not match the backup constant |

`shared/` in this document resolves to `TradingTools/miniend/scripts/shared/` (a sibling of
the section folder), shared by every section.

## 4. Entry points

| Command | What it does | Writes |
|---|---|---|
| `python run_section.py` | only chain entrypoint; default = `--all`: build → volume_context → outcomes, then report + HTML | every stage artifact below |
| `python run_section.py --all` | explicit form of the default | same as default |
| `python run_section.py --check` | structural parse-vs-recompute check over built evidence | nothing (reports status only) |
| `python run_section.py --reports-only` | re-render `reports/` from existing evidence | `reports/09-10am.md`, `reports/09-10am.html` |
| `python run_section.py --only build` | refresh `event_data/normalized/*` + `normalized_15s` + manifest | `event_data/normalized/**`, `event_data/manifest.json` |
| `python run_section.py --only volume_context` | refresh prior-day association evidence | `event_data/context_diagnostics.json` |
| `python run_section.py --only outcomes` | refresh consumption/resolution evidence | `findings/outcomes_0910.json`, `event_data/normalized/outcomes/<day>.json` |
| `python run_section.py --only buffer` | optional context buffer stage | `event_data/context_buffer.json` |
| `python run_section.py --date 2026-08-12` | read-only single-date inspection; **writes nothing**, exit 2 on a bad date | nothing |
| `python run_section.py --skip-check` | run the chain without the `--check` gate | same as the chain it wraps |
| `python pipelines/spike_measurements.py` | spike measurement build (outside `run_section.py`) | `findings/spike_measurements_0910.json` |
| `python renderers/render_spike_measurements.py` | render spike measurements | `reports/09-10am_spike_measurements.md` |

## 5. Verified totals (do not re-derive, do not misquote)

- Spike measurement events: **127** total — `BOTH` **110**, `VOL_ONLY` **15**, `PRICE_ONLY` **2**.
- Trailing LIVE episodes: **57**.
- Main report: **11** chapters.
- `reports/09-10am_spike_measurements.md` md5: `c529aebe97c527f343e7488bcbc84614`.
- Tests: **5** files, **30** tests — `test_all_available_days` 6, `test_analyzer_regressions` 10, `test_build_event_data` 3, `test_outcomes` 3, `test_run_section_cli` 8.

If one of these numbers moves, that is a detector change, not a doc edit — re-run the
detector and update this file under review.

## 6. Rules

1. `shared/` modules must take every window as a REQUIRED keyword argument — a default clock is how one section measures another section's hour.
2. a parse-vs-recompute check must return n/a, never True, on zero parsed rows.

Both came out of the 2026-11-07 organisation pass.

## 7. Known limitations

- Several legacy scanners use **inclusive** end timestamps; this document states the declared
  half-open window, which may be one bar wider than the oldest scanner's loop.
- Legacy field names mix points and ticks; read the unit off the field name, not off habit.
- The legacy `prediction` field stays under `legacy` — it is not a current output and is not
  consumed by any renderer.
- London-open confirmation is a **calibration question** (11 of 17 confirmed), not evidence
  that the open never qualifies.
- n = 17 is a descriptive sample only: no number in this file is a probability.

## Verification

| command | what it proves |
|---|---|
| `python run_section.py` | rebuilds every stage, writes both reports, `[check] OK` = reports match evidence |
| `python -m pytest tests -q` | section tests green |
| `python tools/check_doc_claims.py --live` | every path-like claim in the as-built docs resolves (**0 failed** required) |
| `python tools/check_doc_claims.py` | same, including historical/design records — failures there name design-time module names by design |

The two rules this section earned, apply them to any new code:

1. **`shared/` modules take every window as a REQUIRED keyword argument.** A default clock is how one section silently measures another section's hour (`shared/event_phase.py` hardcodes 11:00).
2. **A parse-vs-recompute check returns `n/a`, never `True`, on zero parsed rows.** An empty comparison passes vacuously and reports a fake green.
