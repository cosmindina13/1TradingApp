# PROGRESS — add `bands` + `events` to the 12-1pm and 1-230pm chart payloads

## State

- [ ] 12-1pm_open/chart/build_1200_payload.py  — bands + events
- [ ] 1-230pm_open/chart/build_1230_payload.py — NEW file (payload emitter; the section's
      existing emitter is chart/build_1230_chart.py, which also builds the legacy plotly page)

## Evidence found (inspected, not assumed)

### 12-1pm_open
- `findings/` holds ZERO json (only .gitkeep-free dir does not exist) — evidence is in `reports/`:
  - `reports/event_1200_events.json` 17 dates + `population`; per date
    `{opening{shape,first_leg,window_range_pts,biggest_bar_hm,...}, reversal{turn_minute,
    leg_direction,reached,hold_minutes,...}, close{leg_start_hm,leg_direction,against_market,
    biggest_bar_hm,recovery,close_bars}, census[60]}`.
  - `reports/event_1200_major_moves.json` 17 dates + `population`; per date per fractal window
    (2/3/5) `{direction, legs, major, conclusions[{start_hm,end_hm,direction,is_major,
    size_pct_of_section,concluded...}]}`.
- Published clock windows (the detectors that WROTE those files):
  `pipelines/run_events.py` SCAN 11:50-13:10, OPEN 12:00-12:30, MID 12:00-13:00,
  CLOSE 12:45-13:10, DIR 12:15-12:45;
  `pipelines/run_major_moves.py` WINDOW scan 11:40-13:00, major 12:00-13:00.
- `global_processed.duckdb`: section_findings has 34 rows for section_id '12-1pm'
  (tool 'events' 17, tool 'major_moves' 17); `window_catalog` exists but is EMPTY (0 rows).

### 1-230pm_open
- `findings/<date>_event_data.json` x17, homogeneous: `modules{1300_open 13:00-13:30,
  1330_mid 13:30-14:00, 1400_hour 14:00-14:25, 1425_close 14:25-14:30}` all COMPLETE,
  `excluded_minutes [865,869]` (14:25-14:29 settlement ramp, excluded_note present),
  `consumption{wide_event(start/peak, 12:0x-12:5x = OUTSIDE this frame), wipe(wipe_time,
  consumed_at_time, consumed_in_frame)}`, `phase{result.spike(utc 13:00, direction,
  is_real_spike), windows{flow[720,780], event_minute[780,781], post[781,827], priming_lo 775}}`.
- `event_data/normalized_15s/<date>.json` — normalizer windows (afternoon_surge 12:58-13:15 …).
- `event_data/normalized/<module>/<date>.json` — per-module normalized measurement windows.

## Notes
- Existing payload keys/values must not change: 1230 keeps its published trailing-30 1.3x mask
  (400 spikes); 1200 keeps cross-day SPIKE_X=2.0 (82 spikes).
