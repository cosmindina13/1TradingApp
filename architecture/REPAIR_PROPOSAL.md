---
kind: architecture-proposal
status: proposed
created: 2026-12-23
owner: user (decision pending)
supersedes: none
---

# Proposal — repair `architecture/` and make it self-maintaining

Measured state on 2026-12-23 (all numbers reproduced below):

```
contract_status.py        -> 0 files, 0 valid, 0 invalid   (exit 0: green by emptiness)
nav.py --section db-data-pipeline -> error: replay_pipeline unavailable:
                                    E:\1TradingApp\TradingTools\etl\run_replay_pipeline.py
nav.py --section v2-miniend       -> invalid choice (choices hardcoded to 4 v1 sections)
path_data_resolver.py --section miniend -> ResourceUnavailableError: query_entrypoint
pytest architecture/tests -> 61 failed, 49 passed, 3 skipped, 6 errors
working tree -> architecture/PLAN.md, STATUS.md, DEVELOPMENT.md were DELETED (restored 2026-12-23 from HEAD)
```

Root cause, one sentence: **the v1 tree `E:/1TradingApp/TradingTools/` was deleted
(commit `9f105ad`, 2026-12-23 04:23Z) and `architecture/` still declares v1 paths
everywhere** — `data-sources.json` (19 resources), `contracts.toml` (all
`evidence_dir`s), `ARCHITECTURE.md` (Logical Components / "v2 beside v1"),
`v2-map.md` (data flow), `v2-navigation.md`. The tools did not fail loudly:
`contract_status` reports "0 invalid" because every evidence dir is empty, and
`nav.py` exits 0 with a warning line.

---

## 1. Why `_paths.py` beats `architecture/` today (and why that is the design lesson)

| | `TradingTools v2/_paths.py` | `architecture/` |
|---|---|---|
| shape | 125-line module, `from _paths import REPLAY_DB` | doc + JSON + 11 tools + 19 schemas |
| authority | the values **code imports** | a registry **no code imports** |
| drift check | `tests/test_paths_resolve.py` (59 checks) | none against the disk (`pytest` 61 fail) |
| failure mode | a wrong literal fails a test | a wrong path returns empty silently |

The lesson is not "delete architecture". It is: **a path that is not derived from
`_paths.py` will drift; a rule that is not tested will rot.** `architecture` owns
*meaning* (what owns what, which artifact shapes are legal); `_paths.py` owns
*addresses*. The repair is to make `architecture` **consume** `_paths.py` instead
of restating it — and to put a test on the seam.

## 2. The repair — six steps, each with a pass condition

### S1 — Make `_paths.py` the single source of v2 paths inside architecture  (P0)

- Add to `architecture/config/data-sources.json` a section **`v2-etl`**:
  `replay_pipeline` -> `TradingTools v2/etl/run_replay_pipeline.py`,
  `replay_database` -> `TradingTools v2/data/duckdb/replaydata.duckdb`,
  `replay_source_root` -> `TradingTools v2/data/raw`,
  `replay_parquet_root` -> `TradingTools v2/data/parquet/replay`.
- Repoint `db-data-pipeline.replay_pipeline` / `replay_database` /
  `replay_source_root` from `TradingTools/...` to the `TradingTools v2/...` paths.
- **Add the seam test** `architecture/tests/test_v2_paths_parity.py`: for every v2
  alias, assert `PathDataResolver.resolve(alias) == _paths.<CONSTANT>` (the module
  imported from `TradingTools v2`). Drift becomes a red test, not a human's memory.

**Pass:** `nav.py --section v2-etl` prints 4 resolved paths, exit 0;
`pytest architecture/tests/test_v2_paths_parity.py` green.

### S2 — Kill the dead v1 vocabulary  (P0)

- Every remaining resource in `data-sources.json` that points under
  `TradingTools/` is dead (measured: all 19 `miniend` resources, `daily-events`,
  `raccoon-coach`). Either **delete** those sections or mark every such resource
  `required: false` so the resolver reports `unavailable` instead of raising.
- Same for `contracts.toml`: all `evidence_dir`s are `TradingTools/miniend/...`
  (v1). Point the adopted ones at `TradingTools v2/scripts/sections/<window>/...`
  or set `evidence_dir = ""` (honest "not adopted"). Do not leave a path that
  can only fail.

**Pass:** `nav.py --section db-data-pipeline` exits 0 with no `unavailable`
warning for resources that exist; `contract_status.py` exit 1 with **non-zero
files** (it is supposed to count something) or a documented UNADOPTED per section.

### S3 — Fix the tools' own wiring  (P1)

- `nav.py`: `--section` choices are hardcoded to `('daily-events','db-data-pipeline',
  'miniend','raccoon-coach')` -> add `v2-miniend`, `v2-etl` (or read the section
  list from `data-sources.json` so it can never drift again — **preferred**).
- `path_data_resolver.py`: honour `required: false` per resource (a partial
  section should report, not raise); make `ResourceUnavailableError` name the
  section list it *did* resolve.
- Add `--check` mode to `nav.py` that exits non-zero if any declared resource does
  not exist — so CI/`pytest` cannot be green on an empty registry again.

**Pass:** `pytest architecture/tests` failure count drops from 61 to the
genuinely-v1-only set (documented), and `nav.py --check` is red on any dead path.

### S4 — Refresh the orientation docs to the post-v1 world  (P1)

- `ARCHITECTURE.md`: Logical Components table (v2 owns markets/trades now), drop
  "v2 built beside frozen v1 for parity and rollback", add the replay bar path.
- `v2-map.md` data flow: add `data/raw/<date>.csv -> etl/run_replay_pipeline.py ->
  parquet/replay -> data/duckdb/replaydata.duckdb -> bars_* -> obv_mfi_1min`.
