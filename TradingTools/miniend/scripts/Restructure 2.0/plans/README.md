# plans/ — what is live, what is retired, and why

**Updated 2026-11-16** after Stage 4 (the analysis-tool prototype) completed.

Read this before opening any plan. A retired plan is **not wrong** — it is *spent*:
its content is either implemented, superseded, or deliberately dropped. Retiring keeps
`plans/` to the documents that still change a decision.

---

## 1. What is LIVE (9)

| file | why it is still live |
|---|---|
| `ROADMAP.md` | the master order of Phases 1–4. **Partially built** — see §3 |
| `PLAN5_VARIANT1_ALL_SECTIONS.md` | **the next build task.** All 6 sections in one window |
| `PHASE1_IMPLEMENTATION_PLAN.md` | Phase 1 DB layer. `core/store.py` + `core/parity.py` **exist**; `core/flatten.py` does **not** |
| `PHASE1b_FLATTEN_FIRST_PLAN.md` | the flatten round-trip. **BUILT** — `python -m core.flatten --audit` → `394 files -> 97 family shapes, 0 unpaired` (exit 0). Shape count is 97, not 43 (measured 2026-11-16) |
| `FINAL_PLAN_1-230pm_SECTION.md` | Phase 3 detail. The section **is built** — kept for the port contract |
| `SECTION_BLUEPRINT.md` | the port contract for `10-11am` / `11-12am`. **Still needed** — those two have no `chart/` at all |
| `SECTION_1230_PLANNING_INPUTS.md` | disagreements + evidence behind the 1-230pm choices. Reference only |
| `EVALUATION_MATRIX.md` | how the 5 model proposals were compared. Historical record of a decision |
| `FINAL_PLAN_Phase0_Phase1.md` | early combined Phase 0+1 plan. Largely superseded by `PHASE1_IMPLEMENTATION_PLAN.md` — **candidate to retire next** |

## 2. What is RETIRED (7)

Moved to `retired/`. Do not delete — each is cited by something.

| file | why retired | what replaced it |
|---|---|---|
| `PLAN1_CHART_RENDERING.md` | the chart layer it proposed is built, and the "one shell, many chart modules" shape is in `charttools/` | `charttools/EDITING.md` |
| `PLAN2_ANALYSIS_TOOL_LINES.md` | the line tool is built and shipped; its §4 difficulty rating was wrong and corrected | `charttools/CONTRACT.md` §2 |
| `PLAN3_REVISION_MARKET_FIRST.md` | folded into PLAN4, which is itself retired | `PLAN_UPDATE.md` |
| `PLAN3_TECHNOLOGY_AND_STATE.md` | superseded — LWC 5.3.0 chosen over Plotly, verified | `charttools/vendor/README.md` |
| `PLAN4_AGREED_AND_GAPS.md` | the agreed decisions are all **implemented**. Its open gaps are closed or dropped | `charttools/CONTRACT.md`, `TOOLING.md` |
| `PLAN6_COVERAGE_AUDIT.md` | audit of coverage before the build; the build answered it | `PLAN_UPDATE.md` |
| `PLAN7_PROTOTYPE_IMPLEMENTATION.md` | **executed in full** — all 7 stages shipped | `runs/proto-stage4/PROTOTYPE_ACCEPTANCE.md` |

**Retirement rule:** a plan retires when its acceptance commands pass, or when a later
document supersedes it. Never because it looks old.

---

## 3. The real state of the four phases

Not all built — this is the honest picture, measured 2026-11-16.

| phase | what it needs | measured state |
|---|---|---|
| **1** — DB layer | `core/store.py`, `core/flatten.py`, `core/parity.py` | ⚠️ **PARTIAL.** `store.py` + `parity.py` exist; `store.py --selftest` **passes** (11 tables, no duplicate rows, round-trip OK). `core/flatten.py` **EXISTS** (17,856 B; `--audit` green on 394 files → 97 shapes). `global_processed.duckdb` row counts measured 2026-11-16: `bars` 19,161 · `sessions` 20 · `window_catalog` 6 · `section_findings` 161 · `trend` 320 · `structure` 820; still empty: `spike_events`, `spike_recurrence`, `consumption`, `returns`, `volume_baseline` (reasons in `tools/migrate_derived.py:NO_ADAPTER`) |
| **2** — shared tools | `shared/spike_measurement.py`, registry, adapter | ⚠️ **PARTIAL.** `shared/spike_builder.py` exists and is used by 07-09/09-10/10-11. There is no `shared/spike_measurement.py` and no `core/tool_registry.py` |
| **3** — 1-230pm section | built per the blueprint | ✅ **DONE.** `run_section.py --check` exits **0**; `tests/` present |
| **4** — analysis tool | Variant 1 then 2 | ⚠️ **PROTOTYPE DONE.** 2 of 6 sections wired (1-230pm, 12-1pm). Variant 1 not started |

