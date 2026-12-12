# BONSAI OPERATIONS — how to run and delegate to the local 27B worker

**Scope:** the *operating* manual — server, briefing, gates, failure modes.
**Companion:** ``agents/bonsai/reference/BONSAI_RUNBOOK.md`` — hardware + model facts (cross-project, portable).
**Evidence:** every number below was measured on this machine, mostly during the
`charttools` modular refactor (2026-11-28, 12 gated slices).

---

## 1. What it is, and why it exists

| | |
|---|---|
| Model | **Ternary Bonsai 2.5 27B**, PTQ1_0 + MTP (multi-token prediction) draft head |
| Quant | ternary (`PTQ1_0`) — weights near {−1, 0, +1}, which is what makes 27B fit in 10 GB |
| Server | `llama-server` (llama.cpp), OpenAI-compatible `/v1`, port **8080** |
| Where | `E:/models/Bonsai-demo/` |

**Why local matters:** nothing leaves the machine. `.hermes.md` bars real positions,
account data and proprietary trading logic from every `*-free` cloud slug — a local model
is the only worker allowed to see them. That is the whole reason this exists.

**What it is not:** not a reasoning model. It does not plan, and it will not tell you your
plan is wrong. It executes a precise brief. Pair it with a coordinator that does the thinking.

---

## 2. Start it

```bash
cd /e/models/Bonsai-demo && ./bin/cuda/llama-server.exe \
  -m "E:/models/Bonsai-demo/models/bonsai25-gguf/27B/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf" \
  -ngl 99 -c 90112 -fa on --jinja -np 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
  --reasoning off --no-reasoning-preserve \
  --reasoning-budget 0 --reasoning-format none \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --host 127.0.0.1 --port 8080
```

**Always launch it as a background process.** A foreground launch with a long timeout
parks the coordinator for minutes and looks like a hang. (Learned the hard way.)

Flag notes worth keeping:
- `-c 90112` — total context. `.hermes.md` gates on 64K minimum; this clears it with slack.
- `-np 1` — **one** KV slot. Concurrency is not possible without changing this.
- `--cache-type-k/v q4_0` — quantized KV cache. This is what keeps VRAM at ~9.8 GB.
- `--reasoning-budget 0` — thinking OFF: no reasoning tokens are generated. Measured: thinking on
  costs ~471 reasoning tokens and 3–4x wall time with **no accuracy gain** on arithmetic.
- `--reasoning off --no-reasoning-preserve` — stops the template carrying a reasoning trace in
  history. **Note: `<think></think>` still appears in `content` — it is a template prefix, not
  generated output** (a reply reports `completion_tokens: 2` with the tags present). Strip it
  client-side; it is also what makes `response_format: json_object` return **HTTP 400**.
  Evidence: `reference/BONSAI_LIMITS-2026-12-04.md`.
- `--spec-type draft-mtp` — MTP draft head; roughly doubles decode throughput on this model.

### Verify before trusting it (3 checks, ~5 s)

```bash
curl -s http://127.0.0.1:8080/slots        # expect n_ctx 90112, speculative true
nvidia-smi --query-gpu=memory.used --format=csv,noheader   # expect ~9,6xx-9,8xx MiB
curl -s -X POST http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"reply with one word: alive"}],"max_tokens":8,"temperature":0}'
```
A `200` from `/slots` proves the server is listening. **Only a real completion proves it can
generate.** Check both.

### Known start-up noise (ignore it)
```
W common_fit_params: failed to fit params to free device memory: n_gpu_layers already set by user to 99, abort
```
This means a **second** process tried to load while the first owned the VRAM. It exits
cleanly and takes nothing down. Confirm with `/slots` + `nvidia-smi`; if one healthy server
is up and `:8080` answers, you are fine.

---

## 3. Hardware budget

| | |
|---|---|
| GPU | RTX 3080, **10,240 MiB** |
| Model loaded | **9,588 – 9,822 MiB** (varies with fragmentation / other apps) |
| Headroom | ~400–650 MiB |

