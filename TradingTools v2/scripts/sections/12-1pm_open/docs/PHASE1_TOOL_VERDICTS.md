<!-- doc-ref-status: historical -->
> **Historical document.** File references here describe a layout that no longer exists and are
> kept as written. Do not update them to match the current tree; see
> `agents/bonsai/evidence/doc-ref-provenance.json` for when each cited file was removed.

# PHASE 1 — Code-level tool verdicts, `12-1pm_open`

**Status:** read-only verdict pass. No `.py`, no `shared/`, no JSON, no `reports/` and no
generated `.md` was created, edited, moved or deleted to produce this report.
`run_section.py --check` still exits 0 (see `## Verification`).

**Time basis:** UTC, taken literally. **Instrument:** NQ. **Data:** `replaydata.duckdb`,
table `bars_1min`. **Population:** 17 usable sessions of 20 candidates; 2026-07-31 / 08-05 /
08-11 are overnight-rollover days with no intraday session — **excluded, never "missing"**
(`docs/PHASE0_LOCAL_TOOL_AUDIT.md:7`).

**Baseline:** `docs/PHASE0_LOCAL_TOOL_AUDIT.md` (statuses, CLI, artifacts, duplication map,
BOX contribution). Nothing in that file is re-derived here; it is cited.

**Two facts that shape every verdict below:**
1. **All 3 tools are LIVE and reachable** from `run_section.py` STAGES — the sharpest
   difference from 10-11am (3 of 9 reachable) and 11-12am (6 of 9). No orphans, no scratch,
   no `.retired/` directory, **nothing to retire**.
2. **`--help` is BANNED in this section.** Neither stage tool has `argparse`; both hand-roll
   `sys.argv` parsing, so `--help` is consumed as a date and triggers a full rescan. Harmless
   (byte-identical rebuild, `PHASE0_LOCAL_TOOL_AUDIT.md:30`) but not admissible as a CLI.

**How this was produced.** Three workers deep-read one body each; the supervisor re-read every
cited `file:line` against the source before merge, and re-ran the acceptance commands quoted in
`## Verification`. Evidence file per tool: `verdicts/<tool-slug>.md` under
`.opencode/team/runs/20261110-1651-phase1-12-1pm-verdicts/`.

---

## 1. Verdict taxonomy (fixed — exactly one per tool)

