# SECTION BLUEPRINT - miniend intraday section

**Reference section:** `TradingTools/miniend/scripts/09-10am_open/` (v2, post-`12dbc88`), measured 2026-11-05T20:5x UTC.
**Purpose:** the PORT CONTRACT - what to copy, what to change, what to leave alone when building `10-11am_open` / `11-12am_open`.
**Canonical folder map stays** `TradingTools/miniend/scripts/docs/SECTION_FILE_STRUCTURE.md` (section 1 = section-owns-a-QUESTION, section 4 = hard-boundary table, section 9 = adding-something checklist); this file never overrides it.

---

## Layout contract

Every section owns one QUESTION; every number it publishes is either produced here or imported. The tree below is the measured `09-10am_open` skeleton and is the shape a port targets.

```
09-10am_open/
  run_section.py            STAGES + RENDERERS maps, the check, the exit codes
  tools/                    8 detectors/analyzers (nt/ exists and is EMPTY)
  pipelines/                build_event_data.py, volume_context.py, outcomes.py, build_context_buffer.py  (4)
  renderers/                compose_report.py + compose_outcomes.py  (2)
  render_parts/
    report_parts_v2/        __init__.py, c1_scope.py .. c8_rules.py, common.py  (the prose)
    report_parts/           EMPTY - v1 leftover, do not revive
  chart/                    build_0910_chart.py, build_section_chart.py, render_report_html.py, report_parser.py, _prev/
  findings/                 17 x <day>_event_data.json + aggregate_event_data.json + outcomes_0910.json
  event_data/
    manifest.json           keys: schema | sessions | generated_at_utc | modules
    normalized/<module>/<day>.json   9 module dirs
    normalized_15s/<day>.json
    reports/09-10am.md
  reports/                  09-10am.md, 09-10am_outcomes.md, 09-10am.html (ENTRY page),
                            09-10am_chart.html (chart-only), 09-10am_outcomes.html   OUTPUT ONLY
  docs/                     INVENTORY.md, FEATURE_MATRIX.md, V2_DESIGN.md, DATA_CONTRACT.md, ...
  tests/                    5 files, 31 tests
  .retired/                 9 timestamped v1 detectors
```

| directory | may contain (measured) | must NEVER contain |
|---|---|---|
| `run_section.py` | `STAGES` / `RENDERERS` / `PER_SESSION_RENDERERS` maps, arg parsing, the consistency check | measurement math, a detector body, report prose |
| `tools/` | detectors and structure analyzers: `consumption_0910.py`, `event_0900_0910_patterns.py`, `event_0915_1000_patterns.py`, `event_0919_drop_scanner.py`, `event_box_pattern_scanner.py`, `event_london_opening.py`, `legs.py`, `phase_decompose.py` | prose, chapter text, anything that writes into `reports/` |
| `pipelines/` | stages that WRITE evidence: `build_event_data.py`, `volume_context.py`, `outcomes.py`, `build_context_buffer.py` | prose, chapter text, chart drawing code |
| `renderers/` | `compose_report.py` (the 8-chapter markdown) + `compose_outcomes.py` (the 5-block outcomes companion) (2 renderers) - reads evidence only, calls parts, returns the markdown | SQL, DuckDB access, re-derivation of a number, thresholds |
| `render_parts/report_parts_v2/` | `c1_scope.py` .. `c8_rules.py` + `common.py` + `__init__.py` | SQL, DB handles, new thresholds, numbers computed inline instead of read |
| `chart/` | chart SOURCE + the entry-page renderer: `build_0910_chart.py`, `build_section_chart.py`, `render_report_html.py` (the `report_html` renderer), `report_parser.py`, `README_HOW_TO_EDIT.md`, `_prev/` | a hand-edited `.html` treated as source; recomputation of report numbers |
| `findings/` | evidence only: `<day>_event_data.json`, `aggregate_event_data.json`, `outcomes_0910.json` | projections, prose, hand edits, anything regenerated from `reports/` |
| `reports/` | the five projections: `09-10am.md`, `09-10am_outcomes.md`, `09-10am.html` (the rendered ENTRY page, 8 + 5 chapters), `09-10am_chart.html` (the preserved chart-only page), `09-10am_outcomes.html` | source code, scripts, notes, hand edits (regenerated every run) |
| `event_data/` | stage output: `manifest.json`, `normalized/` (9 module dirs), `normalized_15s/`, `context_buffer.json`, `context_diagnostics.json`, `reports/09-10am.md` | hand edits; treating it as the origin of a number (it is a projection too) |
| `docs/` | contracts: `INVENTORY.md`, `FEATURE_MATRIX.md`, `V2_DESIGN.md`, `DATA_CONTRACT.md`, `LIST_OF_TOOLS.md`, `BOX_FLAG_VARIANTS.md`, `GAP_ANALYSIS_vs_07-09am.md`, `V2_MIGRATION_PLAN.md` | generated reports, run logs, scratch output |
| `tests/` | `test_all_available_days.py`, `test_analyzer_regressions.py`, `test_build_event_data.py`, `test_outcomes.py`, `test_run_section_cli.py` (5 files, 31 tests) | tests that write into the section's `reports/`, `findings/`, `event_data/` |
| `.retired/` | timestamped v1 files, e.g. `.retired/20260930_153617_*.py` | imports from live code, anything still on the default chain |

