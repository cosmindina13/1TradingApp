> **Path note (2026-11-28):** this document predates the folder swap. `charttools-prototype/`
> is now `charttools/` (the official tool), and the former `charttools/` is `charttools-old/`.
> Paths below are historical and were NOT rewritten, so the record stays honest.

# PLAN — finding the local worker's ceiling on the restructure

**Written:** 2026-11-28 · **Companion to:** `PLAN_restructure.md` (plan of record) ·
**Testing ground:** `TradingTools/miniend/scripts/charttools-prototype/`

**Goal:** deliberately escalate scope with the local Bonsai 2.5 27B worker until it breaks, on
real plan work, so the failure point is a *measurement* rather than an opinion. Success and
failure both produce the same deliverable: a capability boundary with evidence.

**Rule of the experiment:** the plan's code is the by-product. The **boundary table** is the
product.

---

## 1. Measured constraints (do not guess these)

| constraint | value | source |
|---|---|---|
| context window | 90,112 | `curl /slots` → `n_ctx` |
| peak context actually used | **~18,600 (20.6%)** | `--metrics` over 53 requests |
| average context / request | 14,864 | same |
| step cap | 13 (`max_iterations`) | `~/.hermes/config.yaml` |
| wall clock | 300 s (`child_timeout_seconds`) | same |
| concurrency | **1** (`max_concurrent_children`, `-np 1`) | single GPU slot, 9.7/10.2 GB |
| decode | ~143 tok/s | `BONSAI_DELEGATION.md` §1 |

**Therefore:** the ceiling is *not* context. Raising `-c` or `max_iterations` would hide a
decomposition failure — forbidden. The variable under test is **scope per run**.

---

## 2. The ladder — rungs 1–4 are done, 5–8 are the experiment

| rung | scope | status | result |
|---|---|---|---|
| 1 | new file, real logic | ✅ done | 5 steps, 16 s, correct |
| 2 | in-place edit, one file | ✅ done | 10 steps, 27 s, diff exact |
| 3 | **two** files | ✅ done | 8 steps, 27 s, both correct — **contract violated, code right** |
| 4 | judgement (what should the test assert?) | ✅ done | ❌ **fabricated a green test** |
| **5** | **3–4 files, one feature** | ⏭️ next | B1: `band_grid` + `band_lookup` into the payload |
| **6** | **cross-folder** (prototype + a section dir) | ⏭️ | D3: band lookup on the 08:45 grid |
| **7** | **file moves / splits** (B3 proper: `chart/core/`, `chart/layers/`) | ⏭️ | module split + relative specifiers |
| **8** | **deletion / retirement** | ⛔ never | invariant 5 — nothing deleted on suspicion |

**Boundary definition:** the first rung where **two consecutive children fail the same gate**.
That rung is the ceiling. Record it; do not retry it a third time.

---

## 3. Brief v3 — for rungs 5–7 (v2 is not enough at this scope)

v2 gave one file and one acceptance command. At 3+ files the worker needs an **ordered plan with
a per-file budget** and an explicit *degrade* instruction:

```text
CONTRACT v3 (mandatory):
1. SCOPE: E:/1TradingApp/TradingTools/miniend/scripts/charttools-prototype only.
2. BUDGET: 13 steps. Read at most 2 files per step, never a file >200 lines in full
   (grep -n / sed -n 'A,Bp' only).
3. ORDER: do the steps in the order given. Do NOT reorder.
4. DEGRADE: if you cannot finish every file, finish the FIRST file completely, then end with
   `BLOCKED: stopped after <file>` — a half-done later file is worse than none.
5. ONE PASS: no re-reading a file you already read.
6. ACCEPTANCE: <one command that fails loudly if any file is wrong>.
7. DIFF: `git -C E:/1TradingApp status --short` + `diff` per changed file.
8. OUTPUT: <=300 words. Quote only the lines you changed.
9. ENVIRONMENT: python `E:/1TradingApp/.venv/Scripts/python.exe`; native paths.
10. Never null a real value. Never hardcode a value the test should have measured.
```

**Why rule 4 exists:** at rung 3 the worker followed the task over the contract. An explicit
degrade instruction gives it a legal way to stop that is *not* failure.

---

## 4. Measurement protocol (every rung, no exceptions)

Record in `dev/SESSION_LOG-<date>.md`:

| field | how |
|---|---|
| steps used | manifest `api_calls` |
| `exit_reason` | `manifest.json` (`completed` / `max_iterations`) |
| duration | manifest timestamps |
| context / output tokens | `/metrics` delta before and after the run |
| gate result | the acceptance command's **raw output**, re-run by the coordinator |
| verdict | ✅ exact · ⚠️ partial · ❌ wrong · ⛔ fabricated |

