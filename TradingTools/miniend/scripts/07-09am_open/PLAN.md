# 07–09am Open — Development Plan

## Goal

Build a descriptive 7–9am measurement section using the active 7–8am pre-London baseline as the starting point and implementing the 8–9am portion as a modular event specification.

## Ordered tasks

1. **Freeze the 7–8am baseline.** Run the current pre-London scanner on a representative date and record coverage, windows, outputs, and aggregate behavior.
2. **Define the 8–9am question.** Choose the event being measured: continuation, expansion, reversal/failed continuation, fixed 08:00–09:00 movement, or session-level 7–9am structure.
3. **Define context and core windows.** Start with a documented proposal of 07:30–09:15 context and 08:00–09:00 core; validate it against data and observed events.
4. **Write the measurement contract.** Retain timestamps, coverage, net points, range, path, efficiency, direction, strength, excursion, volume, local volume ratio, prior 7–8am context, recovery, and follow-through before labels.
5. **Write focused tests.** Cover half-open boundaries, 08:00, missing/duplicate bars, up/down/flat/incomplete/ambiguous sessions, volume baselines, and no-label cases.
6. **Register the event.** Add an explicit `early_london` specification to the general engine without changing `pre_london` thresholds or behavior.
7. **Pilot one session.** Inspect raw bars and confirm that labels describe observed structure rather than future outcomes.
8. **Run all valid sessions.** Report complete/incomplete dates and explicit denominators; review representative cases.
9. **Normalize output.** Map 7–8am and 8–9am results to the shared result contract while preserving original fields during comparison.
10. **Freeze the 7–9am measurement layer.** Do not add prediction or trading recommendations until definitions and evidence are stable.

## Acceptance criteria

- 7–8am baseline is reproducible.
- 8–9am event definition is documented before implementation.
- 8–9am detector is tested.
- Coverage, units, and timestamps are explicit.
- No future-likelihood claim is made from the initial sample.
- Git checkpoint exists before refactoring.
