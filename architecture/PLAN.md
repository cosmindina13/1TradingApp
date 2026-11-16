# PLAN — artifact contract layer (what is left)

**Status 2026-11-16:** tool layer **complete**. Registry, validator, writer, version reader, generated
docs, health check, and the `contracts.toml` section map all exist and are tested. Adoption is **2 of 6**
sections. Nothing here needs a new tool — only per-section work.

## Next session — two open items, agreed 2026-11-16

**1. Section adoption.** `09-10am` first, then `11-12am`, `10-11am`, `07-09am`. One shape at a time, on
touch, never swept. Details below.

**2. The 6 pre-existing navigation test failures.** Not caused by the contract layer; diagnosed below and
blocking a green `pytest -q`. One of them needs a fact only you have (`event_measurer`: retired or moved?).

Nothing else is open. The tool layer is complete and all contract gates are green.

## Remaining work

| Section | Shapes | What it needs |
|---|---|---|
| `09-10am` | 7 | **start here.** One schema for its `event_data/normalized/**` family, then a `contracts.toml` entry; mark the other 6 shapes `unvalidated` explicitly in the schema `description` |
| `11-12am` | 5 | none versioned today; schemas from scratch, `findings/` layout differs (per-event folders) |
| `10-11am` | 10 | **fix the producer first**: it omits the trailing `"\n"`, so 18 files differ from the writer by 1 byte |
| `07-09am` | 9 | largest (9,023 lines); migrate on touch only |

**Never sweep.** 24 of the 33 shapes live in these four sections; adopt one shape at a time, when the
section is already being changed for another reason.

## Known defects (measured, not fixed)

1. ✅ **FIXED 2026-11-16** — `event_data/manifest.json` now carries `miniend.manifest/1` with its own
   `manifest.schema.json` (4 required keys, `additionalProperties: false`), the producer validates on
   write, and `run_section.py --check` calls `validate_manifest()` so it can never drift again.
2. `10-11am`'s producer omits the trailing newline (see above).
3. `12-1pm` rows all share one `config_hash` (`44136fa355b3678a`, an empty config) — that section passes
   no config to the store, so `config_hash` cannot discriminate its changes. `row_hash` still does.
4. `.hermes.md` (`.gitignore:62`) and `.hermes/skills/**` (`.gitignore:76`) are **git-ignored**: two of
   the four agent-pointer surfaces do not survive a fresh clone. Decide whether to un-ignore them.

## Pre-existing failures NOT caused by this work (diagnosed, not fixed)

`pytest architecture/tests` is red on **6** navigation-layer tests. They predate the contract layer and
are **not** to be fixed by inventing paths:

| Test | Cause | Needed decision |
|---|---|---|
| `test_navigation_references` (2) | `.clinerules/project-structure.md` does not exist; `.clinerules/` holds `soul.md` + `.agents/skills/project-structure/` | create the compatibility pointer, or retire the expectation |
| `test_navigation_defaults` (1) | `nav.py --section daily-events` exits 2: `event_measurer` resource points at `TradingTools/miniend/scripts/event_measurer.py`, which does not exist | is `event_measurer` retired, or was it moved? Update `architecture/config/data-sources.json` accordingly — do not guess |
| `test_focus_map` (3) | they read `architecture/runtime/ai/focus/*.md`, which the test expects to have been generated first | test-ordering/state; generate in-fixture or seed the file |

These block a green `pytest -q`, not the contract layer. Contract gates are separate and green.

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
