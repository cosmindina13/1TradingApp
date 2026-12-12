# SECTION PIPELINE — the whole picture, one file

**Status: AS-BUILT | written 2026-11-29 · all times UTC, half-open windows**

This is the **only** end-to-end runbook for adding a new `miniend/scripts/<window>_open/`
section, or bringing an existing one up to the flat reference shape. It chains the six
existing phase documents instead of restating them — each stage below names the doc that
owns its detail. Read this file first; open the phase doc only for the stage you are on.

> Reference shape = `07-09am_open` (fully flat). Working target = `09-10am_open`
> (flat + DB evidence + global chart). Next in the queue = `10-11am_open`.

---

## 0. The pipeline in one table

| # | Stage | Question it settles | Owner doc | Artifact |
|---|---|---|---|---|
| 1 | **Window** | what clock minutes does this section own, and what is its ±15 buffer | this file §1 + `SCANNER_INDUCTION_GUIDE.md` §2.2, §5.3 | `section.meta.json` → `window_min`, `bars_per_date`; `registry.json` → `buffer_min` |
| 2 | **Detectors / tools** | what is measured, and does the code live in `shared/` or the section | `SCANNER_INDUCTION_GUIDE.md` §3, §4; `SECTION_BLUEPRINT.md` "Local vs shared" | `tools/*.py`, `pipelines/*.py`, `shared/*.py` |
| 3 | **Evidence / storage** | where the authority lives — DB rows vs files | this file §3 + `SECTION_RESTRUCTURE_PLAYBOOK.md` Phase 2 | `section_findings` rows via `core/store.py`, or `findings/*.json` |
| 4 | **Chart** | how it appears on the one global page | this file §4 + `SECTION_RESTRUCTURE_PLAYBOOK.md` Phase 4 | `charttools/sections/<section>/` emitter + `registry.json` + `SECTION_PAYLOADS` |
| 5 | **Reports** | what generated Markdown exists and how it regenerates | this file §5 + `SECTION_TEMPLATE.md` | `reports/*.md`, `docs/REPORT_INDEX.md` |
| 6 | **Evaluation → restructure** | is it flat, and did the flatten break anything | `SECTION_RESTRUCTURE_PLAYBOOK.md` (8 phases, 15 ticks) | the 15-tick checklist in the section plan |

**The four hard rules that outrank everything below**

1. One entrypoint: `run_section.py`. No second runner, no subfolder runner.
2. `reports/` is **OUTPUT ONLY**; evidence is regenerated, never hand-edited.
3. Every rate carries numerator **and** denominator. Zero is a result.
4. Never delete — retire into `.retired/` with a `SUPERSEDED`/`RETIRED` header.

---

## 1. Stage — Window and buffer (do this first, in writing)

A section is a **half-open** clock window plus a context ring on each side.

| field | where | rule |
|---|---|---|
| `window_min` | `section.meta.json` + `charttools/sections/registry.json` | `[LO, HI]` as minutes past UTC midnight. 10-11am = `[600, 660]` |
| `bars_per_date` | same two files | section minutes on 1min bars, **excluding** buffer |
| `buffer_min` | `charttools/sections/registry.json` only | **15** for every section today. Chart bars = `bars_per_date + 2×buffer` |
| context ring | chart emitter + `pipelines/build_context_buffer.py` (if the section wants a stored copy) | ±15 min, **read-only**: never feeds a detector or a rate |

**Two traps, both already paid for:**

- **The section window is not the chart window.** 09-10am publishes a 60-min section but its
  chart x-domain is 08:15–10:15 (`X0_MIN`/`X1_MIN`), 45 min lead-in. The payload carries
  `window_min` (section) **and** `x_domain_min` (drawable). Never assume they're equal.
- **Load the whole day, ship only the domain.** A spike at the first minute of the window
  still needs trailing context; the *detector* walks the whole day, the *payload* ships the
  domain only.
- A `shared/` module must take every window as a **required keyword argument**. A default
  clock is how one section silently measures another section's hour.

---

## 2. Stage — Detectors and tools

