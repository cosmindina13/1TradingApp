> **RETIRED 2026-12-23** — moved into `_retired/` (stale/superseded; see TRIM_LOG-20261223.md).
# Coordinator Cost Plan — where the tokens go and what to cut

> **How to read this file.** §1–2, §11.1 and §12 are **measurement / record** — the 2026-10-24
> count, kept as evidence. §9 and §13–14 are **current policy** — what is live and what to do.
> The 2026-10-24 options analysis (Tiers A–D) is retired into the appendix. **All token figures
> here come from the 2026-10-24 measurement and have not been re-measured** — a dated snapshot.

> **STATUS: IMPLEMENTED 2026-10-24.** Four changes are live and verified (§13). This is the
> canonical record of *what was measured*, *what was changed*, *what is reversible*, and
> *what optimisation is still available* (§14).
>
> **Quick map:** §1 baseline · §2 cost drivers · appendix (options considered) · §7 mini/stacking · §8–9 L0 & step caps ·
> §10–12 reviews + the agent-model bug · **§13 implemented** · **§14 final state / rollback / what's left**.

**Measured:** 2026-10-24, session `20261024_155136_3f526e`, model `deepseek/deepseek-v4.1-flash-1017` (OpenRouter → Decart).
**Sources:** `%LOCALAPPDATA%/hermes/logs/agent.log` (coordinator), `~/.local/share/opencode/opencode.db` (sidekick).
**Rule:** every number below is parsed from those two files, not estimated. Projections are labelled as projections.

---

## 1. The two-ledger baseline

| Side | New tokens | Cache re-read | $-cost | Wall clock |
|---|---|---|---|---|
| opencode / Big Pickle (free tier) | **16,421** (in 15,241 + out 371 + reas 809) | 1,911 | **$0.0000** | 72.5 s |
| Hermes coordinator (paid) | **90,451** | 1,042,312 | $0 → **≤ $0.06** ceiling | ~27 min |

**Ratio: the supervision cost 5.5× the supervised work in tokens, and infinitely more in dollars** (the sidekick was free).
The whole 4-message conversation: 41 API calls, 4 user turns, mean context **39,606 tokens/call**.

### The cost model (this is the whole thing)

```
cost ≈ API_calls × mean_context
     41 × 39,606 = 1,623,846 tokens presented
```

Two multiplies. **You cut calls, or you cut context. Nothing else matters.** Thinking harder is nearly free; *asking again* is what bills you.

---

## 2. Where the tokens actually went (ranked by measured cost)

| # | Driver | Measured | Share | Why it costs |
|---|---|---|---|---|
| 1 | **Polling / monitoring loops** | 7 of 43 tool calls (`process_manage` ×5, `read_terminal` ×2, plus `sleep` calls) → turn 3 ran **13 API calls for 4,837 output tokens** = 371 out/call | ~25% of the research task | Each poll is a full round-trip carrying ~40K context, and produces almost nothing. Pure tax. |
| 2 | **Background review — automatic, invisible** | **2 spawns, 8,974 output tokens**, cache 149,412, on the **PAID** model | **24% of all output tokens** | Default `agent.background_review.enabled: true` + `provider: auto` = *the main model replaying the entire conversation* (measured: in=99,532 on one spawn). It fired twice without being asked. |
| 3 | **Self-inflicted iteration** | Turn 4 (the accounting turn): **12 calls, 41,885 new tokens** — 6 × `execute_code` re-deriving the same sums | 46% of session | One script could have answered all of it. This is discipline, not settings. |
| 4 | **Turn 1 blowout** | 13 calls, 21,162 new, ended `max_iterations_reached (13/13)` | 23% | `agent.max_turns: 13` allows long flailing turns. |
| 5 | **Context size as multiplier** | mean **39,606** tokens/call (17 skills + memory + tool schemas + 15 deferred tools ≈ 4,274 tokens of tool listing alone) | ×41 calls | Every call re-presents this. Cache softens it (~97%) but never to zero. |

Combined knock-out: **background review + polling = ~49% of the bill, and neither is "work."**

---

## Appendix — options considered (2026-10-24); decisions recorded in §10.2 / §14.5

