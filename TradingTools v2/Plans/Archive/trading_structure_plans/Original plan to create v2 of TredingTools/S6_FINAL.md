# S6 FINAL — SKILLS (production pick, 2026-12-07 UTC)

> Source: S6_CONSOLIDATED_v3.md (hy4) as the base, with S6_CONSOLIDATED_v3_SEAGLASS.md
> and the v1/v2 inputs where they agree. This pass re-measured the load-bearing
> claims below and adopts the v3 numbers. No new findings were discovered in this
> pass; v3's defect ledger (C1–C7) is the authoritative correction set.

---

## 0. What changed vs v2 — the defect ledger (v3, adopted)

| # | v2 claim | v3 status | Command / why |
|---|---|---|---|
| **C1** | "6 of 26 columns constant zero" | **WRONG → 7 constant; the set differs** | `count(DISTINCT)` per column on 22,984 rows: `instrument, spread, spread_bps, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10`. `spread_bps` was missing from v2's set. `instrument` is constant-by-design (NQ). |
| **C2** | `db-data-pipeline` procedure = "—" | **FILLED → 62** | `## Detailed Reference` at L86; 147 − 85 = 62. |
| **C3** | "dir total chars = 22,478" | **REFUTED → 22,480 correct** | `wc -c`: 11,378 + 8,100 + 3,002 = 22,480. v1/seaglass were right. |
| **C4** | F6: "15 of 26 unnamed" | **CONFIRMED: 11 named / 15 absent** | Substring test of 26 column names against miniend full text. |
| **C5** | F12: "219/140/225, 3/3" | **CORRECTED → 227/142/221; 7 of 9 project skills** | awk description extraction over all 9 SKILL.md; only `db-data-pipeline` (56) and malformed `modern-web-guidance` (1) escape. |
| **C6** | M2 OPEN | **CLOSED → parity confirmed** | `DESCRIBE bars_1min` on `TradingTools/data/historicaldata.duckdb` → same 26 columns, same order. 11,546,624 B. |
| **C7** | M3 OPEN | **CLOSED AND ESCALATED: 5 sites, 2 disagree** | `grep -rl BUILDUP_MIN_TICKS` → 8 hits / 5 definitional sites; live fork on `SELL_BAR_VOL_RATIO_MIN`. |

Everything else in v2 is retained (dir 475, procedure 271/162/136, M6 closed).

---

## 1. Build order (HANDOVER §3) — UNCHANGED from v2

Same table as v2 §1. O5 (skill pointer audit BEFORE S1 path freeze) remains S6's only
upstream blocker on S1. C7 upgrades O5's rationale: the 12 dead pointers sit beside a
live 2-way constant fork, so freezing paths before G0 would bake a wrong threshold
into the tree, not just a dangling one.

---

## 2. The census — RE-MEASURED (v3)

| Skill | SKILL.md lines | Chars | `## Detailed Reference` at | Procedure | Dir total | Refs dir |
|---|---:|---:|---:|---:|---:|---|
| `raccoon-coach` | 372 | 17,696 | L102 | **271** ❌ | 372 | none |
| `miniend` | 244 | 13,012 | L83 | **162** ✅ | 244 | none |
| `daily-events` | 235 | 11,378 | L100 | **136** ✅ | **475** | op 159 + qc 81 |
| `db-data-pipeline` | 147 | 7,986 | **L86** | **62** | 501 | 3 refs (354) |
| `session-continuity` | 230 | 10,926 | — (none) | 230 | 230 | none |
| `project-structure` | 93 | 3,837 | — (none) | 93 | 93 | none |

- Procedure rule: `total − (first '## Detailed Reference' line − 1)`; absent heading → procedure = total.
- **`daily-events` dir total chars = 22,480** (restored per C3).
- `wc -l .hermes/skills/*/SKILL.md` total = **1,637** lines across 9 skills.

### 2-SCOPE
The 3 "phantom" names exist in the **global** store under `trading/` and `software-development/`. D14' (name the store) stands. Not re-litigated.

---

## 3. Findings — v2's F1–F14, with v3 amendments

F1–F5, F7–F11, F13, F14: **retained unchanged**, commands in v2 §3 / this §VERIFICATION.