Lifecycle, in order: design → **tests first** → minimal implementation → pilot → full study
→ normalize → validate/document → **freeze**. Detail: `SCANNER_INDUCTION_GUIDE.md` §4.

Placement decision (`SECTION_BLUEPRINT.md`, "Local vs shared"):

| the code is… | goes to |
|---|---|
| a general primitive any section would want (anchors, legs, zigzag, SMC, spikes) | `scripts/shared/` |
| calibrated thresholds, a bucket vocabulary, a window table tuned to *this* hour | the section's `tools/` |
| a thin adapter that hands the section's clock to a shared module | the section's `pipelines/` |

**Section-locked is a deliberate verdict, not laziness** — record it in the README table
"tool | why it is NOT in `shared/`". The 10-11am README already does this correctly for all
eight of its tools.

Rule of thumb from the playbook Phase 5: an **extension** of a shared tool (imports it, runs
it on this section's anchors) keeps living in the section; a **comparison about** a shared
tool (imports it as a test subject at a foreign anchor) is not this section's code.

---

## 3. Stage — Evidence and storage

**Two databases. Get this right before anything else.**

| db | role | access |
|---|---|---|
| `data/replaydata.duckdb` | **raw bars only** (`bars_1min`/`bars_5sec`/`bars_15sec`, L2) | **read-only, never written** |
| `data/global_processed.duckdb` | processed/derived — `section_findings`, features, spikes, grades | written only through **`scripts/core/store.py`** |

**`section_findings` already exists. Do not create a second table.**

- Grain: **one row per `(section_id, tool, session_date, window_name)`**, whole family
  payload nested in `payload`.
- Columns: `payload, source_tool, tool_version, config_hash, derived_at_utc`.
- API: `store.write_finding(...)`, `store.read_rows(table, **filters)`, `store.row_hash(...)`.
  `core/store.py` is the single writer; a new accessor module is the exact defect a flatten
  exists to remove.
- Copy the established patterns — do not design one:
  - writer-then-gate: `07-09am_open/pipelines/coverage_check.py`
  - file → row migration: `09-10am_open/pipelines/migrate_0910_findings.py`

**What legitimately stays a file** (record the reason, don't migrate "everything"):

| stays local | why |
|---|---|
| cross-day aggregates (`findings/*_all.json`) | section-wide, not per-date, so no `session_date` grain |
| context/buffer JSON (`findings/context_buffer.json`, `context_diagnostics.json`) | read-only context, never a detector input |
| hand-made INPUTS (e.g. 10-11am `context/`, `volume_filter_09_11.json`) | sources, not tool output — must never be flattened into tables |
| `reports/` | generated output |

Repoint readers **in one pass**, then assert a non-zero session count. A reader left on an
old path does not raise — it `continue`s and writes a plausible empty result.

---

## 4. Stage — Chart (one global page; a section never owns a page)

The page is `charttools/pages/spike_chart.html`. A section contributes a **payload emitter**
and a **feature list**, nothing else.

Three registration points — all three, or the section is invisible:

| # | file | what to add |
|---|---|---|
| 1 | `charttools/sections/<section>/build_<nnnn>_payload.py` | the emitter. Reference: `12-1pm_open/chart/build_1200_payload.py`; newest: `charttools/sections/09-10am_open/build_0910_payload.py` |
| 2 | `charttools/sections/registry.json` → `sections.<section>` | `window_min`, `bars_per_date`, `buffer_min`, `chart.status: "payload_emitter"`, `chart.source`, `features[]` |
| 3 | `charttools/pages/spike_chart.html` → `SECTION_PAYLOADS` | one line: `'<section>': '../sections/<section>/<nnnn>_chart_payload.json'` |

**Emitter contract** (each item is a measured requirement, not taste):

- Schema `miniend.chart_payload/1`, 16 keys; `series[]` + `minutes[]` are mandatory or the
  page refuses the payload (`payload has no series/minutes`).
- `SPIKE_X` **imported** from `shared/spike_builder`, never restated as a literal.
- Payload budget asserted in code: 250 KB target, **400 KB hard fail** — print the checks
  dict so a bad run is visible instead of silent.
- Bands come from the section's **own published findings**; no published window ⇒ `bands: []`.
  A zero is a result, never an invented window.
- `payload.section` must equal the registry key, and `payload.focus` echoes the session drawn.

**Verification, in this order** — never delete a legacy chart before step 3 passes:

1. `python <emitter>` exits 0 and prints its budget.
2. `python charttools/sections/check_registry.py` is clean.
3. `spike_chart.html?section=<section>` over **http** (not `file://`) loads: pane count ≥ 17,
   zero `MISSING` notes, log line `section: loaded <section> · N sessions`.
4. *Then* delete legacy `*.html`, `build_*_chart.py`, `render_report_html.py`.

**`SECTION_PAYLOADS` is the whole gate.** A section missing from that map logs
`unknown "<section>" — keeping inline` and silently renders *another* section's payload.
That is the single most expensive silent failure in this pipeline.

---

## 5. Stage — Reports

Two kinds, both generated, both listed in `docs/REPORT_INDEX.md`:

| kind | producer | example |
|---|---|---|
| section report | `renderers/compose_report.py`, one chapter per stage | `reports/10-11am.md` |
| shared-tool report | `renderers/render_shared_*.py` — renderer-only, no JSON evidence | `09-10am` has 4: `shared_event_phase`, `shared_legs`, `shared_smc_events`, `shared_spike_recurrence` |
| spike measurements | standalone: `pipelines/spike_measurements.py` then `renderers/render_spike_measurements.py` — **deliberately not a `run_section.py` stage** | `reports/10-11am_spike_measurements.md` |

`docs/REPORT_INDEX.md` row format (the only doc a section gets besides its README):

`| # | file | question it answers | evidence source | regenerate command |`

Plus the freshness rule: `run_section.py --check` walks `ALL_REPORTS` and exits **2** when a
report's mtime is older than its evidence beyond the 2-second same-run grace. Standalone
`shared_*` and spike reports are not freshness-gated — re-run them when their bars change.

One hand-maintained file per section is allowed (`09-10am Explained.md`,
`10-11am Report summery and notes 10-11am.md`) — name it in the index as hand-maintained so
no one hunts for its generator.

---

## 6. Stage — Evaluation, then restructure

Evaluation happens **before** flattening, so the numbers you validate are the numbers the
restructure must preserve. Then run `SECTION_RESTRUCTURE_PLAYBOOK.md` unchanged:

0 Baseline (`--check` + `pytest`, record exit codes — a pre-existing red is pre-existing)
1 Inventory and classify · 2 Evidence into the DB · 3 Docs flatten · 4 Chart handoff
5 Tool retirement · 6 Verify at the layer you ran · 7 One commit per section

**Documentation ceiling: 2 docs per section.** `README.md` + `docs/REPORT_INDEX.md`.
Everything else moves to `scripts/docs/archive/<section>/` (**move, never delete**).

A section is flat when all **15 ticks** in the playbook §2 are ticked. A half-moved section
is worse than an untouched one.

---

## 7. `10-11am_open` — measured gap audit (2026-11-29)

Baseline captured today: `run_section.py --check` → **EXIT 0**
(`[check] OK at 2026-11-29T05:22:32+00:00`). No pre-existing red, so the work below is pure
relocation + wiring.

| # | gap | measured evidence | fix | tick |
|---|---|---|---|---|
| G1 | **Invisible on the global chart** | `SECTION_PAYLOADS` in `spike_chart.html` has only `07-09am_open`, `09-10am_open`, `1-230pm_open` | add the one line; verify `?section=10-11am_open` | 9 |
| G2 | **Emitter lives in the section** | `chart.source = 10-11am_open/chart/build_1010_payload.py`; file on disk at `10-11am_open/chart/` | move to `charttools/sections/10-11am_open/build_1010_payload.py`, repoint `registry.json` + `section.meta.json` | 7 |
| G3 | **No DB evidence** | `grep -rn "core.store\|section_findings\|write_finding"` in the section → **0 hits**; 60 files in `findings/` | write through `core/store.py` (`tool` per family), migrate with a `migrate_1011_findings.py` modelled on 09-10am's | 5 |
| G4 | **No `docs/REPORT_INDEX.md`** | `docs/` holds **10 files**; ceiling is 2 | write the index, archive the other 8 to `scripts/docs/archive/10-11am/` | 3, 4 |
| G5 | ~~Docs claim files that don't exist~~ **CLOSED — no defect** | all three README rows verified present: `context/findings/{late_hour_movement,market_movement,resistance_outcome}_all.json` (plus `.md`). The original "no `context/` dir" claim was **my audit's error**: `find -maxdepth 2` cannot see `context/findings/x.json` at depth 3 | none — README is accurate. Lesson: a census must use `find <section> -type f` with **no depth cap** | — |
| G6 | **No shared-tool reports** | `renderers/` = `compose_report.py` + `render_spike_measurements.py` only; 09-10am has 4 `render_shared_*` | add the ones its windows can support, list them in the index | 4 |
| G7 | **`Restructure plan.txt` at section root** | root should hold exactly `run_section.py`, `README.md`, `section.meta.json` | absorb into the plan, move to archive | 1 |
| G8 | **`docs/EVENT_INVENTORY.md` marked "legacy" layout** | `section.meta.json` → `docs.required.section_index_layout: "legacy"` | fold into the README/REPORT_INDEX pair per P-A | 3 |
| G9 | **`--reports-only` is NOT idempotent** (found 2026-11-29, not in the original audit) | two consecutive runs give different `sha256` for `reports/10-11am.md`: `renderers/compose_report.py:338` stamps `**Generated:** {utc_now()}`. Reference 09-10am has no such line | drop the timestamp line so content is a function of evidence, then the sha256 gate can pass | 6 |

**Not a gap:** sign convention, `_open` folder naming, `stage` list
(`length · phase · shapes · late_hour · start_of_hour`), the standalone spike report, and the
"why not in `shared/`" table are all already correct and match the reference.

---

## 8. The ordered work queue (implementation, when green-lit)

Each step is independently verifiable; stop and re-run `--check` between steps.

1. **G1 — chart visibility** (5 min, no code moved). Add the `SECTION_PAYLOADS` line, serve
   over http, confirm `?section=10-11am_open` loads with ≥17 panes. Acceptance: the page log
   says `section: loaded 10-11am_open · 17 sessions`.
2. **G2 — emitter relocation** to `charttools/sections/10-11am_open/`, repoint both metas.
   Acceptance: emitter still prints its budget; step 1 still loads.
3. **G3 — DB evidence** via `core/store.py` + migration, readers repointed in one pass.
   Acceptance: `SELECT count(DISTINCT session_date) FROM section_findings WHERE
   section_id='10-11am_open'` = 17, and `--check` still 0.
4. **G6 → G4 — reports and docs** (shared renderers, then `REPORT_INDEX.md`, archive 8 docs).
   Acceptance: docs ≤ 2; every index row's regenerate command runs.
5. **G5, G7, G8 — doc truth sweep + root hygiene.** Acceptance: no doc asserts a missing file.
6. **Full flat gate** — the 15-tick table, then one commit.

---

## 9. Traps (carried, do not rediscover)

- Moving a module one level deeper moves its **outputs**: `HERE/"findings"` becomes
  `HERE.parent/"findings"`. Audit `OUT`/`SNAP`/`DEST`, not just imports.
- `parents[N]` breaks silently — print `parents[i].name` and confirm.
- `cmd | tail` throws away the exit code. Redirect to a file, then `echo $?`.
- Don't diff regenerated output against `HEAD` — prove a move by **idempotency** (render
  twice, `sha256`).
- A generator whose inputs vanish writes a **silent empty result**, not an error. An empty
  manifest is a claim about the generator, never about the data.
- Never report "verified" without naming the layer: bytes · DOM · pixels.

🦝 *One file, six stages, fifteen ticks. The wandering was never the data — it was the
missing map. This is the map; the rest is just pushing the bins.*
