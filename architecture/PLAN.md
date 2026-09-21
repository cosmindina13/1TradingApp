# PLAN — Architecture Foundation and Operating Pipeline

Date: 2026-09-20 UTC

## Goal

Complete the three-step AI navigation prototype and define the executable
data/session pipeline before any code migration.

## State

- Completed: local Git baseline, Git safety rules, stable architecture map,
  shared protocol index, four embedded section contracts, seed protocol,
  working bounded focus-map implementation, event-schema validation, and pytest
  development dependency.
- Prototype: the three-step AI navigation and automation boundary are
  documented, and the bounded focus-map fallback is complete and verified.
- Scope decision: `focus_map.py` is feature-complete for this phase. Do not add
  new scenarios or relationship heuristics unless a real regression appears.
- The canonical path/data resolver is implemented and verified: `architecture/config/
  data-sources.json`, section-scoped aliases, persistent fingerprinted cache,
  config reload, strict mode, tamper rejection, and cross-process reuse.
- Current task: navigation cutover verification is complete; keep the feature
  maintenance-only and handle live-session instruction conflicts as a separate
  bounded task.
## Decisions

1. A seed is an ephemeral retrieval input, not a permanent file or registry.
2. Each active section contract is embedded in its owning skill; shared protocols remain under `architecture/contracts/`.
3. `architecture/config/data-sources.json` is the durable resolver source of truth;
   `architecture/runtime/ai/cache/path-resolver.json` is disposable validated local state.
4. The target operating model is one bounded entry point per workflow, with
   explicit manual approvals for writes and live decisions.
5. Live coaching is UTC-locked and must not expose future outcomes as present
   facts.
6. Generated catalogs and focus maps are disposable orientation artifacts, not
   durable business truth.

## Connections

- `architecture/ARCHITECTURE.md` owns component boundaries and data flow.
- `architecture/DEVELOPMENT.md` owns Git, seed, and verification rules.
- `architecture/contracts/` indexes shared protocols and exclusions.
- `.hermes/skills/<section>/SKILL.md` owns the active section contract.
- `architecture/contracts/PATH_RESOLVER.md` owns canonical path/data resolution.
- `.hermes/skills/project-structure/SKILL.md` routes AI navigation.
- `CATALOG_POLICY.md` defines the later generated script catalog.
- Domain skills own operational behavior and hard session rules.

## Standalone Event Validator

The event validator is intentionally decoupled from navigation and resolver
configuration. It requires an explicit directory containing `schema.json` and
event JSON files, validates both JSON Schema and semantic UTC windows, and has
no repository default.

### Verified Result

- Valid temporary fixtures are accepted.
- Invalid UTC times and malformed time formats are rejected.
- The validator requires an explicit directory and does not make an event
  directory a navigation resource.
- Focused validator tests pass; the full architecture result is recorded in
  `architecture/STATUS.md`.

## Verified Result — Focus Map

`architecture/tools/focus_map.py` now provides the bounded fallback promised by the seed
protocol. It parses indented contract metadata, resolves explicit paths,
keywords, and directories, expands local imports/references and matching tests,
and writes capped Markdown or JSON without executing application code.

- Full suite after the final cutover: `38 passed`.
- Ruff lint and format checks pass; `22 files already formatted`.
- Section-scoped maps retain `focus_map` compatibility fields, and
  `--all-sections --map` returns per-section `focus_maps` entries.
- Directory expansion remains inside the selected contract root.
- Output to an external temporary directory is supported.

## Pending

1. No navigation-cutover work remains.
2. Keep live-session instruction conflicts as a separate bounded task; do not
   reopen this completed navigation consolidation.

## Not Yet Complete — Importance

### Critical

- **Machine-readable data contracts** — makes ETL, schema, timestamp, row-count,
  and verification expectations testable instead of relying on prose.
- **Section test gates** — proves that a bounded change works and did not
  corrupt unrelated data or sections.
- **Instruction conflict resolution** — live-session safety depends on one
  unambiguous UTC/future-data rule and one canonical command surface.

### High

- **Installable package and stable CLI** — turns the fragmented scripts into a
  reproducible runtime with one dependency and command policy.
- **Section PLAN/STATUS bundles** — gives each migrated responsibility a
  small, current operating contract without a full file inventory.
- **Evidence-backed legacy classification** — prevents stale scripts and
  incomplete sections from being rediscovered as active requirements.
- **Git safety and untracked-file policy** — keeps credentials, local runtime
  state, data, and editor-specific files out of the repository.

### Medium

- **Generated script catalog** — useful later for retrieval and ownership
  metadata, but not required to make the architecture usable.
- **Optional database-backed catalog index** — only worthwhile if catalog
  search volume justifies another maintained system.

## Bugs / Risks

- `session_startup.py` writes a daily check but does not load playbooks, accept
  a live lock, or verify current data freshness.
- `_raccoon_query.py` is a bar-query helper, not a complete live-session
  orchestrator; its SQL and lock behavior need a safety review.
- The vision command referenced by the coaching skill points at a stale or
  missing entry point and must be corrected before being presented as ready.
