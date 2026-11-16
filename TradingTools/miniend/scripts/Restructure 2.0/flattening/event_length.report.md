# shape report — `event_length`

- shape id: `09-10am_open/event_data/normalized/event_length/<DATE>.json`
- files: **20**
- distinct structural signatures: **4**  ← key set drifts per date (child table, not a column)

Verdict rule: 1 distinct value across every file = **envelope**, else **column**.
A key whose *shape* varies per date cannot be a column and must become a child table.

| key | present in N | distinct values | verdict |
|---|---|---|---|
| `aggregation_period` | 20 | 1 | envelope |
| `comparisons` | 20 | 1 | envelope |
| `contract` | 20 | 1 | envelope |
| `coverage.duplicate_bars` | 20 | 1 | envelope |
| `coverage.expected_bars` | 20 | 1 | envelope |
| `coverage.missing_bars` | 20 | 2 | column |
| `coverage.observed_bars` | 20 | 2 | column |
| `coverage.status` | 20 | 2 | column |
| `events` | 3 | 1 | envelope |
| `events.0.direction` | 17 | 2 | column |
| `events.0.drop_from_peak_ticks` | 17 | 17 | column |
| `events.0.end_index` | 17 | 13 | column |
| `events.0.end_time` | 17 | 13 | column |
| `events.0.leg` | 17 | 1 | envelope |
| `events.0.length_bars` | 17 | 13 | column |
| `events.0.length_minutes` | 17 | 13 | column |
| `events.0.peak_high` | 17 | 17 | column |
| `events.0.peak_ticks_above_baseline` | 17 | 14 | column |
| `events.0.peak_time` | 17 | 12 | column |
| `events.0.start_index` | 17 | 8 | column |
| `events.0.start_time` | 17 | 8 | column |
| `events.0.trough_after_high` | 17 | 17 | column |
| `events.0.trough_time` | 17 | 12 | column |
| `events.0.type` | 17 | 1 | envelope |
| `events.0.volume_at_peak` | 17 | 17 | column |
| `events.1.capped_at_10am` | 2 | 1 | envelope |
| `events.1.direction` | 10 | 2 | column |
| `events.1.end_index` | 10 | 9 | column |
| `events.1.end_time` | 10 | 9 | column |
| `events.1.leg` | 10 | 1 | envelope |
| `events.1.length_bars` | 10 | 7 | column |
| `events.1.length_minutes` | 10 | 7 | column |
| `events.1.peak_high` | 10 | 10 | column |
| `events.1.peak_ticks_above_baseline` | 10 | 10 | column |
| `events.1.peak_time` | 10 | 9 | column |
| `events.1.start_index` | 10 | 9 | column |
| `events.1.start_time` | 10 | 9 | column |
| `events.1.type` | 10 | 1 | envelope |
| `events.1.volume_at_peak` | 10 | 10 | column |
| `features` | 20 | 1 | envelope |
| `instrument` | 20 | 1 | envelope |
| `labels` | 3 | 1 | envelope |
| `labels.phase` | 17 | 3 | column |
| `legacy.source_result.abs_peak_high` | 17 | 17 | column |
| `legacy.source_result.abs_peak_time` | 17 | 15 | column |
| `legacy.source_result.avg_volume` | 17 | 17 | column |
| `legacy.source_result.baseline` | 17 | 17 | column |
| `legacy.source_result.date` | 20 | 20 | column |
| `legacy.source_result.has_data` | 20 | 2 | column |
| `legacy.source_result.max_volume` | 17 | 17 | column |
| `legacy.source_result.note` | 7 | 1 | envelope |
| `legacy.source_result.phase` | 17 | 3 | column |
| `legacy.source_result.total_bars` | 17 | 1 | envelope |
| `legacy.source_result.volume_ratio_peak_to_avg` | 17 | 16 | column |
| `measurements.abs_peak_high` | 17 | 17 | column |
| `measurements.abs_peak_time` | 17 | 15 | column |
| `measurements.avg_volume` | 17 | 17 | column |
| `measurements.baseline` | 17 | 17 | column |
| `measurements.date` | 20 | 20 | column |
| `measurements.has_data` | 20 | 2 | column |
| `measurements.max_volume` | 17 | 17 | column |
| `measurements.note` | 7 | 1 | envelope |
| `measurements.phase` | 17 | 3 | column |
| `measurements.total_bars` | 17 | 1 | envelope |
| `measurements.volume_ratio_peak_to_avg` | 17 | 16 | column |
| `module` | 20 | 1 | envelope |
| `module_version` | 20 | 1 | envelope |
| `resolution` | 20 | 1 | envelope |
| `result_type` | 20 | 1 | envelope |
| `session_date` | 20 | 20 | column |
| `source.database` | 20 | 1 | envelope |
| `source.module` | 20 | 1 | envelope |
| `source.scope_note` | 20 | 1 | envelope |
| `source.source_schema` | 20 | 1 | envelope |
| `time_basis` | 20 | 1 | envelope |
| `warnings` | 17 | 1 | envelope |
| `warnings.0.code` | 3 | 1 | envelope |
| `warnings.0.message` | 3 | 1 | envelope |
| `warnings.0.path` | 3 | 1 | envelope |
| `windows` | 20 | 1 | envelope |