**Never plan to exceed ~9,800 MiB.** Above that Windows starts paging to system RAM and
throughput collapses — it does not error, it just becomes unusably slow, which is worse.

Concurrency: `-np 1` means one sequence. A second request **queues**, it does not run in
parallel. To get two slots you would run `-np 2` on `-c 90112`, which gives each slot
**45,056** tokens — still 2.4× the observed peak, so it is safe on context. The real cost is
time: llama.cpp interleaves decode on one GPU, so expect **~1.5–1.7×** aggregate, not 2×.
Only worth it for genuinely independent work (e.g. one read-only audit beside one edit slice).

---

## 4. Model behaviour — measured

**Context usage** (53 requests measured):

| | tokens | of 90,112 |
|---|---|---|
| average per request | **~14.9 K** | 16.5 % |
| peak single request | **~18.6 K** | 20.6 % |

**Context is never the constraint.** Do not shrink a brief to save context — you will
under-specify it and that is what actually breaks the run.

**Speed** — it depends on context length, so never quote a single number
(detail: `reference/BONSAI_LIMITS-2026-12-04.md`):

| prompt tokens | prefill tok/s | decode tok/s |
|---|---:|---:|
| ~25 | — | 150–154 |
| 40 K | 786–807 | 105–110 |
| 62 K | 606 | 81 |
| 77 K | 523 | 67 |

A small slice brief runs 25–60 s; a large multi-edit slice 100–130 s.
**`~30 tok/s` is a measurement artifact**: a 4-token completion reports 39.5 tok/s because fixed
per-call overhead dominates. Benchmark with `max_tokens >= 200` or the number is meaningless.
Prefill also lies when the prompt is cached (a repeat 40 K prompt reported 29–83 tok/s).

**Thinking** is supported and OFF in the daily launch (`--reasoning-budget 0`). ⚠️ **SUPERSEDED
2026-12-05 — see `reference/BONSAI_THINKING-2026-12-05.md`.** Three corrections: (1) per-request
`reasoning_effort` is **NOT** ignored (`--reasoning-format none` merely hides the trace; the
2026-12-04 tests measured suppressed output). (2) `medium` is fine; `minimal` and `high` return
**HTTP 500**. (3) The empty answer is a **budget race, not rambling** — reasoning length is
deterministic per prompt and does not grow with `max_tokens`; a bigger budget is safe.
Effort via `chat_template_kwargs.enable_thinking`, or globally `config.yaml` `agent.reasoning_effort`
(none/low/medium/xhigh only). Details: `reference/BONSAI_THINKING-2026-12-05.md`.

**Hard caps** (`AppData/Local/hermes/config.yaml`):

```yaml
delegation:
  max_iterations: 13            # HARD cap on tool-turns
  child_timeout_seconds: 300
  max_concurrent_children: 1
```
`max_iterations` is the binding limit. When a child hits it, the run is **truncated** — it
returns a partial report with `TRUNCATED: hit max_iterations`. **Exit status is not
"success"**; treat the work as suspect and verify from disk.

---

## 5. What it is trusted for

✅ **Trusted**
- Read-only measurement, greps, counts, file inspection
- Single-file edits where **each edit is quoted line-by-line** in the brief
- Additive writes whose values are copied programmatically
- Running a machine gate and pasting its raw output
- Reporting mismatches honestly (it does this well — see §8)

⛔ **Not trusted**
- **Deletions of any kind** without an exact line range and a boundary echo
- Multi-file refactors in one brief
- Deciding *what* to change — it will follow a wrong instruction perfectly
- Judging success: its `PASS` is a claim, not a verification
- Anything needing judgement about scope, architecture, or intent

---

## 6. The brief format (CONTRACT v4)

Every brief has the same skeleton. Deviating costs iterations.

