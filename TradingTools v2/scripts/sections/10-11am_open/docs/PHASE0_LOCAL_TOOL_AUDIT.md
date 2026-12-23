# PHASE 0 — Local tool audit, `10-11am_open`

**Status:** read-only evaluation. No `.py`, no JSON, no `findings/`, no `shared/` file was
created, edited, moved or deleted while producing this report. One duplicate markdown file was
retired (section 5). `run_section.py --check` still exits 0 (see VERIFIED block in the run dir).

**Time basis:** UTC, taken literally. **Instrument:** NQ. **Population:** 17 usable sessions
of 20 candidates (`shared/population.py`); 2026-07-31 / 08-05 / 08-11 are overnight-rollover
days with no intraday session and are excluded, never "missing".

**How to read this:** every claim carries `file:line` or a quoted command output. Nothing here
is inferred from a filename. Where a number could not be read from an artifact it is marked
**UNVERIFIABLE** rather than guessed.

---

## 1. Verdict table (9 tools)

| # | Tool | Purpose (1-2 lines) | Reachable from `run_section.py` STAGES? | Status | Status evidence |
|---|---|---|---|---|---|
| 1 | `event_0950_1020_shape_scanner.py` | Direction-neutral shape taxonomy over the fixed 09:50–10:20 core with 09:45–10:25 context; 1min + 15sec, paired. | **YES** — `shapes` | **LIVE** | `run_section.py:70-74` (`"shapes": (... "--resolution","both" ...)`) |
| 2 | `event_length_measurer.py` | Event duration and first/second surge in 09:00–10:00 from a 09:00 baseline. | **YES** — `length` | **LIVE** | `run_section.py:58-61`; `event_length_measurer.py:30` imports `shared.population` |
| 3 | `event_phase_classifier.py` | Multi-leg directional detector bucketed into three fixed candidate windows, with a MIDDLE-suppression priority rule. | **YES** — `phase` | **LIVE** | `run_section.py:62-65`; `event_phase_classifier.py:42` imports `shared.population` |
| 4 | `event_london_open_v1.py` | Stale 09:00 London-open engine (peak/drop/recovery at 5s/15s/1min). | **NO** | **SUPERSEDED** | header line 1 `"""event_london_open_v1.py - SUPERSEDED. DO NOT USE.`; `--help` prints `DEPRECATED: ... SUPERSEDED by shared/start_of_hour.py` |
| 5 | `_explore_shape.py` | One-off exploration of fixed sub-windows inside 09:50–10:20; prints percentiles to stdout. | **NO** | **ORPHAN** | no `argparse`, no `def main`, no `__main__` guard; module-level query at `_explore_shape.py:83`; hardcoded dates at `:72-81` |
| 6 | `context/late_hour_cli.py` | CLI + JSON/Markdown for the 10:15–11:15 late-hour study; owns population enumeration. | **NO** | **LIVE** (standalone) | `context/late_hour_cli.py:138-145` (`build_parser`); not in `run_section.py:57-75` |
| 7 | `context/late_hour_core.py` | Measurement library (windows, segment metrics, V/reverse-V, contest proxy); no CLI. | **NO** | **LIVE** (library) | imported by `context/late_hour_cli.py:16-18` (`CORE_PATH`) and `context/resistance_outcome.py:20-22` |
| 8 | `context/market_movement_layer.py` | Layer 2: current vs previous-day same-time path, joined to the frozen V1 scanner labels. | **NO** | **LIVE** (frozen) | `context/market_movement_layer.py:806-822` (`build_parser`); `docs/STATUS.md:14` "frozen and verified" |
| 9 | `context/resistance_outcome.py` | Resisted vs unresisted cohort comparison of post-contest travel at 5/10/15 min. | **NO** | **LIVE** (standalone) | `context/resistance_outcome.py:205-212` (`build_parser`) |

Only **3 of 9** are reachable from the section entrypoint. The other six are live or orphaned
side tools with their own CLIs; `run_section.py:57-75` declares exactly three stage keys.

---

## 2. Per-tool detail

### 2.1 `event_0950_1020_shape_scanner.py` — LIVE, stage `shapes`
- **Purpose:** fixed-window, direction-neutral shape read; labels come from excursion, overlap,
  efficiency and bar expansion (`event_0950_1020_shape_scanner.py:1-13`). Direction is secondary.
- **Observed CLI** (`--help`, rc=0):
  `[-h] [--date DATE] [--all-dates] [--resolution {1min,15sec,both}] [--include-details] [--json] [--markdown] [--output-dir OUTPUT_DIR]`
- **Inputs:** `bars_1min` and `bars_15sec` from
  `E:/1TradingApp/TradingTools v2/data/duckdb/replaydata.duckdb` (`:31`); core 09:50–10:20, context
  09:45–10:25 (`:36-40`). Population is **not** `shared/population.py` — it is "every date with
  valid context coverage" derived from the DB (`:1069`, `load_resolution_data` `:725`).
