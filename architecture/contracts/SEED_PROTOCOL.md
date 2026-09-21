---
kind: seed-protocol
status: active
last_audited: 2026-09-20
---

# Seed and Focus-Map Protocol

## Definition

A **seed** is an ephemeral starting point for one retrieval or coding task. It
is not a permanent file, registry, or second architecture document.

The canonical implementation is one parameterized command:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/focus_map.py" \
  --section miniend \
  --seed TradingTools/miniend/_run_query.py \
  --max-files 12 \
  --output architecture/runtime/ai/focus/miniend.md
```

The command reads the selected contract, applies that contract's seed hints,
expands local imports/callers/tests, and writes a bounded Markdown or JSON
focus map. It never executes application scripts and never scans the whole
project when a section root is available.

## Seed Sources

A seed may be:

- a path named by the user;
- a path from an error or stack trace;
- a changed or untracked file reported by Git;
- a public command or entry point declared by a contract;
- a path in the active `PLAN.md` or `STATUS.md`;
- a keyword matched inside the selected section's bounded roots.

Git is a change/history filter. It does not establish business purpose or
canonical ownership.

## Contract Metadata

Every active contract must contain:

```yaml
seed_protocol: E:/1TradingApp/architecture/contracts/SEED_PROTOCOL.md
focus_roots:
  - TradingTools/miniend/
seed_hints:
  - TradingTools/miniend/_run_query.py
  - TradingTools/miniend/query-catalog.md
```

`focus_roots` limits expansion. `seed_hints` supplies safe defaults when the
user gives no path. A contract may add task-specific hints in `PLAN.md` or
`STATUS.md`, but must not maintain a permanent seed registry.

## Expansion Rules

1. Start with explicit user seeds.
2. Add contract hints only when no explicit seed was supplied.
3. Expand a file through local imports, reverse callers, and matching tests.
4. Expand a directory only within its declared `focus_roots`.
5. Rank explicit seeds first, then imports/callers, then tests and docs.
6. Cap the result with `--max-files`; the default is 20.
7. Mark unknown descriptions as `unknown`; never invent behavior from a name.
8. Exclude generated, ignored, session-export, and excluded-section paths.

## Output

Markdown is the human-readable default. JSON is available with `--format json`
for a generator or retrieval layer. Generated output lives under `architecture/runtime/ai/`,
is disposable, and is ignored by Git.

A focus map is refreshed when a section is migrated, an entry point changes,
or routing is uncertain. It is not regenerated for every trading session.

## Resolver Boundary

Use `architecture/tools/path_data_resolver.py` when the contract already identifies a
canonical path or data store. It resolves only declared aliases and reuses a
validated persistent cache. Use `architecture/tools/focus_map.py` only when the needed file
or relationship remains ambiguous. The resolver is a location authority, not a
focus-map generator or live-session safety lock.

## Live-Session Boundary

Live trading/query sessions do not use architecture scanning, Git orientation,
or focus-map generation. They load the relevant domain skill and use the locked
query/session procedure.
