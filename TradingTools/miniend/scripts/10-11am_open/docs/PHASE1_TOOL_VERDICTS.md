<!-- doc-ref-status: historical -->
> **Historical document.** File references here describe a layout that no longer exists and are
> kept as written. Do not update them to match the current tree; see
> `agents/bonsai/evidence/doc-ref-provenance.json` for when each cited file was removed.

# PHASE 1 — Code-level tool verdicts, `10-11am_open`

**Status:** read-only verdict pass. No `.py`, no `shared/`, no JSON, no `findings/` and no
planning `.md` was created, edited, moved or deleted to produce this report.
`run_section.py --check` still exits 0 (see `## Verification`).

**Time basis:** UTC, taken literally. **Instrument:** NQ. **Population:** 17 usable sessions of
20 candidates from `shared/population.py`; 2026-07-31 / 08-05 / 08-11 are overnight-rollover days
with no intraday session — **excluded, never "missing"** (`docs/PHASE0_LOCAL_TOOL_AUDIT.md:7-9`).

**Baseline:** `docs/PHASE0_LOCAL_TOOL_AUDIT.md` (statuses, CLI, artifacts, duplication map,
14-session defect). Nothing in that file is re-derived here; it is cited.

**The 14-session defect is GIVEN, not re-measured:** `context/late_hour_cli.py:27-28`
(`DATE_START = date(2026, 7, 30)` / `DATE_STOP = date(2026, 8, 22)`) produces a 14-session
artifact which propagates into `context/resistance_outcome_all.json`
(`cohort_sizes {UNRESISTED: 13, RESISTED: 1}`). Every verdict below states how it changes once
that line is fixed.

**How this was produced.** Three workers deep-read the nine bodies (function bodies, not
docstrings); each wrote an evidence file under
`.opencode/team/runs/20261109-1416-phase1-verdicts/verdicts/`. Every `file:line` in `§4` was
re-checked against the source by the supervisor before merge; four citations were corrected
(`bucket_by_start` `:145`→`:146`, V9 `--source` `:220`→`:219`, V1 docstring `:1-13`→`:1-14`, and
one broken scorecard row repaired).

---

## 1. Verdict taxonomy (fixed — exactly one per tool)

- **KEEP** — production-ready; only wiring/docs missing. Nothing to fix in the code.
- **MODERNISE** — right tool, stale internals (hardcoded dates/windows, module-level execution,
  missing argparse, no denominator, no JSON artifact). Fix in place.
- **ABSORB** — modernise AFTER adopting shared primitives (`shared/measurements`, volume, trend,
  structure, population); it keeps its own calibrated thresholds and its own window.
- **REPLACE** — a shared module already performs the same task; drop the local detector and port
  only the still-valid parameters. Must name each ported parameter with its value and why it is
  still valid, and name the shared function that replaces the body.
- **LIFT** — no shared equivalent exists; the arithmetic itself should move to `shared/` (the
  section keeps only its window literals and its SQL slice). Must name the proposed module +
  function.
- **RETIRE** — superseded / orphan / scratch; no production path. Archive to `.retired/`, never
  delete.
- **BLOCK** — cannot be classified until the n=14 population defect is fixed or a data gate is
  met. Must name the gate exactly (e.g. ">=30 sessions") and say what changes after it opens.

---

## 2. Production-readiness scorecard — the 9 criteria

| # | Criterion |
|---|---|
| R1 | Population comes from `shared/population.py`; no date literals driving the sweep |
| R2 | Window/clock is a parameter (CLI flag or required kwarg), never hardcoded in the body |
| R3 | Every rate it emits carries numerator AND denominator |
| R4 | Module has argparse + `main()` + `if __name__ == "__main__"` guard; nothing executes at import |
| R5 | Writes a stable JSON artifact (path documented, schema stable, not stdout-only) |
| R6 | Reachable from `run_section.py` STAGES (or a stated reason it should stay standalone) |
| R7 | Does not depend on a hand-edited report; evidence is regenerable |
| R8 | Empty/insufficient data is explicit (INSUFFICIENT_DATA / UNSCALABLE), never a vacuous green |
| R9 | Docstring states window + population + authority in one place |

**KEEP gate (enforced below):** a tool may **not** be KEEP with any FAIL on
**R1, R2, R3, R4, R7 or R8**.

**Consequence in this section: no tool qualifies as KEEP.** All nine carry at least one FAIL on
the gated set, and the two that carry the fewest (V2, V8) still fail R2 and R9. The honest
ceiling here is MODERNISE / ABSORB, never "it's fine, just document it".

---

## 3. Scorecard — 9 tools × 9 criteria

Evidence for every cell is in `§4` (and in the per-tool evidence files).

| # | Tool | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | `event_0950_1020_shape_scanner.py` | FAIL | FAIL | PASS | PASS | PASS | PASS | PASS | FAIL | FAIL | **ABSORB** |
| V2 | `event_length_measurer.py` | PASS | FAIL | PASS | PASS | PASS | PASS | PASS | FAIL | FAIL | **MODERNISE** |
| V3 | `event_phase_classifier.py` | PASS | FAIL | PASS | PASS | PASS | PASS | PASS | FAIL | FAIL | **REPLACE** |
| V4 | `event_london_open_v1.py` | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | **RETIRE** |
| V5 | `_explore_shape.py` | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | **RETIRE** |
| V6 | `context/late_hour_cli.py` | FAIL | PASS | PASS | PASS | PASS | FAIL | PASS | PASS | FAIL | **ABSORB** |
| V7 | `context/late_hour_core.py` | NA | FAIL | PASS | NA | NA | NA | PASS | PASS | FAIL | **LIFT** |
| V8 | `context/market_movement_layer.py` | FAIL | FAIL | PASS | PASS | PASS | FAIL | PASS | PASS | FAIL | **ABSORB** |
| V9 | `context/resistance_outcome.py` | FAIL | FAIL | PASS | PASS | PASS | FAIL | PASS | FAIL | FAIL | **BLOCK** |

Census: **ABSORB 3 · MODERNISE 1 · REPLACE 1 · LIFT 1 · RETIRE 2 · BLOCK 1 · KEEP 0.**

---

## 4. Verdicts

### V1. `event_0950_1020_shape_scanner.py`

**Verdict: ABSORB** — it is the right tool and its shape taxonomy plus calibrated thresholds are
the section's IP, but it must adopt the shared population, measurement and volume primitives
instead of keeping its own DB-derived scaffolding.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `:725` `def load_resolution_data(...)` → `:740` `fetch_bars(conn, resolution, date_string)` — dates come straight from the DB; no `stamp_population`. No date literal, but not `shared/population.py` either. |
| R2 | FAIL | `:38-41` `CORE_START = time(9,50,0)`, `CORE_END = time(10,20,0)`, `CONTEXT_START = time(9,45,0)`, `CONTEXT_END = time(10,25,0)` — module constants, no flag. |
| R3 | PASS | `:937` rates carry denominators; artifact holds `scenario_agreement_sessions=8` against `paired_session_count=17`. |
| R4 | PASS | `:1066-1161` argparse + `main()` + guard. |
| R5 | PASS | `findings/shape_0950_1020_{both_all,…}.json` at `:1126`, `.md` at `:1134`. |
| R6 | PASS | `run_section.py:70-74` — stage `shapes`. |
| R7 | PASS | regenerable from the DB; no hand-edited input. |
| R8 | FAIL | empty/short population still lands a green artifact — no INSUFFICIENT_DATA gate in the aggregate path. |
| R9 | FAIL | docstring `:1-14` states the window; population and authority are absent. |