**Never table** (cross-cutting; the hard-boundary table in `SECTION_FILE_STRUCTURE.md` section 4 is canonical):

| never | because | enforced by |
|---|---|---|
| write a report from `tools/` or `pipelines/` | reports are projections of evidence; only `RENDERERS` may emit prose | `run_section.py --check` |
| hand-edit `reports/09-10am.md` or `.html` | both are regenerated every run and mirrored into `event_data/reports/` | freshness/staleness guard |
| compute a rate in a chapter without its count and denominator | this was duplication D1 - four coverage statements with different denominators | V2_DESIGN section 1, section 4 |
| import a measurement that `shared/` already owns | section keeps WHAT/WHEN, `shared/` keeps HOW | V2_DESIGN section 8 |
| keep a live `.py` at the section root | 10-11am's root scanners are exactly the anti-pattern this layout removes | recon section A, section F |
| revive `render_parts/report_parts/` (v1) | it is EMPTY; v2 prose lives in `report_parts_v2/` | recon section K |

## Local vs shared decision table

Rule: **`shared/` owns the HOW (a measurement with parameters); the section owns the WHAT and WHEN (window, anchor, threshold, label).** Apply the V2_DESIGN section 8 test to every candidate file: *"If I deleted this file and called the shared module, would any number, window, threshold, or label change?"* - **No** means duplication, delete it and import; **Yes** means the difference IS the section's perspective, keep the file and import the HOW.

| situation | goes to | test outcome | measured example |
|---|---|---|---|
| shared measurement math (net/range/path, coverage, phase, consumption, volume) | `scripts/shared/` | No - no perspective, pure parameters | `shared/measurements.py::segment_metrics`, `shared/coverage.py::coverage`, `shared/event_phase.py::{PhaseWindows,decompose}`, `shared/consumption.py::detect_event7`, `shared/volume.py::DEFAULT_WINDOWS_30M`, `shared/spike_recurrence.py`, `shared/population.py::usable_sessions` |
| window/anchor-specific scanner | `<section>/tools/` | Yes - the 09:00 anchor or 09:19 window is the perspective | ~~`tools/event_0900_0910_patterns.py`~~, `tools/event_0919_drop_scanner.py`, `tools/legs.py` (supplies thresholds, calls `shared/event_phase`) |
| stage that writes evidence | `<section>/pipelines/` | n/a - it is an IO boundary, not math | `pipelines/build_event_data.py` writes `event_data/normalized/<module>/<day>.json`; `pipelines/volume_context.py` writes the volume/spike evidence |
| prose / chapter | `render_parts/report_parts_v2/cN_*.py` | n/a - reads evidence, formats only | `c1_scope.py` .. `c8_rules.py`, assembled by `renderers/compose_report.py` in `ORDER` |
| chart builder | `<section>/chart/`, output into `reports/` | n/a - a projection of the report | ~~~~`chart/build_0910_chart.py`~~~~ writes `reports/09-10am.html`; previous page kept at `chart/_prev/09-10am.html` |
| one-off print script | promote to a stage input, or retire to `.retired/<ts>/` | n/a - no contract, no output path | 9 v1 detectors now sit in `.retired/20260930_153617_*.py`; nothing in `.retired/` may be imported |

Two placement traps, both measured: `tools/consumption_0910.py` and `tools/phase_decompose.py` stay section-local precisely because they are ADAPTERS (they pass 09-10am windows into `shared/consumption` and `shared/event_phase`), and the surge normalizer, promoted out of the old root-level module, now lives in `shared/measurements.py` as `normalize_surge` - if a target section wants the surge math, it imports it, it does not copy it (its previous home, `shared/price_normalizer.py`, was retired 2026-11-17 into `shared/.retired/20261117_price_normalizer/`).

`shared/` today holds **16 measurement modules** plus `__init__.py` and its own `tests/` (measured `ls -1 shared/*.py` = 17 files): `anchors.py`, `consumption.py`, `coverage.py`, `event_phase.py`, `measurements.py`, `population.py`, `query_market_features_30m.py`, `returns.py`, `smc_events.py`, `smc_structure.py`, `spike_recurrence.py`, `start_of_hour.py`, `structure.py`, `trend.py`, `volume.py`, `zigzag.py`. `price_normalizer.py` is no longer one of them: retired 2026-11-17, with `normalize_surge` now in `measurements.py` and the file itself in `shared/.retired/20261117_price_normalizer/`. So `SECTION_FILE_STRUCTURE.md` section 5's "16" is now accurate rather than drift - it predates `price_normalizer.py` being added by `12dbc88` (`shared/{utility_price_normalizer.py => price_normalizer.py}`) and is correct again now that the file is gone. Adding to that list is the `SECTION_FILE_STRUCTURE.md` section 9 (adding-something) checklist (7 items), not this file.

## Report structure contract

