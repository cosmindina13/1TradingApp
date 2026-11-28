# miniend/scripts Research Entry Point

This folder is the active miniend event-research tree. Raw market data remains in the canonical DuckDB stores; normalized results and derived features are separate artifacts.

## Two different jobs, two different files

| You are | Read |
|---|---|
| **trading a live session**, or asked about the live chart | ⚠️ **`PRODUCTION_BRIEFING.md`** — the map of sections, reports, identifiers, and what is *not* tracked. Start here. |
| **running a replay prediction session** (locked clock, scoring your calls) | ⚠️ **`REPLAY_PREDICTION_PROTOCOL.md`** — the locked-clock rules, the scoring scale, and the bar for proposing a new filter. |
| **building or changing code** | this file, below |

**`PRODUCTION_BRIEFING.md` is the one to load before a production session.** It
also carries the method for answering a chart question: which report to
consult, and the falsification order (direction first — if a report disagrees
with the chart, the detection is wrong, not the threshold).

## Read in this order (building)

1. **Building anything new?** `docs/SCANNER_INDUCTION_GUIDE.md` — the method, the
   finished section structure, and the pre-merge checklist.
2. `docs/INVENTORY.md` and `docs/FEATURE_MATRIX.md` — what already exists, what is
   reusable, and what belongs to which section. Check these before writing code.
3. `docs/GLOBAL_FEATURES.md` — 30-minute feature/baseline architecture.
4. `docs/RESULT_CONTRACT.md` and `contract_validator.py` — normalized output contract.
5. For a market section, read its `README.md` (how to run it) plus source/tests. A
   `PLAN.md` exists only while a section is under active development.

`docs/MANIFEST.json` is generated — regenerate it with `tools/build_manifest.py`
after adding or removing modules. Do not hand-edit it.

The former root `ROADMAP.md` and `IMPLEMENTATION_PLAN.md` were retired at this checkpoint because the current state is now maintained in `docs/` and section-specific plans.

## Folder ownership

- `07-09am_open/` — frozen 7–8am baseline, descriptive 8–9am study, normalization adapter.
- `09-10am_open/` — **active and self-maintaining.** See its `README.md`; run with one command.
- `10-11am_open/` — frozen shape/movement baselines, completed late-hour study, and separate resistance-outcome study.
- `11-12am_open/` — initial evidence. Built entirely on `shared/structure.py`; see its `README.md` and `KNOWN_ISSUES.md`.
- `shared/` — global 30-minute windows, measurements, coverage, and read helpers. No event thresholds or labels.
- `tools/` — derived-feature, baseline, diagnostic, and manifest writers.
- `tests/` — shared, feature-table, query, baseline, manifest, and contract tests.
- `orchestrator/` — control-layer coordination only.
- `findings/` — generated study evidence, not source authority.
- `shared_features/news_sentiment/` — **the news app.** "run the news app" / "news
  tools" / "store news data" all mean this folder. `python run_daily.py` (today, 6
  platforms) → `REPORT.md` + `news_sentiment.duckdb`; `run_historical.py --date
  YYYY-MM-DD` for the 2 backfillable platforms. Its own `README.md` is the run
  contract; see `architecture/INSTRUCTIONS.md` §C3.
- ~~`30min_map_prototype/`~~ — **RETIRED 2026-11-22**, superseded by `shared_features/`. A three-axis
  30-minute grader (`DIR`/`ACT`/`POS`, per-clock-block leave-one-day-out
  calibration) plus an all-sessions baseline. It is a **ruler for
  "is today ordinary", not a signal**: the tempo hypothesis is still
  unsupported, and the 08:00 internal sign-flip rate (76%) has no null
  behind it yet. **No section may cite it** until a claim built on it
  survives a null model. Its own `README.md` is the authority; see
  `docs/SECTION_FILE_STRUCTURE.md` §6.

## Building a new section — reuse first, don't repeat

Before writing any analyzer, work down this list. `default scripts/` was deleted
precisely because duplicate copies of working code are not a registry.

1. **Read `docs/FEATURE_MATRIX.md`.** It classifies every known feature as
   `GLOBAL_PRIMITIVE` (reusable everywhere), `GENERAL_EVENT_MEASUREMENT`
   (reusable when you supply the window), or `EVENT_SPECIFIC` /
   `TIMEFRAME_SPECIFIC` (belongs to one section — copy it deliberately).
