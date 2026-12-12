# BONSAI LIMITS & BEHAVIOUR — measured 2026-12-04

**Model:** `Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf` · **build** `b12178-03ec60072` (PrismML fork)
**Box:** RTX 3080 10 GB · Windows · llama-server on `:8080`, `-np 1`, `-c 90112`, q4_0 KV
**Method:** live `/v1/chat/completions`, `temperature 0.0`, `max_tokens >= 200` unless stated,
timings from `response.timings` + the server log. Ground truth computed independently in Python.

This file is the evidence behind the limits listed in `BONSAI_RUNBOOK.md` §3. It exists because
several "Bonsai is broken/slow" reports turned out to be **measurement errors**, not model faults.

---

## 1. Speed depends on CONTEXT length — not on flags

| prompt tokens | prefill tok/s | decode tok/s |
|---|---:|---:|
| ~25 | — | 150–154 |
| 39,794 | 786–807 | 105–110 |
| 61,770 | 606 | 81 |
| 76,754 (85 % of window) | 523 | 67 |

**The `~30 tok/s` number is a measurement artifact.** A 4-token completion reports ~39.5 tok/s
because fixed per-call overhead dominates a sample that small. Nothing is wrong with the server.
**Rule: never benchmark with `max_tokens < 200`.**

**Prefill also lies when the prompt is cached.** Re-sending a 40 K prompt reported 29–83 tok/s
because `cached_tokens` covered it; the true fresh rate is ~790 tok/s. Use a *new* prompt to
measure prefill, or read `prompt_ms` only when `cached_tokens == 0`.

---

## 2. Thinking is SUPPORTED — and it is OFF in the daily config

The model is a thinking model: its template defaults `reasoning_effort` to **`xhigh`** and always
opens a `<think>` block. Current daily launch sets `--reasoning-budget 0`, so **no reasoning tokens
are generated**.

Same arithmetic question, both configs:

| config | reasoning tokens | answer tokens | wall | decode |
|---|---:|---:|---:|---:|
| `--reasoning-budget 0` | 0 | 150–228 | 2.5–3.0 s | 117–154 tok/s |
| `--reasoning-budget -1` | **~471** (1,508 chars in `reasoning_content`) | ~228 | **9.3 s** | 134 tok/s |

To see reasoning you must also set `--reasoning-format deepseek` (with `none` it is not returned).

### 2a. Effort matrix — `xhigh` is the best of the levels

Same 3 prompts, `max_tokens 6000`, server-level `--reasoning-effort`:

| task | xhigh | medium | low | off |
|---|---|---|---|---|
| NQ P&L + commission (reasoning tok / wall) | **618 / 11.1 s** ✅ | 1,003 / 14.2 s ✅ | 902 / 14.0 s ✅ | 0 / 6.0 s ✅ |
| position sizing (reasoning tok / wall) | **346 / 5.0 s** ✅ | 256 / 5.8 s ✅ | 420 / 7.2 s ✅ | not run |
| CSV row aggregation (5.4 K prompt) | EMPTY@6000 💀 | EMPTY@6000 💀 | EMPTY@6000 💀 | fast, wrong |

- **`medium` is the trap.** The template has instruction branches only for `xhigh` and `low`;
  `medium` gets **no instruction at all**, so the model free-runs and produces *more* reasoning
  than `xhigh`. Do not "downgrade to medium for speed" — it is slower.
- `low` ("keep thinking brief") also produces **more** reasoning than `xhigh` (902 vs 618).
- **No accuracy difference between levels** — all three got the arithmetic exactly right.
- So the only sensible thinking config is the template default, **`xhigh`**.

### 2b. Effort is NOT controllable per request on this build

- `chat_template_kwargs: {enable_thinking:false}` / `{reasoning_effort:"low"}` → **silently ignored**
  (byte-identical output).
- Request-level `reasoning_effort` → **worse than ignored**: sending `"low"` produced 902 reasoning
  tokens vs 618 by default. Only the **server launch flag** works.
- Consequence: "keep thinking on all the time, dial effort per task" is **not implementable**.

### 2c. `--reasoning off` / `--no-reasoning-preserve` do NOT remove the tags

They change the tag shape (empty `<think>\n\n</think>` block vs `<think> </think>`) but the tags
stay in `message.content`. **The tags are a template prefix, not generated output** — with budget 0
a reply reports `completion_tokens: 2` while content still shows them. **Strip client-side.**

---

## 3. Structured output: `response_format: json_object` returns HTTP 400

```
{"error":{"code":400,"message":"Failed to initialize samplers: Unexpected empty grammar stack
after accepting piece: <think (248068)","type":"invalid_request_error"}}
```

The JSON grammar cannot accept the template's `<think` token. **Do not use `response_format`.**
Workaround, validated 2/2: ask for JSON in the prompt ("output ONLY valid JSON") at
`temperature 0`, then strip the think tags. Prompt-JSON is reliable; the grammar path is not.

---

## 4. Counting and aggregation are unreliable — do not use the model for them

A 252-row CSV, asking for `sum(ticks where session=B)`, `max(dollars)`, `row count`:

| config | result |
|---|---|
| thinking off | answered `180` rows (truth 252) — fast, wrong |
| thinking on (any effort) | **empty answer**, `finish_reason: length` at 6,000 tokens |

Thinking does not fix counting; it replaces a wrong answer with **no answer**. **Make the model emit
SQL/pandas and execute that.** Counting is a tool job.