One section, one 8-chapter report plus one 5-block outcomes companion. `reports/09-10am.md` is assembled by `renderers/compose_report.py`, which walks `ORDER` over `render_parts/report_parts_v2/c1..c8`; the chapter order in the file IS the `ORDER` list, so renumbering a chapter means editing both the part module and `ORDER`. The companion ~~`reports/09-10am_outcomes.md`~~ is assembled by ~~~~`renderers/compose_outcomes.py`~~~~ from the outcomes stage's evidence.

| # | chapter heading (verbatim, `## ` stripped) | line in `reports/09-10am.md` | absorbs (V2_DESIGN section 4) | rule |
|---|---|---|---|---|
| 1 | `1. Scope & Coverage` | 10 | p1 Coverage + p1 Data-quality + p2 Coverage + p1 15-sec availability | defines the denominators every later rate uses |
| 2 | `2. 09:00 Opening` | 49 | p1 09:00-09:10 + p1 15-sec normalized surge + p2 London-open engine | three resolutions of ONE event, not three sections |
| 3 | `3. Legs & Phase` | 150 | p1 09:15-10:00 structure + p2 Sustained legs + p2 Phase classifier | ONE segmentation, caller-owned thresholds |
| 4 | `4. 09:19 Drop` | 206 | p1 09:19 drop | kept 1:1 - a genuinely separate event |
| 5 | `5. Volume & Spikes` | 225 | p1 global volume-spike + p1 1-min spike episodes + p2 recurring windows | three sub-blocks, one owner (`volume_context.py`) |
| 6 | `6. Cross-event Combination` | 298 | p1 cross-event combinations | kept 1:1 - the only joint view |
| 7 | `7. Parked / Low-confidence` | 313 | p1 BOX/FLAG + p1 prior-session association | MANDATORY - parked work must be visible, not silently dropped |
| 8 | `8. Reading Rules & Limits` | 343 | p2 interpretation limits + 4 inline part1 notes | MANDATORY and LAST - the reader's guardrails |

Contract:

1. **Exactly 8 chapters**, in this order, one report file per section.
2. **Every chapter that states a rate carries count + denominator** in the same paragraph. Four separate coverage statements with different denominators was duplication D1; chapter 1 is the single place the denominator is defined.
3. **Chapters 7 and 8 are mandatory** even when empty of findings - chapter 7 names what is parked (BOX/FLAG defect, prior-session Spearman 0.098) and chapter 8 states the limits. Deleting them re-creates D5.
4. **Two filenames in `ALL_REPORTS`.** `run_section.py` declares `REPORT = "09-10am.md"` and `OUTCOMES_REPORT = "09-10am_outcomes.md"`, so `ALL_REPORTS = (REPORT, OUTCOMES_REPORT)` - two markdown reports. HTML is not an `ALL_REPORTS` member.
5. **Markdown is the report SOURCE.** `reports/09-10am.html` is the rendered ENTRY page (the 8 chapters + the 5 outcomes blocks) produced by `chart/render_report_html.py` (`RENDERERS["report_html"]`); `reports/09-10am_chart.html` is the preserved chart-only page.
6. Volume and any other count-bearing chapter states the sample it counted (17 sessions with intraday data, not 20 dates).

## Data & evidence contract

| artifact | what it is | written by | read by | rule |
|---|---|---|---|---|
| `replaydata.duckdb` (`bars_1min`, `bars_15sec`) | the ONLY session source | ingestion, outside the section | ad-hoc per script (no shared bar loader; `shared/query_market_features_30m.py` reads only `market_features_30m`) | read-only from a section; re-query `max(bucket)` for `bars_1min WHERE instrument='NQ'`, never trust a remembered date (AGENTS.md; this rule is project-wide, not a recon measurement) |
| `findings/<day>_event_data.json` | per-session evidence, 17 files on disk | `pipelines/build_event_data.py` (stage `build`) | renderers, `findings/aggregate_event_data.json` | evidence only - regenerate, never hand-edit or patch a number here |
| `findings/aggregate_event_data.json` | cross-session roll-up (1988 B) | same stage | renderers | same |
| `event_data/normalized/<module>/<day>.json` | normalized per-session JSON, one dir per module: `0900_0910`, `0915_1000`, `0919_drop`, `box_flag`, `event_length`, `london_open`, `phase`, `spike_recurrence` | `pipelines/build_event_data.py` | pipelines, renderers, chart | module names are stable ids; a port renames them only with the prefix change |
| `event_data/normalized_15s/<day>.json` | 15-second overlay, 20 day files | `pipelines/build_event_data.py` | renderers (opening / London chapters) | 15s is an overlay, never a replacement for the 1-min basis |
| `event_data/manifest.json` | the index | `pipelines/build_event_data.py` (stage `build`) | `--check`, renderers, downstream consumers | exactly four top-level keys: `schema` (`miniend.event_data/1`), `sessions`, `generated_at_utc`, `modules` |
| `event_data/context_buffer.json` (33045 B), `event_data/context_diagnostics.json` (29308 B) | optional 08:45-10:15 context buffer evidence | `pipelines/build_context_buffer.py` via `OPTIONAL_STAGES["buffer"]` | volume/context chapters | OPTIONAL stage - not in the default chain, never a widened detector |
| `reports/09-10am.md`, `reports/09-10am.html` | published projections | `renderers/compose_report.py` / ~~~~`chart/build_0910_chart.py`~~~~ | humans | output-only |
| `event_data/reports/09-10am.md` | mirror of the markdown projection | the same renderer | humans, freshness check | identical content; never a second source |