```
CONTEXT
  - what slice this is, what already exists and passes
  - the module path, its export signature, its CTX keys, its return shape
  - the exact file and its line count
  - which lines MUST SURVIVE (name them)
  - shell: bash on Windows, no build step

GOAL — numbered STEP 1..N
  1. READ the boundaries first (give both line ranges)
  2. ADD the import (quote the anchor line to insert after)
  3. DELETE <range> and replace with exactly these N lines (quote them verbatim)
  4. Repoint sites (quote old -> new, one per line)
  5. VERIFY — paste RAW output of these exact commands
  6. SYNTAX GATE — mandatory, paste exit code

CONTRACT v4 (mandatory)
  - SCOPE: edit ONLY <file>. Do not touch other dirs. No backups.
  - PATHS: literal absolute. Do not list directories.
  - DEGRADE: boundary mismatch -> report BLOCKED with what you found and STOP.
  - FINAL MESSAGE: mandatory. Never return an empty response.
  - OUTPUT: under N words.
```

### Rules that measurably reduced iterations

1. **Never hand-predict `grep -c` counts.** Inline comments contain the identifier and
   inflate them. Say *"I believe roughly N, but report the ACTUAL numbers and do not adjust
   them."* A wrong expectation + an obedient child = a false `BLOCKED`.
2. **Name the lines that must survive.** "Line 1373 is `const roleSel = …` — it must not be
   touched." Without that, an over-wide range silently eats neighbouring code.
3. **Quote old → new for every repoint.** Never say "replace all occurrences of X".
4. **Make the syntax gate a literal command in the brief** (§7).
5. **Ask for the boundary echo** after a deletion: `sed -n 'A,Bp' <file>`.
6. **State why**, in the brief, when an ordering is unusual: *"initialise AFTER TOOLBAR
   because it depends on it"*. A child that knows the constraint does not "fix" it.

---

## 7. The gates (this is where quality actually comes from)

### 7a. Pre-flight, before dispatch (coordinator's job)
- **Block size must equal extraction size.** If the page block is 12 lines and you extracted
  15, your boundaries are wrong. This caught a 12-vs-15 over-wide block that would have eaten
  two comment lines belonging to the next function.
- **Earliest call site < declaration point?** If a function is called *before* its
  dependencies exist, you need late binding (§9), not a straight move.
- **Audit every repoint target** for shorthand object syntax (§9).

### 7b. Syntax gate, in the brief (child's job)
```bash
node -e "const fs=require('fs');const h=fs.readFileSync('PAGE.html','utf8');\
const m=h.match(/<script type=\"module\">([\\s\\S]*?)<\\/script>/);\
fs.writeFileSync('_probe.mjs',m[1]);" && node --check _probe.mjs; echo "SYNTAX_EXIT=$?"; rm -f _probe.mjs
```
**This is the single highest-value gate.** One syntax error cost six debugging rounds because
the browser showed only "page did not boot" — twice misdiagnosed as a dead server and a stale
cache. One second of `node --check` would have named the line immediately.

### 7c. Behaviour, after review (coordinator's job)
Counts matching is **not** proof. Call the feature:
- create → does it appear, in the right order?
- remove → does it go, and do the counts return to baseline?
- the extracted function → invoke it through the real UI path, not a hook you assume exists

A duplicated event listener, a frozen `let`, and a stale index all pass a count gate.

---

### 7.4 A gate that cannot fail is not a gate

The single most expensive defect in this project's history: a test that **printed** correct
values and asserted nothing. It passed for two rounds against a stub. Every checklist above
now ends with the same question — *would this go red if the code were wrong?*

**Prove it once, cheaply:**
```bash
cp chart/core/ids.js /tmp/ids.bak
sed -i 's|next: () => .L. + (++seq),|next: () => "X" + (++seq),|' chart/core/ids.js
node dev/check_core.mjs; echo "EXIT=$?"     # must be 1, with FAIL lines
cp /tmp/ids.bak chart/core/ids.js
node dev/check_core.mjs; echo "EXIT=$?"     # must be 0
git status --porcelain chart/               # must print nothing
```
Measured on `check_core.mjs`: the mutation produced **4 FAIL lines and exit 1**; after restore
13/13 PASS, exit 0. That is what makes the suite worth having.

