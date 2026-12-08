# YOUR RESTRUCTURE — measured, and the recommended order

> 2026-12-08 · answer to: "continue the direction I went and fix at the end, or update the
> plans first?"

---

## The answer, in one line

**Update the plans first — but only the three path nodes, and it is a 30-minute job, because
the code reference count is ZERO.**

I measured before recommending. The numbers make this an easy call, not a judgement one.

---

## What you asked for

| # | Change | Direction |
|---|---|---|
| **C1** | `rules/` moves **inside** `session/` | "the only place that actually is them" |
| **C2** | everything under `scripts/` gets **copied, not checked** | "the scripts will be broken anyway because the DBs are on the other side" |
| **C3** | `evidence/` moves **inside** `session/` | "why am I expected to go 3 levels back from template to get to evidence" |
| **C4** | `session/` **renamed to `miniend/`** | |

The reasoning behind C1/C3 is sound and it is a real defect in S1: the tree was built
node-by-node from a *taxonomy* (rules, evidence, session) rather than from how the files are
actually *used* (a session needs its rules and its evidence next to it). Splitting them
across the root means every consumer walks up and back down.

---

## The measurement that decides the order

### Code references to the three nodes: **0**

```
TradingTools v2/rules     : 1 file  (a plan doc, not code)
TradingTools v2/evidence  : 0 files
TradingTools v2/session   : 0 files
```

Nothing imports them. Nothing globs them. `_paths.py` does not name them (one comment
mentions "session containers", no path literal).

### Plan references: **79, across 15 files**

| file | rules/ | evidence/ | session/ |
|---|---:|---:|---:|
| `S1_FINAL.md` | 10 | 4 | 10 |
| `S4_FINAL.md` | 0 | 0 | 10 |
| `ETL_ADJUSTMENT_PLAN.md` | 1 | 0 | 6 |
| `S2_FINAL.md` | 0 | 0 | 5 |
| `SCRIBE_AND_1126_INTEGRATION.md` | 0 | 1 | 5 |
| `S3_FINAL.md` | 3 | 1 | 0 |
| `S5_FINAL.md` | 0 | 5 | 2 |
| others (8 files) | 4 | 4 | 8 |
| **TOTAL** | **18** | **15** | **46** |

### Why this settles it

**Moving the folders costs nothing** (0 code refs). **The plans are what need to change**
(79 refs). And right now the tree is 23 empty `.role` dirs — **there is almost nothing to
move.**

If I "fix at the end" instead:

- every gate I close between now and then gets measured against a tree that will be
  rearranged — **the same trap as the fills anchor**, where a gate cell said 504 and the
  truth was 544, and the gate silently verified against a superseded number
- S1's own gates are written in terms of these paths (`G7: migrate → session/archive/old-model/`,
  `G4: 6 window packages = 04_verbatim-packages.tsv`). Closing them now and rewriting the
  paths later means **re-opening them**
- the 79 references get harder, not easier, the more docs reference them

**Recommendation: update the plans first.** It is cheap now and expensive later.

---

## The collision you need to resolve

`session/` → `miniend/` collides with the existing `miniend/` folder, which currently holds
`_paths.py`, `etl/`, `tests/`, `_foundation/`. Two objects cannot share one name.

Three ways out; I did not pick one because it changes where `_paths.py` lives, and that is
the file everything imports:

| option | result | note |
|---|---|---|
| **A** | `miniend/` becomes everything: `rules/`, `evidence/`, `reports/`, `journal/`, `archive/` + `_paths.py`, `etl/`, `tests/` | one tree, one name. `_paths.py` stays where every importer expects it |
| **B** | `miniend/` = the new session structure; current `miniend/` is dissolved, its contents redistributed to the new nodes | cleanest conceptually, but `_paths.py` moves → every `parents[n]` in the corpus changes again |
| **C** | `miniend/session/` — keeps both names | no collision, but the rename you asked for does not happen |

**My read: A.** It gives the rename, keeps `_paths.py` where imports expect it, and puts
rules + evidence next to the sessions that use them — which is the reason for C1 and C3.

---

## C2 — copy `scripts/` blindly: this one I want to flag, not refuse

You said: *copy them, don't check them*. That is a legitimate call and it removes a whole
class of argument. But two measured facts should be on the record before I do it:

1. **The copies will not import.** 110 files do sibling imports that resolve against
   `scripts/`. Copied elsewhere they raise `ModuleNotFoundError`. You already predicted this
   ("the scripts will be broken anyway because the DBs are on the other side") — so this is
   expected, not new, and it is fine as long as **no gate counts them as working.**
2. **`charttools` has not been copied** (76 files). `shared` (62), `shared_features` (91),
   `core` (11), `_shared` (4), and `windows/` (320) have.

So the honest way to honour "copy, don't check" is: **copy, and mark the copied tree as
`copied, not wired` in one manifest row.** Then no progress figure can quietly count 488
non-importing files as done — which is exactly what happened earlier today.

I will not re-litigate the import-root question (R4). It stays as a known state, recorded
once, and the shim stays as an optional convenience rather than a gate.

---

## What I propose to do, in order

1. **Rewrite the three path nodes across the 15 plan files** (79 refs): `rules/` → inside
   session, `evidence/` → inside session, `session/` → `miniend/`. One pass, verified by
   re-grepping to zero stale refs.
2. **Move the 3 folders** (they are empty `.role` dirs — near-zero risk) and resolve the
   `miniend/` collision per your choice above.
3. **Copy `scripts/` in full, unexamined** — `charttools` (76) is the only one missing.
4. **Mark the copied corpus `copied, not wired`** in one manifest row, so no gate inherits it.
5. **Re-state S1-G1** so its proof matches reality: the live scripts are expected to need
   their bootstrap fixed, or the gate accepts "files present + import path documented".
6. Then back to the gate list from `ANSWERS-Q1-Q2.md`.

**Nothing above is started.** I am not touching the tree until you confirm the collision
choice (A / B / C), because that decides whether `_paths.py` moves — and that is the one
file whose location everything else depends on.
