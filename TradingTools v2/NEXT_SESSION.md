# NEXT SESSION — TradingTools v2 build handoff

**Session:** 2026-12-08 → 2026-12-09 UTC
**State:** 11 of 16 gates closed. 5 blocked. Nothing left that does not need a human decision.

---

## ⚠️ FIRST TASK NEXT SESSION — the plan-gate coverage audit

**The 16 build gates are a CONSOLIDATION, not a 1:1 mapping of the plan corpus.** Measured
2026-12-09:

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

**Do NOT assume that closing the 16 finishes the build.** Before declaring the plan exhausted,
run the coverage audit below.

### What the audit must do

For **every gate in S1–S6**, classify it into exactly one of:

| Class | Meaning | Evidence required |
|---|---|---|
| `COVERED` | A build gate does this work | name the build gate + the doc/artifact that proves it |
| `SUPERSEDED` | An implementation made it unnecessary | **name the implementation and show why the gate's purpose is met** |
| `UNCOVERED` | Nobody did this | recommend which build gate absorbs it, or mint a new one |
| `MOOT` | The thing it governed no longer exists | show the removal, with a citation |

The `SUPERSEDED` class is the important one and the one that is easy to fake. A gate is only
superseded if you can **point at working code, a passing test, or a measured artifact** that
delivers its purpose by a different route. "We probably don't need it" is not a classification.

### Known or suspected UNCOVERED at handoff (verify, do not assume)

| Plan gate | What it appears to be | Status |
|---|---|---|
| `S3-G3` | Rule schema: rename Trigger Conditions; add Status/Precedence/Origin/Lifecycle/redirect_to; demote SQL | suspected **UNCOVERED** |
| `S3-G4` | Threshold registry — 4 conflict families (30/50% compression, stop 1-2 ATR) | suspected **UNCOVERED** |
| `S3-G5..G8` | rule-specific work | unknown |
| `S4-G1b` | Filename→day_key table, 20 rows (12 mechanical, 8 human-signed) | suspected **UNCOVERED** |
| `S4-G1c` | Closure register (08-07 partial, 08-10 no_us_window, 08-02 template_only) | suspected **UNCOVERED** |
| `S4-G5b` | Truncated-log gate (reported 52 / extracted 35 / gap recorded, never silent) | suspected **UNCOVERED** |
| `S4-G6/G6c/G6d` | unknown | unknown |
| `S5-G1b/G2b/G3a/G4b/G4d/G4e/G4f` | scripts sub-gates | partial at best |
| `S1-G4/G5/G7/G8/G9` | unknown | unknown |
| `S2` 13 steps | report/day-file build | only P3.4 touches this |

### How to run it

1. Write `tools/audit_plan_coverage.py` that extracts every gate ID from each `S<n>_FINAL.md`
   (the label shapes differ per file — S1/S5/S6 use `| **Gx** |`, S3/S4 use `| N | **Gx** |`,
   S2 uses numbered headings).
2. Emit `plan_coverage.tsv`: `plan_gate | plan_file | one-line purpose | class | evidence`.
3. Fill `class` by hand only where a script cannot decide; leave `UNCOVERED` as the default
   rather than assuming coverage.
4. Write `docs/plan_coverage.md` summarising counts per class and listing every `UNCOVERED`.

**Do not delete the plan corpus (P4.2) until this audit exists** — the audit is the only thing
that proves the plans have been fully spent.

---

## Where the build lives

| Thing | Path |
|---|---|
| **Gate list (the frozen tasks)** | `TradingTools v2/_loop/loop_state.py` |
| **Gate state (done / blocked)** | `TradingTools v2/_loop/loop_state.json` |
| **Gate SOURCE (16 gates defined)** | `Plans/Approved plan (not started)/Trading PRODUCTION/BUILD_STRATEGY.md` §3 + §6 |
| **Issues / handoff** | `TradingTools v2/OPEN_ISSUES.md` — 15 numbered, all measured |
| **Gate documents** | `TradingTools v2/docs/` — 16 files |

```bash
cd "E:/1TradingApp/TradingTools v2/_loop"
C:/Python314/python.exe loop_state.py --list      # board
C:/Python314/python.exe loop_state.py --next      # next runnable (skips HOLD)
C:/Python314/python.exe loop_state.py --brief P3.1 # self-contained brief
```

## Board