**To ship (ordered)**
1. `:725-740` — replace local date assembly in `load_resolution_data` with
   `shared.population.usable_sessions` + `stamp_population` (M).
2. `:38-41` — expose the four clocks as `--core-start/--core-end/--context-start/--context-end`
   with today's values as defaults (S).
3. net/path/range/efficiency → `shared.measurements.segment_metrics` (S).
4. volume baselines → `shared.volume` (S).
5. aggregate write `:1126` — explicit INSUFFICIENT_DATA status below the session floor (S).
6. `:887-890` — delete the dead block (S).
7. `:1-14` — docstring gains population + authority and cross-refs the `--resolution` default
   trap documented at `run_section.py:66-69` (S).

**Effort / risk:** M · **no published number moves.** The R8 gate is additive; the population
swap must keep 17 because it is the same 17 — parity gate `paired_session_count == 17`.

**ABSORB — adopts / stays.** Adopts `shared/population.usable_sessions`,
`shared/measurements.segment_metrics`, `shared/volume`. Stays section-locked: the 09:50–10:20 core
and 09:45–10:25 context ring, the shape taxonomy, and the calibrated thresholds — those are tuned
to this window and are the actual product.

**After the n=14 fix:** unchanged — this tool's 17 comes from DB coverage, not the late-hour path.
Evidence: `verdicts/event_0950_1020_shape_scanner.md`.

### V2. `event_length_measurer.py`

**Verdict: MODERNISE** — it already uses the shared population; the remaining debt is a clock
literal buried in SQL, dead constants, a vacuous green on empty data, and a docstring with no
authority.

| R | Result | Evidence |
|---|---|---|
| R1 | PASS | `:30` import; `:81` `days, _pop_prov = usable_sessions(conn, table="bars_1min")`. |
| R2 | FAIL | `:95` — the window is inside the SQL string: `[f"{date_str} 09:00:00", f"{date_str} 10:00:00"]`. `:35` holds `WINDOW_START, WINDOW_END = "09:00:00", "10:00:00"` and nothing reads it. |
| R3 | PASS | `aggregate_event_data.json` carries `event1.days_detected` / `total_sessions`. |
| R4 | PASS | argparse + `main()` + guard. |
| R5 | PASS | `findings/<date>_event_data.json` `:289`; `findings/aggregate_event_data.json` `:295`. |
| R6 | PASS | `run_section.py:58-61` — stage `length`. |
| R7 | PASS | regenerable from the DB. |
| R8 | FAIL | `:212` — empty data returns `{"total_sessions": 0}`, a vacuous green. |
| R9 | FAIL | docstring `:1-14` omits population and authority. |

**To ship (ordered)**
1. `:95` — lift the two clock literals to a required kwarg + `--window-start/--window-end`,
   defaulting to 09:00–10:00 so no number moves (S).
2. `:35` — wire the constants into that default, or delete them in the same edit; two sources of
   truth is the defect (S).
3. `:212` — emit an explicit INSUFFICIENT_DATA record instead of a bare zero total (S).
4. `:1-14` — docstring gains population + authority (S).

**Effort / risk:** S · **no published number moves** while the default equals today's literal.

**MODERNISE — why not ABSORB.** `shared/structure.detect_runs` is a *different* measurement
(tick-vs-point baseline semantics, different settle rule); adopting it would change every
published `/17` rate. That is the recorded reason for stopping at MODERNISE.

**After the n=14 fix:** unchanged — it already sources dates from `shared/population.py`.
Evidence: `verdicts/event_length_measurer.md`.

### V3. `event_phase_classifier.py`

**Verdict: REPLACE** — `shared/structure.py::detect_legs` + `_build_leg` already performs this
exact segmentation and `bucket_by_start` already performs the bucketing with the MIDDLE-overlap
rule, so the section body should delegate rather than keep a divergent copy that is provably
wrong on `range`.

| R | Result | Evidence |
|---|---|---|
| R1 | PASS | `:42` `from shared.population import usable_sessions`, used in the all-dates path `:206`. |
| R2 | FAIL | `:54-58` `SCAN_LO, SCAN_HI = 525, 600`; `EVENT1_LO, EVENT1_HI = 540, 564`; `EVENT2_LO, EVENT2_HI = 565, 599`; `MID_LO, MID_HI = 550, 580` — hardcoded minutes, no flag. |
| R3 | PASS | per-session records + `len(sessions)` denominator in `findings/aggregate_phase.json`. |
| R4 | PASS | argparse + `main()` + guard at `:250` / `:265`. |
| R5 | PASS | `findings/<date>_phase.json` `:250`; `findings/aggregate_phase.json` `:265`. |
| R6 | PASS | `run_section.py:62-65` — stage `phase`. |
| R7 | PASS | regenerable from the DB. |
| R8 | FAIL | no insufficient-data status — a zero-leg session is an empty record, indistinguishable from a quiet one. |
| R9 | FAIL | docstring `:1-25` documents the rules, not population or authority. |

**Confirmed defect (bug fix, not a model change):** `:183`
`rng = max(bars[k][1] for k in run) - min(bars[k][2] for k in run)` is max **open** minus min
**low**, so it can go negative. The live artifact contains `"range_pts": -0.25` (verified).
Published `range_ticks` is wrong today.

**To ship (ordered)**
1. `:183` — delete the hand-rolled `rng`; take range from the shared `_build_leg` output (S).
2. `build_event` body — replace with `shared/structure.py::detect_legs` (M).
3. `:54-58` — keep the bucket literals but hand them to
   `bucket_by_start(legs, buckets, overlap=["MIDDLE"])` (S).
4. aggregate path — explicit INSUFFICIENT_DATA for zero-leg sessions (S).
5. `:1-25` — docstring gains population, authority, and a note that the corrected range changes
   published values (S).

**REPLACE — parameter porting table**

| parameter | current value | still valid? why | destination in `shared/` |
|---|---|---|---|
| START_TICKS | 20 ticks | yes — calibrated on the 09:00–10:00 population; the move does not touch it | `LegConfig.start_ticks` |
| START_MIN_BARS | 3 | yes — same leg definition | `LegConfig.start_min_bars` |
| END_OPP_BARS | 3 | yes — same termination rule | `LegConfig.end_opp_bars` |
| MIN_REPORT_PTS | 15.0 (`:52`, dead) | **no** — gates nothing today; porting it would silently change output | dropped (not ported) |
| buckets EVENT_1/EVENT_2/MIDDLE | 09:00-09:24 / 09:25-09:59 / 09:10-09:40 | yes — window literals, they STAY in the section | `bucket_by_start(legs, buckets, overlap=["MIDDLE"])` |

