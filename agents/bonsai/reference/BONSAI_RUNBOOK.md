# RUNBOOK — Ternary Bonsai 2.5 27B (local worker, RTX 3080 10 GB, Windows)
**Status:** adopted 2026-11-28 · Cross-project by design (model + GPU facts, not project facts).
**Project-side playbook (how to delegate against a plan):** `E:/1TradingApp/TradingTools/miniend/scripts/charttools/dev/BONSAI_DELEGATION.md`
Measurement log: `BONSAI_NOTES-2026-11-27.md` ·
Skill: `model-selection` → `references/bonsai-2.5-27b-runbook.md`

---

## 1. Start it (the one command that matters)

```bash
cd /e/models/Bonsai-demo && ./bin/cuda/llama-server.exe \
  -m "E:/models/Bonsai-demo/models/bonsai25-gguf/27B/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf" \
  -ngl 99 -c 90112 -fa on --jinja -np 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
  --reasoning-budget 0 --reasoning-format none \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --host 127.0.0.1 --port 8080
```

Measured: **9,588 MiB · 143 tok/s decode · 297–669 tok/s prefill · 652 MiB spare**.
`/slots` → `n_ctx: 90112` (clears a 64,000 minimum-context gate with 24K slack).

Verify it came up correctly before trusting it:

```bash
curl -s http://127.0.0.1:8080/slots        # expect {"n_ctx":90112,"speculative":true,...}
nvidia-smi --query-gpu=memory.used --format=csv,noheader   # expect ~9,5xx-9,6xx MiB
```

Stop it: `powershell -Command "Get-Process llama-server | Stop-Process -Force"` → VRAM should return to ~750 MiB.

---

## 2. Pick a config (options, all measured)

| your task | flags | ctx | VRAM | decode |
|---|---|---|---:|---:|
| focused work, max precision | `--cache-type-k f16 --cache-type-v f16` | 32,768 | 8,930 | ~148 |
| **daily / 64K gate / agent threads** | `--cache-type-{k,v} q4_0` | **90,112** | **9,588** | **143** |
| max context, watch the VRAM | `q4_0` | 98,304 | 9,780 | 145 |
| don't | `q4_0` | ≥106,496 | >10,000 | ⚠️ pages |

`⇄` predictions for any size: **`VRAM ≈ baseline + 5,939 + 873 + 23.03 KiB × ctx`**

- `873 MiB` is the fixed cost, mostly the MTP draft context (measured 862 MiB). Dropping MTP (`--spec 0`)
  buys ~+37K tokens but halves speed (~145 → ~69 tok/s). **Keep MTP.**
- **Quality cost of q4 KV: +0.17 % perplexity** (5.3226 ± 0.070 → 5.3317 ± 0.070 on 67.5K tokens) — below
  the noise floor. Long-range recall is the untested risk (`bin/cuda/llama-retrieval.exe`, not yet run).

---

## 3. Limitations (the honest list)

| limitation | detail |
|---|---|
| **>100K context** | impossible here. 153K needs 3.4 GiB KV at q4; the card has ~2.5 GiB. |
| **Windows silently pages** | if VRAM stops rising ~linearly with ctx, WDDM is paging to system RAM: no error, decode halves (measured 143 → 76.5 at 9,947 MiB). Keep ≥400 MiB free. |
| **Quality** | junior-dev. Produced syntactically valid but semantically wrong SQL in one probe. **Review gate mandatory.** |
| **Empty think block** | content starts with an empty `` even with reasoning off. Strip client-side. |
| **No fork, no run** | needs the PrismML llama.cpp build; stock llama.cpp reads only the `Q2_0` band, not `PTQ1_0`/`PQ2_0`. |
| **One model at a time** | 8.5–9.6 GiB resident; nothing else fits on a 10 GB card. |
| **Data boundary** | this is the *only* arm that keeps proprietary trading material on-machine. Free cloud workers log/train upstream. |

---

## 4. As a sub-agent

**No proxy required.** `opencode_proxy.py` only exists to work around opencode's free-tier
"within OpenCode" rule + BASIC auth. A llama-server already speaks OpenAI `/v1` + `tool_calls`.

Hermes subagents — `config.yaml` (back it up first; a revert copy lives at `config.yaml.bak-bonsai`):

```yaml
delegation:
  model: bonsai-2.5-27b
  provider: openai
  base_url: http://127.0.0.1:8080/v1
  api_key: sk-local
  api_mode: openai
```

Children inherit the **full Hermes tool registry + profile skills** — the harness provides tools, the model
only picks them. Caveats: start the server *before* delegating; children begin in the Hermes install dir
(pass `TERMINAL_CWD=E:/1TradingApp` or absolute paths); a 27B junior's plan is worse than a cloud model's, so
use this for *unleakable* work, not as a general upgrade.

