# 07–09am Open — Status

**Last updated:** 2026-09-24 UTC  
**Current mode:** 7–8am baseline frozen; 8–9am descriptive module implemented; review before restructure

## Current state

- 7–8am pre-London baseline exists in `event_french_market_v4.py`.
- `event_measurer.py` has an active `pre_london` spec.
- The commented `early_london` template remains historical; the active implementation is `early_london_measurement.py` with `early_london_adapter.py`.
- `volume_filter_scanner.py` is a reusable general volume tool.
- A 7–8am baseline is frozen in `docs/7-8am-baseline.md` using the known-good 2026-08-10 session.
- The baseline command was run twice and produced identical parsed JSON.
- The existing scanner uses inclusive SQL end timestamps; this is documented for the future adapter.
- `SUMMARY.md`, `README.md`, and this status document define the starting point.

## Verified

- All three Python files in this folder compile successfully.
- The active pre-London scanner is documented as 06:45–07:50 UTC.
- The resistance sub-window is documented as 07:16–07:19 UTC.
- No source behavior was changed during the folder move.

## Verified 8–9am work

- `docs/8-9am-event-contract.md` defines the fixed descriptive 08:00–09:00 core and context windows.
- `early_london_measurement.py` passes the focused tests and runs against replaydata.duckdb.
- `early_london_adapter.py` produces a contract-valid normalized result.
- `docs/7-9am-study.md` records 20 candidates, 17 complete sessions, and 3 missing sessions.

## Pending

1. Review the 8–9am implementation during the cleanup checkpoint.
2. Decide whether future work should add a new time-window module; no new window is currently selected.

## Important boundaries

- Do not modify the active 7–8am baseline thresholds without evidence.
- Do not treat the commented `early_london` template as an implemented feature.
- Do not make predictive claims from the initial small sample.
- Keep generated JSON findings ignored by Git; do not delete them locally.
- Keep the in-progress 10–11am late-hour files out of this section work.
