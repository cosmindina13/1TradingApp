# 🗺️ 1TradingApp — Instruction & Doc Map

> **Master index** of every file in this app that carries instructions, rules, schemas, or playbooks.
> Last audited: **2026-12-20 UTC**. When you add/remove an instruction-bearing file, update this list.
> Purpose: the agent should NEVER have to re-explore the app to find where instructions live.
>
> **Root architecture:** `architecture/ARCHITECTURE.md` is the stable component map and agent-navigation contract.
> **Section contracts:** each active owning skill embeds its `## Contract`; `architecture/contracts/` contains shared protocols only.
> **Current architecture work:** `architecture/PLAN.md` and `architecture/STATUS.md` track the active architecture task.

---

## How Instructions Load (mechanics)

| Layer | Location | Loads When |
|---|---|---|
| Global persona | `C:\Users\cosmin\AppData\Local\hermes\SOUL.md` | Every session (all projects) |
| Project context | `E:\1TradingApp\.hermes.md` | Every session in this project |
| Skills (behavioral) | `E:\1TradingApp\.hermes\skills\<name>\SKILL.md` | Keyword-triggered, on demand |
| Reference docs | various (indexed below) | Only when pointed at — this map is the pointer |

## Section Plan Convention

Every active application responsibility has an embedded contract in its owning
skill. The canonical entries are:

- `.hermes/skills/<section>/SKILL.md` — embedded active section contract and lean operational behavior
- `.hermes/skills/<section>/references/operational.md` — detailed commands, schemas, troubleshooting, and workflow reference
- `architecture/contracts/AI_NAVIGATION.md` — shared navigation and automation protocol
- `architecture/contracts/PATH_RESOLVER.md` — canonical path/data resolution protocol
- `architecture/contracts/SEED_PROTOCOL.md` — shared seed/focus-map protocol

A section may later receive `PLAN.md`, `STATUS.md`, `docs/`, and `tests/` when
work begins or ownership is moved. Do not create those files in advance and do
not scan a whole section to select a bounded task. The reusable template
`TradingTools/docs/templates/section-contract.md` remains available for future
contracts, but the owning skill is the canonical architecture authority.

## A. Root Architecture, Shared Protocols, and Work State