Replacing body: `shared/structure.py::_build_leg` (`:82`, qualifies at `:100`) and
`detect_legs` (`:104`); bucketing by `bucket_by_start` (`:146`). Precedent: `09-10am_open`
already delegates this way (`09-10am_open/tools/legs.py:61-63`, `LegConfig(20, 3, 3, 15.0)`).
Comparison semantics match exactly — shared uses `(len(run) > cfg.start_min_bars) and
(abs(net) > cfg.start_ticks * TICK)`, the same strict `>`, so **no session drifts on the
boundary**.

**Scope note:** this does **NOT** touch `shared/start_of_hour.py` or `shared/event_phase.py`. The
classifier is a LEG detector, not an anchor detector — `run_section.py:20-22`, verified
2026-09-30. `shared/structure.py` is a structural segmenter, a different thing again.

**Effort / risk:** M · **risk YES — this changes a published number.** `range_ticks`/`range_pts`
become correct (high−low) and any metric derived from range moves with them. Parity gate: leg
**count** must be identical on all 17 sessions (17 records, 67 legs in the current artifact); only
range values may change, and that delta must be stated in the report as a bug fix.

**After the n=14 fix:** unchanged — it already imports `shared/population.usable_sessions`.
Evidence: `verdicts/event_phase_classifier.md`.

### V4. `event_london_open_v1.py`

**Verdict: RETIRE** — a dead superseded predecessor: hardcoded population, import-time side
effect, no artifact, no `NO_PEAK` path, and every parameter it holds already exists
byte-identically in the maintained `09-10am_open/tools/event_london_opening.py`.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | hardcoded population at `:316` and `:384` — `'2026-07-30' … '2026-08-22'`. |
| R2 | FAIL | window literals in the `:41-60` region / `RES_CONFIG`; no flag. |
| R3 | FAIL | prints per-session strings; no rate, no denominator. |
| R4 | FAIL | import-time execution — `:37-40` `print("DEPRECATED: …", file=_sys.stderr)` runs **before** `import argparse` at `:41`. |
| R5 | FAIL | no artifact at all (Phase 0 `:92-93`: no `write`/`save`/`open(` for output). |
| R6 | FAIL | not in `run_section.py:57-75`. |
| R7 | FAIL | no reproducible artifact, so its numbers are not authoritative. |
| R8 | FAIL | no `NO_PEAK` — `find_peak` `:113-124` returns `None` on the documented 0/17 bug (`:7-14`). |
| R9 | FAIL | docstring `:1` is a SUPERSEDED banner plus a defect list. |

**To ship (ordered)**
1. Confirm the maintained target is green (`09-10am_open/run_section.py --check`), so no stranding
   window exists.
2. `git mv event_london_open_v1.py .retired/<UTCstamp>_event_london_open_v1.py` — archive only.
   A snapshot already exists at `.retired/20260930_150523_event_london_open_v1.py`; re-archive
   only if the bytes differ (`cmp`).
3. Nothing else: no imports, no tests to update (`shared/tests/test_population.py:103,115` already
   exempts it as SUPERSEDED).

**Effort / risk:** S · **no published number moves** — it publishes nothing and nothing imports it.

**RETIRE — what replaces it.** `09-10am_open/tools/event_london_opening.py` (maintained:
`find_peak_after` `:142-160`, `NO_PEAK` `:302-304`, trailing `SELL_TRAIL_BARS=10` `:56`,
`SELL_CONTINUE_WINDOW_SEC=360` `:60`, `SELL_PCT_CAP_PCT=250` `:68`, `end_reason` `:223`),
`shared/start_of_hour.py`, and `shared/price_normalizer.normalize_surge`
(`shared/price_normalizer.py:56-64`, already called by the maintained copy at `:324-327`).
**No still-valid parameter to port:** `event_defaults()` `:74-84` and `RES_THRESHOLDS` `:64-68`
are byte-identical to the maintained copy `:89-99,79-83`.

**After the n=14 fix:** unchanged — do not resurrect it to pick up `shared/population`.
Evidence: `verdicts/event_london_open_v1.md`.

### V5. `_explore_shape.py`

**Verdict: RETIRE** — scratch exploration: zero CLI, module-level DuckDB connection, hardcoded
population and sub-windows, and both its windows and its metrics are already owned by the shape
scanner.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | 17 dates as literals `:72-81`. |
| R2 | FAIL | six fixed sub-windows `:47-52`, all body literals. |
| R3 | FAIL | percentile bands with no denominator field; stdout only. |
| R4 | FAIL | no argparse, no `main()`, no guard; `conn = duckdb.connect(DB, read_only=True)` at module level `:83`. |
| R5 | FAIL | stdout JSON only `:119`. |
| R6 | FAIL | not reachable. |
| R7 | FAIL | no artifact; nothing consumes it. |
| R8 | FAIL | `raise RuntimeError` unless every session has exactly 40 context bars `:99-100`; no INSUFFICIENT_DATA path. |
| R9 | FAIL | scratch note; no population/authority. |

**To ship (ordered)**
1. `git mv _explore_shape.py .retired/<UTCstamp>_explore_shape.py` — archive only, never delete.

**Effort / risk:** S · **no published number moves.**

**RETIRE — what replaces it.** `event_0950_1020_shape_scanner.py`: its six sub-windows `:47-52`
are **exactly** the scanner's `ANCHORS` (`:58-65`) — initial / response / follow / counter /
bridge / late, name-for-name and minute-for-minute. Its `metrics()/path()` `:25-45` adds nothing:
the scanner's `classify_anchor` emits excursions and `shared/measurements.segment_metrics` covers
net/range/path/efficiency. **Nothing — it was scratch.**

**After the n=14 fix:** unchanged — nothing here becomes salvageable.
Evidence: `verdicts/_explore_shape.md`.

### V6. `context/late_hour_cli.py`

**Verdict: ABSORB** — keep the file and its calibrated thresholds, fix the hardcoded 14-session
population, and close the two-entrypoint split so the section runs through `run_section.py`.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `:27-28` `DATE_START = date(2026, 7, 30)` / `DATE_STOP = date(2026, 8, 22)`, queried `:35-42` — the GIVEN defect. |
| R2 | PASS | argparse exposes `--date/--all-dates/--db/--output-dir` `:138-145`; the study window is a data table (`late_hour_core.WINDOWS:16-25`), not a body literal. |
| R3 | PASS | `aggregate_results` emits `{count, denominator, rate}` (`late_hour_core.py:276-288`); CLI maps them `:45-63`; `context/tests/test_late_hour_cli.py:35-39` asserts the triple. |
| R4 | PASS | `build_parser` `:138-145`, `main(argv)` `:148`, guard `:174-175`; library loaded via `importlib` `:19-23`, no import-time DB work. |
| R5 | PASS | atomic write `:110-128` → `context/findings/late_hour_movement_<all\|date>.json` (`:26`, `:122-125`). |
| R6 | FAIL | `run_section.py:57-75` declares only `length`/`phase`/`shapes`, yet the **root orchestrator** routes the section here: `orchestrator/run_reports.py:66` → `"10-11am": (… "10-11am_open"/"context"/"late_hour_cli.py", "allflag")`. |
| R7 | PASS | the aggregate artifact is the report's evidence source. |
| R8 | PASS | `future_likelihood_eligible` derived from a denominator gate (`late_hour_core.py:287`, `>= 30`) and carried as `likelihood_gate`. |
| R9 | FAIL | docstring `:1` states the study, not population/authority. |

