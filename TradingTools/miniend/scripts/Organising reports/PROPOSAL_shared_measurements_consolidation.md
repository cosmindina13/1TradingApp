# Proposal: Centralize Segment Metrics & Descriptive Statistics in `shared/measurements.py`

**Status:** DRAFT — Awaiting user's measurement inventory
**Date:** 2026-11-17
**Scope:** `TradingTools/miniend/scripts/shared/measurements.py` and all consuming section pipelines / renderers

---

## 1. Why This Is Needed (The Problem)

Right now, two fundamental math operations are hand-coded across multiple sections and reports:

1. **Bar-slice segment math (`net_pts`, `range_pts`, `path_pts`, `bar_count`, `high`, `low`, `open`, `close`):**
   - `shared/measurements.py::segment_metrics(rows)` already exists and computes `bar_count`, `net_points`, `range_points`, `path_points`, and `efficiency` in 7 lines.
   - However, **5+ pipelines/tools still re-implement `high - low` and `last_close - first_open` inline**:
     - `1-230pm_open/pipelines/build_event_data.py:405-409` (`measure_module`)
     - `10-11am_open/tools/late_hour_windows.py:108-132` (`measure_segment`)
     - `10-11am_open/tools/market_movement_layer.py:156-175` (`measure_segment`)
     - `09-10am_open/tools/event_0900_0910_patterns.py:142-160` (`fh_net_pts`, `sh_net_pts`, `full_net_pts`)
     - `09-10am_open/tools/event_0915_1000_patterns.py:120-133` (`early_net_pts`)

2. **Descriptive summary statistics (`count`, `mean`, `median`, `min`, `max` + string formatter):**
   - Whenever a report prints `mean 72.4 / median 72.5 / min 36.8 / max 113.2` or `{"count": 17, "mean": ..., "median": ..., "min": ..., "max": ...}`, the exact same 8-line block is copy-pasted in **5 separate files**:
     - `09-10am_open/render_parts/report_parts_v2/common.py:43-59` (`numeric_summary` + `stats`)
     - `1-230pm_open/render_parts/report_parts_v2/common.py` (`numeric_summary` + `stats`)
     - `shared/price_normalizer.py:198-209` (`stats`)
     - `tools/volume_regime_diagnostics.py:67-79` (`summarize`)
     - `09-10am_open/pipelines/outcomes.py:101-115` & `11-12am_open/pipelines/run_consumption.py:79-92` (`_median`)
   - This was explicitly flagged in `09-10am_open/reports/Report summery and notes.md:131`:
     > *"try to save the ' mean 18.4 / median 13.0 / min 3.0 / max 58.0 ' measurements and consider finding a way to implement it globally to tools that qualify for it"*
   - And in `scripts/docs/FEATURE_MATRIX.md:37`:
     > *"| Descriptive distribution | Count, denominator, rate, mean, median, min/max | Shared statistical helper candidate |"*

---

## 2. Proposed API for `shared/measurements.py`

Keep 100% backward compatibility with existing `segment_metrics`, `ticks_to_points`, and `points_to_ticks`, and add:

### A. Expanded `segment_metrics(rows)`
Currently returns `bar_count`, `net_points`, `range_points`, `path_points`, `efficiency`.
When migrating inline segment calculators (`1-230pm` and `10-11am`), we can optionally include `open`, `high`, `low`, `close`, `net_ticks`, `range_ticks`, `path_ticks` (or provide a thin `segment_prices(rows)` helper if dict size in JSON artifacts must stay minimal so existing schema validators don't break).

### B. New `summary_stats(values, *, min_strict: bool = False)` and `format_summary(values, *, digits: int = 1)`
- **`summary_stats(values)`**: Returns the canonical dictionary:
  ```python
  {
      "count": len(kept),
      "mean": round(statistics.mean(kept), 2),
      "median": round(statistics.median(kept), 2),
      "min": round(min(kept), 2),
      "max": round(max(kept), 2),
  }
  ```
  (Returns `{"count": 0, "mean": None, "median": None, "min": None, "max": None}` on empty input; filters `None` values).
- **`format_summary(values, *, digits: int = 1)`**: Returns the formatted string `"mean ... / median ... / min ... / max ..."` (or `"n/a"` when empty) used directly by report renderers.
- **`format_ratio(count: int, denominator: int)` / `pct(count, denominator)`** (optional companion for rate formatting `"41.2%"` / `"n/a"`).

---

## 3. Migration Plan (Once User Finalizes the List of Measurements)

1. **Phase 1 — Add to `shared/measurements.py` + Unit Tests (`shared/tests/test_measurements.py`)**:
   - Add `summary_stats()`, `format_summary()`, and any additional segment fields requested.
   - Add comprehensive unit tests pinning `None`-handling, empty lists, single-element lists, and rounding.
2. **Phase 2 — Migrate Producers (Pipelines & Scanners)**:
   - Replace inline `high - low` / `last_close - first_open` in `1-230pm_open/pipelines/build_event_data.py` and `10-11am_open/tools/{late_hour_windows.py,market_movement_layer.py}` with `segment_metrics(rows)`.
   - Replace local `summarize()` / `stats()` / `_median()` in `shared/price_normalizer.py` and `tools/volume_regime_diagnostics.py` with `summary_stats()`.
3. **Phase 3 — Migrate Report Renderers**:
   - Point `09-10am_open/render_parts/report_parts_v2/common.py` and `1-230pm_open/render_parts/report_parts_v2/common.py` to import `summary_stats` and `format_summary` from `shared/measurements.py`.
4. **Phase 4 — Verification**:
   - Run `pytest` across `shared/tests`, `09-10am_open/tests`, `10-11am_open/tests`, and `1-230pm_open/tests`.
   - Run `run_section.py --check` on `09-10am_open` and `1-230pm_open` and verify byte-identical rendered Markdown reports (`git diff` on `reports/*.md` and `event_data/reports/*.md` must be **zero**).

---

## 4. Candidate Measurement List (To Be Completed From User Notes)

| # | Metric / Function Name | Current Hard-Coded Locations | Proposed `shared/measurements.py` Signature | Notes / Gotchas |
|---|---|---|---|---|
| 1 | `segment_metrics` (`net_points`, `range_points`, `path_points`, `efficiency`) | `1-230pm/build_event_data.py:405`, `10-11am/late_hour_windows.py:108`, `09-10am/event_0900_0910_patterns.py:142` | `segment_metrics(rows)` | Watch out for `10-11am/shape_0950_1020.py:180`: uses `|net|/path` instead of `|net|/range` |
| 2 | `summary_stats` (`count`, `mean`, `median`, `min`, `max`) | `09-10am/common.py:43`, `1-230pm/common.py`, `price_normalizer.py:198`, `volume_regime_diagnostics.py:67` | `summary_stats(values)` | `volume_regime_diagnostics.py:69` names keys `minimum`/`maximum` instead of `min`/`max` |
| 3 | `format_summary` (`mean X / median Y / min Z / max W`) | `09-10am/common.py:55`, `1-230pm/common.py` | `format_summary(values, digits=1)` | |
| 4 | *(User additions here)* | | | |