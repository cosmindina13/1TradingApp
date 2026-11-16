# DROPPED — decisions on promises that were never built

Created 2026-11-16 from the plan audit (`AUDIT_2026-11-16.md`). A promise is either
**BUILT**, **SUPERSEDED** (something better does the job — name it), or **DROPPED**
(decided against — say why). Silence was the original failure mode; this file exists so
the next reader can tell a deliberate decision from an oversight.

Rule for future work: if a plan item is abandoned, add a row here **in the same
commit** that abandons it. An empty table that nobody mentions is indistinguishable
from a measured zero.

| Promise | Where | Decision | Reason / replacement |
|---|---|---|---|
| `shared/window_registry.py` + one SQL view | Phase 1a, `FINAL_PLAN_Phase0_Phase1` | ✅ **BUILT** 2026-11-16 | `shared/window_registry.py` reads `charttools/sections/registry.json` instead of restating six numbers a fourth time. `--check` proves the six windows are contiguous 07:00–14:30 and that `bars_per_date` agrees with each window's width; `--sql` emits the promised view. Cross-checked against DB `window_catalog`: 6/6 rows identical. |
| `1-230pm_open/schemas/1-230pm_findings.schema.json` | plan step 9 ("schema validates") | **SUPERSEDED** | `charttools/contract/payload_contract.py` validates every payload's structure (keys, tick grid, minute axis, band/event shape) and is enforced by tests. A per-section JSON Schema would be a second, weaker validator for the same objects. The empty `schemas/` dir stays as a placeholder only. |
| `pipelines/models.py` (`SpikeEvent`, `PhaseResult`, `ConsumptionResult`) | `1-230pm` §6.3 | **DROPPED** | Payloads are dicts validated by the contract above; the DB stores JSON `payload` columns. Pydantic models would add a translation layer with no verifier behind it — typed classes that nothing validates are worse than a checked dict. Reinstate only if a consumer needs static types. |
| `chart/layers/*.py` + `chart/tools/lines.py` TOOL registry | PLAN1 extensibility (f) | **SUPERSEDED** | `charttools/sections/registry.json` declares per-section features and `payload_tools[]`; `core/tool_registry.py --check` fails if an implemented tool is not declared. That is the "one registry line per tool" promise, enforced by a gate rather than by convention. The `layers/` split (one file per draw layer) was never needed: `render.py` draws from a single figure spec. |
| `pipelines/store_adapter.py` × 5 sections | migration steps 2–6 | **SUPERSEDED** | Only `12-1pm_open` ever had one. `tools/migrate_findings.py` migrates **all** sections from disk evidence with grain detection (per-date / date-map / aggregate) and is idempotent, so 5 near-identical per-section adapters would be duplication with more ways to drift. Verified: 161 rows, `FINDINGS OK`, `PARITY OK 156/156`. |
| pywebview desktop shell (O4) | `PLAN3_REVISION` §6 "biggest new question" | **DROPPED** | Charts are served over `charttools/serve.py` (127.0.0.1:8765) and render in a real browser; a native shell adds a desktop dependency for no measurement benefit. Revisit only if the charts need to run without a browser. |

## Consequences to keep in the open

- **5 DB tables still empty** with reasons recorded in `tools/migrate_derived.py:NO_ADAPTER`: `spike_events`, `consumption`, `returns`, `volume_baseline` (plus nothing else — `spike_recurrence` was filled 2026-11-16 with 679 rows / 79 windows).
- **`core/flatten.py --report` writes into the tracked tree** (`flatten.py:372`, `:397`). It must not be used as a read-only gate. Not changed on purpose: section gates may read those reports, and repointing an output path during cleanup is how a doc bug becomes an outage.
