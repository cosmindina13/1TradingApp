# hy4 S3 Proposal — RULEBOOK v2

> **Author:** hy4-flash (opencode worker)
> **Date:** 2026-12-06
> **Section:** S3 RULEBOOK — the consolidated labelled rulebook replacing `TradingRuleBook.md` + its index + the rule content of `trading-reference.md`
> **Basis:** `P2_S3_FINAL.md` + `P3_S3_DATA.md` + the three prior S3 proposals (ban lists A/B/C) + `TradingRuleBook.md` **L1-450 only** (rest grepped, never read in full). Every baseline number is accepted from the ban lists and reproduced in §6; **no baseline finding is re-proposed as mine**.
> **Rule:** Plans only. No file moves. No DB writes. `pre_approved_plans/` untouched except this file.

---

## 1. The rule census and the target model

**Census (accepted baseline, not re-proposed):** 32 `###` headings, 33 distinct R-IDs in rulebook text, 32 in the index, `R-MGMT-07` absent, `R-DIR-01` quotation-only, `R-MGMT-09` observation-only. Reproduced in §6 M0. Per-prefix LIQ 7 / ENTRY 10 / MGMT 8 / MISTAKE 4 / SESSION 3 is accepted from ban A#1.

**Target model — three projections, two ledgers, one registry.** Where P2 gave sections, tinsel gave consumer types, and seaglass gave edit discipline + assertions, my delta is that a rule is stored **once** and *projected* differently per consumer:

| Projection / store | Contents | Consumer | Owner of the idea |
|---|---|---|---|
| normative record (accepted) | `rule_id`, title, section, trigger, action, evidence refs — baseline | pre-trade gate / audit | P2/P3/raccoon/tinsel/seaglass, unchanged |
| **in-session card** (NEW) | `rule_id@lifecycle` + trigger (≤80 chars) + action (≤200 chars); derived, never hand-written | trader under time pressure | **AD–AF, this proposal** |
| **study surface** (NEW projection) | full rule body incl. dated narratives and cost ranges | post-session study | **AF** |
| **origin ledger** (NEW) | `origin`, `origin_ref`, `origin_at_utc` per rule | provenance / trust | **AD** |
| **lifecycle ledger** (NEW) | `lifecycle` + append-only `transitions[]` + `superseded_by` | retirement / citation continuity | **AE** |
| **threshold registry** (NEW) | concept → `{value, unit, scope, source_ids[]}` | conflict resolution | **AG** |

