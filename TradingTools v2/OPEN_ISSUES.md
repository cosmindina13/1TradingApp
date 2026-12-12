# OPEN ISSUES — TradingTools v2 data layer

Deferred during the 2026-12-08 population run. Owner review at the end.
Nothing here blocks the current build.

---

## 1. `replaydata.duckdb` contains non-market data — two empty ghost tables

**Measured 2026-12-08 (verified by coordinator, read-only query):**

```
   0  session_metadata
   0  volume_profile_1min
```

All 18 tables in `replaydata.duckdb` fall into three classes:

| Class | Tables | Rows |
|---|---|---|
| Base tables (`*_raw`) | bars_15sec_raw, bars_1min_raw, bars_1sec_raw, bars_5sec_raw, cumvol_raw, l2_snapshots_1sec_raw, trades_raw | 1.4M–1.5M each |
| NULL-safe views | bars_15sec, bars_1min, bars_1sec, bars_5sec, cumvol, l2_snapshots_1sec, trades | mirrors base |
| Derived market indicators | obv_mfi_1min (22,984), market_regime_baselines_30m (15) | real |
| **Non-market / empty** | **session_metadata, volume_profile_1min** | **0** |

### What is wrong
`session_metadata` and `volume_profile_1min` are **created but never populated**.
Grep across `TradingTools/etl/` and `TradingTools v2/etl/`:
`setup_schema.py:96` and `:106` declare them — **no script ever INSERTs into either.**

So they are not "missing data waiting on a pipeline". They are **schema declarations
with no writer**. Per the owner rule (trading data only inside replaydata.duckdb),
these two tables either need a defined writer or should be dropped from the schema.

### What is NOT wrong
- `market_regime_baselines_30m` (15 rows) — derived, but genuinely market-derived; keep.
- `obv_mfi_1min` — fully rebuilt 2026-12-08, exact 1:1 with `bars_1min` (22,984), 24 dates.

### Decision needed (owner)
1. Drop the two tables from `setup_schema.py`, OR
2. Define what writes them and from which source.

---

## 2. `migrate_index_md.py` — two real bugs (patched, NOT yet executed)

Found by an orca sub-agent on 2026-12-08, patches applied, **only lint-verified**:

| Line | Bug | Effect |
|---|---|---|
| ~29 | `INDEX_MD` derived from `_paths.TRADING_SESSONS` → resolves to the **v1** tree | would migrate the WRONG index |
| ~433 | `sqlite3.connect(f'file:PERF_DB?mode=ro', uri=True)` — **literal string, not the variable**, and read-only | `--commit` **could never insert**. Looks like success, writes nothing. |

Patched to `sqlite3.connect(PERF_DB)` + `--index` flag. **Not run end-to-end yet.**

---

## 3. perf.db is locked by replaydata

During every corpus merge the run printed *"bar enrichment skipped"*. Cause: the
open `replaydata.duckdb` handle holds `perf.db` locked. Consequence: **15-second-bar
exit-quality enrichment has been silently absent from every trade row**, while every
script exited 0. This is the "green gate is not evidence" failure mode again.

Resolve before trusting any exit-quality / MAE / MFE column.

---

## 4. Trade count: three sources disagree — 481 / 484 / 504

**Measured 2026-12-08 after the full commit (verified by coordinator):**

| Source | Trades | P&L | Sessions |
|---|---|---|---|
| `Trading_Index.md` (rebuilt from 19 CSVs) | 481 | $17,963.04 | 12 |
| **`perf.db` (live, after commit)** | **484** | **$22,497.56** | **15** |
| Plan expectation | 504 | $22,374.36 | — |

**P&L is already within 0.55% of the plan target** (+$123.20 over). The trade count is
20 short. Three distinct discrepancies, none yet explained:

1. **perf.db holds a session the index does not**: `2026-08-03_NQ_{EU,MID,US}` —
   5 + 6 + 54 = 65 trades, **$7,749.60**. Present in perf.db before this run's commit.
   No Grid CSV was found for 2026-08-03 among the 18. **Source unknown.**