```
DONE  P0.1 P0.2 P0.3      FREEZE      DB pinned · one CSV parser · 6 plan drifts
DONE  P1.1 P1.2 P1.3      MATERIAL    292 files · paths swept · BYTE-EQUIVALENT PROOF
DONE  P2.1 P2.2 P2.4      STRUCTURE   47-node tree · 12 pointers · freeze test
DONE  P3.3                RECORDS     32 rules · 8-section template
DONE  P4.1                HARDEN      constants · schema · sell-gate · 9 skills provenance

HOLD  P2.3                your formal trade format
HOLD  P3.1                your formal trade format (484 RESOLVED)
HOLD  P3.2                records upload held by you
HOLD  P3.4                needs P3.1
HOLD  P4.2                rollback unproven (issue #15)
```

## The five blockers, in order of importance

**1. `perf.db` had no backup — NOW FIXED.** Backed up as
`data/duckdb/perf.db.bak_20261209_002755` (442,368 B, md5 `237249a8b5afa3aa60e6d996e807e7b3`).
It is your 484-trade record. Keep that backup.

**2. Records are ON HOLD by your instruction (issue #10).** 484/484 trades are normalised to one
canonical shape and exported to `data/staging/normalized_fills/` with per-row provenance. The DB
is cryptographically unchanged (`8ea01590…`). Nothing enters the DB until you define the formal
format. Then the migration is a column rename, not a re-parse.

**3. The count is RESOLVED (issue #14): 484 is canon.** The plan's 504 was stale. P3.1's acceptance
criterion is now 484 / `$22,497.56`.

**4. P4.2 delete gate is BLOCKED and must stay blocked (issue #15).** Rollback cannot be proven:

- `_foundation/` is 13 audit docs, no file copies — the plan's "rollback proven from P0 snapshot"
  precondition was never satisfiable
- Three replaydata files are all exactly 410,529,792 B but hold **three different databases**;
  only `bak_224639` (`ff377058…`) matches the G0 pin. `bak_224935` (`02bd68a9…`) is a third
  unmatched state
- The plan says 21 plan docs; there are **24**
- The doc it says to keep, `13_STRUCTURE_CONTRACT.md`, **does not exist anywhere**
- `Trading sessons` is a verified COPY, but cannot be emptied until P2.3 absorption runs

**Safe to delete now: nothing.**

**5. `scripts/sections/` vs `scripts/pipeline/` — still undecided (issue #12).** Both hold the same
event files; constants agree (1.5 / 2.0) so it is not a value fork. §2 declares `sections/`
VERBATIM, but the path sweep had to modify `pipeline/`. Every future edit needs applying twice
until this is ruled on.

## Defects found this session (all logged, none hidden)

| # | Defect |
|---|---|
| 7 | `spread`/`spread_bps` are 0.0 on all 22,984 rows while `bid_price_0`/`ask_price_0` carry **12,043 distinct live quotes** — the derivation never ran. Any `spread < N` rule silently passes. |
| 8 | S6 census stale: 8 skill descriptions failed not 7; `modern-web-guidance` was 855 chars not "1 char" |
| 15 | P4.2 preconditions unmet (see above) |

Plan corpus was wrong **three more times** and measurement caught each: 8 not 7 descriptions,
6 not 5 dead rule IDs, `R-MGMT-07` has 0 occurrences in the rulebook.

## Rules established this session

- **Blocked → log to `OPEN_ISSUES.md`, mark HOLD in `loop_state.json`, move on.** Never stall.
- **Bonsai fails on any brief that sends it into the plan corpus.** It succeeds on narrow,
  self-contained tasks (P4.1a, P4.1b, S6-G0h all PASSED in one shot; P0.3, P2.4, P4.1c all
  timed out). Give it the answer and ask it to verify — never ask it to find the answer.
- **Bonsai leaks memory across tasks** (6.5 GB fresh → 14 GB idle). Restart between heavy tasks.
  Never kill the server while a task is live on it — that cost P2.4 once.
- **`compileall` proves nothing about runtime.** A path sweep broke 92 files with missing imports;
  `compileall` passed all 92. Only an executed test that asserts real paths catches this.
- **Run the pipeline with `E:/1TradingApp/.venv/Scripts/python.exe`** — `pyvsmc` is only there.
  C314 is fine for `compileall`, `py_compile`, and JSON inspection.

## To resume

1. Read `OPEN_ISSUES.md` — it is the authoritative state document.
2. Define the formal trade format → unblocks P2.3, P3.1, P3.2, P3.4.
3. Decide P4.2: fix the preconditions, or drop the delete gate.
4. Decide `sections/` vs `pipeline/` (issue #12).
5. Then the remaining five gates, in dependency order.

**The safety net still holds:** v2 regenerates v1's output byte-identically
(`07-09am_scan.json`, 125,328 B, md5 `e148e56b…`, 0 diff lines). P1's promise — *if the build goes
wrong, P1 is a working tree* — is intact.
