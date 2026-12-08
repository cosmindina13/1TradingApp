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

---

## CORRECTION — the shared_features 77-vs-79 is RESOLVED (coordinator, 2026-12-08)

The worker's guess ("likely post-plan growth") was directionally right but **the cause is
specific and I am it**: the daily news-sentiment run performed earlier in this session
wrote a new data file. Exact decomposition:

    79  total files (excl. __pycache__ / *.pyc)
    -1  .retired/20261122_PLAN_30m_merge.md     -> 78
    -1  news_sentiment/data/daily_2026-12-08.jsonl -> 77   == the plan's number

`daily_2026-12-08.jsonl` is dated 2026-12-08 (mtime today); `daily_2026-12-07.jsonl` is the
previous day. **The plan's P9 inventory was taken on 2026-12-07.** It is not wrong — it is
one day stale, and this build made it staler by doing its daily job.

### Consequence

`shared_features` is **not** INVESTIGATE. It is a plain COPY, with one rule:

- Copy all 79 files (do not drop today's data file to match a number).
- Record in the copy manifest that the plan's 77 was a 2026-12-07 cut and that
  `data/daily_*.jsonl` is **append-only by design** — it will keep growing every day the
  news cadence runs, so **the count must never be asserted as a gate.**

This is the same lesson as the fills census: *a number measured on a date is a measurement
of that date, not a permanent property.* Any gate that counts a growing set needs to
assert a lower bound or a set-membership rule, never equality.

### Status of the worker's verdict table (now partly stale)

| dir | worker verdict | actual status now |
|---|---|---|
| `charttools` | COPY | **still not copied** — 76 files pending |
| `shared` | COPY | ✅ **copied this session** (38 .py + tests/docs) |
| `shared_features` | INVESTIGATE | ✅ **copied this session** (resolved: was 1-day-stale plan) |
| `docs` | COPY | not copied — plan silent, R2 says build node |
| `tests` | COPY | not copied — plan silent, R2 says build node |
| `pipeline` | NO-SOURCE | confirmed NO-SOURCE; R2: build node |

Note the worker recommended COPY for `docs` and `tests`; **R2 overrules that.** The plan
gives them no source and no count, so copying `scripts/docs` (30) and `scripts/tests` (6)
would be unplanned scope. `pipeline` NO-SOURCE agrees with R2.