2. **Import from `shared/`.** These exist, are tested, and are cross-section owned:

   | Module | Provides |
   |---|---|
   | `shared/coverage.py` | `expected_timestamps()`, `coverage()` — bar-coverage math |
   | `shared/measurements.py` | `segment_metrics()` (net/range), `ticks_to_points()`, `points_to_ticks()` |
   | `shared/query_market_features_30m.py` | `query_feature_rows()`, `query_prior_session_rows()` — `market_features_30m` only (`resolve_period`/`query_period_rows` deleted 2026-11-17, zero callers) |
   | ~~`shared/volume.py`~~ | `session_regime_metrics()`, `build_prior_session_baselines()`, `score_session_against_prior_baseline()` |

   `shared/` holds **no event thresholds and no labels**. If your feature needs a
   threshold or a fixed clock window, that is `EVENT_SPECIFIC` — it stays in your
   section.
3. **Reuse an existing analyzer** where the feature matrix already lists one for
   your window. `event_leg_segmenter`, `event_directional_run_counter`,
   `event_london_opening`, and the surge normalizer (`normalize_surge`, now in
   `shared/measurements.py`) are the most reusable cores built so far. (Its former
   home — the root-level `utility_price_normalizer`, later ~~`shared/price_normalizer.py`~~
   — was retired 2026-11-17; the math moved verbatim into `shared/measurements.py`.)
4. **Only then write new code**, and register it in `docs/INVENTORY.md` and
   `docs/FEATURE_MATRIX.md` with its classification.

For a runnable example of the finished pattern, read `09-10am_open/README.md`:
one `run_section.py`, JSON as authority, Markdown generated, and a `--check` that
fails loudly on drift.

## Current global feature decision

The global default is 30 minutes, covering `06:00–13:30 UTC`. One-hour regimes are parent context. The verified derived tables are:

```text
market_features_30m          feature version market_features_30m/1
market_regime_baselines_30m  baseline version market_regime_baselines_30m/1
```

Both live in:

```text
E:/1TradingApp/TradingTools/data/replaydata.duckdb
```

## Running the 09–10am section

`09-10am_open/` has a single entry point. It rebuilds every available day,
regenerates both reports at the section root, and then verifies the reports
match the evidence — a non-zero exit means the outputs drifted and must not be
trusted.

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open
"E:/1TradingApp/.venv/Scripts/python.exe" run_section.py
```

| Flag | Effect |
|---|---|
| *(none)* | full rebuild + both reports + consistency check |
| `--date YYYY-MM-DD` | rebuild a single session |
| `--reports-only` | re-render reports from existing JSON (no market rescan) |
| `--check` | verify only; writes nothing, exits `2` on drift |

Outputs, both at the section root for discoverability:

- `report_09am_30days_part1.md` — every module's evidence
- `report_09am_30days_part2.md` — the three secondary analyzers in detail

See `09-10am_open/README.md` for the module inventory, calibration constants, and
interpretation limits.

Storage contract: per-date family payloads in `global_processed.duckdb` →
`section_findings` (`section_id='09-10am_open'`), plus section-wide aggregates in
`09-10am_open/findings/`, are the **authority**. Markdown is generated output and must
never be hand-edited. See `docs/SHARED_DATA_SCHEMA.md`.
Do not invoke `build_event_data.py` or the `compose_*_report.py` stages directly —
that separation is what previously allowed the reports to go stale.

## Hard boundaries

- Use the project venv: `E:/1TradingApp/.venv/Scripts/python.exe`.
- Use UTC and half-open `[start, end)` windows.
- Raw `bars_1min` and `bars_15sec` are authoritative and are not modified by feature builders.
- Event thresholds, fixed windows, and labels remain in event analyzers.
- Event-specific adapters produce `miniend.result/1.0`; they do not rewrite source findings.
- Causal comparisons use prior sessions only.
- Do not regenerate per-stage JSON and Markdown for every run; JSON is the machine result, Markdown is an optional report.
- Do not commit generated databases, caches, or credentials.

## Next task

`09-10am_open/` is **closed and self-verifying**. Remaining work is the 10–11am
section, which is frozen pending a decision on its pre-rename module names (see
`10-11am_open/PLAN.md`, "Known follow-up"). No code changes are pending anywhere.

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/price_normalizer.py` | never existed in any commit |
| `shared/volume.py` | retired in `c77d549` (2026-11-19) |