**Structural finding (the sharpest one in this pass).** The section has **two entrypoints**:
`run_section.py` (which does not know this tool exists) and the root orchestrator, which calls
`late_hour_cli.py` directly with a different flag mode. `orchestrator/run_reports.py:55-64`'s own
comment — written about the 09-10am precedent — calls exactly that "the 'which shape is this
section?' problem the template exists to remove". 10-11am is still in that state.

**To ship (ordered)**
1. `:27-28` — delete `DATE_START`/`DATE_STOP`; replace the `:35-42` query with
   `shared/population.usable_sessions` (S).
2. Re-run at n=17; regenerate `context/findings/late_hour_movement_all.json` (S).
3. `run_section.py:57-75` — add a fourth stage `late_hour` invoking `late_hour_cli.py` (S).
4. `orchestrator/run_reports.py:66` — repoint the `"10-11am"` tuple to `run_section.py` with mode
   `"section"` (S).
5. `:1` — docstring gains population + authority (S).

**Effort / risk:** M · **risk YES — every late-hour and resistance number changes**: 14 → 17
sessions, so `aggregate.observed_recurrence` counts/denominators and the volume ratios move. That
is the point, not a side effect; nothing may be published from the 14-session artifact.

**ABSORB — adopts / stays.** Adopts `shared/population.usable_sessions` (`:27-42`) and
`shared/measurements.segment_metrics` for span metrics. Stays section-locked: the calibrated
`MIN_LEG_POINTS=0.50`, `MIN_RECOVERY_RATIO=0.50`, `LOCAL_SPIKE_RATIO=1.30`
(`late_hour_core.py:26-32`) and the 8-window table `late_hour_core.py:16-25`.

**After the n=14 fix:** this verdict owns the fix. Once R1 lands, R1 becomes PASS and the verdict
reads "ABSORB, population done, remaining work = stage wiring + docstring".

> **Superseded sentence.** The batch-B evidence file says "do not fold `late_hour_core` into a
> shared module … the arithmetic is genuinely section-owned". That sentence is **overruled** here;
> see `§5.1`. The rest of V6 stands.

Evidence: `verdicts/late_hour_cli.md`.

### V7. `context/late_hour_core.py`

**Verdict: LIFT** — the V/reverse-V scan, the 3-condition contest proxy and the rolling
local-volume baseline have no home in `shared/` and are worth exactly one new module; the neutral
segment arithmetic must delegate rather than re-implement.

| R | Result | Evidence |
|---|---|---|
| R1 | NA | pure library — it receives rows from its caller; population is V6's job. |
| R2 | FAIL | two clock literals outside `WINDOWS`: `:219` `_local_average(prior, time(10, 48))` and `:262` `slice_rows(ordered, time(10, 38), time(10, 48))`. The 8-window table `WINDOWS:16-25` is data and is fine. |
| R3 | PASS | `aggregate_results` `:276-288` emits `{count, denominator, rate}` per shape. |
| R4 | NA | library by design — no argparse/main/guard; nothing executes at import beyond constants. |
| R5 | NA | library — it returns dicts; the artifact is owned by `late_hour_cli.write_outputs`. |
| R6 | NA | library — reached through V6. |
| R7 | PASS | no hardcoded numbers outside the calibrated threshold block `:26-32`. |
| R8 | PASS | `NO_DATA` at `:222`; `future_likelihood_eligible = denominator >= 30` at `:287`. |
| R9 | FAIL | `:1` lists the windows, not the population or the authority. |

**To ship (ordered)**
1. New `shared/contest_shape.py` — move `detect_v_shape` `:172-213`, `measure_contest` `:216-244`,
   `_local_average` `:95-102`, `aggregate_results` `:276-288`, every clock converted to a required
   keyword (M).
2. `:105-152` — `measure_segment` delegates net/path/range/efficiency to
   `shared/measurements.segment_metrics` instead of recomputing it (S).
3. `:219` — replace `time(10, 48)` with a kwarg fed from the `prior_window` tuple (S).
4. `:262` — replace `time(10, 38), time(10, 48)` with `contest_window`/`prior_window` kwargs (S).
5. `:1` — docstring states population (via V6) and authority (`run_section.py`) (S).
6. `:16-32` — keep `WINDOWS` and the three thresholds in the section; they are calibrated data,
   not library policy (S).

**Effort / risk:** M · **no number may move from the lift itself.** Parity gate: every count,
rate and median in `late_hour_movement_all.json` is byte-identical after the re-run — except the
population change, which belongs to V6 and is excluded from this gate.

**LIFT — proposed module `shared/contest_shape.py`**

```python
def detect_v_shape(
    rows: Sequence[Sequence[Any]],
    *,
    min_leg_points: float,
    min_recovery_ratio: float,
    half_open: bool = True,
) -> dict[str, Any]: ...

def measure_contest(
    rows: Sequence[Sequence[Any]],
    prior_rows: Sequence[Sequence[Any]],
    *,
    contest_window: tuple[time, time],
    prior_window: tuple[time, time],
    local_baseline_minutes: int,
    local_spike_ratio: float,
) -> dict[str, Any]: ...

def aggregate_shapes(
    records: Sequence[Mapping[str, Any]],
    *,
    shapes: Sequence[str],
) -> dict[str, Any]: ...
```

Every window and threshold is a **required** keyword — no defaults, so no clock literal can hide
in the module (house style: `shared/spike_builder.py:378-379`,
`build_spike_events(sessions, *, lo, hi, pre_roll, section_range=None)`).

**What stays in the section:** the 8-window table `WINDOWS:16-25`; the calibrated
`MIN_LEG_POINTS=0.50`, `MIN_RECOVERY_RATIO=0.50`, `LOCAL_SPIKE_RATIO=1.30` (`:26-32`); the SQL
slice `load_rows` `:291-295` (09:50–11:15 + instrument literal).

**Duplication measured, not suspected:** `grep -rln "detect_v_shape|REVERSE_V|reverse_v" shared/`
→ no match. `shared/volume.py` has regime baselines but no rolling local baseline;
`shared/structure.py` has no V-shape and no contest. Only the neutral segment arithmetic is
already owned: `shared/measurements.segment_metrics` (`measurements.py:7-13`).

**After the n=14 fix:** unchanged — where the arithmetic lives is independent of how many sessions
feed it. Evidence: `verdicts/late_hour_core.md`.

### V8. `context/market_movement_layer.py`

