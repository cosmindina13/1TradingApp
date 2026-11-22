# WP-2 notes — grading + nulls + transitions

**Run:** 2026-11-22 · **Authority:** `shared_features/PLAN.md` §3, §4 WP-2 ·
**Status:** done, `pytest shared_features/tests -q` exits 0.

## 1 · Provenance — every lifted function

Source paths are relative to `TradingTools/miniend/scripts/30min_map_prototype/`.
Line ranges are the **source** ranges at the time of the lift; the prototype
folder was read only and is byte-identical after this run (`git status` clean
for `30min_map_prototype/`).

| new symbol | source file:lines | change |
|---|---|---|
| `grading.RUNGS` | `scan_grade_scale.py:59-62` | verbatim (incl. the 1.5-not-2.0 comment) |
| `grading.ACT_RUNGS` | `scan_grade_scale.py:63-66` | verbatim |
| `grading.POS_RUNGS` | `scan_grade_scale.py:67-68` | verbatim |
| `grading.N_TRIALS` | `scan_grade_scale.py:70` | verbatim (`5000`) |
| `grading.SUB_MIN` | `scan_grade_scale.py:71-77` | verbatim (`10`) |
| `grading.MIN_BARS_PER_BLOCK` | `scan_grade_scale.py:78` | verbatim (`25`) |
| `grading.lbl` | `scan_grade_scale.py:81-82` | verbatim |
| `grading.grade_dir` | `scan_grade_scale.py:85-95` | verbatim |
| `grading.grade_act` | `scan_grade_scale.py:98-106` | verbatim |
| `grading.grade_pos` | `scan_grade_scale.py:109-129` | verbatim (docstring incl. the POS saturation bug) |
| `transitions.transition` | `scan_grade_scale.py:132-149` | verbatim (both probe-bug notes kept) |
| `transitions.transition_counts` | `scan_grade_scale.py:277-285` | re-shaped: inner loop extracted to a function, `pairs` kept as denominator, `note` added |
| `transitions.TRANSITION_NOTE` | `scan_grade_scale.py:382-386` (note) + `reports/grade_scale.md:134` (the duplicated line) | **corrected text** (one sentence, duplicated “So no p-value…” removed); prototype untouched |
| `grading.population_ruler` | `scan_grade_scale.py:212-223` (`ruler("__none__")`) | re-shaped: explicit `windows` argument, rows are feature dicts, `None` medians for an empty window |
| `grading.ruler` | `scan_grade_scale.py:212-219` (`ruler(exclude)`) | re-shaped: same leave-one-session median logic; compares `session_date` values as-is |
| `grading.grade_rows` | `scan_grade_scale.py:230-254` (session loop) | re-shaped into the `features.py` contract: `{(session_date, window_name): grade dict}`, leave-one-day-out per row |
| `grading.grade_spread` | `scan_grade_scale.py:320-326` | re-shaped: takes graded rows instead of the nested `sessions` dict; same `min`/`max`/`distinct` |
| `grading.saturation_problems` | `scan_grade_scale.py:320-326` (implicit) | **new** — list-of-problems helper for the guard |
| `grading.assert_axes_not_saturated` | — | **new** — the guard PLAN §4 WP-2 item 5 asked for |
| `nulls.rotate_by_day_null` | `scan_grade_scale.py:288-297` (observed) + `299-318` (null) | re-shaped into one function; same rotation, seed and percentile index |

Not lifted: `scan_30min_map.py:172-203` (`shift_null`) is a **different**
quantity (lag-k agreement over a 15-block grid). WP-2's null is the
`grade_scale` rotate-by-day null named in the plan; `shift_null` stays in the
prototype and is not duplicated here.

## 2 · Nothing retuned

- No rung value changed: `RUNGS = ((0.33, 1), (1.0, 2), (1.5, 3))`,
  `ACT_RUNGS = ((0.8, 1), (1.3, 2), (1.8, 3))`,
  `POS_RUNGS = ((0.75, 1), (2.0, 2), (4.0, 3))` — identical to the prototype.
- `N_TRIALS` is still **5000**, defined once in `grading.py` and imported by
  `nulls.py` (never redefined there).
- Null seed is still **11**; the percentile index is still
  `int(0.95 * len(rates))`; rotation is still `rng.randrange(1, size)` per
  session per trial, compared at the *same* index (`seq[i]` vs `rot[i]`), not
  at `i+1` — that is the prototype's algorithm, kept exactly.
- Zero denominators are `None` (“no denominator”), never `0.0`.

