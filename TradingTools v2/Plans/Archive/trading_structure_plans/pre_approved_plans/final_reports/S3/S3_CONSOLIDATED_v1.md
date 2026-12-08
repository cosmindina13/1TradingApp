# S3 CONSOLIDATED — RULEBOOK (iteration 1: coordinator reduction)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S3 RULEBOOK (the consolidated labelled rulebook)
> Basis: HANDOVER_PHASE6 §3/§4/§6, P2_S3_FINAL, P3_S3_DATA, and the four proposals
> (raccoon v2, tinsel v2, seaglass v2, hy4 v2). For S3 all four are v2 (no v3_FULL exists).
> Rule: **plans only** — no file moved, no DB written.
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.

---

## 0. One-line finding

**The rulebook is in far better shape than three plans claimed — 29 of 32 rules are complete, the index is set-identical to the headings, and the only real casualty is a number that never existed.** The consolidated design: **32 rules (derived, never stored)**, `R-MGMT-07` retired + tombstoned, `R-DIR-01` never minted (quotation prose), `R-MGMT-09` moved to observations, a **generated** index (appendix discarded), a **consumer-typed** record (status/precedence/trigger/evidence), and **evidence extracted to DB before archive** (O1).

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S3's action |
|---|---|---|
| **O1** Evidence to DB BEFORE archive (8 dated rules live in the 07-27/28 + 08-03 blocks S4 archives) | S3→S4 | evidence gate before archive |
| **O6** `PHASE_*` ⊥ `R-SESSION-*` (no join) | S3↔S5 | `window_bounds` bridge, no token join |
| S3 labels before S2 template | S3→S2 | `ref` table is the ONLY ID source for S2 |

---

## 2. The rule census — 32, derived (the 28/31/32 conflict settled)

| Source | Count | Note |
|---|---:|---|
| `TradingRuleBook.md:4` frontmatter `rules_count` | **28** | stale hand-stored — never derived |
| `###` headings with an R-ID | **32** | per-prefix LIQ 7 · ENTRY 10 · MGMT 8 · MISTAKE 4 · SESSION 3 |
| `TradingRuleBook-index.md` Quick Table | **32** | **set-identical** to headings (∅ both ways) |
| Appendix (`RB:1045-1074`) | **27** | 6 missing + 1 phantom (R-DIR-01) |
| Distinct IDs cited in rulebook text | **33** | 32 + R-DIR-01 |

