# Agent workers used in this project

| worker | how it runs | where its manual lives |
|---|---|---|
| **Hermes** (coordinator) | desktop app | `.hermes.md` + Hermes skills |
| **opencode** (supervisor + workers) | `~/.opencode/bin/opencode.exe` | `.opencode/team/README.md`, `opencode files/` |
| **Bonsai 2.5 27B** (local, free, on-machine) | `llama-server` on `:8080` | **`agents/bonsai/BONSAI_OPERATIONS.md`** |
| **DSH** | `opencode files/` | see `dsh` skill |

## Bonsai at a glance

- **Local 27B**, ternary-quantized, runs on the 10 GB card. Nothing leaves the machine, so it
  is the only worker permitted to see real positions or proprietary logic.
- **Free but slow.** ~143 tok/s decode, one KV slot, 13 tool-turns per task.
- **Use it for** mechanical, precisely-briefed single-file work with a machine gate.
- **Do not use it for** decisions, multi-file refactors, or anything requiring judgement.

**Start at `agents/bonsai/README.md`** — it routes by task type. Then `CHEATSHEET.md` (one
page) before dispatching, `BONSAI_OPERATIONS.md` (§1-§17) when debugging, and
`evidence/` to see what it actually did last time.

Hardware/model facts live in `agents/bonsai/reference/BONSAI_RUNBOOK.md`.