## 3 · The duplicated-sentence docstring bug

The published report printed the note as
“No p-value is published for this table. So no p-value is published for
this table..” (`reports/grade_scale.md:134`, emitted by
`render_grade_scale_report.py`; PLAN §4 WP-2 attributed it to
`scan_grade_scale.py`, whose own note is single-sentence). The corrected text
lives **only** in
`shared_features/transitions.py` (`TRANSITION_NOTE`):

> These pairs are NOT independent -- adjacent blocks share a day -- so no
> p-value is published for this table.

One sentence, one full stop. `30min_map_prototype/` was **not** edited; the
bug is recorded here, not fixed there.

## 4 · Cross-check vs `findings/grade_scale.json`

`population_ruler(rows, DEFAULT_WINDOWS_30M)` over the 255-row /2 population
vs `calibration_population_ruler` for the 12 windows shared with the prototype
(07:00 … 12:30). Tolerance was ≤ 0.01; observed max absolute difference is
**0.0000**.

| window | med_net (new) | med_net (ref) | Δ | med_range (new) | med_range (ref) | Δ |
|---|---|---|---|---|---|---|
| 07:00_07:30 | 15.50 | 15.50 | 0.00 | 56.00 | 56.00 | 0.00 |
| 07:30_08:00 | 24.25 | 24.25 | 0.00 | 44.25 | 44.25 | 0.00 |
| 08:00_08:30 | 25.25 | 25.25 | 0.00 | 59.75 | 59.75 | 0.00 |
| 08:30_09:00 | 21.00 | 21.00 | 0.00 | 48.25 | 48.25 | 0.00 |
| 09:00_09:30 | 32.00 | 32.00 | 0.00 | 65.75 | 65.75 | 0.00 |
| 09:30_10:00 | 19.00 | 19.00 | 0.00 | 43.00 | 43.00 | 0.00 |
| 10:00_10:30 | 23.50 | 23.50 | 0.00 | 56.50 | 56.50 | 0.00 |
| 10:30_11:00 | 17.50 | 17.50 | 0.00 | 48.25 | 48.25 | 0.00 |
| 11:00_11:30 | 12.75 | 12.75 | 0.00 | 48.00 | 48.00 | 0.00 |
| 11:30_12:00 | 21.00 | 21.00 | 0.00 | 42.75 | 42.75 | 0.00 |
| 12:00_12:30 | 18.25 | 18.25 | 0.00 | 69.75 | 69.75 | 0.00 |
| 12:30_13:00 | 17.75 | 17.75 | 0.00 | 69.00 | 69.00 | 0.00 |

The three windows new to /2 (13:00_13:30, 13:30_14:00, 14:00_14:30) have no
prototype reference; they measure 28.00/72.50, 32.50/71.00, 32.75/69.25.

## 5 · Saturation check on the full /2 population

`grade_spread` over all 255 graded rows:

```
dir  min -3  max  3  distinct 7
act  min  0  max  3  distinct 4
pos  min -3  max  3  distinct 7
ruler_days = 16 for every row
```

`assert_axes_not_saturated` passes (threshold: distinct must exceed 2). The
guard is pinned in `tests/test_grading.py` against a synthetic POS-like spread
with `distinct == 2` and one with `distinct == 1`.

## 6 · Leave-one-day-out contract

`grade_rows(rows, population)` builds one ruler per excluded session and
grades every row with the ruler computed from `population` **minus that row's
own session**. `ruler_days = len(distinct sessions in population) − 1` (16 on
the /2 population). Ratios are `None` and grades `0` when the median is
`<= 0`, matching `grade_dir`/`grade_act`/`grade_pos`. Keyed by
`(session_date, window_name)` with `session_date` left as the raw `date`,
which is the lookup `features._grade_fields()` performs first.

## 7 · Self-check (verbatim)

```
$ python -m pytest shared_features/tests -q
............................................                             [100%]
```

```
$ python -c "... build_features(..., population=rows) ..."
graded 255 distinct dir [-3, -2, -1, 0, 1, 2, 3]
spread {'dir': {'min': -3, 'max': 3, 'distinct': 7}, 'act': {'min': 0, 'max': 3, 'distinct': 4}, 'pos': {'min': -3, 'max': 3, 'distinct': 7}}
ruler_days {16}
```

Also verified: every measurement used
`duckdb.connect(..., read_only=True)`; no DuckDB was written; `build_all` was
not run; `shared/`, `shared_features/features.py` and `30min_map_prototype/`
were not edited by this package.
