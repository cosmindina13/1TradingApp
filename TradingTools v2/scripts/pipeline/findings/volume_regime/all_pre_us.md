# Volume regime diagnostics

- Scope: `06:00-13:30 UTC` (end exclusive)
- Candidate sessions: **20**
- Resolution: `1min`

## One-hour regimes

| Regime | Complete sessions | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| pre_european | 17 | 4316.46 | 3910.52 | 334.23 | 12474.18 |
| europe_open | 17 | 4214.79 | 3838.55 | 468.08 | 8527.67 |
| london_open | 17 | 5280.97 | 4942.02 | 766.4 | 12651.4 |
| europe_active | 17 | 6225.59 | 6011.73 | 940.08 | 11842.37 |
| late_europe | 17 | 4355.34 | 4346.45 | 796.72 | 8380.55 |
| digestion | 17 | 4082.4 | 3933.43 | 548.03 | 7296.13 |
| pre_us_transition | 17 | 5658.53 | 5922.95 | 670.15 | 11174.6 |
| pre_us_final | 17 | 6844.58 | 6551.07 | 855.83 | 17315.4 |

## Mean change versus previous regime

| Transition | Change |
|---|---:|
| pre_european → europe_open | -2.36% |
| europe_open → london_open | 25.3% |
| london_open → europe_active | 17.89% |
| europe_active → late_europe | -30.04% |
| late_europe → digestion | -6.27% |
| digestion → pre_us_transition | 38.61% |
| pre_us_transition → pre_us_final | 20.96% |

## 30-minute diagnostic subwindows

| Window UTC | Complete sessions | Mean | Median |
|---|---:|---:|---:|
| 06:00-06:30 | 17 | 4455.33 | 3771.07 |
| 06:30-07:00 | 17 | 4177.59 | 3979.23 |
| 07:00-07:30 | 17 | 4903.57 | 4470.3 |
| 07:30-08:00 | 17 | 3526.0 | 3253.23 |
| 08:00-08:30 | 17 | 6114.83 | 5620.27 |
| 08:30-09:00 | 17 | 4447.12 | 4189.23 |
| 09:00-09:30 | 17 | 7494.02 | 7330.77 |
| 09:30-10:00 | 17 | 4957.16 | 4393.43 |
| 10:00-10:30 | 17 | 4807.96 | 4507.37 |
| 10:30-11:00 | 17 | 3902.71 | 4096.3 |
| 11:00-11:30 | 17 | 4070.62 | 3596.03 |
| 11:30-12:00 | 17 | 4094.17 | 4192.2 |
| 12:00-12:30 | 17 | 5841.58 | 5569.27 |
| 12:30-13:00 | 17 | 5475.48 | 5600.47 |
| 13:00-13:30 | 17 | 6844.58 | 6551.07 |

All figures are descriptive observed means, not predictive probabilities or trading thresholds.