**Ruling: 32, derived at build, never stored.** `rules_count` computed, not hand-written (same error class as S1's `duration_min` 10/10).

---

## 3. The target model — consumer-typed, two surfaces, one registry

| Layer | Contents | Consumer |
|---|---|---|
| `rules/` (normative) | 31 rules (32 − R-MGMT-09 moved out) + OBV-MFI namespace separate `status=TESTING` | pre-trade gate + post-trade audit |
| `observations/` | R-MGMT-09 + future non-penalizable notes | annotation only, never pass/fail |
| `rule_index` (generated) | derived from headings; no stored count, no appendix source | lookup / cross-ref / validation |
| `evidence/` (DB-backed) | rule_id → session_date/trade_id/source_file/claim | audit / trust / archive survival |
| `checks/` (typed predicate) | per-assertion predicate where testable; judgment otherwise | analysis tooling |
| **in-session card** (derived) | rule_id@lifecycle + trigger (≤80 c) + action (≤200 c); six-rule bundle ≤1,400 c | trader under time pressure |
| **study surface** | full body incl. dated narratives + cost ranges | post-session study |

**Core record:** `rule_id`, `title`, `section`, `status` (ACTIVE|TESTING|OBSERVATION|RETIRED), `origin`/`origin_ref`/`origin_at_utc`, `concept`, `trigger_conditions`, `assertions[]`, `action`, `evidence_refs[]`, `checkability` (TESTABLE|MIXED|JUDGMENT), `query_intent`, `bound_query` (nullable, executable=false until verified), `lifecycle`+`transitions[]`+`superseded_by`. `Visual` optional; `Tags`/`Cross-references` generated.

---

## 4. What dies / merges / moves

1. **`rules_count: 28`** → derived (never stored).
2. **`R-MGMT-07`** → RETIRE + tombstone (0 occurrences anywhere; P2's "in the appendix" is false).
3. **`R-DIR-01`** → NEVER MINT (1 occurrence, `RB:1080`, quotation prose) + tombstone note.
4. **`R-MGMT-09`** → MOVE to `observations/` (1/8 fields; self-declared "NOT A PENALIZABLE RULE").
5. **Appendix as index source** → DROP; generate index from headings (27 rows ≠ 32).
6. **Per-rule stored Tags/Xrefs/Visual boilerplate** → generate / make optional.
7. **Data Parameters SQL as "executable"** → DEMOTE to `query_intent` + unbound reference (0/3 sampled run; `bars` table absent).
8. **`Characteristics`** → RENAME `Trigger Conditions` (adds numbers vs Concept in 19/31).
9. **ET rule-text literals** → convert 7 to UTC; keep `RB:903-904` as labelled conversion table.
10. **`trading-reference.md` as rule source** → semantic pass over its 23 rules (0% text-identity dup; meaning-dup only).
11. **Composite rules** → `assertions[]` (25/31 have ≥6 assertion-units); keep parent ID.
12. **In-rule evidence narratives** → DB-backed `evidence` rows before archive (O1).

---

## 5. Migration order with gates (each returns 0 rows / exact count)

| # | Step | Gate |
|---|---|---|
| 1 | Census gate (read-only) | 32/33/32 + R-MGMT-07 absent + R-DIR-01 quotation-only |
| 2 | Namespace gate | tombstone R-MGMT-07/R-DIR-01; R-MGMT-09 → observations; no silent ID loss |
| 3 | Schema gate | rename Trigger Conditions; add Status/Precedence/Origin/Lifecycle; demote SQL; Visual optional |
| 4 | Threshold-registry gate | 4 conflict families (30/50% compression, stop 1-2 ATR/5-8 ticks, target ladder, volume 1.5/2/3×) → one value or two named scopes |
| 5 | Card projection gate | six-rule card ≤1,400 c (measured 1,283); every card has trigger+action; no hand edits |
| 6 | Citation-shape gate | actions ≤200 c with ≥1 numeric trigger, or whitelist JUDGMENT |
| 7 | Checkability gate | 18 TESTABLE / 10 MIXED / 3 JUDGMENT; TESTABLE name concrete columns |
| 8 | **Evidence gate (O1)** | evidence rows keyed by rule_id+session_date(+trade_id) BEFORE S4 archive; evidence_count≥0 |
| 9 | Semantic disposition (09) | 23/23 rules → R-ID or guidance/new-ID; 0% text-dedup not used as justification |
| 10 | Index generation | generated index set == heading set (minus tombstones); no `\|\|` rows |

**Hard rule: gate 8 BEFORE any archive (O1).**

---

## 6. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `status` | enum ACTIVE|TESTING|OBSERVATION|RETIRED | 0 explicit status today; OBV legend isolated |
| `precedence` | enum SAFETY_ANNOTATION|ENTRY_TRIGGER|RISK_BLOCK|MANAGEMENT | 0 precedence words; conflicting rules undefined |
| `trigger_conditions` | rename Characteristics; must carry testable thresholds | adds numbers in 19/31 |
| `query_intent` + `bound_query` | split Data Parameters; executable=false until verified | 0/3 sampled SQL runs; `bars` absent |
| `origin`/`origin_ref`/`origin_at_utc`/`grandfathered` | per-rule provenance; backfill UNKNOWN | 0/32 have derivable origin; 2 file stamps only |
| `assertions[]` | atomic pass/fail; `R-ENTRY-06.A1` | 25/31 composite |
| `checkability` / `predicate` | TESTABLE|MIXED|JUDGMENT; typed over bars_1min/trades | 18/10/3 split |
| `evidence_row` | rule_id+session_date+trade_id+source_file+claim_type | 7/31 dated evidence, all old-corpus (O1) |
| `lifecycle`/`transitions[]`/`superseded_by` | PROPOSED→TESTING→HOLDS→BROKEN→RETIRED | 0 transition fields; OBV 7 TESTING |
| `threshold_registry` | (concept,scope)→{value,unit,source_ids[]} | 4 conflict families |
| `card_chars` / `action_shape` | derived; ≤220 c/rule, six ≤1,400 | card 1,283 c = 1.89% of study |
| `rules_count` | DELETE stored; derive | 28 vs 32 drift |

---

## 7. Measurements — each with its command (all read_only)

- **M1 census:** `grep -c '^### ' TradingRuleBook.md` → 32; `grep -oE 'R-[A-Z]+-[0-9]+' … \| sort -u \| wc -l` → 33 (rulebook) / 32 (index).
- **M2 dead IDs:** `grep -n 'R-MGMT-07' rb idx ref` → NONE; `grep -n 'R-DIR-01' rb` → `RB:1080` quotation only.
- **M3 field coverage:** Tag 32 · six fields 31 · Visual 29 · R-MGMT-09 = 1/8.
- **M4 09 dup:** line-identity **0.0%**; Jaccard ≥30% → 0/183; rules ≥25% → 0/23.
- **M5 ET literals:** 8 total; 2 are the `RB:903-904` conversion table (legit); 7 rule-text → UTC.
- **M6 SQL:** 21 placeholder lines, 55 SQL-ish; table refs `bars_1min`×31, `trades`×7, `bars`×6, `bars_15sec`×4; `bars` MISSING; R-LIQ-01/06 literal FAIL; bound `bars_1min` query OK.
- **M7 status/precedence:** 0 precedence/conflict words; 0 `**Status**` fields.
- **M8 concept↔chars:** mean Jaccard 0.242; chars add numbers in 19/31.
- **M9 citations:** only **6 of 32** IDs ever cited (R-MGMT-02×9, R-MGMT-05×4, R-ENTRY-02×4, R-MGMT-04×3, R-LIQ-06×3, R-ENTRY-01×3) — 81% unreferenced.
- **M10 granularity:** 25/31 ≥6 assertion-units; mean 6.13.
- **M11 checkability:** 18 TESTABLE / 10 MIXED / 3 JUDGMENT; 29/31 have SQL block.
- **M12 similarity:** 91/465 pairs ≥0.25; top LIQ-01/02 0.563 (mirror, keep separate).
- **M13 evidence:** 7/31 dated evidence; dates 07-27/28/08-03 (+09-02 audit) — all old-corpus (O1).
- **M14 origin:** 0/32 derivable origin; 2 file stamps (`last_audited 2026-09-02`, `created 2026-07-28`).
- **M15 threshold conflicts:** 4 families (30/50%, 1-2 ATR/5-8 ticks, target ladder, 1.5/2/3×).
- **M16 card:** six-rule card 1,283 c = 1.89% of 67,994-char study; 31-rule card 7,347 c.
- **M17 cited-vs-uncited:** cited 183 c/4.17 nums/6-6 `$` vs uncited 236.6 c/2.84 nums/23-26 `$`; 0/6 vs 7/26 dated.

---

## 8. Decisions (recommendation + rejected)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| S3-D1 | count | 32, derived | 28 (hand) or 31 (S1 guess) |
| S3-D2 | R-MGMT-07 | retire + tombstone | invent a rule — fabrication |
| S3-D3 | R-DIR-01 | never mint + tombstone | treat as dangling cross-ref |
| S3-D4 | 09 disposition | semantic pass, 23 rules each a destination | delete on 65% text-dup (measures 0%) |
| S3-D5 | R-MGMT-09 | move to observations | keep in rules (non-homogeneous) |
| S3-D6 | OBV-MFI | separate namespace, status=TESTING | merge into R-ENTRY |
| S3-D7 | ET literals | convert 7; keep conversion table | flag-and-defer |
| S3-D8 | SQL | demote to query_intent; bound only when verified | keep as-is (0/3 run) |
| S3-D9 | status/precedence | add both; minimal conflict default | no model — undefined behavior |
| S3-D10 | granularity | rule=container, assertion=atomic | whole-rule only — hides partial fail |
| S3-D11 | checkability | 18/10/3; bind TESTABLE first | all/none executable |
| S3-D12 | edit discipline | owner+vintage+changelog | informal edits — silent drift |
| S3-D13 | origin | per-rule origin; backfill UNKNOWN | infer from cost ranges — fabrication |
| S3-D14 | lifecycle | transitions[] + superseded_by, acyclic | delete ID — breaks 6 cited |
| S3-D15 | threshold registry | one value per (concept,scope) | arbitrary pick — silent risk change |
| S3-D16 | two surfaces | derived ≤1,400-c card + full study body | full book on trading screen — nobody reads it |
| S3-D17 | rebuild spec | actions ≤200 c, ≥1 numeric trigger | delete 26 uncited — silence may be diligence |
| S3-D18 | evidence | DB rows before archive (O1) | markdown-only — archive makes rules unfalsifiable |

---

## 9. Rejected because (explicit)

| Dropped | Because |
|---|---|
| `rules_count: 28` | stale hand value; 32 headings (M1) |
| R-MGMT-07 as a rule | 0 occurrences anywhere (M2) |
| R-DIR-01 as an ID | quotation prose at RB:1080 (M2) |
| R-MGMT-09 in `rules/` | 1/8 fields, self-declared observation (M3) |
| Appendix as index source | 27 rows, 6 missing, 1 phantom (M1) |
| stored Tags/Xrefs/Visual boilerplate | derivable / no consumer |
| Data Parameters SQL as executable | 0/3 run; `bars` absent (M6) |
| 65% duplication claim | 0.0% line-identity (M4) |
| ET literals left as-is | violates UTC-only law (M5) |
| merge LIQ-01/02 | mirror concepts, not duplicates (M12) |
| delete 26 uncited rules | silence may be diligence gap, not rot (M9) |
| full 1,079-line book mid-session | 67,994 chars; nobody reads it (M16) |
| hand-written cheat sheet | second source, drifts like rules_count (M16) |
| infer origin from cost ranges | fabrication (M14) |
| markdown-only evidence | archive makes 7 rules unfalsifiable (M13, O1) |

---

## REVIEW
```
DONE: S3 consolidated reduction (iteration 1). 9 sections + explicit rejected-because.
      Census 32 derived; R-MGMT-07 retire; R-DIR-01 never-mint; R-MGMT-09 out; generated index;
      consumer-typed record; two surfaces; evidence-before-archive (O1). 18 decisions, 17 measurements.
WORK: Read P2/P3 + raccoon/tinsel/seaglass/hy4 v2. Applied O1/O6 + S3-labels-first.
VERIFIED: numbers carried from the four proposals' command-backed measurements (M1-M17).
UNCERTAIN: 07-28/07-29 md baselines absent; assertion/checkability splits are lexical heuristics;
          R-RETIRED membership (5 vs 3 named) MEASURE-FIRST.
NEXT: hand to Bonsai (xhigh, 68k subagent) for iteration 2.
```