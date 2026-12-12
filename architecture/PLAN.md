# PLAN — artifact contract layer (what is left)

**Status 2026-12-12:** tool layer **complete**. Adoption: **5 of 6 v1 sections** (07-09am adopted
2026-11-18; 09-10am retired to DuckDB `section_findings` 2026-11-27, deliberately unadopted) +
`v2-miniend` registered unadopted 2026-12-12 (v2 evidence is DuckDB rows + rendered MD, no JSON
artifacts). Gate state measured 2026-12-12: `contract_status.py` **exit 1** — 183 files, 162 valid,
21 invalid (see STATUS.md). Nothing here needs a new tool — only per-section work.

## Next session — remaining per-section work (2026-12-12)

1. **10-11am phase schema drift:** 17 `*_phase.json` invalid — producer emits
   `detected[].end_hm/end_idx/end_price/extra/start_hm/start_idx/start_price` fields the
   `phase_1011` schema forbids. Reconcile producer vs schema, one shape at a time.
2. **07-09am 4 invalid:** `07-09am_scan.json` additional property `spike_vs_section_mean`;
   register schemas for `opening_shape_all.json`, `range_episodes.json`, `volume_episodes.json`.
3. **09-10am re-adoption (only if consuming again):** draft schemas for the 4 `findings/`
   aggregates; evidence authority is DuckDB `section_findings` (673 rows; row_hash gap known).
4. **v2 adoption:** only when a v2 section starts emitting evidence JSON — register its
   family in `contracts.toml` then (see the `v2-miniend` note there).

Phase D (~35 singletons) stays **skipped by design** unless something starts consuming one.

## Remaining work

| Section | Shapes | What it needs |
|---|---|---|
| ~~`09-10am`~~ | ~~7~~ | ✅ **DONE** — census corrected to **157 files / 2 shapes**: 140 `miniend.result/1.0` envelope + 17 `miniend.outcomes_0910/1` records (a resolved-move record, not a bar window). Both schemas registered; `--section 09-10am` = 157/157. The 2 `findings/*.json` files remain uncovered by decision |
| `11-12am` | 5 | none versioned today; schemas from scratch, `findings/` layout differs (per-event folders) |
| ~~`10-11am`~~ | ~~10~~ | ✅ **DONE** — adopted the per-date `event_data` family (**17 of 60 files**); `note` is optional (10 of 17). The producer's missing trailing newline is **fixed** (`tools/event_length_measurer.write_json` now writes through the contract writer, proven: output == previous bytes + one newline, interior identical) |
| **`07-09am`** ⏭ **NEXT** | 5-6 | **the only section left.** 11 JSON artifacts, 42 py / 9,023 lines. Read `INVENTORY.md` + `FEATURE_MATRIX.md` first; adopt one shape at a time |

**Never sweep.** `07-09am` is the only section left; adopt one shape at a time.

## Known defects (measured, not fixed)

1. ✅ **FIXED 2026-11-16** — `event_data/manifest.json` now carries `miniend.manifest/1` with its own
   `manifest.schema.json` (4 required keys, `additionalProperties: false`), the producer validates on
   write, and `run_section.py --check` calls `validate_manifest()` so it can never drift again.
2. ✅ **FIXED 2026-11-16** — the trailing newline. Measured scope is wider than first recorded: **56 of 60** files in `10-11am` lacked it (only the 5 `shape_0950_1020_*` files had one), not 18. The adopted family's producer now writes through `contract_writer.dumps`, pinned by `test_producer_writes_the_same_bytes_as_the_contract_writer`.
3. `12-1pm` rows all share one `config_hash` (`44136fa355b3678a`, an empty config) — that section passes
   no config to the store, so `config_hash` cannot discriminate its changes. `row_hash` still does.
4. `.hermes.md` (`.gitignore:62`) and `.hermes/skills/**` (`.gitignore:76`) are **git-ignored**: two of
   the four agent-pointer surfaces do not survive a fresh clone. Decide whether to un-ignore them.

