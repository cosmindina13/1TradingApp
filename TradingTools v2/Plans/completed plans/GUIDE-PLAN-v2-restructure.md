# GUIDE PLAN — steering Bonsai through the v2 restructure

Purpose: turn `Instruction_short_term.md` into a **sequence of bounded, verifiable rounds**. The
coordinator (me) never does the design work; it writes briefs, verifies numbers, and intervenes only
when a round is stuck.

Applies to: `TradingTools v2/` plotting phase. **Nothing gets moved, renamed or deleted** until the
structure is agreed and a validator exists.

---

## 0. Hard limits measured 2026-12-04 — read before writing any brief

Measured, not opinions. Each one changed the shape of a round.

| Fact | Measurement | Consequence for briefs |
|---|---|---|
| **One dispatch = one tiny step** | 3 inventory dispatches failed (17 turns / no file; header-only ×2). v2 with one path per dispatch = **6/6 clean** | Never put two questions in one brief. One scan → one row → stop. |
| **A `--yolo` worker does UNASKED file operations** | deleted `_plan/` **twice** (both copies in the Recycle Bin at 19:36:30), moved `GUIDE-PLAN` into `v2/`, created an empty `New folder` | Search rounds must **not write to the live tree**. Worker computes + reports `RESULT …`; the driver persists. |
| **Docs written while a worker runs can vanish** | a doc reported `verified: true` was absent minutes later | Write coordinator docs with **no worker active**, then confirm with `ls`. |
| **Warm decode is 75–113 tok/s and tracks output shape** | list content **112.7** tok/s; repetitive **88.4**; long prose **79.2**. GPU 58 °C, throttle reason `0x1` (idle), MTP draft acceptance **0.95** | **Do not chase >100 tok/s.** The variable is MTP draft acceptance — open-ended prose gets more drafts rejected. It is NOT GPU heat; there is nothing to reboot. Never diagnose "slow" without reading the log's `draft acceptance` line. |
| **A short completion's tok/s is an artifact** | a 4-token reply reports ~39 tok/s because fixed per-call overhead dominates | Benchmark with `max_tokens >= 400`, or quote no number. |
| **The first request after launch is COLD** | ~4–6 tok/s (JIT / graph capture) | Send a throwaway warm-up, then measure the second request. |
| **Thinking off is correct for R01–R09** | 0 accuracy gain on domain arithmetic for 1.8× wall time; EMPTY `content` on aggregation | Keep `--reasoning-budget 0`. Only R10 may use `-1`. |
| **It cannot count or aggregate** | reported "180 rows" for a 252-row CSV | Make it **emit the command and transcribe the number**; never let it eyeball a folder. |
| **Read-before-write is ENFORCED** | 4 recent local-session tool errors, all `Refusing to overwrite … has not seen its full current content` | Any brief that writes must read the target IN FULL first (no offset/limit), else it burns a turn per file. |
| **Never glob the model file** | the 27B dir also holds `mmproj-Q8_0` and `PQ2_0-mtp` | Literal `Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf` only. |
| **`<think> </think>` is a template prefix** | present even at `completion_tokens: 2` | Costs 0 tokens; strip it when parsing `content`. |

---

## 1. Operating contract (every round, non-negotiable)

| Rule | Why |
|---|---|
| **Timeout 450 s** (`dispatch_bonsai.py` default) | a 13-file pass that can't finish in 7.5 min is a badly scoped brief |
| **16 turns max** (Hermes cap) | briefs must fit; slice work so one round = one artifact |
| **One step per dispatch** — one command, one report, stop | multi-step briefs fail 3/3 ways (§0 row 1) |
| **Read-before-write, always** | Hermes refuses a write to a file it has not fully read |
| **Write-first**: create the artifact + skeleton in the FIRST tool call, then append | a truncated run still leaves a usable file (learned the hard way, BRIEF-01) |
| **Append after every scan** | never hold findings in the model's head |
| **No whole-file reads** of anything >200 lines; use `offset`/`limit` | a 69 KB rulebook turned one turn into 35 K prompt tokens |
| **No project-wide `find`/`grep`** — only the paths named in the brief | the tree is 24 GB (`NinjaTrader Data/` = 21 GB) |
| **No DB queries** during design rounds | names and sizes only; data comes later |
| **One artifact per round** in `TradingTools v2/_plan/NN_NAME.md` | makes every round resumable and diffable |
| **Coordinator stays off `:8080` while a worker runs** | one KV slot; outside requests evict the cache and triple the cost |

---

## 2. Round map

