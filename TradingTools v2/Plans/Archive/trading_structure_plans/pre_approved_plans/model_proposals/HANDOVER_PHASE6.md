# HANDOVER — Phase 6: Build the Consolidated Plan

> Written: 2026-12-07 · Author: Raccoon (coordinator)
> Status when written: gauntlet complete (24 proposals), full-picture revision pass in flight for S5.
> **This file is the entry point for the next session. Read it first, then `model_proposals/README.md`.**

---

## 0. What this session did (one paragraph)

Ran a six-section, four-model **gauntlet**: S1 SKELETON → S2 REPORT → S3 RULEBOOK → S4 OLD MODEL → S5 TEMPLATES+SCRIPTS → S6 SKILLS. Every section ended with **4 competing proposals** (24 total, **5,428 lines**). The coordinator **independently reproduced every load-bearing number** and logged the results in `model_proposals/README.md`. A **full-picture revision pass** then re-ran the weakest/earliest sections (S1, S5) with **all 12 relevant proposals in context** and a mandatory "what did your own v2 get wrong" section.

**No files were moved. No DB was written. `pre_approved_plans/` originals untouched.** Everything is plans.

---

## 1. The deliverable Phase 6 must produce

**One consolidated plan per section** — six files — each combining the best of its 4 proposals into a single buildable plan.

**Not a union.** 24 proposals cannot be concatenated. Each consolidated section must be a **reduction** with an explicit **"rejected because"** column. Target: **~150-250 lines per section**, not 600.

**Plus one build order** across all six sections, because the sections have hard ordering dependencies (§3 below).

---

## 2. Inputs — where everything is

```
TradingTools v2/pre_approved_plans/
├── P2_S<n>_FINAL.md            original designs (S1-S6) — the baseline
├── P3_S<n>_DATA.md             original data shapes (S1-S6)
└── model_proposals/
    ├── README.md               ← THE TRACKER: all verification tables, all rulings
    ├── _shared_reference/
    │   ├── PROPOSAL_FORMAT.md
    │   ├── S4_MANIFEST.tsv     the 20-file old-corpus census
    │   └── DISPATCH_S<n>_*.txt the briefs (useful as question inventories)
    ├── Proposals_S1/{raccoon,tinsel-alpha,seaglass-alpha,hy4}/
    ├── Proposals_S2/...        (4 each)
    ├── Proposals_S3/...        (4 each)
    ├── Proposals_S4/...        (4 each)
    ├── Proposals_S5/...        (4 each + CONCERNS_FINAL_PASS.md)
    └── Proposals_S6/...        (4 each)
```

**Full-picture revisions (v3_FULL)** — written with all 12 relevant proposals in context. **All four complete:**
- `Proposals_S1/hy4/S1_SKELETON_v3_FULL.md` (**365 l**)
- `Proposals_S1/seaglass-alpha/S1_SKELETON_v3_FULL.md` (**396 l**)
- `Proposals_S5/hy4/S5_TEMPLATES_v3_FULL.md` (**318 l**)
- `Proposals_S5/tinsel-alpha/S5_TEMPLATES_v3_FULL.md` (**316 l**)

**For S1 and S5, the `v3_FULL` files supersede the v2 files.** For S2/S3/S4/S6 the v2 files are the inputs.

**Totals: 29 files · 6,975 lines · no opencode process running.**

---

## 3. HARD ORDERING CONSTRAINTS (resolve before writing any section)

These are cross-section dependencies discovered by measurement. **A consolidated plan that violates one of these is not buildable.**