Rules:

- `--date` is a **read**: it selects which sessions are read and re-rendered. It never rebuilds evidence, never writes a new `<day>_event_data.json`, never widens a window.
- A number appears first in `findings/` (or `event_data/normalized/`), then in `reports/`. If a chapter needs a number that is in neither, the fix is a stage, not arithmetic in `cN_*.py`.
- `event_data/` and `reports/` are both projections; neither is an input to the other.
- Denormalized facts a port must preserve: 17 of 20 dates have intraday sessions (07-31, 08-05, 08-11 are overnight-rollover days with no session - exclude, do not report as missing).

## Artifact contract layer — what a new section MUST add

A section is not finished when it renders. Its artifacts must be **registered**, so they are validated
and their metadata is queryable. Six entries, in this order (2026-11-16; manual, then test-enforced):

| # | Add | File | Literal to write |
|---|---|---|---|
| 1 | **A schema per artifact SHAPE** (not per section) | `architecture/contracts/schemas/<shape>.schema.json` | Draft 2020-12, a `description` on every field, `additionalProperties: false` on small stable objects, `patternProperties` for date-keyed maps. Derive `required` from the **intersection** of the real files — never from prose |
| 2 | **Register the id** | `architecture/tools/validate_artifact.py` | `REGISTRY["miniend.<shape>/"] = "<shape>.schema.json"` |
| 3 | **Declare the section's evidence** | `architecture/config/contracts.toml` | `[sections."<name>"]` with `evidence_dir`, `glob`, `note`; a `[sections."<name>".ids]` table pinning `"<file>" = "miniend.<shape>/1"` for artifacts that carry **no** `schema` key (date-keyed maps) |
| 4 | **Wire the gate into `--check`** | `<section>/run_section.py` | a `validate_evidence_dir()`-style helper + one line inside `check_consistency()`. Copy the pattern from `1-230pm_open/run_section.py` or `12-1pm_open/run_section.py` |
| 5 | **Write through the ONE writer** | `<section>/pipelines/*` | `contract_writer.write_artifact(path, payload, provenance=…, schema_id=…)`. Never hand-roll `json.dump` |
| 6 | **Prove and index** | `architecture/INSTRUCTIONS.md` + gates | one index row per new schema/tool/doc, then `contract_status.py` must show the section at 100 % valid with 0 orphans |

**Rules that are not negotiable**

- **Provenance is four fixed names**, identical to the DB columns: `source_tool`, `tool_version`,
  `config_hash`, `derived_at_utc`. Derive `config_hash` from the section's own constants.
- **`schema_version` vs `schema`**: `schema` is the artifact id (`miniend.<shape>/1`). Never invent a
  second key; `contract_version.read_version()` already reads four legacy spellings if you inherit them.
- **Byte compatibility.** `contract_writer` reproduces the historical producer exactly (`indent=2`,
  `ensure_ascii=True`, trailing `"\n"`, `clean()` for NaN/dates). If the section's producer formats
  differently, **fix the producer first** — its artifacts would otherwise be rewritten on adoption.
  Measured example: `10-11am` omits the trailing newline, so 18 files differ by 1 byte.
- **Rates carry `count` + `denominator`.** The validator's semantic pass rejects `count > denominator`;
  the schema requires both keys on every entry of `rates`.
- **Do NOT add**: Pydantic models, structured/JSON logging, or artifact metadata columns
  (`artifact_path`, `byte_size`, `row_count`). Each was evaluated and dropped — reasons in `PLAN.md`.
- **Frozen scanners are never edited to satisfy a schema.** The schema describes what is; if it cannot,
  the schema is wrong.

**Verify a section's contract in three commands**

```bash
python architecture/tools/validate_artifact.py --section <name>     # N/N valid, exit 0
python architecture/tools/contract_status.py                        # section line at 100%, 0 orphans
python <section>/run_section.py --check                             # exit 0
```

## Entrypoint & test contract

`run_section.py` is the ONLY root entrypoint. Nothing else at the section root may run a chain (`chart/` registers no stage; its `render_report_html.py` is a RENDERER, `RENDERERS["report_html"]`, and runs only through `run_section.py`).

| map | 09-10am value | meaning |
|---|---|---|
| `STAGES` | `build` -> `pipelines/build_event_data.py`; `volume_context` -> `pipelines/volume_context.py`; `outcomes` -> `pipelines/outcomes.py` | stages WRITE evidence, in dependency order |
| `OPTIONAL_STAGES` | `buffer` -> `pipelines/build_context_buffer.py` | declared, NOT in the default chain |
| `RENDERERS` | `report` -> `renderers/compose_report.py`; `outcomes_report` -> ~~~~`renderers/compose_outcomes.py`~~~~; `report_html` -> `chart/render_report_html.py` (LAST) | renderers READ evidence, write prose |
| `PER_SESSION_RENDERERS` | `render_event` -> same renderer, print-only | one day, no file written |
| header constants | `REPORT = "09-10am.md"`, `OUTCOMES_REPORT = "09-10am_outcomes.md"`, `ALL_REPORTS = (REPORT, OUTCOMES_REPORT)` | two markdown reports per section |

