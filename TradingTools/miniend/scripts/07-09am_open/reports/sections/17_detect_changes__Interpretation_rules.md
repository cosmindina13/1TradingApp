# [17] Interpretation rules

> **PENDING** — not in the HTML yet.

- **Produced by:** `detect_changes.py`
- **Evidence:** `findings/07-09am_scan.prev.json vs current`
- **Regenerate:** `detect_changes.py`
- **Source report:** `reports/07-09am_changes.md`
- **Already in HTML:** 0 of 0 table rows

---
## Interpretation rules

- A new cluster at the same range with a higher day count = the pattern is strengthening as n grows.
- A cluster that disappears as n grows = it was noise, or the window shifted. Either way it is no longer citable.
- A cluster that appears only at 2–3 days is **not** a finding yet; it is a candidate to keep collecting.
- Re-run the chance test before promoting any range to a rule. The current best volume minute tested at P=0.977 against random placement — indistinguishable from chance.
