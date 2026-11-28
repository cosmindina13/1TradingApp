# 1TradingApp — AGENTS.md

> **Audience.** opencode auto-loads this file; DSH also auto-loads it — it reads any
> `AGENTS.md` from the project root down to the working directory. **opencode's worker
> identity/rules are NOT here** — they live in `.opencode/team/` (opencode-only). This
> file carries (1) shared project facts every agent must follow, (2) a one-block pointer
> for opencode, and (3) the DSH coordinator's delegation rules.

## Evidence artifacts — the contract *(applies to ALL agents)*

Evidence JSON is validated by `python architecture/tools/validate_artifact.py` against
`architecture/contracts/schemas/` (JSON Schema Draft 2020-12). `--list` prints the
registry; a section's `run_section.py --check` runs the same gate and exits 2 on drift.

- **An unknown `schema` id is INVALID** — never treat it as "not applicable" and skip.
- Provenance is 4 fixed names: `source_tool`, `tool_version`, `config_hash`,
  `derived_at_utc`. `row_hash` (DB) answers *"same row?"*; `config_hash` answers
  *"same inputs?"*. One hash per question — do not invent another.
- No schema copies per section. No canonicalization/ID package. No scanner edits.
- Decisions are **closed** in `architecture/PLAN.md` §B and indexed in
  `architecture/INSTRUCTIONS.md`. Read §B before proposing a change to any of it.

## Hard rules that override defaults — *apply to ALL agents*

> Project facts, not role instructions. DSH sessions: follow these too.

- **Two databases, two jobs — do not confuse them.** `replaydata.duckdb` is the RAW ETL
  source: READ-ONLY, tables `bars_{1sec,5sec,15sec,1min}_raw` + `l2_snapshots_1sec_raw`, and
  the names without `_raw` are **views** over them (COALESCE/CAST normalisation). It must never
  be written to and has no tool/section tables. `global_processed.duckdb` is the PROCESSED
  store the tools and chart payloads read: `bars`, `sessions`, `window_catalog`; rebuild it
  with `tools/migrate_bars.py --write` and verify with `--check`.
- Only 17 of 20 dates have intraday sessions; 07-31/08-05/08-11 are overnight-rollover days
  with NO session (exclude, don't call them missing). Re-query
  `SELECT max(bucket) FROM bars WHERE instrument='NQ'` — never trust a remembered date.
- **UTC-only times, taken literally.** Never convert to ET.
- **Reports are output-only; evidence lives in `findings/`; charts live in `chart/`.**
  `run_section.py` is the ONLY root entrypoint.
- **Measure before you delete or refactor.** Duplication is proven line-by-line, not by suspicion.
- **Never "fix" a token that fails a stated format.** Preserve literals exactly.

## Data-retention boundary — *applies to ALL agents*

Every `*-free` slug logs/trains on upstream endpoints. Do NOT route real positions,
account info, or proprietary trading logic through it — use a paid model for those turns.

## opencode agents — your instructions are elsewhere

> **opencode: this is your only section.** Skip the DSH section below — it is not for you.
> Read `.opencode/team/README.md` (the task map) first, then `.opencode/team/contract.md`
> (your role, navigation, and REVIEW rules). Your supervisor/worker agents are defined in
> `opencode.json`. That is the whole opencode hand-off from this file.
>
> **Local fallback when the free tier cuts you off.** Any worker with a shell can run:
> `hermes -z "<task + acceptance command>" --provider bonsai -m bonsai-2.5-27b -t file,terminal --yolo`
> — a full Hermes agent on the local 27B (all tools, `--skills`, no daily quota; verified
> 68 s, exit 0). Pin `-t` and keep "never `rm`" in the task: it is more *capable* than a
> delegate child and no more trustworthy. Expect 10–15 min. Docs: `agents/bonsai/`.

## Delegation routing — *DSH coordinator only*

> **opencode worker: skip this section entirely. It is not for you.** It addresses the
> coordinator that dispatches TO you.

You (the DSH coordinator) come with native delegation tooling — `subagent`,
`subagent_fork`, `spawn_teammate`, `workflow`. Those children run on the PAID
model and bill for every token they read and write. **Resist reaching for them
by default.** Your harness makes them the path of least resistance; that is a
convenience, not a strategy.

Opencode workers, by contrast, run on Zen's `*-free` tier at **$0**. For this
project, **prefer delegating to an opencode worker whenever a task can be done
by one**, and reach for a native subagent only when a specific reason below
applies:

1. **Prefer opencode.** Anything bulk, mechanical, or meandering — sweeping many
   files, reformatting, boilerplate, broad greps, repetitive edits, a first-draft
   document, exploratory research — goes to an opencode worker, not a native
   subagent. When in doubt, choose opencode: a wrong free run costs nothing,
   a wrong paid run costs real tokens.
2. **Fan out.** When a task decomposes into independent pieces, dispatch several
   opencode workers in ONE message rather than doing them serially yourself.
3. **The model should almost always be the same:** `opencode/deepseek-v4.1-flash-free`.
   Pass `--model` EXPLICITLY on every dispatch — `run --agent <name>` does not
   apply the agent's pinned model and silently falls back to the top-level
   default. Switch slugs only if the model is slow or unavailable; never trust a
   remembered slug (`opencode models` is the only authority — retired slugs stop
   the CLI booting).
4. **Do it in the background and never poll it.** Launch with
   `run_in_background`, let the completion notification wake you, and read ONLY
   the worker's final `REVIEW:` block — never its intermediate transcript. The
   coordinator is the real bill: fewer of your calls matters more than the
   worker's tokens, because the worker's are free.
5. **Verify what it wrote.** A free worker saying "saved" is not evidence. Read
   the file back or `git diff` any write before accepting it.

**When a native subagent IS the right call** (the exceptions, not the habit):
the subtask needs THIS conversation's context (`subagent_fork`); the work is
reasoning-heavy enough that a small free model would flail and the re-work cost
exceeds the saved tokens; or the task requires a durable peer across many turns
(`spawn_teammate`). Also skip delegation entirely when one or two tool calls
finish the job — spawning anything for that is theatre, and you are the bill.

**HARD GATE, no exceptions:** the data-retention boundary above still governs.
Never send real positions, account information, or proprietary trading logic
through a `*-free` model — those turns stay on a paid model.

Procedure and pitfalls live in the DSH skill `free-worker-dispatch`; load it
before your **coordinator's** first dispatch in a session. The skill is
coordinator-scoped — workers should NOT load it (use the worker-facing skill set).