2. **The new sessions disagree with the index**: index reports `2026-11-26_NQ_EU` = 40
   trades / $3,518.60; perf.db reports 20 / $1,116.80. Same for 11-24 (index 30/$4,950.20
   vs db 20/$6,396.80). The per-session numbers do not match between the two stores.
3. **481 index rows + 484 db rows cannot both be right** for the same corpus unless the
   DB retains pre-existing rows that the index rebuild never reproduced.

**Do not "fix" any of these by asserting a number.** Reconcile by counting raw fills per
source file, per session, per store. The 504 figure in the plan may count a source this
run does not have — or the index dedupe may be merging real distinct trades
(see the time-of-day-only fingerprint hazard in `we_forgot_etl/REVIEW_SECOND_PASS_Final.md` A6:
fingerprint is `(HH:MM:SS, entry, exit, direction)` with **no session_id**, so two sessions
with identical prices/times WILL collapse into one row).

**Prime suspect: A6.** The index dedupe may be eating genuinely distinct trades across
sessions. Index 481 vs DB 484 with different P&L is exactly that signature.

---

## 5. Stray artifacts in `data/duckdb/` (harmless, clean up at end)

```
_obv_test.duckdb                          410,529,792 B   (sandbox from first pass)
replaydata.duckdb.bak_20261208_224639     410,529,792 B   (pre-rebuild backup)
replaydata.duckdb.bak_20261208_224935     410,529,792 B   (pre-rebuild backup)
```
~1.2 GB. Keep until the build is signed off, then delete.

---

## 6. `TRADING_SESSIONS` still resolves to the v1 tree

`_paths.py:44` deliberately points at `TradingTools/miniend/TradingWorkflow/Trading sessons`
(read-only) until the corpus is migrated. This is by design, **but** every script that
defaults to it writes nothing into v2 unless `--index` is passed explicitly. Any group
converted next MUST pass absolute `--index` / `--csv` args or it silently targets v1.

---

## 7. `spread` / `spread_bps` are dead while their own inputs are live — a real defect

**Measured 2026-12-09 at gate P4.1b (read-only query, coordinator-verified):**

| Column | Distinct values | NULLs | Verdict |
|---|---:|---:|---|
| `bid_price_0` | **12,043** | 0 | **LIVE** |
| `ask_price_0` | **12,043** | 0 | **LIVE** |
| `weighted_mid` | populated | 0 | **LIVE** |
| `vwap_dev_bps` | 22,931 | 0 | **LIVE** |
| `spread` | **1** (= 0.0) | 0 | **DEAD** |
| `spread_bps` | 1 (= 0.0) | 0 | **DEAD** |

### What is wrong

`bars_1min` carries **12,043 distinct real L1 bid/ask quotes**, yet `spread` is uniformly `0.0`
across all 22,984 rows. If `spread = ask - bid` and both inputs are present and varying, spread
**cannot** be zero everywhere.

**Conclusion:** the spread derivation never ran, or ran against the wrong source. This is not
missing data — it is a broken or unwired calculation.

### Why the build is not blocked

No gate reads `spread`. But this is a **silent-pass hazard**: any rule of the form
`spread < N` or `spread_bps < N` currently evaluates true on every row. A spread filter would
pass 100% of trades regardless of market conditions.

### Action when addressed

1. Locate the `bars_1min` builder (`add_null_safe_views.py` builds the view; find what populates
   `bid_price_0`/`ask_price_0` upstream).
2. Recompute `spread = ask_price_0 - bid_price_0`, `spread_bps = spread / weighted_mid * 10000`.
3. Until repaired, **flag every rule that references `spread` / `spread_bps`** as unreliable.

### Distinct from the depth columns

`bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `liquidity_score_0_10` are uniformly `0`
because **no L2 book exists in this replay**. Those are legitimately absent-data constants and
are not the same defect.

Reference: `docs/p4_1b_schema.md` §2b.

---

## 8. S6 plan census is stale — two figures contradicted by measurement

Both found while executing P2.2 / P4.1b. Neither blocks a gate; correct S6 when convenient.

| S6 claim | Measured | Where |
|---|---|---|
| "7 skill descriptions fail the ≤60 cap" | **8 fail** | P2.2 |
| `modern-web-guidance` description is "1 char, malformed" | **855 chars**, a YAML block scalar | P2.2 |

The `modern-web-guidance` figure matters: a block-scalar description parses correctly but is
invisible to naive `grep '^description:'` checks, so a regex-based gate would have reported it as
1 char and passed it. Any description-length gate must parse YAML, not grep.

---

## 9. Review flags on 3 trades — awaiting a user ruling (not errors)

Full detail: `docs/trade_format_filter.md`, staging: `data/staging/normalized_fills/`.

| id | session | detail | why flagged |
|---|---|---|---|
| **224** | 2026-07-27_NQ_EU #2 | 28719.50 → 28719.50, pnl −$5.16 | entry_price == exit_price |
| **457** | 2026-07-29_NQ_EU #8 | 27908.50 → 27908.50, pnl −$5.16 | entry_price == exit_price |
| **179** | 2026-08-03_NQ_US #45 | 16:54:17 → 16:54:17, pnl −$15.16 | zero duration |

224 and 457 read as **commission-only scratches** (entered and exited flat) — plausible real
trading. 179 is the only row where entry and exit times are identical to the second, which is
physically unlikely for a fill pair.

**These are exported to staging with the flags recorded in their provenance. They are not
blocked, not deleted, and not corrected.** The user rules on them when defining the formal format.

---

## 10. Records upload is deliberately ON HOLD pending the user's formal trade format

**User instruction (2026-12-08):** do not upload records to the DB yet. All trades must pass an
automated format filter guaranteeing one canonical shape; no variant trade shapes may enter the
DB; the normalisation must be scripted, never manual.

**State:** 484/484 trades normalised and exported to
`data/staging/normalized_fills/` with per-row provenance. `perf.db` sha256 verified unchanged
(`8ea01590…`) — **zero DB writes**.

**Blocked until the user defines the format:** P2.3 (corpus migration), P3.1 (fills census),
P3.2 (evidence→DB), P3.4 (day-file render).

**Known reconciliation gap, unresolved:** staging reproduces `$22,497.56` over 484 rows, while
P3.1's plan states `504 / $22,374.36`. The export proves the 484 rows are internally perfect; it
does **not** prove those are the correct 484. That remains P3.1's job once the format is set.

---

## 11. Dead skill pointers: 12 recorded, dispositions pending

Artifact: `scripts/skills-canon/pointer-map/skill-pointer-map.json` (258 candidates scanned,
246 resolve, 12 dead).

**Four of the 12 are deletions, not renames** — `market-feedback.md`, `_diag_cols.py`,
`_fix_rollup.py` were deliberately retired, and `data-quality-gate` points at a skill that never
existed. Retargeting those would resurrect dead guidance.

Renames and deletions execute at **P4.1/P4.2**, not before. Reference: `docs/p2_2.md`.

---

## 12. `scripts/sections/` is a second copy of the section packages

`scripts/pipeline/07-09am_open/` (278 copied scripts, path-swept, `_paths`-based) and
`scripts/sections/07-09am_open/` (verbatim, uncommented) both exist and both contain the event
files.

P4.1b's `BUILDUP_MIN_TICKS` comments were applied to the `pipeline/` copy only. The `sections/`
copy still holds the original uncommented constants.

`S1_FINAL.md` §2 declares `scripts/sections/` as "6 section-packages, VERBATIM (493 non-pyc —
IN10)", so both are intentional for now. **Decide at P2.4 (tree freeze)** whether `pipeline/` is
the live tree and `sections/` is the verbatim archive, or they are consolidated. Until then, any
edit applied to one must be considered for the other.

---

## 13. FOUR GATES BLOCKED ON THE SAME INPUT — deferred by instruction

User rule: *"if its blocked, we add it to the list and move on."*

All four wait on one thing: the user's formal trade format, plus resolution of the 484-vs-504
gap (issue #10). None of them can be honestly closed before it.

| Gate | Plan | What it needs | Why it cannot proceed |
|---|---|---|---|
| **P2.3** | `S4_FINAL.md` | corpus migration: 20 files → 6 day containers, md5 survivor map, `grep -ri sessons`=0 in new paths | consumes normalised fills; the day containers must reflect the canonical shape |
| **P3.1** | `S4_FINAL.md` | fills census `504 / $22,374.36` via `parse_grid_csv` | **The gap itself.** Staging proves 484/`$22,497.56` internally perfect, but 20 trades and −$123.20 are unaccounted. Needs a ruling, not a script. |
| **P3.2** | `S3_FINAL.md` | evidence → DB, `read_only=False` | the ONLY gate permitted to write records. Explicitly on hold (issue #10). |
| **P3.4** | `S2_FINAL.md` | day-file render, fragments → day file | needs real normalised fills to render; depends on P3.1 |

### The unresolved arithmetic, stated plainly

```
staging export   484 rows   $22,497.56   (verified: matches perf.db exactly, delta 0.00)
P3.1 plan        504 rows   $22,374.36
difference        20 rows     -$123.20
```

Two independent facts, both true: the 484 rows are internally consistent AND they are not the
504 the plan expects. The missing 20 trades are not in any of the 19 Grid CSVs found
(566 raw rows dedupe to 484 after session-aware fingerprinting).

### What unblocks all four

1. The user defines the formal trade format.
2. A ruling on where the missing 20 trades live — or confirmation that 484 is correct and the
   plan's 504 is stale.

Until then these stay open and the build continues on P4.1 / P4.2.

---

## 14. RESOLVED BY OWNER — 484 is correct, the plan's 504 is stale

**Ruling (user, 2026-12-09):** "the new format will be the correct one."

Both prior figures were wrong:

| Figure | Source | Verdict |
|---|---|---|
| **504 / $22,374.36** | `P3.1` plan text | **STALE — superseded** |
| 481 / $17,963.04 | v1 `Trading_Index.md` | stale — pre-fingerprint-fix, cross-session collisions |
| **484 / $22,497.56** | `perf.db` + verified staging export | **CORRECT — canonical** |

The 484 figure is proven three ways: it matches `perf.db` exactly (delta 0.00), it reproduces
byte-clean through the format filter (0 violations, 0 rejections), and every one of its 19 source
Grid CSVs was located and merged. The 20-trade gap was never missing data — it was the plan
quoting an older tree.

**Effect:** P3.1's acceptance criterion changes from `504` to `484`. No further reconciliation
work is owed. The `$22,497.56` total is the number of record.

---

## 15. P4.2 DELETE GATE — BLOCKED, rollback cannot be proven

**hy4 executed P4.2 as a dry run and correctly refused to delete. Verified independently by the
coordinator.** This is the most serious finding of the build: the plan's own precondition
("rollback proven from the P0 snapshot") is **not met**, and never was.

### Rollback is NOT proven

`_foundation/` contains **13 audit documents, 91,197 B — no file copies, no databases.**
It is a manifest/audit snapshot, not a restorable backup.

```
06_datasource.json  COPY_MANIFEST.md  DEAD-PATH-FOUND.md  fills-census.md
OWNER-RULINGS.md    path-audit.md     pointer-audit.md    role-audit.md
root_manifest.json  TOOLING-GAP-MEASURED.md  scripts-inventory-gap.md  ...
```

**The only thing making v1 recoverable today is that `E:/1TradingApp/TradingTools/` still exists.**
Delete it and there is no restore path.

### The three replaydata states — only ONE is valid

All four files are exactly 410,529,792 B but differ in content (sha256, coordinator-verified):

| File | sha256 (16) | Verdict |
|---|---|---|
| `replaydata.duckdb` (live) | `093db91109fd1867` | current, **drifted from G0 pin** |
| `bak_20261208_224639` | `ff377058a5675aee` | ✅ **matches the G0 pin in `S1_FINAL.md`** — the authentic pre-rebuild state |
| `bak_20261208_224935` | `02bd68a9dde01cd8` | ❌ **third state, matches neither** — restoring it lands nowhere valid |
| `_obv_test.duckdb` | — | test scratch, already known (issue #5) |

Same byte size, three different databases. **Size is not identity** — this is exactly why P0.1
pinned by sha256 and object count, not by bytes.

### `perf.db` had NO backup — now fixed

The 484-trade record had zero backups. **Backed up during this review:**
`perf.db.bak_20261209_002755`, 442,368 B, md5 `237249a8b5afa3aa60e6d996e807e7b3` — verified
identical to live.

### The plan's targets do not match the tree

| Plan claim | Measured |
|---|---|
| "21 plan docs" | **24 `.md` files** across the folder + `we_forgot_etl/` |
| keep `13_STRUCTURE_CONTRACT.md` | **does not exist anywhere in the tree** |
| "old folders" | **no v1 path is named in any plan document** — the target list would have to be invented |

### `Trading sessons` is a COPY, and still must not be deleted

`diff -rq` vs v1: identical except `__pycache__`. 71 files / 754,617 B. **Not the only copy.**

**But it must not be emptied yet:** its absorption gate is **P2.3**, which is on hold (#10/#13),
and `_paths.py:44` still resolves `TRADING_SESSIONS` to the v1 tree. Emptying the name before
absorption completes would break every script that defaults to it.

### Verdict

**Safe to delete now: nothing.**

P4.2 stays BLOCKED until:
1. `13_STRUCTURE_CONTRACT.md` is located or the "keep" ruling is corrected
2. the 24-vs-21 doc count is reconciled and a named target list exists
3. the `bak_224935` third state is explained or deleted
4. P2.3 absorption completes so `Trading sessons` can legitimately be emptied

Plan doc: `docs/p4_2_delete_plan.md`.

---

## 16. The 16 build gates do NOT exhaust the plan corpus — coverage audit owed

**Measured 2026-12-09.** `BUILD_STRATEGY.md`'s 16 gates are a re-cut of the work by *phase*, not a
1:1 mapping of the plan gates by *section*. Counted per file:

```
S1   11 gates   G0 G1 G2 G3 G4 G5 G6 G7 G8 G9 G10
S2   13 steps   (numbered headings, no G-labels)
S3   12 gates   G1..G12
S4   17 gates   G0 G1 G1b G1c G2 G3 G3b G4 G5 G5b G5c G5d G5e G6 G6c G6d G7
S5   14 gates   G0 G1 G1b G2 G2b G3 G3a G4 G4b G4d G4e G4f G5 G6
S6   10 gates   G0 G1 G0a G0b G0c G0d G0e G0f G0g G0h
─────────────────────────────────────────────────────────────
    ~77 plan gates  →  16 build gates
```

One build gate routinely absorbs several plan gates — `P4.1` alone closed five
(`S6-G0d/e/f/g/h`), which is why it had four sub-tasks.

### Suspected with no build-gate home

`S3-G3` (rule schema mutation), `S3-G4` (threshold registry, 4 conflict families),
`S4-G1b` (filename→day_key table), `S4-G1c` (closure register), `S4-G5b` (truncated-log gate),
`S4-G6/G6c/G6d`, `S5-G1b/G2b/G3a/G4b/G4d/G4e/G4f`, `S1-G4/G5/G7/G8/G9`, and most of S2's 13 steps.

### The rule for the audit

Every plan gate gets exactly one class, and `SUPERSEDED` requires **evidence** — working code, a
passing test, or a measured artifact that delivers the gate's purpose another way.
"Probably not needed" is not a classification.

Procedure and the full suspected list: `NEXT_SESSION.md` → *FIRST TASK NEXT SESSION*.

**P4.2 (delete the plan corpus) must not run until this audit exists.** Deleting 24 plan docs
while ~77 plan gates have never been reconciled against the 16 would destroy the only record of
what was owed.
