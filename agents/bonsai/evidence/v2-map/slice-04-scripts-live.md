# Slice S04 — TradingTools v2/scripts/live/

Date: 2026-12-12 UTC — **COORDINATOR VERIFIED 2026-12-12** (listings exact vs disk; all quotes verbatim; NO SOURCE FOUND discipline correct)

Area: `TradingTools v2/scripts/live/` (actual dir name contains a space: "TradingTools v2")

| path | type | purpose (one line, sourced) | evidence (short quote) | top-level file names |
|---|---|---|---|---|
| TradingTools v2/scripts/live/ | dir | Area extracted at G1 before any archive | `.role`: "A2 — extracted at G1 BEFORE any archive" | — |
| live/.role | file | NO SOURCE FOUND (content is a provenance note, not a purpose) | file content: "A2 — extracted at G1 BEFORE any archive" | — |
| live/event-list.md | file | Pre-London event quick checklist (30-second live-event checks) | H1: "# 🦝 Pre-London Event Quick Checklist"; "check these 3 things in 30 seconds. If all 3 fire → event is live" | — |
| live/event-classifier/ | dir | event phase classifier plan/status + measure scripts | `.role`: "event phase classifier plan/status + measure scripts" | `.role`, `event_phase_classifier_plan.md`, `event_phase_classifier_status.md`, `measure_0900_event.py`, `measure_event_bars.py` |
| live/query-ai/ | dir | LIVE query scripts (plus 2 delete candidates) | `.role`: "LIVE query scripts: _raccoon_query.py, session_startup.py (+ 2 delete candidates)" | `.role`, `_raccoon_query.py`, `benchmark_subagent.py`, `session_startup.py`, `TOOL-ISSUES.md` |
| live/scribe/ | dir | Bonsai owns the whole note cycle — query, deduce, file | `scribe_pro.py` docstring: "Scribe PRO: Bonsai owns the whole note cycle — query, deduce, file." (no `.role` present) | `scribe_pro.py`, `scribe_pro_prompt.md` |

## Supporting docstring quotes (main scripts)

- `event-classifier/measure_event_bars.py`: "Measure average buildup/sell durations for the 09:00 UTC event across all NQ sessions."
- `event-classifier/measure_0900_event.py`: "Full 09:00 UTC event analysis: per-day direction, surge, timing."
- `query-ai/_raccoon_query.py`: "Raccoon Query Template — reusable replay data queries."
- `query-ai/session_startup.py`: "Gathers pre-session market data from replaydata.duckdb, writes daily-checks markdown."
- `scribe/scribe_pro.py`: "Scribe PRO: Bonsai owns the whole note cycle — query, deduce, file."

## Discrepancies / uncertain

- No `.role` file exists in `scribe/` — purpose taken from `scribe_pro.py` docstring only.
- `query-ai/.role` lists "(+ 2 delete candidates)" but does not name them; the only other files present are `benchmark_subagent.py` and `TOOL-ISSUES.md` (not asserted as the candidates).
- `live/.role` content ("A2 — extracted at G1 BEFORE any archive") states extraction provenance, not a functional purpose — no other source (no README) states a purpose for the area itself.
- `__pycache__/` directories exist in `event-classifier/` and `query-ai/` (directories, excluded from file-name lists; not recursed into).
- Depth limited to one level: files inside subdirectories (e.g. `event_classifier_plan.md` contents, `scribe_pro_prompt.md`) not inspected beyond their docstring/first-line evidence above.
