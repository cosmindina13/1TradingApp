# PHASE 0 — Local tool audit, `11-12am_open`

**Status:** read-only evaluation. No `.py`, no JSON, no `findings/`, no `reports/`, no `shared/`
file was created, edited or moved while producing this report. Two tracked-but-deleted planning
files were retired to `.retired/` (section 5); nothing was deleted. `run_section.py --check`
still prints `[check] OK` and exits 0 (see VERIFIED block in the run dir).

**Time basis:** UTC, taken literally. **Instrument:** NQ. **Data:** `replaydata.duckdb`,
table `bars_1min`, 1-minute bars (`docs/EVENT_INVENTORY.md:226-227`).
`historicaldata.duckdb` is not used here: it holds only 2 days for hour 11
(`docs/EVENT_INVENTORY.md:232-233`).

**Population:** 20 candidate dates, 2026-07-30 … 2026-09-15, all user-named
(`docs/EVENT_INVENTORY.md:228-230`). **17 of the 20 carry an 11:00–12:00 session** —
2026-07-31 / 08-05 / 08-11 are overnight-rollover days with `NO_DATA`
(`event_1100_consumption.md:202,205,209`), and `run_structures.py:81` reads the 17-session
population from `shared/population.usable_sessions`. This is the same 17/20 split that the
shared population module publishes, reached from the section's own data.

**How to read this:** every claim carries `file:line` or a quoted command output. A number
that could not be read from an artifact is marked **UNVERIFIABLE**, not guessed. Nothing here
was recomputed by a detector run — Phase 0 writes nothing.

---

## 1. Verdict table (9 tools)

| # | Tool | Purpose (1–2 lines) | Reachable from `run_section.py` STAGES? | Status | Evidence |
|---|---|---|---|---|---|
| 1 | `event_1100_opening/measure_four_directions.py` | Splits the 11:00 event into FLOW → PRIMING → SPIKE → POST, each measured as a share of the **whole 10:40–11:27 event range** (bounded 0–100%). | **YES** — stage `opening` | **LIVE** | `run_section.py:54-57`; module docstring `:1-4`; span denominator `:95-101` |
| 2 | `event_1100_consumption/run_consumption.py` | Event 7 (locked 2026-09-28): largest ≥20-min directional run, wipe %, grade, section wipe, secondary attempts; sweeps 4/3/2 sensitivity ladders. | **YES** — stage `consumption` | **LIVE** | `run_section.py:58-61`; ladders `:47-49`; `shared/consumption.detect_event7` import `:30-33` |
| 3 | `event_1100_structures/run_structures.py` | Tool 5, the structure authority: pivot legs → BOX / V / ladder-count / direction, with the BOX and counter-leg ladders published. | **YES** — stage `structures` | **LIVE** | `run_section.py:62-65`; `WINDOWS=(2,3,5)` `:51`; `BOX_PCT=50.0` `:56`; population `:81` |
| 4 | `event_1100_smc/run_smc.py` | Standalone SMC structure-break report (BOS/CHoCH, swings) on the 10:40–12:30 window, "in frame" = 11:00–12:00. | **YES** — stage `smc` | **LIVE, but 1-session default** | `run_section.py:66-69`; default dates `run_smc.py:63` = `["2026-08-18"]`; artifact `reports/event_1100_smc.json` has the single key `2026-08-18` |
| 5 | `event_1100_ladder/run_pilot.py` | Pilot: classify one session with the atom census and print the timeline; writes the per-date census JSON. | **YES** — stage `ladder` | **LIVE, with a declared-output defect** | `run_section.py:70-73` declares output `event_1100_ladder_BASELINE.md`, but `run_pilot.py:56-58` writes only `reports/event_1100_ladder_<date>.json` and `:60-92` prints; **no script in the section writes that Markdown** |
| 6 | `event_1100_ladder/run_ab.py` | A/B: atom census vs minimum-separation pivot legs across the depth ladder 1–10; writes the comparison report + the depth ladder JSON. | **YES** — stage `ladder_ab` | **LIVE** | `run_section.py:74-77`; `OUT` `:35`; `pivot_depth_ladder.json` written `:198`; depth list `:36` |
| 7 | `event_1100_ladder/compose_report.py` | Composes the human-readable `event_1100_ladder.md` from a census JSON. | **YES** — via `COMPOSED`, not a STAGE | **LIVE** (composer) | `run_section.py:88-90`; `OUT` `:18`; runs through `run_composers()` `run_section.py:165-183,284` |
| 8 | `event_1100_ladder/detect_atoms.py` | Atom census: every bar → one of `LEG_UP/LEG_DOWN/CONFLICT/FLAT` from two axes (conviction, travel), then segment/pattern composition. | **NO** — library | **LIVE LIBRARY**; its `ATOM_STRUCTURE` naming is **SUPERSEDED** | imported by `run_pilot.py:21` and `run_ab.py:27`; no `main()`/`__main__` (grep); `docs/EVENT_INVENTORY.md:141` marks `ATOM_STRUCTURE` superseded |
| 9 | `event_1100_ladder/pivot_separation.py` | Pivot detection by **minimum bar-index separation** (numpy reimplementation of `find_peaks(distance=depth)`); no wick gate. | **NO** — library | **LIVE LIBRARY, uncalibrated, promotion candidate** | imported by `run_ab.py:28` and the tests; `docs/11-12AM_FEATURE_MATRIX.md:54` + `README.md:140-142` |

