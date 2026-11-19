# Plan / Proposal: Consolidate `shared/measurements.py` & `shared/price_normalizer.py` Improvements

**Status:** READY TO MERGE INTO `PROPOSAL_shared_measurements_consolidation.md`
**Scope:** `TradingTools/miniend/scripts/shared/measurements.py`, `TradingTools/miniend/scripts/shared/price_normalizer.py`, and caller migrations.

---

## 1. Additions from `shared/price_normalizer.py` Audit

While auditing `shared/price_normalizer.py` (279 lines, used by `09-10am` and `1-230pm`), two concrete improvements emerged:

1. **Support Downside / Symmetric Surges (`direction="UP" | "DOWN" | "AUTO"`)**:
   - **Current limitation (`price_normalizer.py:95-97`):**
     ```python
     peak_row = max(selected, key=lambda r: float(r[2]))
     peak_high = float(peak_row[2])
     event_range = peak_high - baseline
     ```
     `normalize_surge` currently only measures **upside** surges (`peak_high - baseline`). Any downside surge (`baseline - trough_low`) evaluates `event_range <= 0` and returns `status = "NO_SURGE"`.
   - **Proposed improvement:**
     Add keyword-only parameter `direction: str = "UP"` (default `"UP"` preserves 100% backward compatibility with all existing callers):
     - `"UP"`: measures `peak_high - baseline` and retracement from `peak_high` (current behavior).
     - `"DOWN"`: measures `baseline - trough_low` (lowest low in window) and retracement from `trough_low`.
     - `"AUTO"`: picks `"UP"` if `(peak_high - baseline) >= (baseline - trough_low)` else `"DOWN"`, and records `"direction": "UP" | "DOWN"` in the returned dict.

2. **Consolidate `summarize()` / `stats()` into `shared/measurements.py::summary_stats()`**:
   - Replace the inner `def stats(key)` block at `price_normalizer.py:198-209` (and `price_normalizer.py:230-238` table printer) with `summary_stats()` / `format_summary()` from `shared/measurements.py`.

---

## 2. Consolidated Task List for Worker Execution (Once User Finalizes Measurement List)

When you send your collected list of measurements/averages from the other tools, we will combine:
1. **`shared/measurements.py` expansion**:
   - Upgraded `segment_metrics(rows, *, include_ohlc: bool = False)` (keeps backward-compatible keys `bar_count`, `net_points`, `range_points`, `path_points`, `efficiency` and optionally adds `open`, `high`, `low`, `close`, `net_ticks`, `range_ticks`).
   - New `summary_stats(values)` $\rightarrow$ `{"count", "mean", "median", "min", "max"}`.
   - New `format_summary(values, *, digits=1)` $\rightarrow$ `"mean ... / median ... / min ... / max ..."`.
   - New `format_rate(count, denominator)` $\rightarrow$ `"XX.X%"` / `"n/a"`.
2. **`shared/price_normalizer.py` upgrade**:
   - Add `direction="UP"|"DOWN"|"AUTO"` to `normalize_surge()`.
   - Point `price_normalizer.summarize()` to `shared/measurements.py::summary_stats`.
3. **Caller migrations**:
   - Migrate `09-10am_open/render_parts/report_parts_v2/common.py:43-59` and `1-230pm_open/render_parts/report_parts_v2/common.py` to import `summary_stats` and `format_summary` from `shared.measurements`.
   - Migrate `1-230pm_open/pipelines/build_event_data.py:405-409` (`measure_module`) and `10-11am_open/tools/{late_hour_windows.py,market_movement_layer.py}` (`measure_segment`) to use `segment_metrics(rows)`.
   - Migrate `tools/volume_regime_diagnostics.py:67-79` (`summarize`) and `09-10am_open/pipelines/outcomes.py:111-115` (`_median`) to `summary_stats()`.