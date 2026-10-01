# [08] Verdict at a glance

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_start_of_hour_report.py`
- **Evidence:** `findings/start_of_hour.json`
- **Regenerate:** `render_start_of_hour_report.py`
- **Source report:** `report_start_of_hour.md`
- **Already in HTML:** 0 of 6 table rows

---
## Verdict at a glance

| question | answer | verdict |
|---|---|---|
| First event bar at **07:00** | UP 7/17 (41.2%) | ❌ chance |
| First event bar at **08:00** | UP 13/17 (76.5%) | ⚠️ see ladder |
| Does the same test survive a 2–4 min tolerance? | **07:00 no, 08:00 yes** | **the two hours are not interchangeable** |
| Coin flip pooled across both hours | ~59% UP | ❌ pooling destroys it |
| Consumption of the event | see ladder below | ✅ usable |
| Volume-conditioned coin flip | split published as a ladder | **the surviving form** |
