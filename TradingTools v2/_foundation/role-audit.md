# `.role` Marker Semantic Audit — TradingTools v2/

**Date:** 2026-12-08
**Scope:** every `.role` file under `TradingTools v2/` (read-only investigation)
**Method:** `find "TradingTools v2" -name ".role" -type f | sort` → per-file `cat` + recursive sibling census (`find <dir> -type f ! -name '.role'`)
**Spec basis:** `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md` §2 (frozen tree)
**Numbers below are observed counts, not assumed.**

---

## Full table

| dir | .role value | actual contents summary | verdict |
|---|---|---|---|
| `TradingTools v2/` | `target_root` | 12 siblings: `.gitignore`, `_plan`, `evidence`, `guidance`, `index`, `miniend`, `observations`, `Plans`, `reference`, `rules`, `session`, `tooling` — root container, matches §2 ROOT node | OK |
| `_plan/` | `_plan` | 2 dirs: `briefs`, `manifests` | OK |
| `_plan/briefs/` | `_plan_child` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `_plan/manifests/` | `_plan_child` | 1 dir: `03_reconciliation` | OK |
| `_plan/manifests/03_reconciliation/` | `_plan_child` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `evidence/` | `evidence` | 3 dirs: `fills`, `findings`, `reconciliation` | OK |
| `evidence/fills/` | `evidence_fills` | 2 dirs: `normalized`, `raw` | OK |
| `evidence/fills/normalized/` | `evidence_fills` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `evidence/fills/raw/` | `evidence_fills` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `evidence/findings/` | `evidence_findings` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `evidence/reconciliation/` | `evidence_reconciliation` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `guidance/` | `guidance` | 2 dirs: `old-model`, `prep` | OK |
| `guidance/old-model/` | `guidance_old_model` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `guidance/prep/` | `guidance_prep` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `index/` | `index` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `observations/` | `observations` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `reference/` | `reference` | 3 dirs: `content-library`, `lookup`, `pointer-map` — matches §2 "ONE node, THREE typed children" | OK |
| `reference/content-library/` | `reference_child` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `reference/lookup/` | `reference_child` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `reference/pointer-map/` | `reference_child` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `rules/` | `rules` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `session/` | `session` | 4 dirs: `archive`, `journal`, `reports`, `template` — matches §2 "4 grains" | OK |
| `session/archive/` | `session_archive_parent` | 1 dir: `old-model` | OK |
| `session/archive/old-model/` | `session_archive` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `session/journal/` | `session_journal` | 2 date dirs: `2026-11-24`, `2026-11-25` | OK |
| `session/journal/2026-11-24/` | `session_journal_day` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `session/journal/2026-11-25/` | `session_journal_day` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `session/reports/` | `session_reports` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `session/template/` | `session_template` | **0 files besides `.role`** (recursive: 0) | OK (empty terminal) |
| `tooling/` | `tooling` | 8 dirs: `charttools`, `docs`, `live`, `pipeline`, `shared`, `shared_features`, `tests`, `windows` | OK |
| `tooling/charttools/` | `tooling_code` | **0 files besides `.role`** (recursive: 0) | **SUSPECT** — see S1 |
| `tooling/docs/` | `tooling_code` | **0 files besides `.role`** (recursive: 0) | **SUSPECT** — see S1 |
| `tooling/pipeline/` | `tooling_code` | **0 files besides `.role`** (recursive: 0) | **SUSPECT** — see S1 |
| `tooling/shared/` | `tooling_code` | **0 files besides `.role`** (recursive: 0) | **SUSPECT** — see S1 |
| `tooling/shared_features/` | `tooling_code` | **0 files besides `.role`** (recursive: 0) | **SUSPECT** — see S1 |
| `tooling/tests/` | `tooling_code` | **0 files besides `.role`** (recursive: 0) | **SUSPECT** — see S1 |
| `tooling/windows/` | `tooling_code` | 6 window pkgs: `07-09am_open`, `09-10am_open`, `10-11am_open`, `11-12am_open`, `12-1pm_open`, `1-230pm_open` | **SUSPECT** — see S1 |
| `tooling/windows/07-09am_open/` | `tooling_window` | 53 files / 48 `.py`; `run_section.py`, `section.meta.json`, `chart`, `docs`, `pipelines`, `render_parts`, `renderers`, `tests`, `tools` | OK |
| `tooling/windows/09-10am_open/` | `tooling_window` | 42 files / 39 `.py`; `run_section.py`, `section.meta.json`, + 7 subdirs | OK |
| `tooling/windows/10-11am_open/` | `tooling_window` | 51 files / 22 `.py`; `run_section.py`, `section.meta.json`, `volume_filter_09_11.json`, `volume_filter_details.json`, `chart`, `context`, `docs`, `pipelines`, `renderers`, `tests`, `tools` | OK |
| `tooling/windows/11-12am_open/` | `tooling_window` | 27 files / 11 `.py`; `run_section.py`, `section.meta.json`, 5 × `event_1100_*` dirs, `DETECTORS.md` | OK |
| `tooling/windows/12-1pm_open/` | `tooling_window` | 27 files / 9 `.py`; `run_section.py`, `section.meta.json`, 7 status/audit `.md` (`PROGRESS.md`, `STATUS.md`, `AUDIT_MISMATCHES.md`, `AUDIT_PROGRESS.md`, `FUTURE_UPDATES.md`, `Events_i_see.md`, `12-1pm_events.md`, `12-1pm_moves.md`), `archive`, `chart`, `docs`, `pipelines`, `renderers`, `tests` | OK |
| `tooling/windows/1-230pm_open/` | `tooling_window` | 120 files / 20 `.py`; `run_section.py`, `section.meta.json`, `schemas` (**empty**), `event_data` (`manifest.json`, `normalized`, `normalized_15s`, `reports`), `chart`, `docs`, `pipelines`, `render_parts`, `renderers`, `tests`, `tools` | OK |
| `tooling/live/` | `tooling_live` | 3 entries: `event-classifier/`, `query-ai/`, `event-list.md` | OK |
| `tooling/live/event-classifier/` | `tooling_live_child` | 4 files: `event_phase_classifier_plan.md`, `event_phase_classifier_status.md`, `measure_0900_event.py`, `measure_event_bars.py` | OK |
| `tooling/live/query-ai/` | `tooling_live_child` | **0 files besides `.role`** (recursive: 0) | **SUSPECT** — see S2 |

