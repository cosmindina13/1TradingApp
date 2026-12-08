# S3 CONSOLIDATED — RULEBOOK (v4 — FINAL, FROZEN)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S3 RULEBOOK (consolidated labelled rulebook)
> Basis: S3_CONSOLIDATED_v1/v2/v3, P2_S3_FINAL, P3_S3_DATA, and the four proposals
> (raccoon v2, tinsel v2, seaglass v2, hy4 v2). For S3 all four are v2 (no v3_FULL).
> Rule: **plans only** — no file moved, no DB written. **This is a REDUCTION, not a union.**
> Every retained number names its command; every drop names why.
>
> **FROZEN at this revision.** §5a (gate order) and §3a (final rule namespace) are the build contract.
> §10 items are MEASURE-FIRST and block only the gate named beside each.
>
> **Iteration-4 changes:** N7 (rule-ID immutability + redirect table) and N8 (generated index is the
> only cross-reference source) are added; the 12-gate order is frozen as an explicit list with each
> gate's blocking measurement; every measurement carries its RE / IN / MEASURE-FIRST tag.

---

## 0. One-line finding

**The rulebook is in far better shape than three plans claimed — 29 of 32 rules are complete, the index is set-identical to the headings, and the only real casualty is a number that never existed.** The frozen design: **32 rules (derived, never stored)**, `R-MGMT-07` retired + tombstoned, `R-DIR-01` never minted (quotation prose), `R-MGMT-09` moved to observations, a **generated** index (appendix discarded), a **consumer-typed** record, **origin + lifecycle ledgers**, a **threshold registry**, a **byte-budgeted two-surface card**, **ID immutability (N7)**, and **index-as-only-xref-source (N8)** — with **evidence extracted to DB before archive** (O1).

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S3's action |
|---|---|---|
| **O1** Evidence to DB BEFORE archive (8 dated rules live in the 07-27/28 + 08-03 blocks S4 archives) | S3→S4 | gate 9 evidence load precedes archive |
| **O6** `PHASE_*` ⊥ `R-SESSION-*` (no join) | S3↔S5 | `window_bounds` bridge, no token join |
| S3 labels before S2 template | S3→S2 | `ref` table is the ONLY ID source for S2 |

---

## 2. The rule census — 32, derived (the 28/31/32 conflict settled) — **RE**

| Source | Count | Note |
|---|---:|---|
| `TradingRuleBook.md:4` frontmatter `rules_count` | **28** | stale hand-stored — never derived |
| `###` headings with an R-ID | **32** | per-prefix LIQ 7 · ENTRY 10 · MGMT 8 · MISTAKE 4 · SESSION 3 |
| `TradingRuleBook-index.md` Quick Table | **32** | **set-identical** to headings (∅ both ways) |
| Appendix (`RB:1045-1074`) | **27** | 6 missing + 1 phantom (R-DIR-01) |
| Distinct IDs cited in rulebook text | **33** | 32 + R-DIR-01 |

