# Raccoon S3 Proposal — RULEBOOK v2

> **Author:** Raccoon (Hermes coordinator, deepseek/deepseek-v4.1-flash-1017)
> **Date:** 2026-12-06
> **Section:** S3 RULEBOOK — the consolidated labelled rulebook
> **Basis:** P2_S3_FINAL.md + P3_S3_DATA.md + P2_POLISH.md + raccoon S2 + **live measurement of all 6 rule files** (every number below came from a script this session)
> **Rule:** Plans only. No file moves. No DB writes. `pre_approved_plans/` untouched.

---

## 1. The rule census — the 28/31/32 conflict is settled, and it was the wrong question

P2_S3 §1 says 28. P3_S3 §1 says 32 headings. S1 said 31. **Measured: 32 headings, 32 index rows, 27 appendix rows, 33 distinct IDs cited in the rulebook text, and 28 in the frontmatter.**

| Source | Count | Detail |
|---|---|---|
| `TradingRuleBook.md:4` frontmatter `rules_count` | **28** | stale hand-stored value — never derived |
| `###` headings with an R-ID | **32** | every heading has an ID; 32 headings = 32 IDs |
| `TradingRuleBook-index.md` Quick Table | **32** | **set-identical to headings** — `index − headings = ∅` and `headings − index = ∅` |
| Appendix (`RB:1045-1074`) | **27** | 6 missing (R-LIQ-06/07, R-ENTRY-06..09) + 1 phantom (**R-DIR-01**) |
| Distinct IDs cited anywhere in the rulebook | **33** | 32 + R-DIR-01 |

Per-prefix: **LIQ 7 · ENTRY 10 · MGMT 8 · MISTAKE 4 · SESSION 3 = 32.**

**So the count question resolves cleanly: 32 is the number.** The frontmatter's 28 is a hand-stored derived value that drifted — exactly the class of error S1 flagged (`duration_min` wrong 10/10). **`rules_count` must be derived, never stored.**

The real defect is not the count. It is these:

1. **`R-MGMT-07` does not exist.** P2_S3 §4-2 says "locate and label it — dropping an ID from a closed vocabulary is worse than a gap." Measured: **zero occurrences** of `R-MGMT-07` in `TradingRuleBook.md`, `TradingRuleBook-index.md`, or `trading-reference.md`. The sequence is 01-06, 08, 09. P2's "referenced in the appendix" is false; P2_S3 §1 line 9 itself hedges with "locate or retire". **Recommendation: retire with a tombstone. Do not invent a rule to fill a number.**
2. **`R-DIR-01` is a phantom in a quotation.** It appears exactly once, `RB:1080`, inside example prose: *"Rule R-DIR-01 violated" — not "you fought the trend."* It is an illustrative string, not a rule and not a dangling reference. **It is a tombstone-candidate for a different reason: it must never become an ID.**
3. **`R-MGMT-09` is not a rule.** It is 14 lines, **1 of the 8 template fields**, and its own first line is `⚠️ NOT A PENALIZABLE RULE — OBSERVATION ONLY`. P2_S3 §1 calls it "observation-only" and then files it under MANAGEMENT anyway.

---

## 2. The 8-field template — measured coverage, and the three defects

Every rule was checked for `Concept / Characteristics / Visual / Data Parameters / Analysis Integration / What to Do / Tags / Cross-references`.

| Field | Present in |
|---|---|
| Tags | **32/32** |
| Concept, Characteristics, Data Parameters, Analysis Integration, What to Do, Cross-references | **31/32** (each) |
| Visual | **29/32** |

Three blocks are incomplete, and only three:

| Rule | Fields | Defect |
|---|---|---|
| `R-MGMT-08` | 7/8 | no **Visual** |
| `R-ENTRY-10` | 7/8 | no **Visual** |
| `R-MGMT-09` | **1/8** | only Tags — no Concept, Characteristics, Visual, Data Parameters, Analysis Integration, What to Do, Cross-references |

**This is a much healthier picture than P3_S3 implies.** P3 says "R-MGMT-09 lacks 7/8 fields" and lists R-MGMT-08/ENTRY-10 as template gaps — all three reproduced. But **29 rules are complete**, so the schema is real and enforced in practice, not aspirational. The migration is a **3-block repair, not a 32-block rewrite.**

