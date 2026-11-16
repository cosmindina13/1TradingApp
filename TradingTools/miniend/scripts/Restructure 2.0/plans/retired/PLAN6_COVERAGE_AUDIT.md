# PLAN 6 — COVERAGE AUDIT: does the plan set cover everything Restructure 2.0 asks for?

**Status: audit only. Nothing built.**

**Method:** take the spec's own headings (`Restructure 2.0.md`) and map each to the document that
answers it. Any heading with no document is a **gap**. Any document with no heading is **extra**.

---

## 1. The spec's own structure (verbatim)

```
Phase 0 Planing
Phase 1  Scounting
Phase 2  Decision
html step 0 Analasys tool
html step 1 Analasys tool design
Varian 1
Varian 2
Revision
```

---

## 2. Coverage map

| spec heading | covered by | verdict |
|---|---|---|
| **Phase 0 Planning** | `FINAL_PLAN_1-230pm_SECTION.md` | ✅ **planned** — 10-step build, Q1–Q4 question, 12 contested options |
| **Phase 1 Scouting** | `PHASE1b_FLATTEN_FIRST_PLAN.md` + `PHASE1_IMPLEMENTATION_PLAN.md` | ✅ **planned** — 285→43 shapes→~11 tables; DB + adapter template |
| **Phase 2 Decision** | `EVALUATION_MATRIX.md` | ✅ **decided** — 5 proposals, global layer YES 5/5, separate DB agreed |
| **html step 0 — analysis tool** | `PLAN1_CHART_RENDERING.md` | ✅ **planned** — payload, layers, on-demand days |
| **html step 1 — tool design** | `PLAN2` + `PLAN3_REVISION` + `PLAN4` | ✅ **planned** — market stack, lines, roles, measure, templates, state |
| **Varian 1** (all sections, one window) | `PLAN5_VARIANT1_ALL_SECTIONS.md` | ✅ **planned** — stacked panes, shared x, budget strategy |
| **Varian 2** (one section × many days) | `PLAN2` + `PLAN4` | ✅ **planned** — days stacked, lines, measurement |
| **Revision** | this document + `PLAN4` §6 | ✅ **answered** — build-time, not planning-time |

**Result: 8 of 8 headings have a document.**

---

## 3. The four questions the spec asks in Phase 1 — are they answered?

