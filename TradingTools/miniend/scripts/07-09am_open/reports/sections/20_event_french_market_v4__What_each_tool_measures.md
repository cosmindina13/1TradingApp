# [20] What each tool measures

> **PENDING** — not in the HTML yet.

- **Produced by:** `event_french_market_v4.py`
- **Evidence:** `findings/07-09am_tools_study.json`
- **Regenerate:** `render_tools_report.py`
- **Source report:** `reports/07-09am_tool_event_french_market_v4__per_session.md`
- **Already in HTML:** 0 of 1 table rows

---
## What each tool measures

| tool | window | what it measures |
|---|---|---|
| `event_french_market_v4.py` | 06:45-07:50 UTC | One named event: buildup -> peak -> 15s resistance tag -> coordinated sell. |

> **Retired 2026-09-30.** `early_london_measurement.py`, `early_london_adapter.py`, `event_measurer.py` and `volume_filter_scanner.py` were removed from this section. The first two were redundant with the 30-minute feature table, which already covers 06:00-13:00 across all 17 sessions with the same net/range/path/efficiency/volume fields; `event_measurer.py` was byte-identical to `event_french_market_v4.py`; the volume scanner's cross-day results are frozen in `findings/07-09am_volume_scanner.json` and still render in the main report as section 3b.

---
