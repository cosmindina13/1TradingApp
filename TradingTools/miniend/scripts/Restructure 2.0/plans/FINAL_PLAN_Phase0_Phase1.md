# Restructure 2.0 — FINAL PLAN: Phase 0 + Phase 1

**Scope of this document:** the two cheapest, most concrete phases — building the 1-2:30pm
section (Phase 0) and the scouting that decides the global data layer (Phase 1). Everything about
the HTML tool (Variant 1/2, lines, measurement) is **out of scope here** and is explicitly deferred.

**Why these two can be closed now:** they are the only parts with hard, checkable acceptance
commands, and they do not depend on any unresolved design question. The HTML tool does — its
mechanism was only settled by measurement tonight, and it is a separate decision.

---

## 1. Were Phase 0 and Phase 1 combined into one section?

**No. Not by anyone.** Measured across the five proposals:

| proposal | §4 phases | Phase 0 (build section) | Phase 1 (scouting) | combined? |
|---|---|---|---|---|
| A · deepseek | 7 phases | Phase 1 | Phases 2–3 | ❌ separate |
| B · glm | 5 phases | **Phase 3** (late) | Phases 1–2 | ❌ separate, and reversed |
| C · big-pickle | 7 phases | **Phase 2** | Phase 1 | ❌ separate, and reversed |
| D · iceman | — | `_TBD_` | `_TBD_` | ❌ nothing |
| E · ernie | 8 phases | Phase 0 | Phases 1–2 | ❌ separate |

Nobody combined them. And the reason is that they are **not the same kind of work**: Phase 0 is
*build* (code, a directory, tests), Phase 1 is *decide* (a scouting question with a measurable
answer). Combining them is possible, but it means building before the schema question is answered.

---

## 2. Competing ideas, or just execution order?

**Overwhelmingly execution order — with exactly ONE real architectural fork.** That is the
important finding, and it is good news: it means this phase is not a design gamble.

### What they all agree on (no contest)

| decision | A | B | C | D | E | consensus |
|---|---|---|---|---|---|---|
| Build a 1-2:30pm section at all | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| Read only `replaydata.duckdb` | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| `bars_1min` is the source (not `market_features_30m`) | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| `market_features_30m` is too thin (5 cols, no OHLC) | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| 17 usable dates, 3 rollover days excluded | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| Ticks not dollars | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| UTC only | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| Don't delete JSON on suspicion | ✅ | ✅ | ✅ | ✅ | ✅ | **5/5** |
| Build order needs an acceptance command per phase | ✅ | ✅ | ✅ | ❌ | ✅ | **4/5** |

### The ONE genuine architectural fork

> **Build the section first on the existing blueprint, or fix the data layer first?**

This is the only place two proposals make *opposite* recommendations with reasons, and it is
worth stating precisely:

| position | who | argument |
|---|---|---|
| **Section first** | A, C*, D, E | "90/90 bars on all 17 dates — coverage is proven, so nothing is lost by building now. It is the zero-risk deliverable with a hard acceptance command." |
| **Layer first** | **B, C** | "Building today by copying the blueprint **inherits both diseases**: 182 of 294 scattered JSONs live in `09-10am_open`, and the blueprint's renderer is exactly what produced the 4.9 MB blob. A section built today must be migrated later. One SQL file + a manifest is two phases; a second migration is not." |

\* C argues **both** ways in different sections — its §4 Phase 1 is "window registry before any
section", but its §5 also endorses building the section early. That inconsistency is itself a
finding: **C is the only proposal that noticed the fork exists.**

---

## 3. Why "section first" wins anyway — measured, not asserted

I expected to side with B (fix the pattern first — that's the disciplined engineering answer). The
repo changed my mind. The blueprint is **not a template anyone ever followed**:

| section | files | JSON | MB | structure |
|---|---|---|---|---|
| 07-09am | 129 | 11 | 10.6 | 9 dirs |
| 09-10am | 298 | **182** | 15.8 | 11 dirs (+ `.retired`, `event_data`) |
| 10-11am | 144 | 68 | 2.8 | 9 dirs — **no `render_parts`** |
| 11-12am | 77 | 22 | 2.5 | **no `render_parts`**, 5 `event_1100_*` dirs |
| 12-1pm | 35 | 2 | 1.3 | 6 dirs — minimal |

**Five sections, five different skeletons.** `render_parts` exists in two of five. `event_data`
exists in one of five. The "nine-directory skeleton" B and C both warn about copying **does not
exist as a single thing to copy** — there is nothing to inherit, because there is no template.

Two consequences that flip the argument:

1. **B's core claim is falsified by measurement.** "A section built today inherits both diseases
   by copying the blueprint" — there is no blueprint that produces 182 JSONs. `09-10am` accreted
   its blob; it did not receive it from a template. **Waiting does not prevent the disease**, and
   the sixth section's shape will be decided by *whatever the sixth builder chooses*, not by an
   inherited skeleton.
2. **Waiting has a real cost and no measured benefit.** B's own argument is "a week of deferred
   proof point is cheaper than a second migration" — but the migration cost is paid **per section
   migrated**, and building the section now means five sections to migrate instead of six *only if
   the section is built wrong*. If it is built as a **consumer** of a window registry (C's Phase 1,
   one SQL file, ~30 lines), it is born correct and there is no sixth migration at all.

**So the synthesis is: do C's Phase 1 (the tiny slice of the layer the section needs) FIRST, then
build the section on it.** That is not "layer first" in B's full sense (manifest migration of 294
files, thin-HTML format) — it is the minimum layer that prevents the sixth section from being a
sixth JSON producer. Roughly one file.