| R | Question it answers | Artifact | Depends on |
|---|---|---|---|
| **R01** | What trading material actually exists, by group and class? | `01_INVENTORY.md` | — |
| **R02** | What is the new **report** structure (old + new combined)? | `02_REPORT_STRUCTURE.md` | R01 |
| **R03** | What is the new **workflow**: how a session folder is created, which scripts structure/convert/store data? | `03_WORKFLOW.md` | R01 |
| **R04** | Which **templates** keep / change / die? | `04_TEMPLATES.md` | R01, R02 |
| **R05** | What is the **long-term structure** (folders + DB grouping)? | `05_LONGTERM_STRUCTURE.md` | R02–R04 |
| **R06** | What is the **information taxonomy**: guidance vs documentation vs report vs data? | `06_TAXONOMY.md` | R01, R05 |
| **R07** | **Skills**: one copy, project or global, size limits, skill-vs-reference split | `07_SKILLS.md` | R06 |
| **R08** | The **contract**: one `STRUCTURE.md` that R02–R07 collapse into | `08_STRUCTURE.md` | R02–R07 |
| **R09** | A **validator** that fails when a session folder deviates | `09_VALIDATOR/` + dry run | R08 |
| **R10** | **Improvement pass** — Bonsai critiques and hardens its own design | `10_DESIGN_REVIEW.md` | R08, R09 |

R10 exists because the plan asks for it: *"if bonsai is successful send it again and ask bonsai to
improve its original design."*

---

## 3. Brief skeleton (every round)

```
# BRIEF NN — <question>
Read first (max 2 files): _plan/<prior artifact>, Instruction_short_term.md
STEP 1 (first tool call): read the files named above IN FULL (no offset/limit). This is the
        prerequisite for any later write — Hermes refuses writes to files it has not read.
STEP 2..k: one scan/question at a time -> append one row/section after EACH
HARD RULES: no whole-file reads above 200 lines, no project-wide find, no DB queries,
            append-only, no rm, no mv, literal absolute paths with forward slashes
ACCEPTANCE: path + row count + WROTE: OK or PARTIAL: <missing>
SCOPE: create only _plan/NN_<NAME>.md
```

Design rounds (R02+) add: **"every recommendation needs a reason and a cost"**, so the output is a
decision aid, not a wish list.

**Search rounds must not write.** For anything that fans out over the tree (R01 and any census
sub-round), the worker runs its own command and replies with ONE machine-readable line:

```
RESULT path=<path exactly as given> FILES=<n> MB=<n> CLASS=<script|doc|data|skill|unknown>
```

The driver (`agents/bonsai/run_round2.py`) parses that line and writes the row. This is the only
pattern that survived contact with a `--yolo` worker.

---

## 4. Coordinator gates (after every round)

| Gate | Check |
|---|---|
| **G0 exists** | artifact present, non-empty, at the exact path |
| **G1 numbers reproduce** | re-run 2–3 of its commands myself (`find`/`du`/`wc`); counts must match |
| **G2 scope clean** | nothing outside `_plan/` created, moved or deleted |
| **G3 no invention** | every claim traceable to a command it printed in `## MEASURED` |
| **G4 decisions costed** | for design rounds: each recommendation has a reason + cost |

A round passes only if G0–G3 hold (G4 from R02 on). Otherwise → §5.

---

## 5. Intervention protocol

**Stuck signals** (any one triggers guidance — expected every 13–15 turns at most):

1. no artifact by turn 6
2. the same tool call repeated twice with the same error
3. run ends `TRUNCATED` / `PARTIAL`
4. it claims something is absent without a printed search command

**Guidance format** — prepend to the next brief, never a vague "try harder":

```
STOP AND READ. Previous round <state>.
What I verified myself: <facts from disk>.
Do EXACTLY this next: <1-3 concrete steps>.
Do NOT <the specific thing it did wrong>.
```

**Continuation, never restart:** if the artifact exists, the next brief starts `Read _plan/NN.md
first; append only what is missing.` Restarting from zero is banned — it is what burned round 01.

---

## 6. Definition of done (the anti-mess guarantee)

The user's fear is *"in 3 months every session is organised differently."* A folder tree alone does
not fix that. Done means all three:

1. **`_plan/08_STRUCTURE.md`** — the contract: exact folders, file naming, what lives where, what a
   skill is vs a reference.
2. **A validator** (`09_VALIDATOR`) that exits non-zero when a real session folder breaks the
   contract.
3. **`sessions/README.md`** pointing at both, so a future reader finds the rule before the mess.

Until the validator runs clean on the current tree, the restructure is **not** done.

---

## 7. Status log

| Round | Status | Notes |
|---|---|---|
| R01 | **PASS** | `01_INVENTORY.md`, 6 rows, all measured by Bonsai; 5/5 verified exact via `run_round2.py` (one path per dispatch). v1 failed 3×. |
| R02–R10 | not started | briefs written per §3 when the prior round passes |