## Formerly-failing navigation tests — ✅ FIXED 2026-11-16

`pytest architecture/tests` is red on **6** navigation-layer tests. They predate the contract layer and
are **not** to be fixed by inventing paths:

| Test | Cause | Needed decision |
|---|---|---|
| `test_navigation_references` (2) | `.clinerules/project-structure.md` does not exist; `.clinerules/` holds `soul.md` + `.agents/skills/project-structure/` | create the compatibility pointer, or retire the expectation |
| `test_navigation_defaults` (1) | `nav.py --section daily-events` exits 2: `event_measurer` resource points at `TradingTools/miniend/scripts/event_measurer.py`, which does not exist | is `event_measurer` retired, or was it moved? Update `architecture/config/data-sources.json` accordingly — do not guess |
| `test_focus_map` (3) | they read `architecture/runtime/ai/focus/*.md`, which the test expects to have been generated first | test-ordering/state; generate in-fixture or seed the file |

All six are fixed. What each actually was:

- `.clinerules/project-structure.md` did not exist → created as a **compatibility pointer** (not a copy).
- `event_measurer` pointed at a file that exists **nowhere** (grep + find, zero hits; "RETIRED 2026-09-30")
  → **alias deleted outright** from `data-sources.json` (resource list + definition) and from `PATH_RESOLVER.md`. Also repointed `london_open_0900` (`event_london_open_v1.py` → `tools/event_london_opening.py`)
  and the two `seed_hints` that named dead paths.
- `test_focus_map` failures were **stale fixtures**, not ordering. Fixing them exposed two real
  `focus_map.py` defects: a directory seed expanded `.retired/` code, and `enumerate(seeds)` promoted the
  alphabetical file order into the ranking (so a 12-slot cap listed docs/ and never a detector). Fixed:
  `.retired` is excluded, a directory seed is a **scope** (containment), and ranking is
  tier → hot-path code (`pipelines/`, `tools/`) → suffix → depth → path.


## Coverage map — the whole `TradingTools/miniend/scripts` area (measured 2026-11-16)

### What to call it

Three different things keep getting called "metadata". Use the precise word:

| Thing | Correct name | State |
|---|---|---|
| the shape of each artifact (fields, types, required) | **schema registry / data contract** | 8 schemas, `architecture/contracts/schemas/` |
| who produced it, when, with which config hash | **provenance / lineage** | 4 fields, in files + `section_findings` |
| which code files exist, who owns them, how big | **inventory / catalog** | `focus_map.py` on demand + `INSTRUCTIONS.md` |

So: "metadata" is a fair umbrella for the first two (data about data), but **mapping the scripts tree itself
is an inventory, not metadata** — and we should not build one (see "Do not map" below).

### Size of the area

| Area | py files | py lines | JSON |
|---|---:|---:|---:|
| `07-09am_open` | 42 | 9,023 | 11 |
| `09-10am_open` | 44 | 9,477 | 182 |
| `10-11am_open` | 20 | 7,064 | 68 |
| `11-12am_open` | 12 | 3,560 | 22 |
| `12-1pm_open` | 9 | 2,692 | 3 |
| `1-230pm_open` | 19 | 3,968 | 104 |
| `shared` (27) · `core` (3) · `orchestrator` (4) · `tools` (4) · `charttools` (7) · `tests` (7) | 52 | 10,536 | 4 |
| `30min_map_prototype` (11 py) + `Restructure 2.0` (2 py) | 13 | 3,195 | 4 |
| **total** | **212** | **49,150** | **404** |

Dead weight, excluded from all cataloguing: **`.retired/` 8 py / 3,124 lines** (6.4 % of the tree),
**prototype + restructure 2,874+321 lines**. Any inventory that counts those as live code is lying.

### Artifact coverage today

