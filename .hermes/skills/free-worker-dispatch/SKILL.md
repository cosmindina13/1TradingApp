---
name: free-worker-dispatch
description: "Playbook for dispatching free-tier opencode workers."
whenToUse: Load when the human coordinator is about to dispatch an opencode free worker (opencode run --agent) or needs to brief one.
provenance_source: "agents/bonsai/~/.hermes/skills"
provenance_version: "2.0"
provenance_verified_utc: "2026-12-09"
---

# Free Worker Dispatch — Coordinator Playbook

**Scope:** this skill owns the *brief and run loop* for rail B only. Rail selection (opencode vs
local Bonsai vs cloud) is owned by skill `worker-route` — load it first if the rail is in doubt.

Operational playbook for dispatching the **opencode free worker team** (`traderwork` / `dex` / `glm`) via the opencode CLI.

## The Dispatch Path

```bash
unset PWD; cd "E:/1TradingApp"; ~/.opencode/bin/opencode.exe run \
  --auto --agent <name> --model opencode/<slug> [--continue] "<task>"
```

- `--agent` only valid with `run`, never bare TUI.
- `--model` is mandatory for CONTROL — `run --agent` does NOT apply the agent's pinned model (v2.0.31 bug), it falls back to the top-level default. `supervisor`/`traderwork`/`dex` now carry NO pin on purpose, so `--model` sets the model for the primary and every unpinned subagent.
- **Preferred entrypoint: `bash "opencode files/oc-team.sh" "<brief>"`** — it runs `sync_free_agents.py` first (so the roster matches the live catalog), then dispatches `supervisor`. Override per dispatch with `OC_MODEL=opencode/<slug>` / `OC_AGENT=<name>`; omit `OC_MODEL` to inherit the top-level model.
- The worker roster is GENERATED in `.opencode/team/WORKERS.md` (injected via `instructions[]`). Never hardcode a worker name from memory — read that table or re-run the sync.
- Use `--continue` for continuity across dispatches; do NOT fragment a task across fresh sessions.
- Launch via Hermes `terminal(background=true, notify=true, ...)` — never poll; `notify` may be omitted by the model, so the `auto-notify` Hermes plugin arms it anyway.

## Worker Roles

| Agent | Role | Use for |
|---|---|---|
| `traderwork` | reasoning / analysis / drafting | narrative, structure, opinion, self-contained edits |
| `dex` | mechanical / precise / single-value | byte-exact copies, counts, small edits, verification |
| `glm` | web research / external docs | citations, APIs, up-to-date facts |

## Self-Contained Brief Requirements (critical)

The worker does NOT share your conversation. The brief must include:

1. **Goal** in one line.
2. **Exact deliverables** (absolute paths; one may be `runs/<task-id>/`).
3. **Exact literals / paths / times / numbers** — never guess; if ambiguous → `BLOCKED: <question>`.
4. **Exact keep/drop list** for destructive edits.
5. **For destructive overwrites:** require a pre-overwrite copy (`cp "$f" "$f.orig"`) for untracked targets.

## Verification Ladder (worker → coordinator)

- **Worker VERIFIED:** run the check and report exact command + result in its `REVIEW:` block.
- **Coordinator L3:** for any write, read back / `git diff` / byte-diff before accepting.

## Destructive Edit Protocol

1. Require pre-overwrite copy (`cp "$f" "$f.orig"`) for untracked targets.
2. For verbatim-copy deliverables: write full content directly (write-early does NOT apply).
3. For bulk line-range surgery: use `shell` + `sed`; not `edit` with huge oldString.

## Worker Guardrails (for the briefing)

- File work goes through `read` / `write` / `edit` / `shell`. Do NOT use `execute` for file ops (it has no fs tool).
- During work turns: terse. Only the final `REVIEW:` block is precise.
- Final message format: `DONE:` / `PARTIAL:` / `BLOCKED:` + `WORK` / `FILES` / `VERIFIED` / `UNCERTAIN` / `NEXT`.

## When NOT to dispatch

- Single-turn work / one or two tool calls → do inline (no theatre).
- Reasoning-heavy + context needed → consider native subagent.
- Real positions / proprietary logic → do NOT use `*-free`; use paid model.

## When the free tier cuts you off — the local fallback

`*-free` slugs have a daily step budget and a run can die mid-task with no REVIEW at all.
Two moves, in this order:

1. **Check the work before re-dispatching.** `git status` + run the acceptance command. A cut
   run often leaves a usable partial (measured: 2 of 5 truncations were salvageable).
2. **Hand the remainder to the local model** (rail A, selected by `worker-route`) — it has no daily quota:
   ```bash
   hermes -z "<task + acceptance command>" --provider bonsai -m bonsai-2.5-27b -t file,terminal --yolo
   ```
   A full Hermes agent on the local 27B: every tool, `--skills` to inject a skill, `-t` to
   restrict the surface. Verified 2026-11-28 — shell tool, 68 s, exit 0.

   **Pin `-t` and keep "never `rm`" in the task.** Mode B is more *capable* than a delegate
   child, not more trustworthy. Expect 10–15 min for real work (`-np 1`, one slot).

Do NOT hand it judgement work — deletion, in-place edits of live code, anything whose failure
is silent. That is coordinator work: `E:/1TradingApp/agents/bonsai/BONSAI_OPERATIONS.md` §17.

## Known issues reference

- Worker-experience / briefing / deliverable frictions → consult
  `E:/1TradingApp/opencode files/WORKER_KNOWN_ISSUES.md`.
- Loop / coordinator-side issues → consult
  `E:/1TradingApp/opencode files/KNOWN_ISSUES.md`.
