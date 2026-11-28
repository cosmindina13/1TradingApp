# BONSAI CHEAT SHEET

One page. `BONSAI_OPERATIONS.md` is the manual; this is what you need at the keyboard.

## Start / stop
```bash
cd /e/models/Bonsai-demo && ./bin/cuda/llama-server.exe \
  -m models/bonsai25-gguf/27B/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf \
  -ngl 99 -c 90112 -fa on --jinja -np 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 \
  --cache-type-k q4_0 --cache-type-v q4_0 --host 127.0.0.1 --port 8080
```
Verify: `/slots` → 200 **and** one real completion. Kill the process to stop; no state.

## Or run it as a FULL agent (Mode B)
Same model, but wrapped in Hermes so it gets every tool and can load skills:
```bash
hermes -z "<task + acceptance command>" \
  --provider bonsai -m bonsai-2.5-27b -t file,shell --yolo
# + --skills project-structure     to inject a skill
# + --in E:/1TradingApp            to set the working dir
```
Verified 2026-11-28: shell tool worked, `BONSAI_HERMES_OK`, 68 s, exit 0.

**Use it when** nobody is watching — e.g. an opencode worker whose free-tier steps got cut can
shell out to this. **Do not use it** when you (a Hermes coordinator) are in the loop: a
`delegate_task` child is cheaper to supervise and has no nested agent loop.

**The trust trap:** Mode B has `rm`, `patch`, `git`. That does NOT make it more trustworthy
than a raw child — it makes it more capable. Always pin `-t`, keep "never `rm`" in the task,
and expect 10–15 min for real work (`-np 1`, one slot).

## Limits (these are the constraint, not context)
`13` tool calls · `300 s` · `1` concurrent · 90,112 ctx (avg use ~15 K)
GPU budget: stay under **9,800 / 10,240 MiB**.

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
