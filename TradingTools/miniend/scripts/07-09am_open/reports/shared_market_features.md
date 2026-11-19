# market_features — 07-09am

17 usable sessions (2026-07-30 -> 2026-09-15), 4 owned 30m windows, 68 window-rows, all COMPLETE.

## A · The 4 owned 30m windows

17 sessions x 4 windows = 68 rows; each cell is a mean over that window's own sessions (all COMPLETE).

| window (UTC) | regime | n | net pts mean | range pts mean | path pts mean | efficiency mean | vol mean | direction mix | strength mix |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 07:00-07:30 | europe_open | 17 | 1.43 | 52.50 | 315.66 | 0.420 | 147,107 | 8 up / 9 down | 1 FLAT · 9 LOW · 6 MED · 1 STRONG |
| 07:30-08:00 | europe_open | 17 | 5.01 | 49.74 | 282.93 | 0.470 | 105,780 | 8 up / 9 down | 2 FLAT · 6 LOW · 7 MED · 2 STRONG |
| 08:00-08:30 | london_open | 17 | 2.79 | 62.18 | 377.37 | 0.410 | 183,445 | 11 up / 6 down | 3 FLAT · 5 LOW · 8 MED · 1 STRONG |
| 08:30-09:00 | london_open | 17 | -13.37 | 52.59 | 317.79 | 0.480 | 133,414 | 6 up / 11 down | 2 FLAT · 5 LOW · 9 MED · 1 STRONG |

> Per-day rows are not printed; `shared/market_features.build_features` recomputes them from `replaydata.duckdb` and `build_all` persists them to `global_processed.market_features` as `market_features_30m/1` with the `config_hash` recorded.

## B · Regime comparison — europe_open vs london_open

london_open carries both more travel and more volume: range mean 57.38 vs 51.12 pts, volume mean 158,429 vs 126,444 contracts.

| regime | windows | n | net pts mean | net pts median | range pts mean | path pts mean | efficiency mean | vol mean | up / down |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| europe_open | 07:00_07:30, 07:30_08:00 | 34 | 3.22 | -2.62 | 51.12 | 299.29 | 0.450 | 126,444 | 16 / 18 |
| london_open | 08:00_08:30, 08:30_09:00 | 34 | -5.29 | 1.12 | 57.38 | 347.58 | 0.450 | 158,429 | 17 / 17 |

## C · Coverage — expected vs observed bars

4 windows x 17 sessions = 2,040 bar-windows: 2,040 expected bars, 2,040 observed, 0 missing, 0 duplicate, 4/4 windows COMPLETE.

| window | expected bar-windows | expected bars | observed bars | missing | duplicate | status |
| --- | --- | --- | --- | --- | --- | --- |
| 07:00-07:30 | 510 | 510 | 510 | 0 | 0 | all COMPLETE |
| 07:30-08:00 | 510 | 510 | 510 | 0 | 0 | all COMPLETE |
| 08:00-08:30 | 510 | 510 | 510 | 0 | 0 | all COMPLETE |
| 08:30-09:00 | 510 | 510 | 510 | 0 | 0 | all COMPLETE |

> These windows cover only the nominal 07:00-09:00 UTC span; 06:45-07:00 is `pre_european` 06:30_07:00 and 09:00-09:15 is `europe_active` 09:00_09:30.
