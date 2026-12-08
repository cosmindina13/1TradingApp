# Tooling inventory gap — 6 v2 dirs vs S1_FINAL.md §2

Measured READ-ONLY on 2026-12-08. Counts exclude `__pycache__/` and `*.pyc`.
Plan source: `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md` §2 (tree at lines 102–122).

| v2 dir | plan says | on disk now | v1 source path | v1 file count | gap |
|---|---|---|---|---|---|
| `TradingTools v2/tooling/charttools` | 76 files (line 112) | 1 (`.role` marker; 0 code) | `TradingTools/miniend/scripts/charttools` | 76 | 75 missing (76 planned − 1 on disk) |
| `TradingTools v2/tooling/docs` | not specified (line 122, no count) | 1 (`.role` marker; 0 code) | `TradingTools/miniend/scripts/docs` | 30 | plan silent; 29 code files missing vs source |
| `TradingTools v2/tooling/pipeline` | not specified (line 120, no count) | 1 (`.role` marker; 0 code) | none found | 0 | NO-SOURCE |
| `TradingTools v2/tooling/shared` | 41 files (line 110) | 1 (`.role` marker; 0 code) | `TradingTools/miniend/scripts/shared` | 41 | 40 missing (41 planned − 1 on disk) |
| `TradingTools v2/tooling/shared_features` | 77 files (line 111) | 1 (`.role` marker; 0 code) | `TradingTools/miniend/scripts/shared_features` | 79 | 76 missing (77 planned − 1 on disk); plan vs source Δ = −2 |
| `TradingTools v2/tooling/tests` | not specified (line 121, no count) | 1 (`.role` marker; 0 code) | `TradingTools/miniend/scripts/tests` | 6 | plan silent; 5 code files missing vs source |
| **TOTAL** | **194 specified (3 of 6 dirs only)** | **6 (all `.role` markers; 0 code)** | — | **232** | **191 missing on plan-specified dirs; pipeline has no source** |

## NOTES

- **"Zero files" vs observed:** each of the 6 dirs contains exactly one dotfile, `.role` (a role marker, not tooling code). The role audit's "ZERO files" almost certainly excludes dotfiles. Actual tooling-code files on disk: **0 in all 6 dirs**.
- **shared_features disagrees:** plan says **77** ("from scripts/shared_features/ (P9 inventory)"), current v1 source has **79** (36 md, 21 py, 18 jsonl, 4 json). Likely post-plan growth — the source tree carries daily-adding `news_sentiment/data/daily_2026-*.jsonl` files (latest: `daily_2026-12-08.jsonl`) plus `.retired/20261122_PLAN_30m_merge.md`. The plan's P9 snapshot and today's tree are not the same cut; do not treat 77 or 79 as authoritative without re-census.
- **plan-silent dirs:** §2 lists `pipeline/`, `tests/`, `docs/` with no file counts anywhere in S1_FINAL.md (grep confirms only lines 120–122, bare tree entries). No count is invented here.
- **pipeline has no v1 source:** `find TradingTools -type d -iname pipeline` returns nothing. The only similar v1 paths are per-window `scripts/*_open/pipelines/` subdirectories (window-scoped, 6 of them) — not an obvious equivalent for a single `tooling/pipeline/`. Marked NO-SOURCE, not guessed.
- **Method sanity check:** charttools (76) and shared (41) match the plan's stated counts exactly with this exclusion method, so the counts are comparable to the P9 inventory figures.
- **Totals:** plan specifies 194 files across 3 dirs; v1 sources for all 6 names total 232 files; on-disk code total is 0.

## RECOMMENDATION

| v2 dir | verdict | why |
|---|---|---|
| `tooling/charttools` | **COPY** | v1 source exists; count 76 = plan 76 exactly |
| `tooling/docs` | **COPY** | v1 source exists (30 files); plan silent on count — nothing to disagree with |
| `tooling/pipeline` | **NO-SOURCE** | no `pipeline` dir anywhere under `TradingTools/`; only window-scoped `*_open/pipelines/` subdirs, not an obvious match |
| `tooling/shared` | **COPY** | v1 source exists; count 41 = plan 41 exactly |
| `tooling/shared_features` | **INVESTIGATE** | plan 77 vs current v1 source 79 (Δ+2); re-census the P9 inventory before copying to know which cut is intended |
| `tooling/tests` | **COPY** | v1 source exists (6 py files); plan silent on count — nothing to disagree with |
