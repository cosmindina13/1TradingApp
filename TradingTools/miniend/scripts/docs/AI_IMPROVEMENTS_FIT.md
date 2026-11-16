# AI Improvements — Fit Assessment for `miniend/scripts` (07:00–14:30 sections)

**Type:** decision aid (not a build order). Verdict per recommendation + one plan each.
**Scope:** `TradingTools/miniend/scripts`, the six sections `07-09am` → `1-230pm`. Nothing outside.
**Source:** `E:/1TradingApp/AI_Improvments.md` (8 recommendations).
**Date:** 2026-11-16 · instrument NQ · all times UTC.

> Read §1 first. Two of the eight are already half-built in this repo, in three different
> dialects, and that changes the answer for the rest.

---

## 0. Verdict table

| # | Recommendation | Fit | Verdict | The single reason |
|---|---|---|---|---|
| 1 | JSON Schema + contract-first | **YES, scoped** | do second | A contract (`miniend.result/1.0`) and a draft-07 schema already exist but are **orphaned**; `jsonschema` is already a declared dep |
| 2 | SemVer + migration path | **YES** | **do first** (cheapest) | Version strings exist but nothing upgrades them; one helper closes it |
| 3 | Deterministic IDs / content addressing | **PARTIAL** | do later, narrow | Only one real symptom (duplicate `pre_london_*_run1/run2` artifacts); no third-party dep needed |
| 4 | Provenance chain / structured logging | **PARTIAL** | provenance yes, logging no | Provenance exists in 3 incompatible dialects; JSON log files add no value to batch scripts |
| 5 | Self-documenting schemas | **YES** | bundle with #1 | Free once schemas are real; generator is ~20 lines |
| 6 | Typed everything (pydantic) | **NO, not now** | defer | `pydantic` is **not** a declared dependency; 6 sections on frozen scanners = churn for no measurement gain |
| 7 | Queryable metadata layer (DuckDB table) | **LATER** | payoff of #1+#4 | Impossible to keep honest until there is one write path |
| 8 | OpenAPI spec for a server | **N/A** | no | There is no server (Streamlit is a local app, not an API); nothing to describe |

**One-line answer:** adopt 1+2+5 as a single small change, take 4's provenance block (and only that),
take 3 only where duplicate artifacts already bite, and refuse 6/7/8 for now.

---

## 1. What already exists (measured, not remembered)

| Fact | Evidence |
|---|---|
| A versioned contract exists | `docs/RESULT_CONTRACT.md` (159 lines) → `miniend.result/1.0`, 9 required envelope fields, 5 coverage statuses |
| It is enforced by hand-written Python, not a schema | `contract_validator.py` (121 lines): `CONTRACT`, `REQUIRED`, `COVERAGE_STATUSES`, `NUMERIC_MEASUREMENT_KEYS` |
| A real JSON Schema exists but is **orphaned** | `Restructure 2.0/schemas/1-230pm_findings.schema.json` (86 lines, draft-07, `$id: miniend.findings/1-230pm/1.0`, requires `provenance`) — while `1-230pm_open/schemas/` holds only `.gitkeep` |
| `jsonschema` is already a dependency | `pyproject.toml:23` — `jsonschema>=4.23,<5.0` |
| `pydantic` is NOT a dependency | importable in the env, absent from `pyproject.toml` |
| Evidence already carries an informal version | `1-230pm_open/findings/2026-09-15_event_data.json` → `"schema": "miniend.event_data/1"` plus `window.expected_bars` / `observed_bars`, `half_open: true`, and a `provenance` block |
| Provenance exists in a second dialect | `09-10am_open/findings/spike_measurements_0910.json` → `population.provenance.query` (the literal SQL), `.table`, `.all_dates_in_table`, `.excluded_rollover` |
| One section has **no** `findings/` at all | `12-1pm_open` writes evidence to `reports/event_1200_events.json` (date-keyed) + `reports/event_1200_major_moves.json`; pairs declared in `12-1pm_open/run_section.py:44-48` |
| `--check` is real but bespoke per section | 6 sections, 5 distinct `check_consistency()` bodies; `1-230pm_open/run_section.py:261` asserts coverage whitelist + `COMPLETE ⇒ observed==expected`; `12-1pm_open/run_section.py:170` `_check_evidence()` is the most advanced (rejects coverage-only payloads, asserts one record per session) |
| There is **no single write choke point** | 131 `json.dump`/`json.dumps` call sites vs exactly **2** local helpers: `1-230pm_open/pipelines/build_event_data.py:219`, `10-11am_open/tools/shape_0950_1020.py:1044` |
| Sections are wildly unequal in maturity | `07-09am` 42 py files / 9,023 lines / 2 tests · `09-10am` 44 / 9,477 / 5 · `10-11am` 20 / 7,038 / 5 · `11-12am` 12 / 3,560 / 2 · `12-1pm` 8 / 2,549 / 1 · `1-230pm` 18 / 3,771 / 1 |
| Three agent instruction surfaces exist | `.hermes.md` (Hermes), `AGENTS.md` + `.opencode/team/{contract,README,WORKERS}.md` (opencode), `.dsh/skills` (DSH) |