| File | Agent Use |
|---|---|
| `architecture/ARCHITECTURE.md` | ✅ **CANONICAL COMPONENT MAP** — stable boundaries, data flow, authority, and navigation |
| `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md` | ✅ **v2 CANONICAL MAP** — frozen tree/ownership spec (pointer, never copy); enforcement is `.role` markers + `test_tree_frozen` |
| `TradingTools v2/miniend/docs/INDEX.md` | ✅ v2 documentation map (operations/rules/areas) |
| `architecture/docs/v2-navigation.md` | ✅ **v2 START-HERE** — decision tree for any `TradingTools v2/` task (run a section / find a report / what is frozen / what is not built) |
| `architecture/docs/v2-map.md` | ✅ v2 whole-area map — top-level areas, `scripts/` line map, data flow, evidence location (points at S1_FINAL, never copies it) |
| `architecture/docs/v2-sections.md` | ✅ v2 per-section decision aid — 6 time-window sections: UTC window, stages, census, chart, promotion; D1-D9 README-vs-measured disagreements |
| `TradingTools v2/docs/preserved/` | Foundational plan history archived at the 2026-12-12 S7 split (final BUILD_LOG home) |
| `architecture/config/contracts.toml` (`v2-miniend`) | v2 deliberately UNADOPTED — evidence lives in DuckDB/rendered MD, no JSON artifacts; `--section v2-miniend` exits 2 cleanly |
| `architecture/contracts/AI_NAVIGATION.md` | ✅ Three-step AI routing and automation boundary |
| `architecture/contracts/PATH_RESOLVER.md` | ✅ Canonical section-scoped path/data resolver, cache rules, CLI, and Python usage |
| `architecture/contracts/SEED_PROTOCOL.md` | ✅ Shared seed/focus-map contract and command surface |
| `architecture/contracts/CATALOG_POLICY.md` | ✅ Catalog policy — the script catalog is generated from source + tests, never hand-maintained |
| `architecture/contracts/schemas/` | ✅ **ARTIFACT SCHEMA REGISTRY** — one JSON Schema per artifact *shape*; validated inside each section's `--check` |
| `architecture/contracts/schemas/event_data.schema.json` | ✅ Registered per-session shape (`miniend.event_data/*`) — 2020-12 dialect; field rules live here, never in a skill |
| `architecture/contracts/schemas/events.schema.json` | ✅ Registered daily-events shape (`miniend.events/*`) — dict keyed by session date + `population`; carries no `schema` key, so validate with `--schema miniend.events/1` |
| `architecture/contracts/schemas/event_data_1011.schema.json` | ✅ 10-11am per-date event evidence (17 files) — `note` optional (10 of 17); null means the detector measured nothing |
| `architecture/contracts/schemas/ladder_1100.schema.json` | ✅ 11-12am pivot-depth ladder, one session (17 files) — id pinned per section because these files carry no `schema` key |
| `architecture/contracts/schemas/phase_1011.schema.json` | ✅ 10-11am per-session phase detection (17 files, `miniend.phase_1011/*`) — `detected`/`primary_fired`/`summary`; `reason` optional on 1 of 49 items |
| `architecture/contracts/schemas/start_of_hour_1011.schema.json` | ✅ 10-11am per-session start-of-hour ladder (17 files, 3 rungs each, `miniend.start_of_hour_1011/*`) — `consumed_at_time` nullable; `start_of_hour_all.json` is a different aggregate shape and is not covered |
| `architecture/contracts/schemas/result_envelope.schema.json` | ✅ The `miniend.result/1.0` envelope (09-10am `event_data/normalized/**`, 140 files) — coverage status enum, UTC const |
| `architecture/contracts/schemas/outcomes_0910.schema.json` | ✅ 09-10am outcomes records (`miniend.outcomes_0910/1`, 17 files) — a *resolved-move* record, not a bar window |
| `architecture/contracts/schemas/manifest.schema.json` | ✅ The evidence-repository index shape (`miniend.manifest/1`) — 4 fixed keys; deliberately NOT the `event_data` id |
| `architecture/contracts/schemas/moves.schema.json` | ✅ Registered major-moves shape (`miniend.moves/*`) — dict keyed by session date + `population`, each date mapping window selectors to a graded-window record with `moves`/`conclusions`; carries no `schema` key, so validate with `--schema miniend.moves/1` |
| `architecture/contracts/schemas/start_of_hour_0709.schema.json` | ✅ 07-09am start-of-hour cross-session aggregate (`miniend.start_of_hour_0709/1`, 2 files: 2-anchor/34-record and 6-anchor/102-record) — `records[]` + `summary{}`; id pinned per filename because the artifact self-declares an unregistered `miniend.start_of_hour/1.0` |
| `architecture/contracts/schemas/opening_0700.schema.json` | ✅ 07-09am 07:00 opening-shape ladder (`miniend.opening_0700/1`, 1 file) — `states` and `first_leg_direction` carry counts + denominator + rates |
| `architecture/contracts/schemas/scan_0709.schema.json` | ✅ 07-09am section scan (`miniend.scan_0709/1`, 1 file) — clusters BOTH/VOL_ONLY/PRICE_ONLY + trailing episodes |
| `architecture/contracts/schemas/tools_study_0709.schema.json` | ✅ 07-09am tools study (`miniend.tools_study_0709/1`, 1 file) — pre-London and volume-scanner aggregates |
| `architecture/contracts/schemas/volume_scanner_0709.schema.json` | ✅ 07-09am volume scanner (`miniend.volume_scanner_0709/1`, 1 file) — hour comparison, spike areas, minute leaders |
| `architecture/contracts/schemas/spike_event_0709.schema.json` | ✅ 07-09am 07:16 spike event census (`miniend.spike_event_0709/1`, 1 file) — definition echo + stat blocks + per_session |
| `architecture/contracts/schemas/extension_0830_0709.schema.json` | ✅ 07-09am 08:30 event-extension clock (`miniend.extension_0830_0709/1`, 1 file) — state counts, clocks, per_session (`tool_sell_bar` nullable) |
| `architecture/contracts/schemas/pre_london_0709.schema.json` | ✅ 07-09am per-session pre-London tool output (`miniend.pre_london_0709/1`, 2 byte-identical run files) — buildup/peak/sell/resistance |
| `architecture/contracts/schemas/pre_london_latest_0709.schema.json` | ✅ 07-09am pre-London wrapper (`miniend.pre_london_latest_0709/1`, 1 file) — source + population + embedded tool_output |
| `architecture/contracts/CONTRACT_TOOLS.md` | ✅ **TOOL MANUAL** — the four tools, their CLI + exit codes, recipes, the add-a-shape workflow, and the pitfalls (pytest-in-a-section is a write; `import run_section` collides) |
| `architecture/contracts/SECTION_INTEGRATION.md` | ✅ One-section-at-a-time integration procedure + definition of done |
| `architecture/config/contracts.toml` | ✅ **SECTION → ARTIFACT MAP** (TOML, schema_version 1) — per section: `evidence_dir`, `glob`, `ids` (artifact id per filename when the artifact carries no `schema` key), `note`; human-written, read-only for tools. Unadopted sections carry `evidence_dir: null` so `--section` exits 2 'not adopted yet' instead of guessing |
| `architecture/tools/schema_docs.py` | ✅ **DOC GENERATOR** — renders `architecture/contracts/SCHEMA.md` from the schemas; `--check` fails when the committed doc is stale |
| `architecture/tools/contract_status.py` | ✅ **HEALTH CHECK** — one screen: registered ids, schemas vs registry, per-section file/valid/invalid counts, `section_findings` rows, `row_hash persisted`. `--json` for scripting. Exit 1 = real inconsistency |
| `architecture/tools/contract_version.py` | ✅ Contract version read/detect + in-memory migration (`CONTRACT_VERSION`, `MIGRATIONS`); never rewrites the source artifact |
| `architecture/tools/validate_artifact.py` | ✅ Validator CLI (`--section <name>`, `--schema <id>`), exits 1 naming the JSON-pointer field; also runs rules JSON Schema cannot express |
| `architecture/tools/contract_writer.py` | ✅ Single write choke point — `clean`/`write_artifact` validate a `.tmp` sibling before `os.replace`, so no invalid artifact lands |
| `architecture/PLAN.md` | ✅ Active architecture plan — artifact contract layer (schema · version · provenance) |