| flag | contract |
|---|---|
| `--all` | run every stage then every renderer, then the check |
| `--only <name>` | run ONE **stage** by its `STAGES`/`OPTIONAL_STAGES` key; renderer keys are NOT accepted (renderers run via `--reports-only`, or after the stages in `--all`) |
| `--reports-only` | skip stages, re-render from existing evidence |
| `--check` | consistency check only; no stage, no write |
| `--date <YYYY-MM-DD>` | read-only day selection; re-render, never rebuild |
| `--skip-check` | run the chain without the consistency gate |

| exit code | meaning |
|---|---|
| 0 | chain + check OK |
| 1 | a stage failed |
| 2 | consistency check failed |

**"Green" for a section is exactly two commands:**

```
python TradingTools/miniend/scripts/<section>/run_section.py --check   # exit 0
python -m pytest TradingTools/miniend/scripts/<section>/tests/ -q      # all pass
```

Measured baseline for 09-10am: **31 `def test_` across 5 files** - `test_all_available_days.py` (6), `test_analyzer_regressions.py` (10), `test_build_event_data.py` (3), `test_outcomes.py` (4), `test_run_section_cli.py` (8). A port that lands with fewer tests has silently dropped the CLI/regression guard; `test_run_section_cli.py` in particular asserts the flag and exit-code contract above.

The acceptance envelope is a real JSON Schema in `architecture/contracts/schemas/` (Draft 2020-12), enforced by `architecture/tools/validate_artifact.py` inside `--check`; `RESULT_CONTRACT.md` stays the narrative description, and generated field documentation is `architecture/contracts/SCHEMA.md`. The build/check convention is `SCANNER_INDUCTION_GUIDE.md`. None is restated here.

## Port checklist

Do the steps in order. Each line names the file to edit and the literal to change. Do not start a step before the previous one is green.

