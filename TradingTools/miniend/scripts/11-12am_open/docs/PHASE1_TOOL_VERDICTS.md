<!-- doc-ref-status: historical -->
> **Historical document.** File references here describe a layout that no longer exists and are
> kept as written. Do not update them to match the current tree; see
> `agents/bonsai/evidence/doc-ref-provenance.json` for when each cited file was removed.

# PHASE 1 — Code-level tool verdicts, `11-12am_open`

**Status:** read-only verdict pass. No `.py`, no `shared/`, no `findings/`, no existing `reports/`
artifact and no generated report was created, edited or moved to produce this file. Four
hand-written `.md` documents were repointed (pointer repairs only) and two were created
(`docs/KNOWN_ISSUES.md`, `docs/SECTION_HANDOFF.md`). `run_section.py --check` still exits 0.

**Time basis:** UTC, taken literally. **Instrument:** NQ. **Data:** `replaydata.duckdb`,
table `bars_1min`, 1-minute bars. **Population:** 20 candidate dates 2026-07-30 … 2026-09-15;
**17 usable sessions**; 2026-07-31 / 08-05 / 08-11 are overnight-rollover days with `NO_DATA` —
**excluded, never "missing"** (`shared/population.py`; `docs/PHASE0_LOCAL_TOOL_AUDIT.md:13-18`).

**Baseline:** `docs/PHASE0_LOCAL_TOOL_AUDIT.md`. Nothing in that file is re-derived here; it is
cited. Where this pass contradicts it, the contradiction is named.

**How this was produced.** The nine bodies were read (function bodies, not docstrings), and every
`file:line` below was re-checked against the source in this session. Per-tool evidence files live
in `.opencode/team/runs/20261109-1945-1112am-phase1/verdicts/`.

---

## 1. Verdict taxonomy (fixed — exactly one per tool)

- **KEEP** — production-ready; only wiring/docs missing. Nothing to fix in the code.
- **MODERNISE** — right tool, stale internals (hardcoded dates/windows, module-level execution,
  missing argparse, no denominator, no JSON artifact). Fix in place.
- **ABSORB** — modernise AFTER adopting shared primitives (`shared/population`, measurements,
  volume, structure); it keeps its own calibrated thresholds and its own window.
- **REPLACE** — a shared module already performs the same task; drop the local detector and port
  only the still-valid parameters. Must name each ported parameter with its value and why it is
  still valid, and name the shared function that replaces the body.
- **LIFT** — no shared equivalent exists; the arithmetic itself should move to `shared/` (the
  section keeps only its window literals and its SQL slice). Must name the proposed module +
  function.
- **RETIRE** — superseded / orphan / scratch; no production path. Archive to `.retired/`, never
  delete.
- **BLOCK** — cannot be classified until a data gate opens. Must name the gate exactly (e.g.
  ">= 30 sessions") and say what changes after it opens.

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

**Library policy (this section only).** For the two pure libraries (V8, V9) the module-level
obligations R4 (argparse/`main`), R5 (JSON artifact) and R6 (STAGES entry) are **NA**; they are
reached through their importers, and their artifact is the importer's. Everything else is judged
on the module's contract.

---

## 3. Scorecard — 9 tools × 9 criteria

Evidence for every cell is in `§4` and in the per-tool evidence files.

| # | Tool | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | `event_1100_opening/measure_four_directions.py` | FAIL | FAIL | PASS | PASS | PASS | PASS | PASS | PASS | FAIL | **MODERNISE** |
| V2 | `event_1100_consumption/run_consumption.py` | FAIL | FAIL | PASS | FAIL | PASS | PASS | PASS | PASS | FAIL | **ABSORB** |
| V3 | `event_1100_structures/run_structures.py` | PASS | FAIL | PASS | FAIL | PASS | PASS | PASS | FAIL | FAIL | **MODERNISE** |
| V4 | `event_1100_smc/run_smc.py` | FAIL | FAIL | PASS | FAIL | PASS | PASS | PASS | FAIL | FAIL | **MODERNISE** |
| V5 | `event_1100_ladder/run_pilot.py` | FAIL | FAIL | PASS | FAIL | FAIL | PASS | PASS | PASS | FAIL | **MODERNISE** |
| V6 | `event_1100_ladder/run_ab.py` | FAIL | FAIL | FAIL | FAIL | PASS | PASS | PASS | FAIL | FAIL | **MODERNISE** |
| V7 | `event_1100_ladder/compose_report.py` | NA | NA | NA | FAIL | NA | PASS | PASS | PASS | FAIL | **MODERNISE** |
| V8 | `event_1100_ladder/detect_atoms.py` | NA | FAIL | PASS | NA | NA | NA | PASS | FAIL | FAIL | **MODERNISE** |
| V9 | `event_1100_ladder/pivot_separation.py` | NA | NA | NA | NA | NA | NA | PASS | NA | FAIL | **LIFT** |

**Census: MODERNISE 7 · ABSORB 1 · LIFT 1 · REPLACE 0 · RETIRE 0 · BLOCK 0 · KEEP 0.**

**Consequence: no tool qualifies as KEEP.** R9 (one-place window + population + authority) fails
on all nine; R4 (argparse) fails on seven. The KEEP gate therefore blocks every candidate that
might otherwise have been "documentation only". Unlike 10-11am, this is **not** a duplication
problem: there is no dead code and no second implementation of anything. It is a **plumbing**
problem — population, clocks and CLI — which is why seven of nine land on MODERNISE.

---

## 4. Verdicts

### V1. `event_1100_opening/measure_four_directions.py`

**Verdict: MODERNISE** — the only tool in the section that measures FLOW → PRIMING → SPIKE →
POST on one denominator, with a proper INSUFFICIENT_DATA/UNSCALABLE vocabulary; its debt is a
DB-derived population, four hardcoded clock constants, and a docstring that states the fix but
not the authority.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `:249-252` — `SELECT DISTINCT CAST(bucket AS DATE) … WHERE instrument='NQ' AND EXTRACT(hour FROM bucket)=11`. Every date in the DB with an 11:00 hour, not `shared/population.usable_sessions`. It happens to yield 17 today; the criterion is the source, and the source is a DB scan. |
| R2 | FAIL | `:52-56` `EVENT_LO/HI`, `FLOW_LO/HI`, `SPIKE_LO = 660`, `SPIKE_MAX_HI = 667` are module constants; the only flags are `--out`/`--json` (`:244-245`). The 11:07 cap is a *finding*, but it is not reachable as a parameter. |
| R3 | PASS | `:351` emits a `**denominator**` row; `:410` `sessions_total`; `:437` `excluded` list with per-date status. |
| R4 | PASS | `argparse` `:37`, `build_parser`-equivalent inline at `:243-245`, `main()` `:243`, guard `:451`. Nothing executes at import. |
| R5 | PASS | `reports/event_1100_opening.json` `:246`, written `:442`; Markdown `event_1100_opening.md` `:245`, written `:393`. |
| R6 | PASS | `run_section.py:54-57` — stage `opening`. |
| R7 | PASS | Regenerable from `bars_1min`; no hand-edited input. |
| R8 | PASS | `:93` `INSUFFICIENT_DATA`, `:98` `UNSCALABLE` (event range < 5 pt), `:126` and `:177` the same two statuses per phase; `:437` carries exclusions into the artifact. The best vocabulary in the section. |
| R9 | FAIL | `:1-11` states the denominator fix and the SPIKE defect; population and authority (`run_section.py`) appear nowhere. |