**Six of nine are reachable from the entrypoint** (five STAGES + one COMPOSED). The two
libraries (8, 9) are reachable *indirectly* — `run_pilot`/`run_ab` import them — so nothing in
this set is a true orphan. That is the sharpest difference from 10-11am, whose audit found
3 of 9 reachable and one genuine orphan.

---

## 2. Per-tool detail

### 2.1 `event_1100_opening/measure_four_directions.py` — LIVE, stage `opening`
- **Purpose:** four phases, one denominator (`:1-4`, `:88-89`). `event_range` = high−low over
  10:40–11:27 (`:95-96`); each phase prints magnitude `|move|/event_range` **and** direction
  separately (`:100-105`).
- **Observed CLI** (`--help`, rc=0, the only tool here with argparse):
  `usage: measure_four_directions.py [-h] [--out OUT] [--json JSON]`.
- **Inputs:** `bars_1min` (`:236-240`), window 10:40–12:00 fetch with a 10:40–11:27 event frame;
  population = every DB date with `EXTRACT(hour FROM bucket)=11` (`:250-252`).
- **Outputs:** `event_1100_opening.md` (`:245`, written `:393`) and
  `reports/event_1100_opening.json` (`:246`, written `:442`).
- **Top-level JSON keys (read):** `tool, instrument, generated_from, event_window_utc, params,
  sessions_total=17, sessions_usable=17, sessions, excluded`.
- **Reachability:** `run_section.py:54-57`.
- **Status evidence:** LIVE — it is the only tool that reads FLOW→PRIMING→SPIKE→POST on one
  denominator; the parity verdict keeps it ACTIVE rather than superseded
  (`docs/EVENT_INVENTORY.md:252-273`).

### 2.2 `event_1100_consumption/run_consumption.py` — LIVE, stage `consumption`
- **Purpose:** Event 7 across every available session on the locked spec (`:1-3`), plus the
  graded sensitivity ladders (`LOOKBACKS=(15,25,40,60)`, `DURATIONS=(20,25,30)`,
  `ATTEMPT_PTS=(5.0,10.0)` `:47-49`).
- **CLI:** no argparse. No `sys.argv` handling at all (grep) — it always runs all sessions.
- **Inputs:** `bars_1min`; population = calendar-year timestamp range
  `>= '2026-01-01 10:30' AND < '2026-12-31 13:00'` (`:81-85`), which is **not**
  `shared/population.usable_sessions`.
- **Outputs:** `event_1100_consumption.md` (`:37`, written `:503`) and
  `reports/event_1100_consumption.json` (`:505-507`).
- **Top-level JSON keys (read):** `windows, min_minutes, rows, detail`.
- **Population read from the artifact:** `rows` = 20, `detail` = 17 → three `NO_DATA`
  rollover dates are carried in the denominator table, not dropped
  (`event_1100_consumption.md:202,205,209`).
- **Reachability:** `run_section.py:58-61`.
- **Status evidence:** LIVE — locked spec, graded ladder, 20-session artifact.

### 2.3 `event_1100_structures/run_structures.py` — LIVE, stage `structures`
- **Purpose:** the structure authority: legs → BOX/V, ladder count, direction, with the BOX
  threshold and counter-leg ladders published (`:1-2`, `:21`).
- **CLI:** no argparse; positional dates off `sys.argv` (`:70`), `run_structures.py 2026-08-18
  2026-08-14`.
- **Inputs:** `bars_1min`, scan 10:40–12:30 (`SCAN_LO, SCAN_HI = 640, 750` `:51`); population
  from `shared/population.usable_sessions` (`:81`).
- **Outputs:** `event_1100_structures.md` (`:49`, written `:234`) and
  `reports/event_1100_structures.json` (`:235-236`).
- **Top-level JSON keys (read):** 17 date keys (2026-07-30 … 2026-09-15), each with the window
  ladder `{"2","3","5"}`.
- **Reachability:** `run_section.py:62-65`.
- **Status evidence:** LIVE and the authority — `README.md:21,28-34`,
  `docs/EVENT_INVENTORY.md:91-96`.

### 2.4 `event_1100_smc/run_smc.py` — LIVE, stage `smc`, **1-session default**
- **Purpose:** standalone BOS/CHoCH report, independent of the census (`:1-2`).
- **CLI:** positional dates, `dates = [a for a in sys.argv[1:] if not a.startswith("--")] or
  ["2026-08-18"]` (`:63`).
- **Inputs:** `bars_1min`, `SCAN_LO, SCAN_HI = 640, 750` (`:36`), in-frame test 11:00–12:00
  (`:37`, `:59`); fractal ladder `WINDOWS = (1, 2, 3, 5)` (`:38`).
- **Outputs:** `event_1100_smc.md` (`:35`, written `:230`) and `reports/event_1100_smc.json`
  (`:231-232`).
- **Top-level JSON keys (read):** one key, `2026-08-18` — the 4-window map lives *inside* that
  key (`:180`).
