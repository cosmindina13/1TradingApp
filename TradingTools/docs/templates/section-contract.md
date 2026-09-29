# SECTION CONTRACT TEMPLATE

Use one contract per active section. Keep it concise and update it only when
the section's ownership, public entry points, data boundaries, or invariants
change.

```yaml
---
kind: section-contract
id: <section-id>
status: active | draft | legacy | retired
related_skills:
  - <skill-name>
read_first:
  - README.md
  - PLAN.md
  - STATUS.md
entrypoints:
  - path: <public-command-or-module>
    purpose: <what it does>
canonical_refs:
  - <path-to-canonical-doc>
data:
  inputs:
    - <input>
  outputs:
    - <output>
invariants:
  - <rule-that-must-remain-true>
---
```

## Purpose

One short paragraph describing what this section owns.

## Owns

- Public responsibility.
- Public entry points.
- Data or service boundaries.

## Does Not Own

List adjacent responsibilities and the section that owns them.

## Read First

1. `PLAN.md`
2. `STATUS.md`
3. The relevant canonical reference.

Do not scan the whole section before selecting a bounded task.

## Entry Points

| Path | Purpose | Command or consumer |
|---|---|---|
| `<path>` | `<purpose>` | `<command>` |

## Data Contract

| Data | Source | Format | Owner | Queryable? |
|---|---|---|---|---:|
| `<data>` | `<source>` | `<format>` | `<owner>` | yes/no |

## Verification

- [ ] The documented command works from an arbitrary working directory.
- [ ] Inputs, outputs, counts, and schema are checked.
- [ ] No write escapes the canonical data root.
- [ ] The result is recorded in `STATUS.md`.

## Navigation

For a coding task, use Git changes as seeds only when the project is a Git
repository. Otherwise start from the user's path, the error, the active
`PLAN.md`/`STATUS.md`, or a known entry point. The implemented
`architecture/tools/focus_map.py` expands from those seeds through imports, callers, tests,
and bounded keyword fallback, then ranks and caps the result.