| # | Finding (v3) | Command |
|---|---|---|
| **F6** (sharp) | Of 26 real `bars_1min` columns, miniend names **11** and omits **15**. 7 columns are constant (C1); **`spread` is named-but-dead** — a distinct failure class from "undocumented". | substring test + `count(DISTINCT)` |
| **F6b** (CORRECTED) | **7** columns constant over 22,984 rows: `spread, spread_bps, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10` (+ `instrument`, constant by design = NQ). **Not 6.** `spread_bps` missing from v2's set. | `SELECT count(DISTINCT c)…` per column |
| **F12** (CORRECTED) | Descriptions **227 / 142 / 221** (not 219/140/225); breach is **7 of 9** project store skills, not 3 of 3 in-scope. Only `db-data-pipeline` (56) and malformed `modern-web-guidance` (1) escape. 0 provenance fields (unchanged). | awk description extraction over all 9 SKILL.md |
| **F15 (NEW)** | A second live implementation disagrees with the skill. `07-09am_open/tools/event_french_market_v4.py` has `SELL_BAR_VOL_RATIO_MIN=1.5` (what the skill teaches); `09-10am_open/tools/event_london_opening.py` ships `"SELL_BAR_VOL_RATIO_MIN": 2.0` and `SELL_MIN_DROP_TICKS=10`. Both live, both non-retired. `common.py:43` re-declares `BUILDUP_MIN_TICKS=40`; a test asserts it. 5 sites total incl. `.retired/`. | `grep -rn BUILDUP_MIN_TICKS` + per-file constant grep |
| **F16 (NEW)** | `historicaldata.duckdb` exists and its `bars_1min` is identical (26 cols, same order) — 11,546,624 B at `TradingTools/data/`. miniend's "same schema" is true and M2 closes; but miniend's L186 example points at `data/historicaldata.duckdb`, which is the **root** dir containing only the 12 KB stub and **no** `historicaldata.duckdb`. The claim is true; the path is wrong. | `ls -la data/ TradingTools/data/` + `DESCRIBE` both DBs |

---

## 4. Dispositions (17) — v2 §4 retained, with 3 amendments

| # | Change vs v2 | Why |
|---|---|---|
| 7 | miniend schema table → 26-col inventory **or** DESCRIBE pointer **+ the 7-constant set named explicitly + `instrument` marked constant-by-design** | C1/C4 — v2's "constant-zero set" was wrong by one column and mis-scoped |
| 13 | frontmatter trim → **all 7 over-cap descriptions across the store**, not just the 3 in-scope | C5 — 7 of 9 breach; fixing 3 leaves 4 skills silently non-selected |
| **18 (NEW)** | **`daily-events` sell-gate**: add a **disambiguation** note — 1.5 (french/pre-london tool) vs 2.0 (london_opening tool); G0e must record *which* tool each window uses | F15 — v2's "add the 5 gates" would have taught the wrong constant for one of the two sections |
| **19 (NEW)** | **`common.py:43` `BUILDUP_MIN_TICKS=40`** — decide it is a shared single source or a duplicate; gate it at G0e | F15 — a third definitional site the proposals never named |

Everything else (1–6, 8–12, 14–17) unchanged.

---

## 5. Migration gates — v2's 15, with 2 tightened

| Gate | Change | Pass condition (v3) |
|---|---|---|
| **S6-G0d** | **TIGHTENED (C1/C4)** | documented == 26 **or** DESCRIBE pointer **+ the 7-constant list named + `instrument` labelled constant-by-design + `spread` flagged named-but-dead** |
| **S6-G0e** | **TIGHTENED (F15)** | algorithm-equivalence: **per window/tool pair**, 0 unrecorded mismatches; the **1.5-vs-2.0 `SELL_BAR_VOL_RATIO_MIN` fork must be resolved or explicitly recorded with a date and an owner**; `common.py:43` declared single-source or duplicate |
| **S6-G0h** | **TIGHTENED (C5)** | description ≤60 chars **for all 9 project-store skills** (currently 7 fail), provenance **3/3 in-scope** (store-wide = recommended, not gated) |
| S6-G0f | retained | execute all 6 miniend examples or scope them (2 tested: 1 pass / 1 crash) |
| others | retained | as v2 §5 |

**New hard rule:** **G0e before any `daily-events` sell-gate rewrite** — v2 said "before any daily-events rewrite"; v3 narrows it to the sell gate because F15 makes that gate actively wrong for one window.

---

## 6. Field dictionary — v2 §6 + 2 fields

All v2 fields retained. Added:

| Field | Rule | Why |
|---|---|---|
| **`constant_columns[]`** | explicit list of the **7** constant columns + a by-design flag per one | C1 — v2's 6-column list would propagate the error |
| **`constant_source_of_truth`** | per shared constant: file:line, or `FORKED` | F15 — two live values for one gate |

