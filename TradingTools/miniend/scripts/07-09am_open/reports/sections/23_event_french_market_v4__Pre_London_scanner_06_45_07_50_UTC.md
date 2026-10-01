# [23] Pre-London scanner — 06:45–07:50 UTC

> **PARTIAL** — some rows are already in the HTML; add only the missing ones.

- **Produced by:** `event_french_market_v4.py`
- **Evidence:** `findings/07-09am_tools_study.json`
- **Regenerate:** `render_tools_report.py`
- **Source report:** `reports/07-09am_tool_event_french_market_v4__per_session.md`
- **Already in HTML:** 2 of 19 table rows

---
## Pre-London scanner — 06:45–07:50 UTC

Sessions run: **17/17**

### Phase distribution

| phase | n | of 17 | rate |
|---|---:|:---:|---:|
| `BUILDUP` | 2 | 2/17 | 11.8% |
| `COORDINATED_SELL` | 7 | 7/17 | 41.2% |
| `NEUTRAL` | 3 | 3/17 | 17.6% |
| `RESISTANCE_TAG` | 5 | 5/17 | 29.4% |

### Confidence distribution

| confidence | sessions | of 17 | rate |
|---|---:|---:|---:|
| HIGH | 4 | 17 | 23.5% |
| NONE | 3 | 17 | 17.6% |
| PARTIAL | 3 | 17 | 17.6% |
| WATCH | 7 | 17 | 41.2% |

### Measurements

| measure | n | min | median | mean | max |
|---|---:|---:|---:|---:|---:|
| buildup (ticks) | 17 | 0 | 118.0 | 135.41 | 288.0 |
| sell as % of buildup | 8 | 38.2 | 100.95 | 145.95 | 400.0 |

> `sell as % of buildup` is measured on only **8 of 17** sessions. The other **9** emitted `null` because the buildup was under 14 ticks — dividing a reversal by a near-zero buildup is meaningless, so the tool suppresses it. That is a deliberate guard, not missing data, and the suppressed sessions are excluded from the median rather than counted as zero.

### Resistance tag — 07:16–07:19 (15-second bars)

- Sessions where resistance **detected**: **11/17** (64.7%)
- Total rejection hits across all sessions: **18**

### Peak-time distribution (5-minute buckets)

| bucket | sessions |
|---|---|
| 06:45 | 2 |
| 06:50 | 2 |
| 06:55 | 2 |
| 07:10 | 1 |
| 07:15 | 1 |
| 07:25 | 2 |
| 07:35 | 2 |
| 07:40 | 1 |
| 07:45 | 2 |

> Peak time is **spread across the whole 06:45–07:50 window** with no dominant bucket — the largest is 2 sessions. A peak is also not an event: every session has a highest point inside 65 minutes. Read the phase distribution, not the peak count.

---
