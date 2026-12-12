# Bonsai — the local 27B worker

**Free, local, 13 tool calls per task.** Nothing leaves the machine, so this is the only
worker allowed to see real positions or proprietary logic. Read `CHEATSHEET.md` before
dispatching; open `BONSAI_OPERATIONS.md` when something goes wrong.

## Where to go

| you are about to... | read |
|---|---|
| dispatch anything | **`CHEATSHEET.md`** (1 page — limits, brief skeleton, gates, failure decode) |
| write a brief for a new task shape | `BONSAI_OPERATIONS.md` **§6 brief format** + **§14 iteration budget** |
| debug a bad result | `BONSAI_OPERATIONS.md` **§8 failure modes** + **§15 environment traps** |
| do a risky refactor | **§7.4 mutation gate** + **§7.5 review cadence** + **§17 not for** |
| start the server / check VRAM | `reference/BONSAI_RUNBOOK.md` |
| know what it CAN'T do / measured limits | `reference/BONSAI_LIMITS-2026-12-04.md` |
| see what it actually did last time | `evidence/` |

## Two modes

| mode | launch | use when |
|---|---|---|
| **A. child** | `delegate_task(tasks=[{goal, context}])` | a coordinator is in the loop and will review the gate |
| **B. full agent** | `python agents/bonsai/dispatch_bonsai.py "<task>"` (starts llama-server if down) | unattended; a free-tier worker got cut and needs a local fallback |

Mode B gives it every Hermes tool and `--skills`. That is capability, not trustworthiness —
see `BONSAI_OPERATIONS.md` §18 before using it.

## How to build the instruction, by task type

| task type | shape | the gate | ceiling |
|---|---|---|---|
| **read-only measurement** | "read X, report counts/values, change nothing" | the numbers themselves | reliable — this is its best mode |
| **new file, additive** | "create ONLY `path`; here is the exact contract" | `node --check` / `py_compile` + a spec test | good; 1 file per dispatch |
| **extract/refactor with an invariant** | "generalise X into Y + a shim; output must stay identical" | **byte hash** of the output | **proven** — a 363-line emitter was done this way |
| **behavioural test suite** | "import these 2 modules, assert real values, prove it can fail" | the suite's own `exit 0` + mutation run | **2 modules max**; 3 always truncated |
| **deletion / live-code edit** | don't dispatch — do it yourself | — | ✗ not trusted (§17) |

### The 4-part skeleton every brief needs
1. **CONTEXT** — absolute paths, the export signature, CTX keys, return shape, and *which
   lines must survive*. Quote real code, never paraphrase it.
2. **GOAL** — numbered steps; every edit written `old → new` verbatim.
3. **GATE** — one exact command, `exit 0` criterion, plus a mutation step that must go red.
4. **CONTRACT** — modify ONLY `<paths>`; never `rm`; report ACTUAL numbers; never return
   empty; *"if the source contradicts this brief, assert the real behaviour and say so."*

## Files

```
CHEATSHEET.md                 one page, at the keyboard
BONSAI_OPERATIONS.md          the manual (§1-§17)
reference/BONSAI_RUNBOOK.md   hardware, launch command, VRAM formula
reference/BONSAI_NOTES-*.md   raw measurement notes
evidence/                     one file per session: what was dispatched, what came back
```

## The one-line summary
> Bonsai is a **fast, obedient, uncreative** worker. It executes precise briefs well, argues
> correctly when the brief is wrong, and cannot verify itself. Give it big mechanical scope
> behind a cheap external gate; never give it judgement, deletion, or its own verification.
