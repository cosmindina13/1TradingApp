# BONSAI — QUICK REFERENCE (read this first)

**Last verified: 2026-12-05.** Everything here was measured on this box. When something goes
wrong, come here first; go to `BONSAI_THINKING-2026-12-05.md` only if you need the evidence.

---

## 1. Start it

```bash
cd "E:/1TradingApp"
python agents/bonsai/dispatch_bonsai.py --start-only --server-profile thinking
# server ready in ~5 s ; log: %TEMP%\bonsai-server.log  (NOT E:/models)
```

Or let dispatch start it automatically. Never hand-roll the flags.

**Binary is mandatory:** `E:/models/Bonsai-demo/bin/cuda/llama-server.exe` (PrismML fork,
fingerprint `b12178-03ec60072`). Stock llama.cpp fails with `invalid ggml type 143`.

---

## 2. The launch line that works

```bash
-ngl 99 -c 76800 -fa on --jinja -np 1 -ctxcp 4 -cms 4096 \
--spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
--reasoning-format deepseek --reasoning-budget 2048 \
--reasoning-max-tokens-floor 4000 \
--reasoning-effort-allow xhigh,medium,none,low --reasoning-effort-fallback medium \
--cache-type-k q4_0 --cache-type-v q4_0 -s 42
```

Five flags carry the whole fix:

| flag | what it buys you |
|---|---|
| `--reasoning-format deepseek` | trace visible in `reasoning_content` — **without it you cannot measure thinking at all** |
| `--reasoning-budget 2048` | thinking can't run longer than 2K tokens |
| `--reasoning-max-tokens-floor 4000` | **stops the empty-answer bug** — lifts any small client `max_tokens` |
| `--reasoning-effort-allow …` | **stops HTTP 500** on unwanted effort levels |
| `--reasoning-effort-fallback medium` | what rejected levels become |

---

## 3. Dispatch it

```bash
python agents/bonsai/dispatch_bonsai.py --workload <name> --task-file brief.md
python agents/bonsai/dispatch_bonsai.py --workload tool --no-start "do the thing"
```

| workload | thinking | effort | use for |
|---|---|---|---|
| `bulk` | off | — | read/extract/transcribe |
| `read30k` | off | — | a big doc, simple question |
| `tool` | on | medium | tool-call turns |
| `analyze` | on | medium | **default** |
| `read30k_think` | on | medium | big doc that needs reasoning |
| `plan` | on | xhigh | hard design |
| `capped` | on | medium | strict cost cap |

`--reasoning LEVEL` is the enforced per-request control. **`max_tokens` is advisory** — Hermes
won't send it; the server floor is the real cap.

---

## 4. Thinking: the rules

- **Per-request, no restart.** All workloads share one server process.
- **Valid levels: `none`, `low`, `medium`, `xhigh`.** `minimal` and `high` → HTTP 500 (unless the
  allowlist flag is set, which turns them into `medium`).
- **`medium` beats `xhigh` under tight budgets** — 2.6× less reasoning, 2.8× more answer.
- **Reasoning is deterministic.** Same prompt = same reasoning length, no matter the budget.
  A bigger `max_tokens` is **safe** — it does not ramble.
- **`low` ≈ `xhigh`** in behaviour. Don't use it expecting economy.

---

## 5. Budgets — the numbers that matter

| budget | caps | where |
|---|---|---|
| `-c 76800` | prompt + reasoning + answer (one window) | launch |
| `--reasoning-budget 2048` | thinking only | launch / `thinking_budget_tokens` |
| `max_tokens` | reasoning **+** answer | request (advisory here — floor governs) |

**Reasoning needs no reserved context.** It lives in the same window and is discarded after the
turn. Conversion: **reasoning tokens ≈ chars ÷ 4**.

Planning turn needs **≥ 4000** tokens. A 30K-doc thinking turn needs **≥ 6000**.

---

## 6. When it misbehaves

| symptom | cause | fix |
|---|---|---|
| **Empty answer, `finish_reason: length`** | reasoning ate the budget | floor is off, or turn is genuinely too big — raise budget |
| **HTTP 500 "Unexpected reasoning effort"** | sent `minimal`/`high` without the allowlist | add `--reasoning-effort-allow` |
| **Thinking never happens** | `agent.reasoning_effort: none` in Hermes config, no `--reasoning` passed | pass `--workload` |
| **GPU pegged at 90%+, won't stop** | `--n-predict` is **ignored on `/v1`**; Hermes sends no `max_tokens` | restart with the floor; run `server_guard.py --watch` |
| **Killed the worker, GPU still busy** | llama-server finishes abandoned requests | `python agents/bonsai/server_guard.py --stop` |
| **HTTP 400** | prompt exceeds 76,800 tokens | split the document |
| **~4 tok/s** | VRAM paged (>9,800 MiB) | free the GPU, relaunch |
| **`invalid ggml type 143`** | stock llama.cpp | use the fork binary |
| **Server exits immediately** | bad flags | `%TEMP%\bonsai-server.log` |

---

## 7. The watchdog

```bash
python agents/bonsai/server_guard.py --probe                    # state + GPU
python agents/bonsai/server_guard.py --watch --max-seconds 300  # auto-kill runaways
python agents/bonsai/server_guard.py --stop                     # stop now
```

Telemetry comes from `/slots` (`is_processing`, `next_token[0].n_decoded`).
**`slot.n_past` is always `None`** and **`/metrics` returns 501** — don't use them.

---

## 8. What you may and may not rely on

**Rely on:** `--reasoning LEVEL` per dispatch · the server floor · the watchdog · `-c 76800`.

**Do NOT rely on:** `--n-predict` (ignored on `/v1`) · `model.max_tokens` · `HERMES_MAX_TOKENS` ·
`providers.*.max_output_tokens` · `providers.*.extra_body` (custom-provider only) ·
`response_format: json_object` (HTTP 400).

---

## 9. Where the evidence lives

| need | file |
|---|---|
| why a flag exists, full measurement tables | `reference/BONSAI_THINKING-2026-12-05.md` |
| server ops, harness rules, troubleshooting | `BONSAI_OPERATIONS.md` |
| one-screen commands | `CHEATSHEET.md` |
| superseded 12-04 limits | `reference/BONSAI_LIMITS-2026-12-04.md` |
| test artifacts | `evidence/` |
