# P3-S3 — RULEBOOK data shape (Phase 3)

## 1. Actual rulebook shapes found (per file: rule-ID ranges, sections, line counts)

- `TradingRuleBook.md` — 1079 lines (`wc -l`), ~10,271 words. §1 Liquidity L16, §2 Entry L168, §3 Trade Management L308, §4 Mistake Patterns L458, §5 Session Structure L852, §6 Safe Trading L984, Appendix L1045. 32 `###` rule headings: R-LIQ-01..07 (7; 06/07 at L580/L613 inside §4), R-ENTRY-01..10 (10), R-MGMT-01..06,08,09 (8; 09 heading format differs, L1029), R-MISTAKE-01..04 (4), R-SESSION-01..03 (3). Per-rule template fields (Concept…Cross-references) occur 29–32× each; Visual only 29×.
- `TradingRuleBook-index.md` — 169 lines. Quick Table L8–43 (32 rows), Scenario Cheat Sheet L47–111, Tag Index L113–154, Cross-References L158–164.
- `trading-reference.md` ("09") — 183 lines. Trading Rules L7–33, Market Information L35–84, Coaching L86–117, Mistakes/Scale-Out/Holding/Direction L119–154, Cross-References L156–168, Data Gaps L172–181.
- `OBV_MFI_RuleBook.md` — 80 lines. OBV-MFI-01..07 all `TESTING` (L36–42), EX-1 L51, EX-2 L62, open questions L71–76. Zero OBV-MFI IDs in other three files.

## 2. Field-level disposition (KEEP / MERGE / DB-ONLY / DROP)

| Field | Disposition |
|---|---|
| rule ID, title, section, status (penalizable vs observation-only, TESTING/HOLDS/BROKEN) | KEEP — primary key/content of rules table |
| Concept + numeric thresholds (e.g. volume >40% drop, CVD ±50) | KEEP — structured trigger/signature parameters |
| Characteristics bullets | MERGE into trigger/signature/detection fields |
| Visual (Heatmap/DOM) prose | MERGE shortened into Concept; boilerplate DROP |
| Data Parameters SQL | DB-ONLY — query registry keyed by rule ID; bind placeholders to real columns before use |
| Analysis Integration narrative (session/trade IDs, $ costs) | DB-ONLY — evidence table keyed by trade/session |
| What to Do Differently | KEEP — action field |
| Tags, Cross-references, Appendix, Index quick/tag tables | MERGE into one generated index (tags[], xrefs[]); duplicates DROP |
| Scenario Cheat Sheet, 09 restatements | DROP duplicated restatements; keep pointers |
| Emoji, persona voice, frontmatter `rules_count` | DROP (count derived, never hand-stored) |
| 09 coaching/data-gaps; OBV examples | KEEP/MERGE — coaching section; examples to evidence |

## 3. Slop / too verbose / repeated content (file + line)

- Frontmatter stale: `TradingRuleBook.md:4` says `rules_count: 28`; actual headings = 32.
- Verbose boilerplate: Visual paragraphs `TradingRuleBook.md:28,56,84,107` repeat generic heatmap prose.
- Duplicate evidence: Trades 3/5 `$495/$300` narrative at `TradingRuleBook.md:842` (R-MGMT-08) repeated at `:1035` (R-MGMT-09); session narrative also `:883,928,968,1019`.
- Duplicate indexes: Appendix `TradingRuleBook.md:1045–1074` = Index Quick Table `:8–43`; Tag Index `index:113–154` = per-rule Tags (RB `:40`); Scenario `:47–111` restates titles/actions.
- 09 restatements: `trading-reference.md:9–33,57–84,119–154,156–168` all map to existing RB rules.
- Contradiction: ADX thresholds `trading-reference.md:82–84` vs "no ADX" `TradingRuleBook.md:109`.
- Unexecutable SQL placeholders: `TradingRuleBook.md:86` (`avg_volume_threshold`), `:151,:663–665,:870–879` (`today,current_bucket,event_time,current_time`), `:838–839` (`session_date`).
- Stray/format defects: `TradingRuleBook-index.md:1` ("ver #"), double-pipe rows `TradingRuleBook.md:1059–1074` (16) and `index:33–40` (8).
- Internal inconsistency: OBV-MFI-05 evidence "(needs example)" `OBV_MFI_RuleBook.md:40` vs "held" in EX-2 at `:66`.

## 4. Old→new mapping (rule block -> target)

| Old block | Target |
|---|---|
| RB rule heading + Concept/Characteristics/What-to-Do | `rules` row (id,title,section,status,trigger,action) |
| RB Data Parameters SQL | query registry / evidence store, keyed by rule ID |
| RB Analysis Integration, OBV EX-1/EX-2 | evidence rows keyed by session+trade; rule references IDs |
| RB Tags + Cross-references + Appendix + Index tables | single generated index view |
| 09 restated rules/session tables | DROP, pointer to rule ID |
| 09 coaching + data-gaps | coaching section / notes table |
| OBV-MFI-01..07 table | `rules` rows, status TESTING, separate ID namespace |

## 5. Data-quality issues (dupes, missing IDs, 09 overlap)

- Missing: R-MGMT-07 has no heading, index row, or appendix row in any in-scope file (sequence jumps 06→08; RB `:791→820`, Appendix `:1064→1065`). Phantom: R-DIR-01 occurs once, `TradingRuleBook.md:1080`, with no rule block.
- Count drift: frontmatter 28 (RB:4) vs 32 headings vs 32 index/appendix rows.
- Template gaps: Visual missing R-MGMT-08 (RB:820), R-ENTRY-10 (RB:988); R-MGMT-09 (RB:1029–1041) lacks 7/8 fields.
- Format: 16 `||` appendix rows, 8 `||` index rows (above).
- SQL drift: `bars` ×6 vs `bars_1min` ×31 vs `trades` ×7; unbound placeholders (§3).
- 09 overlap: restating sections ~126/183 lines (L7–33,35–84,119–154,156–168); unique ~L86–117,172–181. Duplicate % unmeasured.
- Time-format conflict: "20:30 ET" at `trading-reference.md:28,127`, `index:71,92`, RB:552–572 vs UTC-only project rule — flag, do not silently convert.

## 6. How we validate (rule-ID census, overlap)

- Census: `grep -oE 'R-[A-Z]+-[0-9]+' <file> | sort -u` per file; diff heading IDs vs Appendix vs Index IDs; expect exact set equality after resolving 07/R-DIR-01.
- Heading/field census per block; report missing-field blocks.
- Overlap: normalised-line/block hash between 09, Index, and RB; report duplicated blocks with line ranges before DROP.
- Spot-check: each kept ID → exactly one target row; each evidence ID exists.

## 7. What must be MEASURED before building

- Re-run census at build time (files may drift); locate or formally retire R-MGMT-07 and R-DIR-01.
- Line-level duplicate % for 09/Index/Appendix (not the claimed estimate).
- Bind SQL placeholders/tables/columns to actual DB schema; prove execution.
- Source of $ cost ranges in Analysis Integration (measured or illustrative?).
- ET→UTC mapping for "20:30 ET" occurrences — decide from source sessions, never guess.
- OBV evidence count vs ≥3 HOLDS bar (OBV:8–9); resolve 05 contradiction.

## 8. One risk

Promoting the defective Appendix/Index (double-pipes, missing R-MGMT-07) to the single generated index makes parsers silently drop or misread rules, corrupting every downstream cross-reference.
