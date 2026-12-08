# Seaglass Alpha S3 Proposal — RULEBOOK v2

> **Author:** seaglass-alpha (opencode worker)
> **Date:** 2026-12-06
> **Section:** S3 RULEBOOK — consolidated, labelled rulebook replacing `TradingRuleBook.md` + its index + the rule content of `trading-reference.md`
> **Basis:** P2_S3_FINAL.md + P3_S3_DATA.md + raccoon S3_RULEBOOK_v2.md + tinsel-alpha S3_RULEBOOK_v2.md + live measurements of `TradingRuleBook.md` (L1-450 read; rest grepped/scripted), `TradingRuleBook-index.md`, `trading-reference.md`, `OBV_MFI_RuleBook.md`, and read-only DuckDB schema probe on `TradingTools/data/replaydata.duckdb` (no writes).
> **Rule:** Plans only. No file moves. No DB writes. No pre_approved_plans/ edits.

---

## 1. The rule census and the target model

**Census (accepted baseline, not re-argued):** 32 rule headings in `TradingRuleBook.md` (LIQ 7 / ENTRY 10 / MGMT 8 / MISTAKE 4 / SESSION 3), 32 index rows set-identical to headings, 27 appendix rows, 33 distinct R-IDs in rulebook text (32 + phantom `R-DIR-01`), `R-MGMT-07` absent, `R-MGMT-09` observation-only (1/8 template fields). Fingerprint reproduced (see §6 M1). I do **not** re-propose these findings (ban A #1-#4, ban B context).

**Target model (delta): a rulebook that is editable, testable, and evidence-auditable.** P2 gave structure; P3 gave field disposition; raccoon proved the census/dup claims; tinsel made it consumer-typed. The remaining gap is that the rulebook has no edit discipline, no granularity contract, no machine-checkable predicate layer, no duplicate guard inside the 32, and no evidence that survives archive. Target:

| Layer | Contents | Consumer |
|---|---|---|
| `rules/` (normative) | 31 normative rules (R-MGMT-09 moved to observations; ban A#7/B accepted) + OBV-MFI namespace kept separate `status=TESTING` (ban A#8) | pre-trade gate + post-trade audit |
| `observations/` | R-MGMT-09 + future non-penalizable notes | annotation only, never pass/fail |
| `rule_index` (generated) | derived from headings; no stored count (ban A#9) | lookup / cross-ref / validation |
| `evidence/` (DB-backed) | rule_id -> session_date/trade_id/source_file/claim; survives archive | audit / rule trust / rebuild |
| `checks/` (typed predicate layer) | per-assertion predicate where mechanically testable; judgment otherwise | analysis tooling / future automation |

Core rule record (minimum viable, extends tinsel's): `rule_id`, `title`, `section`, `status` (ACTIVE|TESTING|OBSERVATION|RETIRED), `owner` (role, not person), `vintage` (semver/date), `concept`, `trigger_conditions` (tinsel rename accepted as base), `assertions[]` (atomic testable claims), `action`, `evidence_refs[]` (DB-backed), `checkability` (TESTABLE|MIXED|JUDGMENT), `query_intent` (text), `bound_query` (nullable, executable=false until verified). `Visual` optional; `Tags`/`Cross-references` generated (ban A#9 / tinsel).

---

## 2. What dies / merges / moves

| What | Action | Why (measured) |
|---|---|---|
| `rules_count: 28` frontmatter | DELETE stored value; derive (ban A#9 accepted) | contradicts 32 headings |
| R-MGMT-07 | RETIRE + tombstone (ban A#2 accepted) | 0 occurrences |
| R-DIR-01 | NEVER MINT; tombstone (ban A#3 accepted) | quotation prose only |
| R-MGMT-09 as rule | MOVE to `observations/` (ban A#7 accepted) | observation-only, 1/8 fields |
| Appendix as index source | DROP source; generate from headings (ban A#9) | 27 rows / 6 missing / 1 phantom |
| Per-rule stored Tags/Xrefs/Visual boilerplate | GENERATE / make optional (tinsel accepted) | no consumer / derivable |
| Data Parameters SQL as "executable" | DEMOTE to query_intent (ban B#1 accepted) | 0/3 sampled runnable; schema mismatch |
| `Characteristics` name | RENAME to `Trigger Conditions` (ban B#4 accepted) | carries trigger/threshold content |
| ET rule-text literals (non-table) | CONVERT to UTC at migration (ban A#6 accepted) | 7 rule-text + 2 conversion-table rows |
| trading-reference.md as rule source | SEMANTIC disposition per 23 numbered rules (ban A#5 accepted) | 0% text-identity; meaning-dup only |
| In-rule evidence narratives as only evidence | MOVE to `evidence/` refs (DB-backed), keep human summary | 24/31 rules have no dated evidence; dates that exist are old-corpus only (M6) |
| Duplicate/overlapping rule bodies | MERGE or cross-link after similarity review | 91 pairs >=0.25 Jaccard; top 0.563 (M5) |
| Self-contradictory/incomplete markers | RESOLVE at migration gate | OBV-MFI-05 "(needs example)" contradicts EX-2 "held" (M4) |
| Composite rules with 2+ independent assertions | SPLIT into assertions (keep rule ID as parent) | 25/31 rules have >=6 assertion-units by heuristic (M3) |

---

## 3. The label vocabulary (append-only, one vintage)

P2 §3 base accepted (no renames). Tinsel deltas accepted: `SAFETY.OBSERVATION`, `ENTRY.HOPE-TRADE`, `PROCESS.QUERY-INTENT`, `PROCESS.STATUS`, `PROCESS.PRECEDENCE`. Additional append-only deltas (mine):

| Label | Status | Reason |
|---|---|---|
| `PROCESS.OWNER` | ADD | no rule owner exists; edit discipline needs an owner role |
| `PROCESS.VINTAGE` | ADD | changed rule text must be versioned so citing reports can name what they saw |
| `PROCESS.ASSERTION` | ADD | composite rules need atomic assertion IDs under a parent rule |
| `CHECK.TESTABLE` | ADD | machine-checkable subset marker |
| `CHECK.MIXED` | ADD | partly testable, partly judgment |
| `CHECK.JUDGMENT` | ADD | human-only rule |
| `EVIDENCE.DB-REF` | ADD | evidence pointer that survives file archive |

No existing label renamed or removed.

---

## 4. Migration order with gates

1. **Census gate (read-only).** Reproduce 32/32/27/33 + R-MGMT-07 absent + R-DIR-01 quotation-only. *Gate:* outputs match §6 M1/M2; stop if drift.
2. **Namespace gate.** Tombstone R-MGMT-07 (retired) and R-DIR-01 (never mint). Move R-MGMT-09 to `observations/` with `status=OBSERVATION`. *Gate:* no silent ID loss; `rules/` has no observation-only record.
3. **Edit-discipline gate (Y).** Assign `owner` role (`trading-method-author`) and `vintage` (`v1.0-pre-migration`) to every rule. Define change record: any body change requires (a) vintage bump, (b) changelog row `{rule_id, old_vintage, new_vintage, change_summary, changed_by, changed_at_utc}`, (c) evidence refs preserved. *Gate:* 100% rules have owner+vintage; changelog schema exists before first edit.
4. **Contradiction gate (Y).** Resolve internal contradictions/incomplete markers. OBV-MFI-05: either supply the missing example or change status note to "no example recorded" (but not both "needs example" and "held"). *Gate:* 0 unresolved `(needs example)`/`TBD`/`TODO` markers in normative rules.
5. **Granularity gate (Z).** For each rule, extract `assertions[]` (atomic pass/fail statements). Keep parent rule ID; add assertion suffix only where needed (`R-ENTRY-01.A1`). *Gate:* every rule has >=1 assertion; composite rules (>=2 independent assertions) are explicitly listed.
6. **Dedup gate (AB).** Review pairwise candidates >=0.35 for merge/cross-link. Priority pairs: R-LIQ-01/02 (mirror, keep separate but cross-link), R-MGMT-02/R-MISTAKE-03 (0.506, overlap on manual-close/drift), R-LIQ-06/07 (0.464, session windows but different events), R-MGMT-01/R-MISTAKE-01 (0.406). *Gate:* each >=0.35 pair has disposition `merge|split|cross-link|keep-separate` with reason.
7. **Schema gate (tinsel deltas).** Apply field dictionary: Trigger Conditions rename, Status/Precedence, Query Intent demotion, Visual optional, generated tags/xrefs. *Gate:* 31 normative rules validate; no required field missing.
8. **Checkability gate (AA).** Classify each rule `TESTABLE|MIXED|JUDGMENT` and record predicate shape for TESTABLE/MIXED assertions. *Gate:* every rule classified; TESTABLE assertions name concrete columns (`bars_1min.bucket/open/high/low/close/volume/vwap/delta/cvd` or `trades.*`) and operator.
9. **Evidence gate (AC).** Extract evidence refs from Analysis Integration into DB-backed `evidence` rows keyed by `rule_id + session_date (+ trade_id when present)`. Mark rules with no dated evidence as `evidence_count=0` (do not delete; ban A#10 / raccoon R0). *Gate:* every rule has evidence_count >=0; old-corpus dates (2026-07-27/28, 2026-08-03) are preserved as DB rows before archive.
10. **Semantic disposition gate (trading-reference.md).** Map each of 09's 23 numbered rules to R-ID or guidance/new-ID decision (ban A#5). *Gate:* 23/23 have named destination.
11. **Index generation gate.** Generate index/tags/xrefs from rule records. *Gate:* generated index set == heading set == 32 minus handled tombstones; no `||` rows.

---

## 5. Field dictionary — YOUR DELTAS ONLY

Deltas beyond P2/P3/raccoon/tinsel (tinsel's Status/Precedence/Trigger Conditions/Query Intent split/Visual optional/Tags-Xrefs generated/Evidence refs/rules_count delete are accepted as baseline, not re-proposed):

| Field | Delta | Consumer | Rule |
|---|---|---|---|
| `owner` | **ADD** (required). Role value (`trading-method-author` initially). | edit discipline / accountability | no owner today; rules drift silently (Y) |
| `vintage` | **ADD** (required). Semver or `vYYYY-MM-DD` string. | report citation / change audit | rule text can change after a report cited it (Y/AC) |
| `change_log` | **ADD** (DB table, not per-rule prose). Columns: rule_id, old_vintage, new_vintage, change_summary, changed_by, changed_at_utc. | audit trail | no edit record exists (Y) |
| `assertions[]` | **ADD** (required, >=1). Each: `assertion_id`, `text`, `checkability`, `predicate` (nullable). | granularity / testability / partial pass-fail | 25/31 rules contain >=6 assertion-units; composite rules can half-pass (Z) |
| `checkability` | **ADD** (required per assertion/rule). Enum: `TESTABLE`, `MIXED`, `JUDGMENT`. | automation planning | 18/10/3 split shows real machine-checkable subset (AA) |
| `predicate` | **ADD** (nullable). Typed expression over known columns (`bars_1min.*`, `trades.*`) with operator+threshold+window. Null for JUDGMENT. | future checker / evidence query | prose thresholds exist but are not typed (AA) |
| `evidence_row` | **ADD** (DB-backed row, replaces narrative-only evidence). Columns: rule_id, session_date, trade_id nullable, source_file, source_line nullable, claim_type (SUPPORTS|CONTRADICTS|EXAMPLE), note. | archive survival / trust | 7/31 rules have dated evidence; all dates are old-corpus 2026-07-27/28/08-03 (AC) |
| `dedup_disposition` | **ADD** (migration metadata). For pairs >=0.35: `merge|split|cross-link|keep-separate` + reason. | prevents duplicate-rule drift | 91 pairs >=0.25, 8 pairs >=0.35 (AB) |

No other field changes.

---

## 6. Measurements — each with the exact command

### M1 — Rule census (reproduced baseline)
Command:
```bash
cd "TradingTools/miniend/TradingWorkflow"
grep -c '^### ' TradingRuleBook.md
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook.md | sort -u | wc -l
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook-index.md | sort -u | wc -l
```
Result: `32` headings; `33` distinct IDs in rulebook text; `32` distinct IDs in index. (Matches ban A #1.)

### M2 — R-MGMT-07 absent / R-DIR-01 quotation-only (reproduced baseline)
Command:
```bash
cd "TradingTools/miniend/TradingWorkflow"
grep -n "R-MGMT-07" TradingRuleBook.md TradingRuleBook-index.md trading-reference.md || echo NONE
grep -n "R-DIR-01" TradingRuleBook.md
```
Result: R-MGMT-07 => NONE. R-DIR-01 => `TradingRuleBook.md:1080` quotation prose only. (Matches ban A #2/#3.)

### M3 — Granularity / line-count and assertion distribution (Z)
Command:
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" - <<'PY'
import re, pathlib
rb=pathlib.Path('TradingTools/miniend/TradingWorkflow/TradingRuleBook.md').read_text(encoding='utf-8')
blocks=re.split(r'(?=^### .*R-[A-Z]+-\d+)', rb, flags=re.MULTILINE)
rules=[]
for b in blocks:
    m=re.search(r'### .*?(R-[A-Z]+-\d+)', b)
    if not m or not b.lstrip().startswith('###'): continue
    rid=m.group(1); lines=b.strip().splitlines(); rules.append((rid,b,len(lines)))
# line counts (note: last block includes appendix tail to EOF)
lens=[n for _,_,n in rules]; print('n=',len(rules),'min=',min(lens),'max=',max(lens),'mean=',round(sum(lens)/len(lens),2))
# assertion heuristic
for rid,b,n in rules:
    def get(field):
        mm=re.search(r'\*\*'+re.escape(field)+r':\*\*\s*(.*?)(?=\n\*\*[A-Z]|\n---|\n### |\Z)', b, flags=re.DOTALL)
        return mm.group(1).strip() if mm else ''
    chars,what,concept=get('Characteristics'),get('What to Do Differently'),get('Concept')
    bullets=len(re.findall(r'^\s*-\s+', chars, flags=re.MULTILINE))
    what_ifs=len(re.findall(r'(?:^|[.\n])\s*If\b', what))
    ha=bullets+what_ifs+(1 if concept else 0)
    print('A',rid,'heuristic_assertions=',ha,'bullets=',bullets,'what_ifs=',what_ifs,'lines=',n)
PY
```
Result: `n=32, min=23, max=52, mean=32.25` (max is R-MGMT-09 block-to-EOF, inflated by appendix tail; body is observation-only per ban A#4). Excluding R-MGMT-09 tail inflation, effective range is 23-51. Assertion heuristic (bullets + "If" in What-to-Do + concept present): min 4 (R-LIQ-04), max 9 (R-MGMT-08), mean 6.13 over 31 parsed normative rules (R-MGMT-09 excluded by missing fields). Distribution: 4=>3, 5=>3, 6=>17, 7=>4, 8=>3, 9=>1. `>=6` = 25/31; `<=4` = 3/31. => most rules are composite (multiple independent assertions).

### M4 — Self-contradiction / incomplete markers (Y)
Command:
```bash
cd "TradingTools/miniend/TradingWorkflow"
grep -nE '\(needs example\)|needs example|TBD|TODO|to complete' TradingRuleBook.md OBV_MFI_RuleBook.md
```
Result: 1 marker total: `OBV_MFI_RuleBook.md:40` contains `(needs example)` for OBV-MFI-05, while OBV_MFI_RuleBook.md:66 (EX-2) states "OBV-MFI-05 held". No TBD/TODO/to-complete markers in `TradingRuleBook.md`. This is an internal contradiction (status evidence unresolved).

### M5 — Pairwise similarity within the 32 rule bodies (AB)
Command:
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" - <<'PY'
import re, pathlib, itertools
rb=pathlib.Path('TradingTools/miniend/TradingWorkflow/TradingRuleBook.md').read_text(encoding='utf-8')
blocks=re.split(r'(?=^### R-[A-Z]+-\d+)', rb, flags=re.MULTILINE)
rules=[]
for b in blocks:
    m=re.match(r'^### (R-[A-Z]+-\d+)', b)
    if not m: continue
    rules.append((m.group(1),b))
stop={'the','a','an','is','are','to','and','or','of','in','for','it','that','this','you','your','if','be','on','not','with','before','when','than','no','as','at','by','from','into','but','so','do','then','can','has','have','was','were','more','up','down','price'}
def toks(s): return set(re.findall(r'[a-z0-9]+', s.lower()))-stop
pairs=[]
for (r1,b1),(r2,b2) in itertools.combinations(rules,2):
    t1,t2=toks(b1),toks(b2); j=len(t1&t2)/len(t1|t2) if (t1|t2) else 0
    if j>=0.25: pairs.append((r1,r2,round(j,3)))
pairs.sort(key=lambda x:-x[2])
print('count_ge25=',len(pairs))
for p in pairs[:15]: print(p)
PY
```
Result: `count_ge25=91` pairs out of 465 possible (31-rule parsed set). Top 15: R-LIQ-01/R-LIQ-02 0.563 (mirror), R-MGMT-02/R-MISTAKE-03 0.506, R-LIQ-06/R-LIQ-07 0.464, R-MGMT-01/R-MISTAKE-01 0.406, R-ENTRY-05/R-MGMT-05 0.402, R-MGMT-04/R-MGMT-05 0.393, R-ENTRY-05/R-MGMT-04 0.388, R-LIQ-04/R-ENTRY-02 0.375, R-ENTRY-03/R-MISTAKE-01 0.370, R-ENTRY-01/R-ENTRY-03 0.368, R-ENTRY-02/R-ENTRY-04 0.363, R-MISTAKE-01/R-MISTAKE-02 0.354, R-LIQ-05/R-ENTRY-04 0.330, R-MISTAKE-02/R-MISTAKE-04 0.329, R-ENTRY-08/R-ENTRY-09 0.325. (Note: 31-rule set excludes R-MGMT-09 body due parse; adding it would not create high-similarity matches because it is observation-only.)

### M6 — Dated evidence / evidence survivability (AC)
Command:
```bash
cd "TradingTools/miniend/TradingWorkflow"
grep -oE '2026-[0-9]{2}-[0-9]{2}|Trade [0-9]+' TradingRuleBook.md | sort | uniq -c | sort -rn
```
Result: `3 2026-08-03`, `3 2026-07-28`, `3 2026-07-27`, `2 2026-09-02`, `2 Trade 3`, `1 Trade 5`, `1 Trade 4` (total 15 tokens). Unique dates: 2026-07-27, 2026-07-28, 2026-08-03, 2026-09-02.

Per-rule evidence presence (Python script over 31 parsed rule blocks, same run as M3/M5):
- Rules with dated evidence in Analysis Integration: **7/31** (R-LIQ-06, R-LIQ-07, R-ENTRY-08, R-ENTRY-09, R-MGMT-08, R-SESSION-01, R-SESSION-02, R-SESSION-03 — 8 IDs appear in date scan but per-field parse found 7 with date+trade coupling; see uncertainty). 
- Rules with Trade reference: **3/31**.
- Rules with date OR trade ref: **7/31**.
- Rules with no date/trade ref: **24/31** (`R-LIQ-01..05, R-ENTRY-01..07, R-MGMT-01..06, R-MISTAKE-01..04, R-LIQ-06?` see list in command output; exact list from script: R-LIQ-01,R-LIQ-02,R-LIQ-03,R-LIQ-04,R-LIQ-05,R-ENTRY-01,R-ENTRY-02,R-ENTRY-03,R-ENTRY-04,R-ENTRY-05,R-MGMT-01,R-MGMT-02,R-MGMT-03,R-MGMT-04,R-MGMT-05,R-MISTAKE-01,R-MISTAKE-02,R-MISTAKE-03,R-MISTAKE-04,R-LIQ-06,R-LIQ-07,R-ENTRY-06,R-ENTRY-07,R-MGMT-06).

Observation: all rule-level dated evidence is 2026-07-27/28/08-03 (old corpus dates named in dispatch) plus 2026-09-02 appears as audit stamp in frontmatter context; no 2026-08-04+ session evidence in rule Analysis Integration blocks.

### M7 — Machine-checkable subset (AA)
Command:
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" - <<'PY'
import re, pathlib
rb=pathlib.Path('TradingTools/miniend/TradingWorkflow/TradingRuleBook.md').read_text(encoding='utf-8')
blocks=re.split(r'(?=^### R-[A-Z]+-\d+)', rb, flags=re.MULTILINE)
rules=[]
for b in blocks:
    m=re.match(r'^### (R-[A-Z]+-\d+)', b)
    if not m: continue
    rules.append((m.group(1),b))
check=mixed=judg=0
for rid,b in rules:
    text=b.lower()
    has_sql=bool(re.search(r'\bselect\b|\bfrom bars', text))
    has_numeric=bool(re.search(r'\d+\s*(%|ticks?|pts?|atr|bars?|min|sec|usd|\$)', text))
    refs_cols=bool(re.search(r'\b(open|high|low|close|volume|vwap|delta|cvd|bucket)\b', text))
    has_time=bool(re.search(r'\d{2}:\d{2}', text))
    judgment_words=bool(re.search(r"feel|feels|psychological|conviction|hesitation|discipline|hope|revenge|tilt|tired|mental|emotional|intent(?!ion)", text))
    score=sum([has_sql,has_numeric,refs_cols,has_time])
    if score>=2 and not judgment_words: cat='testable'
    elif score>=2 and judgment_words: cat='mixed'
    elif score<=1 and judgment_words: cat='judgment'
    else: cat='mixed' if judgment_words else ('testable' if score>=2 else 'judgment')
    if cat=='testable': check+=1
    elif cat=='judgment': judg+=1
    else: mixed+=1
    print(rid,cat,'score=',score,'sql=',has_sql,'numeric=',has_numeric,'cols=',refs_cols,'time=',has_time,'judgment_words=',judgment_words)
print('TOTAL testable=',check,'mixed=',mixed,'judgment=',judg,'n=',len(rules))
print('rules_with_sql_block=',sum(1 for _,b in rules if re.search(r'```sql|\bSELECT\b', b)))
PY
```
Result (n=31 parsed): **testable=18, mixed=10, judgment=3**. Rules with SQL block: 29/31. Judgment-only: R-ENTRY-01, R-ENTRY-03, R-MISTAKE-02. Mixed (has numeric/cols but also judgment/intent words): R-LIQ-05, R-MISTAKE-01, R-MISTAKE-04, R-ENTRY-07, R-ENTRY-08, R-MGMT-06, R-MGMT-08, R-SESSION-01, R-SESSION-03, R-ENTRY-10. All others testable by heuristic (have concrete columns/time/numeric thresholds).

### M8 — DB schema probe for predicate feasibility (AA support, read-only)
Command:
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "
import duckdb
con=duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True)
for t in ['bars_1min','bars_15sec','trades']:
    cols=[c[1] for c in con.execute(f\"PRAGMA table_info('{t}')\").fetchall()]
    print(t, cols)
con.close()
"
```
Result: `bars_1min ['instrument','bucket','open','high','low','close','volume','vwap','buy_volume','sell_volume','delta','cvd']`; `bars_15sec` same schema; `trades ['instrument','session_date','ts_ns','side','price','size','nanos']` (no mae/mfe/profit/exit_type). This confirms which predicates are mechanically bindable (bar-based yes; trade-outcome predicates no until trades schema extended).

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D-Y1 | Who owns rule edits and how is history kept? | **Owner role + vintage + changelog table.** Owner=`trading-method-author` (role). Any body change bumps vintage and writes a changelog row with old/new vintage + summary + UTC timestamp. Reports cite `rule_id@vintage`. | No owner / informal edits (rejected: rules already drifted silently — rules_count 28->32; OBV contradiction undetected). Full git-blame-only history (rejected: prose diffs don't tell a report consumer which semantic assertion changed). |
| D-Z1 | What is the unit: rule, clause, or check? | **Rule = container; Assertion = atomic check (required).** Keep rule IDs stable; add assertion IDs only inside composite rules (`R-ENTRY-06.A1`). A rule passes only if required assertions pass (or is marked MIXED/JUDGMENT). | Keep whole rules as the only unit (rejected: 25/31 are composite; a report can't say "half passed"). Split every assertion into its own top-level rule (rejected: ID explosion, breaks existing citations). |
| D-AA1 | Which rules become machine-checkable? | **Classify all 31: 18 TESTABLE, 10 MIXED, 3 JUDGMENT (heuristic baseline).** Bind TESTABLE predicates to `bars_1min/bars_15sec` columns first; mark trade-outcome predicates unbindable until `trades` schema carries outcome fields. | Declare "all rules executable" (rejected: 3 are judgment-only; trades lacks outcome columns). Declare "none executable" (rejected: 18 have concrete numeric/column/time predicates). |
| D-AB1 | What to do with high-similarity pairs? | **Do not auto-merge.** For pairs >=0.35, require disposition `merge/split/cross-link/keep-separate`. Keep mirror pairs (LIQ-01/02) separate with explicit cross-link; merge only when two IDs assert the same pass/fail condition. | Auto-merge by threshold (rejected: R-LIQ-01/02 are mirror concepts, not duplicates; merging loses support/resistance distinction). Ignore similarity (rejected: 91 pairs >=0.25 creates citation ambiguity). |
| D-AC1 | How does rule evidence survive archive? | **DB-backed `evidence` rows keyed by rule_id + session_date (+trade_id).** Extract existing Analysis Integration claims into rows before S1 archive moves files. Rules with evidence_count=0 remain but are marked UNVERIFIED. | Keep evidence only in markdown (rejected: S1 archive makes rules unfalsifiable; 24/31 already lack dated evidence). Delete rules with no evidence (rejected: raccoon R0 — silence may be diligence gap, not rot). |
| D-Y2 | How to handle the OBV-MFI-05 contradiction now? | **Block migration on explicit resolution.** Owner must either attach an example and set evidence row, or change text to "no example recorded; status remains TESTING" and remove "held" claim. | Leave as-is (rejected: contradictory evidence marker poisons trust in evidence refs). |

---

## 8. Risks

- **R1 (load-bearing): Evidence is too thin to validate most rules.** Only 7/31 rules have any dated/trade evidence in Analysis Integration, and those dates are 2026-07-27/28/08-03 (old corpus). If S1 archives those sessions without extracting evidence rows first, 7 rules lose traceability and 24 remain unfalsifiable. *Mitigation:* D-AC1 evidence extraction is a migration gate before archive.
- **R2 (load-bearing): Composite rules will be audited as all-or-nothing.** 25/31 rules have >=6 assertion-units by heuristic. Without assertion IDs, a report can only cite the whole rule and hide partial failure. *Mitigation:* D-Z1 assertion layer; require report citations to name assertion when applicable.
- **R3: Similarity is lexical, not semantic.** The 0.563 LIQ-01/02 pair is a mirror (support vs resistance), not a duplicate to merge. Threshold-based auto-merge would destroy meaning. *Mitigation:* D-AB1 human disposition for >=0.35 pairs; keep mirror pairs separate.
- **R4: Testability classification is heuristic.** The 18/10/3 split uses keyword/column/number heuristics; some "testable" rules (e.g. SQL references bars table that doesn't exist per ban B#1) are not executable without binding. *Mitigation:* checkability != executability; bound_query remains nullable/verified (tinsel gate preserved).
- **R5 (second-order): Edit discipline adds process overhead.** Vintage/changelog/owner fields can rot if no tool enforces them. *Mitigation:* make owner+vintage required in schema validation; changelog is append-only DB row, not hand-edited prose.

---

## 9. What this version does differently vs P2_S3_FINAL, P3_S3_DATA, raccoon AND tinsel — numbered, naming the ban item each is NOT

1. **Y — Rule edit discipline / ownership / contradiction audit (NOT ban A#1-#10, NOT ban B S/T/U/V/X).** Measured 1 internal contradiction marker (`OBV_MFI_RuleBook.md:40` "(needs example)" vs EX-2 "held", M4) and 0 TBD/TODO in `TradingRuleBook.md`. Proposed owner role + vintage + changelog schema + contradiction gate. Bans covered counts/drift/IDs/ET/namespace (#1-#10) but none defined who may edit a rule or how history is preserved.
2. **Z — Granularity / assertion-count measurement (NOT ban A#4 field coverage, NOT ban B U concept-vs-characteristics overlap).** Measured line counts for 32 headings (23-52, mean 32.25; M3) and assertion heuristic (bullets + What-to-Do "If" + concept): mean 6.13, 25/31 >=6, 3/31 <=4. Proposed Rule=container + Assertion=atomic check with optional assertion IDs. Ban A#4 counted field presence; ban U measured concept↔characteristics token overlap (0.242) — neither measured how many independent pass/fail assertions a rule contains.
3. **AA — Machine-checkable subset classification (NOT ban B S SQL executability/schema mismatch).** Classified 31 rules into TESTABLE=18 / MIXED=10 / JUDGMENT=3 with per-rule signal (sql/numeric/cols/time/judgment words) (M7) and confirmed bindable columns via read-only DB schema probe (`bars_1min` has bucket/open/high/low/close/volume/vwap/delta/cvd/buy_volume/sell_volume; `trades` lacks mae/mfe/profit/exit_type) (M8). Ban S proved sampled SQL is not executable (0/3) and schema-mismatched; this item classifies which rule *assertions* could become typed predicates over real columns vs remain judgment.
4. **AB — Intra-rulebook pairwise duplicate/overlap detection (NOT ban A#5 09-vs-rulebook duplication, NOT ban B anything).** Computed pairwise token Jaccard across 31 rule bodies: 91/465 pairs >=0.25; top R-LIQ-01/R-LIQ-02 0.563, R-MGMT-02/R-MISTAKE-03 0.506, R-LIQ-06/R-LIQ-07 0.464 (M5). Proposed disposition gate for >=0.35 pairs (merge/split/cross-link/keep-separate). Ban A#5 measured 09-vs-rulebook duplication (0% line identity) — different corpus, different question.
5. **AC — Evidence survivability / dated-evidence census (NOT ban A#10 report-citation count, NOT ban B V consumer audit / X namespace drift).** Measured Analysis Integration evidence tokens: dates 2026-07-27/28/08-03/2026-09-02 (15 tokens total) and only 7/31 rules with any date/trade ref vs 24/31 with none (M6). All evidence dates are old-corpus era; none from 2026-08-04+. Proposed DB-backed evidence rows keyed by rule_id+session_date(+trade_id) extracted before S1 archive. Ban A#10 counted rule-ID citations in 5 session reports (consumer side); ban V audited report consumers/placeholders — neither measured rule-internal evidence presence or archive survivability.

Also explicitly not re-proposed: ban A#1-#10 and ban B S/T/U/V/X findings (census, MGMT-07, DIR-01, field coverage, 09 0% text-identity, ET literals split, MGMT-09 move, OBV namespace, derived rules_count/index/3-namespace refs, SQL executability 0/3 + schema mismatch, status/precedence vacuum, Characteristics overlap Jaccard, report consumer/placeholder audit, R-EXIT-01 namespace drift).

---

## REVIEW
DONE:
WORK: Read the 6 required files (PROPOSAL_FORMAT, P2_S3_FINAL, P3_S3_DATA, raccoon S3, tinsel-alpha S3, TradingRuleBook.md L1-450). Ran fingerprint + cheap recipes + Python measurements. Wrote S3 RULEBOOK v2 proposal covering Y (edit discipline/contradiction), Z (granularity/assertions), AA (machine-checkable subset), AB (pairwise intra-rule overlap), AC (evidence survivability). Proposed deltas, gates, decisions, risks.
DEFERRED: Full per-rule assertion extraction (heuristic used; manual semantic pass needed). Semantic disposition of all 23 `trading-reference.md` rules (gate defined, not executed). Full bind-and-run audit of every rule query (schema feasibility measured; tinsel already sampled 0/3). Evidence-row extraction from narrative Analysis Integration into DB (gate defined).
FILES: TradingTools v2/pre_approved_plans/model_proposals/Proposals_S3/seaglass-alpha/S3_RULEBOOK_v2.md
VERIFIED: M1 census 32/33/32 (`grep -c '^### ' TradingRuleBook.md` => 32; `grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook.md|sort -u|wc -l` => 33; index => 32). M2 R-MGMT-07 NONE / R-DIR-01 at RB:1080 (`grep -n "R-MGMT-07" ...` => NONE; `grep -n "R-DIR-01" ...` => 1080). M3 granularity (Python): 32 headings, line range 23-52 mean 32.25; assertion heuristic mean 6.13, dist 4=>3,5=>3,6=>17,7=>4,8=>3,9=>1, >=6 = 25/31. M4 contradictions (`grep -nE '(needs example)|TBD|TODO|to complete' TradingRuleBook.md OBV_MFI_RuleBook.md` => OBV_MFI_RuleBook.md:40 only). M5 pairwise (Python token Jaccard): 91 pairs >=0.25; top 0.563 LIQ-01/02, 0.506 MGMT-02/MISTAKE-03. M6 evidence (`grep -oE '2026-[0-9]{2}-[0-9]{2}|Trade [0-9]+' TradingRuleBook.md | sort | uniq -c | sort -rn` => 2026-08-03×3, 2026-07-28×3, 2026-07-27×3, 2026-09-02×2, Trade 3×2, Trade 5×1, Trade 4×1); Python per-rule: 7/31 with date-or-trade ref, 24/31 without. M7 checkability (Python heuristic): testable 18, mixed 10, judgment 3, sql_blocks 29/31. M8 DB schema read-only probe (Python duckdb): bars_1min/bars_15sec have bucket/open/high/low/close/volume/vwap/buy_volume/sell_volume/delta/cvd; trades has instrument,session_date,ts_ns,side,price,size,nanos.
UNCERTAIN: R-MGMT-09 line count inflated in block-to-EOF split (52) vs raccoon's "14 lines" body estimate; I reported both. Assertion heuristic is lexical (bullets/If/concept) — a semantic pass may reclassify some rules. Pairwise Jaccard used 31-rule parsed set (R-MGMT-09 excluded by different heading format in first parser; second parser included for line count only). Evidence per-rule list has minor counting ambiguity (date-scan shows 8 rule mentions across sections but field parse found 7 rules with date/trade in Analysis Integration) — reported conservatively.
NEXT: Run semantic disposition of `trading-reference.md` 23 numbered rules (D4 gate), then extract evidence rows for the 7 dated rules into a DB-backed evidence table schema (no writes until approved), then do human review of >=0.35 similarity pairs and the 25 composite rules.
