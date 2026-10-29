---
name: hermes-coordinator-dispatch
description: Ports Hermes' coordinator->worker operating loop into DSH-native form. Covers dispatching a subagent, the verification ladder, not polling, and cost discipline.
whenToUse: Load when orchestrating a multi-step task by delegating work to subagent(s) and coordinating their results in DSH.
---

# Hermes Coordinator Dispatch

Hermes orchestrates a task the way a project lead runs a team: the coordinator
holds the goal and context, workers execute narrowly-scoped pieces, and only the
coordinator's summary ever returns to the main thread. This skill ports that loop
to DSH's subagent / goal / notification toolbox. It keeps recurring long-running
work inside ONE session and defers cleanup to compaction.

## The Coordinator->Worker Loop

### 1. Dispatch a subagent with an explicit prompt

Use `subagent` (or `subagent_fork` when the subtask builds on this conversation's
context) for each piece of independent, self-contained work. The prompt must be
**self-contained**: the subagent does not share this conversation, so state the
goal, exact output you expect, relevant paths, and any constraints up front.

```text
subagent(
  description: "short 3-5 word summary",
  prompt: "The complete, self-contained task. Include goal, inputs, expected output."
)
```

Which tool to pick:

- `subagent` — fresh context for an independent task (research, a scoped
  implementation, an analysis).
- `subagent_fork` — a subtask that builds on THIS conversation's completed turns.
- `spawn_teammate` (Team Lead only) — a durable peer for work that must persist
  across many turns, e.g. a long audit that fans out across many files.

Start independent delegations together in one message so they run concurrently,
and keep working on independent steps while they run.

### 2. Use notify / wait on completion — do NOT poll

After dispatching a subagent, do not sit and poll for its result. Continue useful
work elsewhere. The runtime notifies you when the subagent finishes and reports
its result via `send_message`. When you genuinely need the outcome before
proceeding, block with `wait_agent` (or collect with `job_output` for background
jobs) rather than busy-polling. Track every background job id you start and reuse
its result with `job_output` when it matters.

### 3. The verification ladder

Verify each worker's output according to how much trust the operation demands:

- **L0 — read-only / trusted printed output.** If the worker only printed or
  returned data and the output's provenance is trusted, you may accept it as
  printed. No extra checks needed.
- **L1–L2 — structured results from tools.** Sanity-check the returned shape and
  a couple of values against expectations before relying on them.
- **L3 — anything that writes to the filesystem from here.** Before treating a
  worker's write as done, read it back: `git diff`, or read the written file and
  confirm its contents match what was intended. A write is not done until it is
  verified on disk.

### 4. Keep long work in ONE session

Do not restart a big task in a fresh session. Keep the coordinator's long-running
work in one ongoing session and let DSH's compaction / continuation preserve the
context across automatic rounds. Document the durable state in a goal
(`create_goal` / `update_goal`) so a resume can re-arm the objective without
re-discovering it.

### 5. Cost discipline

In DSH's model, the coordinator is the one that keeps the full context — the one
that bills. Each `subagent` runs in its own context and returns only its result,
so delegating keeps the coordinator's context lean and the spend on the main
thread small. Prefer delegating bulk or meandering exploration to subagents rather
than doing it inline. Do not widen with `subagent_fork` in a loop; fork inherits
this conversation and compounds cost — use `subagent` for fan-out.

## When NOT to coordinate

Single-turn work does not need a coordinator. Skip the loop for a one-call task,
a read-only query, or a single-file edit — just do it inline. Coordination costs
context and latency; spend it only when splitting the work actually pays back.

## Checklist

- [ ] Subagent prompt is self-contained (goal + inputs + expected output)
- [ ] Start independent delegations in one message; don't serialize what can run in parallel
- [ ] No busy-polling — rely on completion notifications, `wait_agent`, `job_output`
- [ ] L3 (any write) followed by `git diff` or a file read-back
- [ ] Long task kept in one session with a durable goal
- [ ] Bulk exploration delegated so the coordinator context stays lean
