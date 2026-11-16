# shape report — `normalized_15s`

- shape id: `1-230pm_open/event_data/normalized_15s/<DATE>.json`
- files: **17**
- distinct structural signatures: **2**  ← key set drifts per date (child table, not a column)

Verdict rule: 1 distinct value across every file = **envelope**, else **column**.
A key whose *shape* varies per date cannot be a column and must become a child table.

| key | present in N | distinct values | verdict |
|---|---|---|---|
| `aggregation_period` | 17 | 1 | envelope |
| `comparisons` | 17 | 1 | envelope |
| `contract` | 17 | 1 | envelope |
| `coverage.duplicate_bars` | 17 | 1 | envelope |
| `coverage.expected_bars` | 17 | 1 | envelope |
| `coverage.missing_bars` | 17 | 2 | column |
| `coverage.observed_bars` | 17 | 2 | column |
| `coverage.status` | 17 | 2 | column |
| `events` | 17 | 1 | envelope |
| `features.afternoon_surge` | 17 | 13 | column |
| `instrument` | 17 | 1 | envelope |
| `labels.afternoon_surge_status` | 17 | 2 | column |
| `legacy` | 17 | 1 | envelope |
| `measurements.afternoon_surge.broke_below_baseline` | 17 | 3 | column |
| `measurements.afternoon_surge.drop_pct_of_event` | 17 | 16 | column |
| `measurements.afternoon_surge.event_range_ticks` | 17 | 17 | column |
| `measurements.afternoon_surge.last_drop_pct_of_event` | 17 | 16 | column |
| `measurements.afternoon_surge.minutes_to_peak` | 17 | 13 | column |
| `measurements.afternoon_surge.recovery_pct_of_drop` | 17 | 16 | column |
| `module` | 17 | 1 | envelope |
| `module_version` | 17 | 1 | envelope |
| `provenance.config_hash` | 17 | 1 | envelope |
| `provenance.derived_at_utc` | 17 | 1 | envelope |
| `provenance.source_tool` | 17 | 1 | envelope |
| `provenance.tool_version` | 17 | 1 | envelope |
| `resolution` | 17 | 1 | envelope |
| `result_type` | 17 | 1 | envelope |
| `session_date` | 17 | 17 | column |
| `source.database` | 17 | 1 | envelope |
| `source.module` | 17 | 1 | envelope |
| `source.source_schema` | 17 | 1 | envelope |
| `source.table` | 17 | 1 | envelope |
| `time_basis` | 17 | 1 | envelope |
| `warnings` | 15 | 1 | envelope |
| `warnings.0.code` | 2 | 1 | envelope |
| `warnings.0.message` | 2 | 1 | envelope |
| `warnings.0.path` | 2 | 1 | envelope |
| `windows.afternoon_surge.bar_count` | 17 | 1 | envelope |
| `windows.afternoon_surge.baseline` | 17 | 17 | column |
| `windows.afternoon_surge.baseline_utc` | 17 | 1 | envelope |
| `windows.afternoon_surge.broke_below_baseline` | 15 | 2 | column |
| `windows.afternoon_surge.drop_pct_of_event` | 15 | 15 | column |
| `windows.afternoon_surge.end_utc` | 17 | 1 | envelope |
| `windows.afternoon_surge.event_range_ticks` | 17 | 17 | column |
| `windows.afternoon_surge.last_close` | 15 | 15 | column |
| `windows.afternoon_surge.last_drop_pct_of_event` | 15 | 15 | column |
| `windows.afternoon_surge.last_ts` | 15 | 1 | envelope |
| `windows.afternoon_surge.min_range_ticks` | 17 | 1 | envelope |
| `windows.afternoon_surge.minutes_to_peak` | 15 | 12 | column |
| `windows.afternoon_surge.name` | 17 | 1 | envelope |
| `windows.afternoon_surge.peak_high` | 17 | 17 | column |
| `windows.afternoon_surge.peak_ts` | 15 | 12 | column |
| `windows.afternoon_surge.reason` | 2 | 1 | envelope |
| `windows.afternoon_surge.recovery_pct_of_drop` | 15 | 15 | column |
| `windows.afternoon_surge.start_utc` | 17 | 1 | envelope |
| `windows.afternoon_surge.status` | 17 | 2 | column |
| `windows.afternoon_surge.tick_size` | 17 | 1 | envelope |
| `windows.afternoon_surge.time_basis` | 17 | 1 | envelope |
| `windows.afternoon_surge.trough_low` | 15 | 15 | column |
| `windows.afternoon_surge.trough_ts` | 15 | 10 | column |
