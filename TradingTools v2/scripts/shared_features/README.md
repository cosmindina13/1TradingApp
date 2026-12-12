# `shared_features/` — the 30-minute feature product

One measurer, one schema, many readers. Everything a section needs to know about a
30-minute block is measured **once**, here, into one table with one version id; sections
render from that table instead of re-deriving numbers from bars.

**This folder is a product, not a section.** It claims no window, owns no
`section.meta.json`, and no section may cite it until a claim beats the null.

**Status 2026-11-22: shipped and green.** `orchestrator/run_all.py` 7/7, 75 tests pass,
`run_section.py --check` exit 0, report↔DB parity 303/303 numbers reproduced.

> Durable rules and *why*: [`DECISIONS.md`](./DECISIONS.md).
> Full historical record (10-WP plan, package notes, dispatch log):
> [`.retired/20261122_PLAN_30m_merge.md`](./.retired/20261122_PLAN_30m_merge.md).

## The module matrix

| module | answers | key functions | inputs | outputs |
|---|---|---|---|---|
| `features.py` | what did this 30m block do | `build_features`, `build_all` | `bars_1min` | → `market_features/2` |
| `grading.py` | was that ordinary | `grade_rows`, `grade_dir`/`grade_act`/`grade_pos`, `ruler`, `population_ruler` | rows + population | `dir/act/pos_grade`, `*_ratio`, `ruler_days` → `market_grades` |
| `nulls.py` | does it beat chance | `rotate_by_day_null` | direction sequences | `null_median_pct`, `null_p95_pct` → `market_nulls` |
| `transitions.py` | what happened between blocks | `transition`, `transition_counts` | grade pairs | 6-category counts → `market_transitions` |
| `coverage.py` | are the bars complete | `measure`, `gate`, `main --check` | window list | `section_findings`, exit 0/2 |
| `migrate.py` | stage dispatcher | `main` | — | table writers (grades / nulls / transitions / subs) |
| `run_section.py` | run/check all of it | `main` | — | exit 0 / 2 |
| `renderers/render_market_view.py` | the published view | `main` | `market_*` tables | `reports/market_view.md` |
| `renderers/render_baseline_view.py` | population reference | `main` | `market_features/2` | `reports/baseline_view.md` |

`build_features(conn, instrument, sections, interval, feature_version, *, start_min, end_min)`
— the `start_min`/`end_min` params let a caller ask for a sub-grid without a second measurer.

## The tables

| table | rows | note |
|---|---|---|
| `market_features` | 646 | 255 (`/2`) + 255 (`/1`) + 136 (`1h`) |
| `market_features_30m` | 255 | **view pinned to `/1`** |
| `market_grades` | 255 | `window_start_utc` + `feature_version` |
| `market_nulls` | 1 | `lag = 1`, full 10-column shape |
| `market_transitions` | 93 rows / **238 instances** | per session × category — **sum `count`, never count rows** |
| `market_features_sub` | 765 | 255 blocks × 3 sub-scores |
| `section_findings` | 414 | 255 with `section_id = 'shared_features'` |

All six writers are **idempotent**: two consecutive runs produce identical counts.

## The grid

15 sections, `07:00_07:30` → `14:00_14:30`, on **17 usable sessions** = **255 block-days**.
The 20 calendar days minus `07-31`, `08-05`, `08-11` — those three are overnight-rollover
days with no intraday session, **not missing data**. Coverage: 7650/7650 expected 1-minute
bars, 0 missing, 0 duplicate.

## The atom rule

`shared/measurements.segment_metrics` is the **only** measurement primitive. Nothing here
restates its arithmetic. `path_points` is Σ per-bar `high − low`, never close-to-close.
`summary_stats` rounds its mean to 2 decimals — publish **ratios** from an unrounded local
mean (see DECISIONS.md).

## How to run it

From `TradingTools/miniend/scripts/`:

```bash
python shared_features/run_section.py                  # build + render + check
python shared_features/run_section.py --check          # verify only, exit 2 on drift
python shared_features/run_section.py --reports-only   # re-render from existing evidence
python shared_features/run_section.py --only grades    # one stage: features|grades|coverage|nulls
python -m shared_features.coverage --check             # bars only: exit 0/2
```

All seven sections at once (the gate that actually executes stages):

```bash
python orchestrator/run_all.py                  # full rebuild — use this before claiming done
python orchestrator/run_all.py --check          # mtimes only; never runs main()
```

Report↔DB parity and session-close audit:

```bash
python tools/verify_report_numbers.py            # recomputes every printed number from DuckDB
python tools/close_audit.py --gates --delta      # 8-layer audit, delta-scoped
```

There is no `--section` flag any more: per-section views were folded into
`reports/market_view.md` §7 and `render_section_view.py` was deleted.

## Reading the reports

- `reports/market_view.md` — axes, population, per-block ruler, transitions, continuation,
  worked example, and **§7 the all-sections table** (one row per section, 255 block-days).
- `reports/baseline_view.md` — the population reference: ranking, grade distributions,
  points translation, raw distribution, outliers, internal shape.

Both are **output only**. Never hand-edit — regenerate.