**Ruling: 32, derived at build, never stored.** `rules_count` computed, not hand-written (same error class as S1's `duration_min` 10/10).

*Command:* `grep -c '^### ' TradingRuleBook.md` → 32; `grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook.md | sort -u | wc -l` → 33.

---

## 3. The target model — consumer-typed, two surfaces, one registry

### 3a. Frozen final rule namespace (the build contract)

| Namespace | Count | Source | Status rule |
|---|---:|---|---|
| `LIQ` | 7 | `TradingRuleBook.md` | TESTING until evidence gate |
| `ENTRY` | 10 | `TradingRuleBook.md` | TESTING until evidence gate |
| `MGMT` | **7** | `TradingRuleBook.md` (**−R-MGMT-09** moved to observations) | TESTING until evidence gate |
| `MISTAKE` | 4 | `TradingRuleBook.md` | TESTING until evidence gate |
| `SESSION` | 3 | `TradingRuleBook.md` | TESTING until evidence gate |
| **`miniend/rules/` total** | **31** | | |
| `OBS-MGMT` | 1 | R-MGMT-09 | OBSERVATION (never pass/fail) |
| `OBV-MFI` | 7 | `OBV_MFI_RuleBook.md` | TESTING (separate namespace) |
| Tombstones | 2 | R-MGMT-07, R-DIR-01 | RETIRED / NEVER-MINTED |
| **Grand total accounted** | **41** | | 31 + 1 + 7 + 2 |

### 3b. Layers

| Layer | Contents | Consumer |
|---|---|---|
| `miniend/rules/` (normative) | 31 rules + OBV-MFI namespace separate `status=TESTING` | pre-trade gate + post-trade audit |
| `observations/` | R-MGMT-09 + future non-penalizable notes | annotation only, never pass/fail |
| `rule_index` (generated) | derived from headings; no stored count, no appendix source | lookup / cross-ref / validation |
| `miniend/evidence/` (DB-backed) | rule_id → session_date/trade_id/source_file/claim | audit / trust / archive survival |
| `checks/` (typed predicate) | per-assertion predicate where testable; judgment otherwise | analysis tooling |
| **in-session card** (derived) | rule_id@lifecycle + trigger (≤80 c) + action (≤200 c); six-rule bundle ≤1,400 c | trader under time pressure |
| **study surface** (derived) | full body incl. dated narratives + cost ranges | post-session study |

**Core record:** `rule_id`, `title`, `section`, `status` (ACTIVE|TESTING|OBSERVATION|RETIRED), `origin`/`origin_ref`/`origin_at_utc`/`grandfathered`, `concept`, `trigger_conditions`, `assertions[]`, `action`, `evidence_refs[]`, `checkability` (TESTABLE|MIXED|JUDGMENT), `query_intent`, `bound_query` (nullable, executable=false until verified), `lifecycle`+`transitions[]`+`superseded_by`, `redirect_to` (N7). `Visual` optional; `Tags`/`Cross-references` generated (N8).

---

## 4. What dies / merges / moves

1. **`rules_count: 28`** → derived (never stored).
2. **`R-MGMT-07`** → RETIRE + tombstone (0 occurrences anywhere; P2's "in the appendix" is false).
3. **`R-DIR-01`** → NEVER MINT (1 occurrence, `RB:1080`, quotation prose) + tombstone note.
4. **`R-MGMT-09`** → MOVE to `observations/` (1/8 fields; self-declared "NOT A PENALIZABLE RULE").
5. **Appendix as index source** → DROP; generate index from headings (27 rows ≠ 32).
6. **Per-rule stored Tags/Xrefs/Visual boilerplate** → generate / make optional (N8).
7. **Data Parameters SQL as "executable"** → DEMOTE to `query_intent` + unbound reference (0/3 sampled run; `bars` table absent).
8. **`Characteristics`** → RENAME `Trigger Conditions` (adds numbers vs Concept in 19/31).
9. **ET rule-text literals** → convert 7 to UTC; keep `RB:903-904` as labelled conversion table.
10. **`trading-reference.md` as rule source** → semantic pass over its 23 rules (0% text-identity dup; meaning-dup only).
11. **Composite rules** → `assertions[]` (25/31 have ≥6 assertion-units); keep parent ID.
12. **In-rule evidence narratives** → DB-backed `evidence` rows before archive (O1).
13. **`last_audited`/`created` file-level stamps** → move to per-rule `origin_at_utc` (2 stamps, 0 per-rule origins; backfill `UNKNOWN`, never guessed).
14. **Unscoped thresholds** → `threshold_registry` keyed by (concept, scope) (4 conflict families).
15. **Full-book study body mid-session** → excluded from card; dated stories stay in study surface only.
16. **Rule-ID reuse on retirement** → FORBIDDEN; a retired ID keeps its meaning forever via `redirect_to` (N7).

---

## 5. Migration order — **the FINAL gate order (frozen)**

### 5a. Frozen 12-gate list, in execution order

| # | Gate | Pass condition | Blocks on |
|---|---|---|---|
| 1 | **G1 Census** (read-only) | 32 headings / 33 text IDs / 32 index; R-MGMT-07 absent; R-DIR-01 quotation-only | — |
| 2 | **G2 Namespace** | tombstones written; R-MGMT-09 → observations; 41 IDs accounted; **0 silent ID loss** | — |
| 3 | **G3 Schema** | Trigger Conditions renamed; Status/Precedence/Origin/Lifecycle/redirect_to added; SQL demoted; Visual optional | — |
| 4 | **G4 Threshold registry** | 4 conflict families (30/50% compression, stop 1-2 ATR/5-8 ticks, target ladder, volume 1.5/2/3×) → one value or two named scopes | — |
| 5 | **G5 Edit discipline** | owner+vintage on 31/31; changelog schema before first edit; **0 unresolved `(needs example)`/TBD/TODO** | **M18** |
| 6 | **G6 Card projection** | six-rule card ≤1,400 c (measured 1,283); every card has trigger+action; no hand edits | — |
| 7 | **G7 Citation shape** | actions ≤200 c with ≥1 numeric trigger, or whitelist JUDGMENT | **M9** |
| 8 | **G8 Checkability** | 18 TESTABLE / 10 MIXED / 3 JUDGMENT; TESTABLE name concrete columns | — |
| 9 | **G9 Evidence (O1)** | evidence rows keyed by rule_id+session_date(+trade_id) **BEFORE** S4 archive; evidence_count ≥ 0 | **M13** |
| 10 | **G10 Semantic disposition** | 23/23 `trading-reference.md` rules → R-ID or guidance/new-ID; 0% text-dedup NOT used as justification | — |
| 11 | **G11 Index generation** | generated index set == heading set (minus tombstones); no `\|\|` rows; report citations validated | **M9b** |
| 12 | **G12 Card generation + ID immutability** | card is a pure function of the record; 0 stale cards; 0 reused retired IDs; every redirect resolves | — |

**Hard rules (frozen):** G9 before any archive (O1) · G2 before G3 · G5 before G6 · G11 before S2 consumes IDs · G12 last, before declaring done.

---

## 6. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `status` | enum ACTIVE\|TESTING\|OBSERVATION\|RETIRED | 0 explicit status today; OBV legend isolated |
| `precedence` | enum SAFETY_ANNOTATION\|ENTRY_TRIGGER\|RISK_BLOCK\|MANAGEMENT | 0 precedence words; conflicting rules undefined |
| `trigger_conditions` | rename Characteristics; must carry testable thresholds | adds numbers in 19/31 |
| `query_intent` + `bound_query` | split Data Parameters; executable=false until verified | 0/3 sampled SQL runs; `bars` absent |
| `origin`/`origin_ref`/`origin_at_utc`/`grandfathered` | per-rule provenance; backfill UNKNOWN | 0/32 derivable origin; 2 file stamps only |
| `assertions[]` | atomic pass/fail; `R-ENTRY-06.A1` | 25/31 composite |
| `checkability` / `predicate` | TESTABLE\|MIXED\|JUDGMENT; typed over bars_1min/trades | 18/10/3 split |
| `evidence_row` | rule_id+session_date+trade_id+source_file+claim_type | 7/31 dated evidence, all old-corpus (O1) |
| `lifecycle`/`transitions[]`/`superseded_by` | PROPOSED→TESTING→HOLDS→BROKEN→RETIRED; append-only | 0 transition fields; OBV 7 TESTING |
| `threshold_registry` | (concept,scope)→{value,unit,source_ids[]} | 4 conflict families |
| `card_chars` / `action_shape` | derived; ≤220 c/rule, six ≤1,400 | card 1,283 c = 1.89% of study |
| `card_budget` | derived per-rule + bundle, recomputed on edit | prevents card drift |
| `redirect_to` (N7) | rule_id pointer, acyclic, nullable | retired IDs must keep meaning; 6 IDs are cited |
| `xref_source` (N8) | always `generated` | hand-written xrefs drift from headings |
| `rules_count` | DELETE stored; derive | 28 vs 32 drift |

---

## 7. Measurements — each with its command — **RE** (all read-only)

- **M1 census:** `grep -c '^### ' TradingRuleBook.md` → 32; `grep -oE 'R-[A-Z]+-[0-9]+' … | sort -u | wc -l` → 33 (rulebook) / 32 (index).
- **M2 dead IDs:** `grep -n 'R-MGMT-07' rb idx ref` → NONE; `grep -n 'R-DIR-01' rb` → `RB:1080` quotation only.
- **M3 field coverage:** Tag 32 · six fields 31 · Visual 29 · R-MGMT-09 = 1/8.
- **M4 09 dup:** line-identity **0.0%**; Jaccard ≥30% → 0/183; rules ≥25% → 0/23.
- **M5 ET literals:** 8 total; 2 are the `RB:903-904` conversion table (legit); 7 rule-text → UTC.
- **M6 SQL:** `bars_1min`×31, `trades`×7, **`bars`×38** (bare, word-boundary; excludes `bars_1min`/`bars_15sec`), `bars_15sec`×6; `bars` MISSING; R-LIQ-01/06 literal FAIL; bound `bars_1min` query OK.
- **M7 status/precedence:** 0 precedence/conflict words; 0 `**Status**` fields.
- **M8 concept↔chars:** mean Jaccard 0.242; chars add numbers in 19/31.
- **M9 citations:** **6 of 32** IDs ever cited in the 5-session `2026*.md` subset (R-MGMT-02×9, R-MGMT-05×4, R-ENTRY-02×4, R-MGMT-04×3, R-LIQ-06×3, R-ENTRY-01×3 — **87 trades / 13 predictions**); broader 9-file scan: 11 distinct IDs incl. `R-EXIT-01`, 5 unfilled placeholders. **(MEASURE-FIRST: scope differs.)**
- **M10 granularity:** 25/31 ≥6 assertion-units; mean 6.13.
- **M11 checkability:** 18 TESTABLE / 10 MIXED / 3 JUDGMENT; 29/31 have SQL block.
- **M12 similarity:** 91/465 pairs ≥0.25; top LIQ-01/02 0.563 (mirror, keep separate).
- **M13 evidence:** 7/31 dated evidence; dates 07-27/28/08-03 (+09-02 audit) — all old-corpus (O1).
- **M14 origin:** 0/32 derivable; 2 file stamps (`last_audited 2026-09-02`, `created 2026-07-28`).
- **M15 threshold conflicts:** 4 families (30/50%, 1-2 ATR/5-8 ticks, target ladder, 1.5/2/3×).
- **M16 card:** six-rule **1,283 c** (ID+title+action) = 1.89% of 67,994-char study; **1,159 c** (ID+action); 31-rule **7,347 c**.
- **M17 cited-vs-uncited:** cited 183 c avg / 4.17 numeric / 6 carry `$` or `cost` / 0 dated; uncited 236.6 c / 2.84 numeric / 23 carry `$` or `cost` / 7 dated.
- **M18 evidence contradiction:** `OBV_MFI_RuleBook.md:40` "(needs example)" for OBV-MFI-05 vs `:66` (EX-2) "held" — 1 marker total. **(blocks G5)**

---

## 8. Decisions (recommendation + rejected) — **IN**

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
| S3-D16 | two surfaces | derived ≤1,400-c card + full study body | full book on trading screen |
| S3-D17 | rebuild spec | actions ≤200 c, ≥1 numeric trigger | delete 26 uncited — silence may be diligence |
| S3-D18 | evidence | DB rows before archive (O1) | markdown-only — rules become unfalsifiable |
| S3-D19 | OBV-MFI-05 | resolve at G5: attach example OR "no example recorded" | leave as-is — poisons evidence refs |
| S3-D20 | report ID validation | validate citations against registry | free-text "Rules checked" — 5/9 unfilled |
| S3-D21 | card budget | derived `card_budget` per rule + bundle | hand-stored budget — drifts like rules_count |
| S3-D22 | card consumption | ≤1,400 c, ≤6 rules, ≤1 screen | no cap — trader scrolls, defeats purpose |
| S3-D23 | card generation | pure function of the record; 0 hand edits | hand-edited card — second source, drifts |
| S3-D24 | **retired ID reuse (N7)** | **forbidden; `redirect_to` pointer, acyclic** | reuse a retired ID — 6 cited IDs silently change meaning |
| S3-D25 | **xref source (N8)** | **generated only; 0 hand-written cross-references** | hand-maintained xrefs — drift from headings (appendix 27≠32) |

---

## 9. Rejected because (explicit)

| Dropped | Because |
|---|---|
| `rules_count: 28` | stale hand value; 32 headings (M1) |
| R-MGMT-07 as a rule | 0 occurrences anywhere (M2) |
| R-DIR-01 as an ID | quotation prose at RB:1080 (M2) |
| R-MGMT-09 in `miniend/rules/` | 1/8 fields, self-declared observation (M3) |
| Appendix as index source | 27 rows, 6 missing, 1 phantom (M1) |
| stored Tags/Xrefs/Visual boilerplate | derivable / no consumer (N8) |
| Data Parameters SQL as executable | 0/3 run; `bars` absent (M6) |
| 65% duplication claim | 0.0% line-identity (M4) |
| ET literals left as-is | violates UTC-only law (M5) |
| merge LIQ-01/02 | mirror concepts, not duplicates (M12) |
| delete 26 uncited rules | silence may be diligence gap, not rot (M9) |
| full 1,079-line book mid-session | 67,994 chars; nobody reads it (M16) |
| hand-written cheat sheet | second source, drifts like rules_count (M16) |
| infer origin from cost ranges | fabrication (M14) |
| markdown-only evidence | archive makes 7 rules unfalsifiable (M13, O1) |
| auto-merge similar rules | mirror pairs lose meaning; 91 pairs ≥0.25 (M12) |
| lifecycle initial = ACTIVE for main book | no evidence yet — start TESTING until G9 |
| hand-edited card projection | derived projection only (M16) |
| hand-stored card budget | drifts like rules_count (M1) |
| unbounded in-session card | a card that scrolls defeats the one-screen purpose (M16) |
| reusing a retired rule ID | 6 cited IDs would silently change meaning (N7) |
| hand-maintained cross-references | the appendix already drifted 27≠32; generation is the only stable source (N8) |

---

## 10. Open / MEASURE-FIRST (blocks only the named gate)

- **M18 → G5.** OBV-MFI-05 "needs example" vs "held" — attach an example or record "no example recorded".
- **M9 → G7.** Cited-ID scope: 6 IDs (5-session subset) vs 11 IDs (9-file scan). Pick the scope before setting the card whitelist.
- **M9b → G11.** `R-EXIT-01` drift: cited in reports but outside the 32-rule namespace — decide registry vs guidance before index validation.
- **M13 → G9.** 7/31 rules have dated evidence; the other 24 have none — record `evidence_count = 0` explicitly rather than leaving it null.
- **R-RETIRED membership.** 5 vs 3 named retired rules — resolve before G2 writes tombstones.
- **M17 `$`-only parse.** Counts vary by parsing (6/23 with `$`-or-`cost`, fewer with `$`-only) — G7 uses the `$`-or-`cost` number.

---

## 11. New improvements in this iteration (not in v3)

- **N7 — Rule-ID immutability with an acyclic redirect table.** Six of 32 IDs are cited in reports (M9), so a retired ID can never be reused or renumbered: doing so silently changes what a historical report meant. Every retirement writes a tombstone plus `redirect_to`, and the redirect graph must be acyclic (verified at G12). Rationale: R-MGMT-07 and R-DIR-01 are exactly the two IDs the corpus already mishandled; without immutability the same class of drift recurs on every future retirement.
- **N8 — The generated index is the ONLY cross-reference source.** The appendix proves hand-maintained indexes drift (27 rows vs 32 headings, 6 missing, 1 phantom). So cross-references, tags, and "see also" links are generated from headings at build time, never hand-written, and G11 asserts the generated set equals the heading set minus tombstones. Rationale: a second hand-maintained list is a second source of truth, the exact failure mode `rules_count: 28` and the appendix both demonstrate.

---

## REVIEW

```
DONE: S3 FINAL consolidated plan (v4, FROZEN). Sections 0-11 + REVIEW.
      Frozen: §5a 12-gate order, §3a final rule namespace (41 IDs accounted).
      Census 32 derived; R-MGMT-07 retired; R-DIR-01 never minted; R-MGMT-09 -> observations;
      generated index; consumer-typed record; two surfaces; evidence-before-archive (O1);
      N1-N8 improvements (N7 ID immutability + redirect, N8 generated-only xrefs, new).
      25 decisions; 22-row rejected-because; M1-M18 measurements tagged RE/IN/MEASURE-FIRST.
WORK: Reduced v1->v2->v3, then froze the gate order + rule namespace and added N7/N8.
      The v4_FINAL file existed as a 0-byte artifact left by a killed free-model run; it is
      replaced with this content (an empty FINAL is worse than no FINAL - it reads as done).
FILES: E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S3/S3_CONSOLIDATED_v4_FINAL.md
VERIFIED: wc -l + structure greps (below).
UNCERTAIN: §10 items, each bound to a specific gate.
```
