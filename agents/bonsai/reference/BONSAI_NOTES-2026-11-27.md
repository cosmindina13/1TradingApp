# Bonsai 2.5 27B — decision record & measurements

> **Archive, not a runbook.** To *run* it see `BONSAI_RUNBOOK.md`; to *delegate* work to it see
> `E:/1TradingApp/TradingTools/miniend/scripts/charttools/dev/BONSAI_DELEGATION.md`.
> This file keeps **why the config is what it is, and the measurements behind it.**

**Date:** 2026-11-27/28 · **Machine:** RTX 3080 10 GB (10,240 MiB), driver 617.42 · **Written by:** Hermes (raccoon)

Scope: Bonsai only. Every number below was measured or run on this machine; vendor-card claims are labelled.

---

## 1. What is on disk

| File | Size | Runs? |
|---|---:|---|
| `E:/models/Bonsai-demo/models/bonsai25-gguf/27B/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf` | 6.23 GB | ✅ **verified running — the one we use** |
| `…/Ternary-Bonsai-2.5-27B-PQ2_0-mtp.gguf` | 7.49 GB | ✅ but redundant on CUDA — **delete candidate (7.5 GB)** |
| `…/Ternary-Bonsai-2.5-27B-mmproj-Q8_0.gguf` | 0.63 GB | vision projector only; skip for code work |

Fork runtime: `E:/models/Bonsai-demo/bin/cuda/llama-server.exe` (release `prism-b12178-03ec600`, Windows CUDA 13.3).
**Stock llama.cpp b11556+ reads only the `Q2_0` band** — `PTQ1_0`/`PQ2_0` need this fork.