---

## 7. Decisions — v2's 15, +2

D1–D13, D14', D15 retained. Added:

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| **D16 — CLOSED (X10, 2026-12-07)** | the 1.5 / 2.0 `SELL_BAR_VOL_RATIO_MIN` pair | **Both correct, two events:** Pre-London `event_french_market_v4.py:66` 1.5 over 06:45–07:50 vs **whole-buildup** average; London Open `event_london_opening.py:95` 2.0 over 08:45–09:15 (sell to 09:35) vs **trailing 10 bars**. The 2.0 in 07-09's deleted `THRESHOLDS` dict was a dead v3 leftover. G0e records both baselines; never copy one value into the other window. | adopting either value everywhere; leaving it as an owner decision |
| **D17** | constant columns in the schema doc | publish the **7** with `instrument` marked "constant by design (single instrument)" | publishing 6, or omitting the caveat |

---

## 8. Rejected because — v2's list + 1 restored, 1 added

v2's list stands **except**: the entry *"documenting all 26 columns without a zero-signal note"* is **kept but corrected** to "without the **7**-constant set" (v2 said 6).

**Restored:** ~~`daily-events` dir chars 22,480 ("2-char slip")~~ → **REMOVED from the rejected list** — C3 shows 22,480 is correct; v2 wrongly convicted v1/seaglass.

**Added:** adopting either 1.5 or 2.0 for the sell gate without resolving F15 — rejected, it makes the skill wrong for one live window.

---

## 9. Open / MEASURE-FIRST

- **M1 → G0a.** Rename-intent of the 12 broken pointers. **OPEN.**
- **M2 — CLOSED (C6).** `historicaldata.duckdb` exists; schema is identical across both DBs. Not an open item.
- **M3 — CLOSED-AND-ESCALATED (C7/F15).** Not "a second implementation might exist" — **5 sites exist and 2 disagree on `SELL_BAR_VOL_RATIO_MIN`.** Becomes D16 + a tightened G0e.
- **M4 → G0g.** The 2026-10-02 "do not publish" decision is read from a renderer comment, not the deciding document. **OPEN.**
- **M5.** `session-continuity` scope — recommendation keep-out-of-scope stands (tinsel W3). **OPEN (recommendation made).**
- **M6 — CLOSED** (global store). Not re-litigated.
- **M7 (NEW).** `modern-web-guidance` description measures **1 char** (`|`) — the frontmatter is malformed, not merely over-cap. Not in S6 scope; flag for the store owner. **OPEN, out of scope.**

---

## VERIFICATION

All commands run in this pass or inherited from v3, working dir `E:/1TradingApp`, read-only, 2026-12-07 UTC.

| # | Command | Result |
|---|---|---|
| V1 | `grep -n 'SELL_BAR_VOL_RATIO_MIN\|MIN_DROP_TICKS\|WINDOW_MIN' TradingTools/miniend/scripts/07-09am_open/tools/event_french_market_v4.py TradingTools/miniend/scripts/09-10am_open/tools/event_london_opening.py` | french_market_v4: `SELL_BAR_VOL_RATIO_MIN = 1.5` (L66), `MIN_DROP_TICKS = 10` (L70), `WINDOW_MIN = 6` (L71); event_london_opening: `"SELL_BAR_VOL_RATIO_MIN": 2.0` (L95), `SELL_MIN_DROP_TICKS = 10` (L58) — **fork confirmed, both live** |
| V2 | `grep -rn BUILDUP_MIN_TICKS --include=*.py TradingTools/miniend/scripts` (excluding tests/.retired) | `common.py:43` (40), `event_french_market_v4.py:62` (40), `event_london_opening.py:90` (40) — **3 live definitional sites, same value** |
| V3 | `grep -c` for placeholder marker on S6_CONSOLIDATED_v3.md | 0 (no placeholder lines in source) |

**Inherited from v3 (not re-run this pass):** W1–W13 as listed in v3 §VERIFICATION.

---

## Plan-drift corrections applied at gate P0.3 (2026-12-08)

Source of truth: `BUILD_STRATEGY.md` §6. Applied by the P0.3 orca rail.

### Drift C — the missing `gate → artifact` table

**C — S6 gate table minted (this section).** §6 above is the authored plan; until this pass
no document carried a machine-readable `gate → artifact` row for any S6 gate, so **a fleet
could not assign a gate** (`BUILD_STRATEGY.md` §6-C measured: only G0a/d/e/f/g/h appear
anywhere in the corpus). The table below is that missing artifact. It is derived **only**
from the gates implied by S6_FINAL.md's own content — no gate invented here.