The architecture document is the floor plan. Owning skill contracts contain the
active room labels and data maps. Shared protocols live under
`architecture/contracts/`; neither is a complete file inventory.

## B. Project Skills + Pipeline Ops (keyword-triggered, in `.hermes/skills/`)

| Skill / File | Triggers On | Notes |
|---|---|---|
| `miniend` | analyze/query/perf.db/ad-hoc exploration | Command center. Holds scope rule, gotchas, exploration routing (absorbed data-investigator Aug 2026) |
| `raccoon-coach` | live trading session coaching | |
| `project-structure` | architecture, component map, embedded section contract, project navigation | Compatibility shim to `architecture/ARCHITECTURE.md`, owning skills' embedded contracts, and bounded focus maps |
| `db-data-pipeline` | ETL, parquet, bar building, rollup, replay import, DuckDB troubleshooting | Lean workflow skill; loads `references/known-issues.md` only for DB/replay issues |
| `run-daily` | full pipeline orchestration | SKILL.md |
| `free-worker-dispatch` | dispatching the opencode free worker team (opencode run --agent, self-contained briefs, destructive-overwrite safety) | Coordinator dispatch playbook; coordinator-scoped (workers use their own skill sets) |
| `opencode files/WORKER_KNOWN_ISSUES.md` | worker-experience / briefing / deliverable frictions | Subagent-facing known issues; consult when a worker hits briefing/destructive-overwrite/deliverable friction |
| `TradingTools/etl/trades_report/PLAN.md` | trades report build plan | Local doc, not a skill |

## C. Data Schema & Query References

