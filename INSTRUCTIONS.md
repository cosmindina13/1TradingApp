# 🗺️ 1TradingApp — Instruction & Doc Map

> **Master index** of every file in this app that carries instructions, rules, schemas, or playbooks.
> Last audited: **2026-09-20 UTC**. When you add/remove an instruction-bearing file, update this list.
> Purpose: the agent should NEVER have to re-explore the app to find where instructions live.
>
> **Root architecture:** `ARCHITECTURE.md` is the stable component map and agent-navigation contract.
> **Contract hub:** `architecture-contracts/` contains the temporary active section contracts and catalog policy.
> **Current architecture work:** `PLAN.md` and `STATUS.md` track the active architecture task.

---

## How Instructions Load (mechanics)

| Layer | Location | Loads When |
|---|---|---|
| Global persona | `C:\Users\cosmin\AppData\Local\hermes\SOUL.md` | Every session (all projects) |
| Project context | `E:\1TradingApp\.hermes.md` | Every session in this project |
| Skills (behavioral) | `E:\1TradingApp\.hermes\skills\<name>\SKILL.md` | Keyword-triggered, on demand |
| Reference docs | various (indexed below) | Only when pointed at — this map is the pointer |

## Section Plan Convention

Every active application responsibility has a contract in the temporary root
hub `architecture-contracts/`. The hub index is the canonical entry:

- `architecture-contracts/README.md` — active sections, exclusions, and retrieval order
- `architecture-contracts/<section>.md` — purpose, ownership, data map, entry points, relationships, invariants, and verification
- `architecture-contracts/CATALOG_POLICY.md` — future generated script-reference policy

A section may later receive `PLAN.md`, `STATUS.md`, `docs/`, and `tests/` when
work begins or ownership is moved. Do not create those files in advance and do
not scan a whole section to select a bounded task. The reusable template
`TradingTools/docs/templates/section-contract.md` remains available for future
contracts, but the root hub is canonical during this architecture trial.

## A. Root Architecture, Contract Hub, and Work State

| File | Agent Use |
|---|---|
| `ARCHITECTURE.md` | ✅ **CANONICAL COMPONENT MAP** — stable boundaries, data flow, authority, and navigation |
| `architecture-contracts/README.md` | ✅ **CANONICAL CONTRACT INDEX** — active sections, exclusions, and AI retrieval sequence |
| `architecture-contracts/db-data-pipeline.md` | ✅ Market-data ingestion, stores, ownership, and verification |
| `architecture-contracts/daily-events.md` | ✅ Event measurement, phase research, and findings |
| `architecture-contracts/miniend.md` | ✅ Agent-facing commands, query routing, and workflow orchestration |
| `architecture-contracts/raccoon-coach.md` | ✅ Locked live coaching, session startup, and playbook guidance |
| `architecture-contracts/CATALOG_POLICY.md` | ✅ Policy for a future generated script catalog and optional DB-backed index |
| `DEVELOPMENT.md` | ✅ Git orientation, seeds, focus-map retrieval, and end-of-task verification |
| `PLAN.md` | ✅ Current architecture task and next bounded action |
| `STATUS.md` | ✅ Current architecture state, blockers, verified result, and next action |

The architecture document is the floor plan. The contract hub contains the
active room labels and data maps. It is not a complete file inventory.

## B. Project Skills + Pipeline Ops (keyword-triggered, in `.hermes/skills/`)

| Skill / File | Triggers On | Notes |
|---|---|---|
| `miniend` | analyze/query/perf.db/ad-hoc exploration | Command center. Holds scope rule, gotchas, exploration routing (absorbed data-investigator Aug 2026) |
| `raccoon-coach` | live trading session coaching | |
| `project-structure` | architecture, component map, section contract, project navigation | Tiny router to `ARCHITECTURE.md`, section contracts, and generated focus maps |
| `db-data-pipeline` | ETL, parquet, bar building, rollup, replay import, DuckDB troubleshooting | Lean workflow skill; loads `references/known-issues.md` only for DB/replay issues |
| `run-daily` | full pipeline orchestration | SKILL.md |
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
| `.clinerules\project-structure.md` | Identical content migrated into `.hermes\skills\project-structure\SKILL.md` |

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