**The load-bearing fact:** schema-first is cheap only where artifacts are written through one
function. We have 131 raw dumps. Any plan that ignores this becomes "edit 131 sites" and dies.

---

## 2. Your four questions

### 2.1 Do they fit *this* project?
Partly — and not because the advice is wrong, but because the advice is addressed to a
single-shape app. Ours is six sections, four folder layouts, five hand-written checkers, and a
frozen-scanner rule ("do not rewrite frozen scanner files", `docs/RESULT_CONTRACT.md:9`).
So the fit test is per-recommendation, and only 1, 2 and 5 clear it at full size.

### 2.2 Multiple organisation structures — do we have to unify them first?
**No, and you shouldn't.** Unifying six folder layouts is a bigger, riskier project than the
improvements themselves, and `docs/SECTION_TEMPLATE.md` already governs docs without touching
pipelines. The contract belongs **one level above** the sections:

```
scripts/shared/contract/        <- writer + version + validate helpers (>=2 consumers rule)
scripts/docs/schemas/           <- the schema registry (one file per SHAPE, not per section)
scripts/docs/SCHEMA.md          <- generated, never hand-edited
scripts/<section>/              <- keeps its own layout; gains a thin ADAPTER only
```

Each section keeps its own `findings/` vs `reports/` habit and gets an adapter that maps its
shapes into the shared schema. Apply this to sections you are **actively touching** first —
`1-230pm` and `12-1pm` — not to all six at once. Six half-adopted schemas is worse than two real ones.

### 2.3 Does this become a mini sub-system needing its own folder?
**Yes — one small folder, not eight.** The honest risk is real: eight improvements implemented
as eight concerns is how a project grows a second project inside itself. Rule to hold:

- **One** new folder: `scripts/shared/contract/` (~3 modules: `writer.py`, `version.py`, `validate.py`).
- **One** schema registry: `scripts/docs/schemas/*.schema.json`.
- **One** generator script producing `docs/SCHEMA.md`.
- New code enters `shared/` **only when ≥2 sections consume it**; otherwise it stays local.
- Nothing new under a section root except `adapter.py` (name it that, so it reads as glue, not architecture).

### 2.4 Hermes, opencode and DSH — one instruction set or three?
**One set, three one-line pointers.** The reason is mechanical: a *schema* is machine-readable,
so every agent reads the same file with a tool call and needs no prose rewrite. The prose that
would have to be triplicated is exactly the prose a schema replaces.

- Source of truth: `docs/schemas/*.schema.json` + `docs/SCHEMA.md` (generated) + `docs/RESULT_CONTRACT.md`.
- Glue per agent = **one short block** saying "evidence artifacts are validated by
  `scripts/shared/contract/validate.py` against `docs/schemas/`; run `<section>/run_section.py --check`".
  Locations: `.hermes.md` (Hermes), `AGENTS.md` (opencode **and** DSH), and nothing new in `.dsh/skills`.
- What must **not** be triplicated: field meanings, required fields, versioning rules — those live in the schema.
- Caveat measured today: Hermes does **not** read `AGENTS.md` (first-match context file wins,
  `.hermes.md` first), so the pointer has to exist in both `.hermes.md` and `AGENTS.md`. That is
  2 files, not 3 instruction sets.

---

## 3. Per-recommendation plans (measured, with acceptance gates)

Audit inputs: 6 sections fingerprinted = **33 distinct artifact shapes** (07-09am 9 · 09-10am 7 ·
10-11am 10 · 11-12am 5 · 12-1pm 1 · 1-230pm 1). **Zero** sections load a JSON Schema.
**Zero** evidence files carry a deterministic ID. `jsonschema` is used **once in the whole repo**
(`architecture/tools/validate_event_specs.py:12`), never in `miniend/scripts` despite being declared.

