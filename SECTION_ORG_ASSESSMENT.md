# Section A — 07-09am_open (§1.2 ratings)
| Axis | Score | One-line justification |
|---|---|---|
| **Discoverability** | **3** | `README.md` is at the root and opens with a "read in this order" table, but item #4 of that table (`List_of_filters.md`) and almost every script path it names do not exist at the stated location. |
| **Doc clarity** | **3** | Docs are unusually rich (denominators, "do not claim" lists, round-hour-artifact warnings) yet contradict reality: `docs/FEATURE_MATRIX.md` row 19 declares `07-09am_open/run_section.py` **NOT BUILT** while it exists and works, and row 10 states *"there is no `../shared/query.py`"* while `shared/query.py` is present. |
| **Structure coherence** | **3** | The layered intent (`pipelines/` = stages, `renderers/` = output, `findings/` = evidence, `reports/` = output, `render_parts/` = renderer internals) is right, but two near-identical renderer packages (`report_parts/` and `report_parts_main/`) and executable `.py` + trade `.csv` files living inside `docs/Tutorials/` break the layering. |
| **Signal-to-noise** | **2** | `docs/prediction_protocol/` holds three dated near-copies (2026-09-17, 09-18, 10-01) of the same six-file set; `docs/INVENTORY.md` has **two separate `## 6.` sections** plus a `## 6. CORRECTION` that supersedes §3.3; `reports/` ships a hand-copied duplicate `List of info for trading -  safe Copy.md`. |
| **Data-to-feedback path** | **4** | Genuinely good: `reports/07-09am.html` is named as *"the main report — start here"*, and `findings/07-09am_scan.json` is the single machine authority every report is a projection of. Cost: a second "start here" (`reports/07_00am_opening_index.md`) competes for the opening window. |
| **AI onboarding cost** | **2** | README asks for 6 files before productivity, `INVENTORY.md` is 441 lines with an in-place correction history, and the AI must first *verify* that the paths it was given exist — the doc↔filesystem drift costs a round of `ls` before any work starts. |
# Section B — 09-10am_open (§2.2 ratings)
| Axis | Score | One-line justification |
|---|---|---|
| **Discoverability** | **4** | `README.md` line 6 is literally `## ▶ RUN THIS SECTION — one command`, immediately followed by the command and a five-row flag table; `docs/SECTION_HANDOFF.md` opens with a numbered "Start here" list that names the storage authority in 7 lines. |
| **Doc clarity** | **4** | Four small docs with one job each — inventory (identifiers/thresholds/owners), contract (storage layout), matrix (reuse boundaries), handoff (state) — 541 lines total. Minus: `SECTION_HANDOFF.md` says the London sell scan terminates on **2/17** sessions while `README.md` says **11/17 confirmed**, and `EVENT_DATA_CONTRACT.md` is still stamped `Status: Proposed repository layout`. |
| **Structure coherence** | **4** | `event_data/normalized/<module>/<date>.json` is an unambiguous per-module/per-session authority, mirrored by `manifest.json`; retired files are quarantined under `.retired/` with a timestamp prefix. Minus: nine `.py` files still sit flat at the root and `__pycache__/` is committed. |
| **Signal-to-noise** | **3** | `.retired/` and the `report_09am_30days` naming are clean, but a committed root `__pycache__/` (13 `.pyc`), a second `tests/__pycache__/`, and two reports duplicated byte-for-byte between the section root and `event_data/reports/` all compete for attention. |
| **Data-to-feedback path** | **3** | The path is unambiguous (`run_section.py` → `event_data/normalized/` → `event_data/reports/part1+part2`), but feedback is split across **two** part-reports by detector tier, so a trader must open both to answer one question, and there is no single rendered/HTML session card. |
| **AI onboarding cost** | **4** | ~540 doc lines in a stated order, one entrypoint, one storage authority; the AI can be productive after `README.md` + `docs/SECTION_HANDOFF.md` alone. |
# Comparison — A vs B (§3)
| Axis | A `07-09am_open` | B `09-10am_open` |
|---|---:|---:|
| Discoverability | 3 | **4** |
| Doc clarity | 3 | **4** |
| Structure coherence | 3 | **4** |
| Signal-to-noise | 2 | **3** |
| Data-to-feedback path | **4** | 3 |
| AI onboarding cost | 2 | **4** |
| **Overall (mean, rounded)** | **3** | **4** |
# New marks — A/B old → new (§9.2)
| Axis | A old → **new** | B old → **new** | What moved it |
|---|---|---|---|
| **Discoverability** | 3 → **4** | 4 → **3** | A's README now names real `pipelines/`/`renderers/`/`tools/` paths and a two-tier order that works. B's README points at `plan.md`, `IMPLEMENTATION_PLAN.md` and `docs/retired_2026-10-26/` — all three absent. B regressed on its own strongest axis. |
| **Doc clarity** | 3 → **4** | 4 → **3** | A: five docs stamped `AS-BUILT \| as-of 2026-10-26`, matrix row 19 fixed, `DATA_CONTRACT.md` states authority and the "JSON wins, report is wrong by definition" rule. B: stamps still non-final (`Phase 1 classification`, `Checkpoint inventory`) and one entire read-order document is gone with dangling references left behind. |
| **Structure coherence** | 3 → **4** | 4 → **4** | Both now share the same layering. A: `pipelines/` stages, `renderers/` output, `render_parts/` internals, plus an owner table for the two render packages. B: gained `pipelines/`/`renderers/`/`tools/`, so the flat-root penalty is gone — but `render_parts/report_parts/` is an **empty** stub. |
| **Signal-to-noise** | 2 → **3** | 3 → **3** | A: duplicate report copy removed, `INVENTORY.md`'s double `## 6.` collapsed — but three parallel `prediction_protocol/` copy-sets and code inside `docs/Tutorials/` remain. B: committed `__pycache__` at root (14 `.pyc`, now ignored but tracked), `event_data/reports/` still mirrors `reports/`, `TOMORROW_TODO.md` at root. |
| **Data-to-feedback path** | 4 → **5** | 3 → **3** | A: one named artifact (`reports/07-09am.html`), one authority sentence (README line 8), contract with rollback. B: authority stated (`event_data/normalized/`, verified 141 files / 8 modules) and rollback stated, but feedback still splits across two part-reports and there is still **no rendered/HTML session card**. |
| **AI onboarding cost** | 2 → **4** | 4 → **3** | A: Tier 1 is two files to productivity. B: Tier 1 is three entries and two of them do not exist, so the cheap path now fails first. |
| **Overall (mean)** | **3 → 4.00** | **4 → 3.17** | A rounds to **4**, B rounds to **3** |
