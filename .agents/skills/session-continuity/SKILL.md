---
name: session-continuity
description: Use when starting a coding or complex multi-step task that may span session resets. Maintains a three-file system (PLAN.md, STATUS.md) so work survives context loss without re-discovery.
whenToUse: Load at the start of any multi-step task that may span a session reset or context overflow.
version: 1.0.0
author: cosmin
license: MIT
metadata:
  hermes:
    tags: [session, continuity, plan, reset, coding, workflow]
    related_skills: [plan, hermes-agent-skill-authoring]
---

# Session Continuity — Plan-Before-Reset Workflow

## Overview

When a coding session resets (app close, timeout, context overflow), the working context is lost. This skill preserves it in two on-disk files so a new session can resume in 3-5 tool calls instead of re-discovering everything from scratch.

## When to Use

- Starting any coding task that will take >10 tool calls
- Any task where you've hit context bloat (session >50 tool calls, >5M tokens)
- Any task where a previous session ended mid-work
- DON'T use for: trivial one-call tasks, read-only queries, single-file edits

## The Two-File System

Each coding task lives in a directory with:

| File | Purpose | Update cadence |
|---|---|---|
| `PLAN.md` | What you're doing, why, what's decided | Write once, before first tool call |
| `STATUS.md` | Current step, known issues, next steps | Update after each major phase |

## Step 1: Write PLAN.md Before Any Tool Call

PLAN.md must contain:

```markdown
# PLAN — <task name>
Date: <UTC date>
Script: <path to main script>

## Goal
<one sentence — what success looks like>

## State
- Files modified: <list>
- Data changed: <list>
- Nothing else was touched

## Decisions
1. <decision> — because <reason>
2. <decision> — because <reason>

## Connections
- <bug/feature X> interacts with <module Y> because <reason>
- <known quirk> affects <behavior> because <reason>

## Pending
1. <exact next step — not "finish the script", but "fix line 87 in _raccoon_query.py">
2. <next step after that>

## Bugs
- <symptom> → <root cause> → <fix attempted> → <result>
```

**Completion criterion:** PLAN.md exists on disk before the first tool call of the session.

## Step 2: Update STATUS.md After Each Phase

STATUS.md tracks the moving target:

```markdown
# STATUS — <task name>
Last updated: <UTC timestamp>

## Current Step
<where you are right now — exact file, line, what you're doing>

## Known Issues
| Issue | Status | Next action |
|---|---|---|
| <bug> | <open/resolved/working around> | <what to try next> |

## Where Information Lives
| What | Where |
|---|---|
| <data source> | <path> |
| <config> | <path> |
| <related script> | <path> |

## Next Steps (in order)
1. <step>
2. <step>
```

**Completion criterion:** STATUS.md is updated before the session ends, with the current step accurate enough that a stranger could resume.

## Step 3: Resume After Reset

When starting a new session to continue:

1. Read `PLAN.md` — get the goal, decisions, connections, pending
2. Read `STATUS.md` — get current step, known issues, next steps
3. Use `session_search` to find the previous session's tool output for any details not in the files
4. Do NOT explore the filesystem — everything you need is in these two files

**Completion criterion:** You have not called `ls`, `find`, `grep`, or any exploration tool. All orientation comes from PLAN.md + STATUS.md + session_search.

## Tool Integration

### chunk_writer.py
For writes >6KB, use `chunk_writer.py` instead of `write_file`. It splits at safe boundaries, verifies each chunk, and reassembles byte-perfect.

```bash
python chunk_writer.py --target file.md --from-file source.md
```

See `TOOL-ISSUES.md` for the full decision table.

### TOOL-ISSUES.md
Before fighting a tool for more than 2 attempts, check `TOOL-ISSUES.md` at `query-ai-scripts/TOOL-ISSUES.md`. The golden rule: never re-send the same broken call a third time.


## Step 2.5: Delegate Orientation to Subagent (Recommended)

Instead of reading PLAN.md + STATUS.md + TOOL-ISSUES.md + querying the DB yourself (10-20 tool calls), delegate to a subagent:

```
delegate_task(
  goal: "Assemble session orientation from previous session artifacts",
  context: |
    PLAN.md: E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/PLAN.md
    STATUS.md: E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/STATUS.md
    TOOL-ISSUES.md: E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md
    Scripts: E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/
    DB: E:/1TradingApp/TradingTools/data/replaydata.duckdb
  tasks: [
    {goal: "Read PLAN.md and STATUS.md. Extract current step, known issues, next steps, where information lives."},
    {goal: "Read TOOL-ISSUES.md. Extract the decision table for tools the parent will use."},
    {goal: "Query replaydata.duckdb for last 3 NQ sessions: bar count, date range, anomalies."},
    {goal: "Validate _raccoon_query.py and session_startup.py are syntactically valid via terminal: E:/1TradingApp/.venv/Scripts/python.exe -c 'import py_compile; py_compile.compile("path")'"},
    {goal: "Return compact markdown under 4000 tokens: current state, known issues, next steps, tool cheat sheet, data summary"}
  ]
)
```

**The parent receives only the summary** — the subagent's intermediate tool calls, reasoning, and exploration never enter the parent's context. This is built into the framework: "The parent's context only sees the delegation call and the summary result, never the child's intermediate tool calls or reasoning."

**Subagent tool access** (via `inherit_mcp_toolsets: true`):
- Available: read_file, write_file, patch, terminal, skill_view, search_files, web_search, web_extract
- Blocked: delegate_task, clarify, memory, send_message, execute_code, cronjob
- `execute_code` is blocked but `terminal` works — subagent runs `E:/1TradingApp/.venv/Scripts/python.exe` for DB queries

**Configuration** (in config.yaml):
```yaml
delegation:
  model: <model-name>
  provider: <openai|openrouter>
  base_url: <endpoint>
  inherit_mcp_toolsets: true
  max_iterations: 50
  max_concurrent_children: 3
  max_spawn_depth: 1
  subagent_auto_approve: true
```

**Local model recommendation:** Qwen3 8B Q4_K via llama-server on port 8081. RTX 3080 can handle it. If too slow (>60s per task), fall back to OpenRouter free models (ministral-3b-2512, ling-3.0-flash-fin:free).

**Completion criterion:** Parent has received a subagent summary under 4000 tokens and has not called any exploration tools (ls, find, grep, read_file on PLAN/STATUS/TOOL-ISSUES).

## Common Pitfalls

1. **Writing PLAN.md after starting work** — defeats the purpose. Write it first.
2. **Vague next steps** — "fix the bug" is useless. "Fix line 87 in _raccoon_query.py: args.lock read before argparse validation" is resumable.
3. **Exploring after reset** — the whole point is zero exploration. If you need to find something, it should be in STATUS.md.
4. **Forgetting to update STATUS.md** — a stale STATUS.md is worse than none. Update it after every phase.

## Verification Checklist

- [ ] PLAN.md exists before first tool call
- [ ] PLAN.md has specific next steps (not "finish the script")
- [ ] STATUS.md updated after last phase
- [ ] No exploration tools used during resume
- [ ] chunk_writer.py used for writes >6KB