### 3.1 JSON Schema + contract-first — **YES, but not one-schema-per-section**

*State:* there is no schema the sections use. The only schema file anywhere,
`Restructure 2.0/schemas/1-230pm_findings.schema.json`, is never loaded — and `1-230pm_open/schemas/`
holds only `.gitkeep`.

*The trap:* the improvements file assumes one artifact type. We have **33 shapes**. "Write
`schemas/findings.schema.json`" is unbuildable here.

*Plan (schemas describe SHAPES, not sections):*
1. `docs/schemas/event_data.schema.json` — the per-session record (1-230pm and 09-10am are already
   exactly one shape each; their keys map onto it).
2. `docs/schemas/aggregate_study.schema.json` — the cross-session study record (population +
   counts + denominators), which is what most of 07-09am/10-11am/11-12am actually emit.
3. `docs/schemas/result_envelope.schema.json` — formalises the existing `miniend.result/1.0`
   envelope in `docs/RESULT_CONTRACT.md` so the hand-written `contract_validator.py` can be
   cross-checked against it.
4. Validate with `jsonschema` (already a dep) inside each section's `--check`, via one shared call.

*Acceptance:*
```
python 1-230pm_open/run_section.py --check                 # exit 0
# then delete one required field from a copy of an evidence file:
python -m shared.contract.validate <path>                  # exit 1, error names the missing field
```

### 3.2 SemVer + migration — **YES. Do this FIRST; it is the cheapest.**

*State:* version keys exist but in **four dialects and two types**: `schema:"miniend.start_of_hour/1.0"`,
`schema:"miniend.pre_london/1.0"`, `version:"1.0"`, nested `volume_scanner.schema_version=1`, and
10-11am uses `schema_version:"1.0"` (string) in some files and `schema_version:1` (integer) in
others. `11-12am` and `12-1pm` have **no** version key at all. Nothing upgrades anything.

*Plan:* `shared/contract/version.py` — `CONTRACT_VERSION`, `read_version(payload)` (probes the four
legacy keys), `load_artifact(path)` that upgrades in memory and **never rewrites the source file**.
This is ~40 lines and it is what makes #1 safe to ship incrementally.

*Acceptance:* unit test feeding a synthetic v0 payload → `load_artifact()` returns a current-shape
dict → validates against the schema → source file bytes unchanged (assert md5 before/after).

### 3.3 Deterministic IDs / content addressing — **PARTIAL. Reuse what exists; add nothing.**

*State (this is the surprise):* content addressing **already exists**, twice, and only for DB rows:
`core/store.py:381-385` computes `row_hash = sha256(_canonical_json(row))` (canonical = `sort_keys` +
compact, `core/store.py:366`), applied at `write_row:430`, consumed by `core/parity.py:349` and
`store_adapter.py:131` (12-1pm only). Separately `build_event_data.py:225-244 config_hash()[:16]`
feeds `provenance()` at 5 sites. What does **not** exist: any artifact-level ID, and not one
`event_id` field in any of the 33 shapes.

*Plan:* do **not** install `content-addressable` / `jcs` / `canonicaljson` (none are installed, all
new deps, and `core/store.py:366` already does the job). Add one `record_id` at artifact level,
computed from the identity fields, only for artifacts that actually duplicate — the live symptom is
`07-09am_open/findings/pre_london_2026-08-10_run1.json` + `run2.json`, i.e. re-runs producing
indistinguishable siblings.

*Acceptance:* run the same stage twice → identical `record_id` set; `--check` asserts
"same inputs ⇒ same IDs" and fails if two artifacts share an ID but differ in content.

### 3.4 Provenance chain — **YES, provenance only. Structured logging: NO.**

*State:* the provenance **columns already exist in the DB**: `section_findings` has
`source_tool, tool_version, config_hash, derived_at_utc` (34 rows, verified via `DESCRIBE`). In the
JSON files it is ad-hoc and inconsistent: `09-10am` uses `population.provenance.query` (the literal
SQL), `1-230pm` uses a `provenance` block, `07-09am` uses `source{tool,session_date,exit_code}`,
`11-12am` uses `tool`/`generated_from`/`source`+`config`. No section carries a config hash *and*
`derived_at` in the file itself.

*Plan:* one block, one vocabulary — reuse the four **existing DB column names verbatim**
(`source_tool`, `tool_version`, `config_hash`, `derived_at_utc`) plus `schema_version`, emitted by
the shared writer. Any file/DB disagreement becomes a test failure.

