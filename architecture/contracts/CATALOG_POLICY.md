---
kind: catalog-policy
status: planned
last_audited: 2026-09-20
---

# Future Script Catalog Policy

## Decision

The future script reference must be generated from source code and tests. It
must not be a manually maintained 500-file document.

DuckDB is responsible for runtime data and schemas. It may later index catalog
metadata for search, but it must not become the documentation authority for
Python scripts.

## Preferred Future Shape

```text
tools/build-script-catalog.py       # generator, not hand-maintained output
architecture/runtime/ai/generated/script-catalog.json
architecture/runtime/ai/generated/<section>-catalog.md
```

The generator should inspect Python files, imports, CLI arguments, public
functions, tests, and declared entry points. It should produce compact,
section-scoped output rather than one giant document.

## Catalog Fields

Each entry should contain only useful retrieval metadata:

- relative path;
- section and owner;
- short purpose;
- entry points or public functions;
- inputs and outputs;
- imported dependencies;
- data stores touched;
- tests or verification evidence;
- status: verified, candidate, legacy, or excluded;
- last generated timestamp.

The generator must never infer business authority from a filename alone.
Unknown behavior stays `unknown` and requires source inspection.

## Retrieval Procedure

1. Select a section contract.
2. Use the section's known seeds: entry point, changed files, error path, or
   user-supplied path.
3. Generate or refresh only that section's catalog.
4. Rank candidates by imports, callers, tests, and data authority.
5. Read the small ranked set, not the complete catalog.

## Freshness

- Do not regenerate on every trading session.
- Regenerate when a section is migrated, an entry point changes, or a focus map
  needs current relationships.
- Treat generated output as disposable orientation data, not durable truth.

## Why Not a Manual DB-First Catalog

A database can make search fast, but it adds another system to maintain and can
become stale independently of the code. Source plus tests are the better source
of truth. A DB-backed index can be added later if query volume justifies it.
