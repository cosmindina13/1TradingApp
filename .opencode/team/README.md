# opencode team — task map

You are an opencode agent. **This file is your first stop.** It routes your task to
the right file. Read `.opencode/team/contract.md` once for your role rules, then pull
ONLY what the task needs — never read the whole library.

| task type | go here |
|---|---|
| your role rules (worker/supervisor discipline, nav doctrine, REVIEW schema) | `.opencode/team/contract.md` |
| navigation / which section owns a path | `.agents/skills/v2-project-structure/SKILL.md` |
| section data / DuckDB queries | `.agents/skills/v2-miniend/SKILL.md` |
| bar / DB ingestion | `.agents/skills/v2-etl/SKILL.md` |
| daily event patterns | `.agents/skills/v2-daily-events/SKILL.md` |
| run a section / the pipeline | `.agents/skills/v2-pipeline-run/SKILL.md` |
| any of the six UTC windows | `.agents/skills/v2-sections/SKILL.md` |
| session handoff / `clean-section` audit | `.agents/skills/v2-session-continuity/SKILL.md` |
| run artifacts for the current task | `.opencode/team/runs/<task-id>/` (spec.md, plan.md, progress.md, review.md) |

**v1 skills are archived, not live** — they sit in `.agents/skills/.v1-reference/<name>/SKILL.md`
and describe the frozen v1 tree (`TradingTools/`). Load one ONLY when a task is
explicitly about v1 history; the live tree is `TradingTools v2/`.

**Skip user-facing skills** (e.g. `raccoon-coach`) — those are for the human
coordinator, not for you. When in doubt, load nothing and read the section contract.

## Worker tool / edit guidance (from workflow test 2026-10-29)

- **Bulk line-range surgery (multi-hundred-line deletions/rewrites): use `shell` +
  `sed` (or Python file ops). Do NOT use `edit` with a huge `oldString` block — one
  typographic mismatch fails the match. Use `edit` for single-cell edits only.
- **`execute` (Code Mode) has NO filesystem tool** (only `opencode.*` MCP/session tools).
  All file work must go through `read` / `write` / `edit` / `shell`.
- **Destructive overwrite:** require a pre-overwrite copy (`cp "$f" "$f.orig"`) for
  untracked targets; for tracked files a git baseline suffices.
