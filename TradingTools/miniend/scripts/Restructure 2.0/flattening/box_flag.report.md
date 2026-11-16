# shape report — `box_flag`

- shape id: `09-10am_open/event_data/normalized/box_flag/<DATE>.json`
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
| `events` | 15 | 1 | envelope |
| `events.0.body_bars` | 5 | 5 | column |
| `events.0.body_end` | 5 | 5 | column |
| `events.0.body_end_t` | 5 | 5 | column |
| `events.0.body_start` | 5 | 5 | column |
| `events.0.body_start_t` | 5 | 5 | column |
| `events.0.box_floor` | 5 | 5 | column |
| `events.0.box_height_pt` | 5 | 4 | column |
| `events.0.box_top` | 5 | 5 | column |
| `events.0.drop_end` | 5 | 5 | column |
| `events.0.drop_net` | 5 | 5 | column |
| `events.0.drop_start` | 5 | 5 | column |
| `events.0.drop_t` | 5 | 5 | column |
| `events.0.num_body` | 5 | 5 | column |
| `events.0.rec_t` | 5 | 5 | column |
| `events.0.recover_end` | 5 | 5 | column |
| `events.0.recover_net` | 5 | 5 | column |
| `events.0.total_bars` | 5 | 5 | column |
| `events.0.type` | 5 | 1 | envelope |
| `events.1.body_bars` | 2 | 1 | envelope |
| `events.1.body_end` | 2 | 2 | column |
| `events.1.body_end_t` | 2 | 2 | column |
| `events.1.body_start` | 2 | 2 | column |
| `events.1.body_start_t` | 2 | 2 | column |
| `events.1.box_floor` | 2 | 2 | column |
| `events.1.box_height_pt` | 2 | 2 | column |
| `events.1.box_top` | 2 | 2 | column |
| `events.1.drop_end` | 2 | 2 | column |
| `events.1.drop_net` | 2 | 2 | column |
| `events.1.drop_start` | 2 | 2 | column |
| `events.1.drop_t` | 2 | 2 | column |
| `events.1.num_body` | 2 | 1 | envelope |
| `events.1.rec_t` | 2 | 2 | column |
| `events.1.recover_end` | 2 | 2 | column |
| `events.1.recover_net` | 2 | 2 | column |
| `events.1.total_bars` | 2 | 2 | column |
| `events.1.type` | 2 | 1 | envelope |
| `features` | 20 | 1 | envelope |
| `instrument` | 20 | 1 | envelope |
| `labels` | 20 | 1 | envelope |
| `legacy.source_result.boxes` | 15 | 1 | envelope |
| `legacy.source_result.boxes.0.body_bars` | 5 | 5 | column |
| `legacy.source_result.boxes.0.body_end` | 5 | 5 | column |
| `legacy.source_result.boxes.0.body_end_t` | 5 | 5 | column |
| `legacy.source_result.boxes.0.body_start` | 5 | 5 | column |
| `legacy.source_result.boxes.0.body_start_t` | 5 | 5 | column |
| `legacy.source_result.boxes.0.box_floor` | 5 | 5 | column |
| `legacy.source_result.boxes.0.box_height_pt` | 5 | 4 | column |
| `legacy.source_result.boxes.0.box_top` | 5 | 5 | column |
| `legacy.source_result.boxes.0.drop_end` | 5 | 5 | column |
| `legacy.source_result.boxes.0.drop_net` | 5 | 5 | column |
| `legacy.source_result.boxes.0.drop_start` | 5 | 5 | column |
| `legacy.source_result.boxes.0.drop_t` | 5 | 5 | column |
| `legacy.source_result.boxes.0.num_body` | 5 | 5 | column |
| `legacy.source_result.boxes.0.rec_t` | 5 | 5 | column |
| `legacy.source_result.boxes.0.recover_end` | 5 | 5 | column |
| `legacy.source_result.boxes.0.recover_net` | 5 | 5 | column |
| `legacy.source_result.boxes.0.total_bars` | 5 | 5 | column |
| `legacy.source_result.boxes.1.body_bars` | 2 | 1 | envelope |
| `legacy.source_result.boxes.1.body_end` | 2 | 2 | column |
| `legacy.source_result.boxes.1.body_end_t` | 2 | 2 | column |
| `legacy.source_result.boxes.1.body_start` | 2 | 2 | column |
| `legacy.source_result.boxes.1.body_start_t` | 2 | 2 | column |
| `legacy.source_result.boxes.1.box_floor` | 2 | 2 | column |
| `legacy.source_result.boxes.1.box_height_pt` | 2 | 2 | column |
| `legacy.source_result.boxes.1.box_top` | 2 | 2 | column |
| `legacy.source_result.boxes.1.drop_end` | 2 | 2 | column |
| `legacy.source_result.boxes.1.drop_net` | 2 | 2 | column |
| `legacy.source_result.boxes.1.drop_start` | 2 | 2 | column |
| `legacy.source_result.boxes.1.drop_t` | 2 | 2 | column |
| `legacy.source_result.boxes.1.num_body` | 2 | 1 | envelope |
| `legacy.source_result.boxes.1.rec_t` | 2 | 2 | column |
| `legacy.source_result.boxes.1.recover_end` | 2 | 2 | column |
| `legacy.source_result.boxes.1.recover_net` | 2 | 2 | column |
| `legacy.source_result.boxes.1.total_bars` | 2 | 2 | column |
| `legacy.source_result.date` | 20 | 20 | column |
| `measurements` | 20 | 1 | envelope |
| `module` | 20 | 1 | envelope |
| `module_version` | 20 | 1 | envelope |
| `resolution` | 20 | 1 | envelope |
| `result_type` | 20 | 1 | envelope |
| `session_date` | 20 | 20 | column |
| `source.database` | 20 | 1 | envelope |
| `source.module` | 20 | 1 | envelope |
| `source.source_schema` | 20 | 1 | envelope |
| `time_basis` | 20 | 1 | envelope |
| `warnings` | 17 | 1 | envelope |
| `warnings.0.code` | 3 | 1 | envelope |
| `warnings.0.message` | 3 | 1 | envelope |
| `warnings.0.path` | 3 | 1 | envelope |
| `windows` | 20 | 1 | envelope |
