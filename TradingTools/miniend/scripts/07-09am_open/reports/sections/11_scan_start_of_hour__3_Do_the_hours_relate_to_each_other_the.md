# [11] 3. Do the hours relate to each other? — the correlation question

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_all_sections_report.py`
- **Evidence:** `findings/start_of_hour_all.json`
- **Regenerate:** `render_all_sections_report.py`
- **Source report:** `report_start_of_hour_all_sections.md`
- **Already in HTML:** 0 of 11 table rows

---
## 3. Do the hours relate to each other? — the correlation question

Agreement of first-event-bar direction between two hours. 50% is the no-relationship line.

| pair | same direction | gap |
|---|---:|---:|
| 07:00 vs 08:00 | 8/16 (50.0%) | 1h |
| 08:00 vs 09:00 | 8/17 (47.1%) | 1h |
| 09:00 vs 10:00 | 10/17 (58.8%) | 1h |
| 10:00 vs 11:00 | 10/16 (62.5%) | 1h |
| 11:00 vs 12:00 | 6/16 (37.5%) | 1h |
| 07:00 vs 09:00 | 9/16 (56.2%) | 2h |
| 08:00 vs 10:00 | 7/17 (41.2%) | 2h |
| 09:00 vs 11:00 | 5/16 (31.2%) | 2h |
| 10:00 vs 12:00 | 9/17 (52.9%) | 2h |

### Against a shuffled null — **no correlation survives**

Real markets are not independent minute to minute: a trending day makes neighbouring hours agree for boring reasons. So the null here **shuffles each day's sequence of hour-signs**, which destroys the pairing while preserving each day's overall up/down bias. If a real link exists it must beat that.

| lag | best observed | null median | null 95th | P(random ≥ observed) |
|---:|---:|---:|---:|---:|
| 1h | 62% | 65% | 76% | **0.663** |
| 2h | 56% | 62% | 76% | **0.834** |

**Verdict: the best hour-to-hour agreement (62%) is not merely non-significant — it is BELOW the shuffled null median (65%).** Real, non-shuffled data is doing *worse* than a day with its hours randomly rearranged. The apparent 59–62% adjacent-hour agreement is not a relationship; it is the same session counted twice.

This is a **negative result, and it is a complete answer.** The start-of-hour event does not propagate from one hour to the next. Each hour must be read on its own; you cannot infer 10:00 from 09:00.
