# 10-11am Open — SECTION HANDOFF

What a new maintainer must not break. Read this before editing a detector, moving a file
or changing a threshold. Times are UTC, taken literally. Instrument NQ.

## 1. The leg-vs-anchor fence

`tools/event_phase_classifier.py` is a **LEG detector**, not an anchor detector. It
segments 08:45-10:00 bars into qualifying legs and buckets them by start time
(`EVENT_1` / `EVENT_2` / `MIDDLE` / `OTHER`).

`shared/start_of_hour.py` is an **anchor detector**: one row per anchor per session.

They answer different questions and both stay. `run_section.py`'s docstring and
`docs/EVENT_INVENTORY.md` §4 record this as verified 2026-09-30. **`shared/start_of_hour.py`
lines 20-24 claim it supersedes the 10-11am leg classifier — that claim is wrong.** Do not
merge the two, do not delete the classifier on the strength of that docstring.

Explicitly: `tools/event_phase_classifier.py` is **NOT** superseded by
`shared/start_of_hour.py`, verified 2026-09-30. `run_section.py:20-22` and
`docs/EVENT_INVENTORY.md:74-76` record the same. `shared/start_of_hour.py:20-24` claims the
opposite, and that docstring is **WRONG** — tracked as KI-4 in `docs/KNOWN_ISSUES.md`.
Never merge, never delete the classifier on the strength of that docstring.

## 2. Shape taxonomy and threshold ownership

`tools/shape_0950_1020.py` owns the direction-neutral SHAPE taxonomy, the 09:50-10:20 core
window, the 09:45-10:25 context ring and its calibrated thresholds. Those two windows are
its parameters. This is the section's product: **section-locked**. It is not a shared
library and must not be lifted without a verdict.

`tools/late_hour_windows.py` owns the 8-window table plus three calibrated scalars:
`MIN_LEG_POINTS = 0.50`, `MIN_RECOVERY_RATIO = 0.50`, `LOCAL_SPIKE_RATIO = 1.30`.

Both are section-locked calibrated data, not library policy; moving them needs a verdict
(Phase 2B).

Two facts that will bite:

- `--resolution` matters. Without `--resolution both` the scanner writes
  `shape_*_1min_all.json` and leaves the paired `both_all` evidence stale. `run_section.py`
  always passes `both`.
- The file was renamed from `event_0950_1020_shape_scanner.py` to `tools/shape_0950_1020.py`
  because it classifies shapes; it detects no event. The old name appears in older docs.

## 3. Phase 2A froze behaviour — what that forbids

Phase 2A (2026-11-09) moved files, wired them behind `run_section.py`, and rendered the
first report. It changed **no arithmetic**. The only sanctioned behaviour change was the
population fix in `pipelines/late_hour_cli.py` (14 -> 17 sessions).

Still forbidden, and each one has its own verdict or phase:

- editing any detector body (V1 ABSORB, V2 MODERNISE, V3 REPLACE, V6 ABSORB, V7 LIFT,
  V8 ABSORB — all deferred)
- changing any threshold
- editing anything under `shared/`
- fixing the `range_pts` bug in `tools/event_phase_classifier.py:183` — that is **Phase 2B**,
  and fixing it early destroys the old-vs-new comparison Phase 2A exists to enable
- hand-editing anything under `findings/`, `context/findings/` or `reports/`

## 4. The population rule

Population is queried in exactly one place:

```python
from shared.population import usable_sessions
sessions, meta = usable_sessions(conn)   # it returns a TUPLE
```

`usable_sessions(conn)` returns a TUPLE `(sessions, meta)` — never unpack it as a single
value.

- 17 usable sessions of 20 candidates.
- 2026-07-31 / 2026-08-05 / 2026-08-11 are overnight-rollover days with **no intraday
  session**: excluded, **never called missing**.
- Never restate a date range as literals in a function. The 14-session late-hour artifact
  was caused by exactly that and silently swapped three September sessions for three
  rollover days. A date range written as literals in a function is the 14-session defect.

## 5. Artifact paths — do not "clean" the vestigial `context/`

Authority JSON stays in `findings/` (length, phase, shapes) and `context/findings/`
(late hour, market movement, resistance outcome).

`context/` survives on purpose: it holds `context/findings/`, even though
`context/late_hour_cli.py` moved to `pipelines/`. Do NOT delete or flatten
`context/findings/` into `findings/` — `run_section.py`'s evidence globs and every
downstream reference point at those paths.

## 6. The single-entrypoint rule — and the one known violation

`run_section.py` is the only entrypoint. No second runner, no subfolder runner, no
"run this tool directly because it has a different flag".

- `--check` verifies and writes nothing; it exits 2 on drift.
- `--reports-only` re-renders from existing evidence and never rescans.
- A stage that is not in `STAGES` is not part of the section's contract.
  `pipelines/resistance_outcome.py` is deliberately **not** a stage while its V9 gate is
  closed (RESISTED = 1).

If you add a tool, it goes behind this one command or it does not ship.

The one known violation: `orchestrator/run_reports.py:66` still dispatches
`context/late_hour_cli.py` (now `pipelines/late_hour_cli.py`) with mode `"allflag"` instead
of `run_section.py` with mode `"section"`. `run_section.py` is the section's only
entrypoint; the orchestrator repoint lands in Phase 2B/5 (KI-3). Do not paper over it with
a second runner.

## 7. If you are new here, read in this order

1. `docs/EVENT_INVENTORY.md`
2. `docs/FEATURE_MATRIX.md`
3. `docs/SECTION_HANDOFF.md`
4. `docs/KNOWN_ISSUES.md`
5. `docs/PHASE1_TOOL_VERDICTS.md`