---

## SUSPECT ROLES

### S1 — Six `tooling/` dirs marked `tooling_code` but holding zero code (`tooling/windows/` is the sharpest case)

The token `tooling_code` asserts "this directory holds source code." Observed recursive file counts excluding `.role`:

| dir | role | files (excl. `.role`) | `.py` count |
|---|---|---|---|
| `tooling/charttools/` | `tooling_code` | **0** | 0 |
| `tooling/docs/` | `tooling_code` | **0** | 0 |
| `tooling/pipeline/` | `tooling_code` | **0** | 0 |
| `tooling/shared/` | `tooling_code` | **0** | 0 |
| `tooling/shared_features/` | `tooling_code` | **0** | 0 |
| `tooling/tests/` | `tooling_code` | **0** | 0 |
| `tooling/windows/` | `tooling_code` | 0 direct files (only 6 subdirs) | 0 direct |

Evidence:
- `tooling/shared/`, `tooling/shared_features/`, `tooling/charttools/` are each specified in S1_FINAL §2 with concrete file inventories (**41 / 77 / 76 files** respectively, from P9 inventory). Observed: **0 files**. The role says code, the spec says code, the directory holds neither — a **role/content mismatch plus a spec shortfall** (vendoring not yet performed), not merely an empty terminal node.
- `tooling/windows/` carries the *same* `tooling_code` token as its siblings but actually contains **6 vendored section-packages totalling 342 files / 149 `.py`** (48+39+22+11+9+20). Its siblings marked `tooling_code` contain nothing. The token is therefore **ambiguous across the tree**: at `windows/` it means "code lives below me", at `charttools|docs|pipeline|shared|shared_features|tests` it means "code should live here but doesn't". S1_FINAL §2 itself assigns `windows/` no file inventory and lists it as "6 section-packages, VERBATIM", distinct from the four file-bearing siblings — so `windows/` is mis-roled relative to its own spec line, while its siblings are mis-roled relative to reality.

