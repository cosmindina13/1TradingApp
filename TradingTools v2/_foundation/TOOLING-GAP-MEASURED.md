# TOOLING GAP — measured (coordinator, 2026-12-08)

The "45 dirs / sky build done" headline was misleading. **The tree exists but is nearly
empty.** 46 `.role`-marked dirs exist; 26 of them contain nothing but `.role`.

## The 6 `tooling/` dirs marked `tooling_code` holding ZERO code

| v2 dir | role | plan says | on disk | v1 source | v1 count | verdict |
|---|---|---|---:|---|---:|---|
| `tooling/shared` | tooling_code | 41 files | **0** | `scripts/shared` | **41** | EXACT MATCH → copy |
| `tooling/shared_features` | tooling_code | 77 files | **0** | `scripts/shared_features` | **79** | plan off by 2 → copy, note delta |
| `tooling/charttools` | tooling_code | 76 files | **0** | `scripts/charttools` | **76** | EXACT MATCH → copy |
| `tooling/docs` | tooling_code | (not numbered) | **0** | `scripts/docs` | **30** | copy |
| `tooling/tests` | tooling_code | (not numbered) | **0** | `scripts/tests` | **6** | copy |
| `tooling/pipeline` | tooling_code | (not numbered) | **0** | **none** | — | NO-SOURCE → needs a ruling |

**Measured shortfall: at least 194 files** (41 + 77 + 76) that the plan explicitly numbers,
plus 36 more in docs/tests. Zero of them are in v2.

## Why this matters more than the earlier findings

Every gate we have "closed" so far validated *structure* — pins, roles, pointers. This is
the first measurement of **content**, and it shows the v2 tree is a scaffold, not a copy.
Any claim that the build is "45/45 done" is counting directories, not deliverables.

It also re-frames the S4 verdict: the fills census was run against the **v1** corpus under
`TradingTools/`, because the v2 tree has none of the ETL that would read it.

## Correct sequencing consequence

The 9-step gate order puts **S1-G1 tree freeze** at position 6, *after* S4. But these 194
files are S1 content, and the copy is cheap and non-destructive. Recommendation: **do this
copy now**, before S4 corpus migration — because S4 migrates *into* containers that these
scripts populate, and an empty `tooling/` means there is no reader for the migrated data.

## The two anomalies to resolve

1. **`shared_features` 79 vs plan's 77.** Two files unaccounted for in the plan's number.
   Likely `.role`-adjacent or a retired file the plan counted differently. Copy all 79 and
   record the delta — do NOT drop 2 to match the plan.
2. **`pipeline` has no v1 source.** `scripts/` has `core/`, `orchestrator/`, `scribe_v1/`
   and no `pipeline/`. The plan lists `tooling/pipeline/` with no count and no inventoried
   source. Either it is a NEW dir to be built (not copied), or the plan means
   `scripts/orchestrator/`. **Needs an owner ruling — do not create a placeholder.**