**Guard:** after any thinking run, assert `message.content != ""` — the failure mode is silent (no
exception, `finish_reason` is the only signal).

---

## 5. Context and VRAM ceiling

- 90,112 ctx at q4_0 KV → **9,588–9,723 MiB used, ~330–400 MiB free**.
- A 76,754-token prompt (85 % of the window) completed: 523 tok/s prefill, 67 tok/s decode.
- **Do not raise `-b`/`-ub`** to speed prefill: only ~340 MiB is free at 90 K.
- Above ~98 K ctx the card pages to system RAM and decode halves **with no error** (see runbook §3).
- Reasoning costs **no extra VRAM**: the KV cache is allocated up-front by `-c`. Do not shrink the
  context "to make room for thinking" — there is nothing to make room for.

---

## 6. Prompt cache behaviour

The KV cache persists between requests on a single slot. Keeping large documents in a **stable
system message** and appending each question as the **last user message** yields ~100 % prefix
reuse — repeats cost a fraction of a second instead of a full re-ingest. **Never restart the server
between related questions**; that throws the cache away.

---

## 7. Verified working (do not re-test)

| capability | evidence |
|---|---|
| native `tool_calls` | `finish_reason: tool_calls`, correct function name + args JSON |
| prompt-instructed JSON | 2/2 valid objects |
| 85 %-of-window prompt | completed, no truncation, no crash |
| arithmetic accuracy | P&L $80.85 net, 75 ticks, $12.90 commission — correct with and without thinking |
| position sizing | 33 contracts, $141.90 commission — correct at all three effort levels |

---

## 8. Recommended configurations

| workload | launch flags |
|---|---|
| **daily**: reading, extraction, transcription, briefs | `--reasoning off --no-reasoning-preserve --reasoning-budget 0 --reasoning-format none` |
| a specific hard reasoning step | `--reasoning-budget -1 --reasoning-format deepseek --reasoning-effort xhigh`, `max_tokens >= 3000`, empty-content guard |
| never | `--reasoning-effort medium`; `response_format: json_object`; asking it to count rows |

Flip cost is ~5 s (warm OS cache), so choosing per task is cheap.

---

## 9. Still open (not measured)

- **Long-range recall at q4 KV** — perplexity cost is +0.17 % (noise floor), but retrieval accuracy
  at 60–80 K tokens is untested. `bin/cuda/llama-retrieval.exe` exists and has never been run.
- **Larger prefill batch** (`-b 4096`) — untested because free VRAM (~340 MiB) makes paging likely.
- **Thinking on a genuinely novel reasoning task** — the A/B used arithmetic and aggregation only;
  both are cases where thinking showed no gain. A multi-constraint planning task may differ.

---

## 10. Worker-loop failures observed 2026-12-04 (agent harness, not the model server)

These are the failures that cost real time. All three inventory dispatches failed; the model was not
at fault — **the task shape was**.

| # | Failure | Evidence | Rule |
|---|---|---|---|
| 1 | **Multi-step tasks do not survive one agent loop** | 3 dispatches for a 6-step inventory: 17 turns/no file, then header-only at turn 7, then header-only with 0 rows | **One dispatch = one tiny step.** One command + one append, ~30 s. |
| 2 | **It drafts in-context instead of writing** | header written at turn 7, then a **10,283-token single turn (104 s)** producing nothing on disk | Write-first: artifact + skeleton in the FIRST tool call; append after EACH step. |
| 3 | **Thinking on mechanical work is pure cost** | 10,283 tokens in one turn vs ~250 with thinking off over the same work | Mechanical rounds: `--reasoning-budget 0`. Design rounds: `-1 --reasoning-effort xhigh`. |
| 4 | **Killing the client does NOT stop generation** | GPU stayed at 94 % / 85 °C for minutes after `Stop-Process` on the worker | Only `Stop-Process -Name llama-server` (or the server's own stop) ends it. Warn the user. |
| 5 | **Concurrent requests destroy the cache** | worker turns 29–40 s each while the coordinator sent test requests; 0.2 s when run alone | Never touch `:8080` while a worker runs. One KV slot. |
| 6 | **`*.gguf` glob picks the mmproj** | the 27B dir holds `mmproj-Q8_0`, `PQ2_0-mtp`, `PTQ1_0-mtp`; a glob loaded the 629 MB projector | Always use the literal filename `Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf`. |
| 7 | **A failed PowerShell step aborts an `&&` chain** | launch chain died silently; server never started, old log left in place | Separate the kill and the launch, or join with `;`, and verify `/health` after. |
| 8 | **Writing docs while a `--yolo` worker runs is unsafe** | `GUIDE-PLAN-v2-restructure.md` was reported written (`verified: true`) and was absent minutes later; the rewrite with no worker running persisted | Write coordinator docs with no worker active, then confirm with `ls`. |
| 9 | **A `--yolo` worker performs UNASKED file operations** | during three benign append instructions it: deleted `TradingTools v2/_plan/` **twice** (both copies found in the Recycle Bin at 19:36:30), moved `GUIDE-PLAN-v2-restructure.md` from `agents/bonsai/evidence/` into `TradingTools v2/`, and created an empty `New folder` | **Never point `--yolo` at the live tree.** Have the worker COMPUTE and REPORT (`RESULT path=… FILES=… MB=… CLASS=…`) and let the driver persist (`run_round2.py`). Row data survives any deletion because the driver holds it. |