*Rejected:* `provtrail` / `dataprov` / `prov` (new third-party deps, unvetted, and this repo's data
passes a retention boundary — see `AGENTS.md`), and JSON-formatted logging (`getLogger` = **0**,
`import logging` = **0**, `print(` = **968** across the six sections; nothing consumes a log file,
so JSON logs would be plumbing with no reader). The provenance block *is* the audit trail that matters.

*Acceptance:* every 1-230pm evidence JSON has all 5 provenance keys; a test asserts they equal the
`section_findings` row for the same `(section_id, tool, session_date)`.

### 3.5 Self-documenting schemas — **YES, bundle with 3.1 (~1 h)**

Every schema field gets `description`; one ~20-line script generates `docs/SCHEMA.md`. Free once
3.1 exists. This is also the piece that replaces prose for the agents (§2.4).

### 3.6 Typed everything (Pydantic) — **NO. Defer.**

`pydantic`/`BaseModel` = **0 hits repo-wide** and it is **not** in `pyproject.toml`. The 10
`@dataclass` sites are math value objects (`structure.py:23,39,53`, `event_phase.py:42,74`,
`anchors.py:42`, `trend.py:30`, `zigzag.py:50`, …), not evidence records. Modelling 33 shapes × 6
sections against frozen scanners is the most expensive item on the list for the least measurement
gain. Compromise: dataclasses **only inside** the new `shared/contract/` envelope.

### 3.7 Queryable metadata layer — **YES, but it is an ALTER, not a new table**

*State:* `global_processed.duckdb` has 11 tables including **`section_findings` (34 rows)** with
`section_id, tool, session_date, payload, source_tool, tool_version, config_hash, derived_at_utc`.
It already answers most of "what do we have?" — it is missing only `artifact_path`, `content_hash`,
`byte_size`, `schema_version`, `row_count`.

*Plan:* add those 5 columns (or a sibling `artifacts` table if we don't want to widen a payload
table), populate them in the shared writer. **Sequence it after 3.1/3.4** — a registry of
unvalidated artifacts is a faster wrong answer.

*Acceptance:* `SELECT section_id, schema_version, derived_at_utc FROM section_findings WHERE session_date = DATE '2026-09-15'`
returns rows, and the row count equals the number of evidence files for that date on disk.

### 3.8 OpenAPI — **NO now; the target is smaller than the file implies**

There *is* a server, just not an analysis one: `charttools/serve.py:40-45` = Starlette + uvicorn on
port 8765 with exactly **2 routes** (`GET /`, `POST /api/state`, `StaticFiles` mount — a `file://`
ESM workaround). Two routes need a README paragraph, not a spec. Revisit only if the chart service
grows past ~5 routes or another agent starts calling it.

---

## 4. Sequencing

### Phase 0 — un-hide the contract (30 min, blocks everything else)

**Measured blocker:** `.gitignore:53` = `TradingTools/miniend/**/*.json`. `git check-ignore -v`
confirms **both** `Restructure 2.0/schemas/1-230pm_findings.schema.json` and `docs/MANIFEST.json` are
ignored and `git ls-files` confirms **neither is tracked**. So today's only schema does not survive a
fresh clone — and no agent, on any machine, can read the contract. Generated evidence JSON *should*
stay ignored (it is output); the schema must not.

Add narrow negations only (do not un-ignore evidence wholesale):
```
!TradingTools/miniend/scripts/docs/schemas/*.json
!TradingTools/miniend/scripts/docs/MANIFEST.json
```
Gate: `git check-ignore -v docs/schemas/event_data.schema.json` returns nothing.

### Phase 1 — one shape, end to end (~1 day)

`shared/contract/{version,writer,validate}.py` (3 small modules) · `docs/schemas/event_data.schema.json`
· `docs/SCHEMA.md` generator · wire `jsonschema` into `1-230pm_open/run_section.py --check`
(the section already emits one shape with a `schema` key and a `provenance` block — least resistance).
Gate: `--check` exit 0 on a good artifact, exit 1 naming the field on a broken one, and the section's
existing tests still pass.

### Phase 2 — the two sections that are actually moving (~1 day)

`12-1pm` first: its `_check_evidence()` (`run_section.py:170-228`) is the **strictest** checker in the
six — it is the only one that rejects a coverage-only payload dressed up as evidence — so its rules
convert to schema almost verbatim. Then `09-10am` (one shape, 5 tests).
`1-230pm` and `09-10am` both already emit date-keyed/one-shape evidence, so their adapters are thin.