- `v2-navigation.md` decision tree: step 0 = **import `_paths.py` for any path**
  (never hand-write one).
- `last_audited` fields: 2026-12-23.

**Pass:** the three docs no longer contain `TradingTools/etl/`, `TradingTools/data/`,
or "beside frozen v1".

### S5 — A thin `architecture` skill so the system gets *used*  (P1)

`.hermes/skills/architecture/SKILL.md` (new; project-store, written on disk):

```
when: any task touches a path that must be authoritative, a section contract,
      artifact schemas, or the component map
do:   1. python architecture/tools/nav.py --section <name>
      2. read architecture/docs/v2-navigation.md
      3. python architecture/tools/validate_artifact.py --list
never: hand-write a path; cite a path not from nav/_paths
```
Triggers: `architecture`, `component map`, `section contract`, `data-sources`,
`path resolver`, `nav.py`, `contracts.toml`, `validate_artifact`.
Plus `references/commands.md` with the 4 real commands verbatim.

**Pass:** a fresh-agent dry run finds `nav.py` from the skill text alone (no
conversation history).

### S6 — Restore the deleted files  (DONE this session)

`architecture/PLAN.md`, `STATUS.md`, `DEVELOPMENT.md` were deleted in the working
tree (tracked in HEAD at `e7a7834`). Restored 2026-12-23 from HEAD — no content
lost. **Prevention:** add a `test_architecture_files_present` assertion (the 3
files exist and are tracked) so a stray `rm` fails the suite.

---

## 3. How to keep it useful without a daily edit — the maintenance model

The trap this proposal is trying to escape: a hand-curated map that must be
edited whenever a path moves (that is why it drifted in three days).
Three mechanisms, cheapest first:

1. **Derive, never restate.** Every path in `data-sources.json` is asserted equal
   to `_paths.py` by S1's parity test. The authority has exactly one home.
   `_paths.py` is already the only place a literal may live (`test_foundation`
   enforces that) — the seam test extends the guarantee into architecture.
2. **A freshness gate, not a discipline.** `nav.py --check` exits non-zero on any
   dead declared resource; run it in `pytest architecture/tests`. The registry
   then *cannot* be green while lying (the current failure mode).
3. **`last_audited` + an audit counter.** Keep the field honest: a test asserts
   `last_audited` is within N days OR an `accepted-stale` note explains why —
   so staleness is a recorded decision, never a silent default. (Cheap: parse
   the YAML frontmatter of the 3 orientation docs.)

What we **stop** doing: maintaining v1 section contracts (`miniend`,
`daily-events`, `raccoon-coach`), the 19 legacy schema ids, and every
`contracts.toml` entry whose evidence dir is v1. That is ~1,400 lines of
maintenance for a tree that no longer exists. Archiving them under
`architecture/_archive-v1/` keeps the history without the drift.

## 4. Alternatives considered — is there a better navigation format?

| option | what it gives | why not (or why yes) |
|---|---|---|
| **A. keep the current format, repaired** (docs + JSON + 11 python tools) | zero new deps, already wired into `run_section.py --check`, `validate_artifact.py` | **RECOMMENDED.** The format is fine; the registry content is dead. Repair cost is S1–S4 (~1 day). |
| **B. a graph DB / Neo4j** | arbitrary ownership queries, impact analysis | over-engineered: the whole registry is ~60 nodes. A JSON file is a graph you can read. |
| **C. Cursor/Copilot-style `codebase-map` (embeddings / vector index)** | semantic search "where is X" | answers *retrieval*, not *authority*; can't be a contract; non-deterministic. Complements, doesn't replace. |
| **D. `import-linter` / `pydeps` / `tach` (import-boundary linters)** | machine-enforced module boundaries from `import` edges | genuinely useful for **S3's tool half** and for "no v2 module imports v1". Add as a CI check, not as the map. |
| **E. mkdocs / Sphinx autodoc** | rendered documentation site | presentation only; `architecture/*.md` already reads as markdown; adds a build step for no new fact. |
| **F. ADR / RFC folder only** | decision history | good companion (`_archive-v1/` + this proposal are effectively ADRs); not navigation. |

Bottom line: **the current format (hand-authored map + a machine-checked
registry + a runner the code calls) is the right size for one repo of ~1,200
files.** What is missing is not a different tool — it is the seam test (S1),
the `--check` gate (S3) and the skill (S5). If we ever want more, the next step
is not a graph DB but **`import-linter` on the v2 package boundaries** (option
D), which turns "which module may import which" into a red test.

## 5. Order of work (one session, then stop)

1. S1 parity test + v2-etl section in `data-sources.json` (P0)
2. S2 dead-resource cleanup + contracts.toml evidence dirs (P0)
3. S3 `nav.py` section list from config + `--check` + resolver `required:false` (P1)
4. S4 three orientation docs refresh (P1)
5. S5 architecture skill + references/commands.md (P1)
6. S6 `test_architecture_files_present` (P2, prevention)

Each step has a pass condition above; none requires editing v1 (it is gone) and
none touches `TradingTools v2/etl` behaviour.

## 6. Open decisions for the user

1. **Archive or delete** the v1 sections in `contracts.toml` / `data-sources.json`
   (`architecture/_archive-v1/` keeps history; deletion is cleaner)? — recommend archive.
2. **Adopt `v2-miniend` in `contracts.toml`** (needs evidence dir + schema ids) or
   leave it UNADOPTED and drop it from the schema-gate registry? — recommend leave
   UNADOPTED, documented, and let `nav.py`/data-sources carry the v2 section instead.
3. **Add `import-linter`** now (option D) or defer? — recommend defer; S1's seam
   test covers the path half, which is what broke.
