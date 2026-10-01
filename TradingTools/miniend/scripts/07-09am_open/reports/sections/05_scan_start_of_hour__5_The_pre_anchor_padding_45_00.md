# [05] 5. The pre-anchor padding (:45 → :00)

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_start_of_hour_report.py`
- **Evidence:** `findings/start_of_hour.json`
- **Regenerate:** `render_start_of_hour_report.py`
- **Source report:** `report_start_of_hour.md`
- **Already in HTML:** 0 of 2 table rows

---
## 5. The pre-anchor padding (:45 → :00)

The user's observation that padding is 'sometimes bigger than the event itself' is measured on its own scale, as a fraction of each session's own pre-window range — never a fixed point floor, which would quietly split the sample into buzzy days and dead days.

| anchor | padding AGREES with event direction |
|---|---:|
| 07:00 | 11/17 (64.7%) |
| 08:00 | 10/17 (58.8%) |

Roughly two sessions in three load in the **opposite** direction to the event. The padding is a contrarian tell, not a leading one.
