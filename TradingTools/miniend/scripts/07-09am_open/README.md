# 07–09am Open

This section is the working area for the quieter 7–9am NQ research period.

## Current state

- 7–8am pre-London baseline: frozen and reproducible.
- 8–9am early-London descriptive module: implemented, normalized, and studied across 17 complete sessions.
- 9–10am: separate section.

Read `SUMMARY.md` for the file audit, reusable measurements, known gaps, and recommended development order.

## Files

- `event_french_market_v4.py` — calibrated 06:45–07:50 pre-London reference scanner.
- `event_measurer.py` — spec-driven event measurement engine; its historical `early_london` example remains commented out and is not the active 8–9am implementation.
- `early_london_measurement.py` — active descriptive 08:00–09:00 module with coverage, measurements, features, labels, and warnings.
- `early_london_adapter.py` — maps the descriptive result to `miniend.result/1.0`.
- `tests/` — focused boundary, coverage, and adapter tests.
- `docs/8-9am-event-contract.md` and `docs/7-9am-study.md` — contract and descriptive evidence.
- `SUMMARY.md` — current section handoff and development map.
- `PLAN.md` — ordered implementation tasks and acceptance gates.
- `STATUS.md` — current verified state and next action.

## Navigation

```text
README.md → SUMMARY.md → PLAN.md → STATUS.md → implementation/tests
```

All times are UTC. Market data comes from the canonical DuckDB store. Generated findings belong in the section findings/output area and are ignored by Git; do not treat them as source code.