| # | Constraint | Owner sections | Source |
|---|---|---|---|
| **O1** | **Evidence to DB BEFORE archive.** S3's 8 dated rules live in the 2026-07-27/28 and 08-03 blocks — exactly the files S4 archives. Archive first and those rules become unfalsifiable. | S3 → S4 | seaglass S3 (AC) |
| **O2** | **Fills before reports.** The CSVs are the record: 07-27 = **111 fills / $5,852.24** vs md **65 claimed / $2,710.55** (delta **$3,141.69 / 46 fills**). Reports are annotation keyed to fills. | S4 → S1, S2 | raccoon S4 M2c |
| **O3** | **`Trading sessons/query-ai-scripts/` moves as a unit to `D-LIVE-TOOLING` BEFORE the archive sweep.** 4 live scripts + a classifier sit inside the folder S4 archives. | S5 → S4 | raccoon S5, tinsel S5 |
| **O4** | **S1's tree must implement S2's report grain.** Seaglass proved its own S1 v2 did **not** (0 report nodes vs 2 day-files). Consolidated S1 must contain `session/reports/` + `session/journal/`. | S1 ↔ S2 | seaglass S1 B8 |
| **O5** | **Skill pointer audit before path freeze.** 12 dead pointers exist **today**; freezing paths first bakes them in. | S6 → S1 | tinsel S6 |
| **O6** | **`PHASE_*` and `R-SESSION` vocabularies are disjoint** — the pattern log cannot join rule violations until a mapping exists. | S3 ↔ S5 | hy4 S5 V4 |

**Build order implied:** S5-tooling-extract (O3) → S4-fills (O2) → S3-evidence (O1) → S1-tree (O4, O5) → S2-report → S6-skills.

---

## 4. THE FIVE DECISIONS the consolidated plan must make (with the evidence)

Each was measured; none is settled. **Decide explicitly and record the rejected alternative.**

| # | Decision | Evidence for | Evidence against |
|---|---|---|---|
| **D1** | **Migrate the reports or the fills?** | CSVs = 111 fills/$5,852.24 vs md 65/$2,710.55 | Fills have no session boundary, no narrative, no rule IDs |
| **D2** | **Rule unit: 32 atomic rules, or Rule + Assertion?** | 25/31 rules contain 6+ independent assertions (seaglass Z) | No proposal shows what an assertion ID does for a trader |
| **D3** | **Two rule surfaces?** (in-session card vs study book) | 81% of rules never cited; book is 68 KB; a ≤1,400-char card covers the 6 cited ones (hy4) | Nobody has tested a card in a live session |
| **D4** | **S2 report grain: 2 day-files + fragments?** | Day nets are the only totals anyone states (4,950.20 / 5,335.88) | Old corpus is 20 files; seaglass S1 B8 says its own tree didn't implement it |
| **D5** | **Which scripts does the trader actually run?** | `_raccoon_query.py` = 17 skill refs, 0 code callers | **A static census cannot see a shell alias or a habit — ASK THE USER** |

**D5 is not answerable from the corpus. Ask the user before deleting any executable.**

---

## 5. THE CORRECTION LEDGER — numbers I got wrong

The coordinator published several figures that later measurement refuted. **Use the corrected values, not the originals.** This is the single most important reason the consolidation must re-derive, not copy.

| Original claim | Corrected | Caught by |
|---|---|---|
| Root `data/` contains **ZERO files** | **12,288 B `replaydata.duckdb` stub (0 tables)** + `features/` + `raw/` | hy4, seaglass |
| CSVs are **2.4×** the old P&L | **2.16×** (111/$5,852.24 vs 65/$2,710.55) | seaglass |
| `bars_1min` has **12 columns** | **26 — but ~7 carry data** (6 are all-zero order-book placeholders). See S5-v3 | hy4, seaglass |
| `bars_1min` has **27 columns** (S5 v2) | **26** | hy4 re-probe |
| Dedup census 47/187 of 719 | **50/191 of 715** | raccoon re-run |
| "5 status forms" | **7** | raccoon re-run |
| Citation scope 11 IDs / 9 files | **6 IDs / 5 current reports** | raccoon re-run |
| 07-27 md = 52 trades | **35 tabled / 52 claimed** (`_0815` truncated) | raccoon |

**Rule: any number that survives into the build must be re-derived by the script that will build it.**

---

## 6. What each section's proposals actually contributed (pick from this list)

**S1 SKELETON** — `fills/` as record authority · `broker_export/` for the 6 unrecoverable fields · `tooling/live/` · `SRC_DB`/`TARGET_DB`/`FORBIDDEN_DB` role markers · `reference/` split 3 ways (lookup / content-library / pointer-map) · `session/reports/` + `session/journal/` · the 08-03/08-10 **triple** collapse (md5 `4a827785` ×3).

