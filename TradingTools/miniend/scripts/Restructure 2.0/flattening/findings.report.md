# shape report — `findings`

- shape id: `11-12am_open/findings/pivot_depth_ladder.json`
- files: **1**
- distinct structural signatures: **1**

Verdict rule: 1 distinct value across every file = **envelope**, else **column**.
A key whose *shape* varies per date cannot be a column and must become a child table.

| key | present in N | distinct values | verdict |
|---|---|---|---|
| `depths.0` | 1 | 1 | envelope |
| `depths.1` | 1 | 1 | envelope |
| `depths.2` | 1 | 1 | envelope |
| `depths.3` | 1 | 1 | envelope |
| `depths.4` | 1 | 1 | envelope |
| `depths.5` | 1 | 1 | envelope |
| `depths.6` | 1 | 1 | envelope |
| `depths.7` | 1 | 1 | envelope |
| `ladder.\1.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\1.legs_n` | 1 | 1 | envelope |
| `ladder.\1.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\1.sessions_n` | 1 | 1 | envelope |
| `ladder.\10.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\10.legs_n` | 1 | 1 | envelope |
| `ladder.\10.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\10.sessions_n` | 1 | 1 | envelope |
| `ladder.\2.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\2.legs_n` | 1 | 1 | envelope |
| `ladder.\2.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\2.sessions_n` | 1 | 1 | envelope |
| `ladder.\3.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\3.legs_n` | 1 | 1 | envelope |
| `ladder.\3.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\3.sessions_n` | 1 | 1 | envelope |
| `ladder.\4.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\4.legs_n` | 1 | 1 | envelope |
| `ladder.\4.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\4.sessions_n` | 1 | 1 | envelope |
| `ladder.\5.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\5.legs_n` | 1 | 1 | envelope |
| `ladder.\5.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\5.sessions_n` | 1 | 1 | envelope |
| `ladder.\6.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\6.legs_n` | 1 | 1 | envelope |
| `ladder.\6.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\6.sessions_n` | 1 | 1 | envelope |
| `ladder.\8.agree_with_census_n` | 1 | 1 | envelope |
| `ladder.\8.legs_n` | 1 | 1 | envelope |
| `ladder.\8.median_leg_bars` | 1 | 1 | envelope |
| `ladder.\8.sessions_n` | 1 | 1 | envelope |
| `population.all_dates_in_table` | 1 | 1 | envelope |
| `population.excluded_rollover.0` | 1 | 1 | envelope |
| `population.excluded_rollover.1` | 1 | 1 | envelope |
| `population.excluded_rollover.2` | 1 | 1 | envelope |
| `population.n_sessions` | 1 | 1 | envelope |
| `population.query` | 1 | 1 | envelope |
| `population.sessions.0` | 1 | 1 | envelope |
| `population.sessions.1` | 1 | 1 | envelope |
| `population.sessions.10` | 1 | 1 | envelope |
| `population.sessions.11` | 1 | 1 | envelope |
| `population.sessions.12` | 1 | 1 | envelope |
| `population.sessions.13` | 1 | 1 | envelope |
| `population.sessions.14` | 1 | 1 | envelope |
| `population.sessions.15` | 1 | 1 | envelope |
| `population.sessions.16` | 1 | 1 | envelope |
| `population.sessions.2` | 1 | 1 | envelope |
| `population.sessions.3` | 1 | 1 | envelope |
| `population.sessions.4` | 1 | 1 | envelope |
| `population.sessions.5` | 1 | 1 | envelope |
| `population.sessions.6` | 1 | 1 | envelope |
| `population.sessions.7` | 1 | 1 | envelope |
| `population.sessions.8` | 1 | 1 | envelope |
| `population.sessions.9` | 1 | 1 | envelope |
| `population.table` | 1 | 1 | envelope |
| `sessions_n` | 1 | 1 | envelope |
| `status` | 1 | 1 | envelope |
| `window.measured_min_of_day.0` | 1 | 1 | envelope |
| `window.measured_min_of_day.1` | 1 | 1 | envelope |
| `window.scan_min_of_day.0` | 1 | 1 | envelope |
| `window.scan_min_of_day.1` | 1 | 1 | envelope |