**VERIFIED 2026-11-28.** A Hermes child ran on `bonsai-2.5-27b`: 14.5 s, 2 API calls, used the terminal tool,
`skills_list` available, and the server log shows its traffic (`prompt eval 11,485 tokens / 12.4 s @ 924 tok/s`,
decode 108.9 tok/s, draft acceptance 87.5 %). **The child's `pwd` was `/e/1TradingApp`** — it inherited the
parent's cwd, so the "starts in the Hermes install dir" gotcha only bites when `TERMINAL_CWD` is unset.

⚠️ Cost to know: the **first call of every child is ~11.5K prompt tokens** (Hermes system prompt + full tool
schema + skills index). That's ~12.4 s of prefill before the model emits a single token, then ~120 tok/s. A
22-iteration child therefore costs minutes of wall clock — fine for unleakable work, wrong for quick lookups.

---

## 5. Receipts

_(appended as tests complete — the only section that should ever be edited with new evidence)_

- 2026-11-28 — 88K/q4/MTP launch: `/slots` `n_ctx: 90112`, 9,588 MiB, 143.2 tok/s, prefill 296–669 tok/s.
- 2026-11-28 — Hermes subagent on Bonsai: child completed (`deleg_5fae350d`, model `bonsai-2.5-27b`, 14.5 s,
  2 calls); server log task 1 = 11,485 prompt tokens @ 924 tok/s, 30 gen @ 108.9 tok/s; task 19 = 63 prompt
  (cache hit) @ 227 tok/s, 53 gen @ 120.8 tok/s. Tools + `skills_list` present.

---

# 6. Field report — first real tasks on plan verification (2026-11-28)

Three read-only audit tasks from `PLAN_restructure.md`, dispatched at once on a **single slot** (`-np 1`),
each result cross-checked against my own commands.

| task | child's claim | my verification | score |
|---|---|---|---|
| **T1** `build_band_lookup.py` (474 lines / 11× `07-09` / 3 `.md` / no `--section`) | all 4 TRUE, with `path:line` | **exact match on all 4** (474 ✓, 11 ✓, `.md` at 80-82 ✓, argparse 433-436 only `--out/--quiet` ✓) | ★★★★★ |
| **T2** registry feature IDs (plan: 24, 21 once) | "FALSE — 29 distinct, 27 once, wrong on both counts" | raw 29/27 ✓ **but the verdict is wrong**: `sections[].features[].id` = **24 distinct** (plan right), **22** once (plan off by one). It counted 5 `payload_tools` ids too | ★★☆☆☆ |
| **T3** band-window copies (plan: 3) | 5 files, table with `path:line` | 5/6 correct (`BANDS` 94-103 ✓, `TOOL_WINDOWS` 112-115 ✓, 3 template JSONs ✓), **one false negative**: claimed `build_0700_payload.py` "does not exist" — it exists at `07-09am_open/chart/build_0700_payload.py`; it had only searched inside `charttools/` | ★★★★☆ |

## Confirmed traits

- **Measures instead of guessing.** T1 composed 4 commands in one `terminal` call and then re-read the file to
  confirm. No invented numbers across 15 cross-checked facts.
- **Read-only discipline held 3/3**: `git status` unchanged after the batch.
- **Finds real doc errors** — it is genuinely useful as an auditor, on unleakable material, at $0.

## Confirmed limitations (each with a fix to put in the brief)

1. **Scope creep in conclusions** (T2, T3). It answers the question *it searched*, not the one asked:
   "not found under `charttools/`" became "does not exist in the tree"; a whole-file id count was compared
   against a claim scoped to `features[]`. → *Name the scope explicitly: "count only ids under
   `sections[].features[]`", "the repo root is E:/1TradingApp, not just this folder".*
2. **No search budget** (T3). 21 API calls / 524 s on a grep task, still broadening after 8 min; needed a steer
   to stop. → *"Max 5 search commands, then report what you have."*
3. **Presents its scratchpad** (T2): a dead placeholder command before the real one.
4. **No semantic nuance**: correct counts, wrong jurisdiction. Do not let it phrase a verdict as TRUE/FALSE
   without stating which set it counted.
5. **Context accumulation**: single prompts of 48,760 and 49,578 tokens observed. On an 88K slot a chatty task
   will hit the wall. → *"Report in ≤300 words; do not dump file contents."*

## Operational rules derived

- **One child at a time** on this card. With `-np 1` the batch's 524 s is the *sum* of all children, not the
  slowest — a child's duration in a concurrent batch is not a model-speed measurement.
- **Always give an acceptance command.** T1 was the best performer precisely because its brief defined
  what "correct" looks like.
- **Never accept a verdict — accept the numbers.** Both failures were in the verdict line, not the measurement.