- **Outputs:** `findings/shape_0950_1020_{both_all|1min_all|15sec_<date>|both_<date>}.json` and
  `.md` (`:1126`, `:1134`; default dir `:32-34`).
- **Top-level JSON keys read from `findings/shape_0950_1020_both_all.json`:**
  `schema_version, generated_utc, window, instrument, database, paired_session_count, resolutions, paired_comparison`.
  The 1min variant additionally carries `resolution, data, calibration, scenario_distribution, construct_frequencies, anchor_metrics, volume, sessions`.
- **Reachability:** `run_section.py:70-74`, argv `--all-dates --resolution both --json --markdown`.
- **Status evidence:** LIVE — it is the section's primary detector and its artifact is the one
  `run_section.py:79-80` regenerates and checks.

### 2.2 `event_length_measurer.py` — LIVE, stage `length`
- **Purpose:** event = sustained move ≥15 ticks from the 09:00 baseline over ≥3 consecutive
  bars, capped at 10:00; reports duration and the first/second surge split (`:1-10`).
- **Observed CLI:** `[-h] [--date DATE] [--all-dates] [--json-only]`
- **Inputs:** `bars_1min`, 09:00–10:00 UTC; population from
  `from shared.population import usable_sessions` (`:30`, comment `:23-29`).
- **Outputs:** `findings/<date>_event_data.json` (`:289`) and `findings/aggregate_event_data.json`
  (`:295`).
- **Top-level keys read from `findings/aggregate_event_data.json`:**
  `total_sessions, date_range, phase_distribution, event1, event2`.
  Per-session keys (`findings/2026-08-04_event_data.json`): `date, has_data, baseline, abs_peak_high, abs_peak_time, phase, total_bars, event1, event2, avg_volume, max_volume, volume_ratio_peak_to_avg`.
- **Reachability:** `run_section.py:58-61`, argv `--all-dates`.
- **Status evidence:** LIVE — `total_sessions` reads **17** and `date_range`
  `2026-07-30 to 2026-09-15` (artifact read, not inferred).

### 2.3 `event_phase_classifier.py` — LIVE, stage `phase`
- **Purpose:** detects every qualifying leg (>20 ticks net over >3 same-direction bars, ends on
  3 opposite bars) and buckets its start into `EVENT_1` 09:00–09:24 / `EVENT_2` 09:25–09:59 /
  `MIDDLE` 09:10–09:40, suppressing MIDDLE when EVENT_1/2 fires (`:1-25`).
- **Observed CLI:** `[-h] [--date DATE] [--all-dates] [--aggregate] [--json] [--verbose]`
- **Inputs:** `bars_1min`, scan 08:45–10:00; population from `shared.population` (`:42`).
- **Outputs:** `findings/<date>_phase.json` (`:250`) and `findings/aggregate_phase.json` (`:265`).
- **Top-level keys read from `findings/aggregate_phase.json`:** `rules, sessions`.
  `rules` = `{qualify_start: ">20 ticks AND >3 same-dir 1-min bars", event_end: "3 opposite 1-min bars", windows: {...}, priority: "EVENT_1/EVENT_2 block MIDDLE"}`.
  Per-session keys (`findings/2026-08-04_phase.json`): `detected, summary, primary_fired`.
- **Reachability:** `run_section.py:62-65`, argv `--all-dates --json`.
- **Status evidence:** LIVE and **NOT superseded** — `run_section.py:20-22` and
  `docs/EVENT_INVENTORY.md:74-76` both state it is a *leg* detector, not an *anchor* detector,
  verified 2026-09-30. Do not merge it into `shared/start_of_hour.py`.

### 2.4 `event_london_open_v1.py` — SUPERSEDED
- **Purpose (historical):** 09:00 London-open peak → drop → recovery at 5s/15s/1min, with
  resolution-specific threshold overlays (`:41-60` region, `RES_CONFIG`).
- **Observed CLI:** `[-h] [--date DATE] [--all-dates] [--bars BARS] [--aggregate] [--instrument INSTRUMENT] [--normalized] [--min-range MIN_RANGE]`
  (default `--bars 5sec,15sec,1min`, `--min-range 14`).
- **Inputs:** DB bars at three resolutions.
- **Outputs:** **none observed** — `grep -n "write\|save\|open(" event_london_open_v1.py` returned
  no match; it prints to stdout only.
- **Reachability:** NO.
- **Status evidence:** header `:1` "SUPERSEDED. DO NOT USE. Kept for reference only."; `:7-14`
  documents two unfixed defects (`find_peak_after()` searched 08:45–09:15 so a pre-open high
  won, giving "no peak found" on every session; no explicit `NO_PEAK` status). `--help`
  emits the deprecation banner on stderr before the usage line.

### 2.5 `_explore_shape.py` — ORPHAN
- **Purpose:** percentile summary of fixed sub-windows (09:50–09:55, 09:55–09:56, 09:56–10:07,
  10:06–10:10, 10:10–10:15, 10:15–10:20) across a hardcoded date set (`:47-53`, `:72-81`).
