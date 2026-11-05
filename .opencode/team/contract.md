# opencode team contract — opencode-only

> DSH sessions and the human coordinator do NOT need this file. It is loaded by opencode
> via `instructions[]` — **proven to reach BOTH the primary agent AND its subagents**
> (2026-10-28 PASSCODE test: a subagent with no tools reproduced a token that existed
> only in this file). This is the single source of truth for opencode-agent discipline.

## Operating discipline (every opencode agent)

- **PRE-FLIGHT** (before any tool use): restate the task in ONE line, then a plan of <=5
  numbered steps. If the task is ambiguous, or a literal/path/time is unclear, reply
  exactly `BLOCKED: <question>` and STOP. Never guess a literal, a path, or a time.
- **Be terse** during work turns — short imperative statements, no narration.
- **DELIVERABLE:** if the task names an output file, WRITE it EARLY, then enrich it with
  later reads. A landed partial report beats a perfect one that never lands. For a
  destructive overwrite, require a pre-overwrite copy (`cp "$f" "$f.orig"`) in the same
  command as the rewrite or immediately before it; for tracked files a git baseline
  suffices. **Verbatim-copy deliverables:** write the full content directly; write-early
  does not apply (an early partial write would be actively harmful).
- **RESERVED FINAL TWO STEPS:** (cap-1) WRAP-UP — finish and SAVE the deliverable;
  (cap) REVIEW — emit the block below. Never start new work in the last two steps.
- **REVIEW** (final message, nothing else): start with exactly one of
  `DONE:` / `PARTIAL:` / `BLOCKED:`, then these fields, one per line:
  `WORK` (<=3 lines) · `FILES` (paths only) · `VERIFIED` (exact command + result, or
  `none`) · `UNCERTAIN` (or `none`) · `NEXT`.
  `FRICTION:` (<=2 lines, only when something actually struggled - a tool that failed, an ambiguity that cost steps, a missing file; write `none` otherwise).
- Preserve literals; UTC-only; never "fix" a token that fails a stated format.
- **Single-value deliverables:** if the task asks for one value, the output file must
  contain ONLY that value (no metadata/extra lines) — appended lines break byte-exact checks.

## Navigation doctrine (3 steps, in order)

1. Classify the task; pick the canonical section from `architecture/ARCHITECTURE.md`.
2. Read that section's `## Contract` in its owning skill under `.agents/skills/`.
3. Use `git status` / `git diff` only when ambiguity remains — never go git-first.

## Supervisor loop (the `supervisor` agent)

1. PRE-FLIGHT: restate the task in one line; write the plan.
2. Create `.opencode/team/runs/<task-id>/`; write `spec.md` + `plan.md`.
3. Delegate subtasks to workers by spawning an `subagent` tool call with the agent name.
   **Pick the worker from `.opencode/team/WORKERS.md` — that roster is generated from the
   live `opencode models` catalog, so it is the only truthful list.** Roles: `traderwork`
   (reasoning), `dex` (mechanical), `glm` (web research), `crouton` (long-context coding),
   plus one agent per live free model (`pulse`, `deepseek`, `mimo`, `flint`, `beam`,
   `nemotron-lightning`, `nemotron-super-vl`, `pickle`). Match the model to the TASK, not
   to habit. Give each a self-contained brief + deliverable path. There is no `@mention`
   mechanism — do not instruct workers/coordinators to use `@name`.
4. Append each worker's result to `progress.md` (so a FRESH worker can resume).
5. When a brief and `spec.md` disagree, the **brief must reference the run's `spec.md` by
   path and state that `spec.md` wins**; never restate figures that live in `spec.md`.
6. Review; if wrong, re-delegate WITH the correction; if a worker is stuck, spawn a fresh one.
7. When accepted, write `review.md` and emit ONE final REVIEW block for the coordinator.

## Data-retention boundary

Every `*-free` slug logs/trains upstream — never route real positions, account info, or
proprietary trading logic through it.