| | files |
|---|---:|
| JSON artifacts (excl. `.retired`) | 404 |
| covered by a section glob | **349 (86 %)** |
| uncovered | 55 (14 %) |
| └ already match a registered schema, just not in any glob | 0 — all envelope artifacts are now wired |
| └ genuinely need a new schema | ~35 singletons (Phase D) + `07-09am` (11 files) |

The 109 are almost entirely the `miniend.result/1.0` envelope under `event_data/normalized*/` — the schema
already exists and validates them; only the section map is missing a glob. **That is a config change, not
shape work**, and it is the cheapest coverage in the entire backlog.

### Phases (effort ordered by return, not by directory)

| # | Work | Files | New schemas | Effort |
|---|---|---:|---:|---|
| **A** ✅ | envelope artifacts wired via multi-location sections (`1-230pm/event_data/`, both `normalized_15s/`, `09-10am/normalized_15s/`) + `result_type` widened to an enum | +105 → **315/315** | 0 | done |
| **B** ✅ | `phase_1011` (17) + `start_of_hour_1011` (17 files x 3 rungs = 51) in `10-11am`, via per-location `schema_id` overrides | +34 → **349/349** | 2 | done |
| **C** ⏭ **NEXT** | `07-09am` findings (11 files, ~5 shapes) + `11-12am`'s 5 siblings | +16 → 94 % | 5-6 | ~4 h |
| **D** ⏸ **SKIPPED** | the ~35 singletons: aggregates, comparisons, chart payloads, `30min_map_prototype`, `charttools/templates` | +35 → 100 % | ~30 | **not worth it** — adopt only if something consumes one |

### Do not map

1. **The Python tree.** 49,150 lines will change faster than a catalog can be regenerated; `focus_map.py`
   already answers "what is near this file" on demand, and `INSTRUCTIONS.md` is the durable index.
2. **`.retired/` and the prototype** (≈6,600 lines). Dead code is not a contract surface — `focus_map`
   already refuses to expand it.
3. **Singleton analysis outputs** (phase D) unless something consumes them. One schema per one-off JSON is
   how a registry turns into documentation nobody reads. Adopt them only if a report or an agent starts
   depending on one.
4. **Four sections' remaining shapes were already done this way** — one family at a time, `note`/optional
   fields measured, never swept. Keep that rule: **a shape is adopted when it is consumed, not when it exists.**

### Verify

```bash
python architecture/tools/contract_status.py        # the coverage numbers above, live
python architecture/tools/validate_artifact.py --list
```

## Decisions (closed — do not re-open without a new measurement)

| Decision | Reason |
|---|---|
| **No Pydantic** | 0 imports, not a declared dependency, 33 shapes vs frozen scanners. Schemas give the same guarantee at the boundary |
| **No structured/JSON logging** | `getLogger` 0 vs `print(` 968; nothing reads a log file. Provenance + `core/parity.py` already answer "what ran" |
| **No third-party packages** | `content-addressable` is a 720 KB opaque `.pyd` (v0.1.3); `canonicaljson` *is* the 3 `json.dumps` kwargs we already use; `jcs` solves cross-language, which we do not have |
| **No artifact metadata layer** (#7) | user decision: local files are enough; `row_hash` already answers "what changed" |
| **No OpenAPI** | there is no analysis server — `charttools/serve.py` has 2 routes |
| **One hash per question** | `row_hash` = "same row?" (excludes `derived_at_utc` and itself) · `config_hash` = "same inputs?" · no `record_id` |
| **Schemas describe SHAPES, not sections** | 33 shapes across 6 sections; one schema per shape, shared when ≥2 sections consume it |
| **Migrate on touch** | never sweep a section that is not being changed |

## How to see the state

```bash
python architecture/tools/contract_status.py        # one screen; exit 1 = real inconsistency
python architecture/tools/validate_artifact.py --section 1-230pm
```

Tool manual: `architecture/contracts/CONTRACT_TOOLS.md` · field reference: `architecture/contracts/SCHEMA.md`
· how to add a shape: `architecture/contracts/SECTION_INTEGRATION.md` + `SECTION_BLUEPRINT.md`.
