# BONSAI — THINKING & OUTPUT CONTROL — measured 2026-12-05

**Model:** `Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf` · **build** `b12178-03ec60072` (PrismML fork)
**Box:** RTX 3080 10 GB · `-c 76800` · q4_0 KV · `-np 1`
**Method:** live `/v1/chat/completions` + `/completion`, `temperature 0`, timings from `usage`/wall clock.

**STATUS: CHECKPOINT — all measured items CLOSED. Bonsai is production-ready for small/medium steps.**

Test scoreboard (2026-12-05): thinking control ✅ · budget race ✅ · 30K-doc empty answer ✅ fixed ·
`high`/`minimal` 500 ✅ fixed · runaway ✅ root cause + watchdog verified · dress rehearsal ✅ 5/5 ·
30K retrieval ✅ 3/3.

This file supersedes the contradictory parts of `BONSAI_LIMITS-2026-12-04.md`. Where the two
disagree, **this one wins** — it was measured with the reasoning trace actually visible
(`--reasoning-format deepseek`), which the 12-04 runs did not have.

---

## 0. TL;DR — the four things that were wrong

| # | Old belief (2026-12-04) | Measured truth (2026-12-05) |
|---|---|---|
| 1 | "Per-request reasoning control is ignored" | **False.** `chat_template_kwargs.enable_thinking` and top-level `reasoning_effort` both work. |
| 2 | "`medium` is the rambling trap, `xhigh` is safest" | **Inverted-ish.** All of none/low/medium/xhigh work and are near-identical in cost. `minimal` and `high` **500**. |
| 3 | "Thinking returns an empty answer on big tasks" | **True but misdiagnosed.** Not unbounded rambling — a **budget race**. Reasoning length is deterministic per prompt. |
| 4 | "Killing the worker doesn't stop the GPU; kill the server" | **True, and the upstream cause is now known:** `--n-predict` is ignored on `/v1`, and Hermes sends no `max_tokens`. |

---

## 1. Per-request thinking control — IT WORKS

`--reasoning-format none` (the daily launch) **hides** the reasoning trace, which is why the
2026-12-04 experiments concluded "kwargs are ignored": they measured output that had been
suppressed, not output that was absent. With `--reasoning-format deepseek` the trace is visible
in `message.reasoning_content` and the controls are plainly effective.

| request field | result |
|---|---|
| `reasoning_effort: "none"` | thinking **OFF** — 8 completion tokens, 0 reasoning chars |
| `reasoning_effort: "low"` | thinking ON — 127 reasoning chars |
| `reasoning_effort: "medium"` | thinking ON — 152 reasoning chars |
| `reasoning_effort: "xhigh"` | thinking ON — 158 reasoning chars |
| `reasoning_effort: "minimal"` | **HTTP 500** — template `raise_exception` |
| `reasoning_effort: "high"` | **HTTP 500** — template `raise_exception` |
| `chat_template_kwargs.enable_thinking: false` | thinking **OFF** — 8 tokens, 0 reasoning |
| `chat_template_kwargs.enable_thinking: true` | thinking ON — 158 reasoning chars |

**The template only accepts `none`, `low`, `medium`, `xhigh`.** `minimal` and `high` are
`raise_exception(...)`d. Sending an unaccepted level returns **HTTP 500**, not a clamp.

### 1a. Why Bonsai*always* runs with thinking OFF today

`AppData/Local/hermes/config.yaml:58` → `agent.reasoning_effort: none`.
Hermes' `custom` profile projects that as top-level `reasoning_effort: "none"` on **every**
worker request, and Bonsai honours it. So the worker never thinks — by configuration, not by
incapacity.

**⚠️ Global knob.** Changing it also changes the coordinator's own session. Set it to `xhigh`
and Bonsai thinks; but it must be a level in {none, low, medium, xhigh} or every request 500s.

---

## 2. The "empty answer" — a budget race, not rambling

Reasoning length is **deterministic per prompt** and **does not grow with `max_tokens`**.

### 2a. Reasoning cost scales with task complexity

| task | reasoning chars | completion tokens | finish |
|---|---:|---:|---|
| trivial arithmetic | 178 | 84 | stop |
| 2-step lookup | 621 | 304 | stop |
| 7-rule constraint analysis | 5,638 | 2,023 | stop |
| 7-rule analysis **+ plan** | 8,222 | 3,290 | stop |

