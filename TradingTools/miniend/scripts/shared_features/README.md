# `shared_features/` — the 30-minute feature product

One measurer, one schema, many readers. Everything the six sections need to know
about a 30-minute block is measured **once**, here, into one table with one
version id; sections render from the table instead of re-deriving numbers from
bars. This folder is the 30m feature product, not a section.

## The module matrix

| module | answers | key functions | inputs | outputs |
|---|---|---|---|---|
| `features.py` | what did this 30m block do | `build_features`, `build_all` | `bars_1min` | rows → `market_features/2` |
| `grading.py` | was that ordinary | `grade_rows`, `grade_dir`/`grade_act`/`grade_pos`, `ruler`, `population_ruler` | rows + population | `dir/act/pos_grade`, `*_ratio`, `ruler_days` |
| `nulls.py` | does it beat chance | `rotate_by_day_null` | direction sequences | `null_median_pct`, `null_p95_pct` |
| `transitions.py` | what happened between blocks | `transition`, `transition_counts` | grade pairs | 6-category counts |
| `coverage.py` | are the bars complete | `measure`, `gate`, `main --check` | window list | rows + exit 0/2 |
| `run_section.py` | run/check all of it | `main` | — | exit 0 / 2 |

Footnote — `coverage.py`: the coordinate atom is `shared.coverage.coverage()`;
`coverage.py` here **measures and gates** and does **not write**
`section_findings`. Writing those rows is the WP-4 `coverage` stage, whose DB
writer is WP-8 (it does not exist yet).

## The grid

15 windows, `07:00_07:30` → `14:00_14:30`, on **17 usable sessions** = **255
block-days**. The sessions are the 20 calendar days minus `07-31`, `08-05`,
`08-11` — those three are overnight-rollover days with no session, **not
missing data**. Coverage is 7650/7650 expected 1-minute bars, 0 missing, 0
duplicate.

## The version

`market_features/2` is the authority. `/1` (and `market_features_30m/1`) stay
**frozen** because `tools/build_market_feature_baselines.py` pins them. The two
are **not numerically comparable on `efficiency`**: `/2` is **signed** `net/range`;
`/1` was `|net|/range` — down-blocks flip sign, and that is correct, not drift
(PLAN §11 A).

## The atom rule

`shared/measurements.segment_metrics` is the **only** measurement primitive.
Nothing in this folder restates its arithmetic. `path_points` is Σ per-bar
`high − low`, never close-to-close.

## The link rule

Nothing in this folder is citable by a section until a claim **beats the null**
(`nulls.rotate_by_day_null`). The prototype firewall stays until WP-7.

## How to run it

From `TradingTools/miniend/scripts/`:

```bash
python shared_features/run_section.py                 # build + render + check
python shared_features/run_section.py --check         # verify only, exit 2 on drift
python shared_features/run_section.py --reports-only  # re-render from existing evidence
python -m shared_features.coverage --check            # bars only: exit 0/2
```

`--only <stage>` runs one stage (`features`, `grades`, `coverage`, `nulls`);
`--section <name>` renders one section's view through
`renderers/render_section_view.py`.

## Status — honest, today

WP-1 / WP-2 / WP-3 are **accepted** (255 rows, 17 days; 44 tests pass;
coverage 7650/7650). WP-4 is this runner and this README. **WP-5 renderers are
absent** and **WP-8 DB writers are absent**, so `--check` exits **2** today,
naming `owner WP-5` / `owner WP-8` reasons (`market_grades: table missing (owner
WP-8)`, `renderers/render_section_view.py: not implemented (owner WP-5)`,
`reports/market_view.md: missing`, …). That exit is the gate doing its job, not
drift. It becomes 0 only when the declared artifacts exist.
