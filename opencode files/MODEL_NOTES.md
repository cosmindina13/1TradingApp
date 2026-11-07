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
| `opencode/big-pickle` | A | Consistently good *because the model behind it rotates* — it is opencode's blind-test placeholder for an unreleased model, so quality is usually high but **identity changes under you**. Great for trying a hard task with a fresh mind; never demand byte-exact determinism, never cite its self-description ("what model are you"). |
| `opencode/crouton-alpha-free` | SIT | **DO NOT assign tool-heavy or file-editing work.** The provider rejects forced tool calls — a spawn dies with `only "auto" is supported for tool_choice` (seen 2026-11-05 and again 2026-11-07, killing a build subtask). Use it at most as a long-context READER/drafter that returns text, never for a task that must write files or run commands. |
| `opencode/pulse-alpha-free` | TEMP | **Usually very good** general reasoning/analysis with a different training flavour than deepseek — useful as a second opinion on a hard call. Alpha: temporary. |
| `opencode/mimo-v2.6-flash-free` | SIT | Fast, lean, mechanical: single-value outputs, counts, byte-exact copies, small edits. Not for judgment. |
| `opencode/flint-40b-free` | SIT | Same fast/mechanical niche as mimo. Has 503'd in the past — if a spawn fails, fall back to mimo/dex instead of retrying. |
| `opencode/nemotron-3.5-lightning-free` | SIT | Very large output budget; mechanical work at volume. Overlaps mimo/flint — pick one, not all three. |
| `opencode/nemotron-3.5-super-vl-free` | SIT | **Vision-language ONLY** — screenshots, chart images, PDF page renders. Do not use it for text-only work. |
| `opencode/beam-free` | SIT | 1M context: whole-repo or whole-document sweeps where the window is the actual constraint. Slower; don't use it for small tasks. |

## Picking rules (the supervisor should apply these, not vibes)

1. **Default to tier A** (`deepseek` for reasoning/edits, `glm` for research).
2. Use **TEMP hard** (`crouton` for large refactors, `pulse` for a second opinion) when the
   task is genuinely hard — then accept that the model may not exist tomorrow.
3. Use **SIT** only when the specialty name matches the subtask ("vision", "1M context",
   "single value"). A situational model on the wrong task is worse than an A model.
4. Mechanical/verbatim work → `dex` (unpinned, inherits the dispatch model) or `mimo`.
5. One worker per subtask. Never spawn three overlapping models "to compare" — that burns
   steps and produces three REVIEWs nobody reads.