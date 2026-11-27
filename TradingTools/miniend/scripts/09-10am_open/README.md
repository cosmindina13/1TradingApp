# 09–10am Open — Event Evidence Section

**Status: AS-BUILT | as-of 2026-11-27**

Detects and measures recurring market structure in the **09:00–10:00 UTC** window on
NQ. **All times UTC.** Prices in POINTS / thresholds in TICKS unless noted. Population:
**20 candidate dates, 17 usable sessions** — 2026-07-31 / 08-05 / 08-11 are
overnight-rollover days with **no intraday session** (excluded, never called missing).

**Evidence authority:** per-date family payloads in
`global_processed.duckdb` → `section_findings` (`section_id='09-10am_open'`);
section-wide aggregates and context live in `findings/`. Every report is a generated
projection — never hand-edited.

## Read in this order

1. **this file** — what exists, how to run it, which report to open.
2. `docs/REPORT_INDEX.md` — every generated report, the question it answers, its
   evidence source, and its regenerate command.
3. `../docs/SHARED_DATA_SCHEMA.md` — the cross-section result envelope, coverage
   block, provenance, and report-builder rules.

Historical design/audit docs were moved to `../docs/archive/09-10am/` on 2026-11-27
(they are history, not current instructions).

---

## The one command

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

"$P" run_section.py                        # full chain: build + context + outcomes + render + check
"$P" run_section.py --all                  # explicit alias of the line above
"$P" run_section.py --check                # verify only, exit 2 on drift
"$P" run_section.py --reports-only         # re-render from existing evidence, no rescan
"$P" run_section.py --only volume_context  # one stage: build | volume_context | outcomes
"$P" run_section.py --date 2026-08-10      # READ-ONLY single session, writes nothing
```

`run_section.py` is the **only** chain entrypoint. `--date` is a **read**: every stage
is cross-session, so a one-date rebuild would replace the denominator with n=1.
`--skip-check` skips the post-run check.

## Reports

| File | Contents |
|---|---|
| `reports/09-10am.md` | 11 chapters, rendered by `renderers/compose_report.py` |
| `reports/09-10am_spike_measurements.md` | separate spike-measurements report, rebuilt by `pipelines/spike_measurements.py` then `renderers/render_spike_measurements.py` (NOT part of `run_section.py`) |

**This section produces NO html.** The two legacy pages (the browser entry page and the
chart-only page) were **deleted 2026-11-27**, together with the `_prev/` copy and all
four writers: `render_report_html.py`, `build_0910_chart.py`, `build_section_chart.py`,
`report_parser.py`. The chart is the global page:
`charttools/pages/spike_chart.html?section=09-10am_open`, fed by
`../charttools/sections/09-10am_open/0910_chart_payload.json` from
`../charttools/sections/09-10am_open/build_0910_payload.py`.

Never hand-edit any of them. `docs/REPORT_INDEX.md` is the authoritative row-by-row
index, including the four `shared_*` reports.

## Data families and storage

The section's per-date evidence is stored as **one `section_findings` row per
`(section_id='09-10am_open', tool=<family>, session_date)`**, with the full family
payload nested in the row's `payload` column. `source_tool` and `tool_version` are set
explicitly by `core/store.py`. The per-date `event_data/normalized/<family>/<date>.json`
tree no longer exists.

| family (`tool`) | what it measures | producer |
|---|---|---|
| `0900_0910` | 09:00–09:10 opening shape — **RETIRED 2026-11-26**, superseded by `../shared/opening_shape.py`; historical records remain readable in `section_findings` | `../shared/opening_shape.py` (was `.retired/retired_event_0900_0910_patterns.py`) |
| `0915_1000` | 09:15–10:00 chop/trend labels `W1`–`W9`, `A_TREND_CONTINUATION` … `D_REVERSAL` | `tools/event_0915_1000_patterns.py` |
| `0919_drop` | the 09:19 drop, narrow-absorption vs wide-initiative, aftermath | `tools/event_0919_drop_scanner.py` |
| `box_flag` | box → flag → resolution geometry after the open | **historical only** — producer retired 2026-11-18 (`.retired/20261118_event_box_pattern_scanner.py`); the 20 stored rows are not regenerated |
| `event_length` | event duration / sustained-leg measurements | `tools/legs.py` |
| `london_open` | London-open peak 08:45–09:15 and sell scan to 09:35 on 15-second bars | `tools/event_london_opening.py` |
| `outcomes` | consumption / resolution / give-back (`miniend.outcomes_0910/1`) | `pipelines/outcomes.py` |
| `phase` | session phase decomposed into legs (trend vs balance) | `tools/legs.py`, `tools/phase_decompose.py` |

**`normalized_15s` is not a separate tool.** It is the 15-second slice of the same
`event_london_opening` engine run and is nested inside the `london_open` payload — one
run produces both families, so it never gets a ninth `tool` value.

**Section-wide context files stay in `findings/`** (they are not per-date, so they are
not `section_findings` rows):

- `findings/context_diagnostics.json` — prior-day association diagnostics from
  `pipelines/volume_context.py` (keys exactly `schema`, `prior_day_associations`,
  `association_table`, `association_spearman`, `limitations`).
- `findings/context_buffer.json` — optional 08:45–10:15 read-only context buffer from
  `pipelines/build_context_buffer.py` (never feeds a detector or a rate).

Cross-day aggregate evidence also stays in `findings/`
(`outcomes_0910.json`, `spike_measurements_0910.json`), matching 07-09am's rule that
aggregates remain files while the per-date family tree moves into the DB. The full
list of what stayed local and why is in `docs/REPORT_INDEX.md`.

## Modules (quick map)

**Detectors:** `tools/event_0915_1000_patterns.py`, `tools/event_0919_drop_scanner.py`,
`tools/event_london_opening.py`.
The 09:00–09:10 shape + resistance/flow detector was **promoted** out of this
section: it now lives in `../shared/opening_shape.py` and is published for all
eight anchors in `../07-09am_open/reports/report_start_of_hour.md` §2b. The
section-local copy is retired at `.retired/retired_event_0900_0910_patterns.py`.

**Additive evidence adapters:** `tools/consumption_0910.py`, `tools/phase_decompose.py`.

**Structure analyzer:** `tools/legs.py` (two caller-owned threshold sets).

**Build / render:** `pipelines/build_event_data.py`, `pipelines/volume_context.py`,
`pipelines/outcomes.py`, `pipelines/build_context_buffer.py` (optional),
`pipelines/spike_measurements.py` (standalone), `renderers/compose_report.py`,
`renderers/render_spike_measurements.py`, `chart/render_report_html.py` (legacy HTML).

## Storage contract

- **Authority:** `section_findings` rows for the eight families, plus the section-wide
  `findings/*.json` aggregates and context files listed above.
- **Generated output:** the reports. There is no `event_data/` mirror.
- **Rollback:** re-run `run_section.py` from the unchanged detectors; a family row is
  replaced per `(section_id, tool, session_date)`.

## Current calibration (verified)

- 17 usable sessions of 20 candidates.
- **Confirmed 09:00 surge-and-fade: 11/17 (64.7%)** — post-open peak followed by a
  terminating sell scan.
- A peak is not an event — every complete session has a highest point after 09:00.
- Sell re-target window **09:35**; sell gate = trailing 10-bar baseline, 1.5× range
  AND 2.0× volume.
- `2026-08-20` is an unfinished fade, not a rejection. n=17 descriptive only.

## Rules

- `shared/` modules must take every window as a **REQUIRED keyword argument** — a
  default clock is how one section measures another section's hour.
- A parse-vs-recompute check must return **n/a**, never `True`, on zero parsed rows.

## Verification

```bash
"$P" -m pytest tests/ -q
"$P" run_section.py --check
```

pytest = 30 tests in 5 files; `--check` validates coverage, the 250% sell cap,
`end_reason`, report freshness and the 11-chapter report.
