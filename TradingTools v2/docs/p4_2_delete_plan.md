# P4.2 — Delete gate (`S1-G10`) — PLAN ONLY, NOT EXECUTED

**Gate:** P4.2 (STRUCTURE, `S1-G10`) · **Status:** **BLOCKED — plan written, rollback NOT fully proven**
**Date:** 2026-12-09 UTC · **Executed:** nothing. No `rm`, no `mv`, no writes to any DB, no git.

> The plan's own verifier is *"rollback proven from the P0 snapshot; manifest sign-off."*
> Measurement shows rollback is **provable for files but NOT currently provable for the DB**.
> Per the hard rules, this gate stops at the plan. **The user approves deletion explicitly.**

---

## 1. Rollback proof — MEASURED

### 1a. P0 snapshot — PRESENT AND READABLE ✅

Location: `TradingTools v2/_foundation/`

```
13 files   91,197 B
```

| File | Size | Readable |
|---|---:|---|
| `06_datasource.json` | 3,636 | ✅ |
| `06_datasource.tsv` | 403 | ✅ |
| `COPY_MANIFEST.md` | 5,306 | ✅ |
| `COPY-PROBE-RESULT.md` | 403 | ✅ |
| `DEAD-PATH-FOUND.md` | 3,180 | ✅ |
| `fills-census.md` | 10,783 | ✅ |
| `OWNER-RULINGS.md` | 4,854 | ✅ |
| `path-audit.md` | 11,462 | ✅ |
| `pointer-audit.md` | 26,515 | ✅ |
| `role-audit.md` | 12,057 | ✅ |
| `root_manifest.json` | 729 | ✅ |
| `TOOLING-GAP-MEASURED.md` | 2,697 | ✅ |
| `scripts-inventory-gap.md` | 6,128 | ✅ |

**Content:** this is the **G0 audit + 12 copied scripts' sha256 manifest** (see `COPY_MANIFEST.md`
— 12 files, 3,929 lines Python, 12/12 byte-match source-vs-copy). It is an **AUDIT/MANIFEST
snapshot, NOT a file backup tree.** It does **not** contain copies of the corpus, plan docs, or
any DB. Restoring a deleted *file* from `_foundation/` is impossible; it can only *prove* a file
was correct at G0.

### 1b. DB backups — PRESENT, but **HASHES DO NOT MATCH** ❌

`data/duckdb/` measured (read-only sha256, full file):

| File | Bytes | sha256 |
|---|---:|---|
| `replaydata.duckdb` (**LIVE**) | 410,529,792 | `093db91109fd1867e9a73c92e599827c20a6c92e5b550af6aa4c7b6218b2558f` |
| `replaydata.duckdb.bak_20261208_224639` | 410,529,792 | `ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01` |
| `replaydata.duckdb.bak_20261208_224935` | 410,529,792 | `02bd68a9dde01cd8d9d6938f6dacbaeeb323421b77a52f00a6622596cd729b1b` |
| `_obv_test.duckdb` | 410,529,792 | `4566c29e67a5e42e4ea68c8fc258d98eccf186607248c3af37e265071d6f6278` |
| `perf.db` | 442,368 | `8ea01590a3f9e8ab53d555f96d6398d4708e78cd6c9858fd59f440c394ed2800` |

Three findings, all **blocking** for the "rollback proven" clause:

1. **`bak_224639` == the G0 pinned hash.** `ff377058…` is exactly the value `S1_FINAL.md` G0
   records as the datasource pin (`sha256 ff377058…`, 410,529,792 B, 18 objects). **This backup
   is authentic and is the pre-rebuild state.** ✅ It is the correct rollback source.
2. **The LIVE DB has drifted.** Live `093db911…` ≠ `ff377058…`. The G0 clause *"DB re-hashed =
   G0 value"* and G8's *"raw `replaydata` sha256 unchanged"* are **currently FALSE**. The DB was
   written after the backup (live mtime 22:51 vs backup 22:49).
