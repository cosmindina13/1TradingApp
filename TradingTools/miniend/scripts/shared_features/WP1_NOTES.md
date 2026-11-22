# WP-1 notes — grid + measurer (`shared_features/features.py`)

**Run:** 2026-11-22 · **Authority:** `shared_features/PLAN.md` §3, §4 WP-1 ·
**Status:** done, acceptance exits 0.

## 1 · Copied vs changed

Started from a read-only copy of `TradingTools/miniend/scripts/shared/market_features.py`
(the original is untouched — its deletion is WP-8). Everything below is the complete
diff of intent.

**Kept identical (no edit):**

- `segment_metrics` stays the only measurement atom
  (`from shared.measurements import segment_metrics`), and `path_points` stays
  Σ(per-bar `high − low`, never close-to-close), `efficiency` input, coverage rule
  (`COMPLETE` iff `len(selected) == expected and unique == expected`, else
  `MISSING` if empty, else `PARTIAL`), `_config_hash` shape, `LEGACY_30M_COLUMNS`,
  `VIEW_SQL`, `REPLAY_DB_PATH`, `build_all()`, `main()`.
- `from shared.trend import TrendConfig` and `from core import store` imports.
- `direction` / `strength` / `bands` labels are retained from the copied file. They
  are not in PLAN §3's *required* list, but deleting published labels is WP-7/WP-8
  scope, not WP-1; nothing in PLAN §3 forbids them.

**Changed:**

| item | was | now |
|---|---|---|
| `SCOPE_END` | `13:30` | `14:30` |
| `DEFAULT_WINDOWS_30M` | 15 windows starting `06:00` | 15 windows `07:00_07:30` … `14:00_14:30` (six-section grid) |
| new constant | — | `PRE_SCOPE_WINDOWS_30M` = the two legacy `06:00` windows |
| `WINDOWS_BY_INTERVAL["1h"]` | `derive_1h_windows()` over the old 15 | `derive_1h_windows(PRE_SCOPE_WINDOWS_30M + DEFAULT_WINDOWS_30M)` |
| `DEFAULT_REGIMES["pre_us_final"]` | `13:00–13:30` | `13:00–14:00` |
| new regime | — | `settlement` `14:00–14:30` |
| `FEATURE_VERSIONS["30m"]` | `market_features_30m/1` | `market_features/2` (`["1h"]` untouched) |
| `SOURCE_TOOL` | `shared/market_features` | `shared_features/features` |
| `build_features()` kwargs | `derived_at_utc` | `+ start_min`, `end_min`, `population` |
| row shape | 19 legacy cols + labels | PLAN §3 contract + `window_name`, `path_efficiency`, `close`, `day_open`, 7 grade cols |

Positional signature stayed exactly
`build_features(conn, instrument, windows, interval, feature_version, *, ...)`
because the WP-1 acceptance calls it positionally.

**Row-shape details worth stating:**

- `efficiency` is **signed** `net ÷ range` per PLAN §3; `segment_metrics` returns
  `|net|/range`, so `features.py` re-applies the sign. A zero range (or zero path for
  `path_efficiency`) yields **`None`**, never `0` (spec hard constraint 7).
- `day_open` = the first open *inside the grid being measured*: 07:00 for the default
  30m grid (matches the prototype's `blk[blocks[0]][d]["open"]`), 06:00 for the 1h grid.
- Grade columns are `None` unless `population` is supplied. The grader is imported
  lazily *inside* `_grade_fields()` (`from . import grading`) and only when
  `population is not None`; with no population no import happens (verified:
  `shared_features.grading` absent from `sys.modules` after a plain build).
- WP-2 contract expected by `features.py`: `grading.grade_rows(rows, population)`
  returning either a sequence aligned with `rows` or a mapping keyed by
  `(session_date, window_name)`, with values keyed by
  `dir_grade`/`act_grade`/`pos_grade`/`net_ratio`/`range_ratio`/`pos_ratio`/`ruler_days`.
  If a returned dict omits `ruler_days`, `features.py` falls back to
  `distinct(session_date in population) − 1`. If `grade_rows` is missing,
  `AttributeError` is raised rather than silently blanking grades.
- `start_min` / `end_min` are minutes since midnight and filter **window starts**,
  half-open (`start_min <= start < end_min`); `None` means unbounded. Example:
  `start_min=540, end_min=600` → `09:00_09:30`, `09:30_10:00`.

## 2 · The 15-window grid decision (the "13" miscount)

PLAN §4 WP-1 step 2 says "the existing 13 (`06:00_06:30` … `13:00_13:30`)". That is a
**miscount**: the file actually held **15** windows from `06:00_06:30` to
`13:00_13:30`, and `06:00 → 13:30` is 15 half-hours, not 13. The same package's
acceptance asserts `len(DEFAULT_WINDOWS_30M) == 15`,
`DEFAULT_WINDOWS_30M[-1]["start"] == "14:00"` and `len(rows) == 15 * 17`, and PLAN §1
pins the grid as "15 windows @30m (07:00→14:30 inclusive)".

Therefore the 15 windows are the **six-section grid, `07:00_07:30` → `14:00_14:30`**,
and the two legacy `06:00` windows moved to `PRE_SCOPE_WINDOWS_30M`. They are outside
the six-section scope (07:00→14:30, `charttools/sections/registry.json`), they are not
in the `/2` 30m grid, and they are used **only** to derive the 1h parent regimes, so the
1h interval keeps its `pre_european` (06:00–07:00) window. 30m row count is
15 × 17 = **255**.

Consequence for 1h (stated so nobody is surprised): because `DEFAULT_REGIMES` was
extended as required, the 1h derivation now yields
`06:00_07:00 … 13:00_14:00, 14:00_14:30` — the old `13:00_13:30` 1h window grows into
`13:00_14:00` and a 30-minute `settlement` window appears. That is the mandated formula
above, not an extra edit.

## 3 · Migration note (PLAN §4 WP-1 step 7)

- **`/1` is frozen, not overwritten.** `FEATURE_VERSIONS["30m"]` no longer names
  `market_features_30m/1`; that id stays the pinned source of
  `tools/build_market_feature_baselines.py` (`SOURCE_FEATURE_VERSION =
  "market_features_30m/1"`). It must remain as a view / rows for that SQL path forever.
  `VIEW_SQL` and `LEGACY_30M_COLUMNS` are unchanged, so the legacy view keeps working
  even though new rows carry extra columns (the view selects named columns only).
- **`/2` (`market_features/2`) is the new authority** for the 30m feature product.
- **Nothing in any DuckDB was written by this run.** Every measurement used
  `duckdb.connect(..., read_only=True)`; `build_all()` / `main()` were **not** run.
  `global_processed.duckdb` is untouched; wiring the `/2` table is WP-8.

## 4 · Self-check (verbatim output)

```
WP-1 OK 255 rows 17 days
```

Command: the acceptance block from the dispatch brief / PLAN §4 WP-1 (17 distinct
session dates, 255 rows, every row `bar_count == 30`, every `coverage_status ==
COMPLETE`).

Extra spot-checks run and clean: 1h grid = `06:00_07:00 … 14:00_14:30` (9 windows,
153 rows, first `parent_regime = pre_european`); `start_min=540, end_min=600` returns
only the two 09:00 windows; grade columns all `None` and `shared_features.grading`
never imported on a population-free build; `shared/market_features.py` and
`TradingTools/data/` show no `git status` change.
