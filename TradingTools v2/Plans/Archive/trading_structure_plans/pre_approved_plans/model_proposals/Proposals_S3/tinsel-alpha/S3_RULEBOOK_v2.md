# Tinsel-Alpha S3 Proposal — RULEBOOK v2

> **Author:** tinsel-alpha (opencode worker)
> **Date:** 2026-12-06
> **Section:** S3 RULEBOOK — consolidated, labelled rulebook replacing `TradingRuleBook.md` + `TradingRuleBook-index.md` + rule content of `trading-reference.md`
> **Basis:** P2_S3_FINAL.md + P3_S3_DATA.md + raccoon S3_RULEBOOK_v2.md + live measurement of TradingRuleBook.md (L1-450 read; rest grepped), TradingRuleBook-index.md, trading-reference.md, OBV_MFI_RuleBook.md, 9 session prototype/report files, and read-only DuckDB schema/query probes on `TradingTools/data/replaydata.duckdb`
> **Rule:** Plans only. No file moves. No DB writes. No pre_approved_plans/ edits.

---

## 1. The rule census and the target model

**Census (accepted from measured baseline, not re-proposed as new):** 32 rule headings in `TradingRuleBook.md` (LIQ 7 / ENTRY 10 / MGMT 8 / MISTAKE 4 / SESSION 3), 32 index rows (set-identical to headings), 27 appendix rows (6 missing + phantom R-DIR-01), 33 distinct R-IDs in rulebook text (32 + R-DIR-01). `R-MGMT-07` = 0 occurrences. `R-MGMT-09` = 1/8 template fields, self-declared observation. (Fingerprint reproduced; see §6 M1.)

**Target model (delta from P2/P3/raccoon):** a *consumer-typed* rulebook, not just a cleaned document.

| Layer | Contents | Consumer |
|---|---|---|
| `rules/` (normative) | 31 normative rules (32 minus R-MGMT-09 moved out) + OBV-MFI namespace kept separate with `status=TESTING` | pre-trade gate + post-trade audit |
| `observations/` | R-MGMT-09 and future non-penalizable heuristics | risk-awareness annotation only (never pass/fail) |
| `rule_index` (generated) | derived from headings/IDs; no hand-stored count, no appendix source | lookup/cross-ref |
| `query_intents/` (optional, non-executable until bound) | per-rule trigger intent + schema-bound query only after verification | analysis tooling / evidence builder |

Core rule record (minimum viable): `rule_id`, `title`, `section`, `status` (ACTIVE|TESTING|OBSERVATION|RETIRED), `concept`, `trigger_conditions` (renamed from Characteristics), `action` (What to Do), `evidence_refs` (session/trade IDs), `query_intent` (text), `query_sql_bound` (nullable; executable only). `Visual` is optional illustration (not required for completeness). `Tags`/`Cross-references` are generated views, not stored per-rule blocks.

---

## 2. What dies / merges / moves

| What | Action | Why (measured) |
|---|---|---|
| R-MGMT-09 in `rules/` | MOVE to `observations/` (keep ID as tombstone pointer) | 1/8 fields; explicit "NOT A PENALIZABLE RULE — OBSERVATION ONLY" (RB:1031) |
| R-MGMT-07 | RETIRE + tombstone (never mint) | 0 occurrences across rb/index/ref (M1/M2) |
| R-DIR-01 | NEVER MINT; tombstone note only | 1 occurrence as quotation prose (RB:1080) |
| Appendix as index source | DROP as source; regenerate index from headings | 27 rows vs 32 headings; 6 missing + phantom (raccoon M3) |
| Per-rule stored Tags/Xrefs blocks | MERGE into generated index | derivable; 32 tag blocks / 31 xref blocks (raccoon §4a) |
| Data Parameters SQL as "executable" | DEMOTE to `query_intent` + unbound reference; drop claim of executability | 0/3 sampled literal queries execute on live DB; 21 placeholder-bearing lines; schema mismatch (S, §6 M3-M5) |
| `Characteristics` name (ambiguous) | RENAME to `Trigger Conditions` | carries testable thresholds; adds numbers not in Concept in 19/31 rules (U, M7) |
| Visual boilerplate as required field | MAKE optional (keep only when it adds rule-specific info) | 29/32 present; boilerplate adds no consumer value (V) |
| ET rule-text literals (non-table) | CONVERT to UTC at migration | 8 ET occurrences total; RB:903-904 is conversion table (keep labelled) (raccoon M8) |
| `trading-reference.md` rules with no R-ID | SEMANTIC disposition: map each to existing R-ID or move to guidance with new ID decision; file dies as rule source | 0% text-identity duplication means text-dedup is wrong tool (raccoon M7) |