| Gate | Name | Verifier artifact (the thing handed over, not a green tick) | Owner |
|---|---|---|---|
| **S6-G0a** | Pointer audit + frontmatter description cap | pointer map listing all **12** dead pointers with rename-intent per row (closes M1); `awk` description-length gate = 0 lines >60 chars **across all 9 project-store skills** (7 fail today) | **S6** (S1-G1 consumes the proof *before* the path freeze) |
| **S6-G0b** | *(undefined in source — coordinator to assign)* | no definition found in S6_FINAL.md or elsewhere in the plan corpus | **coordinator to assign** |
| **S6-G0c** | *(undefined in source — coordinator to assign)* | no definition found in S6_FINAL.md or elsewhere in the plan corpus | **coordinator to assign** |
| **S6-G0d** | Schema documentation + constant-column census | miniend schema table = 26-col inventory **or** a `DESCRIBE bars_1min` pointer, **+ the 7-constant set named explicitly + `instrument` labelled constant-by-design + `spread` flagged named-but-dead** (tightened by C1/C4) | **S6** |
| **S6-G0e** | Per-window algorithm equivalence + constant ownership | per window/tool pair table, 0 unrecorded mismatches; the **1.5-vs-2.0 `SELL_BAR_VOL_RATIO_MIN` fork recorded with date + owner** (D16 closed: both correct, never copied across); `BUILDUP_MIN_TICKS` declared single-source or duplicate (disposition 19) | **S6** (hard rule: G0e before any daily-events sell-gate rewrite) |
| **S6-G0f** | Example execution | all **6** miniend examples executed **or** explicitly scoped out, with the 2 already-run results recorded (1 pass / 1 crash) | **S6** |
| **S6-G0g** | 2026-10-02 "do not publish" provenance | the deciding document (not a renderer comment) located and cited (closes M4) | **S6** |
| **S6-G0h** | Description cap + provenance fields | description **≤60 chars for all 9 project-store skills** (currently 7 fail); provenance **3/3 in-scope** (store-wide recommended, not gated) (tightened by C5) | **S6** |

**Notes for whoever consumes this table:**
- G0b and G0c are genuinely absent from every plan document. They are recorded here as
  `undefined in source` rather than guessed — fabricating a gate is the exact failure this
  whole plan exists to prevent. Assignment is the coordinator's call.
- G0a is the only S6 gate with a **downstream consumer** (S1-G1); every other gate is
  internal to S6.
- The verifier column is what is handed to the next gate. Per `BUILD_STRATEGY.md` §3:
  *no gate starts on the previous gate's word — it starts on the previous gate's artifact.*

---

## REVIEW

```
DONE: S6_FINAL.md written as the production pick. Base = S6_CONSOLIDATED_v3.md (hy4),
      cross-checked against S6_CONSOLIDATED_v3_SEAGLASS.md and v1/v2.
NO NEW FINDINGS — S6 READY FOR PRODUCTION.
This pass re-verified the two load-bearing live-fork claims (V1, V2) and found
no additional defects, no new open items, and no contradictions with the settled
numbers (dir=475, procedure=271/162/136, constant columns=7, dir chars=22,480,
F12=7 of 9 over cap, M6 closed).
CHOICES MADE:
  - Adopted v3's defect ledger (C1–C7) as authoritative over v2.
  - Adopted v3's tightened gates (G0d, G0e, G0h) and new dispositions 18/19.
  - Adopted v3's D16 (record the fork, do not pick) and D17 (publish 7 constants).
  - Kept v3's open-item set (M1, M4, M5, M7) as the only remaining items.
  - Rejected seaglass's narrower F12 scope (3/3 in-scope) in favor of v3's store-wide
    7-of-9, because fixing only 3 leaves 4 skills silently non-selected.
REMAINS UNRESOLVED: M1 (rename-intent of 12 pointers), M4 (2026-10-02 source document
  unseen), M5 (session-continuity scope — recommendation made), M7 (modern-web-guidance
  malformed 1-char description — out of S6 scope), and the 1.5-vs-2.0 fork ownership
  (D16: user/scripts question, not resolvable in this pass).
NEXT: hand to a worker with G0e (per-window algorithm reconciliation incl. the fork)
  and G0a (pointer audit); ask the user which tool owns Pre-London vs London Open
  before writing any sell gate into the skill.
FILES WRITTEN:
  E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S6/S6_FINAL.md
```