Put the mutation proof **in the brief** as a numbered step, not in your review — the worker
runs it, and you only re-run the two ends. It costs the worker two commands and saves you a
whole review cycle.

---

### 7.5 Review cadence — batch, don't babysit

**Measured across 12 slices: review overhead ran ~3 coordinator steps per 4–6 step worker job.**

- **One dispatch = 4–6 steps.** Fewer than 3 steps: do it yourself or fold it into the next one.
- **Review once, at the boundary, against the machine gate.** Never mid-run; never re-read the
  transcript. `run`-style children deliver one report — that is the review boundary.
- **The gate is what makes batching safe**, not supervision. So *invest in the acceptance
  command* — it buys you scope. A brief with a hard `exit 0` criterion can absorb far more work
  than one without.
- **Verify, don't replay.** Re-run the gate and read the diff; skip re-running the worker's
  internal checks.
- **Re-dispatch only on a failed gate**, with the failing output pasted into the new brief.
- **Give the worker an escape hatch**: *"if a dependency resists for more than 2 attempts, skip
  it and report the gap."* A smaller green suite plus an honest gap beats a truncated run.

---

## 8. Failure modes, decoded

| Output | What it actually means |
|---|---|
| `PASS` | A claim. Verify from disk; never accept it as done. |
| `PASS_WITH_DISCREPANCY` | It did the work and your expected numbers were wrong. **The work is usually right.** |
| `BLOCKED` + counts | Almost always **your** expectation was wrong. Read the counts before re-dispatching. |
| `{}` (empty JSON) | You passed `output_schema={}`. **Omit `output_schema` entirely** and add "never return an empty response". |
| `TRUNCATED: hit max_iterations` | Brief too big or too many edits. Split it. |
| **One turn generates 10,283 tokens, nothing on disk** | Thinking on mechanical work. Restart with `--reasoning-budget 0`; thinking has no measured accuracy gain for scans/counts. |
| **Artifact created with header, 0 rows appended** | Multi-step brief in one agent loop. 3/3 failures 2026-12-04. **One dispatch = one command + one append.** |
| **GPU pegged at ~94% after the worker was killed** | The server finishes abandoned requests. `Stop-Process -Name llama-server` is the only real stop. **Root cause 2026-12-05:** `--n-predict` is IGNORED on `/v1/chat/completions` and Hermes deliberately sends no `max_tokens`, so generation is unbounded. Fix client-side — see `reference/BONSAI_THINKING-2026-12-05.md` §4–5. |
| **Server never started, old log still in place** | An `&&` chain aborted on a non-zero PowerShell exit. Join kill+launch with `;` and verify `/health` after. |
| **Right model not loaded / OOM from a small file** | A `*.gguf` glob grabbed `mmproj-Q8_0.gguf`. Use the literal `...-PTQ1_0-mtp.gguf`. |
| `ReferenceError: X is not defined` | A name in the CTX object is not a page binding (often a *local* that looks top-level). |
| `SyntaxError: Unexpected token '.'` | A shorthand property got a dotted value — see §9. |
| Scratch-file write refusal | It tried to write a result file. Irrelevant; the work is unaffected. |

**Behavioural notes:** the child is obedient to a fault. It will produce invalid JavaScript
because your brief said to. It also *argues with the brief* when your quoted anchor is
slightly off — recent runs corrected indentation, brace lines and expected counts
unprompted. Treat its objections as signal, not noise.

---

## 9. Two patterns that make extractions safe

### 9a. Shorthand trap
If you repoint an identifier that sits in destructuring position:
```js
const o = { a, someFn, b };        // shorthand
// WRONG:  { a, OBJ.someFn, b }   -> SyntaxError
// RIGHT:  { a, someFn: OBJ.someFn, b }
```
Same for an argument list: `initMenu({ addPane, removePane })` → `addPane: PANES.addPane`.