---

## 3. The label vocabulary (append-only, one vintage)

P2_S3 §3 vocabulary is accepted as base (no rename). Deltas only (append-only):

| Label | Status | Reason |
|---|---|---|
| `SAFETY.OBSERVATION` | ADD | R-MGMT-09 is observation-only; `SAFETY.PLATFORM` is wrong type (P2 D3 open decision resolved) |
| `ENTRY.HOPE-TRADE` | ADD | R-MGMT-06 is a hope-trade pattern; ENTRY.FAKE-REVERSAL is approximate (P2 D4) |
| `PROCESS.QUERY-INTENT` | ADD | demoted SQL pseudocode needs a home distinct from executable query |
| `PROCESS.STATUS` | ADD | explicit status lifecycle (ACTIVE/TESTING/OBSERVATION/RETIRED) required by T |
| `PROCESS.PRECEDENCE` | ADD | conflict resolution metadata (T) |

No existing label renamed. No label removed.

---

## 4. Migration order with gates

1. **Census gate (read-only).** Reproduce heading/index/appendix/ID sets and confirm 32/32/27/33 + R-MGMT-07 absent + R-DIR-01 quotation-only. *Gate:* command outputs match §6 M1-M2; no build starts if counts drift.
2. **Namespace gate.** Create tombstones for R-MGMT-07 (retired, never existed) and R-DIR-01 (never mint, quotation). Move R-MGMT-09 record to `observations/` with `status=OBSERVATION`. *Gate:* no rule ID disappears silently; `rules/` contains no observation-only record.
3. **Schema gate.** Apply field dictionary (§5): rename Characteristics->Trigger Conditions, add Status/Precedence, demote Data Parameters SQL to `query_intent`. *Gate:* 31 normative rules validate against template; missing required field count = 0 for normative rules (Visual optional).
4. **Consumer gate (S/V).** For each rule, mark whether it has a real consumer (entry gate / audit / evidence query / training). For SQL: bind-or-mark-unbound. *Gate:* no `query_sql_bound` marked executable unless it runs `read_only` against `TradingTools/data/replaydata.duckdb` with bound params; unbound queries carry `executable=false`.
5. **Semantic disposition gate (trading-reference.md).** For each of 09's 23 numbered rules, map to R-ID or move to guidance/new-ID decision. *Gate:* 23/23 have named destination; 0% text-dedup not used as justification.
6. **Index generation gate.** Generate index/tags/xrefs from rule records; discard appendix as source. *Gate:* generated index set == heading set == 32 (minus tombstones handled explicitly); no `||` malformed rows.
7. **Evidence gate (W/X hygiene).** Add `evidence_count` (derived) per rule from Analysis Integration citations; do not delete uncited rules on silence alone. *Gate:* every rule has evidence_count >=0; R-MGMT-07/R-DIR-01 not resurrected.

---

## 5. Field dictionary — YOUR DELTAS ONLY