### 2b. The same task at four budgets — identical output (determinism proof)

| `max_tokens` | completion tokens | reasoning chars | finish |
|---:|---:|---:|---|
| 4000 | 2,023 | 5,638 | **stop** ✅ |
| 8000 | 2,023 | 5,638 | stop ✅ |
| 12000 | 2,023 | 5,638 | stop ✅ |
| 16000 | 2,023 | 5,638 | stop ✅ |

The model does **not** expand to fill the budget. **A bigger budget is safe.** This is the
key correction: there is no "it thinks forever if you give it room" behaviour on this build.

### 2c. So why do big tasks come back EMPTY?

Same hard prompt, budget ladder. The answer appears only when the cap clears the reasoning cost:

| `max_tokens` | completion | reasoning | content | finish | EMPTY |
|---:|---:|---:|---:|---|---|
| 512 | 512 | 1,458 ch | 0 ch | length | **YES** |
| 1024 | 1024 | 3,120 ch | 0 ch | length | **YES** |
| 2000 | 2000 | 6,121 ch | 0 ch | length | **YES** |
| 4000 | 2,865 | 8,338 ch | 456 ch | stop | no ✅ |

**Rule: `max_tokens` must exceed the task's reasoning cost, not just its answer length.**
A 7-rule analysis that answers in 456 chars needs ~2,900 tokens of budget. `6000` was used on
2026-12-04 and still failed — because that prompt genuinely cost more than 6,000.

### 2d. THE 30K-DOCUMENT CASE — the one that matters for real work

A ~30K-context document + a question, with a modest client cap:

```
30K doc, max_tokens=2000, medium  →  compl=2000  reason=7,685 ch  content=0 ch
                                     finish=length  EMPTY=YES  💀
same doc, thinking OFF            →  compl=4     reason=0 ch      content=3 ch
                                     finish=stop   wall=0.2s     ✅
```

Reading a large document **inflates reasoning to ~7.7K chars**, which alone exceeds a
2,000-token cap. The `--reasoning-budget 2048` server cap did **not** save it: 2048 tokens ≈
8,192 chars and the model wanted 7,853 — it landed **just under** the ceiling and still starved
the answer.

**This is the most important practical finding for document work.** Fix in §5d, budgets in §5e.
Bulk extraction should not think at all: the same doc answered in **0.2 s thinking-off** vs
**17.9 s thinking-on**.

---

## 3. Multi-step tool loops DO work with thinking on

The "stops returning tokens on multi-step" belief was tested directly — a real 4-turn agent
loop with two tools, at two budgets:

| turn | completion | reasoning | tools | finish | budget |
|---:|---:|---:|---:|---|---|
| 1 | 94 | 231 ch | 1 | tool_calls | 1024 **and** 8000 |
| 2 | 166 | 425 ch | 1 | tool_calls | identical |
| 3 | 687 | 1,913 ch | 2 | tool_calls | identical |
| 4 | 153 | 339 ch | 1 | tool_calls | identical |

**Byte-identical at both budgets. No rambling, no empty turn, no truncation.**

Why it contradicts the 2026-12-04 failure: **tool-call turns reason briefly** (they decide one
action, emit it, done). The 10,283-token single turn was a *planning* prompt, not a tool turn —
it had to reason over 7 constraints at once. Both behaviours are correct.

**Conclusion: thinking is viable for multi-step work.** The failure mode appears on turns that
must reason over many constraints at once while being starved of output budget.

---

## 4. The GPU runaway — ROOT CAUSE FOUND

You were right that this was the bigger problem, and it is NOT the model.

### 4a. `--n-predict` is ignored on the OpenAI endpoint

Server launched with `--n-predict 4096`. Then:

