# [04] 4. Leg count — the user's 2–5 expectation

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_start_of_hour_report.py`
- **Evidence:** `findings/start_of_hour.json`
- **Regenerate:** `render_start_of_hour_report.py`
- **Source report:** `report_start_of_hour.md`
- **Already in HTML:** 0 of 7 table rows

---
## 4. Leg count — the user's 2–5 expectation

Counted by `shared/zigzag.detect_zigzag` across the whole fetched span, so a future filter can re-slice it.

| legs | 07:00 | 08:00 |
|---:|---:|---:|
| 1 | 2/17 | 3/17 |
| 2 | 1/17 | 6/17 |
| 3 | 3/17 | 1/17 |
| 4 | 4/17 | 3/17 |
| 5 | 2/17 | 2/17 |
| 6 | 4/17 | 2/17 |
| 8 | 1/17 | 0/17 |

The expected 2–5 band holds at **both** anchors; sessions reaching 6+ are the volatile days, and a count of 1 means a single clean run. This is the measurement most likely to survive a larger sample, because it is a distribution rather than a binary.