### Phase 3 — optional, only if Phase 1/2 held (~half day)

Artifact-level `record_id` (§3.3) + the 5 metadata columns on `section_findings` (§3.7).

### Explicitly NOT sequenced

Mass migration of `07-09am` (9 shapes, 9,023 lines), `10-11am` (10 shapes, 7,038), `11-12am`
(5 shapes, 3,560). **Migrate on touch, never in a sweep.** 27 of the 33 shapes live there and
nothing is currently being built against them.

---

## 5. Do-not-do

1. Don't install `content-addressable`, `jcs`, `canonicaljson`, `provtrail`, `dataprov`, `prov`, or GATE — `core/store.py:366-385` already does sha256-over-canonical-JSON, and every one of these is an unvetted third-party dep on a repo whose data crosses a retention boundary.
2. Don't write 33 schemas. Two shapes + the envelope cover the work in flight.
3. Don't add Pydantic across the sections (§3.6).
4. Don't add JSON logging — 968 prints, zero readers (§3.4).
5. Don't rewrite frozen scanner files to conform to a schema. Adapters map, they don't migrate.
6. Don't un-ignore `miniend/**/*.json` wholesale; negate the schema paths only.
7. Don't unify the six folder layouts (§2.2). That is a bigger project than the improvements and it buys nothing the adapter doesn't.

---

## 6. Found in passing — cheap fixes, not part of the eight

These surfaced during the agent-surface audit and they directly affect whether any implementation is
visible to all three agents:

| Finding | Evidence | Cost |
|---|---|---|
| The only schema + `MANIFEST.json` are **git-ignored and untracked** | `.gitignore:53`, `git check-ignore -v` | Phase 0 |
| **Nothing** references a contract artifact: `RESULT_CONTRACT.md`, `SECTION_TEMPLATE.md` and the schema are discovered by **no** agent automatically | audit A3 (0 references across all instruction files) | 1 block per agent |
| Rule duplication is severe — the data-retention rule appears **19 times** across 4 files, the PRE-FLIGHT gate **17 times** | `docs/_audit/A3_agent_surfaces.md` | shrinks with §2.4 |
| **DSH has no project/contract surface at all** — it reads root `AGENTS.md` only (84 lines) + `.dsh/skills` (2 generic skills) | A3 | covered by §2.4 pointer |
| `opencode.json` sets `permission` on agents where the config schema (`Config.AgentEncoded`, `additionalProperties:false`) expects **`permissions`** — the supervisor's task allow may be silently ignored | A3 | verify before trusting dispatch |
| `pulse` is referenced in 3 files but exists in no `opencode.json` agent; `crouton` is an agent with no `WORKERS.md` row; `@mention` asserted in `.hermes.md:97`, denied in `contract.md:47` | A3 | 10 min |

---

## 7. Verification log

**Measured directly by the coordinator** (file reads / commands, this session):
`pyproject.toml:23` (jsonschema declared) · `docs/RESULT_CONTRACT.md` (159 lines) ·
`contract_validator.py` (121 lines) · `Restructure 2.0/schemas/1-230pm_findings.schema.json` (86 lines) ·
`1-230pm_open/schemas/` = `.gitkeep` only · `1-230pm_open/findings/2026-09-15_event_data.json` keys ·
`09-10am_open/findings/spike_measurements_0910.json` keys · `12-1pm_open/reports/event_1200_events.json`
= date-keyed · `1-230pm_open/run_section.py:261-306` (`check_consistency`) ·
`12-1pm_open/run_section.py:170-228` (`_check_evidence`) · section file/line counts · `.gitignore:53`
+ `git check-ignore`/`git ls-files` (schema & MANIFEST **ignored, untracked**) ·
`DESCRIBE section_findings` (8 columns, 34 rows) · `SHOW TABLES` on `global_processed.duckdb` (11 tables).

**Measured by Hermes subagents** (reports on disk: `docs/_audit/A2_infrastructure.md` 16,560 B,
`docs/_audit/A3_agent_surfaces.md` 16,761 B): the 33-shape fingerprint, the 130 raw
`json.dump`/`json.dumps` sites across 57 files (27 `json.dump(` + 103 `json.dumps(`), `getLogger`=0 vs
`print(`=968, pydantic=0, `jsonschema` used once outside scope
(`architecture/tools/validate_event_specs.py:12`), `core/store.py:381-385` row hashing, and
`charttools/serve.py:40-45` Starlette.

