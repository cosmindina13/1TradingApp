# KNOWN ISSUES — `11-12am_open`

**Status:** stated, not hidden. Every entry carries `file:line` and the fix that closes it.
**Owner of this file:** the section maintainer. **Authority for the fixes:** `run_section.py`.

Two classes:

- **A. Entrypoint / manifest defects** — the section runs green while its own metadata is wrong.
- **B. Measurement defects** — already recorded in `README.md:158-232`; not re-derived here.

---

## A. Entrypoint and manifest defects (`run_section.py`)

### KI-1 — the `ladder` stage declares an output no script writes

`run_section.py:73` declares `event_1100_ladder_BASELINE.md` as the `ladder` stage's output.
`run_pilot.py:56-58` writes `reports/event_1100_ladder_<date>.json` and `:60-92` prints a timeline.
**No script in the section writes that Markdown** — `grep -rn "event_1100_ladder_BASELINE" --include=*.py`
returns exactly one hit, `run_section.py:73`.

*Why `--check` accepts it:* `check_consistency` only tests existence (`:218-222`), and the file
exists (mtime 2026-09-28T11:16). *Fix:* declare the JSON that is actually produced, and move the
BASELINE snapshot to `reports/` as a dated provenance file that is explicitly not rebuildable.
*Prevention:* a declared output must appear in a `write_text`/`json.dump` call in the stage module.

**RESOLVED 2026-11-10** — the file is retired (see docs/RETIRED_REPORTS.md); `run_section.py` declares `findings/event_1100_ladder_2026-08-18.json` instead.

### KI-2 — the composed report is never checked

`REPORTS` is derived from `STAGES` only (`run_section.py:84-85`), so the composer's output
`event_1100_ladder.md` (written by `compose_report.py:191`) is in **neither** the existence loop
(`:218-222`) nor the freshness loop (`:231-256`). It can be deleted, or be months stale, and
`--check` still exits 0.

*Fix:* add `event_1100_ladder.md` to `REPORTS` (e.g. derive `REPORTS` from `STAGES ∪ COMPOSED`).
*Prevention:* `REPORTS` must be derived from every Markdown writer, not only from `STAGES`.

### KI-3 — `run_composers()` does not strip `sys.argv`

`run_stages()` saves and hides `sys.argv` (`run_section.py:145-153`) precisely because the stage tools
read positional dates. `run_composers()` (`:165-183`) does **not**. `compose_report.py:45` therefore
reads the runner's argv and falls back to its default `["2026-08-18"]`, so a bare
`python run_section.py` composes one date while `reports/` holds two census JSONs.

*Fix:* apply the same argv strip to `run_composers()` **or** make the composer default to every
census JSON present (V7 step 1 — preferred, because it also fixes a bare `compose_report.py` run).
*Prevention:* any `main()` invoked in-process gets its argv controlled by the caller.

### KI-4 — the freshness guard has a blind spot for reports with no matching evidence

`run_section.py:236-237` selects the evidence a report quotes by filename:
`f.startswith(stem) or stem in f`. If no evidence filename contains the report's stem, `quoted` is
empty and the loop `continue`s (`:239-240`) — silently, with no note. Two reports are in that class
today: `event_1100_ladder_BASELINE.md` and `event_1100_ladder_vs_pivots.md` (evidence is
`pivot_depth_ladder.json`).

*Fix:* fail (`problems.append("…: no evidence named for this report")`) instead of `continue` when a
declared report has no evidence, and add an explicit `report → evidence` map beside `STAGES`.
*Prevention:* "no evidence found" is a defect, never a skip.

### KI-5 — `--date` is parsed and never forwarded

`run_section.py:263` registers `--date "single session (passed to stages that accept it)"`, but
`a.date` is read nowhere; `run_stages()` replaces `sys.argv` with the program name only
(`:145-153`). The flag is a no-op that claims a capability the runner does not have.

*Fix:* give `STAGES` an optional argv element per stage and inject `--date` into it, or delete the
flag and say out loud that a single session is run per-tool.
*Prevention:* a flag with no forwarding path is worse than no flag.

### KI-6 — the `smc` stage silently runs one session

`run_smc.py:63` defaults to `["2026-08-18"]`; the stage path strips argv, so the stage **always**
takes that default and `reports/event_1100_smc.json` has exactly one top-level key. Two documents
claim two named days (`docs/EVENT_INVENTORY.md:207`, `docs/11-12AM_FEATURE_MATRIX.md:82`), and the
report's cross-day table has a single row (`event_1100_smc.md:67-71`).

*Fix:* pass the documented dates from the entrypoint (V4 step 4) or state in `README.md` that the
stage is single-session. The docs and the artifact must say the same thing.
*Prevention:* a `/1` rate must never be published as a cross-day rate.

---

## B. Measurement defects — recorded elsewhere, not re-derived

`README.md:158-232` already carries six fixed defects with symptom → root cause → fix:
atom-census grain, Event 7 anchor, Event 7 size floor, `CONFLICT` 31%, ladder 0-forever, retrace
off-by-one. This file does **not** restate them; it points at them so that "known issues" has one
entry point. They are unchanged by Phase 1 (no code was edited).

---

## C. Documented absences (a zero is a result)

### KI-7 — T2 (11:00 volume spike gate) was never implemented, and stays unimplemented

`docs/EVENT_INVENTORY.md:162` lists T2 as not built. There is no volume gate anywhere in the section:
`grep -rn "volume" --include=*.py 11-12am_open` returns two lines, neither of which gates anything —
`measure_four_directions.py:236` selects the column and never reads it, `run_structures.py:228` is
prose. There is no ~~`reports/11-12am_spike_measurements.md`~~, no pipeline, no renderer.

**Status: open by decision, not by accident.** Phase 0 §7 decision 1 (build the 8-block spike report)
was not approved in the Phase 1 session, so no spike code exists. The complete build recipe is
`docs/PHASE1_TOOL_VERDICTS.md §8`; the open gate is **G1** (block 6's consumption semantics: spike-leg
origin vs `event_1100_consumption.md` — they will not agree). Until D1 is approved and G1 is closed,
**T2 stays unimplemented and no spike report may be published.**

---

## D. Corrected in Phase 1 (closed)

| id | defect | fix |
|---|---|---|
| KI-8 | `docs/11-12AM_FEATURE_MATRIX.md:64` presented `SCAN_LO/HI = 640/750` as *the* section scan, hiding `run_consumption.py:39`'s `630/780` | corrected in place: four tools use 640/750, Event 7 uses its own 630/780, and the two are not interchangeable |
| KI-9 | `docs/11-12AM_FEATURE_MATRIX.md:110` gave the SMC `window_size` ladder as `2/3/5`; `run_smc.py:38` is `(1,2,3,5)` and `(2,3,5)` is the **structures** ladder (`run_structures.py:54`) | split into two rows, each naming its owner |

---

## E. Pointer repairs done in Phase 1 (closed)

`PLAN.md` and `what_i_noticed.md` were retired to `.retired/20261109_193420_*` before this pass.
Twelve table references in four documents pointed at the old paths (plus one prose citation at
`README.md:25`); all now name the retired location or `docs/KNOWN_ISSUES.md`:

| document | lines |
|---|---|
| `docs/EVENT_INVENTORY.md` | 290, 291, 292 |
| `README.md` | 89, 92, 93 |
| `docs/11-12AM_FEATURE_MATRIX.md` | 172, 173, 174 |
| `DETECTORS.md` | 60, 61, 62 |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `reports/11-12am_spike_measurements.md` | never existed in any commit |
