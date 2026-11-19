# opencode free models — CURATED QUALITY NOTES

> **Hand-written judgment. This is the ONE input the roster generator cannot derive.**
> `opencode models` tells us what EXISTS; it cannot tell us what is GOOD.
> `sync_free_agents.py` reads this file and merges each row into the generated
> `.opencode/team/WORKERS.md` (injected into every agent) and into each agent's
> `description` (which the supervisor sees in the task tool catalog).
> **Edit this file, never WORKERS.md** — WORKERS.md is regenerated and your edits there die.
>
> Tiers: **A** = consistently good, dependable, default choice · **TEMP** = usually very
> good but temporary (alpha/stealth — may vanish without notice; never build a dependency)
> · **SIT** = situational, only when the specialty matches · **?** = unrated (the sync will
> warn you; add a row).
>
> Data boundary: every free slug logs/trains upstream. Never real positions, account
> info, or proprietary trading logic.

| model | tier | note |
|---|---|---|
| `opencode/deepseek-v4.1-flash-free` | A | **Default workhorse.** Consistently good at reasoning + drafting, reliable review passes. Use for anything that matters unless a specialist clearly wins. |
| `opencode/glm-5.3-flash-free` | A | Consistently good at **web research and external docs** — citations, API shapes, current facts. Strong default for research subtasks. |
| `opencode/big-pickle` | A | **Reliable long term.** Consistently good *because the model behind it rotates* — it is opencode's blind-test placeholder for an unreleased model, so quality is usually high but **identity changes under you**. Great for trying a hard task with a fresh mind; never demand byte-exact determinism, never cite its self-description ("what model are you"). |
| `opencode/mimo-v2.6-flash-free` | A | **Reliable long term.** Fast, lean, mechanical: single-value outputs, counts, byte-exact copies, small edits. Not for judgment. |
| `opencode/nemotron-3.5-super-vl-free` | A | **Reliable long term.** **Vision-language ONLY** — screenshots, chart images, PDF page renders. Do not use it for text-only work. |
| `opencode/flint-40b-free` | SIT | **For kids / simple tasks.** Same fast/mechanical niche as mimo. Has 503'd in the past — if a spawn fails, fall back to mimo/dex instead of retrying. Good for simple, low-stakes work. |
| `opencode/crouton-alpha-free` | SIT | **DO NOT assign tool-heavy or file-editing work.** The provider rejects forced tool calls — a spawn dies with `only "auto" is supported for tool_choice` (seen 2026-11-05 and again 2026-11-07, killing a build subtask). Use it at most as a long-context READER/drafter that returns text, never for a task that must write files or run commands. |
| `opencode/pulse-alpha-free` | TEMP | **Usually very good** general reasoning/analysis with a different training flavour than deepseek — useful as a second opinion on a hard call. Alpha: temporary. |
| `opencode/nemotron-3.5-lightning-free` | SIT | Very large output budget; mechanical work at volume. Overlaps mimo/flint — pick one, not all three. |
| `opencode/beam-free` | TEMP | **Temporary — will probably be removed in less than one month.** 1M context: whole-repo or whole-document sweeps where the window is the actual constraint. Slower; don't use it for small tasks. |
| `opencode/inkling-2-small-free` | TEMP | **Temporary — will probably be removed in less than one month.** general-purpose worker tasks (unrated). |
| `opencode/iceman-free` | TEMP | **Temporary — will probably be removed in less than one month.** general-purpose worker tasks. No idea what this model is. |
| `opencode/longcat-2.5-free` | TEMP | **Temporary — will probably be removed in less than one month.** general-purpose worker tasks (unrated). |
| `opencode/minimax-m3.1-flash-free` | TEMP | **Temporary — will probably be removed in less than one month.** general-purpose worker tasks (unrated). |

## Picking rules (the supervisor should apply these, not vibes)

