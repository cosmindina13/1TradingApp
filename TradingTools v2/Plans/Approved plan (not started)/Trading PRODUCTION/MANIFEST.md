# PRODUCTION PACKAGE — planning phase COMPLETE

Staged 2026-12-07 UTC. **Plans only — nothing here has been executed against live code, skills, or DBs.**

**AUTHORITATIVE BUILD ORDER (the only one; everything outside this folder is archived):** `S5 tooling extract → S4 fills → S3 evidence → S1 tree → S2 report → S6 skills`, expanded into the 9 executable steps in §'Gate order' below. Section-level source: `HANDOVER_PHASE6.md:72`. Do not substitute any order found in the archived plans.

## Contents

| File | Bytes | sha256 (first 16) | Role |
|---|---:|---|---|
| `S1_FINAL.md` | 33,496 | `f05f3ecf9eea0c7d` | The tree + DB root canon + fill authority |
| `S2_FINAL.md` | 35,558 | `b7bba4dcbc0e16bb` | Day-file container + frozen 8-section skeleton |
| `S3_FINAL.md` | 19,947 | `2126560df0ecf1ef` | 32 derived rules, generated index, ID immutability |
| `S4_FINAL.md` | 21,746 | `c674b939ac06d33b` | 20-file corpus migration, idempotent digest |
| `S5_FINAL.md` | 31,486 | `9581f2db25c8b5d5` | Live tooling extraction, 389-fill carve-out, one template |
| `S6_FINAL.md` | 12,751 | `1087829828e2d11b` | Skill reachability, 7 constant columns, sell-gate fork |
| `CROSS_SECTION_SYNTHESIS.md` | 13,261 | `c3245d0787d02072` | X1–X10 seams, authoritative gate order, 3 in-place corrections + 2 third-review fixes |

Verify at any time:
```bash
cd "E:/1TradingApp/TradingTools v2/pre_approved_plans/PRODUCTION"
sha256sum *.md | cut -c1-16
wc -l *.md
```

## In-place corrections applied before staging

- `S1_FINAL.md` G1 **and §6 I4**: frontmatter denominator corrected to all 9 project-store skills in both the gate and the evidence row (Bonsai review caught the stale `5/6` at line 219); `S6-G0a` named as pointer-audit owner (X1, X3).
- `S2_FINAL.md` §11: `ETD` semantics closed by S5 M11 (504/504, USD) — no longer MEASURE-FIRST (X2).
- `S5_FINAL.md` `ob_column_status`: constant-zero set corrected to 7 incl. `spread_bps` (X7).

## Gate order (single sequence satisfying all six plans)

**Section order is canonical in `model_proposals/HANDOVER_PHASE6.md:72`:** `S5-tooling-extract (O3) → S4-fills (O2) → S3-evidence (O1) → S1-tree (O4,O5) → S2-report → S6-skills`. The gate list below is that order expanded into executable steps — it must agree with HANDOVER, not replace it. (Corrected 2026-12-07: an earlier draft put `S6-G0a` at step 1; O5 only requires the audit before S1's path freeze, not before tooling extraction.)

1. `S5-G0` extract `query-ai-scripts/` + classifier to `tooling/live/query-ai/`; S4 archive excludes it (O3)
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
- **Extract live tooling before any archive sweep** (O3) — the coach calls those scripts.
- **Generated indexes only**; no second hand-maintained list (S3 N8).
- **Idempotent re-runs** keyed by input digest (S4 N8).
- **Never fabricate** an unrecoverable field — `NOT-RECOVERABLE` / `DB_UNRESOLVED`.
- **A green gate is not evidence**: read the artifact's actual values.
- Free-tier rails (`*-free`, `*-free` Orca) log/train upstream — no positions or proprietary logic.

## Status

**Planning phase complete.** All six sections have a frozen FINAL plan, the cross-section seams are resolved or explicitly assigned to a named owner, and the remaining uncertainties are measurements bound to gates — not unresolved design questions. Production execution starts from the gate order above.