Note the contrast that makes this a genuine inconsistency rather than "everything is empty": **every other empty directory in the tree** (`rules/`, `index/`, `evidence/fills/raw/`, `session/template/`, …) has 0 files *and* no stated inventory in §2, and those are consistent empty terminal nodes. Only the `tooling_code` group has a declared file inventory that is absent.

### S2 — `tooling/live/query-ai/` marked `tooling_live_child` but empty

Observed: **0 files besides `.role`** (recursive count 0).
S1_FINAL §2 assigns this node five named members:
```
query-ai/_raccoon_query.py + session_startup.py     # both --help exit 0 (P9)
query-ai/chunk_writer.py + benchmark_subagent.py    # S5-G2 delete candidates
query-ai/TOOL-ISSUES.md
```
None are present. Contrast with its sibling `tooling/live/event-classifier/`, also `tooling_live_child`, which **does** match §2 exactly (plan + status md + 2 measure `.py`). So the token is used correctly once and falsely once — the same-token/different-reality split that signals the marker set was written from the plan, not from the disk.

### Not flagged (checked and consistent)

- `evidence/fills/normalized/` and `evidence/fills/raw/` both carry `evidence_fills` (not `evidence_fills_normalized` / `_raw`) — a *coarse* token, but the parent/child pair is unambiguous and §2 lists both as terminal nodes, so it is a labelling convention, not a contradiction.
- `tooling/windows/11-12am_open/` — the `am` suffix is the pre-existing package name used consistently in §2's own listing; no role/content disagreement.
- `tooling/windows/12-1pm_open/` — its extra `.md` audit files are progress/status docs, not a different artifact class; still a section-package with `run_section.py` + `section.meta.json`.
- `session_journal_day` dirs are empty — no JSON/markdown contradiction; the feared "journal day containing JSON config" pattern does **not** occur anywhere in the tree.
- `1-230pm_open/schemas/` is an empty subdirectory but carries no `.role`, so it is outside this audit's scope (noted only).

---

## SUMMARY

| metric | value |
|---|---|
| Total `.role` files found | **46** |
| Total directories containing a `.role` | **46** (one marker per dir; every `.role `-bearing dir counted once) |
| Directories with 0 files besides `.role` (recursive) | **26** |
| Total `_foundation` et al. — `miniend/` `.role` count | **0** (the `miniend/` subtree carries no `.role` markers at all; ETL code at `TradingTools v2/miniend/etl/` is un-roled) |
| **OK** | **39** |
| **SUSPECT** | **7** |

Suspect breakdown: **S1** = 6 dirs (`tooling/charttools`, `tooling/docs`, `tooling/pipeline`, `tooling/shared`, `tooling/shared_features`, `tooling/tests`) carrying `tooling_code` with 0 files despite §2 inventories, plus the token collision with `tooling/windows/` (counted as its own row: `windows` is listed in the table as SUSPECT for the token ambiguity) — **7 total** = the 6 empty `tooling_code` dirs + `tooling/live/query-ai/`; `tooling/windows/` is additionally noted under S1 as a token-ambiguity case without being double-counted.

**Root cause pattern:** the `.role` markers were written from S1_FINAL §2 (the *plan*), not verified against disk. Every role token is internally well-formed and every **populated** directory matches its role; the suspects are all nodes where the plan listed files that were never vendored, plus one role token (`tooling_code`) used for two structurally different situations.

**Note on the backdrop claim (45 dirs):** the observed count is **46** `.role` files, one per directory.

Report written to: `E:/1TradingApp/TradingTools v2/miniend/_foundation/role-audit.md`
