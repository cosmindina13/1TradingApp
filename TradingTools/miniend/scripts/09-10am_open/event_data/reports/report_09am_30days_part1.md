# 09–10am All-Available-Days Evidence Report

- Scope: `20` available NQ session dates
- UTC date range: `2026-07-30` through `2026-09-15`
- Resolution (per module): 09:00–09:10 Opening: 1min; 09:15–10:00 Structure: 1min; 09:19 Drop: 1min; BOX / FLAG: 1min; Sustained legs (09:00–10:00): 1min; Phase classifier (08:45–10:00): 1min; London-open engine (08:45–09:15): 15sec; 15-second normalized surge (08:58–09:15): 15sec
- Time basis: UTC
- Source: normalized `event_data/normalized/` records
- Status: descriptive evidence; not predictive

## Coverage and valid denominators

Percentages below use complete records only. Missing/partial records remain visible but do not enter the denominator.

| Module | Candidate dates | Complete | Missing/partial | Valid denominator |
|---|---:|---:|---:|---:|
| 09:00–09:10 Opening | 20 | 17 | 3 | 17 |
| 09:15–10:00 Structure | 20 | 17 | 3 | 17 |
| 09:19 Drop | 20 | 17 | 3 | 17 |
| BOX / FLAG | 20 | 17 | 3 | 17 |
| Sustained legs (09:00–10:00) | 20 | 17 | 3 | 17 |
| Phase classifier (08:45–10:00) | 20 | 17 | 3 | 17 |
| London-open engine (08:45–09:15) | 20 | 17 | 3 | 17 |
| 15-second normalized surge (08:58–09:15) | 20 | 16 | 4 | 16 |

## 09:00–09:10 opening evidence

### Pattern distribution

| Pattern | Count | Rate |
|---|---:|---:|
| `CONTINUATION` | 7 | 41.2% |
| `REV_V_SHAPE` | 5 | 29.4% |
| `V_SHAPE` | 3 | 17.6% |
| `FH_FLAT_SH_MOVE` | 1 | 5.9% |
| `FH_MOVE_SH_FLAT` | 1 | 5.9% |

### Direction and volume evidence

| First-half direction | Count | Rate |
|---|---:|---:|
| `UP` | 9 | 52.9% |
| `DOWN` | 8 | 47.1% |

- SH/FH volume ratio: {"count": 17, "mean": 0.89, "median": 0.8, "min": 0.65, "max": 2.09}
- Interpretation: the stored FH/SH split is descriptive; resistance/flow identity is not promoted to a universal signal.

### Resistance and flow timing

| Evidence | Time | Count | Rate among complete opening records |
|---|---|---:|---:|
| Resistance | `09:05` | 3 | 17.6% |
| Resistance | `09:06` | 10 | 58.8% |
| Resistance | `09:07` | 2 | 11.8% |
| Resistance | `09:09` | 2 | 11.8% |
| Flow | `09:05` | 2 | 11.8% |
| Flow | `09:06` | 2 | 11.8% |
| Flow | `09:07` | 5 | 29.4% |
| Flow | `09:08` | 4 | 23.5% |
| Flow | `09:09` | 3 | 17.6% |

## 09:15–10:00 structure evidence

### Pattern distribution

| Pattern | Count | Rate |
|---|---:|---:|
| `A_TREND_CONTINUATION` | 11 | 64.7% |
| `B_CHOP_RECOVERY_DROP` | 6 | 35.3% |

- Chop count: {"count": 17, "mean": 2.24, "median": 2.0, "min": 1.0, "max": 4.0}
- Final-drop timing:
  - `09:30`: 1 (5.9%)
  - `09:35`: 1 (5.9%)
  - `09:40`: 2 (11.8%)
  - `09:45`: 1 (5.9%)
  - `09:50`: 8 (47.1%)
  - `09:55`: 4 (23.5%)
- Interpretation: final-drop timing is variable; it should not be treated as a fixed event rule without a separate study.

## 09:19 drop evidence

### Category

| Category | Count | Rate |
|---|---:|---:|
| `BIG` | 7 | 41.2% |
| `NONE` | 6 | 35.3% |
| `SMALL` | 3 | 17.6% |
| `MODERATE` | 1 | 5.9% |

### Range and aftermath

