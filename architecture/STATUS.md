# STATUS — Architecture Foundation and Operating Pipeline

Last updated: 2026-09-21 UTC

## Current Step

The navigation cutover is complete, and the final verification gate passed.
The focus-map scanner and path resolver no longer block architecture navigation.

## Verified State

- Git repository exists on `main`, and the architecture cutover is committed
  locally.
- No remote or push is configured.
- Four active section contracts are embedded in their owning skills.
- The retired section-contract files are absent, and canonical navigation
  references point to the embedded contracts and shared protocols instead.
- `project-structure` is a lean compatibility router; detailed navigation
  behavior lives in `architecture/docs/navigation-execution.md` and
  `architecture/docs/navigation-operations.md`.
- `AI_NAVIGATION.md` defines the three-step navigation and automation boundary.
- `architecture/contracts/` indexes shared protocols and exclusions.
- `vision-live` and `session-continuity` remain outside the active app map.
- `architecture/ARCHITECTURE.md` plus the owning skills' embedded contracts are the canonical semantic map.
- `project-structure` is retained only as a compatibility router.
- `hermes skills list` discovers `project-structure`, `miniend`,
  `db-data-pipeline`, `daily-events`, and `raccoon-coach`.
- The root contains no `.pytest_cache`, `.ruff_cache`, `.ai-map`, or old
  navigation directories; generated state is under `architecture/runtime/`.
- The current operating model has no scheduler or automatic session trigger.
- The AI can orchestrate commands and checks, but writes and destructive actions
  still require an explicit user request or approval.
- No runtime database or trading data was changed by this architecture work.
- The standalone event validator accepts an explicit directory, validates JSON
  Schema and semantic UTC windows, and has no repository event directory.
- The unified navigation command is complete: section-scoped maps retain the
  legacy `focus_map` fields, while `--all-sections --map` returns a per-section
  `focus_maps` object. The final full suite is `38 passed`, and Ruff lint/format
  checks pass with `22 files already formatted`.
- Generated maps and stamps live under `architecture/runtime/ai/focus/`; they
  are disposable derived state.
- The retired section-contract paths and contract-hub wording scans found no
  stale references; the new navigation-reference regression tests pass.
- Focus maps support contract hints, explicit paths, keywords, directories,
  imports/references, matching tests, Markdown/JSON output, and bounded caps.
- Scope decision: `focus_map.py` is feature-complete for this phase; future
  work is maintenance-only unless a regression is observed.

## Verified Result — Canonical Path Resolver

`architecture/tools/path_data_resolver.py` now provides one section-scoped `pathlib` command
surface backed by `architecture/config/data-sources.json`. It resolves only declared aliases,
stores validated snapshots in `architecture/runtime/ai/cache/path-resolver.json`, reloads config
changes in long-running processes, and never scans the application tree.

- Resolver acceptance suite: `9 passed`.
- Full test suite after final cutover: `38 passed`.
- Ruff lint and format checks pass.
- All four active sections resolved against real project resources.
- A second run across four separate CLI processes left the cache size and
  SHA-256 unchanged, proving persistent cross-process reuse.
- Cache invalidation, stale config reload, strict fingerprinting, section
  isolation, unknown aliases, and tampered relative paths are covered by tests.
- Usage and cache rules are documented in
  - `architecture/contracts/PATH_RESOLVER.md`, `architecture/DEVELOPMENT.md`,
    `architecture/ARCHITECTURE.md`, `architecture/contracts/AI_NAVIGATION.md`,
    and `architecture/INSTRUCTIONS.md`.

Scope decision: the resolver is feature-complete for this phase. Keep it
maintenance-only unless a real regression or a newly adopted canonical resource
appears.

## Operating Instructions — Contract-Aware Path Resolver

The resolver is complete and maintenance-only. Use it on demand when a coding
task, one-off AI command, or future script needs a canonical declared path or
data store:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section miniend
```

Use `--alias` for one resource, `--refresh` after an intentional cache rebuild,
or `--strict` for stronger validation. The cache survives session compression
and new sessions; it is revalidated automatically and never requires a daemon.
Full CLI, Python, section, cache, and failure instructions are in
`architecture/contracts/PATH_RESOLVER.md`.

## Instruction Audit

The coding/architecture instructions are mostly clear. The live-session
instructions are not yet clear enough to be canonical because of these issues:

- `session-startup` treats a missing `perf.db` row as proof that no session
  exists, which conflicts with pre-session, replay, and practice workflows.
- `raccoon-coach` forbids future data while `trading-workflow` permits bounded
  future-data use for coaching questions.
- `_raccoon_query.py` is lock-safe only in standard mode; `--digestion`,
  `--hourly`, and `--mid-setup` do not consistently enforce the live lock.
- `session_startup.py` prints that playbooks are loaded, but it only queries
  market data and writes a daily-check file.
- Some documented paths and commands are stale, including the vision entry
  point and the `session-startup` directory.
- Vision is excluded from the active architecture and must remain opt-in only.

## Current Automation Boundary

Automatic after a clear user request:

- classify the workflow;
- load the owning skill and its embedded `## Contract`;
- request missing UTC/session parameters;
- select a read-only query path;
- validate returned data and summarize it;
- ask before writes or commits.

Manual or explicitly initiated:

- starting a trading session;
- exporting NinjaTrader trade data;
- supplying or approving a new replay source;
- running ETL;
- committing trades to `perf.db`;
- changing session records;
- opting into vision;
- staging or committing Git changes.

Script-required:

- replay ingestion and bar construction;
- session market-context generation;
- locked bar queries;
- performance queries;
- trade-index migration and `perf.db` commit;
- optional vision capture and audit.

## Next Action

Resolve the canonical live-session mode and safety rules in a separate bounded
task. No navigation-cutover work remains; keep this feature maintenance-only
unless a real regression appears.