- **KEEP** — production-ready; only wiring/docs missing. Nothing to fix in the code.
- **MODERNISE** — right tool, stale internals (hardcoded dates/sections, module-level execution,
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

> **Consequence in this section: no tool qualifies as KEEP.** All three carry at least one FAIL on
> the gated set — the entrypoint included, because its two stages are not parameterised and its
> `--check` cannot fail on a stale artifact. The honest ceiling here is MODERNISE / ABSORB, never
> "it's fine, just document it".

---

## 3. Scorecard — 3 tools × 9 criteria

Evidence for every cell is in `§4` (and in the per-tool evidence files).

| # | Tool | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | `event_1200_events/run_events.py` | PASS | FAIL | PASS | FAIL | PASS | PASS | PASS | FAIL | FAIL | **MODERNISE** |
| V2 | `event_1200_major_moves/run_major_moves.py` | PASS | FAIL | PASS | FAIL | PASS | PASS | PASS | FAIL | FAIL | **ABSORB** |
| V3 | `run_section.py` | PASS | FAIL | PASS | PASS | PASS | NA | PASS | FAIL | FAIL | **MODERNISE** |

Census: **MODERNISE 2 · ABSORB 1 · REPLACE 0 · LIFT 0 · RETIRE 0 · KEEP 0 · BLOCK 0.**

**Why the census is so flat.** 10-11am needed REPLACE/LIFT/RETIRE/BLOCK because it carried nine
tools, two of them morally dead. Here the population is already shared, the engines are already
shared (`shared/returns.py`, `shared/smc_events.py`), and every tool is wired. What is left is one
uniform debt — **R2 + R4 + R8**, present in all three — which is section plumbing, not three
separate diagnosis. The absence of RETIRE is a finding: this section has **no orphan and no
scratch**, so `.retired/` must not be created (Phase 0 decision 3, upheld here).

---

## 4. Verdicts

### V1. `event_1200_events/run_events.py`

**Verdict: MODERNISE** — the right tool on the right engines (already a `shared/returns.py`
consumer), with stale internals: clocks hardcoded at module level, no argparse, no aggregate
insufficient-data state, no population provenance. Nothing here is superseded; fix in place.

| R | Result | Evidence |
|---|---|---|
| R1 | PASS | `:345` `ds = args or usable_sessions(con, "bars_1min")[0]`; `:45` imports from `shared.population`. The sweep body `:96-100` binds the date as a parameter — no date literal. Caveat: the provenance dict is discarded by `[0]`, so `:367` prints **17/17**, never 17/20 with the 3 exclusions visible. |
| R2 | FAIL | Clocks are module constants `:62-66` (`SCAN_LO/HI 710/790`, `OPEN 720/750`, `MID 720/780`, `CLOSE 765/790`, `DIR 735/765`) read straight out of the body at `:100`, `:122`, `:171`, `:267-268`. Only `window` is a parameter (`:114`, `:158`, `:250`). |
| R3 | PASS | Every printed proportion is n/d: `:391` `{v}/{len(ops)}`, `:423-424` `{len(reached)}/{len(revs)}`, `:531-533`, `:543-544`, `:563`, `:573`, `:597`, `:614`, `:659`. Caveat: the medians at `:429-431`, `:467`, `:566` print no `n=`. |
| R4 | FAIL | Hand-rolled argv `:337` `args = [a for a in sys.argv[1:] if not a.startswith("--")]` — no argparse (`--help` swallowed). `main()` `:336` and the guard `:692-693` are present; import is inert. |
| R5 | PASS | `:684-685` writes `reports/event_1200_events.json` (`:59` + `:684`), documented at `:5`; `run_section.py:42` names that exact file as a stage output. |
| R6 | PASS | Registered `run_section.py:38-42` as stage `events`. Caveat: `run_section.py:87-93` only rewrites `sys.argv` when `--date` is given, so the documented `run_section.py --only events` (`run_section.py:20`) leaks the token `events` into `:337` and measures a fake session (V3 owns the fix). |
| R7 | PASS | Markdown is regenerated wholesale (`:679`), JSON re-derived from `cache` (`:681-685`); no hand-edited input. Caveat: historical prose is baked into the source and re-emitted — `:440-441` (`12:41–12:59`, `12:04–12:20`), `:443` (`0/17`), `:448-449` (`6/17 → 9/17`, `10.5 to 7 bars`) — so it can never track a data change. |
| R8 | FAIL | Per-session states are honest (`COVERAGE` `:124/:173/:270`, `NO_LEGS` `:128/:188`, rendered `_no structure_`/`_no data_` at `:401/:479/:506/:551`), but the **aggregate** has no such state: with `have == []` the header still prints `Coverage 0/17` (`:367`), every rate renders `0/0`, §6 fabricates a `0%` median via `if rows else 0` (`:658-659`), and `main` returns 0 (`:689`). Sessions below the silent floor `len(cache[d]) >= 60` (`:348`) vanish with no row and no reason. |
| R9 | FAIL | `:22-26` states the four windows and `:29-31/:73-75` the ruling, but the population is a bare aside at `:32` ("n=17 and every day is a NAMED day") — no `shared/population.py`, no 20-candidate denominator, no named rollover exclusions. `:20` also points at "section 4" for the close, which is report section 3. |

**KEEP gate: not eligible** — FAIL on R2, R4, R8 (all gated).

**To ship (ordered)**
1. `:336-348` — replace the argv filter `:337` with argparse (`--date`, `--window`, `--db`, `--out`);
   today `--only events` silently measures a session called "events". (M)
2. `:62-66` + `:93-100`, `:122`, `:171`, `:267-268` — thread all clocks in as one `Windows`
   structure with today's values as defaults. (M)
3. `:345`, `:367`, `:681-685` — keep the provenance dict instead of `[0]`, stamp it with
   `shared.population.stamp_population`, print `17/20 (3 rollover days excluded)`. The JSON has no
   `population` key today (verified: 17 date keys, no `population`). (S)
4. `:348` — the unstated `>= 60` bar floor is a silent population cut: emit excluded dates with a
   reason and a `PARTIAL` status instead of dropping the row. (S)
5. `:658-659` + `:367-370` — `n/a` for an empty median plus one aggregate status block
   (`INSUFFICIENT_DATA` when `len(have)==0`); `docs/RESULT_CONTRACT.md:62-68` already defines
   `MISSING`/`PARTIAL`. (S)
6. `:426-431`, `:564-566` — `statistics.median(bt)` / `max(sw)` run on lists that can be empty
   (`bt` empty when every `bars_to_reach` is None; `sw` empty on a total-COVERAGE day) →
   `StatisticsError`/`ValueError` instead of a report. Guard with `if bt:` / `if sw:`. (S)
7. `:592-598` — the box axis is **inert**: `box_pct` is never passed into `reversal(...)` at `:596`,
   so all four rows are identical by construction (the report admits it at `:600-603`). Either
   sweep `opening(box_pct=bp)` or delete the axis. (S)
8. `:596`, `:612` — `reversal(...)["held"]` raises `KeyError` on a `COVERAGE`/`NO_LEGS` record
   (those returns carry no `held` key, `:124/:128/:173/:188`); use `.get("held", False)`. (S)
9. `:84-85`, `:90`, `:332-333` — delete dead code: `TURN_REPORT_MIN`/`TURN_REPORT_MAX` and
   `RESIST_LEAD` are never read; `_ladder()` is never called. (S)
10. `:440-449` — delete or regenerate the baked historical claims; fix `:20` "section 4" → 3. (S)
11. `:134-149` vs `:309-325` — the biggest-bar range/share pair is computed twice under two names;
    one helper. (S)

**Effort / risk:** M · **no published number should move** — every `window=` default stays 2,
`HOLD_MIN` stays 15, all four clocks keep today's values as defaults. **Parity gate:** snapshot
`reports/event_1200_events.json`, re-run the `events` stage, diff the 17 date records field-by-field
(`status`, `held`, `turn_minute`, `bars_to_reach`, `side_hold_minutes`); the only permitted diffs are
added keys (`population`, aggregate status) and the `n/a` substitutions from item 5.
`run_section.py --check` must stay `[check] OK`.

**Do not touch:** `HOLD_MIN = 15` (`:73-75`, user decision) · the dropped 12:30 ±5min gate and its
rationale (`:76-83`, `:435-445`, guarded by `tests/test_events.py:79-90`) · direction-as-output
(`:28-31`, `:519-522`, `tests/test_events.py:178-187`). Evidence: `verdicts/event_1200_events-run_events.md`.

### V2. `event_1200_major_moves/run_major_moves.py`

**Verdict: ABSORB** — the right tool with the right population and the right day-relative
denominator, but `_conclude`'s adverse anchor re-implements `shared/smc_events.retrace()` and `:182`
computes a second, divergent section span that shadows `pct_of_window_range`. Adopt those primitives;
keep its own SIZE / MINUTES / WINDOWS / CONSUMED ladders and its own 12:00–13:00 clock.

| R | Result | Evidence |
|---|---|---|
| R1 | PASS | `:43` imports `usable_sessions`; `:231` calls it with `"bars_1min"`. `:226-227` is comment prose — no date literal drives the sweep. Caveat: `_pop_prov` is bound and discarded, so the artifact never states its population. |
| R2 | FAIL | The *fractal* window is a parameter (`:162`), but the *clock* is module constants `SCAN_LO/HI` `:59` and `MAJOR_LO/HI` `:60`, consumed in the body at `:96` (`fetch`) and `:101` (`in_major`); `main` never passes them (`:233`). |
| R3 | PASS | Every rate carries both sides: `:288` `{tot_major}/{tot_legs}`, `:319`, `:343`, `:416` with the denominator spelled out at `:418-419`, and `:448-449` prints `pts` beside `consumed_pct`. Caveat: `:182`'s denominator is all-bar while `smc_events.py:135` uses pivot-bar — two denominators for one name. |
| R4 | FAIL | No argparse. `:223` silently swallows **every** flag, so `--help` prints nothing and a stale `--all-dates` is accepted-and-ignored. `main()` `:222` and guard `:484-485` present; import inert — load-bearing, since `run_section.py:57-60` `exec_module`s this file. |
| R5 | PASS | `:56-57` declares `REPORTS`/`OUT`; `:478-479` writes `reports/event_1200_major_moves.json`; documented at `:5`. `default=str` keeps it serialisable. |
| R6 | PASS | `run_section.py:43-47` — stage `moves` maps to this file and claims both `12-1pm_moves.md` and `event_1200_major_moves.json`. |
| R7 | PASS | Regenerated from `replaydata.duckdb` on every run; nothing reads a hand-edited artifact. Caveat: `:435` hardcodes the user's "2–4 per day" expectation into emitted text. |
| R8 | FAIL | Three ways. (a) `have == []` crashes — `statistics.median([])` `:432` raises `StatisticsError`, `min([])` `:433` raises `ValueError`, both **before** the `:476` write: no artifact, no diagnosis. (b) No minimum-section-bars gate: `:172` tests emptiness only, so a 10-bar 12:00 hour yields an 8pt span and every 3pt leg scores 37% "major"; `section_bars` is reported at `:204` and never gated. (c) `:177` `span = (hi - lo) or 1.0` fabricates a 1-point denominator on a flat section. |
| R9 | FAIL | Docstring has the window (`:29-31`) and the authority (`:7-12`), but no population — the 20-candidate/17-session fact appears only as a body comment at `:225-227`. |

**KEEP gate: not eligible** — FAIL on R2, R4, R8.

**ABSORB — adopts / stays.**
- **Adopts `shared/smc_events.retrace` (`:163-191`).** `_conclude` `:126-151` reproduces it exactly:
  same start (`i1+1` = `end_idx+1`), same worst-excursion loop (`:129-132` vs `:180-183`), same
  `100*worst/leg` (`:134` vs `:184-187`), same `_hm` (`:151` vs `:189`), and `stop_idx=len(sub)-1`
  (`:199`) lands on the same `min(stop_idx, len(bars)-1)` (`:178`). Byte-identical output; ~24 lines
  are dead weight.
- **Stays local:** `CONSUMED_LADDER = (40.0, 50.0, 60.0, 67.0, 80.0)` `:84`, `CONSUMED_PCT = 60.0`
  `:86`, `SIZE_LADDER` `:64`, `MINUTES_LADDER` `:66`, `WINDOWS` `:68`, and the strict
  `concluded_by_major` anchor `:136-146` (no shared function takes "only an opposing major that
  starts after the give-back began"). `FUTURE_UPDATES.md:126` (4.7) records the 40% rule lives here
  and is **not** in `shared/consumption.py`; "promote once used twice" — one consumer today.
- **Why not REPLACE:** no shared module does the whole task. `smc_events.analyse()` `:305-378`
  returns legs + retrace + BOX/V + ladder + direction for a bar slice, but has no two-gate "major"
  classifier, no size ladder over the session's own range, and no conclusion ladder.
- **Why not LIFT:** the only genuinely local arithmetic is `concluded_by_major`, which is ~10 lines
  and has one consumer. Do not invent a module for it.

**To ship (ordered)**
1. `:430-439` — guard the empty population: if `not have`, emit header + `COVERAGE` and `return 1`
   before `median`/`min`. Today it dies with a traceback after building the whole report. (S)
2. `:171-177`, `:204` — require a minimum section-bars count and return `status="COVERAGE"` below
   it; `section_bars` is already measured and thrown away. (M — **may move `have`**)
3. `:126-151` — delete the local adverse loop; call `retrace(sub, lg, len(sub) - 1)`. Parity-safe by
   construction; keep the `:136-146` strict anchor local. (M)
4. `:179-182` — decide one denominator: adopt `lg["pct_of_window_range"]` (`:135`) or keep the
   all-bar span and document why they differ. Today the same quantity has two values in one
   process. (M — **parity gate required**)
5. `:223` — argparse (`--dates`, `--window`, `--size-pct`, `--min-minutes`). (S)
6. `:59-60` — hoist the four clock constants into a `WINDOW` mapping passed through `main` →
   `fetch`/`in_major`. (S)
7. `:177` — replace `or 1.0` with an explicit `FLAT_SECTION` coverage return. (S)
8. `:346`, `:375` — two headings both numbered `## 6.`; renumber to 6/7. (S)
9. `:282`, `:406` — headings hardcode "≥5 min" while the gate is `MIN_MINUTES` `:65`; interpolate.
   Same for `res[d]["2"]` / `w = 2` (`:237-238`). (S)
10. `:231` — pass `_pop_prov` into the JSON; state 17/20 + the 3 excluded rollover days in the
    report header and the docstring `:1-32` (closes R9). (S)
11. `:470-471` — retract "`shared/consumption.py` already answers it": `measure_wipe` grades ONE
    wide event in 10:40–12:00 and caps at 100% (`consumption.py:149-200`), while this tool grades
    every major leg in 12:00–13:00, uncapped. Different question. (S)

**Effort / risk:** M. Items 1, 3, 5–11 are byte-parity-preserving on `12-1pm_moves.md` and
`event_1200_major_moves.json`. Item 4 can move `size_pct_of_section` where pivot extremes ≠ all-bar
extremes; item 2 can shrink `have` from 17. **Parity gate:** run the stage before/after, `fp` both
JSONs, require identical for 1/3/5–11; for 2 and 4 accept a diff only if every per-session `major`
count that moves is listed and explained. Nothing calibrated is at stake — `:257-259` states no
cross-session claim. Evidence: `verdicts/event_1200_major_moves-run_major_moves.md`.

### V3. `run_section.py`

**Verdict: MODERNISE** — it is the right and only possible entrypoint, but its `--check` never
executes the staleness branch, `--date` reaches one of two stages, and `--reports-only` is a no-op
that returns green. Fix in place; do not replace, absorb or lift.

| R | Result | Evidence |
|---|---|---|
| R1 | PASS | No date literal and no sweep in the body; population is delegated to the stages (`run_events.py:345`, `run_major_moves.py:231`). `:9-10` states outright that it does not reimplement. Rollover days are excluded upstream. |
| R2 | FAIL | `--date` is routed **positionally** to `events` only (`:87-93`); `moves` is called bare (`:94-96`) although `run_major_moves.py:223-231` accepts positional dates. The runner's one session parameter is hardcoded-to-all for half the section. `:97-99` also swallows `SystemExit(0)`, so an early-exiting stage logs `[build]` success. |
| R3 | PASS | This file emits no rate; the stages' reports carry n/d (`12-1pm_events.md:8` `17/17`, `:24` `9/17`; `12-1pm_moves.md:15` `17/17`). Caveat: the JSONs hold only per-date objects, so the 17 denominator lives in stdout/Markdown, not in the machine-readable evidence. |
| R4 | PASS | `argparse` `:160-166`, `main() -> int` `:159`, guard `:193-194`; nothing executes at import except `sys.path` inserts `:34-35`. Stages load lazily in `load_stage` `:55-61`. |
| R5 | PASS | Stable JSON at documented paths: `run_events.py:59,680-685`; `run_major_moves.py:56,478`; documented in `README.md:138,158,162`. `find_output :64-73` resolves root / `reports/` / stage folder, so healthy evidence is not reported missing. |
| R6 | NA | It **is** the entrypoint — `STAGES :38-47` is this file's own map. Self-referential by definition. |
| R7 | PASS | No hand-edited report is read: evidence regenerates from DuckDB (`read_only=True`, `run_events.py:338`), stages run in-process `:82-101`, `--check` reads without rewriting. |
| R8 | FAIL | `check_consistency` is presence/shape only (`:112-130`): any parseable date-keyed dict passes, so a JSON truncated to one session, or one whose values are all `COVERAGE`, is green. No assertion that 17 sessions were measured; the `SystemExit(0)` swallow `:97-99` compounds it. Empty `{}` is caught (`:124` requires `bool(payload)`) — the only real guard. |
| R9 | FAIL | Docstring `:1-21` names the section and the dropped turn gate, but never states `12:00–13:00 UTC`, `NQ`, the population (17/20, three rollover days excluded), or the authority (`reports/*.json`). |

**KEEP gate:** blocked by R2 and R8 regardless of the rest.

**The finding that changes what "exit 0" means.** The freshness check at `:140-154` is **dead code**.
`stem = name[:-3]` is `12-1pm_events` / `12-1pm_moves`; neither is a substring nor a prefix of
`event_1200_events.json` / `event_1200_major_moves.json`, so the comprehension at `:145-146` is
always empty and `:147-148` always `continue`s. **No report is ever compared to its evidence.**
Verified by probe: both match lists are `[]`. `--check` therefore proves "files exist and parse and
each payload is date-keyed" — not "the report quotes current evidence". `SECTION_TEMPLATE.md:157-158`
requires that `--check` fail on a stale artifact *and* that the failure have been observed; today it
cannot fail, so the exit-0 in `## Verification` is real but narrower than it reads.

**To ship (ordered)**
1. `:144-150` — declare the report→evidence pair explicitly in `STAGES` and compare those; the
   stem-inference must go. (S)
2. `:87-99` — pass `session` to every stage whose `main()` reads positional dates (both do), and
   stop swallowing `SystemExit(0)` unless a completion marker was produced. **Single-day overwrite
   hazard:** both stages write to fixed root/`reports/` paths, so a naive `--date` propagation makes
   `moves` overwrite the 17-session artifact with one day. Redirect dated runs to a dated path in the
   same step. (M)
3. `:112-130` — validate schema and population, not just keys: require a `population`/session-count
   field (or `len(payload) == 17`), require each date value to be a non-empty object, fail on
   `COVERAGE`-only payloads. This is what makes `--check` mean something. (M)
4. `:178-182` — `--reports-only` prints "no rescan" and then only runs the check; it renders
   nothing, because both stage `main()`s render from a DuckDB cache (`run_major_moves.py:224-234`).
   There is no render-from-artifact path. Until there is, exit non-zero "unsupported" instead of
   green. (M)
5. `:162,166` — `--only` is a virtue, not a problem: a debugging affordance beyond the template's
   four flags that weakens none of them. It is undocumented (`:17-21`, README) and `--check` ignores
   it. Document it; decide whether `--check --only` should narrow. (S)
6. `:1-21` — docstring states window `12:00–13:00 UTC`, instrument `NQ`, population 17/20 with the
   07-31/08-05/08-11 exclusions, and the authority. (S)

**Effort / risk:** M · **no published number may move.** Fixes 1, 3, 5, 6 are check/doc only. Fix 2
changes behaviour only under `--date` — and that is the landmine above. **Parity gate:** a full
rebuild must reproduce both `.md` byte-for-byte and both `.json` `fp`-identically off the same
DuckDB snapshot; and `--check` must be **observed** failing on (a) a deleted JSON, (b) a JSON cut to
one date, (c) a `.md` made older than its JSON. Case (c) passes today and must stop passing.
Evidence: `verdicts/run_section.md`.

---

## 5. Cross-tool consistency (P3)

**5.1 One debt, three faces.** R2+R4+R8 fail in all three tools. Reading them as three separate
diagnoses would produce three half-fixes; they are one decision — *the section has no parameterised
clock and no explicit empty state*. Land V3's check first, because it is the only tool that can
prove the other two stayed parity-clean.

**5.2 The `--only` argv leak is V3's bug, not V1's.** `run_section.py:79-93` rewrites `sys.argv`
only when a session is given, so `--only events` reaches `run_events.py:337` as the literal token
`events`. The worker reading V1 alone reported it as a V1 caveat; the supervisor assigns it to V3
step 1/2. Nobody may "fix" it inside `run_events.py` by blacklisting stage names — that is the
symptom.

**5.3 `--check` exit 0 is not staleness evidence (V3 finding 1).** Every parity gate in §6d therefore
compares **fingerprints**, not exit codes. This is the one place where this section's process is
weaker than 10-11am's, and it must be fixed before the first migration commit, not after.

**5.4 No tool changes a published number.** V1's fixes are additive (`population`, aggregate status,
`n/a`); V3's are check/doc; V2 items 2 and 4 are the only parity-gated ones. The section may publish
its current numbers today, with the caveats in §4 V2 and §7.

**5.5 No LIFT and no REPLACE — and why that is not laziness.** The template's LIFT test is "no shared
equivalent exists". Here the clock-free arithmetic is already shared: `shared/returns.py`
(`return_to_origin`, `containment`, `minute_census` at `:42/:154/:207`), `shared/smc_events.py`
(`build_legs` `:102`, `retrace` `:163`, `analyse`), and population. The single genuine duplication
is V2's retrace copy — and the right destination is the **existing** function, which is ABSORB's
definition, not LIFT's.

**5.6 Correction to this phase's brief — Event 7 is NOT wired in this section.**
`grep -rn "consumption\|event7" --include=*.py 12-1pm_open` returns prose only
(`run_events.py:672`, `run_major_moves.py:25,470`); `docs/EVENT_INVENTORY.md:197` says
"shared/consumption.py … not yet wired". The brief's premise for BLOCK 6 ("this section already has
Event 7 via `shared/consumption.detect_event7`") is false against the code. §8 is written to the code,
and the discrepancy is recorded there for the human.

**5.7 Publication ordering.** Nothing here is BLOCK, so no ordering constraint is imposed by a data
gate. The only ordering constraint is mechanical: **V3 step 1 must precede every other migration
step**, otherwise "parity gate passed" rests on an exit code that cannot fail.

---

## 6. Target file structure (P3)

### a) KEEP list — the tools that survive

1. `run_section.py` — **MODERNISE** → stays at `run_section.py` (the only entrypoint)
2. `event_1200_events/run_events.py` — **MODERNISE** → `pipelines/run_events.py` (+ renderer split)
3. `event_1200_major_moves/run_major_moves.py` — **ABSORB** → `pipelines/run_major_moves.py`
   (+ renderer split)

Surviving docs, all **KEEP**: `README.md`, `FUTURE_UPDATES.md`, `Events_i_see.md`,
`docs/EVENT_INVENTORY.md`, `docs/FEATURE_MATRIX.md`, `KNOWN_ISSUES.md` (moves to `docs/` in step 6),
`docs/PHASE0_LOCAL_TOOL_AUDIT.md`, `docs/PHASE1_TOOL_VERDICTS.md`, `docs/SECTION_HANDOFF.md` (new).

**Nothing retires.** No `.retired/` directory is created (Phase 0 decision 3, upheld).

### b) Target tree

```text
12-1pm_open/
├── run_section.py                 # THE only entrypoint.
│                                  # STAGES: events | moves (+ spike_measurements only if D1 opens)
│                                  # flags: (none) | --date | --reports-only | --check | --only
├── README.md                      # required doc #3 — needs the verbatim storage-contract sentence
├── Events_i_see.md                # AUTHORITATIVE user observations — stays at root, always
├── FUTURE_UPDATES.md              # open-items register (root; template has no rule for it)
├── 12-1pm_events.md               # GENERATED — never hand-edited
├── 12-1pm_moves.md                # GENERATED — never hand-edited
├── docs/
│   ├── EVENT_INVENTORY.md         # required doc #1 (pointer fixes this phase)
│   ├── FEATURE_MATRIX.md          # required doc #2 (pointer fixes this phase)
│   ├── SECTION_HANDOFF.md         # NEW — created this phase
│   ├── KNOWN_ISSUES.md            # moved from root in step 6 (sibling parity)
│   ├── PHASE0_LOCAL_TOOL_AUDIT.md
│   └── PHASE1_TOOL_VERDICTS.md    # this file
├── pipelines/
│   ├── run_events.py              # stage `events` — measurement + artifact
│   └── run_major_moves.py         # stage `moves`  — measurement + artifact
├── renderers/
│   ├── render_events.py           # NEW — the Markdown half split out of run_events
│   └── render_major_moves.py      # NEW — the Markdown half split out of run_major_moves
├── tests/
│   └── test_events.py             # moved from event_1200_events/tests/
├── reports/                       # AUTHORITY: event_1200_events.json, event_1200_major_moves.json
└── findings/                      # NEW, only if D1 (spike) is approved — spike_measurements_1201.json
```

**Deliberately absent:** `chart/` (no chart), `.retired/` (nothing to retire),
`event_data/normalized/` (only 09-10am earns that layout), and any second runner.

### c) Mapping table — every file

| current path | target path | action |
|---|---|---|
| `run_section.py` | `run_section.py` | **KEEP** + MODERNISE (check pairs, date routing, schema gate, docstring) |
| `event_1200_events/run_events.py` | `pipelines/run_events.py` | **MOVE** + MODERNISE; markdown half → `renderers/render_events.py` |
| `event_1200_major_moves/run_major_moves.py` | `pipelines/run_major_moves.py` | **MOVE** + ABSORB; markdown half → `renderers/render_major_moves.py` |
| `event_1200_events/tests/test_events.py` | `tests/test_events.py` | **MOVE** (import path follows the module) |
| `README.md` | `README.md` | **KEEP** + pointer fixes (done this phase) + storage-contract sentence + `--only` |
| `FUTURE_UPDATES.md` | `FUTURE_UPDATES.md` | **KEEP** (root); fix stale 4.2/4.3 claims in a later docs pass |
| `Events_i_see.md` | `Events_i_see.md` | **KEEP** — authoritative, never moved into `docs/` |
| `docs/EVENT_INVENTORY.md` | `docs/EVENT_INVENTORY.md` | **KEEP** + pointer fixes (done this phase) |
| `docs/FEATURE_MATRIX.md` | `docs/FEATURE_MATRIX.md` | **KEEP** + pointer fixes (done this phase). One flagged nit, left alone under "pointer repairs only": capability #1 reads `❌ REMOVED` for a capability that exists and is used — recommend `✅ BUILT (single implementation)` in step 6 |
| `KNOWN_ISSUES.md` | `docs/KNOWN_ISSUES.md` | **MOVE in step 6** (decision in §9.4) + rewrite the 11-12am archive path |
| `docs/PHASE0_LOCAL_TOOL_AUDIT.md` | `docs/PHASE0_LOCAL_TOOL_AUDIT.md` | **KEEP** (restored to HEAD this phase — see Verification) |
| `docs/PHASE1_TOOL_VERDICTS.md` | `docs/PHASE1_TOOL_VERDICTS.md` | **NEW** (this file) |
| `docs/SECTION_HANDOFF.md` | `docs/SECTION_HANDOFF.md` | **NEW** (created this phase) |
| `reports/event_1200_events.json` | `reports/event_1200_events.json` | **KEEP** — authority, path must not move |
| `reports/event_1200_major_moves.json` | `reports/event_1200_major_moves.json` | **KEEP** — authority, path must not move |
| `12-1pm_events.md` | `12-1pm_events.md` | **KEEP** — generated output, never hand-edited |
| `12-1pm_moves.md` | `12-1pm_moves.md` | **KEEP** — generated output, never hand-edited |
| `reports/archive/event_1100_consumption_PRE_ANCHOR_FIX.md` | — | **NOT PRESENT, do not create.** That archive belongs to `11-12am_open/reports/archive/`; `KNOWN_ISSUES.md:312` cites it without the `../11-12am_open/` prefix |

**Left alone, flagged only:** `event_1200_events/__pycache__/`, `event_1200_major_moves/__pycache__/`,
`event_1200_events/tests/__pycache__/` — build artifacts, not tools.

### d) Ordered migration steps, each with its parity gate

> **Parity fingerprint (step 0 defines it).** `generated_utc`/`database` differ on every run, so a
> raw `sha256` is useless as a gate. Use a body hash that strips them:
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

**Step 0 — baseline.** Record `git rev-parse HEAD`; `fp` for `reports/event_1200_events.json` and
`reports/event_1200_major_moves.json`; `sha256sum` of `12-1pm_events.md` / `12-1pm_moves.md`;
`run_section.py --check` exit; `pytest event_1200_events/tests -q` summary.
*Gate:* the six values are written down. No edit.

**Step 1 — make `--check` real (V3 items 1+3).** Explicit report→evidence pairs in `STAGES`;
schema/population assertion. **Must land first** (§5.3).
*Gate:* exit 0 on a clean tree **and observed** exit 2 for (a) a deleted JSON (restored from git),
(b) a JSON cut to one date, (c) a `.md` whose mtime is older than its JSON. Template §5.6 requires
the failure to have been seen.

**Step 2 — CLI + date routing (V1 item 1, V2 item 5, V3 item 2).** argparse on both stages; `--date`
propagation **with** dated output paths so a single-day run cannot overwrite the 17-session artifact.
*Gate:* `fp` of both JSONs and `sha256` of both `.md` identical to step 0 on a full rebuild;
`--date 2026-08-18` writes only to the dated path and leaves the section artifacts `fp`-identical.

**Step 3 — V2 ABSORB.** `retrace` swap (item 3), one denominator (item 4), coverage gates (items
1, 2, 7), arrow fixes (items 8–11).
*Gate:* `fp` identical for items 1/3/5–11. Items 2 and 4 may move; if either does, every per-session
`major` count that shifts is listed in the commit message. `--check` exit 0.

**Step 4 — V1 MODERNISE.** `Windows` threading (item 2), provenance stamp (3), aggregate
`INSUFFICIENT_DATA` (5), empty-list guards (6), inert box axis (7), `.get("held")` (8), dead code
(9), baked prose (10), duplicated helper (11).
*Gate:* all 17 `reports/event_1200_events.json` records `fp`-identical apart from added keys
(`population`, aggregate status) and the `n/a` substitutions; `--check` exit 0.

**Step 5 — move into `pipelines/` + `tests/`, split renderers.** `git mv` ×3; update `STAGES` paths
and `EVIDENCE`/`REPORTS` derivation **in the same commit** (they are section-root-relative, so a move
without the edit is an instant `--check` failure); extract the Markdown halves.
*Gate:* `--check` exit 0; `--only events` and `--only moves` each reproduce the step-0 `fp`; the split
renderer writes a byte-identical `.md`.

**Step 6 — docs pass.** Write the README storage-contract sentence, `git mv KNOWN_ISSUES.md
docs/KNOWN_ISSUES.md` + relink `docs/FEATURE_MATRIX.md:131`, fix `KNOWN_ISSUES.md:312`'s archive path
to `../11-12am_open/reports/archive/…`, update `FUTURE_UPDATES.md` 4.2/4.3 (both stale), and add
`docs/KNOWN_ISSUES.md` as a sibling-parity move.
*Gate:* `--check` exit 0; every `docs/*.md` link in README/EVENT_INVENTORY/FEATURE_MATRIX resolves to
an existing file (`grep -o '`[^`]*\.md`'` walk); every moved `.md` still exists (nothing deleted).

**Step 7 — spike report, only if D1 opens.** See §8. Not part of this phase.

**Why this order, in one line each:** the check must be able to fail before any gate that relies on
it (§5.3); the CLI must be honest before a date can be propagated (§4 V3 item 2 hazard); the two
stage verdicts are independent and can land in either order once the check is real; the move must
ride with the `STAGES` edit because those paths are section-root-relative; and the docs last, so the
handoff describes the tree that actually exists.

---

## 7. Spike report decision (P4 / Phase 0 D1)

**Decision: NOT APPROVED for this phase.** The brief's scope is explicit — the spike pipeline,
renderer, report and test may only be created if D1 is approved, and it is not. Nothing under
`pipelines/`, `renderers/`, `tests/` or `findings/` was created; no spike report exists.

**The gap is real and confirmed.** `ls reports/ | grep -i spike` → no match; `reports/` holds only
the two event JSONs. No tool in this section measures volume as a gate: `run_events.py:97` selects
`volume` and `:624-640` prints it in the census, but nothing reads it as a condition.
`run_major_moves.py:93` does not select it at all, and says so at `:472` ("Pure price geometry").

**What already exists, so the build is a copy, not a design:**
`shared/spike_builder.build_spike_events(sessions, *, lo, hi, pre_roll, section_range=None)`
(`spike_builder.py:378`) with **required** keyword windows and no defaults, and it already returns
`events/totals/clusters/consumption/length` (`:394`); `shared/spike_recurrence.SpikeConfig` +
`episodes(..., contiguous=True)` for the trailing live view; `shared/population.usable_sessions`.
The sibling pair to copy is `10-11am_open/pipelines/spike_measurements.py` (306 lines) +
`10-11am_open/renderers/render_spike_measurements.py` (478 lines).

**If not approved: `KNOWN_ISSUES` entry KI-7.** Suggested text, to be added in a later docs pass (not
this one — `KNOWN_ISSUES.md` is edited here for pointer repair only):

> **KI-7 — 12:00 volume/spike event never implemented (open, by decision).**
> The legacy 11-12am T4 volume event was never carried into `12-1pm_open`. `EVENT_INVENTORY.md:138`
> states it under NOT TRACKED. No spike report exists for this section (unlike 07-09, 09-10, 10-11).
> **Settle it by:** human approval of D1 (§8), then a copy-and-reparameterise of the 10-11am pair.

**Why the decision is the human's and not the code's.** The build is ~800 copied lines with five
clock constants, but block 6 forces a semantic choice the code cannot make: whether this section's
consumption number is the siblings' (spike-leg origin) or its own move study's (40% ladder). §8
states both, and the recommendation.

---

## 8. Spike report recipe — if D1 is ever approved

### 8.1 What is copied

| piece | source | responsibility |
|---|---|---|
| pipeline | `10-11am_open/pipelines/spike_measurements.py` (306 lines) | load population → `build_spike_events` → trailing live view → one JSON snapshot, overwritten each run, **no drift diff** (`:1-7`) |
| renderer | `10-11am_open/renderers/render_spike_measurements.py` (478 lines) | JSON → Markdown; 8 blocks (tables at `:162,:179,:196,:207,:245,:261,:277,:309`); chronological ordering (`:8`, `:67-69`) |
| artifact | `findings/spike_measurements_1201.json` | the authority; carries its own `window` block, `population`, `rules` |
| report | `reports/12-1pm_spike_measurements.md` | generated; never hand-edited |

**Standalone, not a STAGES entry.** In 10-11am the spike pair is outside `run_section.py` STAGES
(`10-11am_open/run_section.py:58-93` = length/phase/shapes/late_hour/start_of_hour). Keep that: it is
a cross-day study that overwrites its own snapshot with no drift diff, so it must **not** enter the
section's `--check` freshness contract — a stale-snapshot failure would be a false alarm about a tool
that is explicitly overwrite-only.

### 8.2 Clock deltas — the full table

| constant | 10-11am | 12-1pm | source line |
|---|---|---|---|
| `LO` | `dtime(10,0)` | `dtime(12,0)` | pipeline `:89` |
| `HI` | `dtime(11,0)` | `dtime(13,0)` | pipeline `:90` |
| `PRE_ROLL` | `dtime(9,0)` | `dtime(11,0)` | pipeline `:93` |
| `SECTION_RANGE` | `(10:00, 11:00)` | `(12:00, 13:00)` | pipeline `:94` |
| `OUT` | `findings/spike_measurements_1011.json` | `findings/spike_measurements_1201.json` | pipeline `:86` |
| `SNAP` | `…_1011.json` | `…_1201.json` | renderer `:21` |
| `OUT_MD` | `reports/10-11am_spike_measurements.md` | `reports/12-1pm_spike_measurements.md` | renderer `:22` |
| H1 title | `10-11am` | `12-1pm` | renderer `:140` |
| source footer | `10-11am` | `12-1pm` | renderer `:462` |

**`PRE_ROLL = 11:00` is not a mistake and not an overlap:** it is the hour immediately before the
section, which is also `11-12am`'s measured window. It supplies structure-break context and warms the
trailing baseline so the 12:00 bars are not starved (`pipeline :91-93`, `:145-160`). Say so in the
docstring, or a reader will call it a section collision.

**Every prose/help clock must change too, or the help string lies.** Verified by grep, not guessed —
pipeline: `:1, :4, :11, :13, :29, :34, :35, :69(path comment — unchanged), :74, :86, :92, :147,
:151-154, :204-205, :219`; renderer: `:1, :16(path comment — unchanged), :21, :22, :99 (the 10:59
edge example), :140, :462`.

### 8.3 Block 6 (consumption) — the decision that must be made first

**Code truth, verified (and it corrects this phase's brief).** The sibling spike reports do **not**
call `shared/consumption.detect_event7`. Their block 6 comes from
`build_spike_events(...)["consumption"]` (`spike_builder.py:409` → `_consumption_stats` `:266`),
which uses `consumption.measure_wipe` anchored on **each spike leg's own origin**
(`spike_builder.py:85-89`, `:114-157`). `detect_event7` (`consumption.py:375`, defaults
`630/780/640/720/630/660/720/765` = 11-12am's clock) is Event 7 proper — used by
`11-12am_open/event_1100_consumption/run_consumption.py:93,327,349,382,412` and by 09-10am's
outcome/consumption tools — and by **no** spike report.

- **Option A — sibling parity (recommended).** Copy the pipeline as-is: block 6 =
  `build_spike_events`' built-in consumption, spike-leg origin. Zero new code, zero new parameters,
  identical semantics to 07-09/09-10/10-11. It will **not** agree with this section's
  `12-1pm_moves.md` 40% ladder, so the report must carry the disclaimer in 8.4.
- **Option B — self-consistent.** Quote `event_1200_major_moves`' `concluded` /
  `concluded_by_major` / `still_being_given_back` fields (ladder `run_major_moves.py:84`,
  `:213-217`). Internally consistent with `12-1pm_moves.md`, but block 6 stops being the same
  measurement as every other section's block 6 — a cross-section report would be comparing two
  different questions.
- **If the human wants Event 7 proper here,** that is a *separate tool* (as 11-12am has), not block
  6. It must re-parameterise `detect_event7`'s eight windows for 12:00–13:00
  (`scan_lo=720, scan_hi=790, search_lo=720, search_hi=780, pre_lo=660, pre_hi=720, res_lo=780,
  res_hi=790` as a starting proposal, each to be justified against the section).

### 8.4 The disclaimer that ships with Option A

> Block 6 measures consumption of each **spike leg's own excursion**, anchored on that leg's origin —
> the same rule as every other section's spike report. It is **not** the 40% conclusion ladder in
> `12-1pm_moves.md`, which grades major legs against the session's own 12–13:00 range. The two will
> not agree, and neither is wrong.

### 8.5 Files that would be created

`10-11am_open` has `pipelines/`, `renderers/`, `tests/`, `findings/`; **`12-1pm_open` has none of the
four** (verified: `ls -d` → all "No such file or directory"; `reports/` exists with the two JSONs).
Creating them is part of the approved work, never this phase.

- `pipelines/spike_measurements.py`
- `renderers/render_spike_measurements.py`
- `findings/spike_measurements_1201.json` (generated artifact)
- `reports/12-1pm_spike_measurements.md` (generated report)
- `tests/test_spike_measurements.py`

### 8.6 Acceptance tests the new test file must carry

1. The artifact's `window` block records `lo=12:00, hi=13:00, pre_roll=11:00, section_range=[12:00,13:00]` **verbatim** — a report may never quote a window other than the one measured.
2. `population.n_sessions == 17` and `excluded_rollover` contains exactly `2026-07-31`, `2026-08-05`, `2026-08-11`.
3. A cluster with `n_days < 2` is dropped (`MIN_DAYS`), so the report never presents a unique event as a pattern.
4. An empty population raises or emits an explicit `INSUFFICIENT_DATA` — never an empty report with exit 0.
5. The renderer's output contains the measured window string and the block-6 disclaimer (8.4), so a stale copy of the text cannot silently contradict the artifact.
6. Only episodes whose peak minute ∈ `[12:00, 13:00)` are kept in the trailing live view (`pipeline :182-185`).
7. The artifact declares which block-6 option was used, as a machine-readable field — the ambiguity in 8.3 must not live only in prose.

### 8.7 Effort / risk

**M** — ~800 lines copied plus 5 clock constants, 1 renderer title/footer, and the block-6 choice.
**Risk: none to existing numbers** (a new artifact writes to `findings/`, not `reports/*.json`). The
only risk is semantic: a block 6 that disagrees with the section's own move study, which is why 8.4
is mandatory and 8.3 must be decided by the human, not by the implementer.

---

## 9. Decisions needed by the human

1. **Land V3's `--check` fix before any migration step.** *Recommendation:* yes — the freshness branch
   is dead code (`run_section.py:144-150`), so today's exit 0 cannot distinguish current from stale
   evidence. *Cost of being wrong:* every "parity gate passed" in §6d rests on a check that cannot
   fail, and the first real drift is discovered by a reader, not by CI.
2. **Accept that `--reports-only` currently renders nothing.** *Recommendation:* either make it exit
   non-zero as unsupported, or build the render-from-artifact path (V3 item 4). *Cost of being wrong:*
   a live user trusts a flag that silently does half its job during the session it was written for.
3. **Approve the V2 ABSORB `retrace` swap but hold item 4 (one denominator) behind a diff.** The two
   denominators (`:182` all-bar vs `smc_events.py:135` pivot-bar) cannot be reconciled by reading —
   the before/after artifact diff decides which one moves published `size_pct_of_section` values.
4. **`KNOWN_ISSUES.md`: keep at section root this phase, move to `docs/` in step 6 — do not duplicate.**
   *Rationale:* the file is the **generic miniend log** (491 lines, issues 1–18 spanning 09-10am and
   11-12am), not a 12-1pm-specific defect list. Sibling parity (`11-12am_open/docs/KNOWN_ISSUES.md`,
   `10-11am_open/docs/KNOWN_ISSUES.md`) argues for `docs/`; duplicating it would create exactly the
   drift the template forbids ("A section with several subfolder runners… does not ask a live user to
   know which subfolder owns which question"). Moving it now, in a phase that may only repair
   pointers, would also drag `FEATURE_MATRIX.md:131` and `README.md`'s layout block with it.
   *Cost of being wrong:* two issue logs diverge and the next maintainer quotes the wrong one.
5. **Decide D1 (spike report) explicitly, as a numbered yes/no.** *Recommendation:* **no, not now** —
   the section is still in the live-testing phase (`FUTURE_UPDATES.md §1`), and the build's only
   blocking question is 8.3, which is a semantics call. *Cost of being wrong either way:* build it and
   you own a block 6 that disagrees with your own move study; skip it and `EVENT_INVENTORY` keeps
   stating "12:00 volume event — not tracked" for another quarter.
6. **Accept that this section publishes no "KEEP".** *Recommendation:* yes — R2/R4/R8 fail across all
   three tools, and two of the three FAILs are one decision (parameterise the clock, state the empty
   case). *Cost of being wrong:* calling it done now means the next section copies hand-rolled argv
   and gets the same `--help` trap.

---

## Verification

Acceptance run 2026-11-10, from `TradingTools/miniend/scripts/12-1pm_open/` unless noted.

```text
$ wc -l docs/PHASE1_TOOL_VERDICTS.md
684                                                                        PASS  (expect >=200)

$ grep -c '^### V' docs/PHASE1_TOOL_VERDICTS.md
3                                                                          PASS  (expect >=3)

$ grep -cE '\b(PASS|FAIL|NA)\b' docs/PHASE1_TOOL_VERDICTS.md
43                                                                         PASS  (expect >=20)

$ "E:/1TradingApp/.venv/Scripts/python.exe" run_section.py --check
[check] OK at 2026-11-10T17:05:14.724410+00:00
exit=0                                                                     PASS  (expect exit=0)

$ git status --porcelain -- 'TradingTools/miniend/scripts/12-1pm_open/*.py' | wc -l
0                                                                          PASS  (expect 0)

$ git status --porcelain -- TradingTools/miniend/scripts/12-1pm_open/
 M  KNOWN_ISSUES.md            (pointer repairs only)
 M  README.md                  (pointer repairs only)
 M  docs/EVENT_INVENTORY.md    (pointer repairs only)
 M  docs/FEATURE_MATRIX.md     (pointer repairs only)
??  docs/PHASE1_TOOL_VERDICTS.md   (new — this file)
??  docs/SECTION_HANDOFF.md        (new)
                                                                           PASS  (no JSON, no report,
                                                                                  no pipeline touched)

$ ls .opencode/team/runs/20261110-1651-phase1-12-1pm-verdicts/
plan.md  progress.md  review.md  spec.md  verdicts                           PASS

$ ls .opencode/team/runs/20261110-1651-phase1-12-1pm-verdicts/verdicts | wc -l
3                                                                          PASS  (one per tool)
```

**Scope incident, recorded and repaired.** During this phase a worker overwrote the tracked
`docs/PHASE0_LOCAL_TOOL_AUDIT.md` (164 → 447 lines, an unrequested rewrite claiming to supersede the
committed audit). It was restored to HEAD with `git checkout --` and re-verified at 164 lines before
this report cited it. `README.md` was also edited by a worker; its diff was read line-by-line and is
**kept** because every hunk is a pointer repair (`11-12am_open/PLAN.md` and
`11-12am_open/KNOWN_ISSUES.md` were both dangling, and the layout block gained
`run_section.py` / `docs/FEATURE_MATRIX.md` / `docs/SECTION_HANDOFF.md` / `KNOWN_ISSUES.md` entries).
No `.py`, no JSON, no `reports/` file and no generated `.md` was modified.

**`--check` caveat.** The exit 0 above is real but narrow: V3's freshness comparison is dead code
(§4 V3), so it proves the artifacts exist, parse and are date-keyed — not that the reports are
current. That is the first fix in §6d step 1.

**NEXT:** step 1 of §6d (make `--check` able to fail, with the failure observed), then the two stage
verdicts; D1 stays closed until §9.5 is answered.