- **Reachability:** `run_section.py:66-69`; `run_stages` strips `sys.argv`
  (`run_section.py:145-153`), so the stage always runs with the default — **one date**.
- **Status evidence:** LIVE but thin — `EVENT_INVENTORY.md` documents the run as two named days
  (`:207`) and `11-12AM_FEATURE_MATRIX.md:82` claims "2 named days", while the artifact and the
  default carry one. The report's own cross-day table has a single row
  (`event_1100_smc.md:67-71`).

### 2.5 `event_1100_ladder/run_pilot.py` — LIVE, stage `ladder`, **declared output mismatch**
- **Purpose:** pilot classification of one session, printed as a timeline (`:1-4`).
- **CLI:** positional date (default `2026-08-18` `:42`) and a `--json` flag (`:43`).
- **Inputs:** `bars_1min`, `SCAN_LO/SCAN_HI` re-exported from `detect_atoms`
  (`SCAN_LO, SCAN_HI = 640, 750`), one session.
- **Outputs:** `reports/event_1100_ladder_<date>.json` (`:56-58`) and stdout (`:60-92`).
  **It writes no Markdown.**
- **Reachability:** `run_section.py:70-73`, whose declared output list is
  `["event_1100_ladder_BASELINE.md"]`.
- **Status evidence:** LIVE-by-wiring, but the declared artifact is orphan output:
  `event_1100_ladder_BASELINE.md` exists (mtime `2026-09-28T11:16`) and no script writes it
  (grep for the name across `*.py` returns only `run_section.py:73`). `--check` accepts this
  because it only tests existence (`run_section.py:218-222`), and the freshness guard never
  compares it: the quoted-evidence filter is `f.startswith(stem) or stem in f`
  (`run_section.py:236-237`) and no evidence filename contains `event_1100_ladder_BASELINE`
  → `quoted = []` → `continue` (`:239-240`). The report is a month older than the JSONs and
  still passes.

### 2.6 `event_1100_ladder/run_ab.py` — LIVE, stage `ladder_ab`
- **Purpose:** A/B of the atom census vs minimum-separation pivot legs (`:1-2`).
- **CLI:** positional dates (default `["2026-08-18"]` `:89`).
- **Inputs:** `bars_1min` per named date; census config + `SCAN_LO/HI` from `detect_atoms`
  (`:27`), pivot functions from `pivot_separation` (`:28`); depth ladder 1–10 (`:36`).
- **Outputs:** `event_1100_ladder_vs_pivots.md` (`:35`, written `:197`) and
  `reports/pivot_depth_ladder.json` (`:198`).
- **Top-level JSON keys (read):** `depths` = `[1,2,3,4,5,6,8,10]`, `status` = `"provisional"`
  (116 bytes total — a declaration, not a measurement).
- **Reachability:** `run_section.py:74-77`.
- **Status evidence:** LIVE. Same freshness blind spot as 2.5: no evidence filename contains
  `event_1100_ladder_vs_pivots`, so the report escapes `run_section.py:236-240`.

### 2.7 `event_1100_ladder/compose_report.py` — LIVE composer
- **Purpose:** compose `event_1100_ladder.md` from a census JSON (`:1-2`).
- **CLI:** positional dates (default `["2026-08-18"]` `:45`).
- **Inputs:** `reports/event_1100_ladder_<date>.json`.
- **Outputs:** `event_1100_ladder.md` (`:18`, written `:191`).
- **Reachability:** `run_section.py:88-90` (`COMPOSED`) → `run_composers()`
  (`run_section.py:165-183`), called on every non-`--check` run (`:284`).
- **Status evidence:** LIVE. Two facts worth carrying forward:
  1. `event_1100_ladder.md` is **not** in `REPORTS` — `REPORTS` is derived from `STAGES` only
     (`run_section.py:84-85`) — so the composed report is never existence-checked and never
     freshness-checked.
  2. `run_composers()` does **not** strip `sys.argv` the way `run_stages()` does
     (`run_section.py:145-153`), so a plain `python run_section.py` composes from the default
     one date (`compose_report.py:45`) even though `reports/` holds two census JSONs.

### 2.8 `event_1100_ladder/detect_atoms.py` — LIVE LIBRARY, `ATOM_STRUCTURE` SUPERSEDED
- **Purpose:** the atom census — every bar labelled `LEG_UP/LEG_DOWN/CONFLICT/FLAT` from
  `CONVICTION=|close−open|/(high−low)` and `TRAVEL=(high−low)/day_median_range`
  (`docs/EVENT_INVENTORY.md:139`), then segments and patterns.
- **CLI:** none — no `argparse`, no `main()`, no `__main__` guard (grep).
- **Inputs:** caller-supplied bars; `SCAN_LO, SCAN_HI = 640, 750` (`:40`),
  `MEASURED_LO, MEASURED_HI = 660, 720` (`:41`); provisional thresholds
  `conflict_body_frac=0.30`, `relative_flat_frac=0.60`, `min_run_bars=2` (`:56-80`).
- **Outputs:** none directly; `census()` returns the record that `run_pilot`/`run_ab` write.
- **Reachability:** not in `run_section.py`; imported by `run_pilot.py:21`, `run_ab.py:27`.
- **Status evidence:** LIVE LIBRARY — `docs/EVENT_INVENTORY.md:141` marks the *pattern grammar*
  `ATOM_STRUCTURE` superseded (~6% named, 1.38 bars/segment) while keeping the census as the
  record. `README.md:160-166` states the same.

