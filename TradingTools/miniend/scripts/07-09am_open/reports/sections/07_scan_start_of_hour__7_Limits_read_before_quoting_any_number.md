# [07] 7. Limits — read before quoting any number above

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_start_of_hour_report.py`
- **Evidence:** `findings/start_of_hour.json`
- **Regenerate:** `render_start_of_hour_report.py`
- **Source report:** `report_start_of_hour.md`
- **Already in HTML:** 0 of 0 table rows

---
## 7. Limits — read before quoting any number above

- **n=17. Descriptive only.** 08:00 reaches p=0.013, which is a *candidate*, not a rule. `detect_changes.py` tracks it as the population grows; a percentage move at a fixed count is denominator noise, not a finding.
- **Two hours, one sample.** 07:00 and 08:00 are the only anchors measured here. 09:00–12:00 are declared in `shared/anchors.py` but **not yet scanned** — do not generalise this report to them.
- **The event bar's sign is not the event's direction.** A session reading `first bar UP` can still produce a DOWN event whose origin sat above. These are separate measurements and are kept in separate fields deliberately.
- **Outliers are flagged, never deleted.** An event far outside the population's own spread is marked so it cannot quietly dominate a mean; deciding whether it is a real dislocation or a bad print is a call for the chart, not for the report.
- **No null model has been run on the volume split yet.** The 87% HIGH-volume cell at 08:00 is *not* yet tested against random placement, and until it is, it is a description, not a signal.

---

*Pipeline: `scan_start_of_hour.py` → `findings/start_of_hour.json` → `render_start_of_hour_report.py`. The JSON keeps the raw 1-min bars and order-flow columns (`delta`, `cvd`, `book_imbalance_0_5`, `liquidity_score_0_10`) so a future filter is usually a re-slice of stored data, not a rescan.*
