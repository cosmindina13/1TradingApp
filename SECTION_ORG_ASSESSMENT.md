# Section organisation assessment — and the reusable blueprint

**What this file is.** Two things, deliberately separated:

- **Part I — the audit (§A / §B / §A-vs-B / §9.2): a HISTORICAL RECORD.** It rates the two sibling
  sections as they stood on **2026-10-26**. It is not a live description of the disk. Where it has
  since been corrected, the correction is marked in place.
- **Part II — the adoption blueprint (§Blueprint onward): the LIVE part.** It is the procedure
  another section follows when it adopts these standards, and the answers to the questions that
  otherwise get re-argued on every section. It was written from the 10-11am run of **2026-11-09**
  and is meant to be executed, not admired.

**Last updated:** 2026-11-09 UTC. Sections in scope: `07-09am_open`, `09-10am_open`, `10-11am_open`.

---

# Part I — the audit (historical, 2026-10-26)

# Section A — 07-09am_open (§1.2 ratings)
| Axis | Score | One-line justification |
|---|---|---|
| **Discoverability** | **3** | `README.md` is at the root and opens with a "read in this order" table, but item #4 of that table (`List_of_filters.md`) and almost every script path it names do not exist at the stated location. |
| **Doc clarity** | **3** | Docs are unusually rich (denominators, "do not claim" lists, round-hour-artifact warnings) yet contradict reality: `docs/FEATURE_MATRIX.md` row 19 declares `07-09am_open/run_section.py` **NOT BUILT** while it exists and works, and row 10 states *"there is no `../shared/query.py`"* while `shared/query.py` is present. |
| **Structure coherence** | **3** | The layered intent (`pipelines/` = stages, `renderers/` = output, `findings/` = evidence, `reports/` = output, `render_parts/` = renderer internals) is right, but two near-identical renderer packages (`report_parts/` and `report_parts_main/`) and executable `.py` + trade `.csv` files living inside `docs/Tutorials/` break the layering. |
| **Signal-to-noise** | **2** | `docs/prediction_protocol/` holds three dated near-copies (2026-09-17, 09-18, 10-01) of the same six-file set; `docs/INVENTORY.md` has **two separate `## 6.` sections** plus a `## 6. CORRECTION` that supersedes §3.3; `reports/` ships a hand-copied duplicate `List of info for trading -  safe Copy.md`. |
| **Data-to-feedback path** | **4** | Genuinely good: `reports/07-09am.html` is named as *"the main report — start here"*, and `findings/07-09am_scan.json` is the single machine authority every report is a projection of. Cost: a second "start here" (`reports/07_00am_opening_index.md`) competes for the opening window. |
| **AI onboarding cost** | **2** | README asks for 6 files before productivity, `INVENTORY.md` is 441 lines with an in-place correction history, and the AI must first *verify* that the paths it was given exist — the doc↔filesystem drift costs a round of `ls` before any work starts. |
# Section B — 09-10am_open (§2.2 ratings)
| Axis | Score | One-line justification |
|---|---|---|
| **Discoverability** | **4** | `README.md` line 6 is literally `## ▶ RUN THIS SECTION — one command`, immediately followed by the command and a five-row flag table; `docs/SECTION_HANDOFF.md` opens with a numbered "Start here" list that names the storage authority in 7 lines. |
| **Doc clarity** | **4** | Four small docs with one job each — inventory (identifiers/thresholds/owners), contract (storage layout), matrix (reuse boundaries), handoff (state) — 541 lines total. Minus: `SECTION_HANDOFF.md` says the London sell scan terminates on **2/17** sessions while `README.md` says **11/17 confirmed**, and `EVENT_DATA_CONTRACT.md` is still stamped `Status: Proposed repository layout`. |
| **Structure coherence** | **4** | `event_data/normalized/<module>/<date>.json` is an unambiguous per-module/per-session authority, mirrored by `manifest.json`; retired files are quarantined under `.retired/` with a timestamp prefix. Minus: nine `.py` files still sit flat at the root and `__pycache__/` is committed. |
| **Signal-to-noise** | **3** | `.retired/` and the `report_09am_30days` naming are clean, but a committed root `__pycache__/` (13 `.pyc`), a second `tests/__pycache__/`, and two reports duplicated byte-for-byte between the section root and `event_data/reports/` all compete for attention. |
| **Data-to-feedback path** | **3** | The path is unambiguous (`run_section.py` → `event_data/normalized/` → `event_data/reports/part1+part2`), but feedback is split across **two** part-reports by detector tier, so a trader must open both to answer one question, and there is no single rendered/HTML session card. |
| **AI onboarding cost** | **4** | ~540 doc lines in a stated order, one entrypoint, one storage authority; the AI can be productive after `README.md` + `docs/SECTION_HANDOFF.md` alone. |
# Comparison — A vs B (§3)
| Axis | A `07-09am_open` | B `09-10am_open` |
|---|---:|---:|
| Discoverability | 3 | **4** |
| Doc clarity | 3 | **4** |
| Structure coherence | 3 | **4** |
| Signal-to-noise | 2 | **3** |
| Data-to-feedback path | **4** | 3 |
| AI onboarding cost | 2 | **4** |
| **Overall (mean, rounded)** | **3** | **4** |
# New marks — A/B old → new (§9.2)
| Axis | A old → **new** | B old → **new** | What moved it |
|---|---|---|---|
| **Discoverability** | 3 → **4** | 4 → **3** | A's README now names real `pipelines/`/`renderers/`/`tools/` paths and a two-tier order that works. B's README points at `plan.md`, `IMPLEMENTATION_PLAN.md` and `docs/retired_2026-10-26/` — all three absent. B regressed on its own strongest axis. |
| **Doc clarity** | 3 → **4** | 4 → **3** | A: five docs stamped `AS-BUILT \| as-of 2026-10-26`, matrix row 19 fixed, `DATA_CONTRACT.md` states authority and the "JSON wins, report is wrong by definition" rule. B: stamps still non-final (`Phase 1 classification`, `Checkpoint inventory`) and one entire read-order document is gone with dangling references left behind. |
| **Structure coherence** | 3 → **4** | 4 → **4** | Both now share the same layering. A: `pipelines/` stages, `renderers/` output, `render_parts/` internals, plus an owner table for the two render packages. B: gained `pipelines/`/`renderers/`/`tools/`, so the flat-root penalty is gone — but `render_parts/report_parts/` is an **empty** stub. |
| **Signal-to-noise** | 2 → **3** | 3 → **3** | A: duplicate report copy removed, `INVENTORY.md`'s double `## 6.` collapsed — but three parallel `prediction_protocol/` copy-sets and code inside `docs/Tutorials/` remain. B: committed `__pycache__` at root (14 `.pyc`, now ignored but tracked), `event_data/reports/` still mirrors `reports/`, `TOMORROW_TODO.md` at root. |
| **Data-to-feedback path** | 4 → **5** | 3 → **3** | A: one named artifact (`reports/07-09am.html`), one authority sentence (README line 8), contract with rollback. B: authority stated (`event_data/normalized/`, verified 141 files / 8 modules) and rollback stated, but feedback still splits across two part-reports and there is still **no rendered/HTML session card**. |
| **AI onboarding cost** | 2 → **4** | 4 → **3** | A: Tier 1 is two files to productivity. B: Tier 1 is three entries and two of them do not exist, so the cheap path now fails first. |
| **Overall (mean)** | **3 → 4.00** | **4 → 3.17** | A rounds to **4**, B rounds to **3** |

