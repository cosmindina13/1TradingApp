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

A future focus-map generator should expand seeds through imports, callers,
tests, canonical references, and relevant data contracts. It should rank and
cap the result. Do not manually maintain a seed registry.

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

## Focus-Map Retrieval

For a coding task:

```text
task intent
→ section contract
→ PLAN.md / STATUS.md
→ Git changed files as seeds, if available
→ generated focus map
→ exact source files
→ test and STATUS update
```

For a live trading/query session, skip architecture scanning, Git orientation,
and focus-map generation. Use the relevant trading skill and locked data query.
