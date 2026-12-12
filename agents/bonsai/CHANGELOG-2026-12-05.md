# BONSAI — CHANGELOG 2026-12-05

One page. What broke, what fixed it, what the evidence is.

---

## The four things that were wrong before today

| # | Old belief | Truth | Fixed by |
|---|---|---|---|
| 1 | "Per-request thinking control is ignored" | It works. `--reasoning-format none` was **hiding** the trace, so the 12-04 tests measured suppressed output and concluded "ignored". | `--reasoning-format deepseek` + `--reasoning <level>` |
| 2 | "`medium` is the rambling trap" | `medium` is the *better* setting under tight budgets. | `medium` is now the default effort |
| 3 | "Thinking returns empty answers on big tasks" | Not rambling — a **budget race**. Reasoning length is deterministic and does not grow with `max_tokens`. | `--reasoning-max-tokens-floor 4000` |
| 4 | "Killing the worker doesn't stop the GPU" | True, and the upstream cause is `--n-predict` is **ignored on `/v1`** + Hermes sends no `max_tokens`. | floor + `server_guard.py` |

---

## Bugs fixed

### A. Empty answers (`finish_reason: length`, no content)

**Cause:** reasoning and answer share one `max_tokens`. A planning turn spends 2–8 K chars on
reasoning; if the cap is smaller, the answer never starts. **Silent — no error.**

**Fix:** `--reasoning-max-tokens-floor 4000` (server-side, unbypassable).

**Evidence:**

| case | before | after |
|---|---|---|
| hard prompt, mt=2000 | 2000 tok, **0 ch content**, length | 890 tok, 1210 ch, **stop** |
| 30K doc, mt=2000 | 2000 tok, **0 ch content**, length | complete answer, **stop** |
| 30K doc retrieval | — | **3/3 found the sentinel at 51% depth** |

### B. HTTP 500 on some effort levels

**Cause:** the chat template `raise_exception`s on any level outside `none/low/medium/xhigh`.

**Fix:** `--reasoning-effort-allow xhigh,medium,none,low --reasoning-effort-fallback medium`.

**Evidence:** `reasoning_effort: high` and `minimal` went from HTTP 500 → 30 tokens, `stop`.

### C. GPU runaway

**Cause:** two silent gaps compounding —
`--n-predict` does nothing on `/v1/chat/completions` (a client asking 999,999 generated 9,861
tokens), and Hermes deliberately refuses to send `max_tokens`
(`tests/gateway/test_output_caps_removed.py`). Killing the client does **not** cancel generation.

**Fix:** the floor (prevention) + `server_guard.py --watch` (enforcement).

**Evidence:** watchdog killed a live runaway at 1,340 tokens / 94% GPU, verified `/health` down.

### D. Telemetry that didn't exist

`slot.n_past` is always `None`; `/metrics` returns **501**. Rewired the watchdog to
`is_processing` + `next_token[0].n_decoded`, which move cleanly (0 → 3525 observed live).

---

## Code changed

**`dispatch_bonsai.py`**
- `server_cmd(port, profile)` — `thinking` (floor + allowlist) vs `bulk`
- `WORKLOAD_PROFILES` — 7 workload templates; `max_tokens` documented as **advisory**
- `--workload` / `--server-profile` flags; `--reasoning LEVEL` wired from the workload

**`server_guard.py`** (new)
- `--probe` / `--watch` / `--stop`; all three verified
- Real telemetry source; 300 s generation cap + 120 s stall detection

**`reference/BONSAI_THINKING-2026-12-05.md`** (new) — full evidence, 380 lines
**`QUICK_REFERENCE.md`** (new) — the one you read day to day
**`BONSAI_OPERATIONS.md`** — thinking section marked SUPERSEDED; runaway row carries the root cause

---

## Test scoreboard

| test | result |
|---|---|
| per-request thinking control (8 configs) | ✅ |
| budget race / determinism (4 budgets, identical) | ✅ |
| 30K-doc empty answer | ✅ fixed |
| `high` / `minimal` 500 | ✅ fixed |
| multi-turn tool loop, thinking on | ✅ 4 turns, both budgets identical |
| **dress rehearsal — 5 steps** | ✅ **5/5 exact, 21 s** |
| **30K retrieval** | ✅ **3/3, sentinel at 51% depth** |
| **watchdog kills a runaway** | ✅ **verified live** |

---

## Still open (low priority)

- Thinking **accuracy** on constraint planning at equal budget — only arithmetic was A/B'd (no gain).
- `-b 4096` prefill — untested, may page VRAM at 90K.
- Harness/task-shape failures from 12-04 (multi-step briefs, `--yolo` scope) are **unchanged** —
  they are not reasoning problems. `run_round2.py` (compute-and-report) is still the safe pattern.
