# TWO ANSWERS — what is left, and why the tree is in the wrong place

> 2026-12-08 · measured. Both questions come from the plan, not from memory.

---

# Q1. What is left to do, according to the plans?

## The 9-step gate order (MANIFEST.md)

| # | Gate | Status | Proof condition met? |
|---|---|---|---|
| 1 | **S5-G0** scripts extract → `scripts/live/` | ✅ files present | yes |
| 2 | **S4** fills census | ✅ measured | **no — anchor changed to 544, plan says 504** |
| 3 | **S3-G9** evidence → DB | ⬜ | — |
| 4 | **S1-G0** datasource pin | ✅ | yes, 18 tables, decoy raises |
| 5 | **S6-G0a** pointer audit | ✅ | yes, `pointer-audit.md` |
| 6 | **S1-G1** tree freeze | 🟡 | **NO — see below** |
| 7 | **S4-G5d/G7** corpus migration | ⬜ | — |
| 8 | **S2** day-file render | ⬜ | — |
| 9 | **S5-G3** + **S6** sell gate | ⬜ | — |

## S1's own gate list — 11 gates, and where each stands

S1 is the keystone: **G0 through G10**, and almost none are closed. This is the real
remaining work, and it is listed here in S1's own words.

| Gate | What it must do | Its stated proof | Status |
|---|---|---|---|
| **G0** | Pin roots, datasource; `root_manifest.json` + `.role` + junction registry + MF3 breakdown | every path has `.role` or hard error; `.agents/skills` registered; `06_datasource.tsv` = 1 ACTIVE + 1 FORBIDDEN | ✅ done |
| **G1** | Extract live code → `scripts/live/`; call S6-G0a; per-date fill census | **`_raccoon_query.py --help` & `session_startup.py --help` exit 0 at new path**; 0 descriptions >60 chars | ❌ **FAILS NOW** — both scripts raise `ModuleNotFoundError: _paths` |
| **G2** | Resolve 3-name triple + 2 cross-tree pairs; `Trading sessons/` split | md5 3 dead names → 1 survivor; `grep -ri sessons` → 0 in NEW paths | ⬜ |
| **G3** | Report grain: 5 fragments → 2 day files | Σ block net = day net, diff 0.00; second render no-op | ⬜ |
| **G4** | Broker fields + `NOT-RECOVERABLE`; verbatim transplant + duplicate census | 7 columns in `fills` rows; 0 fabricated; **6 window packages child-for-child = `04_verbatim-packages.tsv`** | ⬜ **and its premise is now FALSE** (see §R4) |
| **G5** | Reference split into 3 typed children + C8 stubs | each child passes admission test; stubs carry expiry grep | ⬜ |
| **G6** | S3 labels → S2 template freeze → S5 schema; tombstone 5 dead IDs | 32/31 census resolves; `bars_1min` 26-col | ⬜ |
| **G7** | Migrate old reports → `miniend/archive/old-model/` by true session date | 6 day files; both 07-27 sections preserved; `Trading sessons/` empty of content | ⬜ |
| **G8** | Findings → DB; `global_processed` rebuild + `--check` + freshness | `--check` green; processed `bars` = raw's `(count, max(bucket))` | ⬜ **NOT green** (19,161/2026-09-15 vs 22,984/2026-11-27) |
| **G9** | Full validation + copy-never-move audit + rollback rehearsal | all §6 green; DB re-hashed = G0 value | ⬜ |
| **G10** | Delete old folders, 21 plan docs (keep 13), empty `Trading sessons/` | manifest sign-off; rollback possible | ⬜ |

**S1 gates closed: 1 of 11 (G0).** G1 is blocked by a live failure. The rest are untouched.

## Three MEASURE-FIRST items the plan itself refuses to guess

| # | What is unknown | The command S1 says closes it |
|---|---|---|
| **MF1** | R-RETIRED membership (5 IDs / 14 citations is inherited, never counted) | `grep -oE 'R-[A-Z]+-[0-9]+' <files> \| sort \| uniq -c` |
| **MF2** | 08-07 md coverage (one file named, trade count absent) | `grep -cE '^\| *[0-9]+ *\|' <08-07 md>` |
| **MF3** | findings 54-vs-45 (54 files vs 45 `.json` by glob; breakdown absent) | `find <findings> -type f \| awk -F. '{print $NF}' \| sort \| uniq -c` |

## Summary of Q1

**Roughly 40 gates remain** across S1 (10), S2, S3, S4 (partial), S5, S6. What is
genuinely done: **G0 (pin), the pointer audit, the fills census (with a changed anchor),
and the live-code files physically being in `scripts/live/`** — but that last one does not
pass its own `--help` proof, so **G1 is not closed.**

---

# Q2. Why is the tree all over, instead of inside `miniend/`?

## The direct answer: the plan puts it outside `miniend/`, and I followed the plan

S1_FINAL line 39:

    TARGET_ROOT = E:/1TradingApp/TradingTools v2/
    SRC         = E:/1TradingApp/TradingTools/miniend/

The plan's frozen tree has **9 top-level nodes at `TradingTools v2/`**:

    miniend/rules/  observations/  guidance/  reference/  miniend/  miniend/evidence/  scripts/  index/  _plan/

and **`miniend/` does not appear in that tree at all** — zero occurrences. The word
`miniend` appears only as the *source* (`SRC = .../TradingTools/miniend/`).

**So the plan states the opposite of what you expected.** You said the section was supposed
to fit inside `miniend/`. The plan says the new root *replaces* `miniend/` and spreads its
content across nine typed nodes at the v2 root.

## This is a plan defect, and it is causing real breakage

Because the plan moves files out of `miniend/` into `scripts/live/query-ai/`, the scripts
that bootstrap `_paths.py` by counting parents now count wrong:

    _raccoon_query.py:36   sys.path.insert(0, parents[3])
    from scripts/live/query-ai/, parents[3] = TradingTools v2      <- _paths.py is in miniend/
    -> ModuleNotFoundError: No module named '_paths'

    session_startup.py    same failure

**G1's own proof — "`--help` exit 0 at new path" — fails for this exact reason.** The
plan moved the files and did not account for the import path. It is the same class of
defect found three times now: *a file that is in the right place per the tree spec, and
cannot run there.*

## The uncomfortable possibility

Two readings of S1 are possible and I cannot settle it from the document:

1. **`TradingTools v2/` is the new root, `miniend/` is retired.** (What S1 literally says.)
2. **`TradingTools v2/miniend/` is the new root, and the nine nodes go inside it.** (What
   you say the section was supposed to be.)

Reading 2 would fix everything at once: `scripts/live/query-ai/_raccoon_query.py` would sit
at the same *depth* relative to `miniend/` as the v1 file did, so `parents[n]` still finds
`_paths.py`, the 110 sibling-import files still resolve, and **the whole shim in
`_bootstrap.py` becomes unnecessary.**

Under reading 2, everything I built outside `miniend/` is misplaced — not by carelessness
but by following a plan that says the opposite of the intent.

## What I need from you

**Which root is correct — `TradingTools v2/` or `TradingTools v2/miniend/`?**

- If **`TradingTools v2/miniend/`**: I move the nine nodes inside `miniend/`, delete
  `_bootstrap.py`, drop the shim decision (R4), and the `_paths.py` failures fix themselves
  because the depth is restored.
- If **`TradingTools v2/`**: then every vendored script that counts `parents[]` must be
  rewritten, `_paths.py` must move to the v2 root, and G1 stays broken until that is done.

I have not moved anything. The tree as it stands is one `git mv` away from either answer.