---

## 4. FINAL PLAN — Phase 0 + Phase 1

### Phase 1a — Window registry (the only "layer" work this phase needs)

**Deliverable:** `TradingTools/miniend/scripts/shared/window_registry.py` + one SQL view.

A named-window registry over `replaydata.duckdb` that any section can query by name instead of
hardcoding times. This is C's Phase 1, reduced to what the section actually consumes.

```
windows:
  13:00–14:30 UTC  -> 1-2:30pm   (90 bars × 17 usable dates, verified)
  07:00–09:00      -> 07-09am    (already built)
  09:00–10:00      -> 09-10am
  ...
```
- Windows are **half-open** `[start, end)`. This is the `< 14:30` vs `<= 14:30` question, and it
  must be decided here: **`< 14:30` = 90 bars** (measured), `<= 14:30` = 91. Use half-open; it
  matches `bars_1min` bucket semantics and makes adjacent sections non-overlapping.
- **Acceptance:**
  ```
  python -c "from shared.window_registry import window_bars; \
    d=window_bars('1-2:30pm'); assert len(d)==17 and all(len(v)==90 for v in d.values())"
  ```
  → prints nothing, exits 0. Must also prove **0 rows overlap** between any two adjacent windows.

**Cost: one file, ~40 lines. Nothing else in the repo changes.**

### Phase 0 — Build the 1-2:30pm section as a CONSUMER

**Deliverable:** `TradingTools/miniend/scripts/1-2:30pm_open/` — but **not** a copy of another
section's directory tree. Minimum viable shape:

```
1-2:30pm_open/
  run_section.py     # the only root entrypoint (matches 07-09am convention)
  pipelines/         # stage definitions only
  renderers/         # section-specific render glue
  reports/           # OUTPUT ONLY
  findings/          # evidence
  docs/
  tests/
```

**Deliberately absent** (this is the whole point): `event_data/` as a JSON tree. Events are
queried from the registry, not accumulated as per-day files.

- Reuse what genuinely transfers: `shared/` (spike recurrence, consumption, volume regime) and the
  `run_section.py` entrypoint convention from 07-09am/12-1pm.
- **Do not** copy `render_parts/` — only 2 of 5 sections have it; it is not a standard, it is
  accretion.
- **Acceptance:**
  ```
  python TradingTools/miniend/scripts/1-2:30pm_open/run_section.py --date 2026-09-15 --check
  ```
  → exit 0, plus:
  - report contains the 8 chapter headings the other sections have
  - `--check` prints explicit report→evidence pairs (the pattern the 12-1pm `--check` uses)
  - `git status` shows **no new JSON tree** under `event_data/`
  - total new files ≤ 12

### Phase 1b — Scouting questions, answered by measurement (not prose)

The spec's Phase 1 asks four questions. Here is each one with the command that answers it — no
model inference, scripted determinism:

| question | answer command | what decides it |
|---|---|---|
| Does testing scale when a day is added? | add a synthetic date to the registry, run `--check`, count edited files | **0 file edits** = scales; any edit = it doesn't |
| Is there a second storage layer all sections can read? | `SELECT count(*) FROM <registry>` from two different sections' code paths | same number from both = yes |
| Should the JSONs be unified per tool? | parity gate: every numeric field in a sample of the 294 JSONs vs the registry | 0 mismatches = unify is safe |
| One DB vs many? | row count + query time at 17 dates and at a synthetic 50 dates | < 1 s at 50 = one DB holds |

**Phase 1b acceptance:** a one-page `SCOUTING_FINDINGS.md` where every row has a **number**, not a
sentence. No prose verdicts without a command beside them.

---

## 5. What is explicitly NOT in this plan

| deferred | why |
|---|---|
| Variant 1 / Variant 2 HTML tool | mechanism settled tonight by measurement; separate decision, separate plan |
| Migrating the 294 JSON files | Phase 1b's parity gate decides *whether*, and it is not needed to build the section |
| Deleting `section_overlay_…avgvol.html` (4.9 MB) | deletion is a measured step, never a suspicion |
| Line templates, state files, agent read-back | all Variant 2 |

---

## 6. Risks and what would change this plan

1. **If `--check` cannot be written for the new section** (no evidence to pair), Phase 0 has no
   gate and the plan degrades to "build it and eyeball it". *Falsifier:* try to name the
   report→evidence pairs before writing code. **Do this first — it is the cheapest kill test.**
2. **If the window registry needs more than ~40 lines**, it is becoming the global layer and the
   fork reopens — at which point B's sequencing argument becomes correct and the section waits.
   *Falsifier:* count the windows; if > 8 need special-casing, stop.
3. **If `bars_1min` lacks 13:00–14:30 coverage on a date** — measured as 90/90 on all 17, so this
   is settled; re-verify only if a new date is added.
4. **If the section's events turn out to need per-day JSON anyway** (e.g. an event the registry
   cannot express), then C's "disposable cache" framing applies: the JSON is a materialized view,
   never the source of truth.

**The one question I would ask before writing any code:** *what are the report→evidence pairs for
the 1-2:30pm report?* If that cannot be answered on paper, Phase 0 has no acceptance command and
the whole "build it now, it's cheap" argument weakens.