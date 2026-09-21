---
kind: path-resolver-contract
status: active-v1
last_audited: 2026-09-20 UTC
root: E:/1TradingApp
---

# Canonical Path and Data Resolver

## Purpose

`architecture/tools/path_data_resolver.py` resolves declared project paths and data stores
through one `pathlib` command surface. It is an AI/navigation and optional
future-script utility. It does not alter existing trading scripts unless they
explicitly import it.

The resolver performs no application-wide scan. It reads one durable config,
checks only the resources declared for the requested section, and stores a
validated section snapshot in a persistent cache.

## Authority and Lifecycle

| Item | Path | Role |
|---|---|---|
| Durable source of truth | `architecture/config/data-sources.json` | Declares sections, aliases, paths, kinds, and fingerprints |
| Disposable persistent cache | `architecture/runtime/ai/cache/path-resolver.json` | Reuses validated section snapshots across processes and sessions |
| Implementation | `architecture/tools/path_data_resolver.py` | Resolves aliases and validates cache/config/resource state |
| Acceptance tests | `architecture/tests/test_path_data_resolver.py` | Covers isolation, invalidation, strict mode, tampering, and subprocess reuse |

The cache is durable local state, not business truth. It may be deleted safely;
the next resolution rebuilds it from the config and declared resources. No
background process or daemon is required.

## Section Scope

| Section | Declared aliases |
|---|---|
| `miniend` | `query_entrypoint`, `replay_database`, `historical_database`, `performance_database` |
| `db-data-pipeline` | `replay_pipeline`, `replay_database`, `historical_database`, `replay_source_root` |
| `daily-events` | `event_measurer`, `london_open_0900`, `replay_database`, `historical_database` |
| `raccoon-coach` | `locked_query_entrypoint`, `session_startup`, `performance_database`, `replay_database` |

An alias can be shared by sections but may only be requested through a section
that declares it. This prevents a query workflow from receiving an unrelated
ETL-only resource.

## Cache Rules

A cached section is reused only when all of these remain valid:

- project root;
- resolver version;
- SHA-256 of `architecture/config/data-sources.json`;
- section alias set;
- configured path and resource kind;
- resource fingerprint.

Python entry points use content SHA-256. Databases use file metadata. Declared
directories use recursive directory metadata. A config or path change therefore
invalidates the relevant snapshot automatically.

Use `--refresh` to force rebuilding a section. Use `--strict` when a stronger
check is needed; strict mode hashes file contents and recursively fingerprints
directories even when their normal config mode is metadata-based.

A long-running Python process reloads and validates the config before every
resolution. A new session does not need to rerun the resolver merely because
chat context was compressed; the cache remains on disk.

## CLI Usage

Resolve every resource declared for a section:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section miniend
```

Resolve one section-owned alias:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section db-data-pipeline \
  --alias replay_database
```

Force a rebuild:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section daily-events \
  --refresh
```

Use stronger validation:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section raccoon-coach \
  --strict
```

Write JSON to a task-scoped file:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section miniend \
  --output architecture/runtime/ai/path-resolver/miniend.json
```

Optional overrides are `--root`, `--config`, and `--cache`. Relative override
paths are resolved from `--root`.

## Python Usage

Run from the project root with the project environment:

```python
from architecture.tools.path_data_resolver import PathDataResolver

resolver = PathDataResolver.from_project()
query_entrypoint = resolver.resolve("query_entrypoint", "miniend")
resources = resolver.resolve_all("miniend")
```

A new script that imports the resolver does not require a separate pre-run:
resolution is on demand and creates the cache when needed. If a declared
resource is missing, resolution raises `ResourceUnavailableError` instead of
returning a guessed path.

## Failure Behavior

- Unknown section: `UnknownSectionError`
- Unknown alias: `UnknownAliasError`
- Alias not owned by the section: `SectionAliasError`
- Missing or wrong-kind resource: `ResourceUnavailableError`
- Unsafe/malformed config: `InvalidConfigError`

Failures are explicit. The resolver never broadens into a project scan and
never returns an unvalidated path outside the project root.

## Operating Rule

Use the resolver when a task needs a canonical declared path or data store.
Update `architecture/config/data-sources.json` when a canonical path changes or a new public
resource is adopted. Do not add undocumented files to the resolver merely to
make them discoverable.

Live trading sessions continue to use the locked coaching/query procedure. The
resolver supplies canonical locations; it is not a live-session safety lock.