| Tier | What it was | Verdict |
|---|---|---|
| **A — settings only** | 5 `hermes config set` one-liners, ~2 min, zero infra | **A2** chosen; **A1** rejected (retention boundary); **A4** not applied |
| **B — dispatch flags** | `notify=True`, no `mini` for autonomous work, batched verifies | **B1** chosen + verified; B3/B5 became skill habits |
| **C — policy in files** | trust ladder, terse-work contract, `steps` | **C1** chosen (L3 kept); C2/C3 already set |
| **D — infrastructure** | cron dispatcher, compression proxy, context pruning | **rejected for now** — D1 is ~20 lines of cron, not a service |

**Trust ladder — kept because §8, §10.2, §13.2 and §14.5 still cite L0–L3.**

| Level | Task class | Rule |
|---|---|---|
| **L0 — no check** | read-only measurement; the model prints the command **and** its raw output | accept the printed output; re-running is theatre |
| **L1 — reachability only** | claims that cite a URL | one `curl -o /dev/null -w '%{http_code}'`, no content verify |
| **L2 — bytes verify** | numeric claims that drive a **decision** | full fetch + grep the actual numbers |
| **L3 — always verify** | anything that **writes**: `patch`, config, file moves | read back / `git diff` — never skip |

Never exempt: config writes, trading-data writes, deletes, model/provider changes.

**Projected effect** (projection, never measured): A1/A4 + B1/B3/B5 + C1 → 90,451 → ~30,000–40,000, a ~55–65% cut.

**"Infra or settings?"** → settings: 4 config commands, 3 tool habits, 1 skill patch, no daemon. The caveat stands: Tier B is discipline, and discipline decays.

---

## 7. `mini` in production — does stacking context help or hurt?

### 7.1 Idle cost: zero, measured
The TUI `mini` (pid 1312) idled 30+ minutes with its session frozen at 16,421 tokens / `cost = 0.0`. **All 23 sessions in `opencode.db` report `cost = 0.0`.** A TUI spends only when a prompt is sent. Keeping it open costs a process, not tokens.

### 7.2 The measured context curve (78 assistant turns, all opencode sessions)

| context size | new input | cache read | presented | n |
|---|---|---|---|---|
| 0–10K | 3,667 | 3,413 | 7,080 | 39 |
| 10–20K | 2,976 | 12,171 | 15,147 | 18 |
| 20–40K | 3,009 | 26,248 | 29,257 | 16 |
| 40–80K | 697 | 43,546 | 44,243 | 5 |

**New input stays FLAT (~3K/turn) as context grows.** Only `cache_read` scales. So stacking context is **not** a dollar catastrophe — it is a **latency** catastrophe, plus a correctness hazard (§7.3). Cache read is the cheap line item; wall-clock is not.

### 7.3 The real objection is not cost — it is future-data contamination

`raccoon-coach` / `lock-protocol` mandate:
- golden rule: **never** expose bars, exits, or outcomes after the lock timestamp;
- **"Each time jump is treated as a fresh lock — no memory of future outcomes from the previous jump."**

A long-lived session that sees the whole day **contradicts that rule by construction**. If the window has already read 10:45 bars and you re-lock to 10:15, the model's context contains the future. Stacking tokens buys understanding by smuggling in outcomes. **For live coaching, this is disqualifying** — and it applies to the coordinator, not just to `mini`.

### 7.4 Where "understanding the process" actually lives

| Layer | Lifespan | Contents | Reset |
|---|---|---|---|
| **Rules** | permanent | skills, `TradingRuleBook.md`, playbooks, AGENTS.md | never |
| **Session** | one trading day | open positions, user plan, session context | new day |
| **Lock window** | per time jump | bars, levels, VWAP — **always re-queried** | every `--lock` change |
| **Post-mortem** | after close | full-session review, outcomes, lessons | EOD |

Understanding is the **rules** layer (~static, cached, cheap). Market **state** is the **lock window** layer — always re-queried from `replaydata.duckdb`, never carried in chat. Chat history is the *worst* place to keep state because it cannot be re-locked.

### 7.5 Verdict — the mixture

| Use case | Session shape | Why |
|---|---|---|
| Live coaching | **fresh/locked session per time jump** | contamination rule; latency |
| One trading day's conversation | one session, but **never carry it across a lock change** | continuity of the *user's* plan, not of market data |
| Post-session review | **stack freely**, one long session | outcomes are legal here; deeper context genuinely helps |
| Autonomous scans / research | `opencode run --agent X` + `notify=True` | exits, no polling, no contamination |
| Hands-on watching | `mini` | $0 when you drive it |