**To ship (ordered)**
1. `:249-252` — replace the `EXTRACT(hour)=11` scan with `shared/population.usable_sessions(con, "bars_1min")`; stamp provenance with `stamp_population` (S).
2. `:52-56` — expose `--event-lo/--event-hi/--flow-lo/--flow-hi/--spike-lo/--spike-max-hi` with today's values as defaults; no number moves (S).
3. `:1-11` — docstring states window (10:40–11:27 event frame, 11:00–12:00 section), population (17/20, rollovers excluded) and authority (`run_section.py --only opening`) (S).
4. `:393`/`:442` — emit an `INSUFFICIENT_DATA` aggregate record when `sessions_usable < 17`, beside the existing per-session status (S).

**Effort / risk:** S · **no published number moves** while every default equals today's constant.
Parity gate: `sessions_total == 17`, `sessions_usable == 17`, and the per-phase magnitude table is
byte-identical after the population swap.

**Why not ABSORB:** there is no shared primitive to adopt. `shared/event_phase.decompose()` is a
different measurement (normalises by the pre-range `:122,132-133`, takes SPIKE as a single bar
`:116`); the two disagree on SPIKE in **0 of 17** sessions (`docs/EVENT_INVENTORY.md:260`). The
divergence is the product, not a bug.

### V2. `event_1100_consumption/run_consumption.py`

**Verdict: ABSORB** — the measurement is already `shared/consumption.detect_event7`; what is
local is the locked Event 7 clock and the 4/3/2 sensitivity ladders, so the remaining work is
population + CLI + window plumbing, not arithmetic.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `:80-85` — population is a calendar-year timestamp range `>= '2026-01-01 10:30' AND < '2026-12-31 13:00'`. It carries the three rollover dates as `NO_DATA` (`:91`) rather than excluding them, which is why the artifact legitimately reports `rows=20, detail=17`. |
| R2 | FAIL | `:39-42` `SCAN_LO/HI = 630,780`, `SEARCH_LO/HI = 640,720`, `PRE_LO/HI = 630,660`, `RES_LO/HI = 720,765` — module constants, passed into `detect_event7` as kwargs but not exposed. |
| R3 | PASS | Denominator tables `:179` ("they leave the denominators below"), `:271` ("its denominator | the middle_event's own size"), `:472`; `:453` explicitly drops `NO_DATA`/`COVERAGE` rows from rate denominators instead of dividing by 20. |
| R4 | FAIL | `main()` `:79`, guard `:516`, but **no argparse and no `sys.argv` handling at all** (grep). A user cannot ask for one date or a different ladder. |
| R5 | PASS | `reports/event_1100_consumption.json` `:505-507`; Markdown `:503`. |
| R6 | PASS | `run_section.py:58-61` — stage `consumption`. |
| R7 | PASS | Regenerable; the pre-anchor-fix numbers are preserved in `reports/archive/`, not hand-edited in place. |
| R8 | PASS | `:91` `NO_DATA` per date; `:453` filters `NO_DATA`/`COVERAGE` out of the denominators — absence is carried, not hidden. |
| R9 | FAIL | `:1-6` gives the spec name and the outputs; population and authority are absent. |

**To ship (ordered)**
1. `:80-85` — replace the calendar range with `shared/population.usable_sessions`; keep `NO_DATA` rows for the three rollover dates so the 20→17 table survives (S).
2. `:79` — add `--date/--all-dates/--scan-lo/--scan-hi/--search-lo/--search-hi/--pre-lo/--pre-hi/--res-lo/--res-hi`, defaults = today's constants (M).
3. `:1-6` — docstring gains population + authority + the statement that Event 7's clock is **section-locked by spec** (S).
4. `:47-49` — keep the three ladders exactly where they are; they are calibrated data, not library policy (—).

**Effort / risk:** S–M · parity gate: `rows == 20`, `detail == 17`, all three ladders unchanged, and
`event_1100_consumption.json`'s per-date grades identical. The population source changes; the
counts must not.

**ABSORB — adopts / stays.** Adopts `shared/population.usable_sessions` (`:80-85`) and keeps
`shared/consumption.detect_event7` as the body. **Stays section-locked:** the four Event 7 windows
(`:39-42`, spec-locked 2026-09-28), `MIN_MINUTES = 20` (`:44`), and the ladders
`LOOKBACKS/DURATIONS/ATTEMPT_PTS` (`:47-49`).

### V3. `event_1100_structures/run_structures.py`

**Verdict: MODERNISE** — the section's structure authority and its only tool that already uses
`shared/population`; the whole remaining debt is one argparse layer over `WINDOWS`/`BOX_PCT`/
`SCAN_LO`, plus an insufficient-data status.

| R | Result | Evidence |
|---|---|---|
| R1 | PASS | `:34` `from shared.population import usable_sessions`; `:81` `ds, _pop_prov = usable_sessions(con, "bars_1min")`. The comment at `:75-80` records the 20→17 fix explicitly. |
| R2 | FAIL | `:51` `SCAN_LO, SCAN_HI = 640, 750`; `:54` `WINDOWS = (2, 3, 5)`; `:56` `BOX_PCT = 50.0` — all module constants. The only user surface is positional dates (`:70`). |
| R3 | PASS | BOX ladder published as `276/195/135/104` of `327` named structures, with `17/17` sessions at every setting (`event_1100_structures.md:82-85`); `:23` states the rule. |
| R4 | FAIL | `main()` `:69`, guard `:241`, hand-rolled positional parsing `:70`; no `argparse`. |
| R5 | PASS | `reports/event_1100_structures.json` `:235-236` (17 date keys × window ladder); Markdown `:234`. |
| R6 | PASS | `run_section.py:62-65` — stage `structures`. |
| R7 | PASS | Regenerable from the DB; ladders are computed, not pasted. |
| R8 | FAIL | No `INSUFFICIENT_DATA`/`UNSCALABLE` path anywhere in the module (grep). A session with no qualifying legs is an empty `analyse()` record — indistinguishable from a quiet session. |
| R9 | FAIL | `:1-6` states the measurement and the outputs; population, window and authority are absent. |

**To ship (ordered)**
1. `:69-70` — add argparse: `--date/--scans/--windows/--box-pct` with `640/750`, `(2,3,5)`, `50.0` as defaults (M).
2. `:51-56` — feed the three constants from those flags (S).
3. aggregate path — emit an explicit `INSUFFICIENT_DATA` record for a session whose `analyse()` returns no legs (S).
4. `:1-6` — docstring states window (10:40–12:30 scan, 11:00–12:00 frame), population (17/20 via `shared/population`), authority (`--only structures`) (S).