---

## 3. The `trading-reference.md` ("09") duplication claim is FALSE as stated — and the truth is bigger

P2_S3 §2 claims ~65% duplicate. P3_S3 §5 claims "restating sections ~126/183 lines". **Measured three ways:**

| Test | Result |
|---|---|
| Normalised line-identity (strip `*`,`` ` ``,`#`,`>`, whitespace, lower-case, >40 chars) | **0 of 80 substantive lines identical = 0.0%** |
| Token-Jaccard, best-matching rule per 09 line, threshold ≥30% | **0 of all 183 lines** |
| Of 23 numbered rules in 09, best rule match ≥25% Jaccard | **0/23** |

**So `trading-reference.md` duplicates the rulebook in *meaning*, not in *text*.** Every line was re-authored. That is a materially different problem from "65% duplicate — delete it":

- A text-identity dedup tool would find **nothing to delete** and report the file clean.
- A semantic dedup would delete the whole file and lose the 09-only content (coaching, workflow, data-gaps).
- The dangerous case: 09 states rules the rulebook does **not** contain. `09 L12 "Max loss per day"` has no counterpart — the nearest ID, `R-MGMT-02`, is **Scale-Out Quality**, an unrelated rule. `09 L28 "End-of-session after 20:30 ET"` maps to `R-MISTAKE-04 End-of-Session Tilt`, which is about tilt, not about a P&L-positive platform close.

**Recommendation: 09 is a rules document with no IDs, not a copy of the rulebook.** It needs a **semantic** disposition pass — rule-by-rule "does an R-ID cover this concept?" — where "no ID covers it" is the likely answer for most of its 23 rules. Proposed approach in §7-D4.

---

## 4. What dies

### 4a. Content
| What dies | Why | Measured |
|---|---|---|
| Frontmatter `rules_count: 28` | stale hand-stored derived value | contradicts 32 headings / 32 index rows |
| `R-MGMT-09` as a MANAGEMENT rule | self-declared observation; 1/8 fields | `RB` heading + body |
| Appendix as a second index | 27 rows ≠ 32 headings; **6 missing, 1 phantom** | `RB:1045-1074` |
| 16 `||` double-pipe appendix rows + 8 in the index | malformed markdown table rows | `RB` appendix 16, `index` L33-40 = 8 |
| Per-rule `Tags` + `Cross-references` blocks as *stored* text | derivable from ID + one index | 32 Tags blocks, 31 Xref blocks |
| Visual boilerplate prose | repeats generic heatmap copy | P3_S3 §3 lines 28/56/84/107 — spot-checked as generic |

### 4b. Files
| What dies | Why |
|---|---|
| `trading-reference.md` as a *rules* document | §3 — it has no IDs and duplicates in meaning, so it cannot be a rule source |
| `TradingRuleBook-template.md` citations | file absent from root (S1 §3c already flagged) |

### 4c. Data quality — NEW and measured
| Defect | Measured |
|---|---|
| **ET literals against the UTC-only project law** | **8 occurrences**: `trading-reference.md:28,127`; `TradingRuleBook.md:552,555,564,570,572,903,904` — the `903/904` rows are a *conversion table* (`12:00 = 08:00 ET`), which is legitimate; the other 7 are rule text that must become UTC |
| **Table-name drift** `bars` vs `bars_1min` vs `trades` | RB: `bars_1min` ×31, `\bbars\b` ×34, `trades` ×37 — *different* counts, same query family |
| **ADX contradiction** | `trading-reference.md:82-84` sets ADX thresholds; `TradingRuleBook.md:109` says no ADX — both are in the same vocabulary, one must die |
| **OBV-MFI namespace is orphaned** | `OBV-MFI-01..07`, all status `TESTING`, **zero OBV-MFI IDs in the other three files** |

---

## 5. Measurements (each with its command)

| # | Command | Result |
|---|---|---|
| M1 | heading census: `[l for l in rb if l.startswith('### ') and PAT.search(l)]` | **32**, per-prefix 7/10/8/4/3 |
| M2 | index vs heading set diff | **∅ both directions** (32 = 32) |
| M3 | appendix vs heading set diff | appendix − headings = **{R-DIR-01}**; headings − appendix = **6** |
| M4 | `grep 'R-MGMT-07'` across rb/idx/ref | **0 occurrences** |
| M5 | `grep 'R-DIR-01'` | 1 line, `RB:1080`, inside quotation prose |
| M6 | field coverage, 32 blocks × 8 fields | Tag 32 · six fields 31 · Visual 29 · **R-MGMT-09 = 1/8** |
| M7 | 09 dup test ×3 (line-identity, Jaccard ≥30%, rules ≥25%) | **0.0% / 0 / 0** |
| M8 | ET literal census | **8**, of which 2 are a legitimate conversion table |
| M9 | OBV-MFI IDs outside `OBV_MFI_RuleBook.md` | **0** |
| M10 | `grep -ohE 'R-[A-Z]+-[0-9]+' testing_trading-11_2*/2026*.md \| sort \| uniq -c` | **only 6 of 32 IDs are ever cited**: R-MGMT-02 ×9, R-MGMT-05 ×4, R-ENTRY-02 ×4, R-MGMT-04 ×3, R-LIQ-06 ×3, R-ENTRY-01 ×3. **26 rules (81%) have zero citations in 87 trades / 13 predictions** |

---

## 6. Open decisions

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| D1 | Rule count | **32, derived.** `rules_count` computed at build, never stored | Keeping 28 (hand value) or 31 (S1's guess) |
| D2 | `R-MGMT-07` | **RETIRE + tombstone line.** It does not exist anywhere; P2's "in the appendix" is false | Inventing a rule — that is fabrication into a closed vocabulary |
| D3 | `R-DIR-01` | **Never mint it.** It is a quotation, not an ID; record it in the tombstone list so a future grep for it does not resurrect it | Treating it as a dangling cross-ref to repair |
| D4 | `trading-reference.md` disposition | **Semantic pass, not text dedup.** For each of its 23 numbered rules: "which R-ID covers this concept?" — if none, it becomes a new rule **with an ID** or moves to `guidance/`. The file dies only after every one of the 23 has a destination | Deleting on a 65% text-duplicate claim that measures **0%** |
| D5 | `R-MGMT-09` | **Move out of `rules/`** into a notes/observation store. Its own text says it is not a rule; filing it as one makes `rules` non-homogeneous | Keeping it as R-MGMT-09 (forces every rule consumer to special-case it) |
| D6 | OBV-MFI-01..07 | **Separate ID namespace, kept in `rules/`** with `status = TESTING`. 7 rules, 0 cross-references — they are currently unreachable from any session report | Merging into R-ENTRY (they are indicator rules, not entry rules) |
| D7 | ET literals | **Convert the 7 rule-text occurrences to UTC**; keep `RB:903-904` as a labelled conversion table. Never silently convert | Flag-and-defer (leaves UTC-only law violated after the rebuild) |

---

## 7. Risks

**R0 — 26 of 32 rules have never been cited, and nobody can say whether that is diligence or rot (load-bearing).** Measured: across **87 trades and 13 predictions in 5 sessions**, only **6 rule IDs** appear — `R-MGMT-02` ×9, `R-MGMT-05` ×4, `R-ENTRY-02` ×4, `R-MGMT-04` ×3, `R-LIQ-06` ×3, `R-ENTRY-01` ×3. **81% of the rulebook is unreferenced.** Two readings, and the plan must pick one:

- *Rot* — 26 rules are untested theory someone wrote once. Rebuilding them into a labelled schema canonises speculation as law.
- *Diligence gap* — the rules are real but the trader does not cite as they trade, so silence proves nothing about the rules.

**Discriminator:** the rulebook's own `Analysis Integration` field. If a rule has narrative evidence tied to a real session date and trade number, it has been *used* even if the report never cites the ID. If its Analysis Integration is generic, it has not. **This measurement must run before the rebuild**, because it decides whether `rules` holds 32 laws or 6 laws plus 26 hypotheses. Mitigation in P2's favour: keep all 32, but add a derived `evidence_count` and rank by it — do not delete on silence.

**R1 — Building on the appendix would rebuild a 27-row index against 32 rules.** P2_S3's plan promotes the appendix to "single index". Measured: it is **missing 6 rules and carries 1 phantom**. Promoting it ships an index that silently cannot resolve 6 of 32 rules (19%). *Mitigation:* D1+§1 — the index is **generated** from headings, the appendix is discarded as a source.

**R2 — The 65% duplicate claim would delete a file whose duplication is 0% by text.** Any scripted dedup against that estimate either deletes nothing (and reports success) or deletes a rules document that a text-diff cannot see. *Mitigation:* D4's semantic pass, 23 rules, each with a named destination.

**R3 — Session reports already cite R-IDs that S3 must now guarantee.** S2 measured 83 references across 3 namespaces (`R-*` 26, `#NNN` 33, `L#` 24). Of those, the `R-*` ones resolve against these 32 — the rulebook rebuild **must finish before** the report template cites anything. Booking `R-MGMT-07` retirement without a tombstone breaks the chain silently.

---

## 8. What this version does differently vs P2_S3_FINAL

1. **Settled the count as 32 with four independent sources.** P2 says 28, P3 says 32 headings, S1 says 31 — none compared them to the index or appendix. Measured: index is set-identical to headings (32=32), appendix is 27.
2. **Killed the "R-MGMT-07 is in the appendix" claim.** It appears nowhere. P2 §4-2 asked to locate it; there is nothing to locate — retire it.
3. **Identified `R-DIR-01` as quotation prose, not a rule** (RB:1080). P2 listed it as a "phantom" without classifying it; P3 called it a phantom rule. It is neither — it is a *citation example*, and the correct action is "never mint".
4. **Refuted the 65% duplication figure** (0.0% line-identity, 0/23 rule matches) and replaced it with a semantic pass over 23 rules.
5. **Measured template coverage per field** — Tag 32, six fields 31, Visual 29 — proving the migration is a 3-block repair, not a rewrite. P2/P3 assert "template gaps" unquantified.
6. **Quantified the ET violation to 8 occurrences and split the legitimate conversion table from the rule text.** P2/P3 both said "flag, do not convert" and left it open.
7. **Resolved R-MGMT-09 by removing it from `rules/`** rather than labelling it, because `rules` must be homogeneous for any schema to work.

---

## 9. Read-less protocol for S3 (models: read 5 files, not 11)

S3's source set is 2,080 lines across 6 files plus 2 plans. You need **≈5 files**.

| Group | Files | **Read** | Why the rest are redundant |
|---|---|---|---|
| The rule source | `TradingRuleBook.md` (1079) | **only §1-§3 (L1-450)** on first pass | all 32 rule blocks are one 8-field template — read 3 blocks, note the pattern, then `grep` the field census instead of reading |
| The index | `TradingRuleBook-index.md` (169) | **`grep -n '^| R-'`** | its Quick Table is set-identical to the headings — you gain nothing by reading the Scenario/Tag/Xref sections |
| The "duplicate" | `trading-reference.md` (183) | **only L7-33** (its 10 Hard Rules) | that is where the duplication claim lives; the rest is coaching. **Do not read it in full to compare** — use the §3 measurements |
| The template | `TradingRuleBook.md` rule blocks | 3 sample blocks | 29/32 are complete — the pattern is the schema |
| The plans | `P2_S3_FINAL`, `P3_S3_DATA` | both (60+78 lines) | short, and they are the thing you are competing with |

**Never read:** `trade-analysis.md` (357 l — S2 owns it), `Daily_Events_UTC.md` (212 l — event table), `OBV_MFI_RuleBook.md` in full (`grep 'OBV-MFI-'` gives all 7 in 1 s).

Fingerprint recipe:
```bash
cd "TradingTools/miniend/TradingWorkflow"
grep -c '^### ' TradingRuleBook.md                          # 32
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook.md | sort -u | wc -l   # 33 (32 + R-DIR-01)
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook-index.md | sort -u | wc -l  # 32
```

---

*Soft paw moment* ✨ — the rulebook is in far better shape than three plans said. 29 of 32 rules are complete, the index already matches the headings exactly, and the only real casualty is a number that never existed. If it all goes wrong, we can always live in the walls. 🦝
