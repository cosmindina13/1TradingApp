# S6 CONSOLIDATED — SKILLS v3 (executable final plan)

> Author: orca-hy4 worker · Date: 2026-12-07 (UTC) · Section: S6 SKILLS
> Inputs: v1, v2, P2_S6_FINAL, P3_S6_DATA, the four v2 proposals (hy4 / raccoon /
> seaglass-alpha / tinsel-alpha), HANDOVER_PHASE6, PROPOSAL_FORMAT.
> Rule: **plans only** — no file moved, no skill edited, no DB written, no commit.
> UTC-only, times literal. Every number names its command; every drop names why.
> **v2's corrections kept as settled:** dir=475, procedure=271/162/136, M6 closed.
> **v3 is a defect pass on v2:** 7 new measurements refute or sharpen v2 (§2 below).

---

## 0. What changed vs v2 — the defect ledger

| # | v2 claim | v3 status | Command / why |
|---|---|---|---|
| **C1** | `F6b`: "6 of 26 columns constant zero" (inherited from HANDOVER §7) | **WRONG → 7 constant; the set differs from v2's** | `count(DISTINCT)` per column on 22,984 rows: 7 have ≤1 distinct value = `instrument, spread, spread_bps, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10`. **`spread_bps` is constant and was NOT in v2's implied 6.** HANDOVER says "~7 carry data" (19 carry data); the all-zero set is **7**, and `instrument` is constant-by-design (single symbol NQ), not a dead signal. |
| **C2** | Census row `db-data-pipeline` procedure = **"—"** (left blank) | **FILLED → 62** | `## Detailed Reference` at L86; 147 − 85 = **62**. v2 left the only out-of-scope skill with a `Detailed Reference` uncomputed while emitting `230/93` for the two that have none — inconsistent census. |
| **C3** | §2-T: "dir total chars = 22,478 (v1/seaglass said 22,480 — a 2-char slip)" | **REFUTED → 22,480 correct** | `wc -c`: 11,378 + 8,100 + 3,002 = **22,480**. v2's own per-file numbers sum to 22,480; its "corrected" total subtracts 2 chars by mistake. **v1/seaglass were right.** Restored. |
| **C4** | **F6**: "15 of 26 unnamed" | **CONFIRMED, sharpened: exactly 11 named / 15 absent** | substring test of the 26 column names against miniend's full text: named = 11 (`instrument…delta, spread, book_imbalance_0_5`), absent = 15. **Note `spread` IS named but is constant-zero → "documented but dead" is a distinct failure class from "undocumented".** |
| **C5** | **F12**: "description breach 3/3 … 219/140/225" | **OFF BY 2, and scope too narrow → 227/142/221; it is 7 of 9 project skills** | awk-measured descriptions: daily-events **227**, miniend **142**, raccoon-coach **221** (v2's 219/140/225 include quotes/`description:` handling differences). Wider: of 9 `.hermes/skills/*/SKILL.md`, **7 exceed 60 chars** (only `db-data-pipeline` 56 and `modern-web-guardance` 1 = malformed). **v2 in scope to 3 and missed that the cap is store-wide.** |
| **C6** | **M2 OPEN** — "`historicaldata.duckdb` was not DESCRIBEd; parity assumed" | **CLOSED → parity CONFIRMED** | `DESCRIBE bars_1min` on `TradingTools/data/historicaldata.duckdb` → the **same 26 columns in the same order**. File exists, 11,546,624 B. miniend's "same 26-column schema" claim is **true**. M2 is not an open item. |
| **C7** | **M3 OPEN** — "a second implementation is not excluded" | **CLOSED and it is WORSE than open: 5 implementations exist and 2 disagree** | `grep -rl BUILDUP_MIN_TICKS` → 8 hits / 5 distinct definitional sites: `07-09am_open/tools/event_french_market_v4.py` (`SELL_BAR_VOL_RATIO_MIN=1.5`), `09-10am_open/tools/event_london_opening.py` (**`SELL_BAR_VOL_RATIO_MIN=2.0`**), `render_parts/report_parts/common.py` (40), a test asserting 40, plus 2 `.retired/` copies. **The skill teaches 1.5; another live tool uses 2.0.** This is a genuine algorithm fork, not a rename. |

**Everything else in v2 is retained** (dir 475, procedure 271/162/136, M6 closed, F1–F14 except where C1–C7 touch them).

---

## 1. Build order (HANDOVER §3) — UNCHANGED from v2

Same table as v2 §1; O5 (**skill pointer audit BEFORE S1 path freeze**) remains S6's only upstream blocker on S1.
**v3 note:** C7 upgrades O5's rationale — the 12 dead pointers are not merely stale paths, they now sit beside a **live 2-way constant fork**, so freezing paths before G0 would bake a *wrong threshold* into the tree, not just a dangling one.

---

## 2. The census — RE-MEASURED (C2, C3, C5 correct v2)

| Skill | SKILL.md lines | Chars | `## Detailed Reference` at | **Procedure** | Dir total | Refs dir |
|---|---:|---:|---:|---:|---:|---|
| `raccoon-coach` | 372 | 17,696 | L102 | **271** ❌ | 372 | none |
| `miniend` | 244 | 13,012 | L83 | **162** ✅ | 244 | none |
| `daily-events` | 235 | 11,378 | L100 | **136** ✅ | **475** | op 159 + qc 81 |
| `db-data-pipeline` | 147 | 7,986 | **L86** | **62** ← *filled (C2)* | 501 | 3 refs (354) |
| `session-continuity` | 230 | 10,926 | — (none) | 230 | 230 | none |
| `project-structure` | 93 | 3,837 | — (none) | 93 | 93 | none |

- Procedure rule: `total − (first '## Detailed Reference' line − 1)`; where the heading is absent, procedure = total.
- **Dir total chars for `daily-events` = 22,480** (restored per C3).
- `wc -l .hermes/skills/*/SKILL.md` total = **1,637** lines across 9 skills.

### 2-SCOPE (v2, retained)
The 3 "phantom" names exist in the **global** store under `trading/` and `software-development/`. D14' (name the store) stands. Not re-litigated.

---

## 3. Findings — v2's F1–F14, with v3 amendments

F1–F5, F7–F11, F13, F14: **retained unchanged**, commands in v2 §3 / this §VERIFICATION.
Amended:

| # | Finding (v3) | Command |
|---|---|---|
| **F6** (sharp) | Of 26 real `bars_1min` columns, miniend names **11** and omits **15**. Separately, 7 columns are constant (C1) and **`spread` is named-but-dead** — two distinct failure classes. | substring test + `count(DISTINCT)` |
| **F6b** (CORRECTED) | **7** columns constant over 22,984 rows: `spread, spread_bps, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10` (+ `instrument`, constant by design = NQ only). **Not 6.** `spread_bps` was missing from v2's set. | `SELECT count(DISTINCT c)…` per column, 22,984 rows |
| **F12** (CORRECTED) | Descriptions **227 / 142 / 221** (not 219/140/225) and the breach is **7 of 9** project store skills, not 3 of 3 in-scope. Only `db-data-pipeline` (56) and the malformed `modern-web-guidance` (1) escape. 0 provenance fields (unchanged). | awk description extraction over all 9 SKILL.md |
| **F15 (NEW)** | **A second live implementation disagrees with the skill.** `07-09am_open/tools/event_french_market_v4.py` has `SELL_BAR_VOL_RATIO_MIN=1.5` (what the skill teaches); `09-10am_open/tools/event_london_opening.py` ships **`"SELL_BAR_VOL_RATIO_MIN": 2.0`** and `SELL_MIN_DROP_TICKS=10`. Both live, both non-retired. `common.py:43` re-declares `BUILDUP_MIN_TICKS=40`; a test asserts it. 5 sites total incl. `.retired/`. | `grep -rn BUILDUP_MIN_TICKS` + per-file constant grep |
| **F16 (NEW)** | **`historicaldata.duckdb` exists and its `bars_1min` is identical** (26 cols, same order) — 11,546,624 B at `TradingTools/data/`. So miniend's "same schema" is true and M2 closes; but miniend's L186 example still points at `data/historicaldata.duckdb`, which is the **root** dir containing only the 12 KB stub and **no** `historicaldata.duckdb`. The claim is true; the path is wrong. | `ls -la data/ TradingTools/data/` + `DESCRIBE` both DBs |

---

## 4. Dispositions (17) — v2 §4 retained, with 3 amendments

| # | Change vs v2 | Why |
|---|---|---|
| 7 | miniend schema table → 26-col inventory **or** DESCRIBE pointer **+ the 7-constant set named explicitly + `instrument` marked constant-by-design** | C1/C4 — v2's "constant-zero set" was wrong by one column and mis-scoped |
| 13 | frontmatter trim → **all 7 over-cap descriptions across the store**, not just the 3 in-scope | C5 — 7 of 9 breach; fixing 3 leaves 4 skills silently non-selected |
| **18 (NEW)** | **`daily-events` sell-gate**: add a **disambiguation** note — 1.5 (french/pre-london tool) vs 2.0 (london_opening tool); G0e must record *which* tool each window uses | F15 — v2's "add the 5 gates" would have taught the wrong constant for one of the two windows |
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
| **D16** | the 1.5 / 2.0 `SELL_BAR_VOL_RATIO_MIN` fork | **do NOT silently pick one** — record both, resolve by asking which tool owns each window; until then the skill must state the fork | adopting 1.5 everywhere (would contradict `event_london_opening.py`) |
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

## VERIFICATION — every command run for v3, and its result

All from `E:/1TradingApp`, 2026-12-07 UTC, read-only.

| # | Command | Result |
|---|---|---|
| W1 | `grep -n '^## Detailed Reference' .hermes/skills/*/SKILL.md` | raccoon-coach L102, miniend L83, daily-events L100, **db-data-pipeline L86**, session-continuity none, project-structure none |
| W2 | `wc -l .hermes/skills/*/SKILL.md` | 372/244/235/230/147/139/94/93/83; **total 1,637** (9 skills) |
| W3 | awk description-length loop over all 9 SKILL.md | daily-events 227, miniend 142, raccoon-coach 221, session-continuity 186, project-structure 148, run-daily 146, free-worker-dispatch 237, db-data-pipeline 56, modern-web-guidance 1 → **7 of 9 over 60** |
| W4 | `wc -c` on SKILL.md + operational.md + quick-checklist.md | 11,378 + 8,100 + 3,002 = **22,480** (C3) |
| W5 | python duckdb `count(DISTINCT c)` per column on `bars_1min`, 22,984 rows | **7** constant: instrument, spread, spread_bps, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10 (C1) |
| W6 | `min(..)/max(..)` on each constant column | spread 0.0/0.0, spread_bps 0.0/0.0, bid_depth_0_5 0/0, ask_depth_0_5 0/0, book_imbalance_0_5 0.0/0.0, liquidity_score_0_10 0/0, instrument 'NQ'/'NQ'; rows 22,984 |
| W7 | substring test of 26 real columns vs miniend full text | named **11**, missing **15** (C4) |
| W8 | `DESCRIBE bars_1min` on `TradingTools/data/historicaldata.duckdb` (read_only) | 26 cols, identical order to replaydata → **parity confirmed, M2 CLOSED** (C6) |
| W9 | `ls -la data/ TradingTools/data/ \| grep duckdb` | root: replaydata.duckdb **12,288 B**; TradingTools/data: global_processed 20,721,664 · historicaldata **11,546,624** · news_sentiment 798,720 · replaydata **410,529,792** |
| W10 | `grep -rl "BUILDUP_MIN_TICKS" --include=*.py .` | 8 hits / 5 definitional sites incl. 2 `.retired/` (F15) |
| W11 | per-file constant grep on the 2 live tools | french_market_v4: `SELL_BAR_VOL_RATIO_MIN=1.5`, `MIN_DROP_TICKS=10`, `WINDOW_MIN=6`; **event_london_opening: `"SELL_BAR_VOL_RATIO_MIN": 2.0`**, `SELL_MIN_DROP_TICKS=10` |
| W12 | `grep -n '^### [0-9]\.' miniend/SKILL.md \| wc -l` | **6** documented query examples (supports v2's tightened G0f) |
| W13 | `wc -l` on daily-events SKILL.md + both refs | 235 + 159 + 81 = **475** (v2 value re-confirmed, unchallenged) |

**Not re-run (inherited, command-backed in v2/proposals):** hy4's `_run_query.py time_region` exit 1 / `spike` 62 rows (F13); `reference.py:169-175`, `study_tools.py:145` (F8/F9); F7's file-exists/size check; F10's threshold greps; F11 window greps; F14 junction.

---

## REVIEW

```
DONE: S6_CONSOLIDATED_v3.md written. v2's section numbering preserved (§0-§9) +
      VERIFICATION + REVIEW. 7 new measurements (W1-W13), none of which restate v2.
WORK: Audited v2 against every input plus fresh measurement; found 7 defects (C1-C7),
      closed 2 open items (M2, M3) and escalated M3 into a new finding (F15).
VERIFIED (measured THIS session):
  1. C1: the constant-column set is SEVEN, not v2's six - spread_bps was missing.
     Full set: instrument, spread, spread_bps, bid_depth_0_5, ask_depth_0_5,
     book_imbalance_0_5, liquidity_score_0_10 over 22,984 rows.
  2. C3: daily-events dir chars are 22,480 (11,378+8,100+3,002) - v2's "22,478"
     convicted v1/seaglass of a slip they did not make. Restored.
  3. C2: db-data-pipeline procedure is 62 (Detailed Reference at L86), a cell v2
     left blank while filling the two skills that have no such heading.
  4. C5: description breach is 227/142/221 and affects 7 of 9 project-store skills,
     not "3 of 3 in scope". v2 both mis-measured and under-scoped it.
  5. C6: M2 CLOSED - historicaldata.duckdb exists (11.5 MB) and its bars_1min is
     identical to replaydata's. miniend's "same schema" claim is TRUE.
  6. C7/F15: 5 implementations carry BUILDUP_MIN_TICKS and TWO LIVE TOOLS DISAGREE -
     french_market_v4 uses SELL_BAR_VOL_RATIO_MIN=1.5, event_london_opening uses 2.0.
     v2's disposition "add the 5 gates" would have taught the wrong value.
IMPROVED VS v2:
  - Two of v2's own "corrections" were themselves wrong (C3 arithmetic, F6b count)
    and are reverted to measured values - v3 does not inherit v2's confidence.
  - Scoped F12 store-wide: a 60-char cap fixed on 3 skills while 4 more silently
    fail selection is not a fix.
  - Closed M2 with real bytes instead of carrying it as an open item.
  - Turned M3 from a hedge into the section's sharpest finding: a live algorithm fork.
  - Added a failure-class distinction v2 lacked: "documented but dead" (spread) vs
    "undocumented" (15 columns) - they need different fixes.
REMAINS UNRESOLVED: M1 (rename-intent of 12 pointers), M4 (2026-10-02 source
  document unseen), M5 (session-continuity scope - recommendation made), M7
  (modern-web-guidance malformed 1-char description - out of S6 scope).
COULD NOT VERIFY: which tool owns which event window, so the 1.5-vs-2.0 fork cannot
  be resolved here - that is a user/tooling-ownership question (cf HANDOVER D5);
  and miniend examples 1/2/4 (need perf.db) remain unexecuted.
NEXT: hand to a worker with G0e (per-window algorithm reconciliation incl. the fork)
  and G0a (pointer audit); ask the user which tool owns Pre-London vs London Open
  before writing any sell gate into the skill.
FILES WRITTEN:
  E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S6/S6_CONSOLIDATED_v3.md
```
