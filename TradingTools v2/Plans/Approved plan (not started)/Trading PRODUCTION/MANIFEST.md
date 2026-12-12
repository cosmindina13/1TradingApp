# PRODUCTION PACKAGE — planning phase COMPLETE

Staged 2026-12-07 UTC. **Plans only — nothing here has been executed against live code, skills, or DBs.**

**AUTHORITATIVE BUILD ORDER (the only one; everything outside this folder is archived):** `S5 scripts extract → S4 fills → S3 evidence → S1 tree → S2 report → S6 skills`, expanded into the 9 executable steps in §'Gate order' below. Section-level source: `HANDOVER_PHASE6.md:72`. Do not substitute any order found in the archived plans.

## Contents

| File | Bytes | sha256 (first 16) | Role |
|---|---:|---|---|
| `S1_FINAL.md` | 36,724 | `9addc262bc959f71` | The tree + DB root canon + fill authority |
| `S2_FINAL.md` | 35,849 | `b18c2273b841f903` | Day-file container + frozen 8-section skeleton |
| `S3_FINAL.md` | 20,245 | `7c325b2948abe1ad` | 32 derived rules, generated index, ID immutability |
| `S4_FINAL.md` | 22,956 | `0078a60e373c14c9` | 20-file corpus migration, idempotent digest |
| `S5_FINAL.md` | 34,582 | `f1273d4883d1bc4c` | Live scripts extraction, 389-fill carve-out, one template |
| `S6_FINAL.md` | 16,157 | `1e34a0cff794e4b2` | Skill reachability, 7 constant columns, sell-gate fork |
| `S7_FINAL.md` | 17,131 | `1fb26d98428b9f38` | S7 split (BUILD_LOG 52) |
| `S7_REFERENCE.md` | 3,017 | `78a15ca25949ff36` | S7 split (BUILD_LOG 52) |
| `NEXT_FEATURES_PLAN.md` | 5,431 | `2b9429b60191b70c` | S7 split (BUILD_LOG 52) |
| `CROSS_SECTION_SYNTHESIS.md` | 13,414 | `09f44a43de41cf79` | X1–X10 seams, authoritative gate order, 3 in-place corrections + 2 third-review fixes |
| `MANIFEST.md` | *(self)* | `SELF-REFERENTIAL — see note` | This file — contents, authoritative gate order, sha256 table |
| `ANSWERS-Q1-Q2.md` | 7,139 | `d2d8933cd00fa5b5` | Q1/Q2 answers — S1 gate status table, MEASURE-FIRST items |
| `ANSWERS-Q3.md` | 6,940 | `3cf223be08bd14e9` | Q3 answers — corpus file-class inventory |
| `BUILD_STRATEGY.md` | 22,891 | `48cb051951a262a0` | Layered-copy build strategy; §6 plan-drift ledger (A–F) |
| `Imp DECISIONS-IMPORT-ROOT.md` | 8,527 | `4ecc15b67c72eae3` | Import-root decisions |
| `PLAN_RELATIONSHIP.md` | 6,990 | `2a621c311c4ad4ce` | Plan↔plan dependency map |
| `PROGRESS.md` | 6,190 | `66368b6d483c5fc2` | Running progress log |
| `PROGRESS-CHECK-2026-12-08.md` | 6,258 | `4859068fdac7214f` | Progress check for 2026-12-08 |
| `RESTRUCTURE-PLAN-UPDATE.md` | 9,728 | `10e301c59f929108` | Restructure plan update |

**Amended 2026-12-12 (BUILD_LOG 52):** S7 promoted into this folder (`S7_FINAL.md`, `S7_REFERENCE.md`) and remaining features consolidated in `NEXT_FEATURES_PLAN.md`; `Plans to expand` retired after verified exports to `miniend/docs/`.

**Recomputed 2026-12-08 at gate P0.3** (previous values were stale). `S6_FINAL.md` gained the
drift-C gate table and `BUILD_STRATEGY.md` gained the drift-E declaration in this pass; their
hashes changed accordingly. The sha256 table now covers **all 15 `.md`** in the folder, not
only the original 7.

