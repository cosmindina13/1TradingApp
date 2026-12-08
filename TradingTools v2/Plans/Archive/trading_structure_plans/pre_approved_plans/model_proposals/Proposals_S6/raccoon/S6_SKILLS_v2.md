# RACCOON — S6 SKILLS PROPOSAL (v2)

> Author: Raccoon (coordinator) · Date: 2026-12-06 · Section: S6 SKILLS
> Basis: P2_S6_FINAL.md, P3_S6_DATA.md, plus my own measurement of the live skill tree
> Rule: **plans only** — no file moved, no skill edited.

---

## 0. The one-line finding

**P2's 200-line target is measuring the wrong thing, and all three trading skills already breach it — but two of them are fine.**

`raccoon-coach` is **372 lines**. `miniend` is **244**. `daily-events` is **235**. P2 targets 200/150-180/180 and calls the numbers "unmeasured estimates." They were indeed estimates. **Measured, every skill fails — and that is the wrong conclusion**, because **27-43% of each file is a mandated Navigation+Contract preamble that is not procedure.** Count only procedure and `miniend` (161) and `daily-events` (135) **already pass**. Only `raccoon-coach` (270) is genuinely over.

---

## 1. Measured: the live skill tree

### M1. Actual line counts — P2's targets are all breached

| Skill | Total | Preamble (Nav+Contract) | **Procedure** | P2 target | Verdict |
|---|---:|---:|---:|---:|---|
| **`raccoon-coach`** | **372** | 101 | **270** | 200 | ❌ **70 over** |
| **`miniend`** | **244** | 82 | **161** | 150-180 | ✅ **passes on procedure** |
| **`daily-events`** | **235** (+160 op.md +82 checklist) | 99 | **135** | 180 | ✅ **passes on procedure** |
| `session-continuity` | 230 | 0 | 230 | — | not in P2's 3 |
| `project-structure` | 93 | 0 | 93 | — | not in P2's 3 |
| `db-data-pipeline` | 147 (+354 refs) | 85 | 61 | — | not in P2's 3 |

**The two skills P2 wants to trim hardest are the two that already comply.** The one it barely mentions is the only genuine breach.

### M2. 🔴 The breach is a relocated manual, not a bloated procedure

`raccoon-coach` at 372 lines carries **four blocks that are not procedure at all**:

| Block | Lines | What it is |
|---|---|---|
| `## 🦝 Raccoon Query Tool — _raccoon_query.py` + Usage/Flags/Output/Rules | **173–221** (~49) | **Tool documentation** — the `--flags` reference for a script |
| `## Raccoon Roast Templates` | 354–361 | **Content library** (prose samples) |
| `## Soft Paw Moments` | 362–368 | **Content library** (prose samples) |
| `## Playbook Reference Map` + `## Pillar Docs Reference` | 330–353 | **Pointer table** — pure "what is true" |

**That is ~100 of the 270 procedure lines.** Apply S6's own rule — *"if a block is both, split: the 'do' part stays, the 'true' part moves"* — and `raccoon-coach` drops to **~170 lines**, under the 200 target, **without deleting a single instruction**.

**P2 never identifies this.** It says "raccoon-coach ~200" as an estimate and never asks *what is making it big*.

### M3. `daily-events` is not one file — it is 477 lines across 3

P2 §2 says "`quick-checklist.md` stays as a standalone reference". Measured: `daily-events/` = **SKILL.md 235 + references/operational.md 160 + references/quick-checklist.md 82 = 477**.

**P2 budgets 180 and never counts the 242 lines of references.** If the target is "loadable in one read," the number that matters is the **whole directory**, not SKILL.md. **`daily-events` is the largest trading skill on disk, not the smallest.**

### M4. P2's "5-turn reach target" is not measurable as written

P2 §3: *"a skill must be loadable in one read and executable without chasing more than one reference lookup per step."*

Measured: `miniend` points at `query-catalog.md` + `perf.db.schema.md` (2 refs); `daily-events` points at `operational.md` + `quick-checklist.md` (2 refs); `raccoon-coach` points at `_raccoon_query.py` + playbook + pillar docs (**3+**). **Every skill already exceeds "one reference per step."** The constraint is stated as governing but is **violated by 3/3** and was never checked.