- **CLI:** **none** — no `argparse`, no `main()`, no `__main__` guard; `:83` opens the DB at
  module level. `--help` was therefore **not run** (it would have executed the whole script).
- **Inputs:** `bars_1min` 09:45–10:25, 17 hardcoded dates (`:72-81`), and it hard-fails unless
  each session has exactly 40 context bars (`:99-100`).
- **Outputs:** stdout JSON only (`:119`); no file.
- **Reachability:** NO.
- **Status evidence:** ORPHAN — no CLI, no artifact, no importer, and its sub-window set is
  already covered by the shape scanner's `ANCHORS` (`event_0950_1020_shape_scanner.py:57+`).
  Its hardcoded date tuple happens to equal the canonical 17, but it is still a literal
  (`:72-81`), not `shared/population.py`.

### 2.6 `context/late_hour_cli.py` — LIVE standalone
- **Purpose:** the late-hour study runner: loads 1-min rows, builds one session record, writes
  JSON + compact Markdown with explicit denominators (`:1`, `:148-170`).
- **Observed CLI:** `[-h] (--date DATE | --all-dates) [--db DB] [--output-dir OUTPUT_DIR]`
- **Inputs:** `bars_1min` (`context/late_hour_core.py:12`); **population is a hardcoded range**:
  `DATE_START = date(2026, 7, 30)` / `DATE_STOP = date(2026, 8, 22)` at `context/late_hour_cli.py:27-28`,
  queried in `get_all_dates` `:35-42`.
- **Outputs:** `context/findings/late_hour_movement_<all|date>.json` and `.md`.
- **Top-level keys read from `context/findings/late_hour_movement_all.json`:**
  `mode, study_window_utc, database, generated_at_utc, sessions, aggregate`.
  `aggregate` keys: `observed_recurrence, conditional_rate, future_likelihood, future_likelihood_eligible, likelihood_gate`.
- **Reachability:** NO.
- **Status evidence:** LIVE — `generated_at_utc 2026-10-26T23:12:41Z`, and the artifact carries
  `sessions` = **14** (dates listed in the JSON: 07-30 … 08-21). This is the stale population.

### 2.7 `context/late_hour_core.py` — LIVE library
- **Purpose:** window table + segment metrics + V/reverse-V scan + contest proxy
  (`:1`, `WINDOWS` `:16-25`).
- **CLI:** none (no `argparse`, no `__main__`); `--help` not run.
- **Inputs:** caller-supplied `Row` tuples from `bars_1min`.
- **Outputs:** none directly — returns dicts to `late_hour_cli` / `resistance_outcome`.
- **Named windows (`:16-25`):** `discovery 10:15-11:15`, `prior 09:50-10:20`,
  `volume_baseline 10:00-11:00`, `early_turn 10:20-10:35`, `continuation 10:35-10:48`,
  `contest 10:48-10:55`, `pre_transition 10:55-11:00`, `follow_through 11:00-11:15`.
- **Status evidence:** LIVE — imported by two consumers (`late_hour_cli.py:16-18`,
  `resistance_outcome.py:20-22`).

### 2.8 `context/market_movement_layer.py` — LIVE (frozen Layer 2)
- **Purpose:** measures the 09:50–10:30 path, compares it with the previous available trading
  day's same-time path, and joins both to the immutable V1 scanner labels (`:1-7`).
- **Observed CLI:** `[-h] (--date DATE | --all-dates) [--scanner-json SCANNER_JSON] [--db DB] [--output-dir OUTPUT_DIR] [--instrument INSTRUMENT] [--flat-points FLAT_POINTS] [--flat-efficiency FLAT_EFFICIENCY] [--moderate-efficiency MODERATE_EFFICIENCY] [--strong-efficiency STRONG_EFFICIENCY]`
- **Inputs:** `bars_1min` + the frozen scanner JSON (`--scanner-json`, default
  `DEFAULT_SCANNER_JSON`); date set from `available_dates()` `:298-314` (DB coverage, not
  `shared/population.py`).
- **Outputs:** `context/findings/market_movement_<all|date>.json` + `.md` (`:791-796`).
- **Top-level keys read from `context/findings/market_movement_all.json`:**
  `schema_version, generated_utc, instrument, database, source_scanner, windows, heuristics, coverage, sessions, summary`.
- **Read counts:** `coverage.observed_dates` = 17, `coverage.complete_dates` = 17,
  `summary.scanner_sessions` = 17, `summary.valid_paired_sessions` = **16**,
  `summary.missing_previous_sessions` = 1, `summary.missing_current_sessions` = 0.
- **Reachability:** NO.
- **Status evidence:** LIVE/frozen — `docs/STATUS.md:14`, `docs/PLAN.md:14`.

### 2.9 `context/resistance_outcome.py` — LIVE standalone
- **Purpose:** compares resisted vs unresisted cohorts' post-contest travel at 5/10/15 minutes
  (`:1`, `:206`).