| Dimension | Label | Count | Rate |
|---|---|---:|---:|
| Range | `NARROW` | 11 | 64.7% |
| Range | `WIDE` | 6 | 35.3% |
| Aftermath | `MIXED` | 8 | 47.1% |
| Aftermath | `REVERSAL_UP` | 5 | 29.4% |
| Aftermath | `CONTINUES_DOWN` | 4 | 23.5% |

- Interpretation: 09:19 is a named event with a local threshold set. The legacy `prediction` field is retained as evidence only and is not counted as an outcome claim.

## BOX / FLAG evidence

- Sessions with at least one box: **5 (29.4%)**
- Total detected boxes: **7**
- Box count distribution: `{0: 12, 1: 3, 2: 2}`
- Interpretation: BOX/FLAG remains event-specific and carries the documented known band-tracking defect; no repair is implied by this report.

## Global volume-spike context

Candidate boundary: `1.3x` the same-window historical mean. This is a visibility marker, not a tuned filter.

| UTC window | Mean baseline ratio | High-volume candidate sessions |
|---|---:|---:|
| `09:00:00`–`10:00:00` | 1.0 | 4 |
| `09:30:00`–`10:00:00` | 1.0 | 6 |

### Exact 1-minute spike episodes

Contiguous 1-minute bars at or above 1.3x the preceding 30-minute average.

| Session | Start UTC | End UTC | Duration | Peak volume | Mean volume |
|---|---|---|---:|---:|---:|
| `2026-08-04` | `2026-08-04T09:46:00` | `2026-08-04T09:46:00` | 1 min | 9542.0 | 9542.0 |
| `2026-08-06` | `2026-08-06T09:15:00` | `2026-08-06T09:15:00` | 1 min | 13917.0 | 13917.0 |
| `2026-08-07` | `2026-08-07T09:30:00` | `2026-08-07T09:30:00` | 1 min | 6921.0 | 6921.0 |
| `2026-08-07` | `2026-08-07T09:36:00` | `2026-08-07T09:36:00` | 1 min | 7793.0 | 7793.0 |
| `2026-08-07` | `2026-08-07T09:49:00` | `2026-08-07T09:49:00` | 1 min | 5986.0 | 5986.0 |
| `2026-08-10` | `2026-08-10T09:50:00` | `2026-08-10T09:50:00` | 1 min | 5629.0 | 5629.0 |
| `2026-08-12` | `2026-08-12T09:30:00` | `2026-08-12T09:30:00` | 1 min | 5351.0 | 5351.0 |
| `2026-08-12` | `2026-08-12T09:58:00` | `2026-08-12T09:58:00` | 1 min | 3832.0 | 3832.0 |
| `2026-08-14` | `2026-08-14T09:05:00` | `2026-08-14T09:05:00` | 1 min | 8608.0 | 8608.0 |
| `2026-08-17` | `2026-08-17T09:34:00` | `2026-08-17T09:34:00` | 1 min | 6039.0 | 6039.0 |
| `2026-08-18` | `2026-08-18T09:10:00` | `2026-08-18T09:10:00` | 1 min | 19644.0 | 19644.0 |
| `2026-08-18` | `2026-08-18T09:55:00` | `2026-08-18T09:55:00` | 1 min | 11067.0 | 11067.0 |
| `2026-08-19` | `2026-08-19T09:51:00` | `2026-08-19T09:51:00` | 1 min | 6767.0 | 6767.0 |
| `2026-08-20` | `2026-08-20T09:18:00` | `2026-08-20T09:18:00` | 1 min | 16829.0 | 16829.0 |
| `2026-08-20` | `2026-08-20T09:44:00` | `2026-08-20T09:44:00` | 1 min | 12757.0 | 12757.0 |
| `2026-08-20` | `2026-08-20T09:46:00` | `2026-08-20T09:46:00` | 1 min | 14958.0 | 14958.0 |
| `2026-08-21` | `2026-08-21T09:31:00` | `2026-08-21T09:31:00` | 1 min | 9861.0 | 9861.0 |
| `2026-08-21` | `2026-08-21T09:51:00` | `2026-08-21T09:51:00` | 1 min | 9158.0 | 9158.0 |
| `2026-09-01` | `2026-09-01T09:05:00` | `2026-09-01T09:11:00` | 7 min | 4139.0 | 2780.71 |
| `2026-09-01` | `2026-09-01T09:27:00` | `2026-09-01T09:27:00` | 1 min | 3095.0 | 3095.0 |
| `2026-09-01` | `2026-09-01T09:30:00` | `2026-09-01T09:30:00` | 1 min | 2803.0 | 2803.0 |
| `2026-09-01` | `2026-09-01T09:49:00` | `2026-09-01T09:49:00` | 1 min | 2644.0 | 2644.0 |
| `2026-09-02` | `2026-09-02T09:55:00` | `2026-09-02T09:57:00` | 3 min | 1405.0 | 1213.67 |
| `2026-09-02` | `2026-09-02T09:59:00` | `2026-09-02T09:59:00` | 1 min | 1065.0 | 1065.0 |
| `2026-09-15` | `2026-09-15T09:14:00` | `2026-09-15T09:14:00` | 1 min | 19786.0 | 19786.0 |
| `2026-09-15` | `2026-09-15T09:28:00` | `2026-09-15T09:30:00` | 3 min | 21308.0 | 19093.67 |
| `2026-09-15` | `2026-09-15T09:38:00` | `2026-09-15T09:38:00` | 1 min | 18222.0 | 18222.0 |