| File | Status | What's Inside |
|---|---|---|
| `TradingTools\\data\\perf.db.schema.md` | ✅ **CANONICAL for perf.db** | All 6 tables, column-level, live-verified Aug 2026, regen snippet inside |
| `TradingTools\\miniend\\query-catalog.md` | ✅ canonical for commands | All 6 query commands, params, `refine` post-processor |
| `TradingTools\\miniend\\README.md` | ✅ **CANONICAL SECTION ENTRY** | Current miniend scope, boundaries, data rules, and target entry points |
| `TradingTools\\miniend\\PLAN.md` | ✅ **CANONICAL MIGRATION PLAN** | Small sequential miniend tasks, tests, and completion gates |
| `TradingTools\\miniend\\STATUS.md` | ✅ **CANONICAL STATUS** | Current miniend task, blockers, verified state, and next action |
| `TradingTools\\docs\\templates\\section-plan-template.md` | ✅ current migration template | Reusable README/PLAN/STATUS bundle for every migrated section |
| `TradingTools\\docs\\templates\\section-contract.md` | ✅ **CANONICAL SECTION CONTRACT TEMPLATE** | Purpose, ownership, entry points, data boundaries, verification, and navigation |
| `TradingTools\\etl\\trades_report\\README.md` | ✅ current | Complete pipeline docs, queries + Streamlit components; schema questions → perf.db.schema.md |
| `.hermes\\skills\\db-data-pipeline\\references\\known-issues.md` | ✅ **CANONICAL DB/REPLAY ISSUE CATALOG** | Active/resolved replay ingestion issues, UTC timestamp fixes, rollup caveats, import and verification procedure |
| `TradingTools\\etl\\support_tools\\README.md` | ✅ **REPLAY AUDIT SUPPORT TOOL** | General-purpose NinjaTrader CSV preflight, statuses, CLI, UTC assumptions, and limits |
| `NinjaTrader Data\\NQ Replay data\\KNOWN_ISSUES.md` | 🔗 POINTER ONLY | Source-folder pointer to the canonical DB/replay issue catalog; never edit a duplicate catalog here |
| `pyproject.toml` | ✅ **CANONICAL PYTHON MANIFEST** | Python runtime, dependencies, pytest, Ruff, package and lint configuration |

## C2. miniend time-window sections (uniform template)

> v1 only (`TradingTools/miniend/scripts/`). For the v2 time-window sections
> (`TradingTools v2/scripts/sections/`) start at `architecture/docs/v2-navigation.md`.

Each `TradingTools/miniend/scripts/<window>_open/` section follows the 07-09am
AS-BUILT template: one orchestrator = build -> render -> check; `findings/` =
evidence authority; `reports/` = generated projection; `docs/` = Tier 1 (README +
data contract) and Tier 2 (inventory, feature matrix, grader baseline).
Cross-section runner: `TradingTools/miniend/scripts/orchestrator/run_all.py` /
`run_reports.py`.

| Section | Entry docs | Orchestrator |
|---|---|---|
| `07-09am_open` | `README.md`, `docs/DATA_CONTRACT.md`, `docs/INVENTORY.md`, `docs/FEATURE_MATRIX.md`, `docs/GRADER_BASELINE.md`, `reports/List of info for trading.md` | `run_section.py` (registered in orchestrator) |
| `09-10am_open` | `README.md`, `docs/LIST_OF_TOOLS.md`, `docs/INVENTORY.md`, `docs/DATA_CONTRACT.md`, `docs/FEATURE_MATRIX.md`, `docs/BOX_FLAG_VARIANTS.md`, `docs/PLAN_report_restructure_2026-11-07.md` | `run_section.py` (**the** entrypoint: `STAGES`/`RENDERERS`, `--all/--only/--reports-only/--check/--date`; shared orchestrator mode `section`); stages→`pipelines/`, render→`renderers/`, detectors→`tools/`, reports→`reports/` |
| `10-11am_open` | `docs/EVENT_INVENTORY.md`, `docs/PHASE0_LOCAL_TOOL_AUDIT.md`, `docs/PHASE1_TOOL_VERDICTS.md`, `SHAPE_SCANNER_OVERVIEW.md`, `PLAN.md`, `STATUS.md` (root docs migrate to `docs/` in blueprint phase 5) | `run_section.py` — 3 stages (`length`, `phase`, `shapes`). **Legacy second entrypoint:** `orchestrator/run_reports.py:66` still dispatches `context/late_hour_cli.py` (mode `allflag`), bypassing the runner — fixed in blueprint phase 5 |

Order: 07-09am, 09-10am, 10-11am, 11-12am, 12-1pm.