- **Observed CLI:** `[-h] [--date DATE] [--all-dates] [--source SOURCE] [--db DB] [--output-dir OUTPUT_DIR]`
- **Inputs:** **derived** — `--source` defaults to
  `context/findings/late_hour_movement_all.json` (`:220`), i.e. the 14-session artifact above.
- **Outputs:** `context/findings/resistance_outcome_<all|date>.json` + `.md`.
- **Top-level keys read from `context/findings/resistance_outcome_all.json`:**
  `study, source, database, generated_at_utc, anchor, outcomes, cohort_sizes, horizon_summaries, cohort_comparisons, future_likelihood_eligible, eligibility_reason`.
- **Read values:** `anchor` = `"10:54 close; endpoints at 11:00, 11:05, and 11:10 UTC"`;
  `cohort_sizes` = `{"UNRESISTED": 13, "RESISTED": 1}` (13+1 = 14, matching the stale
  population); `future_likelihood_eligible` = `false`, `eligibility_reason` =
  `"Descriptive cohort comparison only; recurrent-event and out-of-sample gates are not met."`
- **Reachability:** NO.
- **Status evidence:** LIVE — a real artifact exists, but it inherits the 14-session defect.

---

## 3. Reproducibility assessment

Legend: **reproducible now** = an existing artifact already contains numerator *and* denominator
for the stated population and the command that makes it is reachable; **needs work** = the
number exists but one of population / denominator / reachability is wrong; **not worth
reproducing** = the tool is superseded or is scratch.

| # | Tool | Metric that could become a report section | Numerator | Denominator | Artifact it would live in | Verdict |
|---|---|---|---|---|---|---|
| 1 | shape scanner | Paired 1min↔15sec primary-scenario agreement | 8 sessions | 17 paired | `findings/shape_0950_1020_both_all.json` (`paired_comparison.scenario_agreement_sessions=8`, `paired_session_count=17`, `scenario_agreement_pct=47.1`) | **reproducible now** |
| 1 | shape scanner | Shape/scenario distribution + construct frequencies + anchor metrics | per-label counts | `data.valid_sessions` (17) | `findings/shape_0950_1020_1min_all.json` (`scenario_distribution`, `construct_frequencies`, `anchor_metrics`) | **reproducible now** |
| 2 | length measurer | Event-1 detection rate and mean duration | `event1.days_detected` = 17 | `total_sessions` = 17 | `findings/aggregate_event_data.json` | **reproducible now** |
| 2 | length measurer | Surge-1 / surge-2 split, phase distribution | per-phase counts | 17 | `findings/aggregate_event_data.json` (`phase_distribution`, `event2`) | **reproducible now** |
| 3 | phase classifier | Leg counts per fixed window + priority suppression | `len(sessions)` = 17 records | 17 | `findings/aggregate_phase.json` (`sessions`, `rules`) | **reproducible now** |
| 3 | phase classifier | "How often does MIDDLE survive priority" | sessions with MIDDLE kept | 17 | same artifact, per-session `summary`/`primary_fired` | **reproducible now** (needs a small tally, no code change to the detector) |
| 4 | london_open_v1 | Peak/drop/recovery per resolution | — | — | none (prints only) | **not worth reproducing** — superseded; the 0/17 peak bug is documented at `:7-14` |
| 5 | `_explore_shape` | Sub-window percentile bands (p10…p90) | — | 17 hardcoded dates | stdout only, no artifact | **not worth reproducing** — its windows are already inside the shape scanner's anchors; keeping it would duplicate a detector |
| 6 | late_hour_cli | Late-hour observed recurrence (V / REVERSE_V / CONTEST) | `aggregate.observed_recurrence[*].count` | `denominator` field per shape | `context/findings/late_hour_movement_all.json` | **needs work** — denominator is **14**, not 17 (`late_hour_cli.py:27-28`), and the tool is unreachable from `run_section.py` |
| 6 | late_hour_cli | Volume ratio per span vs 10:00–10:59 baseline | span volume | 60 bars / session | same artifact (`sessions[*]`) | **needs work** — same population defect |
| 7 | late_hour_core | (no independent numbers) | — | — | — | **needs work** — library only; nothing to publish until #6 is re-run |
| 8 | market_movement_layer | Current-direction / current-strength distribution and direction transitions | e.g. DOWN 10 | **16** valid pairs | `context/findings/market_movement_all.json` (`summary.current_direction[*].denominator=16`) | **reproducible now**, but the section must publish **16**, not 17, and state "1 missing previous day" |
| 8 | market_movement_layer | Scenario × prior-direction / × strength crosstabs | per-cell sessions | per-cell `denominator` (10 / 5 / 8 / 4 / 3 / 1) | same artifact (`scenario_by_current_direction`, `scenario_by_current_strength`) | **reproducible now** as *descriptive* only — several cells are n=1 |
| 9 | resistance_outcome | Resisted vs unresisted post-contest travel at 5/10/15 min | medians per cohort | `cohort_sizes` = 13 / 1 | `context/findings/resistance_outcome_all.json` | **needs work** — a 1-session cohort is not a cohort; `future_likelihood_eligible=false` is correct and must stay |