---

## 2. What dies / merges / moves

| # | Block | Disposition | Why |
|---|---|---|---|
| 1 | `raccoon-coach` ▶ tool docs (L173-221) | **MOVE → `rules/query-tool.md`** | Flags/Output is "what is true"; the *when to run it* stays |
| 2 | `raccoon-coach` ▶ roast + soft-paw libraries | **MOVE → `reference/voice-library.md`** | Content samples, not procedure |
| 3 | `raccoon-coach` ▶ playbook / pillar pointer map | **MOVE → `reference/pointer-map.md`** | Pure pointer table |
| 4 | `raccoon-coach` ▶ session start / time-jump / live coaching | **KEEP in skill** | The actual procedure |
| 5 | `miniend` ▶ queries + schema | **KEEP** — already under target (161) | No cut needed |
| 6 | `miniend` ▶ memory map, ad-hoc routing | **KEEP** | Procedure |
| 7 | `daily-events` ▶ SKILL.md procedure | **KEEP** (135) | Under target |
| 8 | `daily-events` ▶ `references/operational.md` + `quick-checklist.md` | **KEEP as refs**, but **budget them** | 242 lines invisible to P2's target |
| 9 | All 3 ▶ reference pointers | **RE-WRITE to S1 tree paths** | P2 §4.2 — pointers must not name old paths |
| 10 | All 3 ▶ project-root anchor guard | **ADD** (P2 §5) | A stray load must fail loudly |

**Net: ~100 lines move out of `raccoon-coach`; nothing is deleted; `miniend` and `daily-events` need no size work at all.**

---

## 3. Label vocabulary

Skills cite: `PROCESS.WORKFLOW` (session-start protocol, per P2 §4.4) · `REFERENCE.LOOKUP` (query catalog, schema, checklists) · `CONTENT.LIBRARY` (roast/soft-paw samples) · `POINTER.MAP` (playbook/pillar map).

**`CONTENT.LIBRARY` is new and S6 must introduce it.** Roast templates and Soft Paw Moments are neither procedure nor truth — they are **samples to imitate**. No plan has a destination for them, which is exactly why `raccoon-coach` is 372 lines.

---

## 4. Migration order with gates

| Gate | Step | Pass condition |
|---|---|---|
| **S6-G0** | **Re-baseline all skills with a procedure-only count** | Preamble excluded; procedure lines recorded per skill; `daily-events` counted as a **directory** |
| **S6-G1** | **Classify every block** into PROCESS / REFERENCE / CONTENT / POINTER | Every block has exactly one label; unlabelled = 0 |
| **S6-G2** | **Move the 3 `raccoon-coach` blocks out** | Skill ≤200 procedure lines; nothing deleted, only relocated |
| **S6-G3** | **Rewrite reference pointers to S1 tree paths** | 0 pointers name an old path |
| **S6-G4** | **Add the project-root anchor guard** | A skill loaded outside the tree errors, not silently degrades |
| **S6-G5** | **`daily-events` directory budget** | Total 477 acknowledged; if over, say which file moves |

**S6-G0 before any trim is the hard rule.** P2's targets were estimates; trimming to them would cut `miniend` and `daily-events`, which already comply, while leaving `raccoon-coach` untouched.

---

## 5. Field dictionary — deltas only

1. **`block_label`** — every section in every skill carries one of PROCESS / REFERENCE / CONTENT / POINTER.
2. **`procedure_lines`** and **`preamble_lines`** — reported separately; the target applies only to procedure.
3. **`reference_paths[]`** — explicit list, validated against the S1 tree, so a pointer to a moved file fails the gate.
4. **`dir_total_lines`** — a skill's size is its directory, not its SKILL.md.

---

## 6. Measurements — each with the command