### 2.9 `event_1100_ladder/pivot_separation.py` — LIVE LIBRARY, uncalibrated
- **Purpose:** pivots by minimum bar-index separation — `find_peaks(distance=depth)` reimplemented
  in numpy (`:1-4`; rationale in `event_1100_ladder_vs_pivots.md:15-21`).
- **CLI:** none (no `argparse`, no `main`).
- **Inputs:** caller bars + `depth`; no wick gate, admits window edges.
- **Outputs:** none directly.
- **Reachability:** imported by `run_ab.py:28`; tests `event_1100_ladder/tests/test_pivot_separation.py:18`.
- **Status evidence:** LIVE LIBRARY. Promotion is explicitly blocked on calibration:
  `docs/11-12AM_FEATURE_MATRIX.md:54` ("Depth is uncalibrated"), `README.md:140-142`.

---

## 3. Spike measurement assessment — **the answer is NO**

**11-12am has no spike-measurement report.** There is no equivalent of
`09-10am_open/reports/09-10am_spike_measurements.md` or
`10-11am_open/reports/10-11am_spike_measurements.md`:

```
$ ls reports/ | grep -i spike
NO SPIKE FILE
```

and the reports directory holds only `event_1100_{consumption,opening,smc,structures}.json`,
`event_1100_ladder_<date>.json`, `pivot_depth_ladder.json`, plus `reports/archive/`.

**The two existing reports are the same 8 blocks.** Block headings, quoted:

| # | Block | 09-10am | 10-11am |
|---|---|---|---|
| 1 | Where both happen — spike **and** structure break together | `:5` | `:11` |
| 2 | Where volume spikes tend to happen | `:22` | `:28` |
| 3 | Where bull / bear structure changes tend to happen | `:41` | `:48` |
| 3b | Trailing-baseline episodes — LIVE view | `:57` | `:64` |
| 4 | Half measure — volume spike, no significant price move | `:123` | `:151` |
| 5 | Half measure — price move, no notable volume spike | `:132` | `:161` |
| 6 | Consumption — how much of a move survives | `:138` (unnumbered) | `:169` |
| 7 | Split by leg direction + when the give-back starts | `:150-166` (two `###` subsections) | `:181` |

Both close with "What this does and does not say" (09-10am `:167`, 10-11am `:200`) and "How to
read this report" (`:177` / `:210`).

**Closest existing tool in 11-12am:** none measures volume at all. The only volume reference in
the section's code is a `SELECT ... volume` column in the opening fetch
(`measure_four_directions.py:236`) that is never used in a gate, plus one prose sentence
(`run_structures.py:228`). `grep -rn "volume" --include=*.py 11-12am_open` returns exactly
those two lines.

**What the 8 blocks would need (assessment only — not built):**
1. **Ingredients already exist in `shared/`:** `shared/spike_builder.py:378`
   `build_spike_events(sessions, *, lo, hi, pre_roll, ...)`, `shared/spike_recurrence.py:41`
   `SpikeConfig` / `:123` `episodes`, `shared/consumption.py`, and the SMC leg constants
   (`shared/smc_events.MIN_LEG_BARS`, `LEG_RANGE_FRAC`) that both existing pipelines import
   (`09-10am_open/pipelines/spike_measurements.py:50-56`).
2. **A pipeline + renderer pair.** The 10-11am pair is the closest template:
   `pipelines/spike_measurements.py` = **306 lines**, `renderers/render_spike_measurements.py`
   = **478 lines**. The clock lives in five constants — `DB`, `OUT`, `LO=dtime(10,0)`,
   `HI=dtime(11,0)`, `PRE_ROLL=dtime(9,0)`, `SECTION_RANGE=(dtime(10,0), dtime(11,0))`
   (`10-11am_open/pipelines/spike_measurements.py:85-94`). For this section they become
   11:00 / 12:00 with a 10:00 pre-roll.
3. **The 8 blocks are hardcoded strings in the renderer** — `L.append("## 1. …")` at
   `10-11am_open/renderers/render_spike_measurements.py:162,179,196,207,245,261,277,309` — so
   "the same 8 blocks" is a copy, not a design task.
4. **One real decision, not mechanical:** block 6 (consumption) in this section already has an
   owner (`shared/consumption.detect_event7` via `run_consumption.py`). The spike report must
   call it on the *spike leg's own origin*, as 09-10am does, or it will disagree with
   `event_1100_consumption.md` on the same day. That is a definition question for the human,
   not a line of code.