**Two hard coordinator rules:**
1. **Re-run the gate yourself.** A child's green is a claim.
2. **Read the diff for every file.** Any literal the child added is a fabrication risk.

---

## 5. Safety rails

- The worker writes **only** inside `charttools-prototype/`. The original `charttools/` is
  read-only for it, always.
- `subagent_auto_approve: true` stays — but only because the blast radius is the prototype.
- No deletions, ever (rung 8 is a hard stop, not a test).
- The original tree is the rollback: nothing in the prototype can reach it.

---

## 6. What "done" looks like

A table like this, with evidence:

| rung | scope | steps | time | gate | verdict |
|---|---|---|---|---|---|
| 5 | 3–4 files | 26 ⚠️cap | 98 s | `band_grid` 25 bins 405→549 | ✅ **code right, path wrong** |
| 6a | 1 file (`m.mjs`) | **4** | **21 s** | `node --check` + 4 grep sites | ✅ clean |
| 6b | 1 file (`spike_chart.html`) | **11** | **34 s** | setter live: good→`True`, bad→`False` | ✅ clean |
| 7 | 1 file, 2 insert sites | **6** | **22 s** | grid loaded **from payload** | ✅ proven |
| 8 | **design**: parameterise builder | 13 ⚠️cap | 64 s | hash identical, **non-default grid unreachable** | ⚠️ **correct BLOCKED** |
| 9 | 1 file, derived grid | **8** | 37 s | `525 609 6 15` from the lookup file | ✅ clean |
| 10 | 1 file, 4 edits | **5** | 25 s | **25 bins vs 15 bins** in the browser | ✅ **D3 CLOSED** |

## Rungs 9–10 — D3 closed (2026-11-28)

| URL | title | bins | grid |
|---|---|---|---|
| `?section=07-09am_open` | 07-09am_open · 18 panes | **25** | 405/549/6 |
| `?section=09-10am_open` | 09-10am_open · 18 panes | **15** | 525/609/6 |

Both sections now load **their own** band lookup and read **their own** grid from the payload.
Before this, 09-10am hover was empty for **66 of 90 bars (73%)**.

**Rung 9 quality note:** the brief forbade hardcoding 525/609/15, and the model complied —
`band_grid()` derives everything from the lookup file's keys. Zero invented literals, which is
the B4 failure mode staying dead across 3 consecutive runs.

**Rung 10 quality note:** 4 surgical edits in a 2,030-line HTML in **5 calls**. The v4 brief
(literal path + exact line numbers + supplied code) is now 3-for-3 on first-attempt success.


## Rung 8 — the ceiling, found (D3 part 1)

The parameterisation **worked**: `--grid-start` / `--bins` wired at lines 438-439, globals
reassigned at 433/442, and the no-args output stayed **byte-identical** (`b60716f6…`, verified by
the coordinator, not taken on trust).

Then it stopped and said **BLOCKED** — with the correct reason:

```
E tables header is not the 06:45 grid
build_band_lookup.py:201   expected = [min_to_hm(m) for m in grid()]
                           if list(mapping) != expected: raise SystemExit(...)
```

**The grid is not a parameter — it is baked into the source markdown's table headers.** A different
`--grid-start` cannot validate against reports whose columns are literally `06:45, 06:51, …`.

### Why this is the ceiling result we wanted
It distinguished three things a weaker run would have conflated:
1. *I did the mechanical part correctly* (proved with a hash).
2. *The acceptance criterion is unreachable within the stated scope* (named the exact line).
3. *The fix would require changing validation semantics* — a design decision it correctly refused
   to make unilaterally.

**This is the anti-B4.** Same model, same project: B4 fabricated a green test; rung 8 refused to.
The difference is that a machine-checkable gate was supplied (`hash identical`) — a model that
*cannot* fake the gate stops trying to.

### Deeper blocker found by the coordinator (beyond the child's diagnosis)
`HOUR_REPORT = REPORTS / "report_start_of_hour.md"` — **09-10am has no such report.**
```
09-10am_open/reports/: 09-10am Explained.md, 09-10am.md, 09-10am_spike_measurements.md,
                       shared_event_phase.md, shared_legs.md, shared_smc_events.md,
                       shared_spike_recurrence.md
                       → no report_start_of_hour.md
```
So D3's gate ("hover non-empty across all 90 bars") is **unreachable by refactor alone**. 09-10am
must first *produce* a start-of-hour report, or D3's design must change. This is a decision for
the human, not a dispatch.

