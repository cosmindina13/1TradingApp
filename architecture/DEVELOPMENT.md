---
kind: development-guide
status: active
last_audited: 2026-09-20
---

# Development and Git Guide

Use this guide for coding-task orientation, repository setup, Git searches,
seed selection, and end-of-task verification. It is not a replacement for a
section contract or a domain skill.

## Repository Gate

Before any Git command, verify that the project is already a repository:

```bash
git -C E:/1TradingApp rev-parse --is-inside-work-tree
```

If the check fails:

1. Do not run `git init` automatically.
2. Do not claim that Git history or diffs exist.
3. Start from the user's path, the error, the active `PLAN.md`/`STATUS.md`,
   or a known public entry point.
4. Ask for explicit approval before initializing a repository.

The current repository was initialized by the user. Before using Git, verify
the work tree with the repository gate below; do not assume a remote or a
commit history exists.

## Start-of-Task Orientation

When a repository exists, collect only cheap orientation data:

```bash
git -C E:/1TradingApp status --short
git -C E:/1TradingApp diff --name-status
git -C E:/1TradingApp diff --stat
git -C E:/1TradingApp ls-files --others --exclude-standard
git -C E:/1TradingApp log -5 --oneline
```

Use targeted searches instead of scanning the whole tree:

```bash
git -C E:/1TradingApp grep -n -i -- '<term-or-pattern>'
git -C E:/1TradingApp log -S '<term>' --all -- '<path>'
git -C E:/1TradingApp blame -- '<path>'
```

Git answers questions about changed files, untracked files, history, and
symbol locations. It does not establish business purpose, canonical
ownership, or runtime behavior.

## Seed Policy

A seed is a temporary starting path for one focus-map request. It is not a
permanent file, registry, or second architecture document.

Seeds may come from:

- paths explicitly named by the user;
- files named in an error or stack trace;
- Git changed or untracked files;
- the active section's `PLAN.md` and `STATUS.md`;
- a known public entry point;
- a section-contract keyword match.

The implemented `architecture/tools/focus_map.py` command expands seeds through imports,
callers/references, matching tests, and bounded keyword fallback. It ranks and
caps the result without scanning outside the selected contract roots. Do not
manually maintain a seed registry.

## End-of-Task Verification

Before proposing a commit:

1. Run the relevant tests or live verification.
2. Run `git diff --check`.
3. Review `git diff --name-status` and the focused diff.
4. Confirm that no write escaped the canonical data root.
5. Update the section `STATUS.md` with the actual result.
6. Ask for approval before staging or committing.

Never auto-commit at the end of a normal trading session. A coding task is
committed only when the user has approved the scope and the changes have a
verified rollback path.

## Canonical Path and Data Resolver

For coding, one-off AI commands, or reusable scripts that need a canonical
project path, use `architecture/tools/path_data_resolver.py`. It reads only
`architecture/config/data-sources.json`, checks resources declared for the selected section,
and reuses `architecture/runtime/ai/cache/path-resolver.json` when the config and resource
fingerprints still match. It never scans the whole application.

Resolve a section snapshot:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section miniend
```

Resolve one alias:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section db-data-pipeline \
  --alias replay_database
```

Use `--refresh` to rebuild and `--strict` for stronger content/directory checks.
See `architecture/contracts/PATH_RESOLVER.md` for cache rules, Python usage,
section aliases, and failure behavior.

The resolver is on demand and optional for existing scripts. A new script can
import `PathDataResolver.from_project()` directly; no daemon or separate
startup run is required. If context is compressed or a new session starts, the
persistent cache remains available and is validated before reuse.

## Seed and Focus-Map Protocol

The shared seed contract is `architecture/contracts/SEED_PROTOCOL.md`.
A seed is an ephemeral starting path for one retrieval task, not a permanent
file or registry. The implementation is one parameterized command:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/focus_map.py" \
  --section miniend \
  --seed TradingTools/miniend/_run_query.py \
  --max-files 12 \
  --output architecture/runtime/ai/focus/miniend.md
```

Each active skill declares its embedded `## Contract`, bounded `focus_roots`, and
`seed_hints` in its YAML frontmatter. The command expands imports, callers, and
tests only inside those roots, caps the result, and writes disposable Markdown/JSON under `architecture/runtime/ai/`.

For live trading/query sessions, skip architecture scanning, Git orientation,
and focus-map generation.

## Focus-Map Retrieval

For a coding task:

```text
task intent
→ owning skill and embedded `## Contract`
→ canonical path/data resolver when the resource is already declared
→ PLAN.md / STATUS.md
→ Git changed files as seeds, if available
→ generated focus map only when routing remains ambiguous
→ exact source files
→ test and STATUS update
```

For a live trading/query session, skip architecture scanning, Git orientation,
and focus-map generation. Use the relevant trading skill and locked data query.
