# Loop DECISIONS — owner-stamp log (proposed → stamped)

> Status: CURRENT. One row per decision. `PROPOSED` = recommendation in PLAN.md §12, not yet
> stamped. `STAMPED` = owner ruled. Never delete a row; a reversal is a new row with the date.
> Authority: `PLAN.md` §12 carries the reasoning; this file is the ledger.

| # | Date | Issue | PROPOSED (PLAN §12) | Stamped answer | By |
|---|---|---|---|---|---|
| D1 | 2026-12-18 | `R-MISTAKE-04` ">20:30 ET" vs UTC-literal | treat as **00:30 UTC**, rule text verbatim, registry note `et_literal_20:30_et`; alternatives: retire as v1-only, or rewrite in UTC | **STAMPED (owner, 2026-12-19): UTC ONLY — rule text becomes `00:30 UTC`; the ET string is deleted, no conversion record kept. Facet `A1.late` UNBLOCKED.** | owner |
| D2 | 2026-12-18 | Promotion bar | **3 clean instances across dates** for a lesson; TEMP rules keep 2 sessions | **STAMPED (owner, 2026-12-19): 3 clean instances across dates; TEMP rules keep 2 sessions** | owner |
| D3 | 2026-12-18 | `measure_facets` placement | **post-run read-only tool first**; stage 13 in `STAGE_ORDER` only if it must be golden-guarded | **STAMPED (owner, 2026-12-19): post-run read-only tool first; stage 13 only if it must be golden-guarded** | owner |
| D4 | 2026-12-18 | Daily loop runner | **Bonsai opencode agent** (`opencode run --agent bonsai`) runs it; Hermes verifies; live DB + golden Hermes-only + owner stamp | — | — |
| D5 | 2026-12-18 | Default worker rail | **opencode-bonsai is the default**; Hermes sub-agents not used for project work; free supervisor as fallback | **STAMPED (owner, 2026-12-18): Bonsai is capable and trusted; opencode is the lighter platform — default** | owner |
| D6 | 2026-12-18 | Report vs lessons layout | **separate**: report = view (archive file), lessons = data (rules/ + perf.db.lessons); report template frozen; add ONE lesson template | recommended, not yet stamped | — |
| D7 | 2026-12-18 | `perf.db.lessons` grain | authored claims only; T4 instance rows stay a CSV until a pattern query is stable, then `perf.db.instances` | recommended, not yet stamped | — |
| D8 | 2026-12-18 | round-number levels | optional A3 per LIQ-05 (on-demand only) — no build | — | — |
| D9 | 2026-12-18 | U9/U14/U15 | stay `OPEN` facets; cells exist, actions unproven | — | — |
| D10 | 2026-12-19 | Loop build scope | **2026-11-26 ONLY** — if the loop works there, the rest is an adjustment later; do not widen to 11-24/11-25 | **STAMPED (owner, 2026-12-19): 11-26 only** | owner |
| D11 | 2026-12-19 | Lesson-filling rail | report-pattern already runs: owner proposes → main model runs scripts → Bonsai fills fields/verdicts from that context + runs leftover scripts → Hermes verifies | **STAMPED (owner, 2026-12-19): same loop for rules/lessons** | owner |

## How to stamp
Owner replies with the decision number (e.g. "D1 = (a) 00:30 UTC"). The main model writes the
row (`Stamped answer` + `By`), updates `PLAN.md` §12 status, and the registry row (if any)
flips from `BLOCKED`/`OPEN` to `SOURCED`. No other file changes.

## What is blocked by what
- **D1** — STAMPED 2026-12-19. The registry row `A1.late` is SOURCED (`clock >= 00:30 UTC`).
- **D2** — STAMPED 2026-12-19: 3 clean instances across dates; TEMP rules keep 2 sessions.
- **D3** — STAMPED 2026-12-19: `measure_facets` is a post-run read-only tool first.
- **D4/D5** are already decided by owner direction; the plan reflects them.
- The 2026-12-19 owner order closes the whole question set: **the loop is build-ready, 11-26 only.**