**Plain answers.**
- **Reproducible now:** shape scanner (agreement 8/17, distributions), length measurer (17/17,
  duration, surge split), phase classifier (17 leg records), Layer 2 movement (all cells, with
  denominator 16 and 1 missing previous day).
- **Needs work:** the whole `context/late_hour_*` family and `resistance_outcome` — one fix
  (population) unblocks all three.
- **Not worth reproducing:** `event_london_open_v1.py`, `_explore_shape.py`.

No number above was recomputed. Every figure is quoted from the artifact named in the row.

---

## 4. Duplication map (no edits proposed except where stated)

| Tool | Closest `shared/` module | Behavioural difference (one line) |
|---|---|---|
| `event_0950_1020_shape_scanner.py` | `shared/measurements.py` | measurements.py supplies net/path/range/efficiency primitives with **caller-owned** thresholds and **no** labels or windows; the scanner owns the 09:50–10:20 clock, its calibrated thresholds and the whole shape taxonomy. |
| `event_length_measurer.py` | `shared/measurements.py` (leg split ≈ `shared/zigzag.py`) | the measurer's event is a baseline-relative ≥15-tick run over ≥3 bars with a 10-tick settle rule for the second surge; `zigzag.py` segments by wick-suppressed reversal with caller thresholds and never uses a 09:00 baseline. |
| `event_phase_classifier.py` | `shared/event_phase.py` | event_phase decomposes **one** 11:00 event into four scale-free phases around a supplied clock; the classifier detects **many** legs across three candidate windows and suppresses MIDDLE by priority. |
| `event_london_open_v1.py` | `shared/start_of_hour.py` | the stale copy searches the whole 08:45–09:15 window for the peak and has no `NO_PEAK` status; `start_of_hour.py` is clock-free, takes the anchor as a parameter and is what 07-09am now runs. |
| `_explore_shape.py` | `shared/measurements.py` | hardcoded date tuple + six fixed sub-windows, module-level execution, stdout only; measurements.py has no clock, no IO and no population. |
| `context/late_hour_cli.py` | `shared/measurements.py` | the CLI owns the 10:15–11:15 window table, the V/reverse-V scan, the 3-condition contest proxy and both volume baselines — none of which exist in measurements.py. |
| `context/late_hour_core.py` | `shared/measurements.py` + `shared/volume.py` | core declares 8 named late-hour windows and a contest proxy; `volume.py` only groups bars into caller-declared regimes and builds baselines — it has no shape or contest logic. |
| `context/market_movement_layer.py` | `shared/trend.py` | trend.py classifies one hour's direction/magnitude band clock-free; Layer 2 compares the **current vs previous-day same-time** path and joins to frozen scanner labels (a cross-day join, not a trend read). |
| `context/resistance_outcome.py` | `shared/consumption.py` | consumption measures adverse excursion after the 11:00 event peak as a % of that event's own move; resistance_outcome compares two cohorts' forward travel at 5/10/15 min after a 10:54 anchor. |

**Explicit non-merge note.** `event_phase_classifier.py` is documented in `run_section.py:20-22`
as a **LEG detector, not an anchor detector**, and is therefore **NOT superseded** by
`shared/start_of_hour.py` (verified 2026-09-30; also `docs/EVENT_INVENTORY.md:74-76`). Do not
propose merging it.

**Stale-document discrepancy — report only, no `shared/` edit.**
`docs/SECTION_ORG_ASSESSMENT.md` still claims `shared/event_phase.py` "hardcodes the 11:00
event". That is no longer true. Evidence:
- `shared/event_phase.py:43` — `class PhaseWindows:` ("The phase windows in minutes-of-day UTC, as data instead of literals").
- `shared/event_phase.py:108` — signature `..., windows: PhaseWindows = DEFAULT_WINDOWS)`.
- `shared/event_phase.py:111` — docstring: "`windows` defaults to the published 11:00 clock; pass a shifted …".
- `09-10am_open/tools/phase_decompose.py:120` — already passes a shifted window (`windows=NINE_AM_WINDOWS`).
- `shared/tests/test_event_phase.py:80` — `def test_default_windows_match_the_11_00_constants()`.

`shared/` was **not** modified. The assessment file should be corrected in a separate doc pass.

---

## 5. Planning artifacts — every actionable item, and the action taken

### 5.1 `docs/EVENT_INVENTORY.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| A1 | §3 `RUN_COUNTER` owner is `event_leg_segmenter.py` | **NOT DONE** | `docs/EVENT_INVENTORY.md:63` names it; `ls` shows `ABSENT event_leg_segmenter.py` in `10-11am_open` **and** `ABSENT` in `09-10am_open`. The real owner is `event_phase_classifier.py`. |
| A2 | Meets SECTION_TEMPLATE §3 (3 required docs) | **PARTIAL** | `docs/EVENT_INVENTORY.md` exists; `README.md` **ABSENT**; `docs/FEATURE_MATRIX.md` **ABSENT** (both checked with `ls`). |
| A3 | §6.2 figures (7/17 UP, HELD 5 / PARTIAL 9 / FULL 3) | **UNVERIFIABLE** | Those come from the shared core's cross-section report, which this section does not own and this audit did not run. Left as stated, not re-derived. |

