# shape report — `1425_close`

- shape id: `1-230pm_open/event_data/normalized/1425_close/<DATE>.json`
- files: **17**
- distinct structural signatures: **1**

Verdict rule: 1 distinct value across every file = **envelope**, else **column**.
A key whose *shape* varies per date cannot be a column and must become a child table.

| key | present in N | distinct values | verdict |
|---|---|---|---|
| `aggregation_period` | 17 | 1 | envelope |
| `comparisons.cross_day_hour_slot.kind` | 17 | 1 | envelope |
| `comparisons.cross_day_hour_slot.leave_out_session` | 17 | 17 | column |
| `comparisons.cross_day_hour_slot.sessions_used_max` | 17 | 1 | envelope |
| `comparisons.cross_day_hour_slot.sessions_used_min` | 17 | 1 | envelope |
| `comparisons.cross_day_hour_slot.statistic` | 17 | 1 | envelope |
| `contract` | 17 | 1 | envelope |
| `coverage.duplicate_bars` | 17 | 1 | envelope |
| `coverage.expected_bars` | 17 | 1 | envelope |
| `coverage.missing_bars` | 17 | 1 | envelope |
| `coverage.observed_bars` | 17 | 1 | envelope |
| `coverage.status` | 17 | 1 | envelope |
| `events` | 17 | 1 | envelope |
| `excluded_minutes.0` | 17 | 1 | envelope |
| `excluded_minutes.1` | 17 | 1 | envelope |
| `excluded_note` | 17 | 1 | envelope |
| `features.max_ratio` | 17 | 15 | column |
| `features.round_hour_minutes` | 17 | 1 | envelope |
| `features.round_hour_spike_minutes` | 17 | 1 | envelope |
| `instrument` | 17 | 1 | envelope |
| `labels.module_excluded_from_rates` | 17 | 1 | envelope |
| `labels.settlement_ramp_present` | 17 | 1 | envelope |
| `legacy` | 17 | 1 | envelope |
| `measurements.bar_count` | 17 | 1 | envelope |
| `measurements.baseline_median_volume` | 17 | 16 | column |
| `measurements.close` | 17 | 17 | column |
| `measurements.eligible_minutes` | 17 | 1 | envelope |
| `measurements.high` | 17 | 17 | column |
| `measurements.low` | 17 | 17 | column |
| `measurements.net_pts` | 17 | 17 | column |
| `measurements.net_ticks` | 17 | 17 | column |
| `measurements.open` | 17 | 17 | column |
| `measurements.range_pts` | 17 | 17 | column |
| `measurements.range_ticks` | 17 | 17 | column |
| `measurements.spike_count` | 17 | 1 | envelope |
| `measurements.spike_rate.count` | 17 | 1 | envelope |
| `measurements.spike_rate.definition` | 17 | 1 | envelope |
| `measurements.spike_rate.denominator` | 17 | 1 | envelope |
| `measurements.spike_ratio_threshold` | 17 | 1 | envelope |
| `measurements.volume_mean` | 17 | 17 | column |
| `measurements.volume_total` | 17 | 17 | column |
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
| `warnings` | 17 | 1 | envelope |
| `windows.excluded_from_rates` | 17 | 1 | envelope |
| `windows.half_open` | 17 | 1 | envelope |
| `windows.label` | 17 | 1 | envelope |
| `windows.minutes_of_day.0` | 17 | 1 | envelope |
| `windows.minutes_of_day.1` | 17 | 1 | envelope |
| `windows.utc.0` | 17 | 1 | envelope |
| `windows.utc.1` | 17 | 1 | envelope |