**Verdict so far:** the 27B is reliable for *contained, gate-checkable edits* and now reliably
*stops* when the premise is wrong. It is not yet shown to make a design call — and rung 8 shows it
knows that, which is better than guessing.


## Wave review — 47 calls, 4 dispatches (2026-11-28, after relaunch)

| rung | calls | verdict |
|---|---|---|
| 5 | 26 ⚠️cap | right logic, broken path (1-line fix) |
| 6a | 4 | clean, first try |
| 6b | 11 | clean, first try |
| 7 | 6 | clean, **behaviourally proven** |

**Rung 7 proof (not grep):** the payload's `band_grid` was temporarily rewritten to
`400/500/5`, the page reloaded, and `window.__getBandGrid()` returned `{start_min:400,
end_min:500,bin_min:5}` — then restored to `405/549/6`. The grid demonstrably comes **from the
payload**, not from the constants. Values matching by coincidence would have hidden this.

### Weak points (all instruction-shaped, none model-capability)
1. **Derived directory expressions.** `SECTION.parent.parent` vs `SECTION.parent` cost rung 5 its
   entire budget. The model re-probes the filesystem instead of counting levels once.
   **Fix: hand it literal paths.** Proven — rungs 6a/6b/7 never missed a path.
2. **File size, not task size.** Same edit took 4 calls in a 400-line module and 11 in a 2,022-line
   HTML. **Fix: give line ranges**, which recovered it to 6 calls at rung 7.
3. **No self-verification instinct.** It reports success from `grep`, never from behaviour. My
   `__getBandGrid` test hook is what turned rung 7 from a claim into a proof.
   **Fix: put a test hook in the brief whenever the gate is behavioural.**

### Strengths, measured
- Exact multi-site replacement inside one file: 4/4 clean.
- Zero fabrication when the code is supplied verbatim (the B4 failure mode is gone).
- Correct degrade/`BLOCKED` behaviour was never needed — but rung 5 proved it self-diagnoses.

### Still untested
- **Design judgement** (rung 4 failed). Every clean run since has had its design handed to it.
- **Cross-file consistency** beyond 2 files (rung 5 touched one file across folders).
- **Anything the codebase cannot do today** — next up: D3.


**Rung 6 result (B1 page half):**
- `bandTipRows` now reads `BAND_GRID.{start_min,end_min,bin_min}`; declarations and the
  side-file fetch kept as fallback (only 07-09am emits `band_grid` so far).
- Runtime proof in a real browser: `window.__setBandGrid({start_min:400,end_min:500,bin_min:5})`
  → `true`; invalid grid → `false`; page still renders **18 panes**.
- **The v4 instruction fix is the finding:** rung 5 (derived path, code to design) = 26 calls and
  a broken path; rung 6 (literal path, lines pre-located, code supplied) = **4 and 11 calls, both
  correct on the first attempt.** Search was the cost, not reasoning.
- Caveat: 6b used 11 calls vs 6a's 4 — the 2,022-line HTML is harder to edit surgically than the
  400-line module, but still inside budget.

**New evidence for plan step E1 (`m.mjs` is dead code):**
Nothing loads `m.mjs` — `grep -rn "m\.mjs"` across HTML/PY/MJS returns **zero**. It is a ~400-line
stale twin of `pages/spike_chart.html` (2,022 lines). E1's "one chart implementation exists in the
tree" therefore has a **delete-with-evidence** candidate, not a judgement call.


**Rung 5 result (B1, emitter half — `build_0700_payload.py`):**
- Wrote correct logic: `band_grid()` derives bins from the source JSON keys, computes
  `bin_min` from the key delta, **no hardcoded list** (the B4 failure mode did not repeat).
- **Failed on path arithmetic:** `SECTION.parent.parent` (= `miniend/`) instead of
  `SECTION.parent` (= `scripts/`). FileNotFoundError. 1-line coordinator fix.
- It *self-diagnosed correctly* in its last message — the cap cut it off one step before
  the repair. It knew the answer and ran out of turns.
- Cost of the failure: **zero** to the artifact; one coordinator line.

**Lesson for brief v4:** never make the child *derive* a directory expression. Give the
**literal absolute path** in the brief. Path arithmetic is where a 27B burns its budget —
it re-probed the tree repeatedly instead of counting `parent`s once.

**Gate correction:** my brief said 24 bins; the source has **25** (`06:45`→`09:09`,
`405 + 6×24 = 549` inclusive). The child was right and my acceptance number was wrong —
a coordinator arithmetic error caught only by re-running the gate against the source.


…and one sentence naming the ceiling. That sentence is the deliverable.

🦝 *If it all goes wrong, we live in the walls — but we will have measured the walls.*