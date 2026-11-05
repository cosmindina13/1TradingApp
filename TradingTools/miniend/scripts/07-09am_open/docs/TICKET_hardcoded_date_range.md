# TICKET — 07–09am: hardcoded date range in `pipelines/scan_07_00am_opening.py`

**Status:** OPEN · **Filed:** 2026-11-05 · **Owner:** unassigned · **Do NOT fix today.**

## Symptom (measured, reproducible)

`TradingTools/miniend/scripts/shared/tests/tests/test_population.py::test_no_live_tool_inlines_a_date_range`
fails with:

```
AssertionError: date range reintroduced in: ['07-09am_open/pipelines/scan_07_00am_opening.py']
```

The guard test greps live tools for the literal pattern `bucket >= '20\d\d-\d\d-\d\d'`.
`07-09am_open/pipelines/scan_07_00am_opening.py` still contains it, i.e. that consumer
**re-inlines its own date window** instead of sourcing the population from
`shared/population.py`.

## Why it matters (and why it is NOT urgent)

- A hardcoded range silently drops sessions outside it — the exact bug class that cost the
  09–10am section three real September sessions (see `shared/tests/test_population.py`
  docstring: "the three real sessions the old range threw away").
- It is **contained**: 07–09am has its own published numbers and its own tests; nothing in
  09–10am reads it. No cross-section contamination.
- The 09–10am V2 migration (2026-11-05) deliberately did **not** touch 07–09am.

## Scope of the fix when the time comes

1. `07-09am_open/pipelines/scan_07_00am_opening.py` — replace the literal range with
   `shared/population.usable_sessions(conn, "bars_1min")` (same call every other consumer uses).
2. Re-run the 07–09am section: `python run_section.py --check` + its tests + the shared suite.
3. Prove the published numbers: snapshot the report before/after and diff. If the population
   grows (sessions that were being dropped), the numbers **will** move — that is the point,
   but it needs its own review, not a silent commit.
4. Then remove the `xfail` marker that currently sits on
   `test_no_live_tool_inlines_a_date_range` in `shared/tests/test_population.py`
   (its reason string points back at this file). `xfail(strict=True)` means it will turn
   into an **XPASS failure** the moment the offender is fixed — that is the alarm, not a bug.

## Do not confuse with

- `09-10am_open/tools/*` — those use parameterized `{date_str}` strings and are clean.
- `09-10am_open/tools/event_box_pattern_scanner.py` — deliberately **PARKED**, untouched,
  pending the BOX/FLAG variants census. Not a date-range offender.