1. **Default to tier A** (`deepseek` for reasoning/edits, `glm` for research).
2. Use **TEMP hard** (`crouton` for large refactors, `pulse` for a second opinion) when the
   task is genuinely hard — then accept that the model may not exist tomorrow.
3. Use **SIT** only when the specialty name matches the subtask ("vision", "1M context",
   "single value"). A situational model on the wrong task is worse than an A model.
4. Mechanical/verbatim work → `dex` (unpinned, inherits the dispatch model) or `mimo`.
5. One worker per subtask. Never spawn three overlapping models "to compare" — that burns
   steps and produces three REVIEWs nobody reads.

## Lifecycle tiers at a glance

| Tier | Models | Expected shelf life |
|---|---|---|
| **A** (reliable long term) | deepseek-v4.1-flash-free, glm-5.3-flash-free, big-pickle, mimo-v2.6-flash-free, nemotron-3.5-super-vl-free | Indefinite |
| **SIT** (situational) | flint-40b-free, crouton-alpha-free, nemotron-3.5-lightning-free | Indefinite, but use only when specialty matches |
| **TEMP** (will likely be removed < 1 month) | beam-free, inkling-2-small-free, iceman-free, longcat-2.5-free, minimax-m3.1-flash-free, pulse-alpha-free | Short — do not build dependencies |

## "Token limit reached" — ROOT CAUSE FOUND (measured 2026-11-12)

Symptom: free workers die mid-task with "Free usage limit reached".
It is NOT the context window and NOT a per-model cap.

Measured from the opencode store (C:/Users/cosmin/.local/share/opencode/opencode.db,
table session_message, JSON column data):
  error.type = provider.quota | error.status = 429
  body.type = FreeUsageLimitError
  message = "Free usage limit reached. Free models work in OpenCode (https://opencode.ai);
             subscribe to OpenCode Go to keep going"

Accounts for 7 of 800 most recent assistant messages (793 fine). It is ACCOUNT-WIDE, not
per-model: deepseek-v4.1-flash-free, longcat-2.5-free and big-pickle all 429ed inside the
same few minutes. It rolls off by itself: newest 429 was 19:35 UTC, a probe at 02:50 UTC
next day returned PROBE_OK, exit 0.

Operational consequences:
- Fanning out N workers in parallel burns one shared bucket -> stagger dispatches.
- A 429 is transient: re-dispatch the SAME task later, do not change model or brief.
- Diagnose with: select json_extract(data,'$.error.type') ... ; json_extract(data,'$.model.id')
  proves which model actually ran.

## SECOND, BIGGER CAUSE: the step cap kills workers silently (measured 2026-11-12)

opencode.json sets `steps: 12` on every worker agent and `steps: 45` on `supervisor`.
A worker that spends its 12 steps EXPLORING still exits 0, and the store records
`idle / outcome=succeeded` -- but its last assistant message is a single newline
(finish=stop, output=2 tokens) and NO deliverable file exists. Exit code and the
"succeeded" outcome prove nothing; only the artifact does.

Symptom this produces, seen from the coordinator side: "the free model hit a token
limit / free models are unreliable". It is neither. It is a step budget.

Rules that follow:
- Never brief a worker as "read the repo, then write". Require: WRITE the file within
  the first 3 tool calls (skeleton), then enrich. A death at any step still leaves value.
- For a multi-part deliverable, dispatch `supervisor` (45 steps) and let it fan out
  small per-section subtasks to workers, then assemble with `cat`.
- Give workers the facts a previous run already measured, verbatim, so they do not
  burn their step budget rediscovering them.
- `compaction: {auto:true, keep:{tokens:40000}}`: anything pushing a worker past ~40K
  gets compacted, so one 34K-token tool result is both wasteful and truncation-prone.

Diagnose a worker run from the store, not the exit code:
  session_message -> last assistant message tokens/`finish`/`error`,
  idle event `outcome`, and whether the promised FILE actually exists.