**Verdict: ABSORB** — adopt `shared/population.usable_sessions` and delegate the segment
arithmetic to `shared/measurements.segment_metrics`, but keep this tool's own cross-day
comparator; the section's one LIFT slot is spent on V7.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `available_dates()` `:298-314` derives dates from DB coverage, not `shared/population.usable_sessions`. |
| R2 | FAIL (narrow) | all windows come from one module-level `WINDOW_SPECS` table `:38-69`; `build_parser` `:806-821` exposes flat-points/efficiency flags only. |
| R3 | PASS | `build_summary` `:450-541` carries numerator + denominator on every rate, e.g. `summary.current_direction[*].denominator = 16`. |
| R4 | PASS | `build_parser` `:806-821`, `main` `:824-871`, guard `:874-879`; no import-time IO. |
| R5 | PASS | `context/findings/market_movement_<all\|date>.json` `:791-796`. |
| R6 | FAIL | not in `run_section.py:57-75`; a standalone derived study is defensible but the reason is nowhere stated. |
| R7 | PASS | no hardcoded metrics outside `WINDOW_SPECS` and the efficiency ladder. |
| R8 | PASS | `coverage` carries observed/complete/missing counts; `missing_previous_sessions=1`, `missing_current_sessions=0` — explicit, not vacuous. |
| R9 | FAIL | `:1-7` states window (09:50–10:30) and join, not population or authority. |

**To ship (ordered)**
1. `:298-314` — replace the DB-coverage date scan with `shared/population.usable_sessions` (S).
2. segment builder — delegate net/path/range/efficiency to `shared.measurements.segment_metrics`;
   keep `direction_label`/`strength_label` `:143-172` local (S).
3. `:1-7` — docstring names the population source, `run_section.py` authority, and says out loud
   that 16 paired sessions means **1 missing previous day** (S).
4. `build_summary` `:450-541` — keep the missing-count fields; they are the honest-absence
   evidence (S).
5. `run_section.py` — either register the tool or state in its docstring why a derived study
   stands alone; do not leave R6 unexplained (S).

**Effort / risk:** S–M · the population swap is the only numeric hazard. Parity gate: the re-run
must still report **17 observed / 16 valid paired**, `missing_previous_sessions=1`,
`missing_current_sessions=0`. Any drift in those four means the new source is not equivalent and
the swap must be reverted.

**ABSORB — adopts / stays / why not LIFT.** Adopts population + `segment_metrics`. Stays locked:
`WINDOW_SPECS` `:38-69`, `direction_label`/`strength_label` `:143-172`,
`compare_movement:387-408` + `previous_available_date:293-295`.
The cross-day same-time comparator **is** genuinely absent from `shared/` — `shared/trend.py`
pairs consecutive hours only and refuses to pair across a gap (`trend.py:130-131`). But
`docs/STATUS.md:14` declares this tool **frozen and verified**, and P3 permits one LIFT per new module.
Recorded as an **explicit deferral**: `shared/` lacks a cross-day comparator; not acted on now.

**After the n=14 fix:** unchanged — V8 reads the DB, never the late-hour artifact; it already
publishes 16 as the denominator and the ABSORB keeps that number.
Evidence: `verdicts/market_movement_layer.md`.

### V9. `context/resistance_outcome.py`

**Verdict: BLOCK** — it cannot be classified until the n=14 defect is fixed and the re-run shows
how large the RESISTED cohort actually is; with one session it describes a single day.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL (inherited) | `--source` defaults to `context/findings/late_hour_movement_all.json` `:219`; it also silently shrinks the sample with `if item.get("status") == "COMPLETE" and "contest" in item` at `:139`. |
| R2 | FAIL (narrow) | anchor `time(10,54)` `:27`/`:47` and `HORIZONS` `:28` are module constants; `build_parser` `:205-212` offers no `--anchor`/`--horizons`. |
| R3 | PASS | `summarize_cohorts` `:93-134` carries count AND denominator per cell `:106-107`, plus `missing_count` `:108`. |
| R4 | PASS | `build_parser` `:205-212`, `main` `:215-224`, guard `:227-228`. |
| R5 | PASS | `context/findings/resistance_outcome_<all\|date>.json` + `.md`. |
| R6 | FAIL | not in `run_section.py:57-75`; no stated reason. |
| R7 | PASS | no hardcoded metrics outside anchor/horizon constants. |
| R8 | FAIL | `future_likelihood_eligible` is hardcoded `False` at `:132` beside a prose reason — it can never turn green, and cannot distinguish "n too small" from "method unsound". |
| R9 | FAIL | `:1` states the comparison, not population/authority. |

**To ship (ordered)** — nothing before the gate opens
1. Wait for the `:27-28` fix and the resulting re-run; the cohort size is unknown until then.
2. Then: inherit population from the source artifact's stamped provenance
   (`shared/population.stamp_population`); delete the ad-hoc `status == "COMPLETE"` filter `:139`.
3. `:132` — derive `future_likelihood_eligible` from the real cohort denominator; keep the prose
   reason only for the closed case.
4. `:205-212` — add `--anchor`/`--horizons` so `:27-28` stop being unfixable module constants.
5. `:1` — docstring gains population and authority.

**Effort / risk:** S to re-run and read cohort sizes; M if the gate opens. Risk: the population fix
moves cohorts from 13/1 to an unknown split. **No parity check is possible or appropriate** — the
unknown is the measurement.

**BLOCK — exact gate.** Open only when **both** hold:
1. the n=14 defect is fixed at `context/late_hour_cli.py:27-28`; **and**
2. on the re-run, the **RESISTED cohort is ≥ 5 sessions at each of the 5/10/15-minute horizons**,
   with a total of **≥ 17** sessions.

Current values (read, not recomputed): `cohort_sizes {UNRESISTED: 13, RESISTED: 1}`;
`horizon_summaries["5"]` RESISTED `count 1 / denominator 1`. A one-session cohort makes every
median a restatement of one day.

- **Gate opens → MODERNISE** (steps 2–5 above).
- **Gate stays closed after the fix (RESISTED < 5) → RETIRE** to `.retired/`: the comparison would
  remain a description of one session, and honest absence requires retiring it rather than
  publishing a one-session median.

**After the n=14 fix:** this verdict is explicitly conditional on it — that is why it is BLOCK and
not MODERNISE today. Evidence: `verdicts/resistance_outcome.md`.

---

## 5. Cross-tool consistency (P3)

**5.1 Conflict found and resolved: V6 vs V7 on whether the contest arithmetic is shared-worthy.**
The batch-B evidence file for V6 says "do not fold `late_hour_core` into a shared module … the
arithmetic is genuinely section-owned". V7 says LIFT. **V7 wins.** Reason: `SECTION_TEMPLATE.md` §5
rule 2 is the test — *"Clock-free algorithms live in `shared/`. Window parameters, fixed windows,
thresholds and labels stay in the owning section."* Once `contest_window`/`prior_window` are
kwargs, `detect_v_shape`/`measure_contest` are clock-free; "no second consumer yet" is not the
test, and the section-only alternative would leave the template's own rule violated. V6's verdict
is unaffected: V6 adopts population and becomes the thin adapter (its section-locked parts are the
window table and the three calibrated scalars). The overruled sentence is flagged in `§4 V6`.