3. **`bak_224935` is a THIRD hash** (`02bd68a9…`), differing from both the live DB and the G0 pin.
   The task brief calls this file "the DB backup", but it is **not** the G0-pinned state.
   Restoring *this* file would move the DB to a state matching neither G0 nor live.
   **Which state is canonical must be ruled on before any restore.**

`OPEN_ISSUES.md` #5 lists `bak_20261208_224935` at 410,529,792 B — the **size matches exactly**,
which is why it passed prior eyeball checks; **size alone never proved it. All four 410 MB files
are byte-identical in length and differ in content.** Any future "the backup is fine" claim that
cites only size is void.

### 1c. Exactly what would need restoring, and from where

| Deleted thing | Restore source | Provable today? |
|---|---|---|
| 21 plan docs (§2c) | **NONE** — not in `_foundation/`, not in any backup | ❌ **NO** |
| `Trading sessons/` corpus (71 files) | identical copy in v1 `TradingTools/miniend/TradingWorkflow/Trading sessons` (verified `diff -rq` → identical except `__pycache__`) | ✅ yes, while v1 lives |
| Old v1 folders | the v1 tree `E:/1TradingApp/TradingTools/` still exists in full | ✅ yes, while v1 lives |
| `replaydata.duckdb` | `bak_224639` (= verified G0 pin `ff377058…`) | ⚠️ yes, **but restores to G0 state, discarding post-G0 writes** |
| `perf.db` | **NO .bak exists** — only the live file | ❌ **NO** |

**VERDICT: rollback NOT proven.**
- Files: recoverable **only because v1 still exists** — not because of the P0 snapshot. The plan
  assumes v1 is gone at G10; once it is, only the audit manifests remain.
- Plan docs: **zero backup.** Deleting them is irreversible on day one.
- DB: recoverable to the **G0** state only, and the live DB has already drifted from it. No backup
  of the current live state, and none of `perf.db`.

**Nothing was deleted, so nothing needs restoring today.**

---

## 2. Inventory — what the delete gate WOULD remove

### 2a. Old folders

The v1 tree `E:/1TradingApp/TradingTools/` is **still fully present**. `root_manifest.json`
declares 47 nodes in **v2 only** and names **no v1 path** — so the plan specifies *which* old
folders only as "old folders". **No v1 folder is enumerated by name anywhere in the plan set.**
Deleting "old folders" today would mean inventing the target list.

### 2b. `Trading sessons` — ⚠️ **IS THE ONLY LIVE-REFERENCED COPY — DO NOT DELETE**

Two instances exist in v2:

| Path | Files | Bytes | Nature |
|---|---:|---:|---|
| `data/raw/TradingWorkflow/Trading sessons` | 71 | 754,617 | **COPY** of v1 (verified identical, §1c) |
| `data/raw/TradingWorkflow/Old TradingSessons` | 6 | 76,052 | second sub-tree, also present in v1 |

Composition of the 71: **45 `.json`** (findings — `2026-07-30…2026-08-18` event/phase pairs),
**20 `.md`**, **6 `.py`**.

**Answer to the "source or copy?" question: it is a COPY** — `diff -rq` against v1 returns only a
`__pycache__` difference. So content-wise it is *not* the only copy.

**But it must still NOT be deleted, for three measured reasons:**

1. **`OPEN_ISSUES.md` #6** — `_paths.py:44` points `TRADING_SESSIONS` at the **v1** tree by design
   until corpus migration. The v2 dir is the migration *target-of-record*.
