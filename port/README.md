# Porting the "raccoon" persona into DeepSeek Harness (DSH)

A complete note on how the Hermes **raccoon** live-coaching agent was ported into
DeepSeek Harness **without rebuilding any engine**.

## 1) No engine was rebuilt — DSH already has this

DeepSeek Harness ships three native facilities that cover everything Hermes did
with custom skills and prompts:

- **Skills** — `dsh-skill` (the runtime that loads and activates skills) plus
  `dsh-skill-filesystem` (a provider that auto-scans a skills folder on disk).
- **Persona** — the `@deepseek-ai/dsh-persona` plugin, which injects a
  persona-prefix `prefix` (and optional `suffix`) into the agent's system prompt.
- **Agent presets** — `dsh-agent-preset-registry` consumes a JSON/YAML preset of
  `plugins` rows and mounts them inside a per-agent scope.

So "raccoon" is just a **composition** of these native pieces: a persona row for the
voice + rules, and a skill-provider row so the Hermes skills are loadable. Nothing
custom had to be written; only the persona text was authored.

## 2) How to add the raccoon preset in the DSH GUI

The preset lives in `port/agent-presets/`:

- `raccoon.preset.json` — a full preset object `{ id, name, description, order, plugins }`.
- `raccoon.preset.yml` — just the plugin entry rows, for pasting into the profile editor.

In the DSH web GUI (`Settings -> agent preset / plugins`):

1. Open **Settings**.
2. Open the **agent preset** / **plugin** editor for your agent scope.
3. Either import `raccoon.preset.json` as the preset for that agent, or paste the
   plugin rows from `raccoon.preset.yml` into the plugins list of your agent.
4. The persona's `prefix`/`suffix` are injected automatically; the
   `dsh-skill-filesystem` row makes skills available.
5. Activate the agent and start a session.

> Optional extras: if the runtime skill plugin is not already mounted in your agent,
> add a `@deepseek-ai/dsh-skill` row; add `@deepseek-ai/dsh-goal` for memory / session
> persistence. The smallest valid set is just the two rows shown above.

## 3) Where the Hermes skills auto-load from

`dsh-skill-filesystem` scans the `.agents/skills` directory by default. The original
Hermes skills are already present there, byte-identical to `.hermes/skills`:

- `.agents/skills/raccoon-coach/SKILL.md` — the live-coaching personality & rules.
- Plus the other Hermes skills (e.g. `miniend`, `db-data-pipeline`) that share the
  raccoon voice.

Point the skill provider at `.agents/skills` (its default) and all of them become
available to the raccoon agent with no copying or translation.

## 4) Hermes feature -> DSH native facility

| Hermes feature | DSH native facility |
|---|---|
| Skills (`.hermes/skills`, e.g. `raccoon-coach`) | `dsh-skill` + `dsh-skill-filesystem` (auto-scans `.agents/skills`) |
| Personality (raccoon coach voice) | `@deepseek-ai/dsh-persona` `prefix` / `suffix` |
| Memory / session continuity (PLAN.md, STATUS.md, `--continue`, compaction) | `dsh-goal` + `schedule` + compaction + session persistence |
| Multi-agent dispatch / cost (coordinator -> worker) | `dsh-subagent` / tool-workflow / agent-team |

## Files

- `port/agent-presets/raccoon.preset.json` — importable preset object.
- `port/agent-presets/raccoon.preset.yml` — plugin entry rows for the profile editor.
- This README.
