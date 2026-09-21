# Navigation Operations

This reference covers the canonical navigation commands and their failure boundaries. It is a regular document, not a skill.

## Unified Navigation Command (preferred)

Run `architecture/tools/nav.py` for any navigation request. It composes the
resolver (cached path/data authority) and the focus map (bounded fallback) in
one call — **prefer it over calling the individual tools directly**. Flags
compose; there is no per-scenario command to maintain.

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/nav.py" --section miniend
```

Resolve + generate a focus map (one call, one JSON bundle):

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/nav.py" \
  --section miniend --seed TradingTools/miniend/_run_query.py \
  --map --format json --max-files 12
```

Useful flag combos:

| Need | Command |
|---|---|
| Resolve one section's paths | `nav.py --section miniend` |
| Resolve + map, JSON | `nav.py --section X --map --format json --seed <path>` |
| All sections + maps | `nav.py --all-sections --map --format json` |
| Force-refresh resolver cache | `nav.py --section X --refresh` |

For `--all-sections --map`, `nav.py` writes one bounded map per section under
`architecture/runtime/ai/focus/<section>-nav.<ext>` and returns a `focus_maps`
object keyed by section. Each entry contains its `path` and per-section `reused`
flag. `--output` is ignored for all-sections maps so one output path cannot
silently overwrite four section maps; use a section-scoped invocation when a
custom output path is required.

**Pre-render rule (default behaviour):** the resolver is cache-hit whenever
paths are unchanged. The focus map is **reused** when its inputs (section,
seeds, max-files, output format, source skill mtimes) are unchanged, and
regenerated only when they differ. So "run once, reuse until edits happen"
is automatic — no separate caching step. A generated/stamped map lives under
`architecture/runtime/ai/focus/<section>-nav.<ext>`; delete it to force a
regeneration.

Failure classes (resolver): `UnknownSectionError`, `UnknownAliasError`,
`SectionAliasError`, `ResourceUnavailableError`, `InvalidConfigError`.

## Path/Data Resolver (plumbing)

Canonical configuration:

`architecture/config/data-sources.json`

Canonical cache:

`architecture/runtime/ai/cache/path-resolver.json`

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

Use `--refresh` to rebuild and `--strict` for content/directory fingerprinting. Relative `--root`, `--config`, and `--cache` values are resolved from the project root.

Python entry point:

```python
from architecture.tools.path_data_resolver import PathDataResolver

resolver = PathDataResolver.from_project()
resources = resolver.resolve_all("miniend")
```

The shallow `tools` import alias remains available for existing scripts:

```python
from tools.path_data_resolver import PathDataResolver
```

A cache hit is valid only when the project root, resolver version, config hash, section aliases, resource kinds, paths, and resource fingerprints still match. Delete the cache safely when it is stale; the next resolution rebuilds it.

Failure classes are explicit: `UnknownSectionError`, `UnknownAliasError`, `SectionAliasError`, `ResourceUnavailableError`, and `InvalidConfigError`.

## Focus Map

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/focus_map.py" \
  --section miniend \
  --seed TradingTools/miniend/_run_query.py \
  --max-files 12 \
  --output architecture/runtime/ai/focus/miniend.md
```

The command reads the selected contract, expands imports, callers, tests, and bounded keyword matches only inside the contract roots, and writes Markdown or JSON. It does not execute application code. If no seed resolves, it stops instead of scanning the project.

## Standalone Event Validator

The validator is intentionally decoupled from navigation and resolver configuration.
It accepts one explicit directory containing `schema.json` and event JSON files:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/validate_event_specs.py" <spec-dir>
```

It has no repository default and does not make an event directory a navigation resource.

## Maintenance and Verification

Run the architecture tests and Ruff checks after navigation changes. Run the resolver for every active section and confirm that a second valid run leaves the cache unchanged. Scan canonical Markdown, Python, JSON, and project skills for removed root paths. Keep generated output under `architecture/runtime/` and never stage it.
