# SECTION PLAN TEMPLATE — TradingTools v2

> Copy this template for every migrated section. Keep the section documentation current while code moves; never let a plan become a one-time snapshot.

## Agent Operating Contract

Every agent working on a section follows the same small-context protocol:

1. Read the section `README.md`, the active task in `PLAN.md`, and `STATUS.md` before touching code.
2. Read at most one schema/playbook or one implementation file needed for the current task; do not inventory the whole section by default.
3. Record the bounded finding, exact command, inputs, outputs, and result in `STATUS.md`.
4. Finish one task and its acceptance test before starting the next task.
5. Stop on a failing test, ambiguous ownership, or a proposed write outside the canonical data root.
6. Use UTC, the project path resolver, the single CLI, and versioned result contracts.
7. Summarize findings instead of dumping large file contents into the conversation.

## Document Roles

| File | Purpose | Update Rule |
|---|---|---|
| `README.md` | Stable entry point: scope, boundaries, commands, data, and links | Update when behavior or ownership changes |
| `PLAN.md` | Sequential migration tasks with acceptance tests | Update before starting a new task |
| `STATUS.md` | Current task, blockers, verified results, and next action | Update after every meaningful step |
| `docs/` | Schemas, contracts, runbooks, and reference material | Keep one canonical reference per topic |

## Header

```markdown
# PLAN — <section-name> Section Migration

**Date:** YYYY-MM-DD (UTC)
**Section root:** `<path>`
**Parent plan:** `<path>`
**Status:** draft | active | blocked | complete
**Owner:** `<person or agent role>`

**Goal:** One sentence describing the completed section.
```

## Section Contract

### Purpose

What this section does for the application.

### Owns

List only responsibilities that belong here.

### Does Not Own

List adjacent responsibilities and their owning sections. This prevents the section from becoming a catch-all.

### Upstream Dependencies

List the services, data stores, and commands this section calls.

### Downstream Consumers

List the interfaces, workflows, and agents that consume this section.

## Current State

- Current entry points:
- Current data sources:
- Current outputs:
- Known duplicate logic:
- Known hardcoded paths:
- Known deprecated behavior:
- Last verified command and result:

## Target Architecture

```text
<section root>/
├── README.md
├── PLAN.md
├── STATUS.md
├── src/                 # only if this section owns code
├── docs/                # contracts and references
└── tests/               # section tests
```

Show the target package or service boundary, not just a directory tree.

## Data Contract

| Data | Source | Owner | Format | Queryable? | Retention |
|---|---|---|---|---:|---|
| `<name>` | `<path or service>` | `<owner>` | `<format>` | yes/no | `<rule>` |

Rules:

- Use the canonical project path resolver.
- Use UTC for all dates and timestamps.
- Never query raw CSV/TXT as an analytical source.
- Never write generated data under source directories.
- Record checksums, row counts, schema version, and run ID for durable writes.
- Keep caches clearable and versioned.

## Command Contract

```text
python -m tradingtools <domain> <action> [options]
```

For each command, document:

- purpose;
- inputs;
- outputs;
- exit codes;
- idempotency;
- data written;
- test command;
- rollback behavior.

## Migration Tasks

Each task must be small enough to finish and verify before the next one starts.

### Task N: <action-oriented title>

**Objective:** One sentence.

**Files:**

- Create: `<path>`
- Modify: `<path>`
- Test: `<path>`

**Read first:**

- `<minimal file or schema>`

**Steps:**

1. Do one bounded action.
2. Record the result in `STATUS.md`.
3. Run the task test.
4. Stop if the acceptance criterion fails.

**Acceptance criteria:**

- [ ] Specific observable result
- [ ] Specific observable result

**Rollback:**

Describe the exact reversal or compatibility path.

## Testing

### Unit Tests

List the smallest tests for parsing, normalization, boundaries, and pure calculations.

### Integration Tests

List tests that cross one service boundary, using a fixture or read-only database.

### Migration Tests

List parity checks against the legacy section:

- row counts;
- date/instrument coverage;
- schema compatibility;
- representative outputs;
- checksum or hash where appropriate.

### Operational Tests

Run from at least two working directories and verify:

- commands are working-directory independent;
- no writes escape the canonical data root;
- logs and diagnostics are clear;
- a failed command exits nonzero;
- a rerun is idempotent.

## Documentation Gate

Before marking the section complete:

- [ ] `README.md` describes the current contract
- [ ] `PLAN.md` has no stale next step
- [ ] `STATUS.md` records the last verified result
- [ ] `INSTRUCTIONS.md` points to every new instruction file
- [ ] stale references are marked retired with a replacement
- [ ] no generic `scripts` directory was introduced
- [ ] no deprecated feature was copied without an explicit decision

## Completion

A section is complete only when:

1. its tests pass;
2. its command contract is stable;
3. its data ownership is explicit;
4. its documentation is current;
5. its legacy compatibility path is documented;
6. the next section can integrate without reading the entire old tree.