**Action: KEEP** (never-delete list; and A1/A2 are open).

### 5.2 `docs/PLAN.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| B1 | Decide rename (in place vs own names) for the three frozen copies (`docs/PLAN.md:49-53`) | **NOT DONE** | files still carry old names: `ls` shows `event_phase_classifier.py`, `event_length_measurer.py`, `event_london_open_v1.py`. |
| B2 | `default scripts/` staging folder is redundant and can be removed (`:69-72`) | **DONE** | `ls -d "default scripts"` → `ABSENT 'default scripts'`; `ls -d ../"default scripts"` → `ABSENT ../default scripts`. The redundant folder no longer exists. |
| B3 | Development sequence 1–4: coverage query, focused tests, pilot, all-date JSON+MD (`:143-146`) | **DONE** | `context/tests/test_late_hour_core.py`, `test_late_hour_cli.py` exist; `context/findings/late_hour_movement_all.json` exists. |
| B4 | Sequence 5: cross-tab volume clusters against price structure and prior trend (`:147`) | **PARTIAL** | `market_movement_all.json` has `scenario_by_current_direction` / `_strength`; no artifact crosstabs **volume clusters** against structure. |
| B5 | Sequence 6: freeze the measurement layer (`:148`) | **DONE** | `docs/STATUS.md:5` "frozen and verified"; `docs/PLAN.md:13-14`. |
| B6 | Sequence 7: ≥30 valid sessions before precision/recall (`:149`, also `:98`, `:174`) | **NOT DONE** | population is 17 (`findings/aggregate_event_data.json total_sessions=17`). |
| B7 | Hypotheses 1–8 measured, not concluded (`:35-42`) | **PARTIAL** | volume half measured (`docs/PLAN.md:104-114`); shape/outcome half only partly (`10-11am_event_evidence.md:179-189`). |
| B8 | No predictive claim from n=17 (`:98`, `:174`) | **DONE** | `resistance_outcome_all.json future_likelihood_eligible=false` with a stated reason. |

**Action: KEEP** (B1/B4/B6/B7 open).

### 5.3 `docs/STATUS.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| C1 | #1 keep baseline + MVP frozen, no tuning | **DONE** | `docs/STATUS.md:5`; no threshold drift found in the three stage tools. |
| C2 | #2 build the resistance-outcome study | **DONE** | `context/resistance_outcome.py:205-212`; `context/findings/resistance_outcome_all.json` exists. |
| C3 | #3 run it against all available late-hour sessions, inspect cohorts | **PARTIAL** | ran, but on 14 sessions: `cohort_sizes {UNRESISTED:13, RESISTED:1}`; `late_hour_cli.py:27-28` is the stale range. |
| C4 | #4 keep the sample descriptive; 17 sessions, no future-likelihood language | **PARTIAL** | the language guard is honoured (`future_likelihood_eligible=false`) but the artifact behind it measured 14, not 17. |
| C5 | #5 later build a separate market-tempo module | **NOT DONE** | `ls` → `ABSENT context/market_tempo.py`. |
| C6 | #6 do not start a unified orchestrator here | **DONE** | no `pipelines/`, `renderers/`, `tools/` or `tests/` created; `run_section.py` remains the only entrypoint. |
| C7 | Historical V1 steps 1–4 (`:80-83`) | **DONE** | `findings/shape_0950_1020_1min_all.json` + `_15sec_2026-08-10.json` + `_both_all.json` exist; `docs/STATUS.md:22-27`. |
| C8 | Historical V1 step 5 "compare the proposed grammar with simpler reframes" (`:84`) | **UNVERIFIABLE** | no artifact or note records such a comparison. |
| C9 | Historical V1 step 6 "update the evidence notebook only after verified results" (`:85`) | **UNVERIFIABLE** | cannot be proven from files. |

**Action: KEEP** (C3/C4/C5/C8/C9 open).

