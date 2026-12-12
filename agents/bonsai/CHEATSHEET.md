# BONSAI CHEAT SHEET

One page. `BONSAI_OPERATIONS.md` is the manual; this is what you need at the keyboard.

## Start / stop
```bash
cd /e/models/Bonsai-demo && ./bin/cuda/llama-server.exe \
  -m models/bonsai25-gguf/27B/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf \
  -ngl 99 -c 90112 -fa on --jinja -np 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
  --reasoning off --no-reasoning-preserve --reasoning-budget 0 --reasoning-format none \
  --cache-type-k q4_0 --cache-type-v q4_0 --host 127.0.0.1 --port 8080
```
Verify: `/slots` → 200 **and** one real completion. Kill the process to stop; no state.

## Or dispatch with the wrapper (Mode B — starts the server for you)
```bash
E:/1TradingApp/.venv/Scripts/python.exe agents/bonsai/dispatch_bonsai.py \
  "<task + acceptance command>"

#   --skills project-structure   inject a skill
#   --tools file,terminal        pin the toolset (DEFAULT; note: 'shell' is NOT a toolset name)
#   --check                      is the server up?  (exit 0 up / 2 down)
#   --start-only                 ensure the server, run no task
#   --no-start                   fail fast instead of launching llama-server
#   --dry-run                    print the commands, touch nothing
```
It probes `:8080`, **starts llama-server if it is down** and waits for readiness, then runs a
full Hermes agent on the local 27B (all tools, `--skills`, no daily quota).
Verified 2026-11-28: `WRAPPER_OK`, exit 0 — **17 s pinned**, 68 s unpinned.

**Why a wrapper and not the raw command:** `hermes -z --provider bonsai` against a stopped
server only returns a connection error, and the server is a 12-flag command (`reference/BONSAI_RUNBOOK.md` §1).
Never retype it from memory. If you must call `hermes -z` directly, use
`-t file,terminal`, never `-t file,shell` (`invalid_params`).

**The trust trap:** Mode B has `rm`, `patch`, `git`. That does NOT make it more trustworthy
than a raw child — it makes it more capable. Keep the pinned toolset, keep "never `rm`" in the
task, and expect 10–15 min for real work (`-np 1`, one slot).

## Limits (these are the constraint, not context)
`13` tool calls · `300 s` · `1` concurrent · 90,112 ctx (avg use ~15 K)
GPU budget: stay under **9,800 / 10,240 MiB**.
Speed is context-dependent: **150 tok/s** short → **105** @40 K → **67** @77 K. A `~30 tok/s`
reading means you benchmarked with `max_tokens < 200` — that is an artifact, not a fault.
Never let it count rows (252-row CSV → "180"). Never use `response_format: json_object` (HTTP 400).
Full evidence: `reference/BONSAI_LIMITS-2026-12-04.md`.

## Dispatch in one line
```
delegate_task(tasks=[{goal, context}])   # omit output_schema
```

## The brief — six things, always
1. **CONTEXT**: paths, export signature, CTX keys, return shape, which lines must survive
2. **GOAL**: numbered steps, each quoting old → new verbatim
3. **GATE**: an exact command with an `exit 0` criterion
4. **MUTATION**: break it, see red, restore, md5 must match
5. **CONTRACT**: create/modify ONLY these paths; never `rm`; never return empty
6. **FLOOR**: "if low on iterations, stop adding checks and make it run clean"

## Trust
✅ read-only measurement · additive single-file writes · running a gate and pasting output
⛔ deletion · in-place edits of live code · self-verification · silent-failure refactors

## The three gates
| gate | command |
|---|---|
| syntax | extract `<script type=module>` → `node --check` |
| behaviour | `node dev/check_*.mjs` — every check must assert a real value |
| can it fail | mutate the source, expect exit 1, restore, expect exit 0 |

## Failure decode
| output | means |
|---|---|
| `PASS` | a claim — verify from disk |
| `PASS_WITH_DISCREPANCY` | your numbers were wrong; the work is usually fine |
| `BLOCKED` + counts | your expectation was wrong |
| `{}` | you passed `output_schema={}` |
| `TRUNCATED` | brief too big — narrow to 2 modules, or do the gate yourself |

## Two rules that save the most time
- **Batch, don't babysit**: one dispatch = 4–6 steps, review ONCE at the gate.
- **Truncated ≠ failed**: check disk (`git status`, run the artifact) before re-dispatching.