### 9b. Late binding for anything declared later
A bare `let` cannot cross a module boundary (a destructured copy freezes), and a `const`
declared after the module's init throws on reference. Two fixes:

```js
// owning module (a counter shared by two features)
export function makeLineIds() {
  let seq = 0;
  return { next: () => 'L' + (++seq), reset: () => { seq = 0; } };
}

// getters (deps declared later in the page, used only from event handlers)
initWirePane({ log, getPanes: () => PANES, getCreate: () => CREATE })
```
Getters are safe **only if every use is inside a handler that runs after load.** Check that
before relying on it.

---

## 10. Task sizing — what the evidence says

Twelve slices were run on this worker in one session. Iteration counts:

| slice size | calls used | outcome |
|---|---|---|
| 3 small functions, 12 lines, 4 repoints | 16 | pass |
| 1 function, 23 lines, 7 repoints | 14 | pass (2 of my expectations wrong) |
| 98 lines, 8 sites, ambiguous boundaries | 15 | **broke the page** (my brief) |
| 130 lines, 6 sites, all quoted | 13 | pass first try |
| 95 lines, 6 sites, 2 shorthand warnings | 12 | pass first try |
| 1 function + init relocation | 11 | pass first try |

**Rule of thumb: keep a slice under ~15 explicit edits.** Beyond that it hits
`max_iterations` and returns truncated. The 98-line slice that failed had **ambiguous
boundaries**, not too many lines — clarity beats size.

**Best-performing briefs** quoted every old→new line, named the surviving boundary lines,
and included the syntax gate. **Worst-performing** said "replace all occurrences" and left
the boundary to inference.

---

## 11. Cost model

The worker is free; **the coordinator is the bill.** Cost ≈ your tool calls × your context.

- Read only the final report, never the intermediate transcript.
- Dispatch, then stop. Do not poll.
- Never send the whole skill library in `instructions[]` — point at the one skill needed.
- Batch verification into the same turn as the review.

---

## 12. Pre-dispatch checklist

- [ ] Server verified: `/slots` 200 **and** a real completion returned
- [ ] Module exists, `node --check` passes
- [ ] Context block lists path, export, CTX keys, return shape
- [ ] Block boundaries read from disk **this turn** (not remembered)
- [ ] Extraction size == block size
- [ ] Every line that must survive is named
- [ ] Every repoint quoted old → new; shorthand sites given explicit keys
- [ ] Earliest-call-site check done; late binding chosen if needed
- [ ] `grep` expectations stated as estimates, "report actual"
- [ ] Syntax gate command included
- [ ] `output_schema` omitted
- [ ] "Never return an empty response" present

## Post-review checklist

- [ ] `git status` — only the expected files changed
- [ ] Syntax gate run **by you**, exit 0
- [ ] Counts gate (the baseline that has never moved)
- [ ] **Behaviour exercised** through the real path
- [ ] **The gate can actually fail** — mutate the thing it tests, watch it go red, restore (see §7d)
- [ ] Commit per gated slice, tag at each cluster boundary
- [ ] If it reported BLOCKED/PASS_WITH_DISCREPANCY: read the numbers before blaming the child

---

## 13. Stopping it

Kill the `llama-server` process. There is no graceful shutdown needed and no state to flush —
all state is on disk. Before restarting, confirm VRAM is actually released
(`nvidia-smi --query-gpu=memory.used`), otherwise the new instance aborts with
`failed to fit params to free device memory`.

---

## 14. Iteration budget — measured 2026-11-28

`max_iterations: 13`, `child_timeout: 300 s`. Those are the real ceiling, not context.

| task shape | outcome |
|---|---|
| 363-line emitter → `SectionCfg` + `emit(cfg)`, gated by a payload hash | **SUCCESS** — reproduced the payload byte-for-byte |
| 3 JS test modules in one brief | died at the cap, three times over |
| 2 JS test modules in one brief | green |
| large task that must also *self-verify* | never reached verification |