**5.2 At most one LIFT per new shared module — satisfied.** Exactly one LIFT exists: V7 →
`shared/contest_shape.py`. V8's missing cross-day comparator is recorded as a deferral, not a
LIFT, precisely to obey this rule.

**5.3 No two tools claim different shared semantics for the same arithmetic.** Both V7 and V8
touch segment metrics, and **both point at the existing `shared/measurements.segment_metrics`**
(`measurements.py:7-13`) — neither proposes a new home for it. V1 also delegates to it. One
arithmetic, one home.

**5.4 REPLACE claims do not collide.** Only V3 is REPLACE, and it targets
`shared/structure.py::{detect_legs,_build_leg,bucket_by_start}`. No other tool claims that module.
Critically, this is **not** a merge into `shared/start_of_hour.py` or `shared/event_phase.py` — the
classifier is a LEG detector (`run_section.py:20-22`, verified 2026-09-30), and `structure.py` is a
window-agnostic segmenter. The two are different questions and both stay.

**5.5 The verdict that needed a second opinion got one.** V9 is BLOCK rather than MODERNISE because
its code is *not* what is in doubt — its denominator is. That is exactly the taxonomy's "or a data
gate is met" branch, and the gate is named numerically (RESISTED ≥ 5 at 5/10/15 min).

**5.6 The structural defect behind R6.** One tool (V6) is the root orchestrator's 10-11am runner
while `run_section.py` — the section's declared single entrypoint — knows nothing about it. Two
entrypoints, two flag sets. This is a P4 driver: the target tree is only credible if
`orchestrator/run_reports.py:66` is repointed in the same migration step that adds the stage.

**5.7 Publication ordering is a hard constraint, not a preference.** V9 is BLOCK and V6 is the
only tool whose numbers change. Therefore: **no late-hour or resistance number may be published
before the population fix lands and re-runs.** Everything else in this section can be published
now.

---

## 6. Target file structure (P4)

### a) KEEP list — the tools that survive

1. `event_0950_1020_shape_scanner.py` — **ABSORB** → `tools/`
2. `event_length_measurer.py` — **MODERNISE** → `tools/`
3. `event_phase_classifier.py` — **REPLACE** (body delegates) → `tools/`
4. `context/late_hour_cli.py` — **ABSORB** → `pipelines/`
5. `context/late_hour_core.py` — **LIFT** (arithmetic out, remainder stays) → `tools/`
6. `context/market_movement_layer.py` — **ABSORB** → `tools/`
7. `context/resistance_outcome.py` — **BLOCK** → `pipelines/` if the gate opens, `.retired/` if not

Not surviving: `event_london_open_v1.py`, `_explore_shape.py` (RETIRE → `.retired/`).

### b) Target tree

```text
10-11am_open/
├── run_section.py                 # THE only entrypoint.
│                                  # STAGES: shapes | length | phase | late_hour | outcomes
│                                  # flags: (none) | --date | --reports-only | --check | --only | --skip-check
├── README.md                      # REQUIRED doc #3 (today: ABSENT)
├── docs/
│   ├── EVENT_INVENTORY.md         # REQUIRED doc #1 (exists; 2 fixes)
│   ├── FEATURE_MATRIX.md          # REQUIRED doc #2 (today: ABSENT)
│   ├── SECTION_HANDOFF.md         # what a new maintainer must not break
│   ├── KNOWN_ISSUES.md            # incl. the 14-session defect as CLOSED + the range bug
│   ├── LIST_OF_TOOLS.md           # optional, 09-10am precedent
│   ├── SHAPE_SCANNER_OVERVIEW.md  # reference (moved from root; linked from EVENT_INVENTORY:143)
│   ├── PLAN.md                    # moved from root, content unchanged
│   ├── STATUS.md                  # moved from root, content unchanged
│   ├── LATE_HOUR_ROADMAP.md       # moved from root, content unchanged
│   ├── description.md             # moved from root, content unchanged (provenance)
│   ├── 10-11am_event_evidence.md  # moved from root, content unchanged (provenance)
│   ├── PHASE0_LOCAL_TOOL_AUDIT.md
│   └── PHASE1_TOOL_VERDICTS.md    # this file
├── tools/
│   ├── event_0950_1020_shape_scanner.py
│   ├── event_length_measurer.py
│   ├── event_phase_classifier.py
│   ├── late_hour_windows.py       # remainder of late_hour_core: WINDOWS + thresholds + SQL slice
│   └── market_movement_layer.py   # frozen Layer 2
├── pipelines/
│   ├── late_hour_cli.py           # stage `late_hour` (population from shared/)
│   └── resistance_outcome.py      # stage `outcomes` — ONLY if the V9 gate opens
├── renderers/
│   └── late_hour_report.py        # NEW: the Markdown half split out of late_hour_cli
├── tests/
│   ├── test_late_hour_core.py     # moved from context/tests/
│   ├── test_late_hour_cli.py
│   ├── test_market_movement_layer.py
│   └── test_resistance_outcome.py
├── findings/                      # authority for shapes / length / phase (unchanged paths)
├── context/findings/              # late-hour + resistance artifacts (unchanged; see step 7 note)
├── reports/                       # generated Markdown/HTML only. Never hand-edited.
└── .retired/
    ├── 20260930_150523_event_london_open_v1.py
    ├── <UTCstamp>_event_london_open_v1.py   # only if bytes differ from the above
    └── <UTCstamp>_explore_shape.py
```

**Deliberately absent:** `chart/` (this section has no chart), `event_data/normalized/` (only
09-10am earns that layout), and any second runner. `run_section.py` stays the only way in.

### c) Mapping table