**Effort / risk:** S · no published number moves; defaults equal today's constants. Parity gate:
the `276/195/135/104 of 327` ladder counts and `17/17` coverage are unchanged.

**Why not ABSORB:** it already absorbs everything `shared/smc_events` offers
(`build_legs`, `classify`, `retrace`, `market_direction`, `ladder_count` — all imported `:34-44`).
`shared/population` is already adopted. There is nothing left to absorb; the debt is interface.

### V4. `event_1100_smc/run_smc.py`

**Verdict: MODERNISE** — a clean clock-free wrapper over `shared/smc_structure`, wired into a
stage that silently runs **one date** (`run_smc.py:63`) while two documentation files claim two.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `:63` `dates = […] or ["2026-08-18"]` — a date literal is the default population. The stage path (`run_section.py:66-69` → `run_stages` `:145-153`) strips `sys.argv`, so the stage **always** takes that literal: `reports/event_1100_smc.json` has exactly one key. |
| R2 | FAIL | `:36-38` `SCAN_LO/HI = 640,750`, `MEASURED_LO/HI = 660,720`, `WINDOWS = (1,2,3,5)` — module constants; positional dates are the only CLI. |
| R3 | PASS | `:13` — "rate carries its own denominator. A day with no breaks is reported as zero"; the cross-day table carries `n` per row (`event_1100_smc.md:67-71`). |
| R4 | FAIL | `main()` `:62`, guard `:237`, hand-rolled positional parsing `:63`; no `argparse`, no `--help`. |
| R5 | PASS | `reports/event_1100_smc.json` `:231-232`; Markdown `:230`. |
| R6 | PASS | `run_section.py:66-69` — stage `smc`. |
| R7 | PASS | Regenerable; reads only bars. |
| R8 | FAIL | No `INSUFFICIENT_DATA` path (grep). `:13` covers a day with **no breaks**; a date with **no bars** is a different case and has no status. |
| R9 | FAIL | `:1-6` explains its independence from the census; population, window and authority are absent. |

**To ship (ordered)**
1. `:38` — `WINDOWS` published as a flag `--windows 1,2,3,5` (S).
2. `:36-37` — `--scan-lo/--scan-hi/--measured-lo/--measured-hi` (S).
3. `:63` — replace the literal default with `shared/population.usable_sessions` **or** require an explicit date argument and fail loudly when none is given; do not keep a default that a stage silently inherits (S).
4. `run_section.py:53-78` — the stage's declared population: either a fourth tuple element carrying per-stage argv (`["--dates","2026-08-18","2026-08-14"]`) or an explicit reason the stage is single-session (M — this is the *declared-output* class of defect, shared with V5/V7).
5. `:1-6` — docstring gains population + authority (S).

**Effort / risk:** S (tool) + M (entrypoint) · **risk YES if step 4 is taken**: the SMC report grows
from 1 to 2 rows and any `/1` rate becomes `/2`. That is the correction the docs already claim
(`docs/EVENT_INVENTORY.md:207`, `docs/11-12AM_FEATURE_MATRIX.md:82`). Parity gate: the
`2026-08-18` row is unchanged; only a second row is added.

### V5. `event_1100_ladder/run_pilot.py`

**Verdict: MODERNISE** — a live, well-behaved census driver whose *declared* output
(`event_1100_ladder_BASELINE.md`, `run_section.py:73`) it does not write, and whose real output
(`reports/event_1100_ladder_<date>.json`) is declared nowhere; it is the section's single worst
metadata defect.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `:42` `date_str = args[0] if args else "2026-08-18"` — a date literal default; the stage always inherits it (`run_section.py:145-153`). |
| R2 | FAIL | `SCAN_LO/SCAN_HI` re-exported from `detect_atoms` (`:40-41` there); no flag. |
| R3 | PASS | Per-date JSON carries `n_bars` (`:55`) and the census counts, so every label has the bar partition behind it (`detect_atoms.py:261`). |
| R4 | FAIL | `main()` `:40`, guard `:96`, hand-parsed `--json` (`:43`); no `argparse`. |
| R5 | FAIL | `:56-58` writes `reports/event_1100_ladder_<date>.json` only; `run_section.py:73` declares `event_1100_ladder_BASELINE.md` as this stage's output and **no script writes that file** (grep: the name appears only in `run_section.py:73`). |
| R6 | PASS | `run_section.py:70-73` — stage `ladder` (wired to the wrong declared artifact). |
| R7 | PASS | Census JSON is regenerable from bars. |
| R8 | PASS | `:47-50` — no bars prints `"data gap, not a no-fire result"` and returns 1. Explicit, and the best-worded absence message in the section. |
| R9 | FAIL | `:1-4` states "one session" and usage; population, window (SCAN 10:40–12:30 / MEASURED 11:00–12:00 live in `detect_atoms`) and authority are absent. |

**To ship (ordered)**
1. `run_section.py:73` — change the declaration from `["event_1100_ladder_BASELINE.md"]` to the artifact the tool actually writes, e.g. `["event_1100_ladder_2026-08-18.json"]`, **or** make `run_pilot` write the BASELINE markdown. One of the two, in one commit (S).
2. `:42` — require an explicit date or take the population from `shared/population`; delete the literal default (S).
3. `:40` — add `argparse` with `--date/--json/--scan-lo/--scan-hi` (S).
4. `:1-4` — docstring gains population + window + authority (S).

**Effort / risk:** S · **no published number moves** in branch 1 (declaration change only). Branch 2
(new BASELINE writer) risks a *new* number appearing in a file nobody has regenerated since
2026-09-28 — prefer branch 1. Parity gate: `--check` exit 0 both before and after; the census JSON
bytes are unchanged.

### V6. `event_1100_ladder/run_ab.py`

**Verdict: MODERNISE** — the A/B is real work and worth keeping, but its only machine-readable
output is a 116-byte declaration (`{"depths": […], "status": "provisional"}`) with no counts, so
the "depth ladder" is a list of settings that were never measured.

| R | Result | Evidence |
|---|---|---|
| R1 | FAIL | `:89` `dates = […] or ["2026-08-18"]` — one date by default; the stage inherits it. |
| R2 | FAIL | `SCAN_LO/HI` come from `detect_atoms` (`:27`); `DEPTHS` `:36` is a module constant; no flags. |
| R3 | FAIL | `:198` writes `pivot_depth_ladder.json` = `{"depths": [1,2,3,4,5,6,8,10], "status": "provisional"}` (116 bytes, read). No per-depth leg counts, no denominator. |
| R4 | FAIL | `main()` `:88`, guard `:205`, hand-rolled positional parsing `:89`; no `argparse`. |
| R5 | PASS | `reports/pivot_depth_ladder.json` `:198`; Markdown `:197`. (Exists and is stable — it is just empty of measurements: see R3.) |
| R6 | PASS | `run_section.py:74-77` — stage `ladder_ab`. |
| R7 | PASS | Regenerable from bars. |
| R8 | FAIL | No `INSUFFICIENT_DATA`/`UNSCALABLE` (grep). `"status": "provisional"` is a *caveat*, not an absence status — it cannot distinguish "not measured" from "measured and empty". |
| R9 | FAIL | `:1-6` states the comparison; population/window/authority absent. |