**A large task succeeds when the GATE is external and cheap.** The worker can carry big
mechanical scope; it cannot carry its own verification as well.

**Budget template for 13 calls:** 3 reads · 1 write · 2–3 fix/run cycles · 2 mutation ·
1 restore · 1 run · 1 report. Anything that needs more reads than that is over-scoped.

**Escalation ladder when a worker truncates:** narrow the module count first, then drop the
mutation proof (do it yourself), then split into two dispatches. Never re-run the same brief
that already truncated.

**Give it the floor rule, verbatim:** *"if you are low on iterations, stop adding checks and
make the file RUN CLEAN — 12 passing checks on disk beats 40 that crash."* Workers obey this
and it converts a total loss into a partial win.

---

## 15. Environment traps

These cost real hours. Each one produced a convincing wrong answer.

**`PYTHONPATH` inheritance (the big one).** `execute_code` subprocesses inherit Hermes's
`PYTHONPATH`, so a child `python.exe` imports **Hermes's own numpy** (2.5.4, wrong ABI) instead
of the project's 2.4.6 — surfacing as `No module named 'numpy._core._multiarray_umath'` from
deep inside DuckDB. It passes in `terminal` and fails in `execute_code` for identical commands.
Never conclude "the venv is broken" from this; run project Python from `terminal`, or pass
`env=` with `PYTHONPATH` removed.

**The write guard.** A worker that deletes a file to escape "read before overwrite" loses the
turn AND the file. State it in the brief: *never `rm`; read it, merge, write.*

**`output_schema={}` returns an empty `{}`.** Omit `output_schema` entirely and require a
plain-text final message.

**Dataclasses.** A `tuple` field defaulted to a `list` raises `mutable default ... use
default_factory` — and fields **with** defaults cannot precede fields without. Both were hit
in one 13-call run.

**"The constant lives somewhere else."** Twice a table name that looked local came from a
shared default (`population.usable_sessions(table=...)`). Grep the *caller chain*, not just
the file.

**Git is not a byte baseline.** `git show HEAD:file` normalises CRLF→LF, so comparing against
it reports phantom diffs. Copy the working-tree file first, then `md5sum` both.

---

## 16. When the worker argues with the brief — believe it

Measured over one session, the worker corrected the coordinator **four times**, and was right
every time:

- `removeLine(rec)` takes a *record*, returns `undefined` — not an id and a boolean
- `0` lines renders **1** disabled placeholder option, not 0
- `_shared/payload_core.py` lives at `scripts/_shared/`, not `shared/emitters/`
- two renderers differed in a prose sentence the brief never mentioned

So the brief must say: *"derive every expectation from the SOURCE; if it contradicts this
brief, assert the real behaviour and say so."* A worker that obeys a wrong brief produces
confidently wrong code; one that is licensed to object becomes a reviewer you don't pay for.

Corollary for the coordinator: **verify its contradiction before accepting it** — but expect
to be the one who is wrong.

---

## 17. What the worker is NOT for (confirmed)

- **Deletion.** It will remove a range and report success while the range was wrong.
- **Self-verification.** Its `PASS` is a claim; the mutation proof is the only evidence.
- **Deciding what to change.** It executes a wrong plan perfectly.
- **Anything whose failure is silent.** A half-applied refactor that renders dashes instead of
  erroring is worse than a crash — brief those yourself.

See `reference/BONSAI_RUNBOOK.md` for machine facts and `evidence/` for dispatch receipts.

---

## 18. Two deployment modes (2026-11-28)

Bonsai can be run as a **Hermes child** or as a **full Hermes agent**. Same weights, different
supervision and different danger.