| Field | Delta | Consumer | Rule |
|---|---|---|---|
| `Status` | **ADD** (required). Enum: `ACTIVE`, `TESTING`, `OBSERVATION`, `RETIRED`. Default ACTIVE for 31 normative rules; OBSERVATION for R-MGMT-09; TESTING for OBV-MFI-01..07. | gate logic / reporting | no implicit status; OBV legend currently isolated in OBV file (M6) |
| `Precedence` | **ADD** (optional, default none). Values: `SAFETY_ANNOTATION` (observation, never blocks), `ENTRY_TRIGGER`, `RISK_BLOCK`, `MANAGEMENT`. Conflict rule: same-trade conflicting ENTRY triggers => no-entry unless a higher-evidence ACTIVE rule exists; SAFETY_ANNOTATION never overrides. | live gate / audit | 0 precedence/conflict words exist today (M6) |
| `Characteristics` | **RENAME** to `Trigger Conditions`. Must contain testable conditions/thresholds; may reference numbers. | pre-trade checklist / query intent | adds new numbers vs Concept in 19/31 rules (M7) => trigger surface, not fluff |
| `Data Parameters` | **SPLIT** into `Query Intent` (required text) + `Reference SQL (unbound)` (optional) + `Bound SQL` (optional, executable=false until verified). | evidence builder | 0/3 sampled literal queries executable; 21 placeholder-bearing lines (M3-M5) |
| `Visual` | **CHANGE** required -> optional. Keep only rule-specific diagram/DOM note; drop generic heatmap boilerplate. | human learning only | no report consumer; 29/32 present but boilerplate (P3 §3) |
| `Tags` / `Cross-references` | **CHANGE** stored blocks -> generated index fields. | lookup | already set-identical/derivable (raccoon §4a) |
| `Evidence refs` | **ADD** (derived list of session/trade IDs). | trust/audit | 81% rules uncited in reports but may have narrative evidence (raccoon R0/M10) |
| `rules_count` frontmatter | **DELETE** stored value; derive. | none (causes drift) | known drift 28 vs 32 (raccoon M1/P3) |

No other field changes. Concept / What to Do / Analysis Integration kept (Analysis Integration becomes evidence refs source).

---

## 6. Measurements — each with the exact command

### M1 — Rule census (fingerprint, reproduced)
Command:
```bash
cd TradingTools/miniend/TradingWorkflow
grep -c '^### ' TradingRuleBook.md
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook.md | sort -u | wc -l
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook-index.md | sort -u | wc -l
```
Result: `32` headings; `33` distinct IDs in rulebook text; `32` distinct IDs in index.

### M2 — R-MGMT-07 absent / R-DIR-01 quotation-only (reproduced)
Command:
```bash
cd TradingTools/miniend/TradingWorkflow
grep -n "R-MGMT-07" TradingRuleBook.md TradingRuleBook-index.md trading-reference.md || echo NONE
grep -n "R-DIR-01" TradingRuleBook.md
```
Result: `R-MGMT-07` => NONE across the 3 files. `R-DIR-01` => `TradingRuleBook.md:1080` only, inside quotation prose (`"Rule R-DIR-01 violated"`).

### M3 — SQL placeholder / pseudocode surface (S)
Command:
```bash
cd TradingTools/miniend/TradingWorkflow
grep -nE "avg_volume_threshold|today|current_bucket|event_time|current_time|session_date|session_start|session_end|threshold" TradingRuleBook.md | wc -l
grep -nE "avg_volume_threshold|today|current_bucket|event_time|current_time|session_date|session_start|session_end|threshold" TradingRuleBook.md
grep -ohE "FROM [a-z_0-9]+" TradingRuleBook.md | sort | uniq -c | sort -rn
grep -nE "SELECT|FROM bars|FROM trades" TradingRuleBook.md | wc -l
```
Result: **21** placeholder-bearing lines. Table refs: `bars_1min` ×31, `trades` ×7, `bars` ×6, `bars_15sec` ×4 (+ 2 joins to `bars_15sec`). **55** SQL-ish lines total. Placeholders seen: `avg_volume_threshold`, `today`, `current_bucket`, `event_time`, `current_time`, `session_date`.

### M4 — Live DB schema / executability probe (S, read-only)
Command:
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "
import duckdb
con = duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True)
for t in ['bars','bars_1min','trades','bars_15sec']:
    try: print(t, con.execute(f'SELECT count(*) FROM {t}').fetchone()[0])
    except Exception as e: print(t, 'MISSING')
