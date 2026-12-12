# `shared_features` — DECISION RECORD

Durable rules and *why*. The full historical record (the 10-WP plan, per-package
notes, the 2026-11-22 dispatch log) is retired to
[`.retired/20261122_PLAN_30m_merge.md`](./.retired/20261122_PLAN_30m_merge.md);
this file is what a reader actually needs. Read `README.md` first for the module map.

---

## Grid and population

- **15 sections, `07:00_07:30` → `14:00_14:30`, 17 usable sessions = 255 block-days.**
- **Three calendar days are excluded, not missing:** `07-31`, `08-05`, `08-11` are
  overnight-rollover days with no intraday session. Never report them as data loss.
- **06:00 blocks are dropped from the 30-minute `/2` table** — they sit outside every
  section window (first section starts 07:00). They survive only as 1-hour
  `pre_european` parents via `PRE_SCOPE_WINDOWS_30M`. Accepted consequence: `/2` 30m is
  15 sections, not 17.
- Coverage: **7650/7650 expected 1-minute bars, 0 missing, 0 duplicate.**

## Versions

- **`market_features/2` is the authority.** `/1` and `market_features_30m/1` are **frozen**
  because `tools/build_market_feature_baselines.py` pins them.
- **`efficiency` is SIGNED in `/2`** (`net/range`), **unsigned in `/1`** (`|net|/range`).
  The two are **not numerically comparable on that column**; down-blocks flip sign. Correct,
  not drift. This is why each keeps its own version id.
- `direction` / `strength` / `bands` labels were carried over even though the plan did not
  list them — deleting published labels is out of scope for a merge.

## The ruler

- **Leave-one-day-out.** Every session is scored against medians from the *other* sessions
  only (`ruler_days = 16` of 17). A session never enters its own ruler.
- Rungs are a **ladder, not calibration**: `DIR` ≥0.33× / 1× / 1.5× → 1/2/3;
  `ACT` ≥0.8× / 1.3× / 1.8×; `POS` ≥0.75×. `DIR`'s top rung is 1.5× because a higher rung
  measured *unreachable* — the scale had no top.
- `shift_null` was **renamed**, not dropped: `nulls.rotate_by_day_null()`
  (three tests: blank-on-empty, blank-on-all-zero, deterministic per seed).

## Counts must sum the stored `count`

`market_transitions` stores **`(session_date, transition, count)`** — `count` is how many
times that transition occurred *in that session*. The table holds **93 rows** but
**238 transition instances** (17 sessions × 14 adjacent block pairs).

> A renderer that counts **rows** instead of summing `count` reports 93 pairs and inflates
> nothing but the shares — it silently published `REVERSAL 16/93 (17.2%)` when the truth is
> **`74/238 (31.1%)`**. Fixed 2026-11-22. Any new consumer must `sum(count)`.

## `summary_stats` rounds the mean to 2 decimals

`shared/measurements.summary_stats` returns `mean = round(x, 2)`. Fine for points
(`net`, `range`, `path`), **fatal for a ratio in [-1, 1]**: `efficiency 0.0128 → 0.01`,
which then prints as `0.010` for every section.

> Renderers that publish a ratio must compute the **unrounded** mean locally
> (`render_market_view._raw_mean`) and format at 3 decimals. Do not "fix" this by changing
> `summary_stats` — its rounding is a shared contract used by 300+ printed numbers.

## Gates and their blind spot

- `run_section.py --check` compares **mtimes**. It proves a report is *newer* than its
  evidence — **never** that its numbers are real, and it never runs `main()`.
- **`orchestrator/run_all.py` with no flag** is the only gate that executes stages. It
  caught two bugs `--check` could not see.
- `tools/verify_report_numbers.py` recomputes **303 printed numbers** from DuckDB and
  compares at print precision. This is the only check that catches a renderer that drifts
  from the database.
- `tools/close_audit.py --gates --delta` is the session-close audit (8 layers).

## Naming / import trap

`scripts/tools/` **must keep its `__init__.py`**. Hermes injects a `PYTHONPATH` containing
its own regular `tools` package; without the `__init__.py` this directory is a namespace
portion, which *never* wins against a regular package, so
`from tools.migrate_shared_features import …` silently resolves to Hermes' `tools` and raises `ModuleNotFoundError` inside every
stage. Symptom: `run_all` reports `stage/renderer did not complete (exit 2)`. It is not a
DuckDB lock and retrying never fixes it.

## Scope rules

- **`shared_features` is not a section.** It claims no window, owns no `section.meta.json`,
  and bars any section from citing it until a claim beats the null.
- One measurer, one schema, many readers. Nothing here restates
  `shared/measurements.segment_metrics`; `path_points` is Σ per-bar `high − low`, never
  close-to-close.
- Reports are **output only** — never hand-edited; regenerate instead.