| | A. `delegate_task` child | B. `hermes -z` full agent |
|---|---|---|
| launch | `delegate_task(tasks=[{goal, context}])` | `hermes -z "<task>" --provider bonsai -m bonsai-2.5-27b --yolo` |
| tools | Hermes toolset, auto-approved | same, plus `--skills`, minus whatever `-t` removes |
| limits | 13 iterations / 300 s / 1 child | `agent.max_turns` (13), no delegation timeout |
| quota | none (local) | none (local) |
| returns | structured summary | stdout + exit code |
| supervised | you | whoever shelled out — maybe nobody |

Provider wiring (already in `config.yaml` as `providers.bonsai`):
`base_url http://127.0.0.1:8080/v1`, `api_mode openai`, any dummy api_key.

**Measured:** a Mode-B probe (`echo BONSAI_HERMES_OK`) used the real shell tool and returned in
**68 s, exit 0**. Cost is $0 in tokens; the bill is wall-clock and, if a Hermes coordinator is
waiting, its own context.

**The server is a prerequisite, not a detail.** `hermes -z --provider bonsai` against a
stopped llama-server returns only a connection error, and the launch is a twelve-flag command
(`reference/BONSAI_RUNBOOK.md` §1). `agents/bonsai/dispatch_bonsai.py` exists for exactly that:
it probes `:8080` via `/v1/models`, starts the server detached when it is down, polls until it
answers (measured: ready in ~1 s for the mock, tens of seconds for the real 27B), then runs the
agent. Use `--check` to ask the question without dispatching, and `--no-start` to fail fast.

Toolset names are `hermes tools list` values — `file`, `terminal`, `web`, `skills`... There is
**no `shell` toolset**; passing it yields `Error: invalid_params` in ~4 s.

**Prefer A** when a coordinator is present to review the gate — no nested loop, cheaper to
supervise, and the 300 s cap bounds the damage.
**Prefer B** only for unattended runs that need a local fallback after a free-tier hard cut.

**Mode B trust delta.** The raw child is trusted for read-only work and *additive* single-file
writes, and is not trusted for deletion or in-place edits of live code. A Hermes-wrapped Bonsai
has `rm`, `patch` and `git`, so it is strictly more capable and no more reliable. Consequences:
pin `-t file,terminal`; keep the "never `rm`" clause; budget 10–15 minutes for real work; and never
give it a brief that relies on judgement it has repeatedly failed (see §17).

---

## 2026-12-04 — context reduced to 76,800 + context checkpoints + shared preamble

**Why the change:** at `-c 90112` the prompt-cache pool was fighting for room. The log showed
**26 `making room for prompt cache entry, removing oldest entry` events**, the largest evicting
**5,679 MiB** — because every `--task-file` brief began with different bytes, so llama.cpp could not
reuse a prefix and allocated a **new ~11 KB cache entry per run**.

**Measured evidence for the trade** (289 prompts on this server):
- Peak prompt ever processed: **50,768 tokens = 56.3% of 90,112**. Zero prompts over 60K.
- Histogram: 267 prompts were 0–10K; only 12 exceeded 30K; none exceeded 51K.
- So 75K keeps **~25K of headroom** above the worst observed case.
- Freed: `90,112 − 73,728 ≈ 16,384` tokens × ~112 KiB/token (q4_0 K+V, derived from the 5,679 MiB
  eviction over 50,705 tokens) ≈ **1.75 GB returned to the cache pool**. Relaunch itself freed
  319 MiB (9,702 → 9,383 MiB VRAM).

**New launch flags (replacing `-c 90112`):**
```
-c 76800 -ctxcp 4 -cms 4096
```
- `-c 76800` — 75K window, still far above the 50,768 observed peak.
- `-ctxcp 4` — keep 4 context checkpoints per slot. When a new brief diverges mid-prompt (every brief
  does), the server restores the **nearest checkpoint** instead of replaying from token 0. This
  targets the 120–190 s prefill outliers directly and costs **no context**.
- `-cms 4096` — checkpoint spacing 4K tokens.

**Verified after relaunch:** `n_ctx: 76,800`, `system_fingerprint b12178-03ec60072`, VRAM 9,383 MiB,
warm decode **123.0 tok/s** on 900 tokens (equal to or better than the 90K build).

