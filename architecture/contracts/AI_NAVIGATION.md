---
kind: ai-navigation-protocol
status: active
last_audited: 2026-12-20
root: E:/1TradingApp
---

# Three-Step AI Navigation

## Purpose

This is the default routing protocol for the project. It lets an AI determine
its location, authority, available tools, and next safe action without scanning
the file tree or maintaining a complete file-description library.

The architecture documents are the floor plan. Each owning skill's embedded
`## Contract` is the room label. A seed or Git query is a flashlight used only
when the room label does not answer the current question.

## The Three Steps

### 1. Classify the request and choose the canonical section

Use the user's intent to classify the work before reading files:

| Request class | First authority |
|---|---|
| Live trading or locked query | `raccoon-coach` skill and its embedded `## Contract` |
| Market-data ETL or replay import | `db-data-pipeline` skill and its embedded `## Contract` |
| Event research | `daily-events` skill and its embedded `## Contract` |
| Query, analysis, or performance work | `miniend` skill and its embedded `## Contract` |
| v2 (`TradingTools v2/`) work — any section or shared feature | `architecture/docs/v2-navigation.md`, then `architecture/docs/v2-map.md`; per-section facts in `architecture/docs/v2-sections.md`. No owning skill `## Contract` exists yet (known gap, stated in `v2-navigation.md`) |
| Architecture or coding task | `architecture/ARCHITECTURE.md`, then the relevant skill contract |
| Tooling or repository question | `architecture/DEVELOPMENT.md` and the relevant shared contract |

**Canonical section routing table:** this table and the
`## Section Contract Convention` in `architecture/ARCHITECTURE.md` name the same units;
when either lists a unit the other does not, treat this table as the entry point and
`architecture/docs/v2-map.md` as the v2 area map. Do not restate a section's entry
point or data authority in another doc — point here.

Do not scan the whole project to make this choice. `architecture/contracts/`
contains shared protocols, not active section contract files.

### 2. Load the minimum authority bundle

Read only the documents needed for the selected responsibility:

1. the owning domain skill and its embedded `## Contract`;
2. a shared contract under `architecture/contracts/` only when relevant;
3. `architecture/PLAN.md` / `architecture/STATUS.md` only when current work
   state matters;
4. `architecture/DEVELOPMENT.md` for coding, Git, seed, and verification rules;
5. `architecture/ARCHITECTURE.md` only when a component boundary or data-flow
   question is still unclear.

The embedded contract declares what the AI has at its disposal:

- `Owns` and `Does Not Own`;
- current locations and target ownership;
- data map and authority;
- public entry points and `seed_hints`;
- relationships with neighboring sections;
- hard invariants and exclusions;
- verification expectations.

**STOP RULE (mandatory — do not climb without a reason):** Load the owning
skill's `## Contract` first. If it names the entry point and data source for the
current task, **STOP** — do not load `ARCHITECTURE.md`, `DEVELOPMENT.md`,
`PLAN.md` / `STATUS.md`, or any shared contract. Climb to the next document
**only** when the contract fails to answer a specific question:

| Justification | Climb to |
|---|---|
| Component boundary, ownership, or data-flow still unclear | `ARCHITECTURE.md` |
| Coding, git, seed, or verification rule needed | `DEVELOPMENT.md` |
| Current live work state matters | `PLAN.md` / `STATUS.md` |
| Path, cache, or CLI behavior for a tool | `contracts/PATH_RESOLVER.md` |

Each climb must be justified by a concrete unanswered question — never "more
context." If the contract answered the task, loading anything further is token
waste and a stop-rule violation.

Do not load a complete file inventory to answer a normal task.

### 3. Resolve ambiguity, then act on exact sources

If the contract names the entry point and data source, use them directly.
Do not generate a focus map merely because a task starts.

Use a bounded fallback only when the default information is insufficient:

- use `architecture/tools/focus_map.py` for a section-scoped relationship or
  current-path question;
- use `architecture/contracts/PATH_RESOLVER.md` for CLI and cache behavior;
- use Git changed/untracked/history information for a coding-task cursor;
- keep the seed or Git query inside the selected section's `focus_roots`;
- cap the result and inspect only the named files;
- if the fallback fails, report the ambiguity instead of broadening to a full
  project scan.

Then run the smallest relevant command or query, verify the result, and update
the active `architecture/STATUS.md` when the task changes durable state.

## Automation Boundary

| Automation class | What the AI may do |
|---|---|
| Automatic after a clear request | Classify the task, select the section, load the minimum bundle, choose a read-only query, validate returned data, and summarize observed facts. |
| Conditional fallback | Use a seed/focus map or Git changed/untracked files only when the contract does not identify the needed path or current cursor. |
| Explicitly initiated | Run ETL, session startup, performance queries, event measurement, vision, or a database write after the user has supplied/approved the required parameters. |
| Human-controlled | Make trading decisions, approve writes/commits, change session records, supply new data sources, or authorize destructive actions. |

The AI may orchestrate a script after the mode and parameters are clear; it must
not silently start a trading session, import data, commit trades, or use vision.

## Fallback Rules

- Git is a change/history filter, not a semantic map.
- A seed is one task-specific starting path, not a permanent registry.
- A failed or empty focus map must not trigger an unbounded search.
- Generated maps and catalogs are disposable orientation output, not durable
  truth.
- Unknown behavior remains `unknown`; never infer business authority from a
  filename alone.
- Live trading/query sessions skip architecture scanning and focus-map
  generation.