**Shared opening measurement.** `shared/opening_shape.py` classifies the
first 10 minutes after any anchor (CONTINUATION / V_SHAPE / REV_V_SHAPE /
flat-half) and locates the resistance (opposing) and flow (accepting) bar.
It is clock-free — the anchor is a parameter — and is published for all
eight anchors in `07-09am_open/reports/report_start_of_hour.md` §2b. The
former section-local `09-10am_open/tools/event_0900_0910_patterns.py` is
retired; do not re-add a per-section copy.

## C3. News / sentiment data (shared_features)

| Thing | Path | What it is |
|---|---|---|
| **App** | `TradingTools/miniend/scripts/shared_features/news_sentiment/` | 6-platform daily sentiment for NQ (QQQ proxy), ~31 metrics/day, UTC only |
| **Daily trigger** | `run_daily.py` `[--date YYYY-MM-DD]` `[--no-store]` | all 6 platforms, today (UTC) → `REPORT.md` + DuckDB + `data/*.jsonl` |
| **Historical trigger** | `run_historical.py --date YYYY-MM-DD` | Danelfin + Marketaux only (the only 2 that backfill) |
| **Store** | `TradingTools/data/news_sentiment.duckdb` table `sentiment_daily` (via `store.py --dump`) | **central**, beside the other shared stores; upsert per date+platform; `raw_json` keeps the full row |
| **Sent-i-meter only** | `run_sentimeter.py [--date D] [--check]` | standalone browser trigger — no AI, no other platforms |
| **Authority** | `README.md` (run contract) · `META.json` (machine map) · `FINAL_METRICS.md` (metric decisions) | `REPORT.md` is OUTPUT, regenerated every run |

**Trigger words → this section:** "run the news app", "news tools", "news data",
"store news", "sentiment", "divergence". The product is the **divergence between
lenses** (AI ÷ crowd ÷ news), not any single average. Registered in
`architecture/config/data-sources.json` as `news_sentiment_tool` +
`news_sentiment_store`, so `nav.py --section miniend` resolves it.

**Adoption blueprint (canonical, live):** `SECTION_ORG_ASSESSMENT.md` Part II — the five phases,
their mechanical gates, the R1–R9 production-readiness scorecard, the seven-verdict taxonomy, the
`fp()` parity fingerprint, and the pre-answered questions. **Read it before restructuring any
section.** It also records the measured current state of each section's docs (2026-11-09: the
09-10am entry list above no longer includes `SECTION_HANDOFF.md`, `plan.md`,
`IMPLEMENTATION_PLAN.md` or `docs/retired_2026-10-26/` — those paths are absent from disk and the
09-10am README still points at them; that README is the section's known doc regression).

## D. Trading Workflow Playbooks (`TradingTools\\miniend\\TradingWorkflow\\`)

| File | What's Inside |
|---|---|
| `TradingRuleBook.md` (+ `-index`, `-checklist`) | The rule book — main rules, index, per-session checklist |
| `trade-analysis.md` | How to analyze trades |
| `trading-reference.md` | Trading reference notes |
| `Daily_Events_UTC.md` | Daily market events schedule (UTC) |
| `Trading sessons\\Trading_Index.md` | Session index |
| `Trading sessons\\2026-08-03_NQ_EU.md` | Per-market template — EU (00:00-13:30): slow/range/structural-event rules |
| `Trading sessons\\2026-08-03_NQ_MID.md` | Per-market template — Digestion (13:30-15:00): no-edge zone, discipline-only |
| `Trading sessons\\2026-08-03_NQ_US.md` | Per-market template — US (15:00+): fast/trend/VWAP rules |
| `market-feedback.md` | Market feedback workflow *(contents not yet audited)* |

## F. Session Records & Research (history — NOT instructions)

`TradingTools\\miniend\\daily-checks\\*.md` · `TradingWorkflow\\Feedback\\*.md` (per-session reviews) · `docs\\Ai_Congratulation.md` · `docs\\handoff-method-planning.md` · `docs\\votingModels.md`

## G. Legacy / Duplicates (don't treat as authoritative)

