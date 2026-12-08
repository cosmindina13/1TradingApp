# OWNER RULINGS — 2026-12-08

## R1. Fills anchor = **544 / $25,892.96 across 18 CSVs** (DECIDED)

Supersedes the plan's 504 / $22,374.36 (15-file scope).

Consequence: **every gate cell that hardcodes 504 or $22,374.36 is now stale** and must be
restated at 544 / $25,892.96 before it can be checked:

| Location | Current text | Must become |
|---|---|---|
| S1_FINAL G1 | `Σ per-date = 504 / $22,374.36 across 5 files` | `Σ per-date = 544 / $25,892.96 across 6 dates` |
| S1_FINAL G1 | `count(distinct fill_id)=504` | `=544` |
| S1_FINAL G1 | `all 15 CSVs have an 01_fill-sources.tsv row` | `all 18 CSVs ...` |
| MANIFEST | baseline 504 fills / $22,374.36 | 544 / $25,892.96 |

Per-date, measured (see fills-census.md): 07-27 111/$5,852.24 · 07-28 147/−$1,293.52 ·
07-29 131/$5,574.04 · 11-24 31/$4,325.04 · 11-25 84/$7,916.56 · **11-26 40/+$3,518.60**.

The 11-26 session is included because its 40 rows parse cleanly to 2026-11-26 and its P&L
is real. Note 07-28 is a **losing** day; the plan's 504 figure never showed it separately.

## R2. `tooling/pipeline/`, `tooling/tests/`, `tooling/docs/` are **NOT copy targets**

The plan is explicit by omission. In S1_FINAL section 2 every copy destination carries
its provenance and count:

    ├── shared/             # 41 files from scripts/shared/ (P9 inventory)
    ├── shared_features/    # 77 files from scripts/shared_features/ (P9 inventory)
    ├── charttools/         # 76 files from scripts/charttools/ (P9 inventory)
    ├── windows/            # 6 section-packages, VERBATIM (493 non-pyc — IN10)

but the next three are bare:

    ├── pipeline/
    ├── tests/
    └── docs/

**No source path. No file count. No inventory reference.** They are nodes to be BUILT
(their content is authored as part of the new build), not vendored from `scripts/`.

`scripts/docs/` (30 files) and `scripts/tests/` (6 files) exist on disk but the plan does
NOT claim them — so copying them in would be an unplanned scope addition. Do not.

`pipeline/` in particular: `scripts/` has no `pipeline/` directory at all. Nothing to copy.
The earlier suggestion that it might mean `scripts/orchestrator/` was speculation and is
**rejected** — the plan does not say so.

## R3. Copy in 2-file probes, not bulk

Owner instruction: verify a small sample fits before committing hundreds of files.
Any remaining verbatim copy is done as a 2-file probe, verified, then scaled only if clean.

## R4. Import root — **Option A (shim)**, decided 2026-12-08

Full reasoning: `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/DECISIONS-IMPORT-ROOT.md`

**Decision:** keep the plan's target tree; add `tooling/_bootstrap.py` as the single
owner of `sys.path` for the tooling root; declare the sibling packages by measurement
rather than by guessing the tree.

**Why safer:** Option B (reproduce the `scripts/` container shape) needs `core/` and
`_shared/` as siblings — nodes the plan does not list. A silently depends on a container
*shape* with no contract; the next reorganisation breaks 110 files again with no warning.
A states the dependency in one file and makes a missing package a loud ImportError.

**Measured dependency set** (grep over `TradingTools/miniend/scripts`):
`shared` 176 refs · `core` 22 · `shared_features` 15 · `_shared` 6. `charttools` is
declared in `SIBLING_PACKAGES` but not yet copied.

**Proven, not argued:** after the shim, `core.tool_registry` — the import that failed in
the probe — loads, as do 8/8 sampled real modules
(`shared.population`, `shared.spike_builder`, `shared.smc_events`, `core.store`,
`core.parity`, `core.flatten`, `_shared.payload_core`,
`shared_features.news_sentiment`).

### The consequence that must be faced, not buried

The plan says `windows/` are "VERBATIM". **They are not any more, and they cannot be.**
The 320 files already copied are byte-identical and **do not import**:

    build_0700_payload.py:36  sys.path.insert(0, parents[2])   -> tooling/windows/, not scripts/
    build_0700_payload.py:44  from _shared.payload_core import ...  -> no _shared/ under tooling/

`compileall` passes. sha256 passes. The import fails. **G4's verbatim gate must be
re-scoped in writing before it is run**, to mean *content preserved, import-root edits
declared*, or the windows excluded. Do not run G4 as literally written — it would either
fail confusingly or pass while the tree is dead.

### Still open after this decision

1. The 320 copied window files remain **copied but not wired**. They are not 110 proxies
   of the problem — they are instances of it.
2. `charttools` is declared but not copied (76 files); it too needs the shim.
3. A `IMPORT-ROOT.md` per vendored package, listing changed lines, so G4 stays auditable.
4. Bulk copy stays blocked until the above are done.
