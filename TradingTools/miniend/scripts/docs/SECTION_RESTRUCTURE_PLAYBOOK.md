# SECTION RESTRUCTURE PLAYBOOK — run this for every section

**Purpose:** one procedure, repeated per section, so nobody re-plans from scratch.
A section is "flattened" when it looks like the reference shape and adds **no code** to
shared tools.

**Reference shape:** `07-09am_open` (the only fully flattened section as of 2026-11-26).
**Target sequence:** 09-10am → 10-11am → 11-12am → 12-1pm → 1-230pm.
**Owner skill:** `section-retirement` (+ `references/section-restructuring.md`) holds the
mechanical relocation rules. This file holds the **repeatable sequence and the policies**.

**End-to-end umbrella:** `docs/SECTION_PIPELINE.md` — the whole window→detector→DB→chart→
report→restructure chain with the registration points and the current per-section gap audit.
Read it first; **this file is its §6** (evaluation → restructure).

**Open decisions (do not implement until decided):** `docs/START_OF_HOUR_REPORT_OPTIONS.md` —
one shared start-of-hour renderer vs one cross-section report; deferred until the 10-11am
section has been watched through a live session.

All times UTC. Half-open windows. Prices in points.

---

## 0. The two policies that make this repeatable

### P-A · Documentation placement

A fact belongs where its **subject lives**, not where it was discovered. The forcing reason
is navigation: with six sections each holding a `docs/` folder, a reader hunting one fact
opens six directories. **One place — `scripts/docs/` — beats six.**

| Kind of fact | Home | Example |
|---|---|---|
| how a **shared tool** works, its flags, its schema | `scripts/docs/` or the tool's own README | `shared/smc_events.py` fractal/box semantics |
| what a **section's window** contains, its report index | section: `README.md` + `docs/REPORT_INDEX.md` | 09-10am is 09:00–10:00, 60 bars |
| a **historical** audit, gap analysis, migration plan, design doc | `scripts/docs/archive/<section>/` | `V2_DESIGN.md`, `GAP_ANALYSIS_vs_07-09am.md` |
| a **live defect** | `scripts/docs/KNOWN_ISSUES.md` | dup evidence roots, mixed date formats |