1. **Create the skeleton.** In `TradingTools/miniend/scripts/<target>/` create `tools/`, `pipelines/`, `renderers/`, `render_parts/report_parts_v2/`, `chart/`, `findings/`, `event_data/`, `reports/`, `docs/`, `tests/`, and copy `run_section.py` + `renderers/compose_report.py`. Do not create `render_parts/report_parts/` (v1, empty) and do not copy `.retired/`.
2. **Replace the prefix literals.** `run_section.py`: `REPORT = "09-10am.md"`, `OUTCOMES_REPORT = "09-10am_outcomes.md"` and `ALL_REPORTS = (REPORT, OUTCOMES_REPORT)`. Then the embedded prefix in ~~~~`chart/build_0910_chart.py`~~~~ (filename), `tools/consumption_0910.py` (module name), the `event_data/normalized/<module>/` directory names (`0900_0910`, `0915_1000`, `0919_drop`, `box_flag`, `event_length`, `london_open`, `outcomes`, `phase`, `spike_recurrence`), and the `## 1..8` chapter titles where the target's events differ.
3. **Move the window/anchor constants.** Change only what the target's events move: the opening anchor (09:00), the drop anchor (09:19), the leg window (09:00-10:00), the London window (08:45-09:15, sell to 09:35) live in the section's own `tools/*` and `pipelines/*`. `shared/anchors.py`, `shared/event_phase.py`, `shared/measurements.py` do NOT change - if a shared file must change, the port is wrong (V2_DESIGN section 8).
4. **Rewrite the chapter titles in the parts, not the renderer.** `render_parts/report_parts_v2/c1_scope.py` .. `c8_rules.py`: the heading string inside each part. Keep chapters 7 and 8 present and last; keep the count+denominator rule in any chapter that states a rate.
5. **Set the report filenames and register them once.** `run_section.py`: `REPORT`, `OUTCOMES_REPORT`, and `ALL_REPORTS = (REPORT, OUTCOMES_REPORT)`. Nothing else may carry the report name; a second hardcoded filename is a bug the freshness check catches.
6. **Set the chart window.** ~~~~`chart/build_0910_chart.py~~~~:24` on disk is `X0_MIN, X1_MIN = 495, 615   # 08:15-10:15 UTC, minutes of day`. Row 24 encodes minutes-of-day: `08:15 = 8*60+15 = 495`, `10:15 = 10*60+15 = 615`. For the target, take its context window from the target's own `docs/EVENT_INVENTORY.md` and recompute `hour*60+min` for both ends; do not copy 495/615 and do not add a second pair of constants.
7. **Register the stages and renderers.** `run_section.py`: `STAGES` (evidence writers, dependency order), optional `OPTIONAL_STAGES` (never in the default chain), `RENDERERS` (map key -> renderer module), `PER_SESSION_RENDERERS` if a per-day view is wanted. 09-10am = **3 default stages + 1 optional + 3 renderers**.
8. **Update the section docs.** `docs/INVENTORY.md` (what exists, thresholds, fixed defects) and `docs/FEATURE_MATRIX.md` (feature -> owner -> shared-vs-local verdict) are mandatory per `SECTION_TEMPLATE.md`. Then ~~`docs/DATA_CONTRACT.md`~~ (the `<module>` list and manifest keys) and ~~`docs/LIST_OF_TOOLS.md`~~ (regenerate the tool table from `tools/` on disk, never copy another section's table).
9. **Prove it green.** `run_section.py --check` exit 0, then `pytest tests/ -q` passing, then `git status` showing only intended files. Do not accept "it wrote the report" as evidence - read the report and confirm 8 headings and chapters 7 + 8 present.
9b. **Register the contract.** Follow `## Artifact contract layer` above: schema (+ `REGISTRY`), `contracts.toml` entry, the `--check` hook, the writer, and the index row. A port that renders but is not registered has no gate behind it.
10. **Only then delete.** A superseded file may be removed only when the replacement import is wired, output is byte-identical, and step 9 is green - and in the SAME commit as the replacement (V2_DESIGN section 9). Parked work (BOX/FLAG) is never deleted.

**Per-target notes - `10-11am_open`** (flat legacy: `_explore_shape.py`, `event_0950_1020_shape_scanner.py`, `event_length_measurer.py`, `event_london_open_v1.py`, `event_phase_classifier.py` all sit at the section root; `findings/` holds 46 files; there is a `context/` subpackage with its own `tests/`). It has NO `reports/`, NO `pipelines/`, NO `renderers/`, NO `event_data/` - so steps 1 and 7 are pure creation, not a move. Promote each root scanner into `tools/` under a noun name, give it a stage that writes `findings/`, and keep `context/` (it owns its own tests) rather than flattening it. Its `docs/` holds only `EVENT_INVENTORY.md`, so `FEATURE_MATRIX.md` must be written, not updated. Expect the first `--check` to fail until `event_data/manifest.json` exists with all four keys.

**Per-target notes - `11-12am_open`** (per-event folders: `event_1100_opening/measure_four_directions.py`, `event_1100_consumption/run_consumption.py`, `event_1100_ladder/` with `compose_report.py`, `detect_atoms.py`, `pivot_separation.py`, `run_ab.py`, `run_pilot.py` and `tests/`, `event_1100_smc/run_smc.py`, `event_1100_structures/run_structures.py`; NO `tools/`, NO `findings/`, NO `tests/` at section level). Keep the five folders as the detectors' homes or move their `run_*.py` into `tools/` one folder at a time - either way the evidence must land in ONE `findings/` and ONE `event_data/normalized/<event>/`. Its `reports/` holds per-event JSON plus `archive/`, which is not a report projection: introduce `reports/<section>.md` before touching it. Both docs (`docs/EVENT_INVENTORY.md`, `docs/11-12AM_FEATURE_MATRIX.md`) already exist, so step 8 is an update.

## Conflict & Replacement Matrix

Verdict vocabulary: **keep** = stays the owner as-is; **supersede** = a new artifact takes the job and the old one is retired in the same commit; **merge** = several artifacts fold into one; **link-only** = cross-section artifact another section consumes by reference, never copies.

| artifact | what it answers | verdict (keep\|supersede\|merge\|link-only) | reason | owner after port |
|---|---|---|---|---|---|
| the 8 reports in `07-09am_open/reports/` (`07_00am_opening_index.md`, `07-09am.html`, `07-09am_large_event_french_market_v4.md`, `07-09am_spike_measurements.md`, `List of info for trading.md`, `report_start_of_hour.md`, `report_start_of_hour_all_sections.md`, `section_overlay_2026-09-15_avgvol.html`) vs the 1 merged `09-10am` report | the 07-09am question, at 8 different granularities | merge | 16 sections collapsed to 8 chapters with zero measurement loss (V2_DESIGN section 4, section 5); 07-09am keeps its 5 renderers until it is ported | `09-10am_open/renderers/compose_report.py` -> `reports/09-10am.md` |
| `07-09am_open/reports/report_start_of_hour_all_sections.md` | start-of-hour comparison ACROSS sections | link-only | the measurement is global (`shared/start_of_hour.py`); a section that re-derives it creates a second denominator | `07-09am_open/renderers/render_all_sections_report.py` (unchanged) |
| `07-09am_open/tools/volume_filter_scanner.py` | which bars pass a volume filter | supersede | V2 removed the duplicate volume owner: 09-10am's volume evidence is `pipelines/volume_context.py`, which merges the regime ratio, the 1-min episodes and the recurrence (`SPIKE_RATIO = 1.3` stays caller-side). The 07-09am copy survives only until 07-09am is ported | `pipelines/volume_context.py` per section; `07-09am_open/findings/07-09am_volume_scanner.json` retires with it |
| `09-10am_open/tools/consumption_0910.py` | how much of the 09:10 move was given back | merge | the CAPABILITY is unpublished, not duplicated: `grep -ci consum reports/09-10am.md` = 0, so the measurement never reached a chapter. It merges into a new outcomes stage + renderer as the window ADAPTER that supplies 09-10am windows to `shared/consumption.detect_event7` (V2_DESIGN section 8 keeps it an adapter, not a re-implementation) | `<section>/pipelines/outcomes.py` + ~~~~`renderers/compose_outcomes.py`~~~~ (new companion report, never an edit to `reports/09-10am.md`) |
| `09-10am_open/tools/event_london_opening.py` (+ the v1 copy in `.retired/20260930_153617_*.py`) | London-open surge 08:45-09:15, sell to 09:35, 15s bars | keep | window/anchor-specific: the 08:45 anchor and the sell-to-09:35 tail differ per section, so it stays local. The design name `london_open.py` (V2_DESIGN section 2a) does NOT exist on disk (`test -e tools/london_open.py` fails) - a rename, not a replacement, and it is not a port blocker | each `<section>/tools/` (rename to `london_open.py` at port time, same body) |
| chart: cross-day overlay vs per-session page | one day's shape vs all days at once | keep | keep BOTH - different questions. Combined as panels on one page, not two entrypoints: `chart/build_section_chart.py` (one session) and `build_0910_chart.py` (section view) feed the single `reports/09-10am.html`; the cross-day overlay precedent is `07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` | `<section>/chart/`, one page per section |
| `09-10am_open/reports/09-10am.html` | the plotly page of the section's shape | supersede | 3888 lines of plotly with `<title>plotly-logomark` and zero "Reading Rules": it is a chart page, not the report entrypoint. Superseded by a full-markup report HTML (chapters + chart panel) - DEFERRED until the user approves the combined version, per the plan checkpoint | `<section>/renderers/` (report HTML) fed by `<section>/chart/` |
| `10-11am_open` root scanners (e.g. `event_0950_1020_shape_scanner.py`) | shape classification of 09:50-10:20 | supersede | a live `.py` at the section root is the layout violation this blueprint removes; it becomes `tools/<noun>.py` + a stage + `findings/` evidence | `10-11am_open/tools/` after the port |
| `11-12am_open` `event_1100_*` folders (`opening`, `consumption`, `ladder`, `smc`, `structures`) | five separate event questions | merge | five folders with five `run_*.py` and no shared evidence layer; one section must publish ONE report from ONE `findings/` | `11-12am_open/tools/` + one `reports/<section>.md` |

**Answer in one paragraph.** *Combined:* the eight 07-09am reports collapse into the single 8-chapter section report (the measured 12dbc88 shape), and the five `11-12am` `event_1100_*` folders collapse into one section report - in both cases the merge is a fold (content preserved in a chapter), never a deletion of a measurement. *Replaced:* `volume_filter_scanner.py` is superseded by `pipelines/volume_context.py`; the 10-11am root-level scanners are superseded by `tools/` detectors plus a stage that writes `findings/`; `tools/consumption_0910.py` is merged into an outcomes stage + renderer because its capability was never published; `reports/09-10am.html` is superseded by a full report HTML after approval. The measured precedent is already in `12dbc88`: three renderers (`compose_all_days_report.py`, `compose_secondary_report.py`, `compose_event_report.py`) and two leg tools (`event_leg_segmenter.py`, `event_directional_run_counter.py`) are gone. *Link-only:* `report_start_of_hour_all_sections.md` and everything under `shared/` - cross-section by design, so a port cites them and never forks them. *Kept local on purpose:* `event_london_opening.py`, `legs.py`, `event_0919_drop_scanner.py`, `event_0900_0910_patterns.py`, BOX/FLAG - each one's window, anchor or grammar IS the section's perspective.

## What changed vs stable baseline

Baseline = commit `1c5215f`. Everything below is from `git log --oneline 1c5215f..HEAD` and `git show --stat`, nothing recalled.

```
0d715a1 feat(opencode): friction capture - auto retro per dispatch
6c4e4c9 docs(09-10am): gap analysis vs 07-09am + fix LIST_OF_TOOLS drift
12dbc88 refactor(09-10am): v2 migration - 8 chapters, 1 renderer, one report
5a3ccbc chore(opencode): close out worker workflow reorg test; commit infra fixes and closing artifacts
5d6adf5 chore(07-09am): regenerate reports so the freshness check is green
5e56ea0 chore(repo): drop scratch tooling file from the stable commit
```

Three commits carry measured section stats. Measured totals: `12dbc88` = **53 files changed, 11942 insertions(+), 2148 deletions(-)**; `5d6adf5` = **1 file** (`07-09am_open/reports/07-09am_pre_london.md | 2 +-`); `6c4e4c9` = **2 files** (`docs/GAP_ANALYSIS_vs_07-09am.md | 74 +`, ~~`docs/LIST_OF_TOOLS.md~~ | 5 +-`, both under `09-10am_open/`).

Material changes, with the verbatim stat line (`git show --stat 12dbc88`):

- **8 chapters, one markdown report.** `reports/09-10am.md | 366 +`, `reports/09-10am.html | 3888 ++++`, `event_data/reports/09-10am.md | 366 ++`.
- **Legacy report aliases removed.** ~~`reports/report_09am_30days_part1.md~~ | 214 -`, ~~`reports/report_09am_30days_part2.md~~ | 84 -`, plus the `event_data/reports/` twins (`214 -`, `84 -`).
- **3 renderers -> 1.** ~~`renderers/compose_all_days_report.py~~ | 213 -`, ~~`renderers/compose_secondary_report.py~~ | 226 -`, ~~`renderers/compose_event_report.py~~ | 87 -`, `renderers/compose_report.py | 180 +`; new package `render_parts/report_parts_v2/{__init__,c1_scope..c8_rules,common}.py (10 files)`.
- **3 pipelines -> 2.** ~~`pipelines/build_spike_recurrence.py~~ | 145 -`, `pipelines/build_context_buffer.py | 142 +`, `pipelines/build_event_data.py | 37 +-`, `pipelines/{analyze_context_diagnostics.py => volume_context.py} | 174 +-`.
- **2 leg tools -> 1.** ~~`tools/event_directional_run_counter.py~~ | 334 -`, ~~`tools/event_leg_segmenter.py~~ | 314 -`, `tools/legs.py | 575 +`.
- **New section tools.** `tools/consumption_0910.py | 210 +`, `tools/phase_decompose.py | 148 +`, `tools/event_london_opening.py | 11 +`.
- **Shared dedupe.** `shared/coverage.py | 10 +`, `shared/event_phase.py | 78 +-`, `shared/{utility_price_normalizer.py => price_normalizer.py} | 2 +-` (retired 2026-11-17 - `normalize_surge` now in `shared/measurements.py`), `shared/tests/test_event_phase.py | 105 +`, `shared/tests/test_population.py | 18 +-`.
- **Entrypoint + guards.** `run_section.py | 155 +-`, `tests/test_all_available_days.py | 33 +-`, `tests/test_analyzer_regressions.py | 2 +-`, `tests/test_run_section_cli.py | 21 +-`.
- **Docs.** `docs/V2_DESIGN.md | 192 +`, `docs/V2_MIGRATION_PLAN.md | 107 +`, `docs/BOX_FLAG_VARIANTS.md | 89 +`, `chart/README_HOW_TO_EDIT.md | 20 +`; `09-10am_open/TOMORROW_TODO.md | 81 -`.
- **07-09am side of the same commit.** ~~`docs/TICKET_hardcoded_date_range.md~~ | 45 +`.

Commit-message claims vs measured-from-disk:

| claim | source | status |
|---|---|---|
| "16 report sections -> 8 chapters" | message of `12dbc88` | CONSISTENT with disk: `reports/09-10am.md` contains exactly 8 `## ` headings (lines 10/49/150/206/225/298/313/343) |
| "3 renderers -> 1 (render_parts_v2 c1..c8)" | message of `12dbc88` | MEASURED: `renderers/` holds only `compose_report.py`; `report_parts_v2/` holds c1..c8 + `common.py` + `__init__.py` |
| "3 pipelines -> 2 (build, volume_context)" | message of `12dbc88` | MEASURED as 2 default stages + 1 optional (`build_context_buffer.py`); `STAGES` = `build`, `volume_context`, `OPTIONAL_STAGES["buffer"]` |
| "verified: run_section --check 0, 27 section tests" | message of `12dbc88` | 27 CONFIRMED from disk (6+10+3+8 across 4 files); `--check` NOT re-run here (forbidden in this task) |
| "332 tests passed, run_section.py --check OK" | message of `5d6adf5` | NOT re-run; only the 1-file stat is measured |
| "fix LIST_OF_TOOLS drift" | message of `6c4e4c9` | PARTIAL, measured from disk 2026-11-05: ~~`docs/LIST_OF_TOOLS.md`~~ still names ~~`tools/event_leg_segmenter.py`~~, ~~`tools/event_directional_run_counter.py`~~ and the three pre-v2 renderers, all deleted per the stat lines above. A port must regenerate that table from `tools/`, not trust it |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `chart/build_0910_chart.py` | retired in `5a94400` (2026-11-27) |
| `docs/DATA_CONTRACT.md` | retired in `ff5d41a` (2026-11-27) |
| `docs/LIST_OF_TOOLS.md` | retired in `ff5d41a` (2026-11-27) |
| `docs/TICKET_hardcoded_date_range.md` | retired in `8306029` (2026-11-19) |
| `pipelines/build_spike_recurrence.py` | retired in `12dbc88` (2026-11-05) |
| `renderers/compose_all_days_report.py` | retired in `12dbc88` (2026-11-05) |
| `renderers/compose_event_report.py` | retired in `12dbc88` (2026-11-05) |
| `renderers/compose_outcomes.py` | retired in `db29fde` (2026-11-07) |
| `renderers/compose_secondary_report.py` | retired in `12dbc88` (2026-11-05) |
| `reports/09-10am_outcomes.md` | retired in `db29fde` (2026-11-07) |
| `reports/report_09am_30days_part1.md` | retired in `12dbc88` (2026-11-05) |
| `reports/report_09am_30days_part2.md` | retired in `12dbc88` (2026-11-05) |
| `tools/event_0900_0910_patterns.py` | retired in `968a19c` (2026-11-26) |
| `tools/event_directional_run_counter.py` | retired in `12dbc88` (2026-11-05) |
| `tools/event_leg_segmenter.py` | retired in `12dbc88` (2026-11-05) |