### 5.4 `LATE_HOUR_ROADMAP.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| D1 | Step 1 roadmap + contracts | **DONE** | `LATE_HOUR_ROADMAP.md:97-101` ("**Done:** yes"). |
| D2 | Step 2 core metrics + failing tests | **DONE** | `context/tests/test_late_hour_core.py` exists. |
| D3 | Step 3 shape + contest measurements | **DONE** | `context/late_hour_core.py:16-25` `contest (10:48,10:55)` + V/reverse-V scan. |
| D4 | Step 4 DB CLI + compact reports | **DONE** | `context/late_hour_cli.py:138-145`; `write_outputs` used at `:170`. |
| D5 | Step 5 all-date run + evidence review | **PARTIAL** | artifact exists but `sessions` = 14; "inspect representative V/reverse-V/contested sessions" has no recorded output. |
| D6 | A1–A4 resistance-outcome study (`:133-136`) | **DONE** | `context/resistance_outcome.py` + its `_all.json`. |
| D7 | A5 ≥30 valid sessions before recurrent-event language (`:137`) | **NOT DONE** | 17 sessions. |
| D8 | B1 create `market_tempo.py` (`:141`) | **NOT DONE** | `ABSENT`. |
| D9 | B2–B5 market-tempo measurements (`:142-145`) | **NOT DONE** | depends on B1. |
| D10 | C1–C3 calibration review / log / split (`:149-151`) | **PARTIAL** | no threshold-change log found; no calibration/evaluation split recorded. |
| D11 | C4–C5 precision/recall + out-of-sample (`:152-153`) | **NOT DONE** | gated on D7. |
| D12 | D unified orchestrator (`:155-161`) | **NOT DONE (intentional)** | explicitly excluded; `run_section.py` is the only entrypoint. |

**Action: KEEP** (D5/D7/D8/D9/D10/D11 open).

### 5.5 `description.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| E1 | Replace 08:45–09:15 scan window and 09:00 anchor (`:29`) | **NOT DONE** | `event_london_open_v1.py` still 09:00 and is SUPERSEDED (`:1`). |
| E2 | Decide the 10:00–10:10 early-context anchor (`:30`) | **NOT DONE** | no decision recorded anywhere in the section. |
| E3 | Recheck resolution thresholds against NQ 10–11 (`:31`) | **NOT DONE** | no threshold table for 10–11 exists. |
| E4 | Population fix to `shared/population.py` (`:32`) | **DONE** | `event_length_measurer.py:30`, `event_phase_classifier.py:42`; `shared/tests/test_population.py`. (Does **not** cover `context/`, see C3.) |
| E5 | Replace 08:45–10:00 scan range and EVENT_* buckets (`:50`) | **NOT DONE** | `findings/aggregate_phase.json rules.windows` still `EVENT_1 09:00-09:24 / EVENT_2 09:25-09:59 / MIDDLE 09:10-09:40`. |
| E6 | Define new labels after inspecting 10–11 leg distributions (`:51`) | **NOT DONE** | no 10–11 leg distribution artifact. |
| E7 | Revalidate 20-tick / 3-bar / 3-opposite-bar / 15-pt thresholds (`:52`) | **NOT DONE** | no revalidation artifact. |
| E8 | Keep the full-range-first rule (`:53`) | **DONE** | implemented as written; `event_phase_classifier.py:1-25` scans the whole range before bucketing. |
| E9 | Length-measurer adaptation items (`:69-72`) | **NOT DONE** | `EVENT_INVENTORY.md:61` still documents 09:00→10:00; `aggregate_event_data.json` carries the same window. |
| E10 | Pilot sequence (`:99-103`) | **PARTIAL** | scanner pilot done (`docs/STATUS.md:21-27`); "adapt the three copied cores in one coherent pass" not done (E1/E5/E9 all open). |

**Action: KEEP** (E1/E2/E3/E5/E6/E7/E9 open).

### 5.6 `10-11am_event_evidence.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| F1 | Candidate hypotheses to test (`:118-122`) | **PARTIAL** | volume half is measured (`:179-189` lists per-date spikes); direction-change and shifted-boundary hypotheses are not tested by any artifact. |
| F2 | Promotion criteria: ≥30 sessions, ≥40% precision/recall, failures in the denominator (`:108-112`) | **NOT DONE** | 17 sessions; `resistance_outcome_all.json eligibility_reason` says the gates are not met. |
| F3 | Observation schema (`:85-93`: coverage, pre-event context, ambiguities, definition version) | **UNVERIFIABLE** | no artifact in `findings/` or `context/findings/` carries those field names. |

**Action: KEEP** (F1/F2/F3 open).

### 5.7 `docs/SHAPE_SCANNER_OVERVIEW.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| G1 | Actionable items (TODO/checkbox/next-step) | **none present** | it is a definition document, not a plan: no `[ ]`, `TODO`, "next step" or numbered requirement in the file. |
| G2 | Factual defect: "Average bar volume after the core: `09:20–10:25`" (`:192`) | **NOT DONE** | context window is 09:45–10:25 (`event_0950_1020_shape_scanner.py:39-40`), so the label should read `10:20–10:25`. Report-only; not edited. |

**Action: KEEP.** Zero actionable items is not "every item proven DONE", and the file is the
authoritative shape definition linked from `docs/EVENT_INVENTORY.md:143`. Deleting it would
break the inventory's Related table.

### 5.8 `.shape_scanner_overview_source.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| H1 | Is it a duplicate of `SHAPE_SCANNER_OVERVIEW.md`? | **DUPLICATE** | `diff -w` → `IDENTICAL_MODULO_WHITESPACE`; both are 297 lines; the only raw differences are trailing whitespace (raw `diff` = 596 lines = 2×298 changed lines, file sizes 15 427 vs 15 724 bytes). |