# literal rule-style query (R-LIQ-01 shape)
try: con.execute(\"SELECT ts, low as level FROM bars WHERE low < LAG(low, 2) AND low < LEAD(low, 2) ORDER BY ts DESC LIMIT 3\").fetchall(); print('R-LIQ-01 OK')
except Exception as e: print('R-LIQ-01 FAIL:', str(e)[:90])
# placeholder query (R-LIQ-06 shape)
try: con.execute(\"SELECT bucket, volume FROM bars_1min WHERE instrument = 'NQ' AND low = (SELECT MIN(low) FROM bars_1min WHERE date = today) LIMIT 1\").fetchall(); print('R-LIQ-06 OK')
except Exception as e: print('R-LIQ-06 FAIL:', str(e)[:90])
# bound equivalent on real schema
try: print('bound sample:', con.execute(\"SELECT bucket, low FROM bars_1min WHERE instrument='NQ' ORDER BY bucket DESC LIMIT 1\").fetchall())
except Exception as e: print('bound FAIL', e)
con.close()
"
```
Result: `bars MISSING` (table absent); `bars_1min 22984`; `trades 1564697`; `bars_15sec 91634`. R-LIQ-01 literal => FAIL (`Table with name bars does not exist`). R-LIQ-06 placeholder => FAIL (`Referenced column "date" not found...`). Bound query on real schema (`bars_1min.bucket/low`) => OK (`[(2026-11-27 18:15:00, 26750.0)]`).

### M5 — Schema mismatch detail (S)
Command:
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "
import duckdb
con=duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True)
for t in ['bars_1min','bars_15sec','trades']:
    cols=con.execute(f\"PRAGMA table_info('{t}')\").fetchall()
    print(t, [c[1] for c in cols[:12]])
con.close()
"
```
Result: `bars_1min` has `bucket` (no `ts/date/time`). `trades` has `instrument, session_date, ts_ns, side, price, size, nanos` (no `mae/mfe/etd/profit/exit_type/direction/entry_price`). Rule SQL assumes columns/tables that do not exist.

### M6 — Status/precedence surface (T)
Command:
```bash
cd TradingTools/miniend/TradingWorkflow
grep -nEi "precedence|override|conflict|priority|wins over|supersede" TradingRuleBook.md TradingRuleBook-index.md trading-reference.md OBV_MFI_RuleBook.md || echo NONE
grep -n "^**Status" TradingRuleBook.md OBV_MFI_RuleBook.md || echo NONE
grep -nE 'TESTING|HOLDS|BROKEN|OBSERVATION|NOT A PENALIZABLE|PENALIZABLE' TradingRuleBook.md OBV_MFI_RuleBook.md
```
Result: precedence/override/conflict/priority words => **NONE** in all 4 files. Explicit `**Status**` field => **NONE**. Status markers present only as: RB:1031 `NOT A PENALIZABLE RULE — OBSERVATION ONLY` (R-MGMT-09); OBV_MFI file has TESTING/HOLDS/BROKEN/RETIRED legend and 7 TESTING rows. The 31 normative RB rules have no explicit status field.

### M7 — Concept vs Characteristics overlap (U)
Command:
```bash
cd "E:/1TradingApp" && python - <<'PY'
import re, pathlib, statistics
text = pathlib.Path('TradingTools/miniend/TradingWorkflow/TradingRuleBook.md').read_text(encoding='utf-8')
blocks = re.split(r'(?=^### R-[A-Z]+-\d+)', text, flags=re.MULTILINE)
rules=[]
for b in blocks:
    m=re.match(r'^### (R-[A-Z]+-\d+)', b)
    if not m: continue
    rid=m.group(1)
    def get(field):
        mm=re.search(r'\*\*'+re.escape(field)+r':\*\*\s*(.*?)(?=\n\*\*[A-Z]|\n---|\n### |\Z)', b, flags=re.DOTALL)
        return mm.group(1).strip() if mm else ''
    concept, chars, what = get('Concept'), get('Characteristics'), get('What to Do Differently')
    def toks(s): return set(re.findall(r'[a-z0-9]+', s.lower())) - {'the','a','an','is','are','to','and','or','of','in','for','it','that','this','you','your','if','be','on','not','with','before','when','than','no','as','at','by','from'}
    tc,th,tw=toks(concept),toks(chars),toks(what)
    jcc=len(tc&th)/len(tc|th) if (tc|th) else 0
    jcw=len(th&tw)/len(th|tw) if (th|tw) else 0
    nums_c=set(re.findall(r'\d+(?:\.\d+)?', concept)); nums_ch=set(re.findall(r'\d+(?:\.\d+)?', chars))
    rules.append((rid,jcc,jcw,len(nums_ch-nums_c)))
print('n=',len(rules))
print('mean_jaccard_concept_chars=',round(statistics.mean([r[1] for r in rules]),3))
print('mean_jaccard_chars_what=',round(statistics.mean([r[2] for r in rules]),3))
print('rules_where_chars_adds_new_numbers=',sum(1 for r in rules if r[3]>0))
print('max_jaccard_concept_chars=',round(max(r[1] for r in rules),3))
PY
```
Result: `n=31` rules parsed (R-MGMT-09 absent as no Concept/Characteristics fields). Mean Jaccard(concept,chars)=**0.242**; mean Jaccard(chars,what)=**0.172**; chars adds new numbers vs concept in **19/31** rules; max Jaccard(concept,chars)=**0.46** (R-MGMT-02). => Characteristics is not redundant; it carries distinct trigger/threshold content.

### M8 — Rule citation/consumer reality in session reports (V/X extension)
Command:
```bash
cd "E:/1TradingApp"
for f in TradingTools/miniend/scripts/testing_trading-11_2*/*.md; do grep -ohE 'R-[A-Z]+-[0-9]+' "$f" 2>/dev/null; done | sort | uniq -c | sort -rn
ls TradingTools/miniend/scripts/testing_trading-11_2*/*.md 2>/dev/null | wc -l
grep -rn "Rules checked" TradingTools/miniend/scripts/testing_trading-11_2*/*.md | wc -l
grep -rn "Rules checked" TradingTools/miniend/scripts/testing_trading-11_2*/*.md | grep -c "to complete at entry"
```
Result: **9** report/template files scanned. Distinct R-IDs cited: R-MGMT-02×10, R-MGMT-05×6, R-LIQ-06×6, R-ENTRY-02×6, R-MGMT-04×4, R-ENTRY-01×3, R-SESSION-01×1, R-MGMT-01×1, R-LIQ-05×1, R-EXIT-01×1, R-ENTRY-04×1 = **11 distinct IDs**. Of these, **R-EXIT-01 is outside the 32-rule rulebook namespace** (namespace drift). "Rules checked" lines: **9** total; **5** contain literal `to complete at entry` (unfilled placeholder).

### M9 — Stop/Target placeholder rate in prototypes (V)
Command:
```bash
cd "E:/1TradingApp" && python - <<'PY'
import re, glob
files=glob.glob('TradingTools/miniend/scripts/testing_trading-11_2*/*.md')
stops=[]; tgts=[]
for f in files:
    for line in open(f,encoding='utf-8'):
        if re.search(r'^- Stop:', line): stops.append(line.strip())
        if re.search(r'^- Target:', line): tgts.append(line.strip())
has_num=lambda s: bool(re.search(r'\b\d{2,}\b', s)) and '___' not in s
print('stops total',len(stops),'placeholder___',sum('___' in s for s in stops),'filled_numeric',sum(has_num(s) for s in stops))
print('targets total',len(tgts),'placeholder___',sum('___' in s for s in tgts),'filled_numeric',sum(has_num(s) for s in tgts))
PY
```
Result: stops total **24**, placeholder `___` **18**, filled numeric **5**. targets total **8**, placeholder `___` **3**, filled numeric **4**. (Line-start capture; conservative.) Most planned stop/target fields were left unfilled.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D-S1 | What to do with dead SQL parameter blocks? | **Demote to `Query Intent` (text) + optional `Reference SQL (unbound)`; add `Bound SQL` only when executed read-only against real schema.** Mark unbound as non-executable. Preserves intent without pretending executability. | Keep SQL as-is (rejected: 0/3 sampled execute; wrong table/columns/placeholders). Delete SQL entirely (rejected: loses trigger intent that can be bound later). |
| D-T1 | Rule status model? | **Add explicit `Status` enum** (ACTIVE/TESTING/OBSERVATION/RETIRED). Backfill: 31 normative=ACTIVE, R-MGMT-09=OBSERVATION, OBV-MFI=TESTING. | Implicit status by section/prose (rejected: only 1 rule marked observation; OBV legend isolated; machine consumers can't tell). |
| D-T2 | Precedence/conflict when two rules fire? | **Add minimal precedence metadata + default conflict rule.** Default: ENTRY_TRIGGER rules are advisory gates; conflicting entry signals => no-entry unless same-direction higher-evidence rule exists; RISK_BLOCK/SAFETY_ANNOTATION never forces entry, only blocks/annotates. Record conflicts in report. | No precedence model (rejected: 0 words today but real possibility e.g. R-ENTRY-02 vs R-ENTRY-01; silence forces ad hoc decisions). Full priority DAG now (rejected: over-engineered before evidence_count exists). |
| D-U1 | Keep `Characteristics`? | **Rename to `Trigger Conditions` and require testable/numbered conditions.** Keep Concept as "why". | Merge into Concept (rejected: loses trigger surface; 19/31 rules add numbers in chars not in concept). Keep both unchanged (rejected: ambiguous name encourages boilerplate). |
| D-V1 | Which fields survive consumer test? | **Keep fields with named consumer:** rule_id/title/section/status/trigger_conditions/action/evidence_refs/query_intent. Make Visual optional. Generate tags/xrefs. | Keep all 8 fields mandatory (rejected: Visual boilerplate, stored tags/xrefs, and unbound SQL create maintenance without consumers). |
| D-V2 | How to handle broken citation mechanism? | **Make `Rules checked` a structured list of rule_ids with pass/fail/n-a + one-line evidence**, not free text; ban literal `to complete at entry` in committed reports. | Keep free-text rules checked (rejected: 5/9 lines were unfilled placeholder; R-EXIT-01 namespace drift shows no validation). |

---

## 8. Risks

- **R1 (load-bearing): Pseudocode SQL may be mistaken for runnable evidence queries.** 21 placeholder-bearing lines and wrong table/column names mean literal execution fails (M3-M5). If S3 keeps them as-is and someone later wires "run Data Parameters" into tooling, every rule check breaks silently or misreports. *Mitigation:* split into Query Intent (text) vs Bound SQL (verified); executable=false by default.

- **R2 (load-bearing): No precedence/status means conflicting rules produce undefined behavior.** 0 precedence/conflict markers exist (M6). As reports start citing rules (V shows ad hoc citation already), two rules can fire oppositely with no resolution. *Mitigation:* add Status + minimal conflict default now; defer full DAG until evidence_count is measured.

- **R3: Consumer-less fields will rot again.** Visual/Tags/Xrefs/SQL drifted because no consumer enforced them. *Mitigation:* required-field list is only what has a named consumer; generated fields are derived, not hand-maintained.

- **R4: Citation namespace drift (`R-EXIT-01`).** Session reports already contain an ID outside the 32-rule namespace (M8). Without a validated ID registry, new phantom IDs will appear. *Mitigation:* index generation gate + tombstone list; report template validates IDs against registry.

- **R5 (second-order): Renaming Characteristics -> Trigger Conditions touches all 31 normative rules.** Mechanical but easy to half-apply. *Mitigation:* migration script/gate counts field presence before/after; no hand-edit without diff check.

---

## 9. What this version does differently vs P2_S3_FINAL, P3_S3_DATA and raccoon — numbered, naming the ban item each is NOT

1. **S — Quantified SQL executability against the live DB (NOT ban #10 "table-name drift..." / NOT ban #4 partial).** I measured 21 placeholder-bearing lines, 55 SQL-ish lines, table refs (`bars_1min`×31, `trades`×7, `bars`×6, `bars_15sec`×4), then executed 3 read-only probes: `bars` table missing, R-LIQ-01 literal query fails on missing table, R-LIQ-06 literal fails on missing `date` column/placeholder, while a schema-bound `bars_1min.bucket/low` query succeeds. Ban #10 named table-name drift; this adds *executability result* (0/3 sampled runnable) + schema mismatch evidence (trades lacks mae/mfe/etd/profit/exit_type) + the demote-to-Query-Intent decision.

2. **T — Status/precedence gap measured as absence (NOT ban #8 "OBV-MFI status TESTING..." / NOT ban #3/#4).** I measured 0 precedence/override/conflict/priority words across all 4 rule files and 0 explicit `**Status**` fields; only R-MGMT-09 carries an observation marker and OBV-MFI carries TESTING legend. Ban #8 noted OBV-MFI TESTING namespace; this adds the *normative-rule status vacuum* and a minimal conflict-resolution rule.

3. **U — Characteristics vs Concept redundancy test (NOT ban #4 "field coverage measured").** I computed per-rule token Jaccard for 31 parsed rules: mean concept↔chars 0.242, mean chars↔what 0.172, chars adds new numbers in 19/31 rules, max concept↔chars 0.46. Ban #4 measured field presence; this measures *field value overlap* and supports renaming Characteristics to Trigger Conditions.

4. **V — Rule-consumer audit from report prototypes (NOT ban #10 citation-mechanism note in passing, NOT raccoon M10 alone).** I measured 9 report files: 11 distinct R-IDs cited (including `R-EXIT-01` outside the 32-rule namespace — a drift raccoon M10 did not report), 9 "Rules checked" lines total with 5 literal `to complete at entry` placeholders, and stop/target fields mostly unfilled (stops 18/24 `___`, targets 3/8 `___`). This supports a consumer-driven field dictionary and structured rule-check validation.

5. **X extension (supporting, NOT the primary new item) — namespace drift signal.** The `R-EXIT-01` citation in session reports proves the report side can invent IDs outside the rulebook namespace; S3 index/registry must validate IDs. This is adjacent to raccoon M10 but adds the out-of-namespace finding.

**Explicitly not re-proposed (ban list honored):** 32-count/4-source census (#1), R-MGMT-07 retire+tombstone (#2), R-DIR-01 quotation-never-mint (#3), field-coverage 32/32/31/31/29 and 3 incomplete blocks (#4), 09 0% text-identity refutation (#5), 8 ET literals / RB:903-904 conversion-table split (#6), R-MGMT-09 leaves rules (#7), OBV-MFI separate TESTING namespace (#8), rules_count derived/index generated/3-namespace ref problem/table-name drift/ADX contradiction/|| rows/stored tags-xrefs (#9,#10 except the new executability probe above).

---

## REVIEW
DONE:
WORK: Wrote S3 RULEBOOK v2 proposal grounded in P2/P3/raccoon + live measurements. Investigated S (SQL executability), T (status/precedence absence), U (Concept vs Characteristics overlap), V (rule-consumer/citation reality) with X namespace-drift extension. Proposed consumer-typed rule model, field deltas, migration gates, and 6 decisions.
DEFERRED: Full bind-and-run audit of every one of the 32 rule SQL blocks (sampled 3 + schema proof instead) — would require per-rule schema mapping. Semantic disposition of all 23 `trading-reference.md` rules (needs rule-by-rule judgment pass; gate defined). Evidence_count extraction from Analysis Integration narratives (needs parsing pass).
FILES: TradingTools v2/pre_approved_plans/model_proposals/Proposals_S3/tinsel-alpha/S3_RULEBOOK_v2.md
VERIFIED: M1 census 32/33/32 (`grep -c '^### ' TradingRuleBook.md` => 32; `grep -oE 'R-[A-Z]+-[0-9]+' ... | sort -u | wc -l` => 33/32). M2 R-MGMT-07 NONE / R-DIR-01 RB:1080 (`grep -n ...`). M3 21 placeholder lines, 55 SQL-ish lines, table refs bars_1min×31/trades×7/bars×6/bars_15sec×4 (`grep ... | wc -l/sort|uniq -c`). M4 read-only DB probe: bars MISSING, bars_1min 22984, trades 1564697, bars_15sec 91634; R-LIQ-01 literal FAIL (missing bars); R-LIQ-06 FAIL (missing date column); bound bars_1min query OK (python duckdb connect read_only=True). M5 schema: bars_1min has bucket/no ts/date/time; trades has no mae/mfe/etd/profit/exit_type. M6 precedence/status words NONE; no `**Status**` field; only RB:1031 observation + OBV TESTING legend (`grep -nEi ...`). M7 n=31, mean Jaccard concept-chars 0.242, chars-what 0.172, 19/31 add new numbers (python token/Jaccard script). M8 9 files, 11 distinct cited IDs incl R-EXIT-01 outside namespace; 9 "Rules checked" lines, 5 contain "to complete at entry" (`grep -ohE ... | sort|uniq -c`; `grep -rn "Rules checked"...`). M9 stops 24/18 ___/5 numeric; targets 8/3 ___/4 numeric (python scan).
UNCERTAIN: The 9-file report scan is broader than raccoon's 5-session 2026*.md subset (raccoon reported 6 IDs / 87 trades / 13 predictions) — counts differ by scope; both are reported with commands. Stop/target "filled numeric" is line-start conservative.
NEXT: Run semantic disposition pass for the 23 `trading-reference.md` numbered rules (D4 gate), then bind the top-cited rule queries (R-MGMT-02/05/ENTRY-02/LIQ-06/ENTRY-01/MGMT-04) against real `bars_1min/trades` schema.
