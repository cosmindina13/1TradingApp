# [03] 3. What happens after the event

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_start_of_hour_report.py`
- **Evidence:** `findings/start_of_hour.json`
- **Regenerate:** `render_start_of_hour_report.py`
- **Source report:** `report_start_of_hour.md`
- **Already in HTML:** 0 of 2 table rows

---
## 3. What happens after the event

| anchor | HELD (<50%) | PARTIAL (50–99%) | FULL (≥100%) | mean leg given back |
|---|---:|---:|---:|---:|
| 07:00 | 5/17 | 8/17 | 4/17 | 69.2% |
| 08:00 | 5/17 | 7/17 | 5/17 | 73.7% |

Consumption is anchored on **the event's own move**, not on price and not on the pre-anchor level. A denominator anchored on the anchor bar's close instead of the leg's true origin reads 100% on every single event — arithmetically forced and useless.