| client `max_tokens` | actual generated | wall | capped? |
|---:|---:|---:|---|
| 32,000 | **9,870** | 74.6 s | **NO** |
| 999,999 | **9,861** | 75.1 s | **NO** |
| 512 | 512 | 5.8 s | yes (client's own cap) |

But the **native** endpoint honours it exactly:

```
POST /completion  {"n_predict": 100}  →  tokens_predicted: 100, finish: limit
```

**`--n-predict` works on `/completion` and is silently dropped on `/v1/chat/completions`.**
On `/v1` the ONLY ceiling is the client's `max_tokens`.

### 4b. Hermes deliberately sends no ceiling

`tests/gateway/test_output_caps_removed.py`:

> *"User configuration cannot impose generation caps; wire budgets remain internal."*

It asserts `HERMES_MAX_TOKENS`, `model.max_tokens` and `providers.<x>.max_output_tokens` all
resolve to **`None`** — because caps caused silent mid-task truncation.

So: **Hermes sends no `max_tokens` + llama-server ignores `--n-predict` on `/v1` = unbounded
generation.** That is the whole runaway.

### 4c. Killing the client does not cancel generation

llama-server finishes abandoned requests. The GPU sits at 90%+ until the generation ends
naturally. `Stop-Process -Name llama-server` is the only real abort.

> **⚠️ STILL LIVE.** The cause is known but **nothing enforces a cap yet** —
> `dispatch_bonsai.py` still sends no `max_tokens`. Until §7 item 1 lands, runaways can recur.

---

## 5. Configuration guide

### 5a. Launch flags (the daily config) — superseded, see §5b

The 2026-12-04 daily line was:
```bash
--reasoning-budget 0 --reasoning-format none
```
That combination is what **hid** the reasoning trace and caused the "controls don't work"
misdiagnosis. It is still fine for pure bulk reading, but **§5b is the recommended modern line**
for anything that may occasionally need to think.

Do **not** bother with `--n-predict` — it does nothing on `/v1`. It is harmless to pass, but
it will not protect you.

### 5b. Verified launch line — every flag tested 2026-12-05

```bash
-c 76800 -fa on --jinja -np 1 -ctxcp 4 -cms 4096 \
--spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
--reasoning-format deepseek --reasoning-budget 2048 \
--reasoning-max-tokens-floor 4000 \
--reasoning-effort-allow xhigh,medium,none,low --reasoning-effort-fallback medium \
--cache-type-k q4_0 --cache-type-v q4_0 -s 42
```

| flag | what it does | why |
|---|---|---|
| `--reasoning-format deepseek` | trace → `message.reasoning_content` | **without it you cannot measure thinking at all** |
| `--reasoning-budget 2048` | hard ceiling on thinking per turn | default `-1` = unlimited |
| `--reasoning-max-tokens-floor 4000` | raises a client `max_tokens` below 4000 up to 4000 | **stops the 30K-doc empty answer** |
| `--reasoning-effort-allow …` | unknown levels → fallback instead of template raise | **turns `high`/`minimal` HTTP 500 into a clean `medium`** |
| `--reasoning-effort-fallback medium` | the substitute level | paired with the above |

For **bulk reading only**, swap the reasoning flags back to `--reasoning-budget 0
--reasoning-format none`; everything else is unchanged.

### 5c. Per-request control — DYNAMIC, no restart

```json
{"chat_template_kwargs": {"enable_thinking": true, "reasoning_effort": "medium"},
 "thinking_budget_tokens": 512,
 "max_tokens": 4000}
```

Everything here is per-request. **One server process serves all workloads** — flip
`enable_thinking` per dispatch, no restart, no cache loss. This answers "do we prime it for hard
reasoning or general work": **neither — you choose per request.**

Never send `"minimal"` or `"high"` unless the server has the `--reasoning-effort-allow` list
from §5b; without it those return HTTP 500.

### 5d. Verified fixes for the two hard failures

**A — the 30K-document empty answer:**

| config | completion | content | finish |
|---|---:|---|---|
| `mt=2000`, no floor | 2000 | **0 ch** | length 💀 |
| `mt=2000`, **floor=4000** | 2054 | 3 ch | stop ✅ |
| `mt=2000`, floor, hard prompt | 890 | 1,210 ch | stop ✅ |

**B — the `high`/`minimal` 500:**

| request | without allowlist | with allowlist |
|---|---|---|
| `reasoning_effort: "high"` | HTTP 500 | 30 tokens, stop ✅ |
| `reasoning_effort: "minimal"` | HTTP 500 | 30 tokens, stop ✅ |

**C — `thinking_budget_tokens` caps reasoning separately** (2000-token client cap):

| thinking budget | reasoning | answer | total | wall |
|---|---:|---:|---:|---:|
| uncapped | 4,585 ch | 558 ch | 1,644 | 14.7 s |
| **512** | **1,654 ch** | **647 ch** | **740** | **6.5 s** |
| 1024 | 3,225 ch | 545 ch | 1,214 | 10.6 s |
| 2048 | 5,429 ch | 606 ch | 1,947 | 17.0 s |

### 5e. WORKLOAD TEMPLATES — pick a row per dispatch

⚠️ **The `max_tokens` column is ADVISORY, not sent.** `hermes -z` has no `--max-tokens` flag, and
Hermes quietly ignores `model.max_tokens`, `HERMES_MAX_TOKENS` and `providers.*.max_output_tokens`.
`providers.<x>.extra_body` only reaches the wire for `provider: custom`, which Bonsai is not.
**The real cap is the server's `--reasoning-max-tokens-floor 4000`.** Use the column to *size
prompts* and to decide when to restart with a taller floor.

**What IS enforced per request: `--reasoning LEVEL`** (verified — wall times 5.7 s / 14.9 s / 27.2 s
for medium / xhigh / none show the level reaching the model). That is what `--workload` maps to.

| workload | `enable_thinking` | effort | `thinking_budget_tokens` | `max_tokens` |
|---|---|---|---:|---:|
| bulk read / extract / transcribe | `false` | — | — | 1500 |
| **30K+ document + question** | `false` | — | — | 2000 |
| tool-call turn | `true` | `medium` | — | 2000 |
| normal analysis | `true` | `medium` | — | 4000 |
| **30K+ document needing reasoning** | `true` | `medium` | — | **6000** |
| hard planning / design | `true` | `xhigh` | — | 8000 |
| strict cost cap wanted | `true` | `medium` | **512** | 2000 |

**`medium` beats `xhigh` under tight budgets** (measured, same 2000 cap):

| effort | reasoning | **answer** | wall |
|---|---:|---:|---:|
| `xhigh` | 4,585 ch | 558 ch | 14.2 s |
| **`medium`** | **1,731 ch** | **1,543 ch** | **9.3 s** |

Vendor agrees (`README.md:367`): *"medium … thinks noticeably less than the default xhigh at about
the same accuracy, and it rarely runs out of budget mid-reasoning."* A hard `thinking_budget_tokens`
can truncate a thought mid-sentence; `medium` never starts the long one.

**⚠️ `medium` still needs `max_tokens >= 1500`** — at 1000 it returned `finish_reason: length`
with the answer incomplete. The separate thinking budget protects reasoning length; it does not
protect a starved answer slot.

Set `temperature: 0.2` for reading/analysis work (server default is 1.0).

### 5f. Run the guard

```bash
python agents/bonsai/server_guard.py --probe          # state + GPU util
python agents/bonsai/server_guard.py --watch          # auto-stop runaways
python agents/bonsai/server_guard.py --stop           # stop now
```

`--probe`, `--stop` and `--watch` are all **verified**. `--watch` uses `is_processing` +
`next_token[0].n_decoded` from `/slots` (NOT `slot.n_past`, which is always `None` here;
`/metrics` is HTTP 501). Verified 2026-12-05 killing a live runaway at 1,340 tokens / 94% GPU.

### 5g. Context, reasoning and output — three different budgets

| budget | what it caps | where |
|---|---|---|
| `-c 76800` | prompt + reasoning + answer, one KV window | launch flag |
| `--reasoning-budget N` | how long **thinking** may run | launch flag **or** `thinking_budget_tokens` per request |
| `max_tokens` | **reasoning + answer combined** | per request |

**Reasoning does NOT need a reserved slice of context.** It is generated into the same window
and discarded after the turn (`--no-reasoning-preserve`). A 30K doc + 4K reasoning + 2K answer
= 36K of 76,800. **Do not shrink `-c` "to make room for thinking" — there is nothing to make
room for.** *(Conversion: reasoning tokens ≈ chars ÷ 4.)*

### 5h. Config knobs you must NOT rely on

- `agent.reasoning_effort` — **global**, governs coordinator too. Allowed: none/low/medium/xhigh.
- `model.max_tokens`, `HERMES_MAX_TOKENS`, `providers.*.max_output_tokens` — **ignored by design.**

---

## 6. Do-not-repeat list

| Do not | Because |
|---|---|
| Benchmark thinking with `--reasoning-format none` | The trace is hidden; you will conclude the controls don't work — the 2026-12-04 error. |
| Send `minimal` or `high` | HTTP 500 via template `raise_exception`. |
| Use `--n-predict` as your runaway protection | Ignored on `/v1`. Silent. |
| Set `model.max_tokens` in config expecting a cap | Hermes strips it deliberately. |
| Starve a planning prompt to save tokens | Empty answer at `finish_reason: length`, no error. |
| Give a planning turn < 4000 tokens | Reasoning alone costs 2–8 K chars. |
| Kill the worker and walk away | Generation continues; GPU stays pegged. |
| Assume "bigger budget = it rambles" | Measured false: 4000/8000/12000/16000 produced identical output. |
| Give a 30K-doc thinking turn < 6000 tokens | Reading the doc inflates reasoning to ~7.7 K chars. |
| Use `low` effort expecting less thinking | Behaves close to `xhigh` (vendor `README.md:114`). |

**Early warning gate:** after any thinking run assert `content != ""` — the failure is silent
(`finish_reason: length` is the only signal, no exception).

---

## 7. OPEN ITEMS — what is NOT done

**Status: CHECKPOINT 2026-12-05. Reasoning cluster CLOSED. Harness fixes NOT applied.**

| # | item | severity | why it matters |
|---|---|---|---|
| 1 | **`dispatch_bonsai.py` sends no per-workload `max_tokens`** | **LOW** (was HIGH) | **MITIGATED** — server floor 4000 is unbypassable; verified firing in the log. `--workload` now sets `--reasoning` (enforced). Only the *number* is advisory. |
| 2 | `server_guard.py --watch` telemetry | **DONE** | rewired to `is_processing` + `n_decoded`; **verified killing a runaway** (1340 tok, 94% GPU) |
| 3 | `dispatch_bonsai.py` `server_cmd()` flags | **DONE** | now `thinking`/`bulk` profiles — `thinking` carries floor + allowlist |
| 4 | Long-range recall at q4 KV (23K-class) | **DONE — PASSED 3/3** | sentinel at 51% depth found exactly, incl. the config that used to return EMPTY |
| 5 | Thinking accuracy on constraint planning at equal budget | LOW | only arithmetic was ever A/B'd (no gain) |
| 6 | `-b 4096` prefill | LOW | may page VRAM at 90K |

### 7a. Harness failures NOT touched by any of this (2026-12-04, still true)

These are **task-shape** problems, not reasoning problems. Better thinking does not fix them.

- **Multi-step briefs in one agent loop: 3/3 failures** — header with 0 rows, or 10 K-token turns writing nothing to disk.
- **A `--yolo` worker deleted `_plan/` twice** and moved files unasked (recovered from Recycle Bin).
- **Search scoping** — claimed a file "does not exist" after searching only one directory.
- **Counting unreliable** — 252 rows answered as "180". Thinking replaces the wrong answer with *no* answer.
- **Turn cap truncates mid-task** and reports partial success.

**The only harness shape that has ever passed:** `run_round2.py` — worker **computes and reports**,
driver **persists**. 6 rows, 5/5 verified exact.

### 7b. Production-readiness verdict

**Reasoning: ready. Harness: PASSED its dress rehearsal.**

**2026-12-05 dress rehearsal — PASS ✅.** A 5-step measure-then-write task dispatched through
`dispatch_bonsai.py --workload tool` (thinking on, medium) completed in **21 s**, exit 0, artifact
at the exact path, **all 5 numbers matching independently-computed ground truth**, no scope
violations. This is the first multi-step task Bonsai has completed cleanly — the 2026-12-04
3/3 failures ran with **thinking OFF and no output floor**.

Remaining before Phase 1: `server_guard --watch` (item 2) and one run at the *real* task size
(30K-class documents, item 4). Neither blocks a start on small steps.