**To ship (ordered)**
1. `:198` — emit the measurement, not the declaration: per depth, `{legs_n, sessions_n, median_leg_bars, agree_with_census_n}` (M).
2. `:89` — explicit dates or `shared/population`; delete the literal default (S).
3. `:88` — add `argparse` with `--dates/--depths` (S).
4. `:1-6` — docstring gains population + window + authority (S).

**Effort / risk:** M · **risk YES in the good direction**: the ladder starts carrying numbers, and
those numbers are new (nothing was published from a 116-byte declaration, so nothing is retracted).
Parity gate: the existing Markdown's prose sections are unchanged; the JSON grows keys, it does not
change values.

### V7. `event_1100_ladder/compose_report.py`

**Verdict: MODERNISE** — a pure renderer with no measurement in it; it fails only the interface
criteria (no argparse, one-date default, no JSON of its own) and it inherits the section's
composer-argv defect.

| R | Result | Evidence |
|---|---|---|
| R1 | NA | Renderer — population is whatever census JSONs it is handed. |
| R2 | NA | No clock in the module. |
| R3 | NA | It renders rates; it computes none. |
| R4 | FAIL | `main()` `:44`, guard `:196`, hand-rolled positional parsing `:45`; no `argparse`. |
| R5 | NA | Its artifact is Markdown by design (`:18`/`:191`); the JSON is its input. |
| R6 | PASS | `run_section.py:88-90` `COMPOSED` → `run_composers()` `:165-183`, called on every non-`--check` run (`:284`). |
| R7 | PASS | Reads only `reports/event_1100_ladder_<date>.json` (`load`); never touches the market and never a hand-edited file. |
| R8 | PASS | `:50-51` — `"no census records found - run run_pilot.py first"` then `return 1`. Explicit refusal, non-zero exit. |
| R9 | FAIL | `:1-6` states the input and the output; population (which dates are composed) and authority (`run_composers`) are absent. |

**To ship (ordered)**
1. `:45` — default to **every** census JSON present in `reports/` (`glob("event_1100_ladder_*.json")`) instead of `["2026-08-18"]`; this is the one fix that also survives `run_composers()` not stripping argv (`run_section.py:165-183`) (S).
2. `:44` — add `argparse` with `--dates/--out` (S).
3. `run_section.py:84-85` — add `event_1100_ladder.md` to `REPORTS` so `--check` covers it; it is currently invisible to both existence and freshness checks (S).
4. `:1-6` — docstring gains population + authority (S).

**Effort / risk:** S · **risk YES, small and desirable**: the composed report goes from one
session to every session that has a census JSON. That is the report finally matching its own
evidence. Parity gate: `--check` exit 0 and the composed report's per-date blocks are a superset of
today's single block.

**Why not KEEP:** R4 FAIL is inside the gate set. The composer is otherwise the healthiest module
in the section.

### V8. `event_1100_ladder/detect_atoms.py`

**Verdict: MODERNISE** — the census is the section's *record* and is deliberately not mergeable
into `shared/structure.py` (Phase 0 §4 explicit non-merge); what it needs is parameterised
windows/thresholds, an absence status, and a docstring that names its authority.

| R | Result | Evidence |
|---|---|---|
| R1 | NA | Pure library — the caller supplies bars; population is the importer's job. |
| R2 | FAIL | `:40-41` `SCAN_LO, SCAN_HI = 640, 750` and `MEASURED_LO, MEASURED_HI = 660, 720` are module constants used by `ZONES` `:42-47`; `AtomConfig` thresholds are dataclass defaults `:56-80`. House style is required kwargs (`shared/spike_builder.py:378-379`). |
| R3 | PASS | `:261` `assert covered == len(bars)` — the partition makes the denominator (bar count) explicit; the census returns per-zone counts. |
| R4 | NA | Library by design: no `argparse`, no `main()`, no guard (grep). |
| R5 | NA | Returns a dict; the artifact belongs to `run_pilot`/`run_ab`. |
| R6 | NA | Reached through `run_pilot.py:21` and `run_ab.py:27`. |
| R7 | PASS | Pure arithmetic over supplied bars; no file IO. |
| R8 | FAIL | `:261` **raises** on a partition break instead of returning a status; an empty bar list yields an empty census with no `INSUFFICIENT_DATA`. |
| R9 | FAIL | `:1-13` states the window and the design rules, and cites `PLAN.md` §12 — which is now `.retired/20261109_193420_PLAN.md`. Population and authority absent. |

**To ship (ordered)**
1. `:40-47` — turn `SCAN_LO/HI`, `MEASURED_LO/HI` and `ZONES` into required keyword arguments of `census()`; keep the literals in `run_pilot`/`run_ab` (M).
2. `:56-80` — `AtomConfig` gains no defaults (or the defaults are re-declared at the call site) so a threshold cannot hide in the module (S).
3. `:261` — return `{"status": "INSUFFICIENT_DATA", …}` for `len(bars) == 0` instead of asserting (S).
4. `:56` — repoint the `PLAN.md §12` citation to `.retired/20261109_193420_PLAN.md` (S).
5. `:1-13` — docstring gains population + authority (`run_pilot.py` → `run_section.py --only ladder`) (S).

