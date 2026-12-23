# rules/plans — the Rules → Lessons → Report loop plan set

> **Status:** CURRENT (2026-12-18). This is the planning home for the loop; the data books stay in
> `miniend/rules/` (T1 catalogue, lessons narrative) and the how-tos stay in `miniend/docs/`.

| File | Read it for | Status |
|---|---|---|
| `PLAN.md` | the plan: measured corrections, T1/T3/T4 tables, pipeline integration (§7), file layout (§9), the role map & data loop (§10), readiness check (§11), debated issues + recommendations (§12), phases §8, risks §14 | **v2 — the only live plan** |
| `PLAN-v1-draft.md` | the superseded first draft — audit trail of what was guessed before measurement | archived, do not build from it |
| `LOOP-REFERENCE.md` | long-term facts: rails (Bonsai opencode default), file structure, 12 stages, DB tables + dates, facet vocabulary, re-verification commands, standing conventions | CURRENT companion |
| `LOOP-DECISIONS.md` | ledger of the owner stamp: proposed → stamped | one row per decision |
| `LOOP-FIRST-BUILD.md` | the exact first build slice (P0 + P1) with the files to create, the commands, and the acceptance gate | ready to execute |

## Reading order for a fresh agent
1. `PLAN.md` §0 (correction table) → §3 (T1/T3/T4) → §8 (phases)
2. `LOOP-REFERENCE.md` §4–§5 (pipeline + DB) before touching any code
3. `LOOP-DECISIONS.md` for what is stamped vs proposed
4. `LOOP-FIRST-BUILD.md` to start

## What this loop is NOT
- Not a second parser of the markdown renders (the 12-stage tracer already produced the DB rows).
- Not a change to the frozen report template (`trading_sessions/session_template.md`).
- Not a new daemon or scheduler — the board is `_loop/loop_state.py`, the verb is a read-only CLI.
- Not a route for real positions through a `*-free` cloud slug (local Bonsai only).