**Estimate:** a copy-and-reparameterise job of roughly 800 lines plus a definition decision;
every numeric ingredient is already shared. It is **not** a detector gap — `T2` ("11:00 volume
spike gate") was never implemented (`docs/EVENT_INVENTORY.md:162`), so the section has no
volume baseline of its own yet.

---

## 4. Duplication map (verified against code, not against the matrix)

| Tool | Closest `shared/` module | Behavioural difference (one line) |
|---|---|---|
| `measure_four_directions.py` | `event_phase.py` | `decompose()` normalises by the **pre-range** (`event_phase.py:122,132-133`) and takes SPIKE as a **single bar** (`:116`), while the tool normalises by the whole 10:40–11:27 event span (`:95-101`) and walks SPIKE to a 30%-of-range reversal (`:118-124`). Already proven divergent: 0/17 SPIKE agreement, `docs/EVENT_INVENTORY.md:260`. |
| `run_consumption.py` | `consumption.py` | Not a duplicate — a thin driver: it imports `detect_event7`/`count_secondary_attempts` (`:30-33`) and adds the only code that matters here, the 4/3/2 sensitivity ladders (`:47-49`). The clock (630/780, 640/720, 630/660, 720/765 `:39-42`) stays local by design. |
| `run_structures.py` | `smc_events.py` | Wrapper: all measurement lives in `smc_events` (`build_legs`, `classify`, `retrace`, `market_direction`, `ladder_count` — `FEATURE_MATRIX.md:43`); the tool contributes the window sweep `(2,3,5)` (`:51`), `BOX_PCT=50.0` (`:56`) and the 17-session population call (`:81`). |
| `run_smc.py` | `smc_structure.py` | The wrapper is clock-free and returns arrays; the tool owns 640–750 fetch, the 11:00–12:00 in-frame test (`:37,59`) and the window ladder `(1,2,3,5)` (`:38`). |
| `run_pilot.py` | *no shared driver* | It is the only entry point for the census; the closest shared primitive is `population`/`query`/`coverage` (checked) and none of them owns a session-level census print. |
| `run_ab.py` | `zigzag.py` | `zigzag._confirmed_pivots` requires `confirm_bars` and a `_wick_ok` gate (`shared/zigzag.py:63,78,119`); `run_ab` sweeps min-index-separation `depth` 1–10 (`:36`) with **no** wick gate and no confirmation hold. |
| `compose_report.py` | *none* | No `shared/` module writes Markdown — verified by directory listing of `shared/` (18 modules, all numerics). Presentation is section-local by design (`FEATURE_MATRIX.md:69`). |
| `detect_atoms.py` | `structure.py` | The census partitions **every** bar into one of four atoms (nothing is discarded, `EVENT_INVENTORY.md:248`); `structure.detect_legs` skips zero-sign bars and drops legs that fail the qualification filter. |
| `pivot_separation.py` | `zigzag.py` | Min-index-separation thinning only (`_thin`): no wick suppression, no confirmation hold, admits window-edge extremes; `zigzag` is wick- and confirmation-gated. |

**Two doc-vs-code disagreements found in `FEATURE_MATRIX.md` (report-only, no edit made):**
1. `docs/11-12AM_FEATURE_MATRIX.md:64` lists `SCAN_LO/HI = 640/750` as *the* section scan. True
   for `detect_atoms.py:40`, `run_structures.py:51`, `run_smc.py:36` — **false for
   `run_consumption.py:39`, which uses `630/780`.** The matrix conflates two windows.
2. `docs/11-12AM_FEATURE_MATRIX.md:110` gives the SMC `window_size` ladder as `2/3/5`; the SMC
   tool's ladder is `(1,2,3,5)` (`run_smc.py:38`). `(2,3,5)` is the **structures** ladder
   (`run_structures.py:51`).

**Explicit non-merge note.** `detect_atoms` is not superseded by `shared/structure.py` or
`shared/zigzag.py`: it is the *record* the user asked to keep ("the census never discards",
`EVENT_INVENTORY.md:248`), and tool 5 deliberately builds its vocabulary from pivot legs
instead. Do not propose merging it.

---

## 5. Planning artifacts — every actionable item, and the action taken

Legend: **DONE** = positive proof; **PARTIAL** = exists but explicitly incomplete/inconsistent;
**NOT DONE** = absent, proven by `ls`/grep; **UNVERIFIABLE** = cannot be checked without a
writable run (forbidden in Phase 0).

### 5.1 `docs/EVENT_INVENTORY.md` — required by `docs/SECTION_TEMPLATE.md:12`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| E1 | `KNOWN_ISSUES.md` is linked in Related | **NOT DONE** | `docs/EVENT_INVENTORY.md:290`; `ls docs/` → only `11-12AM_FEATURE_MATRIX.md`, `EVENT_INVENTORY.md` |
| E2 | `PLAN.md` is linked in Related | **NOT DONE** | `:291`; file retired this run, absent from disk |
| E3 | `what_i_noticed.md` is linked as AUTHORITATIVE | **NOT DONE** | `:292`; retired this run, absent from disk |
| E4 | §8 parity verdict: "re-verify against `shared/start_of_hour.py` before citing" | **NOT DONE** | `:256`; `shared/start_of_hour.py` exists but no parity artifact exists in the section (no `*parity*` file in `reports/`) |
| E5 | Tests: "110 passing (19 of them for the structure engine)" | **UNVERIFIABLE** | `:194`, contradicted by `README.md:57-58` (38 + 39 = 77); pytest writes cache → not run in Phase 0 |
| E6 | "Sessions with data **20** … 2026-09-03/04 absent" | **PARTIAL** | `:228`; the consumption report's 20 rows include three `NO_DATA` rollover dates (`event_1100_consumption.md:202,205,209`) and 09-03/04 appear in no table. The sentence mixes "rows in the scan" with "sessions with an 11:00 hour". |

**Action: KEEP** (never-delete list; E1–E4, E6 open).

### 5.2 `README.md` — required by `docs/SECTION_TEMPLATE.md:14`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| R1 | Layout block lists `what_i_noticed.md`, `PLAN.md`, `KNOWN_ISSUES.md` | **NOT DONE** | `README.md:89,92,93`; all three absent from `ls` |
| R2 | Layout lists `legacy_scaffold/` and `event_1100_opening/archive/` | **NOT DONE** | `README.md:100,105`; `ls` shows neither directory. Git history does: `a7d8740` "remove superseded legacy code" |
| R3 | Test counts `38` + `39` | **UNVERIFIABLE** | `README.md:57-58`; conflicts with `EVENT_INVENTORY.md:194` (110); pytest not run |
| R4 | Promote `pivot_separation.py` once `depth` is calibrated | **NOT DONE** | `README.md:140-142`; `depth` uncalibrated (`docs/11-12AM_FEATURE_MATRIX.md:54,116`) |
| R5 | "Tools 1, 2 and 3 are NOT calibrated. No ladders published yet." | **PARTIAL** | `README.md:272`; contradicted inside the same file at `:264-270` (tool 5 ladders) and in `FEATURE_MATRIX.md:81-82` (PIVOT_LEG depth ladder, SMC window ladder) |
| R6 | "5 of 5 tools built" vs tool 2 "built, superseded" | **PARTIAL** | `README.md:13` vs `:18` |
| R7 | Calibration row "Tools 1,2,3 … no ladders" vs the threshold inventory | **PARTIAL** | same as R5; `FEATURE_MATRIX.md:104-121` publishes 16 ladders |

**Action: KEEP** (R1–R7 open).

### 5.3 `docs/11-12AM_FEATURE_MATRIX.md` — required by `docs/SECTION_TEMPLATE.md:13`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| F1 | Related lists `KNOWN_ISSUES.md`, `PLAN.md`, `what_i_noticed.md` | **NOT DONE** | `:172-174`; all absent |
| F2 | `SCAN_LO/HI = 640/750` presented as the section scan | **NOT DONE** (factual error) | `:64`; `run_consumption.py:39` uses `630/780` |
| F3 | SMC `window_size` ladder `2/3/5` | **PARTIAL** | `:110`; `run_smc.py:38` is `(1,2,3,5)`; `(2,3,5)` is `run_structures.py:51` |
| F4 | Promote `pivot_separation.py` after calibrating `depth` | **NOT DONE** | `:54`; `depth` ladder exists (`pivot_depth_ladder.json` `status="provisional"`) but no calibration |
| F5 | Feature matrix row `ATOM_STRUCTURE … superseded` | **DONE** | `:80`; `EVENT_INVENTORY.md:141`; no importer of the pattern grammar |
| F6 | "every threshold published as a ladder, never a single value" | **PARTIAL** | `:101-102`; the table itself lists four single-value parameters (`:108,109,115,117-119`) |
| F7 | T4 / L2 / news rows marked ❌ | **DONE** (deliberate non-features) | `:87-89`; `EVENT_INVENTORY.md:170-184` NOT TRACKED table |

**Action: KEEP** (F1–F4, F6 open).

### 5.4 `DETECTORS.md`

| # | Item | Verdict | Evidence |
|---|---|---|---|
| D1 | "The code this file indexed has been deleted" | **DONE** | `:3,5-8`; `ls legacy_scaffold` → absent; `git log --all -- TradingTools/miniend/scripts/11-12am_open/legacy_scaffold` → `a7d8740 refactor(11-12am): remove superseded legacy code` |
| D2 | Recovery recipe is correct | **DONE** | `:24-31`; the same path resolves in git (`a7d8740`, `de22ee1`) |
| D3 | "What to use instead" table points at `KNOWN_ISSUES.md` / `PLAN.md` / `what_i_noticed.md` | **NOT DONE** | `:60-62`; all three absent |
| D4 | "Everything else rests on internal consistency and is labelled provisional" | **DONE** | `:74-76`; `event_1100_structures.md:14`, `event_1100_consumption.md:15` |

**Action: KEEP** (D3 open — one broken pointer per retired file).

### 5.5 `event_1100_opening.md` (generated report)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| O1 | Actionable items (TODO / next step / unchecked) | **none present** | `grep -nE "TODO\|next step\|not calibrated"` → no match |

**Action: KEEP.** Zero items is not "every item proven DONE"; and this file is a `--check`
guarded output (`run_section.py:57,84-85,218-222`) — deleting it makes the check fail until a
rebuild, and the next run recreates it.

### 5.6 `event_1100_consumption.md` (generated report)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| C1 | "a scale-free middle-event … is the better next step" | **NOT DONE** | `:170`; no scale-free event exists (Event 7 still gates on `min_minutes`, `run_consumption.py:43`) |
| C2 | "the size floor should be a published ladder, never one chosen number" | **NOT DONE** | `:252`; `README.md:182-187` confirms "Event 7 has no size floor" |
| C3 | References `PLAN.md 10.3` | **NOT DONE** | `:18`; PLAN.md retired |
| C4 | Pre-anchor-fix numbers withdrawn (65% / 141%) | **DONE** | `:18`; pre-fix copy preserved at `reports/archive/event_1100_consumption_PRE_ANCHOR_FIX.md` |

**Action: KEEP** (C1–C3 open).

### 5.7 `event_1100_ladder.md` (composed report)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| L1 | Status "PROVISIONAL. Thresholds are first estimates, never calibrated" | **NOT DONE** (state, not a task) | `:7`; no calibration artifact |
| L2 | References `PLAN.md §4` | **NOT DONE** | `:8`; PLAN.md retired |
| L3 | Composed from **one** date although two census JSONs exist | **PARTIAL** | `compose_report.py:45` default `["2026-08-18"]`; `run_composers()` does not strip argv (`run_section.py:165-183`) |

**Action: KEEP** (L1–L3 open; it is regenerated by the composer anyway).

### 5.8 `event_1100_ladder_BASELINE.md` (frozen snapshot)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| B1 | "frozen pre-pivot snapshot" is reproducible | **NOT DONE** | `:7-8`; mtime `2026-09-28T11:16`, but **no script writes this file** (`run_pilot.py:56-58` writes JSON only). It fails `SECTION_TEMPLATE.md:157-159` ("a tool that cannot be rebuilt is not evidence"). |
| B2 | Still declared as the `ladder` stage output | **PARTIAL** | `run_section.py:73` — declared but never produced |

**Action: KEEP** (B1/B2 open; deleting it would make `--check` report it missing at
`run_section.py:218-222`, and nothing could rebuild it).

### 5.9 `event_1100_ladder_vs_pivots.md` (generated report)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| A1 | "`depth` has no calibration … no single value is a finding" | **NOT DONE** | `:23-25`; `pivot_depth_ladder.json` `status="provisional"` |
| A2 | References `PLAN.md` | **NOT DONE** | `:47`; retired |
| A3 | Freshness-guarded by `--check` | **NOT DONE** | `run_section.py:236-240` — no evidence filename contains this stem, so the report is skipped |

**Action: KEEP** (A1–A3 open).

### 5.10 `event_1100_smc.md` (generated report)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| S1 | Cross-day summary over the documented two named days | **PARTIAL / stale** | `:67-71` has a single row (`2026-08-18`); `run_smc.py:63` default is one date; `EVENT_INVENTORY.md:207` documents two |
| S2 | Actionable items | **none present** | `grep -nE "TODO\|next step"` → no match |

**Action: KEEP** (S1 open).

### 5.11 `event_1100_structures.md` (generated report)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| T1 | "PROVISIONAL … not calibrated" — BOX/v ladder published, calibration not done | **NOT DONE** | `:14`; `FEATURE_MATRIX.md:84-85` (ladder ✅, calibrated ❌) |
| T2 | BOX ladder 33/50/67/80 published | **DONE** | `:82-85` (`276/195/135/104` of 327, 17/17 sessions at every setting) |
| T3 | Ladder count "highly threshold-sensitive" (0→2→5→12 of 17 sessions) | **DONE** | `README.md:270`; `event_1100_structures.md:87-92` |

**Action: KEEP** (T1 open).

### 5.12 Actions taken (summary)

| Artifact | Action | Reason |
|---|---|---|
| `docs/EVENT_INVENTORY.md` | **KEEP** | never-delete (§5.1) + E1–E4, E6 open |
| `README.md` | **KEEP** | never-delete (§5.2) + R1–R7 open |
| `docs/11-12AM_FEATURE_MATRIX.md` | **KEEP** | required doc + F1–F4, F6 open |
| `DETECTORS.md` | **KEEP** | D3 open (three dead pointers) |
| `event_1100_opening.md` | **KEEP** | `--check`-guarded output; regenerated |
| `event_1100_consumption.md` | **KEEP** | C1–C3 open |
| `event_1100_ladder.md` | **KEEP** | L1–L3 open; composer output |
| `event_1100_ladder_BASELINE.md` | **KEEP** | B1/B2 open; not rebuildable, so never delete |
| `event_1100_ladder_vs_pivots.md` | **KEEP** | A1–A3 open |
| `event_1100_smc.md` | **KEEP** | S1 open (stale single-session summary) |
| `event_1100_structures.md` | **KEEP** | T1 open |
| `PLAN.md` | **RETIRED → `.retired/20261109_193420_PLAN.md`** (504 lines) | tracked deletion; `git rm` staged, content preserved |
| `what_i_noticed.md` | **RETIRED → `.retired/20261109_193420_what_i_noticed.md`** (134 lines) | tracked deletion; `git rm` staged, content preserved |

**Deleted: nothing.** No planning artifact has *every* actionable item proven DONE, so the P5
rule gives "delete nothing". That is a result, not a failure — the 10-11am Phase 0 audit reached
the same conclusion (`10-11am_open/docs/PHASE0_LOCAL_TOOL_AUDIT.md:364-365`).

**`docs/KNOWN_ISSUES.md` — should it be created? Yes.** Four live documents already point at it
(`EVENT_INVENTORY.md:290`, `README.md:93`, `FEATURE_MATRIX.md:172`, `DETECTORS.md:60`), and the
section has six fixed defects that currently live only in `README.md:158-232`
(atom census grain, Event 7 anchor, Event 7 size floor, `CONFLICT` 31%, ladder 0-forever,
retrace off-by-one). The 10-11am section has the file at `10-11am_open/docs/KNOWN_ISSUES.md`.
Phase 1 should create it at `docs/KNOWN_ISSUES.md` per `SECTION_TEMPLATE.md:22`, and the four
pointers should be repointed in the same pass. `docs/SECTION_HANDOFF.md` (optional,
`SECTION_TEMPLATE.md:23`) is equally absent and would be cheap to add once decisions 2–4 land.

---

## 6. BOX contribution — **no BAND-BOX / FLAG contribution; the retrace-box sense only**

`grep -rniE "band|flag_|detect_box|BoxConfig" --include=*.py 11-12am_open` → **no match**.
There is no band-box / flag detector here, and no BOX-flag *event* logic.

What 11-12am does have is the **other** meaning of the word, already censused at
`09-10am_open/docs/BOX_FLAG_VARIANTS.md:19,61-70` as census entry **#4**:
`shared/smc_events.py` — `retrace >= box_pct%` of the initiating leg → `BOX`, else `V`,
consumed by `run_structures.py` (`WINDOW=(2,3,5)`). `BOX_FLAG_VARIANTS.md:21-23` states the two
counts are never comparable.

**Diff against `BOX_FLAG_VARIANTS.md` — what this section contributes:**

| BOX_FLAG_VARIANTS field | Its value for #4 | Verified here |
|---|---|---|
| thresholds | `BOX_PCT_LADDER = (33, 50, 67, 80)`, consumer default 50 | `run_structures.py:56` `BOX_PCT = 50.0`; ladder published `event_1100_structures.md:82-85` |
| consumers | `11-12am_open/event_1100_structures/run_structures.py` | confirmed (`run_structures.py:43` imports `BOX, BOX_PCT_LADDER, …`) |
| status | LIVE, "the 11-12am section's own definition" | confirmed `README.md:21,28-34` |
| known defect | none recorded | confirmed — no defect note in the section for this path |

**New information this section can contribute to the census** (not a new variant, a new
*robustness* result): the ladder is monotonic and every session keeps ≥1 box at every setting —
`276 → 195 → 135 → 104` boxes of 327 named structures at 33/50/67/80%, with 17/17 sessions
firing at each (`event_1100_structures.md:82-85`). The variant itself is already in the census;
the number is not.

**No contribution to the FLAG / BAND-BOX family.** `shared/structure.py::detect_boxes` remains
unwired (`BOX_FLAG_VARIANTS.md:58`; `grep -rn "detect_boxes"` → no non-definition hit), and this
section neither imports it nor duplicates it.

---

## 7. Decisions needed by the human

1. **Build the 8-block spike report for 11-12am?** It does not exist (§3). *Recommendation:* yes,
   in Phase 1, by copying the 10-11am pair (`306`-line pipeline + `478`-line renderer) and
   changing the five clock constants at `10-11am_open/pipelines/spike_measurements.py:85-94` to
   11:00/12:00 with a 10:00 pre-roll. Decide first whether block 6 reuses
   `shared/consumption.detect_event7` on the spike leg's origin (09-10am's semantics) or quotes
   `event_1100_consumption.md` (this section's semantics) — they will not agree.
2. **Fix the `ladder` stage's declared output.** `run_section.py:73` claims
   `event_1100_ladder_BASELINE.md`; `run_pilot.py` never writes it, and the freshness guard
   silently skips it (`run_section.py:236-240`). *Recommendation:* either make `run_pilot` write
   it, or change the declaration to the per-date JSON it does write — and add the composed
   `event_1100_ladder.md` to `REPORTS` so `--check` covers it.
3. **Create `docs/KNOWN_ISSUES.md` and repoint four documents.** *Recommendation:* yes — the
   four pointers (`EVENT_INVENTORY.md:290`, `README.md:93`, `FEATURE_MATRIX.md:172`,
   `DETECTORS.md:60`) are already broken, and the README already contains the material
   (`README.md:158-232`). Repoint the two retired-file references (`PLAN.md`,
   `what_i_noticed.md` → `.retired/20261109_193420_*`) in the same pass: six documents point at
   them.
4. **Decide the `smc` stage's population.** The stage runs one date by default
   (`run_smc.py:63`) while the docs claim two named days (`EVENT_INVENTORY.md:207`,
   `FEATURE_MATRIX.md:82`). *Recommendation:* pass the two named days from `run_section.py`
   rather than changing the tool's default, so a bare CLI run stays cheap and the entrypoint
   stays explicit.
5. **Correct the two feature-matrix errors** (`FEATURE_MATRIX.md:64` scan window, `:110` SMC
   ladder) — doc-only, but both currently send a reader to the wrong constant.
6. **Is `docs/SECTION_HANDOFF.md` wanted now?** Optional per `SECTION_TEMPLATE.md:23`, absent
   here, present in 10-11am. *Recommendation:* write it after decisions 2–3, because the two
   traps it must record are exactly the BASELINE.md orphan and the freshness blind spot.