| current path | target path | action |
|---|---|---|
| `run_section.py` | `run_section.py` | **KEEP** + edit (STAGES paths, `late_hour`/`outcomes` keys) |
| `event_0950_1020_shape_scanner.py` | `tools/event_0950_1020_shape_scanner.py` | **MOVE** + ABSORB |
| `event_length_measurer.py` | `tools/event_length_measurer.py` | **MOVE** + MODERNISE |
| `event_phase_classifier.py` | `tools/event_phase_classifier.py` | **MOVE** + REPLACE body |
| `event_london_open_v1.py` | `.retired/<UTCstamp>_event_london_open_v1.py` | **RETIRE** |
| `_explore_shape.py` | `.retired/<UTCstamp>_explore_shape.py` | **RETIRE** |
| `context/late_hour_cli.py` | `pipelines/late_hour_cli.py` | **MOVE** + ABSORB |
| `context/late_hour_core.py` | `tools/late_hour_windows.py` | **MOVE (rename)**; its V/contest arithmetic **MERGE INTO `shared/contest_shape.py`** (NEW) |
| `context/market_movement_layer.py` | `tools/market_movement_layer.py` | **MOVE** + ABSORB |
| `context/resistance_outcome.py` | `pipelines/resistance_outcome.py` — or `.retired/` | **MOVE (conditional on V9 gate)** / **RETIRE** |
| `context/tests/test_late_hour_core.py` | `tests/test_late_hour_core.py` | **MOVE** |
| `context/tests/test_late_hour_cli.py` | `tests/test_late_hour_cli.py` | **MOVE** |
| `context/tests/test_market_movement_layer.py` | `tests/test_market_movement_layer.py` | **MOVE** |
| `context/tests/test_resistance_outcome.py` | `tests/test_resistance_outcome.py` | **MOVE** |
| `docs/EVENT_INVENTORY.md` | `docs/EVENT_INVENTORY.md` | **KEEP** + 2 doc fixes (`:63` wrong owner; `:143` link) |
| `docs/PHASE0_LOCAL_TOOL_AUDIT.md` | `docs/PHASE0_LOCAL_TOOL_AUDIT.md` | **KEEP** |
| `docs/PHASE1_TOOL_VERDICTS.md` | `docs/PHASE1_TOOL_VERDICTS.md` | **KEEP** (this file) |
| `PLAN.md` | `docs/PLAN.md` | **MOVE** (content unchanged) |
| `STATUS.md` | `docs/STATUS.md` | **MOVE** (content unchanged) |
| `LATE_HOUR_ROADMAP.md` | `docs/LATE_HOUR_ROADMAP.md` | **MOVE** (content unchanged) |
| `description.md` | `docs/description.md` | **MOVE** (content unchanged; provenance) |
| `10-11am_event_evidence.md` | `docs/10-11am_event_evidence.md` | **MOVE** (content unchanged; provenance) |
| `SHAPE_SCANNER_OVERVIEW.md` | `docs/SHAPE_SCANNER_OVERVIEW.md` | **MOVE** + relink `EVENT_INVENTORY.md:143` |
| — | `README.md` | **NEW** (template §3, 7 sections) |
| — | `docs/FEATURE_MATRIX.md` | **NEW** (template §2, ⭐ SHARED / 🔒 section column) |
| — | `docs/SECTION_HANDOFF.md` | **NEW** |
| — | `docs/KNOWN_ISSUES.md` | **NEW** |
| — | `renderers/late_hour_report.py` | **NEW** (Markdown rendering out of the CLI) |
| — | `shared/contest_shape.py` | **NEW** (V7 LIFT; `shared/` proposal only, not this phase) |

Out of mapping, flagged for later housekeeping: root strays `Restructure plan.txt`,
`volume_filter_09_11.json`, `volume_filter_details.json`, `volume_filter_smoke.md` — not tools,
not in the 9, not touched. `volume_filter_smoke.md` is a `.md`, so it is `KEEP`/`MOVE`-only under
this phase's rules.

### d) Ordered migration steps, each with its parity gate

> **Parity fingerprint (step 0 defines it).** `generated_utc`/`generated_at_utc`/`database` differ
> on every run, so a raw `sha256` is useless as a gate. Use a body hash that strips them:
>
> ```bash
> P="E:/1TradingApp/.venv/Scripts/python.exe"
> fp() { "$P" -c "import json,sys,hashlib
> d=json.load(open(sys.argv[1]))
> def s(o):
>     if isinstance(o,dict): return {k:s(v) for k,v in sorted(o.items()) if k not in {'generated_utc','generated_at_utc','database','db','source'}}
>     if isinstance(o,list): return [s(x) for x in o]
>     return o
> print(hashlib.sha256(json.dumps(s(d),sort_keys=True).encode()).hexdigest()[:16])" "$1"; }
> ```

**Step 0 — baseline.** Record `git rev-parse HEAD`, `fp` for
`findings/shape_0950_1020_both_all.json`, `findings/aggregate_event_data.json`,
`findings/aggregate_phase.json`, `context/findings/late_hour_movement_all.json`,
`context/findings/market_movement_all.json`; record `run_section.py --check` exit code and the
`pytest context/tests -q` summary line.
*Gate:* the six values are written down. No edit yet.

**Step 1 — population fix (V6).** `late_hour_cli.py:27-28` deleted, `:35-42` switched to
`shared/population.usable_sessions`; re-run `--all-dates`; then re-run `resistance_outcome`.
*Gate:* `sessions == 17`; the three stage fingerprints from step 0 are **unchanged**;
`git status --porcelain` lists only `context/late_hour_cli.py` plus the two context artifacts.
This step lands **before** any late-hour number is published.

**Step 2 — move the three stage tools into `tools/`.** `git mv` ×3 and update the module paths in
`run_section.py:58-74` **in the same commit** — the STAGES entries are paths relative to the
section root, so a move without the edit is an instant `--check` failure. `REPORT_SOURCES`
(`:78-85`) and `PER_SESSION_GLOB` (`:93`) stay valid because they point at `findings/`, which does
not move.
*Gate:* `run_section.py --check` exit 0 **and** `--only shapes|length|phase` re-runs reproduce the
step-0 fingerprints.

**Step 3 — the three code verdicts.** V3 REPLACE (`:183` range fix + `detect_legs` +
`bucket_by_start`), V2 MODERNISE (window kwarg, dead constants, INSUFFICIENT_DATA), V1 ABSORB
(population, `segment_metrics`, volume, clock flags, INSUFFICIENT_DATA).
*Gate:* leg count per session identical (17 records / 67 legs); **no negative `range_pts`**
anywhere; shape and length fingerprints unchanged; the only permitted delta is `range_*` in
`aggregate_phase.json`, itemised in the commit message.

**Step 4 — V7 LIFT into `shared/contest_shape.py`.** Before touching `shared/`, pin the OTHER
section: `fp` on `09-10am_open/event_data/normalized/manifest.json` totals and run
`09-10am_open/run_section.py --check`. Add `shared/tests/test_contest_shape.py`. Move the
arithmetic out, point `tools/late_hour_windows.py` at it, delegate `measure_segment` to
`segment_metrics`.
*Gate:* 09-10am `--check` still exit 0 and its pinned totals are identical; `pytest shared/tests
09-10am_open/tests -q` same pass count as step 0; `late_hour_movement_all.json` fingerprint
identical to post-step-1 (the lift must move no number).

**Step 5 — one entrypoint.** `git mv context/late_hour_cli.py pipelines/late_hour_cli.py`; add
STAGES key `late_hour` (`pipelines/late_hour_cli.py`, `["--all-dates"]`,
`["context/findings/late_hour_movement_all.json"]`); repoint `orchestrator/run_reports.py:66` to
`run_section.py` with mode `"section"`; move `context/tests/*` → `tests/`.
*Gate:* `run_section.py --check` exit 0 (now covering four stages); `--only late_hour` reproduces
the artifact fingerprint; `pytest tests -q` matches step 0's count; one root-orchestrator smoke run
changes only this section's artifacts.

**Step 6 — V9 gate.** Read the new `cohort_sizes`. If RESISTED ≥ 5 at 5/10/15 min **and** total ≥ 17
→ `git mv` to `pipelines/resistance_outcome.py`, add STAGES key `outcomes`, then MODERNISE
(provenance, derived eligibility, `--anchor/--horizons`). Otherwise → `.retired/`.
*Gate:* `--check` exit 0 in the first branch; the gate values are quoted verbatim in the commit
message in both branches.

