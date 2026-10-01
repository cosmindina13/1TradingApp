# [02] 2. Linking the coin flip to volume — the surviving form

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_start_of_hour_report.py`
- **Evidence:** `findings/start_of_hour.json`
- **Regenerate:** `render_start_of_hour_report.py`
- **Source report:** `report_start_of_hour.md`
- **Already in HTML:** 0 of 4 table rows

---
## 2. Linking the coin flip to volume — the surviving form

Pooled, the first bar is a coin flip, as it has been three separate times before in this project. The user's hypothesis is that **conditioning on volume** gives it an edge. That is tested here as a two-way split on the event bar's volume relative to the **15-minute pre-window mean**, published as a threshold ladder because the cutoff is not a measured quantity.

| vol ratio | 07:00 HIGH-vol | 07:00 LOW-vol | 08:00 HIGH-vol | 08:00 LOW-vol |
|---:|---:|---:|---:|---:|
| ≥1.5 | 5/10 (50.0%) | 2/7 (28.6%) | 13/15 (86.7%) | 0/2 (0.0%) |
| ≥2.0 | 5/9 (55.6%) | 2/8 (25.0%) | 12/14 (85.7%) | 1/3 (33.3%) |
| ≥2.5 | 2/3 (66.7%) | 5/14 (35.7%) | 10/12 (83.3%) | 3/5 (60.0%) |
| ≥3.0 | 1/2 (50.0%) | 6/15 (40.0%) | 10/12 (83.3%) | 3/5 (60.0%) |

**The 08:00 effect is concentrated in high-volume sessions** (87% UP at ≥1.5×, 83% even at ≥3.0×) while its low-volume sessions are near chance. This is the user's hunch, supported in the only place it can be supported. It is **not** a claim about all start-of-hours: at 07:00 the same split shows nothing.

### Why terciles were dropped

The first implementation bucketed the event bar into **volume terciles of the session**. That split is structurally incapable of discriminating: the event bar is by definition the heaviest bar around the anchor, so it landed in the top tercile on **14 of 17** sessions. A flag that fires on ~85% of its own population carries no information — and it is the quieter, more dangerous twin of a dead field, because the number looks reasonable. A **threshold** on the ratio splits the sample; terciles do not.