| # | Claim | Command |
|---|---|---|
| M1 | raccoon-coach 372 · miniend 244 · daily-events 235 | `wc -l .hermes/skills/*/SKILL.md` |
| M1 | procedure-only: 270 / 161 / 135 | line-count from `## Detailed Reference` onward |
| M2 | raccoon-coach tool docs = L173–221 | `grep -n '^## ' .hermes/skills/raccoon-coach/SKILL.md` |
| M3 | daily-events = 235 + 160 + 82 = 477 | `wc -l .hermes/skills/daily-events/references/*.md` |
| M4 | 3/3 skills exceed "one reference per step" | pointer greps per skill |

---

## 7. Open decisions + recommendation

- **D1: The 200-line target.** **Recommend: apply to PROCEDURE only.** Rejected: apply to total lines — it condemns `miniend` (161 procedure / 244 total) and `daily-events` (135 / 477) which comply.
- **D2: `raccoon-coach`'s 70 lines.** **Recommend: move the 3 blocks (tool docs, content library, pointer map) to references; keep all 270 procedure lines minus the 100 that aren't procedure.** Rejected: trim instructions to fit 200 — that cuts capability to satisfy a bad number.
- **D3: `daily-events` sizing.** **Recommend: budget the directory (477), not SKILL.md (235).** Rejected: count SKILL.md only — P2 does this and understates the skill by 242 lines.
- **D4: roast/soft-paw content.** **Recommend: `CONTENT.LIBRARY` reference.** Rejected: delete as "persona fluff" — it is the coach's voice and it is not recoverable from anywhere else.

---

## 8. Risks

- **R0 (load-bearing): P2's target would trim the two compliant skills.** Measured, `miniend` and `daily-events` pass on procedure and fail on total. A trim-to-total pass cuts working procedure and leaves the real breach.
- **R1: `daily-events` is 477 lines, not 235.** P2 budgets 180. If the "loadable in one read" goal is real, this skill fails it by 2×, and P2 never measures it.
- **R2: moving tool docs out of `raccoon-coach` orphans the coach's only tool description.** `_raccoon_query.py` has 17 skill refs (S5); if the flags doc moves, the skill must keep a **one-line invoke** or the coach loses the entry point.
- **R3: references move to the project tree; skills stay global.** P2 §5 is right — after this, 3 global skills only work inside one directory. The anchor guard is not optional.
- **R4: the 6 non-trading skills are untouched but the 3 trading ones become project-coupled** — a property neither P2 nor P3 measures.

---

## 9. What this version does differently

1. **P2's targets are measured and refuted** — all three "estimates" were wrong; two skills already comply on procedure. **No plan measured a single skill.**
2. **Preamble vs procedure** — 27-43% of each file is mandated Navigation+Contract, which no target should count.
3. **`daily-events` is a 477-line directory** — P2 budgets 180 from SKILL.md's 235 and never sees the 242 lines of references.
4. **The `raccoon-coach` diagnosis** — the 70-line breach is **4 identified blocks**, ~100 lines, none of them instruction.
5. **`CONTENT.LIBRARY` as a new destination** — roast/soft-paw samples have no home in any plan, which is why the file grew.
6. **The "5-turn / one-reference" constraint is currently violated 3/3** — stated as governing, never checked.
7. **`dir_total_lines`** — a skill's size is its directory.

---

## REVIEW

```
DONE: Full S6 proposal; all three skill sizes measured for the first time.
WORK: Counted preamble vs procedure per skill; located the 4 non-procedure blocks in
      raccoon-coach; counted daily-events as a directory (477, not 235).
FILES: this proposal.
VERIFIED:
  - raccoon-coach 372 / miniend 244 / daily-events 235 (SKILL.md)     (wc -l)
  - procedure-only 270 / 161 / 135                                    (section offset)
  - daily-events dir = 235+160+82 = 477                               (wc -l references/)
  - raccoon-coach non-procedure blocks at L173-221, 330-368           (grep '^## ')
UNCERTAIN:
  - Whether the 100 lines I call "non-procedure" are truly separable - the tool docs
    may be bonded to the coaching procedure by example, not just reference.
  - Whether session-continuity (230) and db-data-pipeline (501 dir) belong in S6's
    scope at all; P2 names only 3 skills and never says why these are out.
  - The "5-turn reach" target has no operational definition I could measure against.
NEXT: Dispatch tinsel/seaglass/hy4; they get the 3 SKILL.md files + the block census.
```