**Action: MOVE to `.retired/`** with a `YYYYMMDD_HHMMSS_` prefix. Never deleted.

### 5.9 Actions taken (summary)

| Artifact | Action | Reason |
|---|---|---|
| `docs/EVENT_INVENTORY.md` | **KEEP** | never-delete; A1/A2 open |
| `PLAN.md` | **KEEP** | B1/B4/B6/B7 open |
| `STATUS.md` | **KEEP** | C3/C4/C5/C8/C9 open |
| `LATE_HOUR_ROADMAP.md` | **KEEP** | D5/D7/D8/D9/D10/D11 open |
| `description.md` | **KEEP** | E1/E2/E3/E5/E6/E7/E9 open |
| `10-11am_event_evidence.md` | **KEEP** | F1/F2/F3 open |
| `SHAPE_SCANNER_OVERVIEW.md` | **KEEP** | reference doc, one factual defect (G2) |
| `.shape_scanner_overview_source.md` | **MOVED → `.retired/20261109_135938_shape_scanner_overview_source.md`** | exact duplicate (H1); `mv` executed, original path now absent |

**Deleted: nothing.** No planning artifact has every actionable item proven DONE, so the
correct answer under the P5 rule is "delete nothing". That is a result, not a failure.

---

## 6. BOX contribution

**Finding: no BOX-flag event logic exists in `10-11am_open`. Contribution = no contribution.**

Evidence:
1. `grep -rni "box" --include=*.py .` over `10-11am_open` returns **no `.py` hit** (only
   markdown prose). Neither `event_london_open_v1.py` nor
   `.retired/20260930_150523_event_london_open_v1.py` contains box logic; the two files differ
   (`cmp` → DIFFERENT) but the difference is not a BOX detector.
2. `09-10am_open/docs/BOX_FLAG_VARIANTS.md` (census section, "Non-implementations found by the
   same grep") states verbatim: "`10-11am_open/`, `07-09am_open/` — no BOX/FLAG detector at all."
3. The two prose mentions are **not** flag logic:
   - `docs/SHAPE_SCANNER_OVERVIEW.md:90` / `.shape_scanner_overview_source.md:90` — `CONSOLIDATION`
     is described as "Bounded chop or box", i.e. a *label* for a consolidation shape.
   - `description.md:81` — `event_box_pattern_scanner.py` is listed under "**Deliberately not
     copied**", with its band-height rollback defect called out.

Because there is no logic to diff, the requested variant table is empty and the comparison
against `09-10am_open/tools/event_box_pattern_scanner.py` and
`09-10am_open/docs/BOX_FLAG_VARIANTS.md` stops here. Any future BOX work in this section should
start from `shared/structure.py::detect_boxes` (correct band-break termination, currently
unwired) rather than from the 09–10am parked scanner.

---

## 7. Decisions needed by the human

1. **Fix the `context/` population and re-run.** `context/late_hour_cli.py:27-28` still carries
   `DATE_START 2026-07-30 / DATE_STOP 2026-08-22`, which produced a 14-session artifact
   (`late_hour_movement_all.json sessions=14`, `cohort_sizes 13/1`). *Recommendation:* make it
   import `shared/population.usable_sessions` and re-run in Phase 1; until then, publish no
   late-hour or resistance numbers.
2. **Write the two missing required documents.** `README.md` and `docs/FEATURE_MATRIX.md` are
   absent, so the section fails `SECTION_TEMPLATE.md:8-14`. *Recommendation:* yes, Phase 1 —
   this audit plus `docs/EVENT_INVENTORY.md` already supply most of the content.
3. **Correct `docs/EVENT_INVENTORY.md:63`.** It names `event_leg_segmenter.py` as the
   `RUN_COUNTER` owner; that file exists nowhere. *Recommendation:* change the owner to
   `event_phase_classifier.py` (doc-only edit, no code).
4. **Wire the side tools into `run_section.py`?** Only `late_hour_cli.py` is a candidate.
   *Recommendation:* add it as a fourth stage **after** decision 1, so `--check` can guard its
   evidence; leave `market_movement_layer.py` and `resistance_outcome.py` standalone (they are
   derived studies, not detectors).
5. **What to do with the seven KEEP planning files.** *Recommendation:* retire
   `PLAN.md` / `STATUS.md` / `LATE_HOUR_ROADMAP.md` to `.retired/` once Phase 1 closes their
   open items; keep `description.md` and `10-11am_event_evidence.md` as provenance (they record
   why the copies exist).
6. **Rename the frozen copies to match 09–10am (`docs/PLAN.md:49-53`)?** *Recommendation:* **no.**
   `run_section.py`'s stage names (`length` / `phase` / `shapes`) already decouple the CLI from
   filenames, and renaming would invalidate the byte-level provenance in `description.md:88-94`.