| spec question | answer | where |
|---|---|---|
| does testing scale when a day is added? | yes if the population comes from the store, not a constant; **0 file edits** is the gate | `PHASE1b` §6 |
| is there a second storage layer all sections share? | **yes — `global_processed.duckdb`** (user's decision: a new DB, not `replaydata.duckdb`) | `PLAN4`, `PHASE1_IMPLEMENTATION` |
| should JSONs be unified per tool? | **flatten first** (285→43), then ~11 tables — not 285 tables | `PHASE1b` |
| one DB or many? | **one new DB** + the existing raw store; measured: 50 dates = 56,355 rows, trivial | `PHASE1b` §5 |

---

## 4. The four hard parts the spec demands — are they solved?

The spec asks specifically about: *(a) vertical lines across graphs · (b) measuring between lines ·
(c) front end knowing which days are on screen · (d) persisting/reloading line templates ·
(e) front end ↔ file ↔ agent read-back · (f) scaling to many tools without one giant file.*

| | solved by | difficulty |
|---|---|---|
| (a) lines across graphs | official `lwc-plugin-vertical-line` + `timeChanged()` → `setTime()` on all panes | **LOW** |
| (b) measuring between lines | `b - a` on the clock axis — the x axis **is** time; row count = duration | **TRIVIAL** |
| (c) which days are on screen | `state.days` — the user's own tag idea; no DOM inference | **TRIVIAL** |
| (d) template persistence | one JSON schema = state minus `measurements` plus `name` | **LOW** |
| (e) read-back | export `state.json` now; server later — **same file either way** | **LOW** |
| (f) many tools, no giant file | layer/tool registry: one file per tool + one registry line | **LOW** |

**All six solved. Four are LOW or TRIVIAL. None is a research problem.**

---

## 5. What is genuinely NOT covered (and was deliberately deferred)

The user's call: *these are not important, I'll settle them when we build it.* Recorded here so the
audit is honest, not because they block planning.

| item | why deferred | risk if forgotten |
|---|---|---|
| can a page write a file in the Hermes preview? | one-hour test, build-time | **could force the server to day one** |
| what is "the peak"? (tick / volume / cvd / price) | a definition, not a design | tool answers a question not asked |
| how do you test a canvas? | `payload.json` diff proposed | no gate = no regression safety |
| 1-min vs 15-sec snap | `bars_15sec` exists (360/date) | silently discards half the data |
| schema `/2` migration | one loader, in-memory upgrade | old templates stop loading |
| undo after a drag | the template *is* the undo | silent measurement change |
| ragged/partial days | rollover days have 300 bars | shared domain breaks |
| section-scoped vs global templates | only matters at section #2 | a wrong default |
| 50-date payload cliff | ~315 KB > 250 KB | the blob returns, later |
| reverse channel (agent → page) | undesigned | "back and forth" is one-way |

---

## 6. Is the planning phase complete?

### YES — for everything the spec names.

| check | result |
|---|---|
| every spec heading has a document | ✅ 8/8 |
| every Phase 1 question has a measured answer | ✅ 4/4 |
| every hard part (a)–(f) has a solution | ✅ 6/6 |
| every feature the user named has a plan | ✅ 11/11 |
| the technology is decided, not debated | ✅ market-first, official plugin |
| the data layer is decided | ✅ flatten → one new DB → ~11 tables |
| the section plan is written | ✅ `1-230pm_open`, 10 steps |
| the open items are recorded, not lost | ✅ `PLAN4` §6 |

### What "complete" does NOT mean

**Planning is complete. Nothing is built.** The plan set is a set of *decisions and gates*, and every
one of them has an acceptance command — which is the point. When building starts, each step either
passes its gate or the plan was wrong, and that is a cheap way to find out.

### The three things that must happen before code, in order

1. **the file-write test** (one hour) — it is the only item that can change the *design* rather than
   fill in a detail. If downloads are blocked in the preview, the server moves to day one.
2. **the flatten fingerprint** on the 09-10am families (177 files) — if it round-trips, the whole DB
   approach is proven on the worst case.
3. **pick the section's question** (Q1–Q4, all four falsifiers already run) — Q1 has the strongest
   measured signal (71% continuation); Q2 is measurably empty and should not be picked.

**After those three, every remaining step is mechanical and gated.**

---

## 7. Document map (which file answers what)

| file | answers |
|---|---|
| `Restructure 2.0.md` | the spec (source of truth) |
| `EVALUATION_MATRIX.md` | Phase 2 — 5 proposals compared |
| `PHASE1b_FLATTEN_FIRST_PLAN.md` | Phase 1 — flatten 285→43 shapes |
| `PHASE1_IMPLEMENTATION_PLAN.md` | Phase 1 — the DB, the adapter template |
| `FINAL_PLAN_Phase0_Phase1.md` | Phase 0 + 1 combined |
| `FINAL_PLAN_1-230pm_SECTION.md` | **Phase 0** — build the section |
| `SECTION_1230_PLANNING_INPUTS.md` | Phase 0 — disagreements + inputs |
| `PLAN1_CHART_RENDERING.md` | html step 0 — charts, payload, layers |
| `PLAN2_ANALYSIS_TOOL_LINES.md` | html step 1 — lines/roles/templates *(partly superseded)* |
| `PLAN3_TECHNOLOGY_AND_STATE.md` | technology/state *(superseded in part)* |
| `PLAN3_REVISION_MARKET_FIRST.md` | vendor evidence |
| `PLAN4_AGREED_AND_GAPS.md` | **the agreed decisions** + gaps |
| `PLAN5_VARIANT1_ALL_SECTIONS.md` | **Varian 1** |
| `PLAN6_COVERAGE_AUDIT.md` | this document |