**Self-reference note:** `MANIFEST.md` cannot carry its own sha256 — writing the value into the
file changes the bytes the value describes. Its hash is therefore recorded as
`SELF-REFERENTIAL` rather than a stale number (the previous table's practice of listing a value
guaranteed it would be wrong the moment it was written). Verify every *other* file against the
table; `MANIFEST.md` itself is covered by the folder-level `git`-free snapshot convention:
`cp MANIFEST.md MANIFEST.md.orig` before editing, and compare with `cmp`.

Verify at any time:
```bash
cd "E:/1TradingApp/TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION"
sha256sum *.md | cut -c1-16
wc -c *.md
```

## In-place corrections applied before staging

- `S1_FINAL.md` G1 **and §6 I4**: frontmatter denominator corrected to all 9 project-store skills in both the gate and the evidence row (Bonsai review caught the stale `5/6` at line 219); `S6-G0a` named as pointer-audit owner (X1, X3).
- `S2_FINAL.md` §11: `ETD` semantics closed by S5 M11 (504/504, USD) — no longer MEASURE-FIRST (X2).
- `S5_FINAL.md` `ob_column_status`: constant-zero set corrected to 7 incl. `spread_bps` (X7).

## Gate order (single sequence satisfying all six plans)

**Section order is canonical in `model_proposals/HANDOVER_PHASE6.md:72`:** `S5-scripts-extract (O3) → S4-fills (O2) → S3-evidence (O1) → S1-tree (O4,O5) → S2-report → S6-skills`. The gate list below is that order expanded into executable steps — it must agree with HANDOVER, not replace it. (Corrected 2026-12-07: an earlier draft put `S6-G0a` at step 1; O5 only requires the audit before S1's path freeze, not before scripts extraction.)

1. `S5-G0` extract `query-ai-scripts/` + classifier to `scripts/live/query-ai/`; S4 archive excludes it (O3)
2. `S4` fills census from the 15 CSVs (O2) — 504 fills / $22,374.36 anchored before any report
3. `S3-G9` evidence load to DB **before** archive (O1)
4. `S1-G0` `FORBIDDEN_DB` hard error before any query (root stub 12,288 B)
5. **`S6-G0a` pointer audit + frontmatter cap** — immediately before S1's path freeze (O5), not at step 1
6. `S1-G1` **re-verify** the S4 fill census (504 / $22,374.36), 24-field header, `record_class`; tree freeze uses S6's proof
7. `S4-G5d/G7` corpus migration into S2 day containers; idempotent `input_digest`
8. `S2` day-file render prototype (N12) before a day file is canonical — expands to S2's frozen 18-step table at `S2_FINAL.md:109`
9. `S5-G3` live-script fixes + TOOL-ISSUES ledger; `S6` sell-gate rewrite **only after D16**

Gate IDs are namespaced `S<n>-G<n>` in the runner manifest — bare `G1` means three different things in S1/S4/S5 (X5).

## Owner decisions still required (not planning gaps)

| ID | Question | Blocks |
|---|---|---|
| ~~**S6-D16**~~ **CLOSED (X10)** | ~~Which tool owns Pre-London vs London Open?~~ **Both correct:** Pre-London `06:45–07:50` uses 1.5 vs whole-buildup average; London Open `08:45–09:15` (sell to 09:35) uses 2.0 vs trailing 10 bars. Two detectors, two baselines — not a conflict. G0e records both; never copy across. | none — no owner decision left |
| **M1** | Rename-intent of the 12 broken pointers before tombstones | `S6-G0a` |
| **M4** | 2026-10-02 "do not publish" decision: renderer comment, not deciding document | `S6-G0g` |
| **M5** | `session-continuity` scope (recommendation: keep out) | none — recommendation made |
| **M7** | `modern-web-guidance` description is malformed (1 char) | out of S6 scope; store owner |
| S2 §11 | MAE/MFE coverage join, per-bar OBV/MFI, `#NNN` rulebook grep, renderer feasibility | named gates only |
| S3 §10 | M9/M9b/M13/M18 — cited-ID scope, `R-EXIT-01`, `evidence_count=0`, OBV-MFI example | named gates only |
| S4 §9 | M1–M7 — clock offset, $25.36 delta, day-key rows, 14-day aggregates, 48-vs-44, current-report file list | named gates only |

## Production rules inherited from all six plans

- **UTC literal**, never converted.
- **Broker fill is the record**; DB is derived; md is authored interpretation. `record_class` + `source_layer` on every row.
- **Canonical DB** is `TradingTools/data/` (410,529,792 B), pinned by sha256 + object count. `E:/1TradingApp/data/replaydata.duckdb` (12,288 B) is `FORBIDDEN`.
- **Evidence to DB before archive** (O1) in every section that archives.
- **Extract live scripts before any archive sweep** (O3) — the coach calls those scripts.
- **Generated indexes only**; no second hand-maintained list (S3 N8).
- **Idempotent re-runs** keyed by input digest (S4 N8).
- **Never fabricate** an unrecoverable field — `NOT-RECOVERABLE` / `DB_UNRESOLVED`.
- **A green gate is not evidence**: read the artifact's actual values.
- Free-tier rails (`*-free`, `*-free` Orca) log/train upstream — no positions or proprietary logic.

## Status

**Planning phase complete.** All six sections have a frozen FINAL plan, the cross-section seams are resolved or explicitly assigned to a named owner, and the remaining uncertainties are measurements bound to gates — not unresolved design questions. Production execution starts from the gate order above.

**Amendment 2026-12-10 (S5 erratum — _raccoon_query KEEP):** S5 §2.1 erratum records what `_raccoon_query.py` does, why it stays (live-coaching + scribe `--raw` perception; corrects M6 "0 code callers" — scribe_pro.py:211,252 embeds its CLI), and the ownership boundary: S5 G3/G3a fixes (overnight split M14, stale-default purge M5/M15, DB guard/read_only, bound SQL, startup `--out`) land first and stay S5-owned; S7 owns only later dissection (return-rows lib, byte-compatible wrapper, must not regress G3a). S5 bytes/sha above recomputed.

**Amendment 2026-12-10 (S7 consolidation Erratum 2):** `miniend/` collapsed to exactly five folders — `raw/ processed/ reports/ rules/(reports+analysis) templates/` — superseding S1 nodes evidence/*, journal/, template/, archive/, observations/, guidance/ (measured empty shells; `session_template.md` moved to `templates/`). `root_manifest.json` regenerated (50 nodes, count synced); `test_tree_frozen` PASS. S1 bytes/sha above recomputed.

**Amendment 2026-12-10 (S7 lifecycle tiers + template origins):** S1 tree amended — INCOMING=`data/raw/sessions-<date>/` (already on disk), new `miniend/backlog/` workbench node (old sessions copied in awaiting unification; archive stays terminal), DB zones RAW(`fills_raw`)/CORE/DERIVED defined in S7 plan §4. S5 §4 erratum: `session_template.md` is GENERATED from T1/T2/T3 origins (TEMPLATES.md) — never hand-edit. S7 section (scribe+session pipeline) born as working section in `Plans to expand/` (S7_SCRIBE_AND_SESSION_PIPELINE.md + TEMPLATES.md + BUILD_LOG.md), promotes here after golden prototype passes. S1 bytes/sha + S5 bytes/sha above recomputed.

**Amendment 2026-12-10 (BST erratum, owner ruling):** Grid CSV timestamps are already UTC — NO BST->UTC conversion anywhere; `parse_grid_csv.py` -1h shift rejected. Applied in-place to `S4_FINAL.md` (erratum block §0 + field-dict/M1 notes; bytes/sha above recomputed) and to `we_forgot_etl/{ETL_ADJUSTMENT_PLAN,ETL_CENSUS_MISSING_FROM_PLAN,ETL_DISPOSITION_PLAN,REVIEW_SECOND_PASS_Final,SESSION_PLAN_SCRIBE_1126_BUILDORDER}.md`. S1/S2/S3/S5/S6 contain no BST claim (only 'tombstoned' substring hits).

**Amendment 2026-12-10:** folder rename `tooling/` -> `scripts/`, `windows/` -> `sections/` applied tree-wide (code, docs, tests, these plans); `chunk_writer.py` retired and not imported into v2 (PLAN_RELATIONSHIP row 2). Bytes/sha256 above recomputed 2026-12-10.