## Spike measurements — the uniform section block

Every section that publishes spike measurements ships the same seven blocks, in the same order, from the same shared detectors. A section owns its window literals and its SQL slice; it does not own the arithmetic.

### (a) The 7 sections of a `spike_measurements` report

1. **Both happen** — a volume spike AND a structure break together. Detector: cross-day leave-one-out **2.0x** volume (`shared.spike_builder.build_spike_events`), spike↔structure break within **NEAR = 5** minutes, significant leg required. Call it with the window arguments as required keyword arguments: `lo`, `hi`, `pre_roll`, `section_range` (`lo`/`hi`/`pre_roll` have no defaults; `section_range` is the section's own significance denominator and must be passed, even though the signature defaults it to `None`).
2. **Volume spikes** — where volume spikes tend to happen. Same `build_spike_events` clusters, `BOTH ∪ VOL_ONLY`.
3. **Structure changes** — where bull/bear structure changes tend to happen. Same `build_spike_events` clusters, `BOTH ∪ PRICE_ONLY`; the breaks themselves come from `shared/smc_structure.py`.
4. **Trailing LIVE episodes** — trailing-baseline 1-minute episodes. Detector: `shared.spike_recurrence.episodes(..., contiguous=True)` with `SpikeConfig(baseline_minutes=30, spike_ratio=1.3)` and a warm pre-roll (08:00 for the 09:00–10:00 section; only episodes whose peak lands inside the section report). This is the LIVE view and is deliberately NOT the cross-day detector above.
5. **Half-volume** — volume spike, no significant price move. Same `build_spike_events`, class `VOL_ONLY`.
6. **Half-price** — price move, no notable volume spike. Same `build_spike_events`, class `PRICE_ONLY`.
7. **Consumption** — how much of a move survives. `shared/consumption.py` grades: **HELD** < 50 % given back, **PARTIAL** 50–99 %, **FULL** ≥ 100 %, anchored on each leg's own origin extreme.

Sections 1, 2, 3, 5 and 6 are therefore ONE detector (`build_spike_events`) split into classes — not five measurements. Section 4 is a different (trailing) detector, and section 7 is a post-hoc grade applied to the legs, not a detector of its own. A section that reports seven numbers is not running seven scans.

### (b) Adoption procedure for a new section

1. **Measure whether the section already has an equivalent before writing anything.** Grep the section's pipelines for an existing detector; do not build a second one beside it.
2. **Lift to `shared/` rather than copy.** If the measurement is genuinely new, move the arithmetic into `shared/` and leave the section owning only its window literals and SQL slice.
3. **Add a parity test asserting the section's published totals.** The test must pin the exact totals the report prints (event counts by class, trailing-episode count), so a silent detector drift fails CI.

### (b2) Known blocker before reuse — **CLOSED 2026-11-09**

*Historical claim (2026-10-26):* `shared/event_phase.py` hardcodes the 11:00 event — `PhaseWindows`
fixes `flow_hi = 660`, `event_min = 660`, the 10:40–11:00 / post-11:00 windows and all thresholds
normalized against that range — so it must be parameterised before any other section reuses it.

**That is no longer true.** Measured 2026-11-09:

- `shared/event_phase.py:42-57` — `PhaseWindows` dataclass: the windows are data, not literals.
- `:107-108` — `decompose(bars, cfg=PhaseConfig(), windows=DEFAULT_WINDOWS)`.
- `:192-197` — human-readable labels are derived from `windows`, so a shifted clock relabels itself.
- `09-10am_open/tools/phase_decompose.py:44,49` — a sibling section already passes a shifted window.
- `shared/tests/test_event_phase.py:86-90` — asserts `decompose(bars) == decompose(bars, windows=PhaseWindows())` deep-equal.

**Residual work, and it is not the clock:** (i) `windows=DEFAULT_WINDOWS` is a *default*, which
violates hard rule (d)1 below — a policy one-liner, not a refactor; (ii) `PhaseConfig`'s thresholds
(`noise_frac`, `priming_min_frac`, `post_min_frac`, `spike_min_frac`, `min_pre_range_pts`) are still
calibrated against pre-11:00 ranges and the output stamps itself `"status": "unvalidated"` (`:265`).
Shifting the clock without re-validating those yields a right-shaped, wrong-calibration number.

**Rule:** a stale blocker in a live document is a trap — the next worker "fixes" working code. When
this section is corrected, correct it *here*, in place, with the evidence.

### (c) Shared measurements now available to every section

- `shared.spike_recurrence.episodes(...)` — trailing-baseline 1-minute episodes (`contiguous=True`).
- `shared.spike_builder.build_spike_events(...)` — cross-day LOO spike/break/leg/cluster/consumption builder.
- `shared.consumption` — HELD / PARTIAL / FULL grades and the calibrated thresholds.
- A numeric-summary helper (count / mean / median / min / max) currently lives in `09-10am_open/render_parts/report_parts_v2/common.py` (`numeric_summary` / `stats`). It is a **candidate for a shared home but is NOT moved in this task** — noted explicitly so the next section does not copy it a third time.

Two more things every section must share, because a report is only comparable if its inputs are: the SMC-calibrated instruments in `shared/smc_events.py` (`MIN_LEG_BARS`, `LEG_RANGE_FRAC`) and the population source `shared.population.usable_sessions` — every section must use the same population rule.

### (d) Two hard rules that came out of adopting this in 09-10am

1. **Every `shared/` module takes its window as a REQUIRED keyword argument — no defaults.**
   A default clock is how one section silently measures another section's hour. `lo`, `hi` and
   `pre_roll` in `build_spike_events` have no defaults on purpose; a missing window must raise
   `TypeError`, not fall back to 09:00. (`shared/event_phase.py` is the remaining counter-example:
   its `windows=DEFAULT_WINDOWS` default is the thing still to remove — see (b2).)
2. **A parse-vs-recompute check returns `n/a`, never `True`, on zero parsed rows.** An empty
   comparison passes vacuously and reports a fake green. Assert `parsed > 0` before claiming
   a match. (Caught in `09-10am_open/chart/render_report_html.py` when a retired table left
   the parser with 0 rows and the gate still said "matches".)

Both live in `09-10am_open/docs/INVENTORY.md` under **Verification**, with the commands that
enforce them (`python tools/check_doc_claims.py --live` must print 0 failed).

---

# Part II — THE ADOPTION BLUEPRINT (live)

**Proven on:** `10-11am_open`, 2026-11-09, phases 0 and 1 executed end-to-end at zero model cost.
**Scope of this part:** what to do, in what order, with what gate, and the pre-answered questions.
**Do not re-litigate anything in §B, §B1 or §B2 — those are the result of measurement, not opinion.**
(Part I §(b2), lowercase, is the *spike-block* blocker and is a different thing.)

## A. The five phases, in order, with the gate that ends each

Each phase is one dispatched agent run. Each ends with a **mechanical gate**, never a judgement
call, and the coordinator re-runs the gate itself before accepting.

| # | Phase | Deliverable | Gate (must pass literally) | Forbidden in this phase |
|---|---|---|---|---|
| **0** | **Evaluation** (read-only) | `docs/PHASE0_LOCAL_TOOL_AUDIT.md` — every tool's purpose, observed `--help`, inputs, artifact paths + top-level JSON keys, reachability from the runner, status (LIVE / ORPHAN / SUPERSEDED / UNCLEAR); plus a per-item audit of every planning `.md` | runner `--check` exits 0 **and** `git status -- <section>/*.py` = **0** **and** every status row carries `file:line` | editing any `.py`; moving files; writing under `findings/`; deleting a planning doc |
| **1** | **Code verdicts** (read-only) | `docs/PHASE1_TOOL_VERDICTS.md` — 9-criterion scorecard, one verdict per tool, duplication map, **target tree**, full path→path mapping, ordered migration steps each with a parity gate | report ≥200 lines, ≥N verdict headings, ≥60 scored cells, `--check` exit 0, `.py` diff = 0, `shared/` diff = 0 | implementing anything; creating the target directories; touching `shared/` |
| **2** | **Baseline, population, moves** | recorded `fp()` fingerprints (step 0), population fix, `git mv` into `tools/` **in the same commit as the runner path edit** | `--check` exit 0 **and** every pre-move fingerprint reproduced **and** `sessions == 17` | moving a file without editing `run_section.py` STAGES in the same commit |
| **3** | **Verdict execution** | REPLACE / MODERNISE / ABSORB changes, one tool per commit | per-session counts identical (e.g. 17 records / 67 legs); only the itemised bug delta permitted | changing a threshold while refactoring; bundling two verdicts in one commit |
| **4** | **LIFT to `shared/`** | new `shared/<module>.py` with required-kwarg signatures + its own test | the **other** section pinned first: its `--check` exit 0 and its totals identical after the move | editing `shared/` before the other consumer is pinned |
| **5** | **One entrypoint + atomic docs** | runner owns every stage; root orchestrator repointed; `README.md`, `docs/FEATURE_MATRIX.md`, `SECTION_HANDOFF.md`, `KNOWN_ISSUES.md`; planning `.md` moved into `docs/` | `--check` covers every stage; every doc link resolves; `ls <section>/*.py` shows only `run_section.py`; nothing deleted | splitting the doc pass across commits (leaves dangling links) |

**Phase 0 is not optional and not shortcut-able.** Both times it was skipped, the next step measured
the wrong thing: the 09-10am migration "fixed" docs that were already correct, and this section's
`--check` was believed green while six of its nine tools had no coverage at all.

## B. The pre-answered questions (stop debating these)

| Question that gets re-argued | The answer, measured |
|---|---|
| **"Is this tool production-ready?"** | Score R1–R9 (§B1). **KEEP is forbidden with any FAIL on R1, R2, R3, R4, R7 or R8.** In 10-11am: **0 of 9** qualified — the honest ceiling was MODERNISE/ABSORB. "It works" is not a criterion. |
| **"Do we delete the old plans?"** | Enumerate every item; **delete only if EVERY actionable item is proven DONE**. Anything partial or unprovable → keep. Duplicates → `.retired/`, never delete. Out of 8 artifacts audited, 0 qualified for deletion and 1 exact duplicate was retired. A "deleted nothing" result is a finding, not a failure. |
| **"This plan item is still open — is it work?"** | Check *why* it is open. A **`≥30 sessions` gate with a 17-session population is BLOCKED-ON-DATA, not TODO.** Relabel it and retire the doc; otherwise it sits "open" forever and the same conversation repeats next section. |
| **"Should the local tool absorb the shared one, or the reverse?"** | If a `shared/` module already **performs the same task** → **REPLACE**, and port only the still-valid parameters, each with its value and a reason. If nothing equivalent exists → **LIFT the arithmetic into `shared/`**; the section keeps its window literals and its SQL slice. **Never a third copy.** |
| **"Local tool has the same name as a shared concept — merge it?"** | Read the runner's docstring first. `event_phase_classifier` is a **LEG** detector; `shared/start_of_hour`/`event_phase` are **ANCHOR** detectors. Same domain, different measurement — merging them destroys one of the two questions. |
| **"Can this number go in the report?"** | Only with numerator **and** denominator **and** the canonical 17-session population. A 14-session artifact (`late_hour` 2026-11-09) and a `{13, 1}` "cohort" are not publishable; a 1-session cohort cannot carry a median (gate: cohort ≥ 5). |
| **"The section has a wrapper script — fine?"** | **No.** One entrypoint. `run_section.py` (or `scan_*.py`) is the only way in; a root orchestrator must dispatch *it*, not an inner tool. 10-11am was dispatching `context/late_hour_cli.py` from `orchestrator/run_reports.py:66` and nobody noticed — the exact defect 09-10am's wrapper was retired for. |
| **"Is a `shared/` module safe to reuse?"** | Only with **required** window kwargs and no defaults. A default clock is how one section silently measures another's hour. |
| **"The parse-vs-recompute gate is green."** | Was it green on zero rows? It must return **`n/a`** on an empty parse — a vacuous pass is a fake green. |
| **"The artifact is unchanged, so the refactor is safe."** | Unchanged *bytes* is the wrong test: `generated_utc` / `generated_at_utc` / `database` differ every run. Use the `fp()` body hash in §C1. |

## B1. The production-readiness scorecard (R1–R9) — copy it, do not improvise it

| # | Criterion |
|---|---|
| R1 | Population comes from `shared/population.py`; no date literals driving the sweep |
| R2 | Window/clock is a parameter (CLI flag or required kwarg), never hardcoded in the body |
| R3 | Every rate it emits carries numerator AND denominator |
| R4 | Module has `argparse` + `main()` + `if __name__ == "__main__"` guard; nothing executes at import |
| R5 | Writes a stable JSON artifact (documented path, stable schema — not stdout-only) |
| R6 | Reachable from the section runner's STAGES (or a stated reason it stays standalone) |
| R7 | Does not depend on a hand-edited report; evidence is regenerable |
| R8 | Empty/insufficient data is explicit (`INSUFFICIENT_DATA` / `UNSCALABLE`), never a vacuous green |
| R9 | Docstring states window + population + authority in one place |

**KEEP gate:** no FAIL permitted on R1, R2, R3, R4, R7, R8. (`NA` is legal only where the criterion
cannot apply — e.g. a pure library has no CLI.)

## B2. The verdict taxonomy — exactly one per tool

| Verdict | Meaning | Required evidence |
|---|---|---|
| **KEEP** | production-ready; only wiring/docs missing | scorecard with no gated FAIL |
| **MODERNISE** | right tool, stale internals (hardcoded dates, import-time execution, missing denominator) | the exact edits, each with `file:line`, ordered |
| **ABSORB** | modernise **after** adopting shared primitives; keeps its own calibrated thresholds + window | which primitives, and which thresholds stay section-owned and why |
| **REPLACE** | a shared module already performs the task | **parameter-porting table**: parameter → current value → still valid? → destination; plus the shared function that replaces the body |
| **LIFT** | no shared equivalent; the arithmetic moves to `shared/` | proposed module + function, with windows as **required** kwargs; what stays in the section |
| **RETIRE** | superseded / orphan / scratch; no production path | what replaces it, or "nothing — it was scratch" |
| **BLOCK** | undecidable until the population fix or a data gate opens | the gate named exactly (`cohort ≥ 5`) and what changes when it opens |

## C. Two mechanical tricks that stop false greens

### C1. The parity fingerprint (`fp`)

`generated_utc` / `generated_at_utc` / `database` / `source` change on every run, so a raw
`sha256` of an artifact is not a gate. Hash the *body*, stripping those keys:

```bash
P="E:/1TradingApp/.venv/Scripts/python.exe"
fp() { "$P" -c "import json,sys,hashlib
d=json.load(open(sys.argv[1]))
def s(o):
    if isinstance(o,dict): return {k:s(v) for k,v in sorted(o.items()) if k not in {'generated_utc','generated_at_utc','database','db','source'}}
    if isinstance(o,list): return [s(x) for x in o]
    return o
print(hashlib.sha256(json.dumps(s(d),sort_keys=True).encode()).hexdigest()[:16])" "$1"; }
```

Record `fp` for every artifact **before** the first move, and require it unchanged after every
refactor that must move no number.

### C2. Path-scoped dirty-file gates

```bash
git status --porcelain -- "TradingTools/miniend/scripts/<section>/*.py" | wc -l   # 0
```

A **repo-wide** `'*.py'` gate always fails: `09-10am_open/chart/render_report_html.py` and
`09-10am_open/render_parts/report_parts_v2/c1_scope.py` carry permanent uncommitted edits.
A gate that cannot pass is a gate nobody reads.

## D. Dispatch recipe (the coordinator's part)

1. **Brief shape:** `Task:` one line · `Read first:` ≤4 files (never the whole skill library) ·
   `Do:` numbered phases · `Acceptance:` the exact commands the worker must run and quote ·
   `Scope:` `read-only` or `may edit <paths>`.
2. **Write the brief to a file**, then pass it as `"$(cat <path>)"`. Multi-KB inline quoting through
   bash is where dispatches die.
3. **Forbid the harness:** every brief carries *"do NOT touch `opencode.json`, `opencode files/`, or
   `.opencode/team/*.md` — config is off-limits"*. The supervisor will otherwise "improve" the
   opencode config mid-task.
4. **State the known-stale docs by name** and forbid acting on them. A live document containing an
   obsolete blocker is an instruction to break working code.
5. **Pass known defects as GIVEN** ("do not spend steps re-proving X; instead say how your verdict
   changes when X is fixed"). Re-measurement is the most expensive failure mode.
6. **Free roster is fine for read-only phases**; a paid non-logging model is required before
   proprietary logic is rewritten. `orcarouter/*` is credit-gated — check before planning on it.
7. **Verify at L3 yourself** on the REVIEW: re-run the gate, `git diff --stat`, read back the
   artifact. Exit code 0 is not completion — a supervisor that hits its step cap exits 0 text-only.

## E. Section status (the scoreboard this blueprint is judged by)

| Section | Score (mean) | Blueprint phase | Open blockers |
|---|---|---|---|
| `07-09am_open` | **4.00** | adopted (pre-blueprint) | duplicate `prediction_protocol/` copy-sets; code inside `docs/Tutorials/` |
| `09-10am_open` | **3.17** | adopted, regressed on docs | README points at `plan.md` / `IMPLEMENTATION_PLAN.md` / `docs/retired_2026-10-26/` — **all absent**; `SECTION_HANDOFF.md` absent from `docs/`; `render_parts/report_parts/` empty stub; `__pycache__` tracked |
| `10-11am_open` | not yet scored | **phase 0–1 complete (2026-11-09)** — verdicts done, nothing moved | `context/late_hour_cli.py:27-28` 14-session population; `event_phase_classifier.py:183` negative `range_pts` (live artifact ships `-0.25`); two entrypoints (`orchestrator/run_reports.py:66`); missing `README.md` + `docs/FEATURE_MATRIX.md` |
| `11-12am_open` | not audited | untouched | — |

**10-11am verdict census (phase 1, measured):** ABSORB 3 · MODERNISE 1 · REPLACE 1 · LIFT 1 ·
RETIRE 2 · BLOCK 1 · **KEEP 0**. Every one of its nine tools failed at least one gated criterion —
which is what "partially completed, not production-ready" looks like when it is measured instead of
described.

## F. What this blueprint does NOT decide

- Which anchor minute a section's phase grammar uses. That is a **scope** question, not a code
  question — if the anchor is the next section's boundary, the metric belongs to the next section.
- Whether a section earns an HTML session card. Optional; not a prerequisite for adoption.
- Whether to spend money on the model. See D6.

## G. Canonical section structure — what every `miniend/scripts/<window>_open/` section looks like

**One entrypoint, layered outputs, authority first.** Every adopted section shares the same tree.
The only variation is what lives under `pipelines/`/`renderers/` (the tools that exist) and whether
`findings/` exists (only if a spike report is approved). Nothing else differs.

```
<window>_open/
├── run_section.py              # THE only entrypoint. STAGES map + REPORT_EVIDENCE pairs.
│                                # Flags: --date | --only <stage> | --reports-only | --check
├── README.md                   # READ THIS FIRST. One-command run, status, layout, rules.
├── Events_i_see.md             # User observations — AUTHORITATIVE, stays at root, never in docs/
├── FUTURE_UPDATES.md           # Open items + checkpoint register, stays at root
├── <window>_events.md          # GENERATED — never hand-edited (if events stage exists)
├── <window>_moves.md           # GENERATED — never hand-edited (if moves stage exists)
├── docs/
│   ├── EVENT_INVENTORY.md      # Every identifier, window, definition, threshold, owner
│   ├── FEATURE_MATRIX.md       # What exists, shared vs section-locked, borrow list
│   ├── SECTION_HANDOFF.md      # What a new maintainer must not break (traps, defects)
│   ├── KNOWN_ISSUES.md         # Known defects, family-wide log
│   ├── PHASE0_LOCAL_TOOL_AUDIT.md  # Phase 0 audit — read-only record
│   └── PHASE1_TOOL_VERDICTS.md   # Phase 1 verdicts — scorecard, target tree, migration steps
├── pipelines/                  # Stages — measurement + artifact (JSON authority)
│   ├── run_events.py           # (if events stage)
│   └── run_major_moves.py      # (if moves stage)
│   # spike_measurements.py only if D1 approved — standalone, NOT a stage
├── renderers/                  # Markdown half split out of pipelines
│   ├── render_events.py        # (if events stage)
│   └── render_major_moves.py   # (if moves stage)
├── tests/                      # Section tests (test_events.py, etc.)
├── reports/                    # AUTHORITY — JSON, paths must never move
│   ├── event_<name>_events.json
│   └── event_<name>_major_moves.json
└── findings/                   # ONLY if D1 spike report approved — never otherwise
```

**Rules that never change:**

1. **One entrypoint.** `run_section.py` is the only way in. No root orchestrator dispatching inner tools, no second runner, no `orchestrator/run_reports.py --section` calls for this section. A root orchestrator must dispatch `run_section.py`, never an inner tool.
2. **`pipelines/` = stages.** Each stage is measurement + artifact. Stage `main()` writes JSON to `reports/` and Markdown to the section root. No hand-edited inputs.
3. **`renderers/` = output.** The Markdown half of each stage is split into `renderers/render_*.py`. The pipeline writes JSON; the renderer writes `.md`. A renderer must write byte-identical `.md` from the same JSON.
4. **`reports/` = authority.** Normalized per-session JSON is the authority. Markdown is generated output and must never be hand-edited. JSON paths must never move.
5. **`docs/` = contract.** `README.md`, `EVENT_INVENTORY.md`, `FEATURE_MATRIX.md`, `SECTION_HANDOFF.md`, `KNOWN_ISSUES.md` all live under `docs/`. `KNOWN_ISSUES.md` is NOT at the section root (sibling parity).
6. **`Events_i_see.md` and `FUTURE_UPDATES.md` stay at root.** Never moved into `docs/`.
7. **`tests/` at section root.** `test_events.py` lives at `<section>/tests/`, not nested under an old stage folder.
8. **No `.retired/` unless something is actually retired.** If nothing is orphaned/superseded (as in 12-1pm_open), do not create `.retired/`. Retired files get a timestamp prefix (`YYYYMMDD_HHMMSS_<name>`), never deleted.
9. **No `chart/` unless a chart exists.** 12-1pm_open has no chart — no `chart/` folder.
10. **No `event_data/normalized/` unless the section earns it.** Only 09-10am_open has that layout.
11. **`--check` must be able to fail.** Exit 0 must not be dead code. It validates population, per-date measurements, and freshness (report not older than its evidence JSON).
12. **`--date` writes to dated paths.** A single-day run must never overwrite the 17-session artifact. Dated runs redirect to dated output paths.
13. **No shared module gets a default clock.** Every `shared/` function takes its window as a required keyword argument — no defaults.
14. **No published number moves.** Refactors are parity-preserving; fingerprints (`fp()`) before and after must match apart from added keys (`population`, aggregate status).

**What differs between sections (and that's fine):**

- Which stages exist under `pipelines/` (events, moves, late_hour, phase, shapes, length…).
- Whether `findings/` exists (only with an approved spike report).
- Window literals and SQL slice — the section owns these; the arithmetic is shared.
- Calibrated thresholds (SIZE_LADDER, CONSUMED_LADDER, HOLD_MIN, etc.) — section-owned, never lifted to `shared/`.

**Anti-patterns that have caused regressions (do not repeat):**

- A root orchestrator calling an inner tool directly (`orchestrator/run_reports.py:66` calling `context/late_hour_cli.py`) — invisible to the section, broke 10-11am.
- A committed `__pycache__/` at section root — tracked bytecode that drifts from source.
- `render_parts/report_parts/` empty stub — a folder that exists but does nothing.
- `README.md` pointing at `plan.md` / `IMPLEMENTATION_PLAN.md` / `docs/retired_*` that don't exist — dangling links.
- Two near-identical renderer packages (`report_parts/` and `report_parts_main/`) — layering break.
- `--help` on a stage tool with hand-rolled argv — silently triggers a full rescan (the 12-1pm trap).
- `SECTION_HANDOFF.md` absent from `docs/` — a new maintainer has no traps list.
