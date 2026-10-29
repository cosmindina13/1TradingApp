# 🗺️ 1TradingApp — Instruction & Doc Map

> **Master index** of every file in this app that carries instructions, rules, schemas, or playbooks.
> Last audited: **2026-09-20 UTC**. When you add/remove an instruction-bearing file, update this list.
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
| `architecture/contracts/AI_NAVIGATION.md` | ✅ Three-step AI routing and automation boundary |
| `architecture/contracts/PATH_RESOLVER.md` | ✅ Canonical section-scoped path/data resolver, cache rules, CLI, and Python usage |
| `architecture/contracts/SEED_PROTOCOL.md` | ✅ Shared seed/focus-map contract and command surface |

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

Each `TradingTools/miniend/scripts/<window>_open/` section follows the 07-09am
AS-BUILT template: one orchestrator = build -> render -> check; `findings/` =
evidence authority; `reports/` = generated projection; `docs/` = Tier 1 (README +
data contract) and Tier 2 (inventory, feature matrix, grader baseline).
Cross-section runner: `TradingTools/miniend/scripts/orchestrator/run_all.py` /
`run_reports.py`.

| Section | Entry docs | Orchestrator |
|---|---|---|
| `07-09am_open` | `README.md`, `docs/DATA_CONTRACT.md`, `docs/INVENTORY.md`, `docs/FEATURE_MATRIX.md`, `docs/GRADER_BASELINE.md`, `reports/List of info for trading.md` | `run_section.py` (registered in orchestrator) |
| `09-10am_open` | `README.md`, `docs/LIST_OF_TOOLS.md`, `docs/INVENTORY.md`, `docs/DATA_CONTRACT.md`, `docs/FEATURE_MATRIX.md`, `docs/retired_2026-10-26/SECTION_HANDOFF.md`, `plan.md`, `IMPLEMENTATION_PLAN.md` | `run_section.py` (**the** entrypoint: `STAGES`/`RENDERERS`, `--all/--only/--reports-only/--check/--date`; shared orchestrator mode `section`); stages→`pipelines/`, render→`renderers/`, detectors→`tools/`, reports→`reports/` |

Order: 07-09am, 09-10am, 10-11am, 11-12am, 12-1pm. The 09-10am section is the
current clarity target: docs added plus a per-section orchestrator (verified
`--check` green), still converging toward the 07-09am folder shape (reports/,
renderers/, pipelines/).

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

> ⚠️ **CORRECTION 2026-10-24 — section G is stale on this point.** Section G lists
> `.agents/skills/*` as "STALE copies". **Measured: all 7 mirrors in `.agents/skills/` are
> byte-identical (md5) to `.hermes/skills/`** — it is a *maintained mirror*, not old copies.
> `.clinerules/.agents/skills/` is a third identical copy. Treat `.hermes/skills/` as the
> source of truth and re-mirror after editing a skill; diff before trusting a copy.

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