**Effort / risk:** M · **risk**: turning module constants into kwargs touches both importers in the
same commit. Parity gate: the census JSON for `2026-08-18` is byte-identical (the values passed are
today's constants); `test_atoms.py` (241 lines) passes unchanged.

**Explicit non-merge (do not "fix" this).** `shared/structure.detect_legs` skips zero-sign bars and
drops unqualified legs; the census partitions **every** bar and discards nothing. That difference is
the reason the user asked to keep the census (`docs/EVENT_INVENTORY.md:248`). Merging would delete
the record. `docs/PHASE0_LOCAL_TOOL_AUDIT.md:273-276` states this; it is repeated here because a
future REPLACE pass will otherwise try it.

### V9. `event_1100_ladder/pivot_separation.py`

**Verdict: LIFT** — minimum-separation pivot detection has no home in `shared/` (`zigzag.py` is
wick- and confirmation-gated, a different rule), the arithmetic is clock-free by construction, and
the section already flags it as the promotion candidate; it should move to `shared/` **after** its
`depth` ladder is calibrated.

| R | Result | Evidence |
|---|---|---|
| R1 | NA | Pure library — caller supplies values/bars. |
| R2 | NA | No clock anywhere in the module (`:1-20`; `_local_extrema` takes `margin`). Nothing to parameterise. |
| R3 | NA | Emits index lists, not rates. |
| R4 | NA | Library by design. |
| R5 | NA | Returns lists; the artifact belongs to `run_ab`. |
| R6 | NA | Reached through `run_ab.py:28` and `event_1100_ladder/tests/test_pivot_separation.py:18`. |
| R7 | PASS | Pure numpy over supplied values; no file IO; no hand-edited input. |
| R8 | NA | "No pivots" is an empty list — a legitimate result for a detector, not a vacuous green. |
| R9 | FAIL | `:1-20` gives the provenance and the scipy rationale, and cites `PLAN.md` (now retired, `:20`); population and authority absent. |

**To ship (ordered)**
1. Calibrate `depth` (surface it as the gate — see **C1** below); the ladder is already declared
   (`DEPTHS` in `run_ab.py:36`) but carries no counts (`pivot_depth_ladder.json`, 116 bytes).
2. `shared/pivot_separation.py` — move `_local_extrema`, `_thin` and the public pivot helpers; every
   window/threshold becomes a required keyword (M).
3. Keep in the section: the depth ladder `(1,2,3,4,5,6,8,10)`, the A/B caller, the report layout (—).
4. `:20` — repoint the `PLAN.md` citation to `.retired/20261109_193420_PLAN.md` (S).
5. `:1-20` — docstring gains population + authority (S).

**Effort / risk:** S (lift is mechanical) · **risk**: `shared/` gains a module with one consumer
today. That is the recorded cost; the benefit is that 09-10am/10-11am's next pivot need does not
copy 190 lines.

**LIFT — proposed module `shared/pivot_separation.py`**

```python
def separated_pivots(
    values: Sequence[float],
    *,
    depth: int,
    kind: str = "both",          # "high" | "low" | "both"
    margin: int | None = None,   # None -> depth (the min-separation rule)
) -> list[int]: ...

def pivot_legs(
    bars: Sequence[Sequence[Any]],
    *,
    depth: int,
    kind: str = "both",
) -> list[dict[str, Any]]: ...
```

Every knob is a **required** keyword except the two that are pure aliases of `depth`, so no clock or
threshold can hide in the module (house style: `shared/spike_builder.py:378-379`).

**What stays in the section:** `DEPTHS = (1,2,3,4,5,6,8,10)` (`run_ab.py:36`), the width of the
sweep, the A/B report layout (`run_ab.py:35`), and the `B_TIME/B_OPEN/...` column indices
(`pivot_separation.py:27`) — those are this section's bar layout.

**Duplication measured, not suspected:** `grep -rn "find_peaks\|min_separation\|separated_pivots"
shared/` → no match. `shared/zigzag.py` requires `confirm_bars` and applies `_wick_ok`
(`shared/zigzag.py:63,78,119`); this module has neither. Different rule, different result.

**C1 — the calibration gate (named exactly).** Lift only when
`reports/pivot_depth_ladder.json` carries, for each of the 8 depths, **`legs_n` and `sessions_n` on
all 17 usable sessions**, and a chosen `depth` is stated with its evidence. Today the file is
`{"depths": [...], "status": "provisional"}` — 116 bytes, zero measurements. Until C1 opens the
verdict stands (ownership is not in doubt); the *migration step* is what waits.

---

## 5. Cross-tool consistency (P3)

**5.1 At most one LIFT — satisfied.** Exactly one LIFT exists: V9 → `shared/pivot_separation.py`.
V8 `detect_atoms` was **not** lifted even though it is equally section-unique, because a second new
module would double the maintenance surface for one consumer each, and Phase 0 records an explicit
non-merge for the census.

**5.2 No REPLACE at all — and that is the finding.** The three wrappers (V2, V3, V4) already delegate
their *measurement* to `shared/`. What they add is the report, the ladder and the window — none of
which `shared/` contains (no shared module writes Markdown; verified by listing `shared/` — 18
modules, all numerics). A REPLACE verdict would delete the only thing the section owns. This is the
opposite of 10-11am, where `event_phase_classifier`'s body duplicated `shared/structure` line for
line.

**5.3 No RETIRE — and Phase 0 proved why.** Six of nine are reachable from the entrypoint (five
STAGES + one COMPOSED); the two libraries are imported by two stage tools and by the test suite.
There is no orphan and no scratch file. Nothing goes to `.retired/` in this pass.

**5.4 Two tools touch the same clock, one owns it.** V2 (`run_consumption`) uses `630/780/640/720/
630/660/720/765`; V1 (`measure_four_directions`) uses `630/660/660/667/660/720`; V3/V4/V5/V6/V8 use
`640/750/660/720`. These are **four different windows for four different questions**
(pre-11:00 extreme / Event 7 search / 11:00 event frame / 10:40–12:30 scan) and the feature matrix
already separates them (`docs/11-12AM_FEATURE_MATRIX.md:61-67`). The single table row at `:64`
conflates them — fixed in this pass (`§7 D5`). **No tool may "unify" these constants.**

**5.5 One arithmetic, one home.** V1 is the only tool that computes phase magnitudes; `shared/event_phase`
is a *different* decomposition (0/17 SPIKE agreement, `docs/EVENT_INVENTORY.md:260`). No verdict
proposes moving V1's arithmetic into `shared/event_phase` or vice versa — merging the two would
silently rewrite a published report. Recorded as an explicit non-merge.

**5.6 The metadata defects are one class.** BASELINE.md orphan (`run_section.py:73`), the composed
report missing from `REPORTS` (`:84-85`), and `run_composers()` not stripping argv (`:165-183`) are
all *declared-output drift*: the manifest and the code disagree about what a stage produces. They
should be fixed in **one** commit, not three, or the manifest will drift again.

**5.7 Publication ordering.** Nothing in this pass changes a published number; V5 step 1 and V7 step
1 do change *what is published* (a declaration and a row count), not the values. **No number needs a
retraction.** The one thing that must not be published before its fix is the SMC cross-day rate
(V4): today it is a `/1` rate and the docs call it `/2`.

---

## 6. Target file structure (P3)

### a) KEEP list — the tools that survive

1. `event_1100_opening/measure_four_directions.py` — **MODERNISE** → `pipelines/measure_four_directions.py`
2. `event_1100_consumption/run_consumption.py` — **ABSORB** → `pipelines/run_consumption.py`
3. `event_1100_structures/run_structures.py` — **MODERNISE** → `pipelines/run_structures.py`
4. `event_1100_smc/run_smc.py` — **MODERNISE** → `pipelines/run_smc.py`
5. `event_1100_ladder/run_pilot.py` — **MODERNISE** → `pipelines/run_pilot.py`
6. `event_1100_ladder/run_ab.py` — **MODERNISE** → `pipelines/run_ab.py`
7. `event_1100_ladder/compose_report.py` — **MODERNISE** → `renderers/render_ladder_report.py`
8. `event_1100_ladder/detect_atoms.py` — **MODERNISE** → `tools/detect_atoms.py`
9. `event_1100_ladder/pivot_separation.py` — **LIFT** → `shared/pivot_separation.py` (after gate C1)

Nothing retires. The section keeps all nine tools; six move to `pipelines/`, one to `renderers/`,
one to `tools/`, one to `shared/`.

**Placement rule (so the tree stays decidable):** one STAGES entry = one module in `pipelines/`;
a module that computes and returns with no file IO = `tools/`; a module that renders Markdown =
`renderers/`. This matches 10-11am's `pipelines/late_hour_cli.py` + `renderers/late_hour_report.py`
split.

### b) Target tree

```text
11-12am_open/
├── run_section.py                  # THE only entrypoint.
│                                   # STAGES: opening | consumption | structures | smc | ladder | ladder_ab
│                                   # flags: (none) | --date | --only | --reports-only | --check
├── README.md                       # REQUIRED doc #3 (exists; 6 pointer repairs)
├── docs/
│   ├── EVENT_INVENTORY.md          # REQUIRED doc #1 (exists; 3 pointer repairs)
│   ├── FEATURE_MATRIX.md           # REQUIRED doc #2 — RENAMED from 11-12AM_FEATURE_MATRIX.md
│   ├── KNOWN_ISSUES.md             # NEW (this pass) — 5 entrypoint defects + 2 matrix errors
│   ├── SECTION_HANDOFF.md          # NEW (this pass) — the two traps
│   ├── EVENT_1100_HOW_IT_WORKS.md  # MOVED from event_1100_ladder/HOW_IT_WORKS.md
│   ├── PHASE0_LOCAL_TOOL_AUDIT.md  # KEEP
│   └── PHASE1_TOOL_VERDICTS.md     # KEEP (this file)
├── pipelines/
│   ├── measure_four_directions.py  # stage opening
│   ├── run_consumption.py          # stage consumption
│   ├── run_structures.py           # stage structures — STRUCTURE AUTHORITY
│   ├── run_smc.py                  # stage smc
│   ├── run_pilot.py                # stage ladder
│   └── run_ab.py                   # stage ladder_ab
├── renderers/
│   └── render_ladder_report.py     # was compose_report.py (COMPOSED)
├── tools/
│   ├── detect_atoms.py             # census library
│   └── (pivot_separation.py until gate C1; then shared/)
├── tests/
│   ├── test_atoms.py               # moved from event_1100_ladder/tests/
│   └── test_pivot_separation.py    # moved from event_1100_ladder/tests/
├── findings/                       # JSON authority (moved from reports/*.json)
├── reports/                        # Markdown only, generated. Never hand-edited.
├── .retired/
│   ├── 20261109_193420_PLAN.md
│   └── 20261109_193420_what_i_noticed.md
└── DETECTORS.md                    # KEEP (dead-code index; 2 pointer repairs)
```

**Deliberately absent:** `legacy_scaffold/` (deleted in `a7d8740`, indexed by `DETECTORS.md`), and
`event_1100_opening/archive/` (absent on disk; `README.md:105` still lists it — repaired in this
pass).

**`DETECTORS.md` stays at root on purpose:** it is an index of code that no longer exists, not a
document about this section's tools. Moving it into `docs/` would imply it documents something live.

### c) Mapping table

Every file in the section, and the action it takes.

| current path | target path | action |
|---|---|---|
| `run_section.py` | `run_section.py` | **KEEP + EDIT** (STAGES paths after the moves; `ladder` declaration; `REPORTS` + `event_1100_ladder.md`; composer argv) |
| `event_1100_opening/measure_four_directions.py` | `pipelines/measure_four_directions.py` | **MOVE** + MODERNISE (V1) |
| `event_1100_consumption/run_consumption.py` | `pipelines/run_consumption.py` | **MOVE** + ABSORB (V2) |
| `event_1100_structures/run_structures.py` | `pipelines/run_structures.py` | **MOVE** + MODERNISE (V3) |
| `event_1100_smc/run_smc.py` | `pipelines/run_smc.py` | **MOVE** + MODERNISE (V4) |
| `event_1100_ladder/run_pilot.py` | `pipelines/run_pilot.py` | **MOVE** + MODERNISE (V5) |
| `event_1100_ladder/run_ab.py` | `pipelines/run_ab.py` | **MOVE** + MODERNISE (V6) |
| `event_1100_ladder/compose_report.py` | `renderers/render_ladder_report.py` | **MOVE (rename)** + MODERNISE (V7) |
| `event_1100_ladder/detect_atoms.py` | `tools/detect_atoms.py` | **MOVE** + MODERNISE (V8) |
| `event_1100_ladder/pivot_separation.py` | `shared/pivot_separation.py` | **LIFT** (V9) — only after gate C1; until then `tools/pivot_separation.py` |
| `event_1100_ladder/tests/test_atoms.py` | `tests/test_atoms.py` | **MOVE** |
| `event_1100_ladder/tests/test_pivot_separation.py` | `tests/test_pivot_separation.py` | **MOVE** |
| `event_1100_ladder/HOW_IT_WORKS.md` | `docs/EVENT_1100_HOW_IT_WORKS.md` | **MOVE** (content unchanged) + relink 3 pointers |
| `docs/EVENT_INVENTORY.md` | `docs/EVENT_INVENTORY.md` | **KEEP** + 3 pointer repairs (`:290-292`) |
| `docs/11-12AM_FEATURE_MATRIX.md` | `docs/FEATURE_MATRIX.md` | **RENAME** (template §2 name) + 2 factual fixes (`:64`, `:110`) + 3 pointer repairs (`:172-174`) |
| `docs/KNOWN_ISSUES.md` | `docs/KNOWN_ISSUES.md` | **NEW** (this pass) |
| `docs/SECTION_HANDOFF.md` | `docs/SECTION_HANDOFF.md` | **NEW** (this pass) |
| `docs/PHASE0_LOCAL_TOOL_AUDIT.md` | `docs/PHASE0_LOCAL_TOOL_AUDIT.md` | **KEEP** |
| `docs/PHASE1_TOOL_VERDICTS.md` | `docs/PHASE1_TOOL_VERDICTS.md` | **KEEP** (this file) |
| `README.md` | `README.md` | **KEEP** + 3 pointer repairs in the layout block (`:89-93`) |
| `DETECTORS.md` | `DETECTORS.md` | **KEEP** + 2 pointer repairs (`:60-62`) |
| `event_1100_opening.md` | `reports/event_1100_opening.md` | **MOVE** (generated) — `--check`-guarded output |
| `event_1100_consumption.md` | `reports/event_1100_consumption.md` | **MOVE** (generated) |
| `event_1100_structures.md` | `reports/event_1100_structures.md` | **MOVE** (generated) |
| `event_1100_smc.md` | `reports/event_1100_smc.md` | **MOVE** (generated) |
| `event_1100_ladder.md` | `reports/event_1100_ladder.md` | **MOVE** (composed) + **ADD TO `REPORTS`** |
| `event_1100_ladder_vs_pivots.md` | `reports/event_1100_ladder_vs_pivots.md` | **MOVE** (generated) |
| `event_1100_ladder_BASELINE.md` | `reports/event_1100_ladder_BASELINE.md` | **MOVE + FREEZE** — no script writes it; keep as a dated provenance snapshot, remove it from `STAGES` |
| `reports/*.json` (7 files: opening, consumption, structures, smc, ladder_2026-08-18, ladder_2026-08-14, pivot_depth_ladder) | `findings/*.json` | **MOVE** (authority) — requires `find_output` edit in the same commit |
| `reports/archive/` | `findings/archive/` | **MOVE** (provenance: pre-anchor-fix copy) |
| `.retired/20261109_193420_PLAN.md` | unchanged | **KEEP** (no links edited to it; the 6 pointers now name it) |
| `.retired/20261109_193420_what_i_noticed.md` | unchanged | **KEEP** |

Out of mapping (not tools, not touched): none — the section root holds no strays.

### d) Ordered migration steps, each with a parity gate

> **Parity fingerprint (step 0 defines it).** `generated_utc` / `generated_at_utc` / `database`
> differ on every run, so a raw `sha256` is useless. Use a body hash that strips them:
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
>
> Record fingerprints **before any move** — after the first `git mv` the paths in `run_section.py`
> no longer resolve and `--check` cannot reproduce anything.

**Step 0 — baseline (no edit).** Record `git rev-parse HEAD`; `fp` for
`reports/event_1100_opening.json`, `reports/event_1100_consumption.json`,
`reports/event_1100_structures.json`, `reports/event_1100_smc.json`,
`reports/event_1100_ladder_2026-08-18.json`, `reports/pivot_depth_ladder.json`; the `--check` exit
code; and `pytest event_1100_ladder/tests -q` summary.
*Gate:* six fingerprints + exit code + test summary written down. No edit yet.

**Step 1 — metadata fixes in `run_section.py` only (no moves).** `:73` declaration → the JSON that
`run_pilot` writes; `:84-85` `REPORTS` gains `event_1100_ladder.md`; `run_composers()` gains the same
argv-strip as `run_stages()` (`:145-153`) **or** V7's step 1 lands first (glob every census JSON).
*Gate:* `--check` exit 0; `git status --porcelain` lists only `run_section.py`; the six step-0
fingerprints are identical.

**Step 2 — stage tools into `pipelines/` (6 moves) with the STAGES edit in the same commit.**
`git mv` ×6, then rewrite `run_section.py:53-78` paths. `find_output` `:116` builds
`HERE / rel.split("/")[0] / name`, so it keeps working with the new folder names.
*Gate:* `--check` exit 0 **and** `--only <each stage>` reproduces the step-0 fingerprint for that
stage.

**Step 3 — libraries and renderer.** `git mv detect_atoms.py tools/`, `pivot_separation.py tools/`
(until C1), `compose_report.py renderers/render_ladder_report.py`; update the three import sites
(`run_pilot.py:21`, `run_ab.py:27-28`, `compose_report` path in `run_section.py:89`) in the same
commit.
*Gate:* `--check` exit 0; `pytest tests -q` count equals step 0's; `--only ladder_ab` fingerprint
unchanged.

**Step 4 — the code verdicts (V1–V8), one commit each.** V1 population+clocks, V2 population+CLI,
V3 CLI+absence, V4 population/CLI, V5 declaration+CLI, V6 measured ladder, V7 glob+argparse, V8
kwargs+absence.
*Gate:* one fingerprint row per commit — the only permitted deltas are the ones each verdict names
(V4 adds a date, V6 adds counts, V7 adds a date block). Any other change reverts the commit.

**Step 5 — evidence split: `reports/*.json` → `findings/*.json`, root `*.md` → `reports/*.md`.**
One commit: 7 JSON + `archive/` → `findings/`; 7 root Markdown → `reports/`; edit every `OUT`/
`REPORTS` constant in the six pipelines and the renderer; edit `find_output` `:102-124` to search
`findings/` first and drop the `<subfolder>/` candidate; edit `EVIDENCE`/`REPORTS` derivation.
*Gate:* `--check` exit 0; all seven fingerprints identical to step 4's final state; every old path
absent (`ls reports/*.json` → empty) and every new path present.

**Step 6 — V9 LIFT, gated on C1.** Before touching `shared/`, pin the other sections:
`09-10am_open/run_section.py --check` and `10-11am_open/run_section.py --check` must both exit 0.
Then add `shared/pivot_separation.py` + `shared/tests/test_pivot_separation.py`, move the arithmetic,
leave `DEPTHS` and the report in `run_ab`.
*Gate:* **C1** — `pivot_depth_ladder.json` carries `legs_n` + `sessions_n` for all 8 depths on 17
sessions; both sibling sections still `--check` exit 0; `--only ladder_ab` fingerprint from step 4
unchanged.

**Step 7 — docs.** Rename `docs/11-12AM_FEATURE_MATRIX.md` → `docs/FEATURE_MATRIX.md`; move
`HOW_IT_WORKS.md`; repair the three `EVENT_INVENTORY.md:290-292` pointers, the `README.md:89-93`
block and `DETECTORS.md:60-62`; write the final `README.md` run table.
*Gate:* `--check` exit 0; `grep -rn "11-12AM_FEATURE_MATRIX" .` → no hit; every `.md` that existed at
step 0 still exists somewhere (nothing deleted).

**Why this order, in one line each:** the manifest must agree with the code *before* anything moves
(step 1); the moves must ride with their path edits or `--check` dies instantly (steps 2–3); the code
changes come after the paths are stable so a fingerprint diff means a code change, not a move (step
4); the evidence split is last among code because it touches every write path at once (step 5); the
`shared/` change needs both sibling sections pinned (step 6); docs last because every pointer
depends on where the files finally live (step 7).

---

## 7. Decisions needed by the human

1. **D1 — build the 8-block spike report?** *Not approved in this pass* (see `§8`). The section has
   no volume measurement at all: `grep -rn "volume" --include=*.py 11-12am_open` returns two lines,
   neither of which gates anything (`measure_four_directions.py:236` selects the column and never
   uses it; `run_structures.py:228` is prose). **Gate G1** is named in `§8`: block 6's semantics.
   *Recommendation:* approve with **block 6 = `shared/consumption.detect_event7` on the spike leg's
   own origin** (09-10am parity), and state in the report header that it will not agree with
   `event_1100_consumption.md`. *Cost of being wrong:* a second consumption number in the section
   that disagrees with the first, with no visible reason unless the header says so.
2. **Fix the `ladder` stage's declared output** (`run_section.py:73`). *Recommendation:* declare the
   per-date census JSON (the file that exists), and move `event_1100_ladder_BASELINE.md` to
   `reports/` as a dated provenance snapshot that is explicitly not rebuildable. *Cost of being
   wrong:* either direction is recoverable, but leaving it makes `--check` certify a file no code
   produces.
3. **Accept the `smc` population decision** (`run_smc.py:63` vs `EVENT_INVENTORY.md:207`).
   *Recommendation:* make the stage explicit (pass two named dates or the 17-session population)
   rather than leaving a bare run at one date. *Cost of being wrong:* the SMC cross-day table
   publishes a `/1` rate that the docs describe as `/2`.
4. **Approve the evidence split** `reports/*.json` → `findings/*.json` (step 5). *Recommendation:*
   yes — `reports/` currently means "JSON evidence" here and "generated Markdown" in 09-10am/10-11am,
   which is exactly the re-learning cost `SECTION_TEMPLATE.md:1-6` exists to remove. *Cost of being
   wrong:* a bad split breaks all six stages at once; hence the mandatory single-commit gate.
5. **Approve the rename** `docs/11-12AM_FEATURE_MATRIX.md` → `docs/FEATURE_MATRIX.md`.
   *Recommendation:* yes — template §2 names the file, and the four other sections already use it.
   *Cost of being wrong:* four inbound links to repair; all four are in this section.
6. **Approve the LIFT** `shared/pivot_separation.py` after gate C1. *Recommendation:* yes, but only
   after calibration; until then the module stays in `tools/`. *Cost of being wrong:* `shared/` gains
   a module with one consumer today.

---

## 8. D1 — the spike report, specified but not built

**Answer to the question as asked: the measurement does not exist.** There is no
`reports/11-12am_spike_measurements.md`, no pipeline, and no volume gate. The only volume reference
in the section is a `SELECT … volume` column that is never read (`measure_four_directions.py:236`).

**This pass did not build it.** Phase 0 §7 decision 1 is a human decision, and this session is
non-interactive, so no approval could be recorded; building it would have meant inventing one. The
recipe below is complete enough to execute verbatim, and `docs/KNOWN_ISSUES.md` records the state
honestly: **T2 (11:00 volume-spike gate) was never implemented and stays unimplemented.**

### 8.1 If approved — the build

| item | value |
|---|---|
| Copy from | `10-11am_open/pipelines/spike_measurements.py` (306 lines) |
| Renderer | `10-11am_open/renderers/render_spike_measurements.py` (478 lines) — the 8 block headings are hardcoded strings at `:162,179,196,207,245,261,277,309`, so "the same 8 blocks" is a copy |
| Land at | `pipelines/spike_measurements.py`, `renderers/render_spike_measurements.py`, `reports/11-12am_spike_measurements.md`, `tests/test_spike_measurements.py` |
| Clock constants to change (5) | source `10-11am_open/pipelines/spike_measurements.py:85-94`: `LO=dtime(10,0)` → `dtime(11,0)`; `HI=dtime(11,0)` → `dtime(12,0)`; `PRE_ROLL=dtime(9,0)` → `dtime(10,0)`; `SECTION_RANGE=(dtime(10,0), dtime(11,0))` → `(dtime(11,0), dtime(12,0))`; `OUT` → `reports/11-12am_spike_measurements.md` (`DB` is unchanged) |
| Shared calls | `shared/spike_builder.build_spike_events(sessions, *, lo, hi, pre_roll, section_range)` — required kwargs, no defaults (`shared/spike_builder.py:378-379`); `shared/spike_recurrence.SpikeConfig` + `episodes(..., contiguous=True)` for the trailing LIVE view; `shared/smc_events.MIN_LEG_BARS` / `LEG_RANGE_FRAC` for block 1's structure break (imported the same way at `09-10am_open/pipelines/spike_measurements.py:50-56`) |
| Wiring | **standalone**, not a STAGES entry — mirrors 09-10am/10-11am, where the spike report owns itself |
| Parity test | `tests/test_spike_measurements.py` pins **n_sessions**, the **per-class counts** for blocks 2/4/5, and the **episode count** from block 3b |

### 8.2 G1 — the gate this build must pass before it can be trusted

**Block 6 (consumption) has two defensible owners:**

| option | semantics | consequence |
|---|---|---|
| **A — spike-leg origin** (09-10am parity) | call `shared/consumption.detect_event7` on the leg that the spike started | method-identical to the two sibling reports; **disagrees** with `event_1100_consumption.md` on the days where the largest ≥20-min run is not the spike leg |
| **B — quote the section report** | read `event_1100_consumption.md` / its JSON | self-consistent with the section's Event 7; **breaks** parity with 09-10am/10-11am, and the report's block 6 becomes a citation, not a measurement |

**G1 is open until a human picks A or B.** The recommendation is **A**, with the report header
carrying one sentence: *"Block 6 measures consumption from the spike leg's own origin; it will not
agree with `event_1100_consumption.md`, which measures the largest ≥20-minute directional run."*
Without that sentence the two documents look like a contradiction rather than two questions.

### 8.3 If not approved — what is recorded

`docs/KNOWN_ISSUES.md` entry **KI-7**: "T2 (11:00 volume spike gate) was never implemented; no
spike-measurement report exists; stays unimplemented until D1 is approved (gate G1 open)." Nothing
else changes: no placeholder report is created, because a report with no pipeline behind it is
exactly the `event_1100_ladder_BASELINE.md` defect this pass is trying to remove.

---

## 9. Verification

See the run directory (`review.md`) for the acceptance transcript. Summary:

- `wc -l docs/PHASE1_TOOL_VERDICTS.md` — see `§9.1`.
- `grep -c '^### V'` — 9.
- `run_section.py --check` — exit 0 before and after.
- `git status --porcelain -- '*.py'` — 0.

### 9.1 Acceptance transcript

Run 2026-11-09T19:54Z, from `TradingTools/miniend/scripts/11-12am_open/`:

```text
$ wc -l docs/PHASE1_TOOL_VERDICTS.md
738 docs/PHASE1_TOOL_VERDICTS.md          # threshold >= 200   PASS
                                          # (768 after this section was appended)

$ grep -c '^### V' docs/PHASE1_TOOL_VERDICTS.md
9                                         # threshold >= 9     PASS

$ grep -cE '\b(PASS|FAIL|NA)\b' docs/PHASE1_TOOL_VERDICTS.md
93                                        # threshold >= 60    PASS (100 after append)

$ "E:/1TradingApp/.venv/Scripts/python.exe" run_section.py --check
[check] OK at 2026-11-09T19:54:11.126213+00:00
exit=0                                    # threshold 0        PASS

$ git status --porcelain -- '*.py' | wc -l
0                                         # threshold 0        PASS

$ ls .opencode/team/runs/20261109-1945-1112am-phase1/ 
plan.md  progress.md  review.md  spec.md  verdicts

$ ls .opencode/team/runs/20261109-1945-1112am-phase1/verdicts | wc -l
9                                         # one per tool       PASS
```

**Scope audit.** `git status --porcelain` for the section lists exactly: the two pre-existing
`.retired/` renames, four modified `.md`, and three new `docs/*.md`. Zero `.py`, zero JSON, zero
`findings/`, zero generated report, zero `shared/` file. The two retire-renames (`PLAN.md`,
`what_i_noticed.md`) pre-date this pass and are listed only because they are still unstaged.
