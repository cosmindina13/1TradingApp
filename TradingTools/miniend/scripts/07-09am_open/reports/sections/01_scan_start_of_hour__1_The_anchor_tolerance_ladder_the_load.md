# [01] 1. The anchor-tolerance ladder — the load-bearing result

> **PENDING** — not in the HTML yet.

- **Produced by:** `scan_start_of_hour.py + render_start_of_hour_report.py`
- **Evidence:** `findings/start_of_hour.json`
- **Regenerate:** `render_start_of_hour_report.py`
- **Source report:** `report_start_of_hour.md`
- **Already in HTML:** 0 of 6 table rows

---
## 1. The anchor-tolerance ladder — the load-bearing result

The event is sometimes 2–4 minutes late, so the search window is widened around the anchor. **A signal that exists at one rung and not another is a strong but infrequent event, not a frequent one** — the two support completely different decisions, so all three rungs are published and none is chosen silently.

| anchor | tolerance | complete | first bar UP | p vs 50% |
|---|---:|---:|---:|---:|
| 07:00 | ±0m | 17/17 | 7/17 (41.2%) | 0.629 |
| 07:00 | ±2m | 17/17 | 6/17 (35.3%) | 0.332 ← **weakens** |
| 07:00 | ±4m | 17/17 | 9/17 (52.9%) | 1.000 ← **weakens** |
| 08:00 | ±0m | 17/17 | 13/17 (76.5%) | 0.049 |
| 08:00 | ±2m | 17/17 | 14/17 (82.4%) | 0.013 ← **strengthens** |
| 08:00 | ±4m | 17/17 | 14/17 (82.4%) | 0.013 ← **strengthens** |

**Read it as a contrast, not two results.** 07:00 starts at 41.2% and **lands on chance** (52.9%, p=1.000) once the 2–4 min flexibility is allowed. 08:00 starts near the line at 76.5% (p=0.049) and **strengthens** to 82.4% (p=0.013) on the same relaxation. The same test run on the same engine, one hour apart, gives opposite answers. That is the finding: **the 08:00 event is real, the 07:00 one is not**, and a single pooled 'start-of-hour coin flip' would have averaged two opposite findings into noise.