**Section-level docs are capped at two:** `README.md` (at section root) and
`docs/REPORT_INDEX.md` (indexes that section's generated reports). Anything else in
`docs/` is archived or absorbed. A section with 14 docs is not documented, it is hoarded.

### P-B · The chart layer is not a section's job

A section contributes a **payload emitter** and a **layer list**. It never owns a page.

| delete from the section | replaced by |
|---|---|
| `*.html` (chart output, entry pages, `_prev/`) | `charttools/pages/spike_chart.html?section=<name>` |
| `build_*_chart.py` (plotly/HTML writer) | `chart/build_<nnnn>_payload.py` → `emit(cfg)` |
| `render_report_html.py` | the chart tool |
| `report_parser.py` (if only the HTML writer used it) | the payload emitter |

**Order matters:** delete the section chart **only after** the global chart renders the
section. Until then the legacy page is the fallback, not dead weight.

---

## 1. The eight phases (same for every section)

### Phase 0 — Baseline, before touching anything

```bash
<venv>/python <section>/run_section.py --check        > "$TMPDIR/base_check.log" 2>&1; echo "EXIT=$?"
<venv>/python -m pytest <section>/tests/ -q           > "$TMPDIR/base_pytest.log" 2>&1; echo "EXIT=$?"
```
Record both exit codes in the section's plan. **A pre-existing red is captured as
pre-existing** and is never repaired mid-restructure.

### Phase 1 — Inventory and classify

1. `find <section> -type f` → write the list into the plan as a disposition table.
2. Classify every `.py` (skill: pinned / relocatable / orphaned) and every `.md`
   (policy P-A) and every `.html` (policy P-B).
3. Grep for **name-based resolvers** before moving anything:
   `RUNNERS|STAGES|RENDERERS|spec_from_file_location|subprocess.*\.py`
4. **Count, don't estimate.** `findings/*.json`, `event_data/**/*.json`, docs, html,
   modules. The census in `section.meta.json` is a claim to verify, not a fact.

### Phase 2 — Evidence into the DB (the JSON sprawl)

A section that stores `event_data/<family>/<date>.json` for 7 families × 19 dates holds
~130+ files where the reference section holds DB rows. **The store is
`TradingTools/data/global_processed.duckdb`, not `replaydata.duckdb`, and not a folder.**

**The two-database split — get this right before anything else:**

| db | role | access |
|---|---|---|
| `replaydata.duckdb` (322 MB) | **raw bars only** (bars_1min/5sec/15sec/1sec, l2_snapshots, `_raw` twins) | **read-only, never written** |
| `global_processed.duckdb` (17 MB) | **processed/derived** — `section_findings`, market_features*, spike_recurrence, structure, market_grades | written by **`core/store.py`**, the single writer |

- **`section_findings` already exists** — 465 rows. **Do not create it and do not invent a
  second table.** Measured schema:
  `PK (section_id, tool, session_date, window_name)` + `payload, source_tool, tool_version,
  config_hash, derived_at_utc`. The grain is **one row per session, payload nested**.
- **Write through `core/store.py`** (`write` / `read_rows` / `row_hash`). It is the single
  writer; a new accessor module is a second writer for the same table and the exact defect
  a flatten exists to remove.
- **Copy the established pattern, do not design one**: `07-09am_open/pipelines/coverage_check.py`
  writes one row per session then *gates* on it; `migrate_soh_findings.py` is the
  file→`section_findings` migration template.
- **Keep local only where the reference section keeps local.** "Most goes to the DB" is not
  "all" — record what stayed a file and why.
- **Repoint readers in one pass, then assert non-zero session counts.** A reader left on the
  old path does not raise — it `continue`s and writes a plausible empty result.
- A report living inside an evidence folder (`event_data/reports/*.md`) is misfiled:
  move to `reports/` or delete if superseded.
- **Do not migrate every section at once.** Sections migrate one at a time; the reference
  section stays green throughout.


### Phase 3 — Docs flatten (policy P-A)

1. Write `docs/REPORT_INDEX.md` — one row per generated report: what it answers, its
   source evidence, its regenerate command.
2. Move historical docs to `scripts/docs/archive/<section>/`. **Move, never delete** —
   they are the audit trail for why the section looks like it does.
3. Sweep every remaining doc for references to moved/deleted files. Only two kinds are
   bugs: a row asserting a file **exists**, and a **run instruction** naming a deleted
   script. Historical mentions are correct history — keep them.
4. Cross-section facts found in a section doc → relift into `scripts/docs/`.

### Phase 4 — Chart handoff (policy P-B)

1. Write `chart/build_<nnnn>_payload.py` from the reference emitter, changing **only**
   the window/buffer/section name.
2. `section.meta.json`: `chart.status` → `payload_emitter`, `chart.source` → the emitter.
3. Add the section to `charttools/sections/registry.json` (`buffer_min`, `bars_per_date`).
4. **Verify the global chart renders it** before deleting anything:
   `?section=<name>` loads, panes ≥ 17, no MISSING notes.
5. Then delete the legacy chart files and every `*.html` in the section.

### Phase 5 — Tool retirement (skill: the section-boundary test)

For every file in `tools/`, ask two questions **before** writing anything:

1. Is every anchor inside this section's declared window (read `LO, HI` from code)?
2. Is it an **extension** of a shared tool (imports it, runs it on this section's
   anchors → KEEP) or a **comparison about** a shared tool (imports it as a test subject
   at a foreign anchor → DELETE)?

Retire into `<section>/.retired/` with a `SUPERSEDED`/`RETIRED` header. Never delete
outright; the archive is what answers "did we lose a script?" later.

### Phase 6 — Verify at the layer you actually ran

| gate | proves | command |
|---|---|---|
| syntax | it parses | `python tools/verify_section_compiles.py <section> --clean` |
| tests | helpers still load | `pytest <section>/tests/ -q` |
| section check | evidence/report freshness | `run_section.py --check` |
| full rebuild | stages + renderers + paths | `run_section.py` → **capture `$?` via a file, not a pipe** |
| idempotency | content is a function of evidence | render twice, `sha256` compare |
| no duplicate roots | one `findings/` only | `find <section> -type d -name findings` |
| external | siblings still green | project runner over all sections |

**Never report "verified" without naming the layer.** A green `--reports-only` is not a
rebuild — it skips every stage.

### Phase 7 — Commit, one section per commit

Stage deliberately, inspect what `-A` would sweep, confirm no `.duckdb`/cache files,
then commit with the census before/after in the message.

---

## 2. The per-section checklist (copy this table, fill it in)

| # | check | 09-10am | 10-11am | 11-12am | 12-1pm | 1-230pm |
|---|---|---|---|---|---|---|
| 1 | baseline `--check` exit | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | baseline `pytest` exit | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | docs ≤ 2 | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | `docs/REPORT_INDEX.md` written | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | `event_data/` per-date JSON aggregated | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | zero `*.html` in section | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | `chart.status = payload_emitter` | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | registry entry + `buffer_min` | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | `?section=` renders from global chart | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | `tools/` boundary test applied | ☐ | ☐ | ☐ | ☐ | ☐ |
| 11 | legacy archive `.retired/` populated | ☐ | ☐ | ☐ | ☐ | ☐ |
| 12 | full rebuild exit 0 | ☐ | ☐ | ☐ | ☐ | ☐ |
| 13 | idempotent across two renders | ☐ | ☐ | ☐ | ☐ | ☐ |
| 14 | exactly one `findings/` root | ☐ | ☐ | ☐ | ☐ | ☐ |
| 15 | sibling sections still `--check` green | ☐ | ☐ | ☐ | ☐ | ☐ |

**A section is flat when all 15 are ticked.** Anything less is a partially-moved section,
which is worse than an untouched one.

---

## 3. What "similar to 07-09am" means, measurably

| axis | reference (07-09am) | a flattened section must match |
|---|---|---|
| root files | `run_section.py`, `README.md`, `section.meta.json` | exactly these 3 |
| docs | 2 (`README.md` + `docs/REPORT_INDEX.md`) | ≤ 2 |
| chart | `chart/build_*_payload.py` + payload json | emitter only, no html |
| html anywhere | none in `chart/`; 2 legacy in `reports/` (scheduled for retirement) | zero, or named as legacy |
| evidence | `findings/*.json` aggregates | aggregates, not per-date |
| stages | explicit `stages[]` in meta | same |
| renderers | `render_shared_*` + one section renderer | same set |

---

## 4. Traps that already cost time (carried over, do not rediscover)

- Moving a module one level deeper moves its **outputs** — `HERE / "findings"` becomes
  `HERE.parent / "findings"`. Audit `OUT`/`SNAP`/`DEST`, not just imports.
- `parents[N]` breaks silently. Print `parents[i].name` and confirm.
- A generator whose inputs vanish writes a **silent empty result**, not an error. An empty
  manifest is a claim about the generator, never about the data.
- `py_compile` needs a real `cfile` — `os.devnull` fails on Windows and reads as corruption.
- `cmd | tail` throws away the exit code. Redirect to a file, then `echo $?`.
- Don't diff regenerated output against `HEAD` — the working tree is already dirty. Prove
  a move by **idempotency** (render twice, hash).
- A purge loop that deletes generated files must be fenced and proven by planting both a
  stale generated file and a foreign note.

🦝 *Raccoon note: fifteen ticks and a two-doc ceiling. That is the whole trick — same
fifteen ticks for every section, forever, so nobody ever plans this twice.*