**Not verified / limits of this document:**
- The A1 report file was **not written** (that subagent hit its iteration cap at the write step). Its
  findings are folded into §3 above; `1-230pm` was only partially fingerprinted by it — the
  coordinator's own reads cover that section instead.
- The 3 opencode workers failed on the Zen free-tier quota (`FreeUsageLimitError`, account-wide); the
  3 Hermes subagents replaced them. Everything above rests on the two reports on disk plus direct reads.
- No code was changed by this assessment. Nothing here has been executed against a live section yet;
  the acceptance commands are proposals, not receipts.

---

## 8. Pilot result — built and run at the root (2026-11-16)

Not a proposal any more: the schema-first layer was built at `E:/1TradingApp/` and **executed**
against the 17 real `1-230pm` artifacts.

| Artifact | Size |
|---|---|
| `architecture/contracts/schemas/event_data.schema.json` | 6,125 B — derived from `set.intersection` of the 17 real files (19 common keys), `description` on every field, `additionalProperties:false` on `provenance`/`window` |
| `architecture/tools/validate_artifact.py` | 3,700 B — `jsonschema` Draft202012 + a `semantic_errors()` pass for rules schema cannot express |
| `architecture/contracts/SECTION_INTEGRATION.md` | 6,485 B — the one-section-at-a-time template |

**Receipts (real command output):**
- `python 1-230pm_open/run_section.py --check` → **exit 0**, "[check] OK — reports match evidence"
- `python architecture/tools/validate_artifact.py --section 1-230pm` → **17/17 valid**, exit 0
- mutation study, 8 injected defects → **7 caught**, 1 miss (`observed_bars 85 of 90`), which is
  precisely the class today's `--check` already asserts (`run_section.py:271-274`,
  "COMPLETE but {observed}/{expected} bars"). The two layers are **complementary, not redundant**.

Caught by the new layer but invisible to today's gate: rate missing `denominator` (a published rate
with no population) · `time_basis: "ET"` · truncated `config_hash` · unpadded `session_date` ·
`count > denominator` · a `provenance` key typo (`sourceTool`) · missing `generated_at_utc`.

Git state: the schema + validator + template are **untracked and NOT ignored**
(`git check-ignore` returns nothing) — the opposite of the existing schema at
`TradingTools/miniend/scripts/Restructure 2.0/schemas/`, which `.gitignore:53` hides.

---

## 9. How much of this already exists? (measured coverage)

Denominator: **388 JSON artifacts** across the six sections
(07-09am 11 · 09-10am 182 · 10-11am 68 · 11-12am 22 · 12-1pm 2 · 1-230pm 103).

| Implementation | Variation already in the project | Measured | Est. done | What is genuinely missing |
|---|---|---|---|---|
| **4 Provenance** | **Strongest.** DB columns already named right; 4 JSON dialects in use | `section_findings` has `source_tool,tool_version,config_hash,derived_at_utc` (34 rows) · 300/388 artifacts carry a provenance-ish key | **~70 %** | one vocabulary; `config_hash`+`derived_at` **inside** the file (only 1-230pm does) |
| **7 Metadata layer** | **Almost there.** A queryable table already exists | `global_processed.duckdb` 11 tables incl. `section_findings`, `window_catalog`, `sessions` | **~65 %** | 5 columns: `artifact_path, content_hash, byte_size, schema_version, row_count` |
| **1 Schema + contract** | Contract institutionalised; **schema file written but orphaned and git-ignored** | `RESULT_CONTRACT.md` 159 lines · `contract_validator.py` 121 lines · 1 draft-07 schema, never loaded | **~40 %** | wiring: `jsonschema` (already a dep) actually called by `--check`. **0/388 artifacts validated** |
| **3 Deterministic IDs** | **Hard part done** — canonical hashing exists and is used | `core/store.py:381-385` `sha256(_canonical_json)` → `write_row:430` → `parity.py:349`, `store_adapter.py:131`; `config_hash()` at 5 sites | **~55 %** | artifact-level id (0/388); no new package needed |
| **2 SemVer + migration** | Version **strings** everywhere, path nowhere | 301/388 artifacts carry a version key, in **4 dialects / 2 types**; 11-12am 0/22 versioned | **~30 %** | `load_artifact()` upgrading in memory; a bump rule |
| **5 Self-documenting schemas** | Field meanings exist as **prose**, and as `description`s in the dead schema | `RESULT_CONTRACT.md` field rules; the orphaned schema has `description` per field | **~30 %** | a live schema + `docs/SCHEMA.md` generator |
| **6 Typed models** | Only math value objects, not evidence | `pydantic` imports **0**; `@dataclass` **10** (structure/event_phase/anchors/trend/zigzag) | **~10 %** | nothing recommended (deliberately declined) |
| **8 OpenAPI** | A 2-route chart server, no spec | `charttools/serve.py:40-45` Starlette+uvicorn, port 8765 | **~0 %** | nothing recommended (deliberately declined) |