2. **P2.3 is BLOCKED** (`OPEN_ISSUES.md` #10 / #13) on the user's formal trade format. `S1_FINAL.md`
   **G7** requires `Trading sessons/` emptied *by migrating its content into*
   `miniend/archive/old-model/` first. That migration has **not happened**. Deleting now destroys
   the migration input.
3. The plan's own text says **"empty the `Trading sessons` name"** — that is a **rename after
   absorption**, i.e. empty *because content moved out*, not empty *because content was deleted*.
   No absorption has occurred.

`p2_4.md` confirms: 3 of its 6 exempt `sessons` tokens are this exact directory, exempt precisely
because it is "copied v1 corpus — real source dir name", to be absorbed at **P2.3, not here**.

### 2c. The 21 plan docs — ⚠️ **CANNOT BE IDENTIFIED — TARGET DOES NOT EXIST**

Measured searches across the whole v2 tree:

```
find . -name "*.md" | grep -E "/[0-9]{2}_"   →  0 matches
find /e/1TradingApp -iname "*STRUCTURE*" or "*CONTRACT*.md"  →  0 hits in v2
```

- **No file matching `NN_*.md` (01–12) exists anywhere in v2.** Zero.
- **`13_STRUCTURE_CONTRACT.md` DOES NOT EXIST.** The gate is defined as "delete 21 docs
  **keep 13_STRUCTURE_CONTRACT.md**" — but there is no 13 to keep and no 01–12 to tombstone.
  `root_manifest.json` *declares* a `_plan` node whose role string says
  `13_STRUCTURE_CONTRACT.md (survives G10)`, yet `_plan/` on disk holds only
  `briefs/` and `manifests/` (each a lone `.role` file) — **no contract file.**
- The plan set that *does* exist is **22 top-level docs**, not 21:
  `Plans/Approved plan (not started)/Trading PRODUCTION/` holds `S1…S6_FINAL.md`, `BUILD_STRATEGY.md`,
  `BUILD_OVERVIEW.html`, `CROSS_SECTION_SYNTHESIS.md`, `MANIFEST.md`, `PLAN_RELATIONSHIP.md`,
  `PROGRESS.md`, `PROGRESS-CHECK-2026-12-08.md`, `RESTRUCTURE-PLAN-UPDATE.md`, `ANSWERS-Q1-Q2.md`,
  `ANSWERS-Q3.md`, `Imp DECISIONS-IMPORT-ROOT.md` + 8 docs under `we_forgot_etl/`.

**If those 22 are the intended 21, the count is off by one and which one survives is undeclared.
Executing "delete 21 plan docs" today would be deletion by guesswork, of files that have no backup.**

Duplication check: these plan docs are **not** duplicated in `_foundation/` and **not** in any
`.bak`. **No backup exists anywhere.** Deletion is irreversible.

---

## 3. Safe now vs must wait

### ❌ NOT SAFE — nothing in this gate is safe to execute today

| Item | Blocker |
|---|---|
| 21 plan docs | **Target set does not exist / count is 22 not 21 / zero backup** |
| `13_STRUCTURE_CONTRACT.md` | **Absent** — cannot "keep" a file that isn't there |
| `Trading sessons/` | **P2.3 (#10/#13) blocked**; G7 absorption not done; `_paths.py:44` still points at v1 |
| Old folders | **No v1 path is named anywhere** — the list would be invented |
| `data/duckdb/*.bak` cleanup | Would destroy the only verified G0-state copy; issue #5 says *"keep until sign-off"* |
| DB restore to `bak_224935` | ⚠️ **DO NOT** — it is a third hash, neither G0 nor live |

### ⚠️ Not safe, but close — unblock by ruling only

- **`replaydata.duckdb` drift** (live `093db911…` vs G0 `ff377058…`): needs an owner ruling on
  whether post-G0 writes are legitimate. If they are, **take a fresh backup before any G10 action**,
  and update the G0 pin. Currently no backup preserves the live state.
- **`perf.db` has NO backup at all** — `8ea01590…`, 442,368 B, 484 trades. Before anything else
  touches this tree, `cp perf.db perf.db.bak_<utc>`. **This is the single highest-risk item.**
- **`bak_224935` provenance unknown** — three different DBs, same size.

---

## 4. Exact command sequence that WOULD run — once approved

Every step below is **gated**. Nothing runs until the prerequisites above it close.

### Stage 0 — close the rollback gaps (do this BEFORE any delete; no delete involved)

```bash
cd "E:/1TradingApp/TradingTools v2"

# 0.1  Backup perf.db — the only unbacked DB. HIGHEST PRIORITY.
cp -n data/duckdb/perf.db "data/duckdb/perf.db.bak_$(date -u +%Y%m%d_%H%M%S)"

# 0.2  Snapshot the CURRENT live replaydata state (preserves post-G0 writes)
cp -n data/duckdb/replaydata.duckdb "data/duckdb/replaydata.duckdb.bak_$(date -u +%Y%m%d_%H%M%S)"

# 0.3  Cold-copy the 22 real plan docs to a P4.2 rollback dir — they have NO backup today
mkdir -p _rollback_p4_2/plans
cp -a "Plans/Approved plan (not started)/Trading PRODUCTION/." _rollback_p4_2/plans/

# 0.4  Verify the copies before anything is removed (compare counts, then hash a sample)
diff -rq "Plans/Approved plan (not started)/Trading PRODUCTION" _rollback_p4_2/plans
```

### Stage 1 — owner rulings required (cannot be scripted)

1. Enumerate the old v1 folders by name (the plan names none).
2. State whether 21 = the 22 existing plan docs minus which survivor.
3. Rule on `replaydata.duckdb` drift: is `093db911…` (live) or `ff377058…` (G0) canonical?
4. Unblock P2.3 (issue #10) so `Trading sessons/` content can be **absorbed**, not deleted.

### Stage 2 — the deletes (only after 0.x + 1.x all closed)

```bash
cd "E:/1TradingApp/TradingTools v2"

# 2.1 Plan docs — ONLY against an explicit written list, never a glob
for f in <EXPLICIT-LIST-FROM-RULING-2>; do rm -v "$f"; done

# 2.2 Old v1 folders — ONLY after absorption, and only with absolute paths
rm -rf "E:/1TradingApp/TradingTools/<EXPLICIT-PATH-FROM-RULING-1>"

# 2.3 Trading sessons — EMPTY BY ABSORPTION ONLY. Verify empty first, then remove the name.
#     Gate: G7 must have moved content into miniend/archive/old-model/ and _paths.py:44 repointed.
test -z "$(ls -A 'data/raw/TradingWorkflow/Trading sessons')" \
  && rmdir "data/raw/TradingWorkflow/Trading sessons" \
  || echo "REFUSED: Trading sessons is not empty — absorption incomplete"

# 2.4 Stray .bak cleanup — ONLY after final manifest sign-off (OPEN_ISSUES #5)
# rm -f data/duckdb/_obv_test.duckdb data/duckdb/replaydata.duckdb.bak_*
```

### Stage 3 — verification after each delete

```bash
C:/Python314/python.exe tests/test_tree_frozen.py    # must still exit 0
# re-hash and record every surviving DB; compare to Stage-0 values
```

---

## 5. Rollback procedure if a delete must be undone

```bash
# plan docs   → cp -a _rollback_p4_2/plans/. "Plans/Approved plan (not started)/Trading PRODUCTION/"
# sessons     → cp -a "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/." \
#                 "data/raw/TradingWorkflow/Trading sessons/"        (valid only while v1 exists)
# replaydata  → cp data/duckdb/replaydata.duckdb.bak_<Stage-0-UTC> data/duckdb/replaydata.duckdb
#               (to G0 instead: use bak_20261208_224639 — verified ff377058…)
# perf.db     → cp data/duckdb/perf.db.bak_<Stage-0-UTC> data/duckdb/perf.db
```

---

## 6. Summary

- **Rollback proven:** **NO.** Files are recoverable only because **v1 still exists**, not via the
  P0 snapshot. Plan docs have **no backup of any kind**. `perf.db` has **none**. The live DB has
  **drifted from the G0 pin**, and `bak_224935` is a third unmatched state.
- **21 plan docs:** **do not exist.** No `NN_*.md` in the tree; `13_STRUCTURE_CONTRACT.md` absent.
  The real corpus is 22 docs with zero backups.
- **`Trading sessons`:** a verified **copy** of v1 (so not the only bytes), but **must not be
  deleted** — its absorption gate (G7/P2.3) is blocked and `_paths.py` still depends on the name.
- **Nothing was deleted, moved, or written; no DB was touched; git was not run.**
- **STATUS: BLOCKED.** Gate P4.2 cannot pass its own verifier. Recommend closing Stage 0 +
  Stage 1 first; then re-run this gate.