**Step 7 — docs and retirement.** Write `README.md`, `docs/FEATURE_MATRIX.md`,
`docs/SECTION_HANDOFF.md`, `docs/KNOWN_ISSUES.md`; `git mv` the six root `.md` into `docs/`; fix
`EVENT_INVENTORY.md:63` (owner is `event_phase_classifier.py`, not the non-existent
`event_leg_segmenter.py`) and the `:143` link; `git mv` V4/V5 into `.retired/`.
*Gate:* `run_section.py --check` exit 0; `grep -rn "SHAPE_SCANNER_OVERVIEW" docs/` resolves to an
existing file; `ls 10-11am_open/*.py` shows only `run_section.py`; every moved `.md` still exists
(nothing deleted).

**Why this order, in one line each:** the population fix must precede publication (V6/V9 own the
only numbers that change); the tool move must ride with the STAGES edit (`run_section.py:57-85`
globs are section-root-relative); the `shared/` change needs the other section pinned first
(template §5.6); and the orchestrator repoint must land with the new stage, or the root runner keeps
calling a moved file.

---

## 7. Decisions needed by the human

1. **Land the population fix before anything else, and publish no late-hour/resistance number until
   it re-runs.** *Recommendation:* yes — it is one edit (`late_hour_cli.py:27-28`) and it unblocks
   V6, V7's re-run and V9's gate. *Cost of being wrong:* publishing a 14-session late-hour study
   whose "RESISTED cohort" is one day; every downstream number inherits it, and the correction
   looks like a retraction.
2. **Approve the one LIFT: `shared/contest_shape.py` (V7), overruling V6's "section-owned" note.**
   *Recommendation:* yes, after step 1, with the required-kwarg signatures in `§4 V7`.
   *Cost of being wrong:* `shared/` gains a module with one consumer today — real maintenance cost
   for a speculative reuse — or, if refused, the template's "clock-free algorithms live in
   `shared/`" rule stays broken and the next section copies the code again.
3. **Accept `RESISTED ≥ 5 at 5/10/15 min` as the V9 gate.** *Recommendation:* yes; a 1–4 session
   cohort cannot carry a median, and the gate is cheap to re-check because the data is already
   produced. *Cost of being wrong:* set too low and the section publishes noise dressed as a
   cohort comparison; set too high and a real asymmetry stays invisible for months.
4. **Repoint `orchestrator/run_reports.py:66` from `late_hour_cli.py`/"allflag" to
   `run_section.py`/"section".** *Recommendation:* yes, in the same step that adds the `late_hour`
   stage — 09-10am already proved the `section` mode works. *Cost of being wrong:* the root runner
   breaks for every section until reverted, or keeps bypassing the section entrypoint and the
   two-entrypoint defect survives the whole migration.
5. **Accept that V3 REPLACE changes a published number (`range_ticks`), because the current value
   is a bug.** *Recommendation:* accept and label it a bug fix in the report; the live artifact
   contains `"range_pts": -0.25`, which cannot be a range. *Cost of being wrong:* readers see
   phase range figures move without understanding why; the alternative — keeping the bug to keep
   the numbers stable — is worse.
6. **Treat the doc pass as one atomic step: write `README.md` + `docs/FEATURE_MATRIX.md` +
   `SECTION_HANDOFF.md` + `KNOWN_ISSUES.md`, and move the six root `.md` into `docs/` with the
   `EVENT_INVENTORY.md:143` relink in the same commit.** *Recommendation:* yes; the section
   currently fails `SECTION_TEMPLATE.md:8-14` on two of three required documents.
   *Cost of being wrong:* a half-moved docs tree leaves dangling links (the inventory points at a
   file no longer at root), which is exactly the failure the template exists to prevent.

---

## Verification

Acceptance run, 2026-11-09 14:36 UTC, from `10-11am_open/` unless noted.

```text
$ wc -l docs/PHASE1_TOOL_VERDICTS.md
833 docs/PHASE1_TOOL_VERDICTS.md                  # expect >=200            PASS

$ grep -c '^### V' docs/PHASE1_TOOL_VERDICTS.md
9                                                  # expect >=9               PASS

$ grep -cE '\b(PASS|FAIL|NA)\b' docs/PHASE1_TOOL_VERDICTS.md
101                                                # expect >=60              PASS

$ "$P" run_section.py --check
[check] OK at 2026-11-09T14:37:44.934845+00:00
exit=0                                             # expect exit=0            PASS

$ git status --porcelain -- "TradingTools/miniend/scripts/10-11am_open/*.py" | wc -l
0                                                  # expect 0                 PASS

$ git status --porcelain -- "TradingTools/miniend/scripts/shared/*.py" | wc -l
0                                                  # shared/ untouched        PASS

$ ls .opencode/team/runs/20261109-1416-phase1-verdicts/
plan.md  review.md  spec.md  progress.md  verdicts

$ ls .opencode/team/runs/20261109-1416-phase1-verdicts/verdicts | wc -l
9                                                  # one per tool             PASS
```

**Evidence read-back.** All nine `verdicts/*.md` files were read back (401 lines total). Two
defects were repaired at merge, not carried: a joined R5/R6 scorecard row in
`event_phase_classifier.md`, and a `bucket_by_start` citation corrected from `:145` to `:146`.
Three artifact facts were re-read (not recomputed) while merging: `findings/aggregate_phase.json`
= **17 sessions / 67 legs**, with one `"range_pts": -0.25`; and
`context/findings/market_movement_all.json` = 17 scanner sessions / 16 valid pairs.

**Working-tree note.** `git status` also lists `D .shape_scanner_overview_source.md` plus
`?? .retired/20261109_135938_shape_scanner_overview_source.md` (Phase 0's documented duplicate
retire, `PHASE0_LOCAL_TOOL_AUDIT.md:349`) and `D context/Untitled-1.md`. None of the three is
caused by this pass — this pass wrote exactly two things: this report and the run directory. The
`Untitled-1.md` deletion predates it and is flagged, not explained.

---

## OUTCOME (Phase 2B-1, 2026-11-09)

- **V1 — applied.** `tools/shape_0950_1020.py` takes its population from
  `shared.population.usable_sessions`, net/range/path from
  `shared.measurements.segment_metrics` (efficiency stays `|net|/path`), and emits
  `INSUFFICIENT_DATA` on an empty context window. Shape fingerprint unchanged: `46fe35d0495dbe15`.
- **V2 — applied.** `tools/event_length_measurer.py` modernised; its defaults equal the old
  literals, so the length fingerprint is unchanged: `b8b53c5a3c745e8e`.
- **V3 — applied as REPLACE, one documented deviation.** The body delegates to
  `shared.structure.detect_legs` / `_build_leg` / `bucket_by_start`; the leg count is 66, not 67.
  Cause: the two wrong index reads fixed here (range = max(open)-min(high); net = low-open).
  See `docs/KNOWN_ISSUES.md` KI-1 and KI-6 and
  `.opencode/team/runs/20261109-1545-phase2b-code/legs_comparison.md`.