**Headline:** 6 of the 8 already exist in some form · **3 are past 50 %** · **0 are complete** ·
**2 are net-new mechanisms** (the *validated* gate, artifact-level ids) · **2 are non-starters**
(pydantic everywhere, OpenAPI).

**The sharpest single number:** 301 of 388 artifacts (77.6 %) carry a version string, and **0 of 388
are checked against a schema**. The versions are decorative until the gate exists — which is why
#1+#2 come before the rest, and why the pilot (§8) was built first.

---

## 10. The "trinity": IDs + Provenance + Self-documenting Schemas — build order and the one to refuse

The source file presents #3 (deterministic IDs), #4 (provenance + structured logging) and #5
(self-documenting schemas) as three features that happen to reinforce each other. **That framing is
what would make this expensive.** Here they are one mechanism, not three, and two thirds of it
already exists.

### 10.1 What is actually already wired

| Piece | Reality in the repo | Verdict |
|---|---|---|
| Deterministic ID | `core/store.py:381-385` `row_hash(table,row)` = `sha256(_canonical_json({table,row}))` **excluding `derived_at_utc`** — "so re-runs are stable". Called on **every** write (`store.py:430`). | **built, and correct** |
| Provenance | 4 columns (`source_tool, tool_version, config_hash, derived_at_utc`) + `core/parity.py --all` → **PARITY OK 34/34** (run 2026-11-16) | **built and in use** |
| Self-documenting schema | field meaning exists as prose only; the one schema file is orphaned and git-ignored | **missing — and it is the keystone** |
| Structured logging | `getLogger` = 0, `import logging` = 0, `print(` = 968 | **refuse** |

### 10.2 The ID has no consumer — that is the real defect, not the design

`write_row()` returns the digest (`store.py:434`) but **no column stores it** (`DESCRIBE
section_findings` = 8 columns, no `row_hash`/`content_hash`) and `core/parity.py` never calls it.
So today we pay the cost of computing an ID on every write and receive **none** of the benefit:
nothing can ask "which rows changed between runs?".

Two honest options: persist it (1 column + one query) or delete the call. **Persist** — it is already
computed, so the marginal cost is ~1 h and the benefit is exactly what the file promises: diffing
without payload comparison, plus dedupe of `pre_london_*_run1/run2` twins.

### 10.3 Where the file's advice is subtly wrong for this repo

> file: `row_id = hash(content_json)`

Content-inclusive hashing makes the ID **change on any cosmetic edit** (a new warning, a reordered
key, a timestamp) — the "false positives from timestamps or ordering" the file claims IDs *solve*.
The repo already does it right: `derived_at_utc` is excluded **because provenance carries it
separately**. That is the actual complementarity — *provenance holds the when/how, the ID holds the
what* — and it is already implemented. Do not "upgrade" it to a naive content hash.

### 10.4 The order the file gives is wrong for us

File order: IDs → logging/provenance → schemas. Correct order here:

```
schema (§3.1)  declares which fields are IDENTITY vs MEASUREMENT
    ↓
ID (§3.3)      hashes only the identity fields -> stable across measurement changes
    ↓
provenance     records the config_hash that produced the measurements  (exists)
```

Identity hashing only works if something *declares* identity. Without the schema you are guessing
which fields are stable, and you get an ID that means nothing once a threshold changes. **Schema
first is not a preference, it is a dependency.**

### 10.5 Cost of the corrected version