**Answer: mixture — and the split is by CONTAMINATION RISK, not by cost.** Stack context where outcomes are allowed to be known (research, post-mortem). Reset context wherever a lock is active (live coaching, replay practice). `mini` stays; it is free either way.

---

## 8. L0 vs. the REVIEW — they are different channels (correction)

**L0 governs verification of CLAIMS. It does not forbid reading the REVIEW.** Reading a REVIEW costs ~300–500 output tokens (measured: the research task's final message = **314 out / 904 chars**). Verifying a REVIEW by re-running its work is what costs money. Do not conflate them.

| Channel | What it is | Ladder applies? |
|---|---|---|
| **REVIEW** | the hand-off artifact the child is *designed* to emit | **No — always read it.** It is the input to your next decision, not a claim. |
| Review's *claims* | "tests pass", "file written", "42.6 vs 36.8" | **Yes** — L0/L1/L2 by consequence; L3 if it wrote. |
| Child's intermediate steps | live transcript / tool stream | **Never read.** This is the expense, and it buys nothing. |

**A step cap still yields a REVIEW.** Running out of actions stops *tool* iteration; the final assistant message is still returned (measured: Hermes `reason=max_iterations_reached(13/13)` still ended in a text turn; opencode `finish_reason=stop`).

---

## 9. Best balance — step cap AS the review mechanism

### 9.1 The measured fixed cost of a checkpoint
| Quantity | Measured |
|---|---|
| **Cold start** (first call of a fresh session = uncached input) | **6,730 tok** (mean, n=21, min 5,105 / max 7,906) |
| Cost to READ one REVIEW | ~300–500 tok |
| Cost of one work step | ~3,000 new input + ~400 out |

**Therefore the binding constraint is not the review read — it is the cold restart.** Checkpointing N times costs ~`N × 6,730` before any work happens.

```
N checkpoints:  cost ≈ N × 6,730 + work
S steps/run:    checkpoints N = ceil(total_steps / S)
```

### 9.2 The crossover rule
Checkpoint **when the expected waste from a wrong run exceeds 6,730 tokens.** At ~3.4K/step, **4 wrong steps ≈ 13K > 6.7K** → checkpointing at ~4 steps pays for itself as soon as misdirection is plausible.

| steps/run | cold-start overhead | steering | use when |
|---|---|---|---|
| 10 | 6,730 (1×) | none until 10 | task is **mechanical**, already verified, low risk |
| **4–6** | 13K–20K (2–3×) | a checkpoint every 4–6 actions | **default for unfamiliar/ambiguous work** |
| 2–3 | 27K+ (4×+) | constant | only when a single wrong write is expensive |

**Sweet spot: 4–6.** Below that you buy steering you cannot afford (cold starts dominate). Above it you are flying blind.

### 9.3 Making the REVIEW a machine-checkable contract (so you never need steps)
Put this in the agent's `system` (not the per-task prompt — it never changes):

```
Last step is RESERVED for REVIEW. Do not start new work on it.
REVIEW must start with exactly one of: DONE: / PARTIAL: / BLOCKED:
then: WORK (max 3 lines) · FILES (paths only) · VERIFIED (command + result) · UNCERTAIN · NEXT
No prose outside those fields.
```

`VERIFIED (command + result)` is the lever: a child that runs `pytest` and reports `64 passed` hands you a verifier that cost **you** ~0 tokens. That is a cheaper trust signal than any transcript reading.

### 9.4 Pre-flight contract — steering before the first step (free)
Ambiguity caught at step 0 costs nothing; caught at step 8 it costs the run. Force it early:

```
Before any tool use: restate the task in ONE line, list ≤5 numbered steps.
If the task is ambiguous or the rule is unclear, reply BLOCKED: <question>
and stop. Never guess a literal, a path, or a time.
```

### 9.5 The anti-pattern this replaces
Reading the child's steps to course-correct means: N polls × ~40K context to catch a mistake you could have bounded with a 4-step cap and a 314-token REVIEW. **The step cap is the steering wheel; the REVIEW is the dashboard. You do not need to watch the engine.**

---

## 10. The proposed package (A2 + B1 + C1) — reviewed, with corrections

### 10.1 Capability probe (run live, B1 pattern) — VERIFIED
`opencode run --agent traderwork` + `terminal(background=True, notify=True)`, read-only task:

| Result | Measured |
|---|---|
| Exit | **43 s wall / 14.8 s model**, `notify_on_complete` fired, **zero polls needed** |
| Answer | `REVIEW: DONE: \| WORK: Read opencode.json; glm pinned to opencode/glm-5.3-flash-free, 3 agents defined \| FILES: opencode.json \| UNCERTAIN: none` |
| Correctness | **both facts correct** (ground truth: 3 agents, `glm` → `opencode/glm-5.3-flash-free`) |
| Output shape | followed the requested schema exactly, no prose |
| Cost | **12,944 new tokens** (in 11,879 / out 94 / reas 971), cache 2,040, **$0.00** |

**Verified at two layers:** *process* — exited `completion_reason=exited` with `notify_on_complete=true`; *notification* — the completion notification arrived **unprompted** after exit (`proc_42f877d25bf1`, exit 0) carrying the full REVIEW in its payload. **No poll was issued to learn the outcome.** That is the B1 loop closed: dispatch → gate → wake-up, with zero coordinator calls in between.

**Two data points now.** Big Pickle reads, obeys a strict output contract, and reports facts accurately. It is reasoning-heavy (971 reasoning tokens for a one-fact question), so the terse-work contract is doing real work.

**What this does NOT prove:** that it can safely *write*. Reading and reporting is L0-able; mutating the repo is not.

### 10.2 Verdict on each item

| Item | Verdict | Reason |
|---|---|---|
| **A2 — kill `background_review`** | **KEEP** | Stronger reason than cost: the review replays the **whole conversation** (measured in=99,532 on one spawn). Pinning it to a free model (A1) would send trading positions/session data to a free-tier endpoint that **logs and trains upstream** — that violates the data-retention boundary in `AGENTS.md`. Kill it. |
| **B1 — notify, never poll** | **KEEP, verified** | Works exactly as needed for `run` (exits → one notification). Does **not** work for `mini` (never exits) — keep deferred-read there. |
| **C1 — trust ladder → L0** | **KEEP, but not blanket** | L0 applies to **read-only** work only. **L3 must survive**: any patch/config/file write still gets a read-back or `git diff`. All-L0 is the one dangerous item in the list. |

### 10.3 Missing items — add before building (load-bearing)

| Add | Why it is not optional |
|---|---|
| **`steps: 4–6`** (from 12 worker / 16 supervisor) | Without it, B1 only converts polling cost into one long **blind** run. Cold start is 6,730; a 4-step checkpoint pays for itself against ~13K of wasted work (§9.2). **Biggest gap in the list.** |
| **Reserved last step + REVIEW schema** | A capped child with no reserved step can die mid-action and hand off nothing. The probe shows the schema works when specified. |
| **Pre-flight block** | "Restate in one line, ≤5 steps, reply `BLOCKED:` if ambiguous." Free; catches ambiguity at step 0 instead of step 8. |
| **`agent.max_turns` 13 → 9** | I hit `max_iterations_reached(13/13)` twice today. |
| **Write-gate** | Big Pickle is L0-able for reads **now**; hold **L3 on writes** until it passes 2–3 real write tasks. |

### 10.4 Compensation for A2
Killing background review removes automatic skill/memory upkeep (it *did* fire `result=skill` twice). Replace it with a **manual habit**: at the end of a session where something was learned, invoke `/refine` explicitly. Otherwise the skill library silently stops improving.

### 10.5 Final build list (7 changes, 0 infrastructure)
1. `hermes config set agent.background_review.enabled false`
2. `hermes config set agent.max_turns 9`
3. `opencode.json`: `steps: 10 → 5` on all three agents — **NEVER APPLIED.** Live values today are **12** (`traderwork`, `dex`, `glm`) and **16** (`supervisor`); nothing was ever cut to 5.
4. `opencode.json` `system`: reserve last step for REVIEW
5. `opencode.json` `system`: REVIEW schema (`DONE/PARTIAL/BLOCKED` + WORK/FILES/VERIFIED/UNCERTAIN/NEXT)
6. `opencode.json` `system`: pre-flight block (restate + BLOCKED on ambiguity)
7. Dispatch discipline (skill patch): `notify=True`, never `mini` for autonomous, deferred-read for `mini`, L0 reads / L3 writes

**Expected effect:** the two automatic leaks (polling ~22K, background review ~9K) go to near zero, and the remaining spend is bounded by checkpoint economics instead of by how long I feel like waiting.

---

## 11. REVISED PACKAGE (B1′) — no automated review, no coordinator review pass, REVIEW-as-feedback

### 11.1 ⚠️ NEW dominant cost driver found: context size × CACHE MISS

Measured in this session's coordinator log as it grew:

```
17:30:02  call#43  ctx=118,601  new_in=118,601  cache=0   ← whole context billed as new
17:30:12  call#45  ctx=119,789  new_in=119,789  cache=0   ← whole context billed as new
17:42:15  call#1   ctx=123,339  new_in=123,339  cache=0   ← MODEL SWITCH evicted the cache
mean over last 8 calls: presented 120,242/call · NEW 49,534/call
```

**One cache-miss call = 118,601 new tokens — more than the entire earlier session (90,451 across 41 calls).**
This overturns the earlier "cut CALLS" conclusion: **at 120K context, the binding cost is context size × cache state.** Two multipliers, and the second one is binary.

**Causes of a cache miss (all observed):**
- switching model/provider mid-session (measured: `17:42` switch → `new_in=123,339, cache=0`);
- context growth past the prefix-stable window;
- idle gaps exceeding cache TTL.

**Consequence: minimizing coordinator turns is correct — but only if the coordinator's context is also kept small. Otherwise each of the few turns you do take bills the whole 120K.**

### 11.2 The revised design (as requested)

| # | Change | Verdict |
|---|---|---|
| 1 | **Kill automated revision** (`background_review.enabled false`) | ✅ keep — also a data-retention fix |
| 2 | **No coordinator review pass** — no per-task `/refine`, no re-derivation audit | ✅ keep — the worker's REVIEW is the feedback channel |
| 3 | **`steps` stays at the current ceiling** (opencode `steps: 12` worker / `16` supervisor, Hermes `max_turns: 13`) | ✅ acceptable **because the worker is free-tier** — a long blind run costs **$0**; only wall-clock is spent. Fewer cycles = fewer coordinator launch calls. |
| 4 | **REVIEW at the end of the steps is the main feedback**, then ONE check of the actual work, then guide | ✅ this is the right loop |
| 5 | **Keep `mini`** | ⚠️ see 11.3 — keep it as *your* window, not as my dispatch target |

### 11.3 The `mini` caveat (the one conflict in the request)

`mini` **never exits** → **cannot notify** → its REVIEW can only be obtained by polling `read_terminal`. So if `mini` is the *coordinator's* dispatch target, B1 is void and the poll tax returns.

**With `notify=True`, the REVIEW arrives inside the notification payload at zero extra calls** (verified §10.1). With `mini`, it costs 1 poll per checkpoint.

**Resolution — keep both, split by driver:**

| Who drives | Channel | Coordinator cost |
|---|---|---|
| **You** (hands-on watching) | `mini` | **$0** — I never read it unless you ask |
| **Me** (autonomous dispatch) | `opencode run --agent X` + `notify=True` | **1 call per cycle** (launch); REVIEW arrives free |
| **Me** (dispatching to a live `mini`) | `mini` + `read_terminal` | 1 launch + N polls ❌ |

**So: `mini` stays — as your window. I dispatch through `run`.**

### 11.4 The loop, final form

```
I dispatch:  opencode run --agent traderwork "<task>"   (notify=True)   → 1 call
worker runs up to `steps`, then MUST emit REVIEW                          → $0
notification delivers REVIEW to me, unprompted                            → 0 calls
I read REVIEW (free) → check ACTUAL WORK once (git diff / file / test)    → 1 call
I decide: accept, or re-dispatch with a corrected prompt                  → next cycle
```

**Coordinator tokens per cycle ≈ 2 calls.** That is the floor without giving up the ability to steer.

### 11.5 The gap this design leaves open (be deliberate about it)
Removing **both** automated and manual revision means the **skill library stops learning** — `background_review` was the only thing that wrote lessons (`result=skill`, twice today). If you remove manual revision too, nothing records what was learned. Two options:
- accept it (skills frozen until you ask for `/refine` explicitly), or
- allow **one** manual write at the *end of a work session* (not per task) — the learning pass, not a monitoring pass.

### 11.6 Missing piece you should add
**Cap the coordinator's context.** With §11.1 in play, the single most expensive event is a cache miss at 120K. Levers: lower `compression.threshold` (currently `0.82`), start a fresh session per work burst, and **never switch model mid-session during a cost-sensitive run**.

> ⚠️ **REVISED 2026-10-26 — the "fresh session per work burst" habit is RETIRED.** It was
> **self-imposed**, not Hermes/opencode policy, and it fought context retention (see
> `KNOWN_ISSUES.md` B-5). Use `--continue`; both Hermes (`compression`) and opencode
> (`compaction`) now auto-compact. This cost lever only bites on a **paid** coordinator
> model — the current coordinator is **free-tier**, so the dollar argument is moot. The
> remaining live lever here is only *"never switch model mid-session"*. The §12 table
> rows 463 / 503 recommending the same habit are likewise historical.

---

## 12. `mini` as "your window only" — push vs pull, and a bug

### 12.1 Can the coordinator still inject into `mini` and read the REVIEW? YES — but it is PULL, not PUSH

| Capability | `mini` (TUI) | `run` (one-shot) |
|---|---|---|
| Inject a prompt | ✅ `process_manage(action="submit")` | ✅ argv |
| Read the REVIEW | ✅ `read_terminal` | ✅ stdout / notification |
| **Know WHEN it finished** | ❌ **no exit, no signal** | ✅ process exits |
| **REVIEW delivered to coordinator** | ❌ **must poll** | ✅ **pushed free via `notify=True`** |
| Coordinator calls per cycle | 1 submit + **1..N polls** | **1 launch** |

Verified this session: the DeepSeek research prompt was injected into a live `mini` via `submit` and its answer read back with `read_terminal`. **The capability is real. The cost is that the coordinator cannot know when to read** — so it either polls repeatedly (expensive) or waits a guessed interval (fragile).

**`mini` is a pull channel. `run --notify` is a push channel.** Push is cheaper by exactly the number of polls you avoid.

### 12.2 You do not need `mini` for continuity — `--continue` gives it with PUSH

`opencode run --help` exposes `--continue/-c` and `--session/-s <id>`.
**Verified live** (two separate invocations, one session):

```
RUN 1  opencode run --agent dex "Remember this codeword: BANANA-42. Reply exactly: STORED"
       → STORED
RUN 2  opencode run --continue --agent dex "What was the codeword?"
       → CODE=BANANA-42          ✅ context preserved across separate processes
DB check: both messages live in ONE session (ses_e912c7f2bffe…, BANANA-42 present ×2)
```

**Consequence:** `run --continue` / `run --session <id>` gives **stacked context AND process exit** — so `notify=True` still works and the REVIEW still arrives unprompted. **Continuity without the poll tax.**

**Best hybrid:** drive `mini` interactively yourself; when you want autonomous continuation of *that same conversation*, hand me the session id and I continue it with `run --session <id>` + `notify=True`. Same context, push feedback, no polling.

*(Caveat: do not have `mini` open on a session while a `run --session` writes to it — close one before handing off.)*

### 12.3 🐛 BUG FOUND: `--agent <name>` ignores the agent's pinned `model`

| Dispatch | Displayed | DB-recorded model | Expected | Verdict |
|---|---|---|---|---|
| `run --agent traderwork` | `traderwork · big-pickle` | `big-pickle` | `big-pickle` | ✅ correct by luck |
| **`run --agent dex`** | **`dex · big-pickle`** | **`big-pickle`** | `deepseek-v4.1-flash-free` | ❌ **pin IGNORED** |
| `run --model opencode/nemotron-3.5-lightning-free` | `build · nemotron-…` | `nemotron-3.5-lightning-free` | same | ✅ explicit `--model` works |

`session_v2.agent = 'dex'` was recorded, but every assistant message in that session carries `model = big-pickle`. **The agent was found; its `model` pin was not applied** — it fell back to the top-level `model` (`opencode/big-pickle`).

**Impact: the 3-agent dispatch menu is effectively a 1-model menu.** `dex` and `glm` both silently run Big Pickle. Anything relying on "GLM for web research" or "DeepSeek for mechanical work" is not happening.

**Workaround until fixed:** pass `--model` explicitly alongside `--agent`. Verify with the DB after any dispatch:
```sql
SELECT json_extract(data,'$.model.id') FROM session_message
 WHERE session_id=? AND type='assistant' LIMIT 1;
```
**Do not trust the on-screen `agent · model` banner alone** — it showed `dex · big-pickle`, which was at least honest, but a banner is not a DB row.

### 12.4 Also found: the `mini` process is gone
`ps -ef | grep opencode` → **empty**. The TUI started at 16:09 has exited. "Keep `mini` as your window" therefore means *relaunch it* — and note it does not survive as a durable surface on its own.

---

## 13. IMPLEMENTED — 2026-10-24

### 13.1 Rollback line (old values)
| Key | Old | New |
|---|---|---|
| `auxiliary.background_review.enabled` | `true` (default) | **`false`** |
| `compression.threshold` | `0.82` | **`0.6`** |
| `agent.max_turns` | `13` | `13` (unchanged, as requested) |
| `opencode.json` `agents[].steps` | `12` worker / `16` supervisor | `12` / `16` (unchanged, as requested) |

Rollback: `hermes config set auxiliary.background_review.enabled true` · `hermes config set compression.threshold 0.82`

### 13.2 What was changed
1. **`auxiliary.background_review.enabled = false`** — no automated post-turn revision. *(Note: the key is `auxiliary.*`, NOT `agent.*` — `hermes config set` rejected `agent.background_review.enabled` as unrecognized; the first write was removed via `hermes config unset`.)*
2. **`compression.threshold 0.82 → 0.6`** — caps coordinator context growth (§11.1).
3. **`opencode.json`** — all three agents' `system` rewritten with: PRE-FLIGHT (restate + `BLOCKED:` on ambiguity) · terse work turns · **last step RESERVED for REVIEW** · machine-checkable REVIEW schema (`DONE:/PARTIAL:/BLOCKED:` + WORK/FILES/VERIFIED/UNCERTAIN/NEXT).
4. **`opencode-zen` skill** — new "Dispatch discipline" section: never poll, `--continue` for continuity, `mini` = user window only, `--model` mandatory (agent-pin bug), trust ladder L0/L1/L2/**L3 writes**, the ~2-call loop.

### 13.3 Verification (live probes, new contract)
| Probe | Result |
|---|---|
| Normal task (read-only) | PRE-FLIGHT emitted 4 numbered steps **before** tool use ✅ · REVIEW in exact schema ✅ · fact correct (`agents.glm.steps = 10` then; `12` now) ✅ · **`VERIFIED:` self-populated with command + result** ✅ |
| Ambiguous task (`"Fix the thing."`) | **`BLOCKED: Ambiguous request "Fix the thing." - specify target file/component/bug (path or description).`** ✅ — read `architecture/ARCHITECTURE.md` first, then refused rather than guessing ✅ |

### 13.4 Coverage — what this does and does NOT fix
**Covered:** automated revision (gone) · polling (gone via `notify`) · transcript reading (replaced by REVIEW) · blind runs (REVIEW + reserved step) · wasted work on ambiguity (BLOCKED pre-flight) · approval stalls (`--auto`) · continuity cost (`--continue`) · silent wrong-model dispatch (`--model` mandatory).
**NOT covered — remains a habit, not a setting:**
- **Fresh session per work burst** — the strongest context-cap lever; still manual.
- **Never switch model mid-session** — a switch evicted the cache for 123K tokens today.
- **`--auto` means the worker can write without approval** — L3 verification is the *only* guard. Do not skip it on writes.
- 2 calls/cycle assumes verification is **batched into the notification-response turn**; otherwise 3.

---

## 14. FINAL STATE — implemented, reversible, and what's left

### 14.1 Live changes and how to reverse each

| # | Setting | Value now | Old | Reverse with |
|---|---|---|---|---|
| 1 | `auxiliary.background_review.enabled` | **`false`** | `true` | `hermes config set auxiliary.background_review.enabled true` |
| 2 | `compression.threshold` | **`0.6`** | `0.82` | `hermes config set compression.threshold 0.82` |
| 3 | `opencode.json` → `agents[].system` | PRE-FLIGHT + reserved last step + REVIEW schema | old terse-only contract | `git checkout opencode.json` |
| 4 | `opencode-zen` skill | + "Dispatch discipline" section | — | remove that section |
| — | `agent.max_turns` | `13` | `13` | **unchanged, as agreed** |
| — | `opencode.json` `steps` | `12` worker / `16` supervisor | `12` / `16` | **unchanged, as agreed** |

**Full rollback:** the two `hermes config set` commands above + `git checkout opencode.json`.
Nothing else in the repo was modified.

### 14.2 ⚠️ One correction worth remembering
The key is **`auxiliary.background_review.enabled`**, NOT `agent.background_review.enabled`.
`hermes config set agent.background_review.enabled false` is **rejected** ("not a recognized
config key") — it writes a key Hermes ignores. The wrong write was removed with
`hermes config unset agent.background_review`. **Verify the key path before trusting a config change.**

### 14.3 Verified effect
- `background_review`: **0 events since the change** (last was `17:29:55`; several turns ran after).
- New worker contract: PRE-FLIGHT fires before tool use ✅ · REVIEW schema exact ✅ ·
  `VERIFIED:` self-populated ✅ · ambiguous task returns **`BLOCKED:`** instead of guessing ✅.
- End-to-end loop: REVIEW arrived **unprompted** in the notification, **0 polls** ✅.
- `--model` honoured (DB-verified `models={'big-pickle'}`) ✅.

### 14.4 STILL AVAILABLE — further optimisation, ranked by leverage

| # | Lever | Effort | Why it matters |
|---|---|---|---|
| 1 | **Fresh session per work burst** — `[HISTORICAL — retired in §11.6]` | habit | The single biggest remaining cost **while the coordinator was paid**: context reached **123,339 tokens** in this session, and a cache miss at that size bills ~123K in ONE call. Retired 2026-10-26 as self-imposed (it fought context retention — use `--continue`); see the §11.6 note. |
| 2 | **Never switch model mid-session** — `[LIVE — the one lever §11.6 keeps]` | habit | The switch to `deepseek-v4.1-flash` evicted the cache → `new_in=123,339, cache=0`. A model switch is a cost event, so this row survives the §11.6 retirement (see that note). |
| 3 | **Lower `compression.threshold` further** (0.6 → 0.45) | 1 command | Tighter context cap. Risk: more frequent compaction = more summary loss. |
| 4 | **Fix or work around the `--agent` model bug** | unknown | Until fixed, the 3-agent menu is a 1-model menu; `--model` is the workaround. |
| 5 | **Cron dispatcher** (appendix D1) | ~20 lines | Zero coordinator turns until you ask "what did it do?" — the only way to reach *0* calls, not 2. |
| 6 | **Prune always-on context** | editorial | Every 10K of context removed saves ~410K *presented* tokens per 41-call session. |
| 7 | **Context-compression proxy** (appendix D2) | daemon + wiring | Highest ceiling, highest complexity. Only if 1–3 prove insufficient. |
| 8 | **Create `~/.config/opencode/AGENTS.md`** | 1 file | Global always-on rules for opencode; currently **missing** (project rules only). |
| 9 | **Fix `.clinerules/soul.md`** | 1 edit | It says `max_turns=11` (`.clinerules/soul.md:19`); the live value is **13** (`hermes/config.yaml:23`). Still stale. |

### 14.5 DO NOT DO (the anti-list — each of these was considered and rejected)
- ❌ **All-L0 trust** — writes must keep **L3** (read-back / `git diff` / test). `--auto` lets the
  worker write without approval, so L3 is the *only* guard on writes.
- ❌ **Pin `background_review` to a free model** (A1) — it replays the **whole conversation**
  (measured `in=99,532`), shipping trading positions to a free-tier endpoint that logs/trains
  upstream. Kill it (A2) instead.
- ❌ **List all 7 skills in `instructions[]`** — injects ~16K tokens into **every** prompt.
- ❌ **Use `mini` as the autonomous dispatch target** — it never exits, cannot notify, so its
  REVIEW can only be pulled by polling.
- ❌ **`steps` below 4** — each fresh dispatch pays a ~6,730-token cold start; below 4 the cold
  starts dominate the work.
- ❌ **Trust the on-screen `agent · model` banner** — it is not the DB row.