**Section gates, measured today:**

```
09-10am_open   --check  exit 0
1-230pm_open   --check  exit 0
12-1pm_open    --check  exit 0
```

---

## 4. What is actually left

Three things, in order.

### 4.1 Finish Phase 1 — `core/flatten.py`

The only true gap in Phase 1. `PHASE1b_FLATTEN_FIRST_PLAN.md` is still live because
this is unbuilt. Its acceptance is in that plan:

```
python -m core.flatten --shape 0900_0910        # ROUNDTRIP OK 20/20
python -m core.parity --all                     # PARITY OK 156/156
```

`core/parity.py` already exists and handles the 12-1pm date-keyed bundle correctly
(measured shape, `_extract_for_date`), so this is a smaller job than the plan implies.

### 4.2 Variant 1 — all sections in one window

`PLAN5_VARIANT1_ALL_SECTIONS.md`. **The one you called "easy" — it is, with one catch.**

The 6 windows abut gaplessly 07:00→14:30 on the same clock, same 17 dates, complete
bars. Stacked panes with shared x, not one continuous chart.

**The catch:** 450 × 17 ≈ **448 KB > the 250 KB budget.** The emitter must
**paginate per section**. Widening the file is not an option; narrowing the window is.
That is the only real work in it.

### 4.3 Calibrate the sections — the "20-odd files" question

You said the sections grew from ~7 files to ~20. Measured today:

| section | `chart/` contents | has emitter? |
|---|---|---|
| `07-09am_open` | `build_section_chart.py`, `build_section1_marks.py`, `report_parser.py`, `README_HOW_TO_EDIT.md` | ❌ old plotly |
| `09-10am_open` | `build_0910_chart.py`, `build_section_chart.py`, `render_report_html.py`, `report_parser.py`, `_prev/`, `__pycache__` | ❌ old plotly |
| `10-11am_open` | **no `chart/` at all** | ❌ |
| `11-12am_open` | **no `chart/` at all** | ❌ |
| `12-1pm_open` | `build_1200_payload.py` + payload | ✅ new |
| `1-230pm_open` | `build_1230_chart.py` + payload | ✅ new |

So it is **4 sections to calibrate**, not 6 — and two of those (`10-11`, `11-12`) need a
`chart/` directory created from scratch, which is exactly what `SECTION_BLUEPRINT.md`
is for.

Each one needs: an emitter producing the 10-key payload, and a `--check` gate. No page
changes, no new contract.

---

## 5. Where the rebuilt plan of record lives

| document | what it is |
|---|---|
| `charttools/README.md` | the tool's entry point — what it is, which doc to read |
| `charttools/CONTRACT.md` | the schemas (payload, state, template, measurement) |
| `charttools/EDITING.md` | how to add a section emitter or a second tool |
| `charttools/SERVE.md` | running it; the rAF trap; the CDP harness |
| `charttools/TOOLING.md` | the tool × state-key and section × capability matrices |
| `Restructure 2.0/runs/proto-stage4/PLAN_UPDATE.md` | what shipped vs PLAN7, and the deviations |
| `Restructure 2.0/runs/proto-stage4/PROTOTYPE_ACCEPTANCE.md` | 8 conditions with real output |

**If a live plan disagrees with `charttools/`, `charttools/` wins.** The plans predate
the build; the docs describe what exists.

---

## 6. Candidates to retire next

- `FINAL_PLAN_Phase0_Phase1.md` — largely superseded by `PHASE1_IMPLEMENTATION_PLAN.md`
- `SECTION_1230_PLANNING_INPUTS.md` — its disagreements are resolved; keep only if you
  want the reasoning on record
- `PLAN4_AGREED_AND_GAPS.md` — already retired; cited by `PLAN_UPDATE.md`