| Step | Cost | Return |
|---|---|---|
| schema + `description` + `docs/SCHEMA.md` (#1/#5) | ~4 h (pilot done: 17/17 valid, 7/8 defects caught) | gate + agents can tell the three hashes apart |
| persist `row_hash` + metadata columns (#3/#7) | ~2 h | "what changed since the last run" as a query |
| provenance vocabulary unify (#4) | ~3 h | file and DB agree on 4 names |
| JSON logging (#4b) | **0** | **refused** — 968 prints, no reader; provenance + parity already answer "what ran" |

**~9 h total, of which ~5 h is finishing work already 70 % built.**

### 10.6 Verdict

- **As three separate systems: too complex — refuse.** That is how a project grows a second project inside itself.
- **As one mechanism in the order above: yes, build it**, and it is *cheaper than not building it*, because `row_hash` is already computed on every write and thrown away.
- **Structured logging: refuse outright.** It is the only one of the three with no consumer and no existing partial.
- **The complexity risk is not implementation, it is ambiguity** — three hashes (`row_hash`, `config_hash`, a new `record_id`) with no schema saying which answers which question. One hash per question, named in the schema, is the whole discipline:

| question | hash | status |
|---|---|---|
| "is this the same row?" | `row_hash` | exists, unpersisted |
| "same inputs?" | `config_hash` | exists, in files + DB |
| "same artifact?" | `record_id` | only if §10.2's persist path needs it — otherwise skip |

---

## 11. The proposed packages — install verdict (sources read, not pitches)

Method: `pip install --dry-run` (all 9 resolve) → `pip download --no-deps` → unpack the wheel and read
the code. Dates/authors from PyPI JSON, 2026-11-16.

| Package | What is actually in the wheel | Verdict |
|---|---|---|
| **content-addressable 0.1.3** | `__init__.py` is **4 lines** (`from .content_addressable import *`) in front of a **720 KB opaque `content_addressable.pyd`** — a cp39-abi3 compiled binary with no source. 5 releases, first in Oct 2026, one author. | **REFUSE.** Unauditable native blob, pre-alpha version, on a repo whose data crosses a retention boundary. It replaces six lines we already wrote. |
| **jcs 0.3.0** | Real RFC 8785 implementation (696 lines: ES6 number formatting, string escaping). 4 releases, Nov 2026. | **NOT NEEDED.** Buys hash equality *across languages*. We hash inside one Python process. |
| **canonicaljson 2.0.0** | 116 lines whose core is `json.dumps(obj, ensure_ascii=False, separators=(",",":"), sort_keys=True)`. | **REFUSE — it is our own function.** `core/store.py:366-367` is the same thing, and ours is *more* permissive (`default=str` handles datetimes; canonicaljson raises `TypeError`). |
| **provtrail 0.2.4** | 0.2.x, hash-chained JSONL ledger, no runtime deps (+`mcp` extra). | **NOT YET — the only one with a job we lack** (tamper-evidence). But it is a 4th place to look, and provenance columns + `parity 34/34` already answer "what ran". Revisit only if tamper-evidence becomes a requirement. |
| **dataprov 3.4.0** | W3C PROV chain library, 4 releases, Oct 2026. | **NO.** Four columns already hold what we need; a PROV graph is a publishing format we don't publish. |
| **prov 3.3.0** | Mature (33 releases) W3C PROV for RDF; `rdflib`/`lxml`/`networkx` for the useful extras. | **NO.** An RDF toolkit to store four fields. |
| **fastmcp / pydantic-ai / openai-agents** | Schema *generation for LLM tool interfaces*. `fastmcp` resolves to `fastmcp-slim 4.2.0` + starlette. | **NO — different problem domain.** They describe tools an LLM may call; we validate data artifacts. |
| **jsonschema 4.x** | Declared at `pyproject.toml:23` since before this work. | **USE IT — 0 imports in `miniend/scripts`.** The only "install" decision here is already made; the failure was never importing it. |

### Are they better than what we have?

- **Canonicalization/ID: no.** Two of the three (`canonicaljson`, and implicitly the 6-line job
  `content-addressable` does) are the function already at `core/store.py:366`. `jcs` is genuinely
  better *at a problem we do not have* (cross-language stability).
- **Provenance: no.** Four columns in `section_findings` + a passing parity gate beat any ledger
  library, because the data is already where we query it.
- **Schema tooling: wrong layer.** FastMCP/Pydantic-AI generate schemas for *tool calls*, not for
  *artifacts on disk*. `jsonschema` is the correct layer and was already declared.
- **The one package worth installing is already installed.** That is the whole finding.

### Side note on the doc's refactor instruction

The file tells the agent to *"run `sort_keys=True` on all `json.dump` calls"* — in this repo that is a
**131-site** edit. The plan's `contract_writer` (§3.1) achieves the same guarantee at **one** choke
point, and stamps provenance while it is there. One function beats a 131-site sweep.
