# PLAN — NQ 10:20–11:10 UTC Late-Hour Movement Study

Date: 2026-09-24 UTC
Primary data: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`, instrument `NQ`, `bars_1min`
Evidence notebook: `E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/10-11am_event_evidence.md`

## Goal

Measure the user-described 10:20–11:10 UTC path as a sequence of direction-neutral movements, volume expansions, contests, and follow-through phases. The first deliverable is a reproducible measurement layer, not a predictive event classifier.

## State

- The 09:50–10:20 V1 shape scanner is frozen and verified.
- The 09:50–10:30 Layer 2 movement layer is frozen and verified.
- The late-hour MVP measurement layer is implemented in `context/late_hour_core.py` with the CLI/report wrapper in `context/late_hour_cli.py`.
- Verified late-hour pilot (SUPERSEDED 2026-09-30): the original sample was **14 complete sessions from 2026-07-30 through 2026-08-21**; 60/60 bars per session. That range was a hardcoded literal which omitted 09-01, 09-02 and 09-15. The current population is **17 sessions** via `shared/population.py`; pilot figures below were computed on 14 and are not directly comparable.
- Existing 1-minute volume artifacts are available:
  - `volume_filter_09_11.json`
  - `volume_filter_details.json`
- The unified orchestrator is **out of scope for this workstream** and must not be started here; it belongs to a separate plan.
- This phase uses **1-minute bars only**, as requested.

## Verified frozen baseline

- V1 focused tests: **7 passed**.
- Layer 2 focused tests: **8 passed**.
- Full repository tests: **47 passed**.
- Layer 2 processed **17 scanner sessions** and produced **16 complete previous/current pairs**, with **1 explicit missing previous day** and **0 missing current sessions**.
- The frozen V1 labels and thresholds remain unchanged.

## User-described hypotheses

These are hypotheses to measure, not conclusions:

1. A V or reverse-V can begin between **10:20–10:35 UTC**, rather than exactly at 10:30.
2. The early turn is more likely when the preceding market is weak, flat, or not strongly committed in one direction.
3. A strong one-sided leg may persist after 10:30.
4. A strong push may occur around **10:40–10:44**, but the volume evidence must decide whether that window is real.
5. If that push occurs, direction may persist through approximately **10:50**.
6. A strong swing or V/reverse-V may occur around **10:50–11:00**, with follow-through or a new turn through **11:10**.
7. **10:48–10:55** may be a contest/priming zone for the 11:00 transition.
8. On contested days, price may continue the prior trend until roughly 10:55, then reverse or prime the 11:00 event. On strongly directional days, the original direction may persist.

## Known follow-up: 09–10am source scripts were renamed (2026-09-25)

The three copied modules in this section were forked from `09-10am_open/` **before**
that section was renamed. This section is frozen and its scripts are **not** renamed
now — renaming them mid-study would change byte-level provenance and invalidate the
verified baselines above. When the 10–11am workstream is un-frozen, decide at that
time whether to:

1. rename in place to match the new upstream names, or
2. give 10–11am its own domain-appropriate names.

Upstream mapping (09–10am, for reference only):

| Old 09–10am name | New 09–10am name |
|---|---|
| `event_london_open_v1.py` | `event_london_opening.py` |
| `event_phase_classifier.py` | `event_leg_segmenter.py` |
| `event_length_measurer.py` | `event_directional_run_counter.py` |

The 09–10am section's phase classifier also renamed its start-time buckets:
`EVENT_1` → `EARLY_LEG`, `EVENT_2` → `LATE_LEG`, `MIDDLE` → `OVERLAP_ZONE`
(the overlap bucket is retained deliberately as a place where unexpected
behaviour may show up). This section's copies still use the old `EVENT_*` names;
that is intentional until the section is un-frozen.

`default scripts/` held byte-identical copies of these three files as a staging
area for the copy operation. That copy was completed on 2026-09-21 and the folder
is now redundant — it can be removed, but that is a separate call, not part of this
plan.

## Scope and boundaries

| Layer | UTC window | Purpose |
|---|---:|---|
| Volume baseline fetch | 10:00–10:59 | Session-specific 10–11am average; baseline only, not a detection window |
| Discovery envelope | 10:15–11:15 | Capture short turns and follow-through outside nominal boundaries |
| Early turn search | 10:20–10:35 | Detect V/reverse-V candidates without forcing a 10:30 timestamp |
| Push/follow-through | 10:40–10:50 | Measure impulse and whether direction persists |
| Priming/contest | 10:48–10:55 | Test resistance, absorption, and direction-selection behavior |
| Resolution/follow-up | 10:50–11:15 | Measure the 11:00 transition and its first 15 minutes |

Detection spans remain short: V legs are 2–6 one-minute bars, push scans use 3–5 bars, and contest scans use 3–5 bars. The 10:00 fetch is only for the user-requested 10–11am volume denominator; it is not folded into the late-event detector.

## Decisions

1. Use only `bars_1min` for this phase; do not add 15-second or 5-second data yet.
2. Measure continuous values first: net points, range, efficiency, excursion, bar direction persistence, volume ratios, and coverage.
3. Derive descriptive labels only after the continuous measurements are stable.
4. Keep volume-only findings separate from price-shape findings until they are joined.
5. Define the prior trend from the actual 09:50–10:20 path, not from a clock label.
6. Treat V and reverse-V as direction-neutral shapes: measure both legs, turn timestamp, recovery ratio, duration, and range.
7. Treat “resistance” as an operational proxy until validated: high volume plus limited net progress and/or repeated failure to extend beyond a local boundary.
8. Preserve failed, flat, ambiguous, and no-fire sessions in the denominator.
9. Report every percentage with its raw count and denominator.
10. Do not call a relationship predictive from the current 17-session sample; use at least 30 valid sessions before recurrent-event language and require a separate outcome test.

## Volume evidence already available

The existing 17-session 1-minute scan found:

| Candidate area | Sessions with a local expansion | Interpretation |
|---|---:|---|
| 10:30–10:33 | 10/17 (58.8%) | Strongest late-hour local-expansion cluster |
| 10:40 | 3/17 (17.6%) | Weak candidate; not enough to establish a 10:40–10:44 push |
| 10:45 | 4/17 (23.5%) | More plausible impulse/acceleration candidate than 10:40 |
| 10:47 | 3/17 (17.6%) | Watch-list only; average local ratio is near/below 1.0x |
| 10:50–10:52 | 6/17 (35.3%) | Best candidate for the contested/priming zone |
| 10:55 | 3/17 (17.6%) | Isolated watch-list candidate |
| 10:59 | 3/17 (17.6%) | Weak candidate near the 11:00 boundary |

The full 10:00–11:00 hour is quieter than 09:00–10:00: target average volume is **4,355.34** versus **6,225.59** per 1-minute bar, or **-30.04%**. Only **1/17** sessions had a higher target-hour average. Later expansions are therefore mostly local expansions inside a quieter regime, not automatically hour-baseline spikes.

## Recommended build

Commit to building a **late-hour movement and volume measurement layer**, but do not commit yet to a hard-coded “10:40 event” or “11:00 prediction” classifier.

The first script should expose measurements for:

- 09:50–10:20 prior trend and strength;
- 10:20–10:35 V/reverse-V candidate search;
- 10:30–10:40 direction persistence or exhaustion;
- 10:40–10:44 push detection;
- 10:44–10:50 follow-through and pullback;
- 10:48–10:55 contest/absorption proxies;
- 10:50–10:58 resolution and possible direction change;
- 11:00–11:10 follow-up.

For each candidate, retain the raw values and only then assign a descriptive label such as `ONE_SIDED`, `V_SHAPE`, `REVERSE_V`, `CONTEST`, `ABSORPTION`, `CONTINUATION`, `REVERSAL`, or `NO_CLEAR_MOVE`.

## Implemented files

- Core: `context/late_hour_core.py`
- CLI/report wrapper: `context/late_hour_cli.py`
- Focused tests: `context/tests/test_late_hour_core.py` and `context/tests/test_late_hour_cli.py`
- Findings: `context/findings/late_hour_movement_*.json` and `.md`
- The existing volume JSON files remain read-only inputs/evidence and are not overwritten.

## Development sequence

1. Query 1-minute coverage for the full 10:15–11:15 discovery envelope and define valid sessions.
2. Write focused tests for half-open UTC slicing, prior-trend classification, V/reverse-V leg measurement, volume baselines, contest proxies, and missing coverage.
3. Run one known-good single-session pilot and inspect raw bars before accepting labels.
4. Run all available 1-minute sessions and produce JSON plus a compact Markdown archive.
5. Cross-tab volume clusters against price structure and prior trend.
6. Freeze the measurement layer before adding a separate pattern-classification layer.
7. Only after a stable definition and at least 30 valid sessions, measure precision, recall, and out-of-sample performance.

## Future reminder: market tempo

Return later to a separate **market-tempo** script. It should measure predictable constructs that do not follow a fixed clock, including:

- whole-hour V or reverse-V structure;
- one-direction movement until approximately 10:20 or 10:40 followed by a turn;
- number and duration of legs;
- time to first and last major excursion;
- fraction of the hour’s range accrued before each turn;
- direction-change count and persistence;
- whether tempo is fast-impulse/slow-consolidation or slow-build/fast-resolution.

Tempo is a session-level construct, not automatically an event, and should remain separate from the late-hour detector.

## Acceptance criteria

- The script uses only 1-minute bars for this phase.
- Coverage and missing sessions are explicit.
- V/reverse-V detection is direction-neutral and reports both legs.
- Volume is compared with both a trailing local baseline and the preceding-hour baseline.
- Resistance/contest is measured with range, net progress, volume, and boundary-failure fields—not volume alone.
- Prior trend is measured from price data rather than assumed from the clock.
- All percentages include counts and denominators.
- No predictive claim is made from the first 17-session sample.
- The frozen 09:50–10:30 tools and their outputs remain unchanged.

## Risks

- 1-minute bars may hide fast rejection, absorption, and exact turn timestamps.
- A fixed clock window can create artificial boundaries; detected phases must be allowed to drift.
- A strong price push can occur without a volume spike, and a volume spike can occur without directional follow-through.
- The current sample is too small for reliable future likelihood estimates.
- The 10:40–10:44 and 10:48–10:50 hypotheses are not yet supported strongly enough by volume alone.
