---
name: hermes-session-continuity
description: Ports Hermes' memory and continuity policy to DSH-native form. The goal/reminder system and session persistence replace Hermes' PLAN.md/STATUS.md discipline.
whenToUse: Load at the start of any long-running, multi-round task that must survive interruptions and be resumed by a fresh context.
---

# Hermes Session Continuity

Hermes keeps long work alive with on-disk `PLAN.md` / `STATUS.md` files that let a
new session resume in a few tool calls instead of re-discovering everything.
In DSH the equivalent machinery already exists — the goal system, scheduled
reminders, and session persistence — so this skill maps Hermes' policy onto
DSH-native tools rather than maintaining markdown files.

## The DSH replacement for PLAN / STATUS

| Hermes file | DSH equivalent | Purpose |
|---|---|---|
| `PLAN.md` (write once, before work) | `create_goal` (durable) | The objective, success criteria |
| `STATUS.md` (update per phase) | a short, top-of-message STATUS note | Current step, next steps |
| `session_search` / re-discovery | session persistence + compaction | Previous context survives resets |
| reminders / crons | `schedule_create` / `schedule_update` | Recurring check-ins and due prompts |

## What to do

### 1. Create a durable goal before starting

For any long-running objective, call `create_goal` with a concrete completion
objective. The goal keeps the session working across automatic continuation
rounds even if you are not actively steering each round. Record the exact goal id
and revision (`get_goal`) — `update_goal` needs both.

### 2. Keep a short STATUS note, not a big file

Do not recreate a full PLAN.md. Keep a compact STATUS line at the top of your
coordinator message — what is done, what is next, what you decided. That note is
the resumable state a fresh context reads first. Reserve the goal for the durable
objective; keep ephemeral bookkeeping in the STATUS note.

### 3. Use reminders for what must not be forgotten

`scheduled_create` delivers a prompt when it becomes due. Use it for a recurring
check-in or a "come back to this" hook instead of trusting context to remember.
Keep the reminder title to the core action and subject; put the execution details
in the prompt. Update or delete reminders (`schedule_update`, `schedule_delete`)
as they stop mattering.

### 4. Resume after an interruption

When you are resumed after a reset or fork:

1. Re-arm the goal with `update_goal(action: "resume")` — a goal is disarmed after
   a resume/fork until you do this.
2. Read `get_goal` for the objective, then run the STATUS note to rehydrate the
   current step.
3. Do NOT explore the filesystem to re-discover state — the goal plus your STATUS
   note is the orientation. Only go exploring when the note genuinely lacks a path.

## When NOT to use this

Skip it for single-turn work: a one-call task, read-only query, or single-file
edit. Continuity overhead pays off only across rounds or resets.

## Common pitfalls

1. **Creating the goal only after starting** — create it first, at the same moment
   you decide the work is long-running.
2. **Re-inventing PLAN.md as a big markdown file** — DSH already has the goal
   system; a one-line STATUS note plus a durable goal is the DSH-native form.
3. **Forgetting to resume a disarmed goal** — after a fork/resume, call
   `update_goal(resume)` before relying on automatic continuation.
4. **Stale STATUS** — update the note whenever the step, decision, or next action
   changes; a stale note is worse than none.

## Checklist

- [ ] `create_goal` called before starting long multi-round work
- [ ] Goal id + revision recorded via `get_goal`
- [ ] Compact STATUS note kept current at the top of the coordinator message
- [ ] Recurring hooks registered with `schedule_create`, then cleaned up when done
- [ ] After resume/fork: `update_goal(resume)` re-arms the goal
- [ ] No filesystem re-discovery when goal + STATUS already orient