| Path | Issue |
|---|---|
| `.agents\skills\*` (miniend, db-data-pipeline, run-daily) | STALE copies — `.hermes\skills\` versions are newer (e.g. miniend lacks scope rule + absorbed routing) |
| `.clinerules\raccoon-coach.md` (23K) | Pre-migration original; active trimmed version lives in `.hermes\skills\raccoon-coach\` (9.8K) |
| `.clinerules\project-structure.md` | Legacy pointer only; the canonical router is `.hermes/skills/project-structure/SKILL.md` |

## H. opencode Integration (worker agent + coordinator loop)

| File | Agent Use |
|---|---|
| `.opencode/team/{README,contract}.md` | ✅ **opencode team** — task map + role/loop rules (opencode-only; loaded via `instructions[]`) |
| `opencode files/MODEL_LIMITS.md` | ✅ worker model windows + the 128K display fallback |
| `AGENTS.md` | ✅ **ROOT-LOCKED** — auto-loaded into EVERY opencode session; navigation doctrine + hard rules |
| `opencode.json` | ✅ **ROOT-LOCKED** — project config: model pin + `traderwork`/`dex`/`glm` agents + `instructions[]` |
| `.agents/skills/<name>/SKILL.md` | ✅ mirror of `.hermes/skills/` for opencode's `instructions[]` (root-relative paths) |
| `opencode files/OPENCODE_CHECKPOINT.md` | Architecture: both methods, session continuity, file inventory, known bugs |
| `opencode files/COORDINATOR_COST_PLAN.md` | Cost discipline + §14 final state / rollback / remaining optimisation |
| `opencode files/opencode_proxy.py` | Method 2 bridge (OpenAI ↔ opencode session API); capability-proven, not daily |
| `~/.local/share/opencode/opencode.db` | Session + token ledger (read-only) — the cost source of truth |

**Root-lock rule:** `opencode.json`, `AGENTS.md`, and `.agents/skills/` must stay at the
project root — opencode reads them from there and `instructions[]` uses root-relative paths.
(`opencode.json` can *technically* relocate via the `OPENCODE_CONFIG` env var; do not — the
env var must then be set on every invocation or the agent definitions silently vanish.)

> ✅ **SUPERSEDED 2026-12-04 — there is now ONE skill tree.** The mirrors were not identical:
> `.agents/skills/` held 11 dirs (7 of them *newer* than `.hermes/`) and `.clinerules/.agents/`
> held a third set. All copies were consolidated into `.hermes/skills/` (which Hermes loads as
> `skills.external_dirs`), taking the newest version of each skill. `.agents/skills/` is now a
> Windows **junction** → `.hermes/skills/`, so opencode's `.agents/skills/<name>/SKILL.md` paths
> still resolve with zero duplication. **Never re-mirror: edit `.hermes/skills/` and the junction
> serves both readers.** Losing forks are archived in `.hermes/_archive/skills-consolidation-2026-12-04/`.

## 📄 Frontmatter Convention (docs >20K / >200 lines)

Large reference/instruction .md files get YAML frontmatter for navigation and auditing. Not required for small notes/session files.

| File | TOC Added? | Sections / Rules Count |
|---|---|---|
| `TradingRuleBook.md` | ✅ yes | 5 sections, 26 rules |
| `query-catalog.md` | ✅ yes (pending) | 6 query commands |
| `INSTRUCTIONS.md` (this file) | ❌ no (master index, not rule set) | — |

**Threshold for TOC:** >20K bytes or >200 lines. Fields: `toc` (section list), `last_audited`, `rules_count` (if applicable). Keeps human reading unchanged; enables script-level navigation.

## 🐍 Python Environment (READ BEFORE RUNNING ANYTHING)

**All** pipeline / report / dashboard commands use the project venv:

```
E:\1TradingApp\.venv\Scripts\python.exe     ← duckdb, pandas, pyarrow, plotly, streamlit installed
```

- Wherever ANY doc says bare `python` or `streamlit`, substitute this full path.
- Created Aug 2026 via: `uv venv .venv --python 3.11` + `uv pip install --python .venv/Scripts/python.exe duckdb pandas pyarrow plotly streamlit`
- Recreate the same way if broken. Fallback without venv: `uv run --with "duckdb,pandas,pyarrow" python <script>`
- Gotcha: pass Windows-style paths (`E:/...`) to Python args — `/e/...` MSYS paths get mangled to `E:\e\...`.

## 📜 House Rules

1. **perf.db.schema.md is the ONLY schema truth for perf.db.**
2. **Scope rule:** trade answers come ONLY from `E:\1TradingApp\TradingTools\data\` — never Desktop folders.
3. **Update this map** whenever an instruction file is added, moved, or retired.

---