Model: 1.76 bpw ternary, 27B (vendor's 27B backbone), 262K training ctx, Apache-2.0, released 2026-11-24.

---

## 2. Measured capability

| Metric | Measured |
|---|---:|
| K/V per token (FP16) | 64 KiB (vendor `KV-CACHE.md`) — **measured 67.5–68** |
| VRAM @ 32K ctx, FP16 KV, full offload | **9,882 / 10,240 MiB** (~358 MiB spare) |
| Decode, MTP on (`n-max 3`, `p-min 0.1`) | **81.5 – 120.5 tok/s** (log `eval time`); 143–148 at 88K/Q4 |
| MTP draft acceptance | **55 % – 86 %** across 7 requests (43/78 … 98/114), mean draft len 2.6–3.6 |
| Prompt eval | **182 – 372 tok/s** at 32K; **924 tok/s** on an 11.5K subagent prompt |
| Decode **at 61–62K of context** (real subagent traffic, 2026-11-28) | **111 – 121 tok/s**, MTP acceptance **87 – 98 %** (`mean len` 3.6–4.0) |
| Native `tool_calls` round-trip | ✅ valid name/args, correct after tool-result feedback |
| Format compliance ("SQL only, no fences") | ✅ 2/2 |
| **Quality** | junior-dev: one probe produced **valid but semantically wrong** SQL (`MIN(CASE WHEN x=boundary THEN open END)` → NULL instead of `arg_min`). **Never ships unsupervised.** |

---

## 3. Launch commands

### First working launch (32K, FP16 KV — kept for history)
```bash
cd /e/models/Bonsai-demo && ./bin/cuda/llama-server.exe \
  -m "E:/models/Bonsai-demo/models/bonsai25-gguf/27B/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf" \
  -ngl 99 -c 32768 -fa on --jinja -np 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
  --reasoning-budget 0 --reasoning-format none \
  --host 127.0.0.1 --port 8080
```

### FINAL CONFIG (decided 2026-11-28 — use this)
```bash
cd /e/models/Bonsai-demo && ./bin/cuda/llama-server.exe \
  -m "E:/models/Bonsai-demo/models/bonsai25-gguf/27B/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf" \
  -ngl 99 -c 90112 -fa on --jinja -np 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
  --reasoning-budget 0 --reasoning-format none \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --host 127.0.0.1 --port 8080
```
`-c 90112` = 88K: **9,588 MiB, 143 tok/s decode, 297–669 tok/s prefill**, 652 MiB headroom.
`/slots` reports `n_ctx: 90112` — clears a 64,000 minimum-context gate with 24K of slack.

---

## 4. Gotchas found

- **Empty think prefix** is emitted even with `--reasoning-budget 0`. Strip it client-side.
- **No `presets/llama.cpp/mtp-cuda.json`** in the repo despite the HF card listing it — take the MTP flags from
  `scripts/start_llama_server.ps1` (defaults `n-max 3`, `p-min 0.1`).
- `./setup.sh` **refuses on Windows** ("Unsupported OS … Use setup.ps1"). Windows path:
  `powershell -ExecutionPolicy Bypass -File setup.ps1`.
- setup downloads **both** `PTQ1_0` and `PQ2_0` (it hedges before it knows the GPU) = 7.5 GB wasted.
- `-ngl 99` + `failed to fit params … abort` is **benign** (layers were set explicitly) — not an error.
- At 32K with FP16 KV we sit at 96 % VRAM: **64K FP16 does not fit.**

---

## 5. VRAM formula and the capacity rule

Fit to 3 measured points, max error 2 MiB:

```
VRAM ≈ desktop_baseline + 5,939 MiB (weights) + 873 MiB (fixed, mostly MTP draft ctx) + 23.03 KiB × ctx_tokens
```

| ctx | VRAM @ base 730 | @ base 1,000 | status |
|---|---:|---:|---|
| 32,768 | 8,660 | 8,930 | comfortable |
| 65,536 | 9,198 | 9,468 | measured, 147.8 tok/s |
| **90,112** | **9,588** | 9,858 | **measured, 143.2 — DAILY** |
| 98,304 | 9,780 | 10,050 | measured 145.2 — hard ceiling |
| 106,496 | 10,020 | 10,290 | pages to system RAM |

The 873 MiB fixed cost is mostly the MTP draft context (measured 862 MiB at 32K). Dropping MTP (`--spec 0`)
buys ~+37K tokens but halves decode (~145 → ~69 tok/s) — bad trade for agent work.

### Capacity rule (this bit cost an hour)
**Windows WDDM silently oversubscribes VRAM** — it pages the excess to system RAM, prints no error, and
halves decode. Measured: V-only-Q4 at 48K = 9,796 MiB / 143 tok/s; at 64K = 9,947 MiB / **76.5 tok/s**
(VRAM rose only +151 MiB for 16K more tokens — physically impossible, so it was not resident).

**Detection: if VRAM does not rise ~linearly with ctx, it is paging. Rule: keep ≥400 MiB free.**

---

## 6. KV cache modes and what they cost

| mode | KiB/token | 64K VRAM | decode @64K | verdict |
|---|---:|---:|---:|---|
| FP16 both | 67.5–68 | won't fit (>10.2 GiB) | — | quality reference only, ≤32K |
| K FP16 + V `q4_0` | 23.5 | 9,947 (pages) | 76.5 | saves 669 MiB at 32K, breaks at 64K |
| **`q4_0` both** | **23.03** | **9,198** | **147.8** | **the config** |

Why not always KV4: K feeds the softmax (its errors get exponentiated) while V errors average out; block quant
with one scale per 32 values lets outliers poison their neighbours; and a degraded cache fails **silently**
(forgets a path, drops a constraint) rather than producing visibly worse prose.

### Quality cost of Q4 KV — measured with `llama-perplexity`
Corpus 270 KB / ~67,558 tokens (repo docs + scripts), 162 chunks @ n_ctx 512:
```
FP16 KV : PPL = 5.3226 ± 0.06989
Q4   KV : PPL = 5.3317 ± 0.07005      Δ = +0.0091 = +0.17 %  =  0.13× the error bar
```
Below the noise floor on local fluency. **Not yet tested:** long-range recall — `llama-retrieval.exe` ships in
`bin/cuda`; treat Q4 past ~40K of context as unproven until that runs.

### Determinism warning
Same prompt at temperature 0 produced **different-length answers** across KV modes (162 vs 98 tokens) — both
valid SQL, different bytes. A pipeline that expects reproducible output must pin one mode and never flip it
mid-session (flipping also invalidates the prompt cache and forces a full re-prefill).

---

## 7. Sub-agent wiring (VERIFIED 2026-11-28)

Delegation currently points at Bonsai. **No proxy needed** — `opencode_proxy.py` exists only to satisfy
opencode's free-tier "within OpenCode" rule + BASIC auth; this server already speaks `/v1/chat/completions`
with native `tool_calls`.

```yaml
delegation:
  model: bonsai-2.5-27b     # label only; the server ignores the name
  provider: openai
  base_url: http://127.0.0.1:8080/v1
  api_key: sk-local         # must be non-empty
  api_mode: openai
  max_iterations: 13
  child_timeout_seconds: 300
  max_concurrent_children: 1
```

Receipt: a child ran 2 calls in 14.5 s; server log task 1 = **11,485 prompt tokens @ 924 tok/s** (system prompt
+ tool schema + skills index), then 30 tokens @ 108.9 tok/s; task 19 = 63 prompt (cache hit) @ 227 tok/s.

Gotchas: the server must be running **before** delegating (otherwise children die with a connection error);
children inherit the parent's cwd — start the session in `E:/1TradingApp`; strip the empty think block.
**Every child pays ~11.5K prompt tokens / ~12.4 s of prefill before its first output token.**

---

## 8. Test harness

`E:/AI models/tests/measure.py` — `--ctx a,b,c` `--kv f16|vonly|q4` `--spec 0|1`, writes `results/<run>.jsonl`
plus `results/server-ctx<N>.log`. **It discards a warm-up request**: the first CUDA call measured 5.7 tok/s cold
vs 800 tok/s warm — cold numbers are garbage.

---

### Observed in real use (2026-11-28)
Three read-only child tasks produced **35 server requests, 20 of them over 40K tokens, max 62,229**. Decode stayed
at 111–121 tok/s with 87–98 % MTP acceptance, so **long context costs VRAM, not throughput**. The ceiling that
matters is the 88K slot, and a chatty child gets there fast.

---

## 9. Open questions (Bonsai only)

- Does `--cache-type-v q4_0` alone hold quality on the SQL task while freeing ~669 MiB at 32K? (measured fast at
  32–48K, collapsed at 64K)
- Does Q4 KV survive long-range recall at 40–88K? (`llama-retrieval.exe` not yet run)
- Can Bonsai be registered as an opencode provider and selected per dispatch?
- Is the empty think block stripped by opencode's parser, or does it poison the transcript?
- Delete `PQ2_0-mtp.gguf` (7.5 GB) — confirmed redundant on CUDA, still on disk.
- An **older Bonsai 2** build (the `PQ2_0` band, refused by the stock runtime) is still sitting in the model
  library under a different section folder — superseded, not used, harmless.

---

*Sections 2, 5, 6 and 7 were measured or run on this machine on 2026-11-27/28. Vendor-card numbers are labelled
as such. Raccoon says: trust the ones with a denominator.*