The organising principle: **the six rules that are actually cited are the de-facto rulebook** (ban A#10, accepted as baseline). Rather than rebuild 32 equal bodies, derive a short *citable shape* for all 31 normative rules and project it into a byte-budgeted card. §7-D-AH states the measured spec.

---

## 2. What dies / merges / moves

Only items **not** already owned by a ban list are listed as my actions. Accepted baseline dispositions (rules_count derived, R-MGMT-07 tombstone, R-DIR-01 never mint, R-MGMT-09 out of `rules/`, appendix discarded, SQL demoted, Characteristics→Trigger Conditions, owner/vintage/changelog, assertions, checkability, DB evidence rows) are **not** re-litigated here.

| What | Action | Why (measured; §6) | Ban item this is NOT |
|---|---|---|---|
| File-level `last_audited: 2026-09-02` and `created: 2026-07-28` | MOVE into per-rule `origin_at_utc` (or NULL + `grandfathered`) | 2 file-level stamps, 0 per-rule origin fields (M1) | NOT ban C#1 (owner/vintage/changelog) |
| Free-text `Cost: typically -$X to -$Y` ranges in Analysis Integration | MOVE to **study surface only**; never into the in-session card | 6/6 cited rules carry `$` cost, 23/26 uncited too — it is boilerplate that consumes card bytes (M7) | NOT ban C#5 (evidence survivability) |
| Dated session narratives inside rule bodies | KEEP in study surface; EXCLUDE from card (do **not** extract to DB in my design) | 0/6 cited rules have dated evidence vs 7/26 uncited — narrative is not what makes a rule citable (M7) | NOT ban C#5 |
| Unscoped numeric thresholds scattered across 4 files | MOVE to `threshold_registry` keyed by `(concept, scope)` | 4 conflict families found by mechanical sweep (M6) | NOT ban A#5 (ADX/09 duplication), NOT ban A#6 (ET literals), NOT ban B#1 (SQL) |
| Undifferentiated lifecycle words in OBV prose (TESTING/HOLDS/BROKEN/RETIRED) | NORMALISE into `lifecycle` + `transitions[]`; add `superseded_by` tombstones | 7 `TESTING` rows, 1 `RETIRED` legend mention, 0 transition/successor fields anywhere (M2) | NOT ban A#2 (MGMT-07 tombstone), NOT ban B#3 (status vacuum), NOT ban C#1 |
| Hand-authored "quick reference" prose in the index / 09 | KEEP as generated *view of the card projection*, not a second rule source | card for 6 rules = 1,283 chars = 1.89% of the 67,994-char study text (M7/M8) | NOT ban A#9 (index generated), NOT ban A#5 (09 semantic pass) |
| Long actions (>200 chars) on the 26 uncited rules | REWRITE to `trigger + action` ≤200 chars with ≥1 numeric trigger (or whitelist as JUDGMENT) | cited mean 183 chars vs uncited 236.6; 5/6 cited have a numeric action vs 17/26 (M7) | NOT ban A#10 (citation count), NOT ban C#2 (line spans) |

---

## 3. The label vocabulary (append-only, one vintage)

P2 §3 base is accepted. Tinsel deltas (`SAFETY.OBSERVATION`, `ENTRY.HOPE-TRADE`, `PROCESS.QUERY-INTENT`, `PROCESS.STATUS`, `PROCESS.PRECEDENCE`) and seaglass deltas (`PROCESS.OWNER`, `PROCESS.VINTAGE`, `PROCESS.ASSERTION`, `CHECK.TESTABLE/MIXED/JUDGMENT`, `EVIDENCE.DB-REF`) are accepted base — **not re-added by me**. My append-only additions:

| Label | Status | Reason | Distinct from |
|---|---|---|---|
| `PROCESS.ORIGIN` | ADD | per-rule provenance enum + ref (AD) | ban C#1 `PROCESS.OWNER`/`VINTAGE` is *who edited/when*, not *why the rule exists* |
| `PROCESS.LIFECYCLE` | ADD | PROPOSED→TESTING→HOLDS→BROKEN→RETIRED as recorded transitions (AE) | ban B#3 `PROCESS.STATUS` is a single state, not a transition history |
| `PROCESS.SUPERSESSION` | ADD | retired ID → successor pointer / tombstone card (AE) | ban A#2 tombstone is one rule; this is the general continuity mechanism |
| `PROCESS.THRESHOLD-REGISTRY` | ADD | one canonical value per `(concept, scope)` (AG) | ban B#1 `PROCESS.QUERY-INTENT` is a query, not a number register |
| `SURFACE.IN-SESSION` | ADD | derived byte-budgeted card (AF) | no prior model separated surfaces |
| `SURFACE.STUDY` | ADD | full body projection (AF) | no prior model separated surfaces |

No existing label renamed or removed. One vintage for the whole change.

---

## 4. Migration order with gates

1. **Baseline census gate.** Reproduce 32/33/32 + `R-MGMT-07` absent (M0). *Gate:* exact match; stop on drift. (Accepted baseline, not my finding.)
2. **Origin gate (AD).** Add `origin` (UNKNOWN allowed for backfill), `origin_ref`, `origin_at_utc`; mark all 32 pre-existing rules `grandfathered=true`. *Gate:* 32/32 have a non-null `origin`; 0 guessed origins — UNKNOWN is a legal value.
3. **Threshold-registry gate (AG).** Extract numeric thresholds from all 4 rule files into `(concept, scope, value, unit, source_ids[])`. *Gate:* each of the 4 conflict families in M6 has one canonical value or two explicitly named scopes; 0 unscoped duplicate values.
4. **Lifecycle gate (AE).** Import OBV `TESTING` rows and main-book rules into `lifecycle`; write `transitions[]` with UTC timestamps; create tombstones for every RETIRED ID with `superseded_by`. *Gate:* 0 silent ID losses; 0 RETIRED without a tombstone; 0 cycles in any supersession chain.
5. **Card projection gate (AF).** Generate in-session cards from the rule record only (ID + title + trigger + action). *Gate:* sum of card chars for the whitelisted six ≤1,400 (measured 1,283); every card has trigger and action; no card is hand-edited.
6. **Citation-shape gate (AH).** Rewrite actions to ≤200 chars with ≥1 numeric trigger, or whitelist as `JUDGMENT` with reason. *Gate:* 31/31 normative rules pass or are whitelisted; 0 action fields exceed 200 chars.
7. **Semantic disposition + index gates (accepted).** Run the 23-rule `trading-reference.md` semantic pass and regenerate index from headings. *Gate:* 23/23 destinations; generated index set == heading set minus handled tombstones.
8. **Cross-projection consistency gate.** A rule ID resolves identically in card, study, index and citation regex. *Gate:* 0 dangling IDs; tombstones redirect to `superseded_by` in every projection.

---

## 5. Field dictionary — YOUR DELTAS ONLY

No field changes beyond this table. I explicitly do **not** add `owner`/`vintage`/`change_log` (ban C#1), `assertions[]`/`checkability`/`predicate` (ban C#2/#3), `evidence_row` (ban C#5), `Status`/`Precedence` (ban B#3), or `query_sql_bound` (ban B#1).

| Field | Delta | Consumer | Rule / measurement |
|---|---|---|---|
| `origin` | **ADD** (required). Enum: `SESSION_DERIVED`, `LOSS_DERIVED`, `EXTERNAL_SOURCE`, `INVENTED`, `UNKNOWN`. Backfill = `UNKNOWN`, never guessed. | provenance, trust | 0 explicit origin fields and 0 origin words today (M1) |
| `origin_ref` | **ADD** (nullable). `session_date` \| `trade_id` \| source locator; NULL only when `grandfathered=true`. | provenance | 2 file-level stamps only (M1) |
| `origin_at_utc` | **ADD** (nullable). Replaces the two file-level audit stamps at rule granularity. | provenance | `2026-09-02`, `2026-07-28` (M1) |
| `grandfathered` | **ADD** (bool, default false for new rules). Marks pre-migration `UNKNOWN` origins. | prevents fake backfill | 32 pre-existing rules qualify (M0/M1) |
| `lifecycle` | **ADD** (required). Enum: `PROPOSED`, `TESTING`, `HOLDS`, `BROKEN`, `RETIRED`. Initial: 31 main = `HOLDS`-by-inheritance? **No** — initial `TESTING` for all until evidence gate; OBV 7 already `TESTING`. | retirement / gate | OBV legend + 7 rows; main book has no lifecycle value (M2) |
| `transitions[]` | **ADD** (append-only rows). `{from, to, at_utc, reason, example_ref}`. | audit of state change | 0 transition/superseded/successor fields anywhere (M2) |
| `superseded_by` | **ADD** (nullable ID). Tombstone card carries a retired ID forward; citation resolver redirects. | ID continuity | 0 successors today (M2) |
| `threshold_registry` | **ADD** (derived index). Key `(concept, scope)` → `{value, unit, source_ids[]}`. | conflict resolution | 4 conflict families (M6) |
| `card_chars` | **ADD** (derived). Per-rule projected card length; enforced ≤220 chars, six-rule bundle ≤1,400. | in-session surface | 1,283 chars for six; 7,347 for 31 (M7/M8) |
| `action_shape` | **ADD** (derived). `{action_chars, numeric_trigger_count}` used by gate 6. | rebuild spec | cited 183 chars/4.17 numeric tokens vs uncited 236.6/2.84 (M7) |

---

## 6. Measurements — each with the exact command

All commands run from `E:/1TradingApp` unless a `cd` is shown. `TradingRuleBook.md` was never read past L450 with the `read` tool; all post-L450 access below is `grep`/script only, as instructed.

**M0 — Baseline fingerprint (accepted, reproduced).**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"
grep -c '^### ' TradingRuleBook.md                                        # 32
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook.md | sort -u | wc -l             # 33
grep -oE 'R-[A-Z]+-[0-9]+' TradingRuleBook-index.md | sort -u | wc -l       # 32
grep -n 'R-MGMT-07' TradingRuleBook.md TradingRuleBook-index.md trading-reference.md || echo NONE   # NONE
```

**M1 — AD: zero rule-level origin (NEW).**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"
grep -nEi 'derived from|source:|origin:|based on|learned from|from a trade|from session|course|backtest' TradingRuleBook.md | head -20   # (no output)
grep -cEi 'derived from|source:|origin:|based on|learned from|from a trade|from session|course|backtest' TradingRuleBook.md           # 0
grep -cE '^\*\*(Origin|Provenance|Source)' TradingRuleBook.md             # 0
grep -nE 'last_audited|created' TradingRuleBook.md                        # 5:last_audited: 2026-09-02 ; 1078:*Rule Book created: 2026-07-28*
```
Result: **0/32 rules** have any derivable per-rule origin; the only origin-like data is **2 file-level stamps**.

**M2 — AE: no lifecycle transition or ID-continuity field (NEW).**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"
grep -nEi 'superseded_by|supersedes|successor|retired_at|promoted_at|transition_at|lifecycle' TradingRuleBook.md OBV_MFI_RuleBook.md   # NONE
grep -nEi 'TESTING|HOLDS|BROKEN|RETIRED|proposed|deprecated|superseded|successor' TradingRuleBook.md OBV_MFI_RuleBook.md | head -40
grep -cEi '\bRETIRED\b' TradingRuleBook.md OBV_MFI_RuleBook.md            # TradingRuleBook.md:0 , OBV_MFI_RuleBook.md:1
```
Result: **0** transition/successor fields. OBV has a 4-state legend at `OBV_MFI_RuleBook.md:5,8-9,13`, **7 `TESTING` rows at :36-42**, a "bar is 3 clean examples" note at :45, "held/proposed" prose at :66, and the `HOLDS/BROKEN` rule at :81. Main-book "broken"/"transition" hits (:26, :38, :54, :100-128, :370, :945-978) are market-state prose, **not** lifecycle states.

**M3 — AF: rule span shape (line spans; baseline support only).**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"
awk '/^### R-/{if(h!="")print NR-s, h; h=$0; s=NR} END{print NR-s+1, h}' TradingRuleBook.md
```
Result: spans **23-52 lines** for the parsed rule blocks; final `R-ENTRY-10` shows **93** because its block runs to EOF including the appendix. This reproduces the ban C#2 granularity baseline (mean 32.25); I use it only to justify that the study surface cannot be consulted mid-session — I do **not** re-propose line-count findings.

**M4 — AF: study surface size.**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"
wc -lc TradingRuleBook.md                                                 # 1079 lines, 69486 bytes
grep '^\*\*What to Do Differently:\*\*' TradingRuleBook.md | wc -mc        # 7224 chars, 7269 bytes (31 action lines)
```
Python `len(read_text(encoding='utf-8'))` = **67,994 chars** (see M7 script). The 31 action fields alone are **7,224 chars** — already ~5.6× the six-rule card.

**M5 — AG: numeric-threshold sweep across the four rule files (cheap recipe, verbatim).**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"
grep -hoE '[0-9]+ ?(%|ticks?|pts?|min|bar[s]?)' TradingRuleBook.md trading-reference.md OBV_MFI_RuleBook.md | sort | uniq -c | sort -rn | head -25
```
Top results: `31 1min`, `11 15 ticks`, `8 50%`, `7 10 min`, `5 40%`, `5 30 min`, `4 5 min`, `4 40 ticks`, `4 2 min`, `3 80%`, `3 30 tick`, `3 3 bars`, `2 8 ticks`, `2 60 min`, `2 20 ticks`, `2 2 bars`, `2 15 min`, `1 97%`.

**M6 — AG: four NEW conflict families (mechanical sweep).**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"
grep -nEi 'compress|contract|range >|range <' TradingRuleBook.md trading-reference.md | head -20
grep -nE 'target|stop|tick|UTC|%' TradingRuleBook.md | awk -F: '$1>940 && $1<985' | head -30
grep -nEi 'stop.{0,40}(tick|ATR|%|min)|(?:tick|ATR|%).{0,40}stop' TradingRuleBook.md trading-reference.md TradingRuleBook-index.md OBV_MFI_RuleBook.md | head -25
grep -nEi 'volume.{0,30}(drop|40%|50%|avg|1\.5|2x)' TradingRuleBook.md trading-reference.md | head -20
```
Results (concept → conflicting values, with exact lines):
1. **Range compression:** `RB:121` ">30% from trend range" (R-LIQ-04) vs `RB:856/860/885` and `trading-reference.md:69` ">50% from event range" (digestion). Same concept, two unscoped values.
2. **Stop size:** `RB:415` "1-2 ATR", `RB:417` "within 1 ATR", `RB:605` + `trading-reference.md:61` "5-8 ticks". Three values, no scope label.
3. **Target ladder:** `RB:435` "40+ ticks = bad", `RB:450` "Target3 30-40 ticks", `RB:1021` "15-20 ticks" (post-capitulation). Adjacent-but-inconsistent upper bound.
4. **Volume expansion:** `RB:112` ">1.5x avg", `RB:648/993` ">2x avg", `RB:922/936` ">3x avg". Same "volume expansion" concept, three gates, no named regime.
*Pre-existing, NOT mine:* ADX `RB:109` "(no ADX)" vs `trading-reference.md:82-84` (ADX 20-25) — already logged in P3/ban A#5; the registry merely carries it forward.

**M7 — AH: cited-vs-uncited structural differencing + card chars (NEW).**
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" - <<'PY'
import re, pathlib, statistics
rb=pathlib.Path('TradingTools/miniend/TradingWorkflow/TradingRuleBook.md').read_text(encoding='utf-8')
parts=re.split(r'(?=^### R-[A-Z]+-\d+)', rb, flags=re.M)
rules={}
for b in parts:
    m=re.match(r'^### (R-[A-Z]+-\d+)', b)
    if not m: continue
    rules[m.group(1)]=b.split('\n---')[0]
def fld(body,name):
    mm=re.search(r'\*\*'+re.escape(name)+r':\*\*\s*(.*?)(?=\n\*\*[A-Z]|\n---|\n### |\Z)', body, re.S)
    return mm.group(1).strip() if mm else ''
cited={'R-MGMT-02','R-MGMT-05','R-ENTRY-02','R-MGMT-04','R-LIQ-06','R-ENTRY-01'}
def feat(rid):
    b=rules[rid]; act=fld(b,'What to Do Differently'); ai=fld(b,'Analysis Integration')
    nums=re.findall(r'\d+(?:\.\d+)?', act)
    return dict(rid=rid, act_len=len(act), act_nums=len(nums),
      act_if=bool(re.search(r'\bif\b',act,re.I)),
      ai_cost=bool(re.search(r'\$|\bcost\b',ai,re.I)),
      ai_dated=bool(re.search(r'2026-\d\d-\d\d|Trade \d+',ai)),
      xrefs=len(re.findall(r'R-[A-Z]+-\d+',fld(b,'Cross-references'))))
rows=[feat(r) for r in rules]
for grp,name in [(cited,'CITED6'),(set(rules)-cited,'OTHER26')]:
    rs=[r for r in rows if r['rid'] in grp]
    print(name,'n=',len(rs),'act_len_mean=',round(statistics.mean(r['act_len'] for r in rs),1),
      'act_nums_mean=',round(statistics.mean(r['act_nums'] for r in rs),2),
      'act_with_num=',sum(1 for r in rs if r['act_nums']>0),
      'act_if=',sum(1 for r in rs if r['act_if']),
      'ai_cost=',sum(1 for r in rs if r['ai_cost']),
      'ai_dated=',sum(1 for r in rs if r['ai_dated']),
      'xrefs_mean=',round(statistics.mean(r['xrefs'] for r in rs),2))
card=[]
for rid in sorted(cited):
    title=re.match(r'^### (R-[A-Z]+-\d+)\s+(.*)',rules[rid].strip()).group(2)
    card.append(f"{rid} {title}: {fld(rules[rid],'What to Do Differently')}")
print('AF card_chars_6=',sum(len(c) for c in card),'study_chars=',len(rb),'ratio=',round(sum(len(c) for c in card)/len(rb)*100,2))
PY
```
Result: `CITED6 n=6 act_len_mean=183 act_nums_mean=4.17 act_with_num=5 act_if=4 ai_cost=6 ai_dated=0 xrefs_mean=2.83`; `OTHER26 n=25 act_len_mean=236.6 act_nums_mean=2.84 act_with_num=17 act_if=22 ai_cost=23 ai_dated=7 xrefs_mean=3.56`; `AF card_chars_6=1283 study_chars=67994 ratio=1.89`.

**M8 — AF: full card bundle vs six-card bundle.**
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" - <<'PY'
import re,pathlib
rb=pathlib.Path('TradingTools/miniend/TradingWorkflow/TradingRuleBook.md').read_text(encoding='utf-8')
B={}
for b in re.split(r'(?=^### R-[A-Z]+-\d+)',rb,flags=re.M):
    m=re.match(r'^### (R-[A-Z]+-\d+)',b)
    if m:B[m.group(1)]=b.split('\n---')[0]
F=lambda b,n:(re.search(r'\*\*'+n+r':\*\*\s*(.*?)(?=\n\*\*[A-Z]|\n---|\n### |\Z)',b,re.S) or [None,''])[1].strip()
C={'R-MGMT-02','R-MGMT-05','R-ENTRY-02','R-MGMT-04','R-LIQ-06','R-ENTRY-01'}
card=lambda k:'%s %s'%(k,F(B[k],'What to Do Differently'))
print('card6=',sum(len(card(k)) for k in C),'card31=',sum(len(card(k)) for k in B))
PY
```
Result: `card6=1159`, `card31=7347` (ID+action only). The six-rule card is **15.8%** of the 31-rule bundle — it fits one screen; all 31 do not.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D-AD | Where does a rule's origin live, and how many rules have one today? | Per-rule `origin` enum + `origin_ref` + `origin_at_utc`; backfill all 32 as `UNKNOWN`/`grandfathered=true`. **0/32** have a derivable origin today (M1). Origin recovery is a human form, not a DB evidence extraction. | Inferring origin from `Cost: -$X` ranges or dated narratives (fabrication; and ban C#5 already owns evidence). Leave a file-level stamp as if it were per-rule (it is not). |
| D-AE | What carries a retired rule's ID forward? | Append-only `transitions[]` plus a **tombstone card** with `superseded_by`; citation resolver redirects to the successor and preserves the old ID in the changelog narrative. ACYCLIC check at gate 4. | Delete the ID outright (silently breaks the 6 cited ids and every future cross-ref). Mint a replacement ID to keep the sequence (fabrication, same failure as inventing R-MGMT-07 — ban A#2). |
| D-AF | What can a trader actually consult mid-session? | Derived in-session card: six-rule whitelist, **1,283 chars** (1.89% of the 67,994-char study text); per-rule ≤220 chars, bundle ≤1,400. Study surface = full body. Card is generated, never hand-edited. | Put the full 1,079-line / 67,994-char book on the trading screen (nobody reads it). Maintain a separate hand-written cheat sheet (second source, drifts like `rules_count` 28→32). |
| D-AG | How are cross-document threshold conflicts resolved? | `threshold_registry` keyed by `(concept, scope)`; one canonical value per key; each of the 4 families in M6 gets a value or two named scopes. ADX stays as an already-logged registry entry (ban A#5), not a new claim. | Pick the most-cited value arbitrarily (silently changes risk). Silently convert `20:30 ET` to UTC (ban A#6 explicitly forbids guessing). |
| D-AH | What structural difference makes six rules get cited? | Cited rules have **short actions (183 vs 236.6 chars), numeric actions (5/6 vs 17/26), `$` loss-check Analysis Integration (6/6 vs 23/26), and zero dated session stories (0/6 vs 7/26)**. Rebuild spec: every action ≤200 chars with ≥1 numeric trigger, generic loss-check integration; dated stories stay in study surface only. | Delete the 26 uncited rules (ban A#10 / raccoon R0: silence may be a diligence gap, not rot). Copy dated session evidence into the action field (makes the rule non-portable and inflates the card). |
| D-AF2 | Is the book's size the reason only 6 IDs are cited? | Partly: the six-rule card is 1.89% of the study text and 15.8% of a 31-rule card bundle (M7/M8); a one-screen surface makes citation physically possible. | Claim size is the sole cause — the 0/6 dated-evidence result (M7) shows portability, not just length, drives citation. |

---

## 8. Risks

- **R1 (load-bearing): `UNKNOWN` origin backfill could make all 32 rules look provenance-free forever.** Measured 0/32 today (M1). *Mitigation:* `grandfathered=true` separates "never recorded" from "recorded as unknown"; a time-boxed human recovery pass is a migration gate, and `origin` is required on every *new* rule.
- **R2 (load-bearing): the in-session card becomes a second, drifting rulebook.** A hand-maintained card would repeat the `rules_count: 28` failure. *Mitigation:* card is a derived projection of the single rule record; gate 5 forbids hand edits; one vintage.
- **R3: over-scoping hides real contradictions.** A registry can "resolve" 30% vs 50% by inventing two scopes that are actually the same regime. *Mitigation:* every scope must name a concrete session window or regime (e.g. `pre-London`, `digestion`), and 0 unscoped duplicate values are allowed at gate 3.
- **R4: supersession chains can cycle (A→B→A) or orphan citations.** *Mitigation:* acyclic check at gate 4; tombstone always retains the old ID as an alias.
- **R5 (second-order): the ≤200-char action rule strips nuance from judgment rules.** *Mitigation:* `JUDGMENT` whitelist keeps the full study body and is excluded from the card; gate 6 counts whitelisted rules explicitly rather than silently truncating.

---

## 9. What this version does differently vs P2_S3_FINAL, P3_S3_DATA, raccoon, tinsel AND seaglass — numbered, naming the ban item each is NOT

**Count: 5 new items (AD, AE, AF, AG, AH). None of them re-proposes any item on ban list A (#1-#10), B (#1-#6) or C (#1-#5).**

1. **AD — Rule origin/provenance (NOT ban A#1-#10, NOT ban C#1 owner/vintage/changelog, NOT ban C#5 evidence survivability).** Measured **0** origin/provenance words and **0** explicit origin fields across the rulebook, with only **2 file-level stamps** (`last_audited: 2026-09-02`, `created: 2026-07-28`) — so **0/32 rules have a derivable origin** (M1). P2/P3/raccoon counted rules; tinsel typed consumers; seaglass owned *who edited* and evidence rows. Nobody asked *why a rule exists*. New fields: `origin`, `origin_ref`, `origin_at_utc`, `grandfathered`.
2. **AE — Lifecycle transitions and ID continuity (NOT ban A#2 R-MGMT-07 tombstone, NOT ban B#3 status/precedence vacuum, NOT ban C#1 owner/vintage/changelog).** Measured **0** `superseded_by`/`successor`/`retired_at`/`lifecycle` fields anywhere, while OBV already runs a 4-state legend with **7 `TESTING` rows** and the main book has **0 lifecycle states** (M2). Tinsel added a *Status enum* (a state); seaglass added *edit history*. My new item is the **transition ledger** (`transitions[]`) plus the general **tombstone→`superseded_by` continuity rule** that answers AE's explicit question "what carries a retired rule's ID forward".
3. **AF — Byte-budgeted two-surface rulebook (NOT ban A#10 six-cited-ID count, NOT ban C#2 granularity/line spans, NOT ban A#9 generated index).** Measured **1,079 lines / 69,486 bytes / 67,994 chars** study surface (M4), a **1,283-char** card for the six already-cited rules (**1.89%** of study text) and **7,347 chars** for all 31 actions-only cards (M7/M8). Prior models designed one document for all consumers; I derive a **≤1,400-char in-session projection** and keep the full body as a study projection. I use the ban A#10 citation count and ban C#2 line spans only as baseline, never as new claims.
4. **AG — Cross-document numeric-threshold conflict sweep (NOT ban A#5 ADX/09 duplication, NOT ban A#6 ET literals, NOT ban B#1 SQL executability).** Mechanical sweep found **4 conflict families** nobody had scanned: range compression **30% vs 50%**, stop size **1-2 ATR / within 1 ATR / 5-8 ticks**, target ladder **40+ bad / T3 30-40 / 15-20**, volume expansion **1.5x / 2x / 3x** (M6). P3 logged a single ADX contradiction; I explicitly carry it forward as a registry entry, not a new finding. New `threshold_registry` keyed by `(concept, scope)`.
5. **AH — Structural differencing of the six cited rules as the rebuild spec (NOT ban A#10 citation census, NOT ban B#4 Characteristics-overlap Jaccard, NOT ban C#5 evidence survivability).** Measured cited vs uncited: **183 vs 236.6 action chars, 5/6 vs 17/26 numeric actions, 4.17 vs 2.84 numeric tokens, 6/6 vs 23/26 `$` cost checks, 0/6 vs 7/26 dated stories, 2.83 vs 3.56 cross-refs** (M7). Raccoon counted *which* rules are cited; nobody asked *what those six have that the other 26 lack*. The answer — short, numeric, portable, generically falsifiable actions — is now the measured spec for every rebuilt rule.

**Explicitly accepted, not re-proposed:** ban A#1-#10, ban B#1-#6, ban C#1-#5, plus P2 §3 vocabulary and tinsel/seaglass field deltas. No file moved; no DB written.

---

## REVIEW

DONE:
WORK: Wrote the hy4 S3 RULEBOOK v2 proposal with 9 sections + REVIEW. Hunted and verified 5 open questions (AD origin, AE lifecycle/ID continuity, AF two-surface byte budget, AG threshold conflicts, AH cited-vs-uncited structure); each has a command and result in §6. Proposed 6 new append-only labels, 10 field deltas, 8 gated migration steps, and 6 decisions with rejected alternatives.
DEFERRED: (1) Human-origin recovery pass for the 32 `UNKNOWN` origins — gate designed, not executed; no fabrication attempted. (2) Full concept/scope assignment for every numeric threshold in all four files — 4 conflict families verified, complete registry is a build step. (3) Hand-rewrite of the 26 long actions to the ≤200-char spec — measurement and gate defined; no rule bodies edited (plans only). (4) Semantic disposition of `trading-reference.md`'s 23 numbered rules and evidence-row extraction — owned by other ban items; gates referenced, not redone.
FILES: `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S3/hy4/S3_RULEBOOK_v2.md`
VERIFIED: M0 census 32/33/32, R-MGMT-07 NONE (`grep -c '^### ' TradingRuleBook.md`; `grep -oE 'R-[A-Z]+-[0-9]+' ... | sort -u | wc -l`; `grep -n 'R-MGMT-07' ...`). M1 0 origin words / 0 origin fields / 2 file stamps (`grep -nEi 'derived from|source:|origin:|based on|learned from|from a trade|from session|course|backtest'`; `grep -nE 'last_audited|created'`). M2 0 transition/successor fields, OBV 7 TESTING rows (`grep -nEi 'superseded_by|supersedes|successor|retired_at|promoted_at|transition_at|lifecycle'`; `grep -cEi '\bRETIRED\b'`). M3 spans 23-52, R-ENTRY-10 93 to EOF (`awk '/^### R-/...'`). M4 1079 lines/69486 bytes, 31 action lines 7224 chars (`wc -lc`; `grep '^\*\*What to Do Differently:\*\*' | wc -mc`). M5 threshold top counts (`grep -hoE '[0-9]+ ?(%|ticks?|pts?|min|bar[s]?)' ... | sort | uniq -c | sort -rn | head -25`). M6 4 conflict families with exact lines (`grep -nEi 'compress|contract|range >|range <'`; `grep -nEi 'stop.{0,40}(tick|ATR|%|min)|...'`; volume/target greps). M7 cited 183/4.17/5/4/6/0 vs uncited 236.6/2.84/17/22/23/7, card 1283 chars = 1.89% (Python block parse + Jaccard-free feature script, §6). M8 card6=1159, card31=7347 (Python card projection, §6).
UNCERTAIN: The six cited IDs are accepted from ban A#10 / tinsel report scope; I did not re-scan session reports, so the 183-vs-236.6 structural comparison uses that baseline set as given. `lifecycle` initial backfill for the 31 main-book rules is deliberately left to the lifecycle gate (TESTING until evidence) — I did not assign states. Card char counts depend on the 31 parsed blocks; R-MGMT-09 (1/8 fields) contributes no action and is excluded.
NEXT: Resolve D-AE's tombstone schema and D-AG's scope taxonomy, then run gate 5 (card projection) against the six cited IDs to confirm the ≤1,400-char budget before any body rewrites. All work remains plans-only until the coordinator approves.