**Shared preamble (option A) — implemented in `dispatch_bonsai.py`:**
`agents/bonsai/dispatch_bonsai.py` now prepends the byte-identical file
`TradingTools v2/_plan/briefs/_PREAMBLE.md` to every `--task-file` brief. The preamble carries the
project purpose, the labelling rules, and these server facts, so it is both a cache prefix **and**
the context Bonsai needs. Guarded by `SHARED_PREAMBLE_MARK` so a brief that already contains it is
not double-prepended.

**Rule:** never reorder or reword anything in `_PREAMBLE.md` above `--- END SHARED PREAMBLE ---`.
Changing those bytes invalidates the cache prefix for every future run — which is the exact problem
this fixed.

**Rollback:** `-c 90112` (drop `-ctxcp`/`-cms`) restores the old behaviour. Do that only if a real
prompt needs more than ~75K.

## 2026-12-12 — opencode rail added + benchmark (47 s vs 61 s) + reasoning cost (+24%)

**Config (commit `a6355fd`):** `opencode.json` gained provider `bonsai-local`
(`@ai-sdk/openai-compatible`, `http://127.0.0.1:8080/v1`, model `bonsai-27b` with
`reasoningEffort: xhigh`) and a lean agent `bonsai` (mode all, 20 steps, NO contract.md
preload — by design). Validated: JSON parses, `opencode models` lists
`bonsai-local/bonsai-27b`, run banner shows `bonsai · bonsai-27b`.

**Benchmark** (identical brief both rails: map `TradingTools v2/etl/trades_report/stages/`,
12 files in STAGE_ORDER + one-line purpose each, write one table; server already up):

| rail | wall | exit | quality vs ground truth (STAGE_ORDER) |
|---|---|---|---|
| Hermes dispatch, `--workload plan` (xhigh) | 61 s | 0 | 12/12 order, purposes correct |
| opencode `bonsai`, reasoning xhigh | 47 s | 0 | 12/12; sharper ("verify = 5 hard checks"), self-verified by re-read |
| opencode `bonsai`, reasoning none (option flipped, restored after) | 38 s | 0 | 12/12 order; purposes thinner; copied inconsistent docstring numbers ("Stage 4" ×3, "Stage 5" for #10); `VERIFIED: none` |

**Findings / rules:**
1. **Hermes-dispatch default effort is `medium`** (`analyze` workload). xhigh = `--workload plan`.
   Server thinking profile: allowlist `xhigh,medium,none,low`, fallback medium, budget 2048,
   floor 4000 tokens (the floor is the real generation cap; per-workload max_tokens is advisory
   because `hermes -z` ignores it).
2. **Keep reasoning ON (xhigh) for quality work.** Cost measured: +9 s / +24% on a ~40 s slice.
   At none, Bonsai pattern-copies source labels without reconciling them and skips verification —
   the "not optimised for medium/low" failure, observed. Reasoning-off only for mechanical
   extraction that a script fully re-verifies.
3. **Why the Hermes rail is slower:** dispatch drives Bonsai via `hermes -z` = full Hermes
   system prompt + tool surface loaded per call. The opencode agent loads lean. On multi-step
   slices the gap compounds. 47 s vs 61 s at equal quality (n=1 — directional, not a law).
4. **20 steps + fresh session per slice is enough** for mapping/census work; context stays
   reasonable without `--continue` when each brief names one folder + one output file.
5. Caveat: `bonsai-server.log` showed no `reasoning_effort` lines — opencode transmitting
   `xhigh` is configured but not log-proven (worst case it fell back to medium and still won).

**Routing:** mapping/census slices → opencode `bonsai` agent. Scribe filing/inspected notes →
Hermes dispatch (live-proven same day: probe `fingerprint=b12178-03ec60072`, `--raw` filing with
locked tape read, v2 loader consumed it). Both rails write candidate files only; hub/docs edits
stay coordinator-gated.
