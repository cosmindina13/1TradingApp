---
name: free-worker-dispatch
description: "Brief + dispatch the opencode free worker team (TradingApp)."
whenToUse: Load when dispatching an opencode free worker (rail B) from the 1TradingApp repo — the brief format, the live roster, the cut-off fallback.
trigger_keywords: ["opencode worker", "free worker", "dispatch worker", "oc-team", "supervisor", "traderwork", "dex", "worker brief", "rail B", "worker roster"]
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "2.0"
provenance_verified_utc: "2026-12-20"
---

# Free Worker Dispatch — coordinator playbook (rail B, TradingApp)

**Scope:** the *TradingApp-specific* half of dispatching the opencode free worker team.

- **Rail selection** (opencode vs local Bonsai vs cloud) -> global skill `worker-route`. Load it first if in doubt.
- **opencode CLI mechanics** (dispatch loop, `--model` bug, `--continue`, trust ladder, REVIEW schema, tier matrix, pitfalls) -> global skill `opencode-zen`. **Do NOT re-teach it here.**
- **This skill owns:** the TradingApp brief, the live roster, the cut-off fallback, and the project file pointers.

## Dispatch — one command

```bash
unset PWD; cd "E:/1TradingApp"; bash "opencode files/oc-team.sh" "<brief>"
```

`oc-team.sh` syncs the free roster first (`sync_free_agents.py`), then runs
`opencode run --auto --agent supervisor --model <slug>`. Override per dispatch with
`OC_MODEL=opencode/<slug>` / `OC_AGENT=<name>`; omit `OC_MODEL` to inherit the top-level
`opencode.json` model. Launch via `terminal(background=True, notify=True)` — never poll;
`run` exits and the REVIEW arrives as a notification.

## The live roster — read it, never remember it

`.opencode/team/WORKERS.md` is **GENERATED** by `opencode files/sync_free_agents.py` from
`opencode models` merged with `opencode files/MODEL_NOTES.md`. It is injected into every
opencode session via `opencode.json` `instructions[]`.

**Never hardcode a worker name or slug from memory** — read that table or re-run the sync
(`python "opencode files/sync_free_agents.py" --check` exits 1 on drift). Flexible roles
(`supervisor`, `traderwork`, `dex`) carry NO pinned model — `--model` / `OC_MODEL` selects
the model for the primary and every unpinned worker. Specialists (`glm`, `mimo`, `flint`,
`nemotron-*`, ...) keep their own pins.

## Self-contained brief — the checklist

The worker does not share your conversation. The brief must carry:

1. **Goal** — one line.
2. **Exact deliverables** — absolute paths (one may be `.opencode/team/runs/<task-id>/`).
3. **Exact literals** — paths / times / numbers, never "the last date"; ambiguous -> the worker returns `BLOCKED: <question>`.
4. **Exact keep/drop list** for crops/destructive edits.
5. **Acceptance command** — the one command that proves it; the worker runs it and quotes it under `VERIFIED:`.
6. **Guardrails** — "do not delete, do not touch *.duckdb, do not git commit", plus the pre-overwrite copy `cp "$f" "$f.orig"` for untracked targets.
7. **Scope** — read-only | may edit `<paths>`.

## Destructive edits (project rule)

- Pre-overwrite copy: `cp "$f" "$f.orig"` for untracked targets.
- Bulk line-range surgery -> `shell` + `sed` (or Python file ops), NOT `edit` with a huge
  `oldString`.
- Verbatim-copy deliverables -> write the full content directly.

## Verification (worker -> coordinator)

- **Worker:** runs the acceptance command and reports the exact command + result in `REVIEW:`.
- **Coordinator L3:** for ANY write — read back / `git diff` / byte-diff / test before accepting.
  A worker's `VERIFIED:` is a self-report, not proof.

## When the free tier cuts you off

`*-free` slugs have a daily budget; a run can die mid-task with no REVIEW.

1. **Check the work before re-dispatching** — `git status` + run the acceptance command. A cut
   run often leaves a usable partial (measured: 2 of 5 truncations were salvageable).
2. **Hand the remainder to the local model** (rail A, per `worker-route`) — no daily quota:
   ```bash
   hermes -z "<task + acceptance command>" --provider bonsai -m bonsai-2.5-27b -t file,terminal --yolo
   ```
   Pin `-t`, keep "never `rm`" in the task, expect 10-15 min. Do NOT hand it judgement work
   (deletion, in-place edits of live code) — coordinator work, see
   `agents/bonsai/BONSAI_OPERATIONS.md` 17.

## Project pointers

| What | Where |
|---|---|
| Dispatch wrapper (sync + run) | `opencode files/oc-team.sh` |
| Live roster (GENERATED) | `.opencode/team/WORKERS.md` |
| Worker brief contract / REVIEW schema | `.opencode/team/contract.md` |
| Task map (what to read per task) | `.opencode/team/README.md` |
| Worker feedback channel (generated; old worker KNOWN_ISSUES retired 2026-12-23 -> `opencode files/_retired/20261029_KNOWN_ISSUES_WORKER.md`) | `opencode files/RETRO_INDEX.md` |
| Coordinator loop issues | `opencode files/KNOWN_ISSUES.md` |
| Bonsai operating rules | `agents/bonsai/BONSAI_OPERATIONS.md` 17 |
| Model limits / notes | `opencode files/MODEL_LIMITS.md`, `opencode files/MODEL_NOTES.md` |

## When NOT to dispatch

- One or two tool calls -> do it inline (no theatre).
- Reasoning-heavy + context needed -> consider a native subagent.
- Real positions / account info / proprietary strategy -> never a `*-free` rail; paid model only.
