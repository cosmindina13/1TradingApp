# [14] 6. Limits

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_all_sections_report.py`
- **Evidence:** `findings/start_of_hour_all.json`
- **Regenerate:** `render_all_sections_report.py`
- **Source report:** `report_start_of_hour_all_sections.md`
- **Already in HTML:** 0 of 0 table rows

---
## 6. Limits

- **n=17.** Every rate here is descriptive. 08:00 is a candidate.
- **First-bar sign is not the event's direction.** They are separate measurements and are stored in separate fields; a session can read `first bar UP` and still produce a DOWN event.
- **The null destroys pairing, not day-level trend.** A genuine lead/lag relationship that only exists on strongly trending days would still be partly preserved; this test cannot rule that out, and it is not claimed to.
- **No news, no event-day tagging.** Day types are unclassified, so a correlation driven only by, say, high-impact days is invisible here.
- **The 191pt 12:00 outlier on 2026-09-02 is flagged, not removed.** It sits in the 12:00 mean above.

---

*Pipeline: `scan_start_of_hour.py --all-anchors` → `findings/start_of_hour_all.json` → this report. The JSON retains raw bars and order-flow columns so new filters are re-slices, not rescans.*
