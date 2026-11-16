# shape report — `outcomes`

- shape id: `09-10am_open/event_data/normalized/outcomes/<DATE>.json`
- files: **17**
- distinct structural signatures: **5**  ← key set drifts per date (child table, not a column)

Verdict rule: 1 distinct value across every file = **envelope**, else **column**.
A key whose *shape* varies per date cannot be a column and must become a child table.

| key | present in N | distinct values | verdict |
|---|---|---|---|
| `consumption.consumed_at_time` | 17 | 6 | column |
| `consumption.date` | 17 | 17 | column |
| `consumption.direction` | 17 | 3 | column |
| `consumption.graded` | 17 | 2 | column |
| `consumption.move_pts` | 17 | 15 | column |
| `consumption.peak_time` | 17 | 12 | column |
| `consumption.pre_level_reached` | 17 | 3 | column |
| `consumption.start_time` | 17 | 9 | column |
| `consumption.status` | 17 | 4 | column |
| `consumption.wipe_pct` | 17 | 12 | column |
| `coverage.expected_bars` | 17 | 1 | envelope |
| `coverage.observed_bars` | 17 | 1 | envelope |
| `coverage.status` | 17 | 1 | envelope |
| `giveback.clock_utc` | 17 | 11 | column |
| `giveback.giveback_pct_of_leg` | 17 | 16 | column |
| `giveback.giveback_pts` | 17 | 15 | column |
| `giveback.lag_from_extreme_min` | 17 | 15 | column |
| `instrument` | 17 | 1 | envelope |
| `module` | 17 | 1 | envelope |
| `resolution.extreme_price` | 17 | 16 | column |
| `resolution.extreme_time` | 17 | 11 | column |
| `resolution.label` | 17 | 4 | column |
| `resolution.leg_direction` | 17 | 3 | column |
| `resolution.origin_price` | 17 | 17 | column |
| `resolution.resolved_time` | 17 | 10 | column |
| `resolution.time_to_resolve_min` | 17 | 10 | column |
| `schema` | 17 | 1 | envelope |
| `session_date` | 17 | 17 | column |
| `time_basis` | 17 | 1 | envelope |