### 15-second comparison availability

- `bars_15sec` coverage for 09:00–10:00: **17/20 dates**
- Expected 15-second bars per covered date: **40**
- Interpretation: Coverage/context only. It is not mixed into 1-minute detector labels or thresholds.

## Prior-session / current-pattern association

Immediate previous available replay session versus current 09:15–10:00 pattern. Descriptive only.

| Previous direction | Current direction | Pattern | Count |
|---|---|---|---:|
| `DOWN` | `DOWN` | `A_TREND_CONTINUATION` | 2 |
| `DOWN` | `DOWN` | `B_CHOP_RECOVERY_DROP` | 1 |
| `DOWN` | `UP` | `A_TREND_CONTINUATION` | 1 |
| `DOWN` | `UP` | `B_CHOP_RECOVERY_DROP` | 1 |
| `UP` | `DOWN` | `A_TREND_CONTINUATION` | 4 |
| `UP` | `UP` | `A_TREND_CONTINUATION` | 2 |
| `UP` | `UP` | `B_CHOP_RECOVERY_DROP` | 2 |

- Spearman previous/current direction: `0.0976`
- Spearman previous direction vs `A_TREND_CONTINUATION`: `0.1581`
- Interpretation: this is association evidence, not predictive probability.

## 15-second normalized surge (08:58–09:15 UTC)

Baseline 0% = 08:58 close, peak = 100%. Produced by the reusable normalizer on `bars_15sec`.

| Status | Sessions |
|---|---:|
| `COMPLETE` | 16 |
| `MISSING_DATA` | 3 |
| `NO_SURGE` | 1 |

- Event range (ticks): {"count": 16, "mean": 111.5, "median": 107.5, "min": 30.0, "max": 227.0}
- Sessions that broke below the 08:58 baseline: **10/16**
- Within-range drop only: {"count": 6, "mean": 46.48, "median": 46.55, "min": 11.3, "max": 77.2}
- Peak minute distribution: `{'09:12': 1, '09:00': 3, '09:06': 2, '09:14': 1, '09:04': 1, '09:03': 1, '09:01': 2, '09:05': 2, '09:10': 1, '09:11': 1, '09:02': 1}`
- Note: a drop above 100% of the event range means price moved back past the baseline, so the within-range average deliberately excludes those sessions.

## Cross-event combinations

| 09:00–09:10 | 09:15–10:00 | Count |
|---|---|---:|
| `CONTINUATION` | `A_TREND_CONTINUATION` | 5 |
| `REV_V_SHAPE` | `A_TREND_CONTINUATION` | 3 |
| `V_SHAPE` | `B_CHOP_RECOVERY_DROP` | 2 |
| `REV_V_SHAPE` | `B_CHOP_RECOVERY_DROP` | 2 |
| `CONTINUATION` | `B_CHOP_RECOVERY_DROP` | 2 |
| `V_SHAPE` | `A_TREND_CONTINUATION` | 1 |
| `FH_FLAT_SH_MOVE` | `A_TREND_CONTINUATION` | 1 |
| `FH_MOVE_SH_FLAT` | `A_TREND_CONTINUATION` | 1 |

This table is descriptive co-occurrence only. It is not a conditional prediction table and has not been tested for future outcomes.

## Data-quality notes

- Candidate records: **160**
- Complete records: **135**
- Missing/partial records: **25**
- Existing scanner labels and thresholds are preserved; this report does not change them.
- Percentages are observed rates, not probabilities or recommendations.