**S2 REPORT** — 5 prototypes → **2 day-files** · Predictions are **50.3%** of line mass · **P&L fully determined**: `net = 20×points − 5.16`, 0/87 mismatches · **30 scenario rows / 0 outcome references** · four-moment lifecycle · recurring-unmet-lesson detector (`first stop = accept the flip`, 5 files / 6 times, 0 resolution states) · day nets 4,950.20 / 5,335.88.

**S3 RULEBOOK** — count = **32** (frontmatter 28 is stale) · `R-MGMT-07` **never existed** but is **cited 6×** · `R-DIR-01` is quotation prose · `R-MGMT-09` isn't a rule · the 65% duplication claim is **false (0.0%)** · **only 6 of 32 rules ever cited** · **every rule's SQL is dead code** (no `bars` table; `trades` is a 1.56M-row tick tape) · 8 rules have dated evidence · 25/31 composite · 5 dead rule IDs / 14 citations.

**S4 OLD MODEL** — the 08-03/08-10 **trio** · 07-27's two files are **two sessions** (0/48 overlap) · P3's row oracle is **fictional** (79 → 48) · `_0815` **truncated at 35 of 52** · **the 801-line file carries FOUR totals** · CSVs are the record · `Trading sessons/` holds 11/20 files + live code · session keys don't exist (12 mechanical / 8 human).

**S5 TEMPLATES+SCRIPTS** — **"overnight" is two disjoint ranges** in two live tools (25,830.5–25,996.5 vs 25,998.0–26,949.5) · ~36 hardcoded literals, ≥29 stale · `TOOL-ISSUES.md` 9 issues, **0 closed** · removal test = **skill references, not call-graph** · field×source matrix: **4 DB / 10 author / 6 unrecoverable** · pattern schema 27 declared / 32 used · 0 of 6 standing rules map to an R-ID · **no fill/CSV/reconcile code exists in either script** · **6 of 26 `bars_1min` columns are constant zero** · `session_startup.py` opens the DB **without `read_only`**.

**S6 SKILLS** — P2's 200-line targets condemn the two **compliant** skills (procedure 270/161/135) · `daily-events` is a **477-line directory** · **12 dead pointers** · `references/operational.md` is a **cross-skill copy-paste** · `miniend` documents **4 of 26** columns and **its own examples crash** · **5 of 6 skills break the 60-char cap** · 0 provenance fields.

---

## 7. How to do Phase 6 (the procedure)

1. **Read `README.md`** top to bottom. It has every verification table. Do not re-run those measurements.
2. **Resolve §3's six ordering constraints into a build order** — this is one page and it governs everything.
3. **Make §4's five decisions**, each with the rejected alternative recorded.
4. **Per section, in build order:** read the 4 proposals + the v3_FULL (where it exists) → write ONE consolidated file → every retained number carries its command → every dropped item carries "rejected because".
5. **Cross-check:** S1's tree must contain every node the other five sections reference. Missing node = the section isn't buildable.
7. **Sanity gate:** no consolidated section may promise auto-fill for a field in the UNRECOVERABLE 6; no section may cite a rule ID in the dead 5; no section may reference `bars`; **no section may design a UI on `spread`/`book_imbalance` — they are constant zero.**
8. **Deliver** six files + one build order. Then the plan is buildable.

---

## 8. Honest state of confidence

**High confidence** (measured 2-3× by different agents): the dead rule IDs, the truncated `_0815` table, the four totals, the trio, the two disjoint overnight ranges, the 12 dead pointers, the 26-column schema, `miniend`'s 4/26, **and that 6 of the 26 columns are constant zero.**

**Medium confidence** (measured once): the 25/31 composite rule split, the 18/10/3 checkability split, the 26.4% movable-block estimate, the 46-fill gap's exact composition.

**Low confidence / unresolved:**
- Whether the 07-27 `_0815` clock offset is ~4 h — it's *a reading that fits*, not a proved constant.
- Whether the 8 human-judgement session keys can be resolved mechanically.
- **Whether the trader actually still runs the scripts** — only the user knows.

---

## 9. One-line summary for the next session

> **24 proposals are done and verified. Twelve numbers were corrected along the way. Six ordering constraints and five decisions stand between here and a buildable plan. Phase 6 is a reduction: one file per section, 150-250 lines each, every number re-derived, every drop justified.**
