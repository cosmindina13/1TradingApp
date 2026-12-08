# Tinsel Alpha S5 Proposal — TEMPLATES+SCRIPTS v2

> Author: tinsel-alpha (subagent) · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: P2_S5_FINAL.md, P3_S5_DATA.md, raccoon S5_TEMPLATES_v2.md, _raccoon_query.py (1-120 + targeted greps), template_11_25_session.md (full), TOOL-ISSUES.md (full), live DB queries (replaydata.duckdb, read_only)
> Rule: **plans only** — no file moved, no DB written. No file content deleted.

---

## 1. The artefact census (templates + scripts, measured)

### Scripts (all in `TradingWorkflow/Trading sessons/query-ai-scripts/` — the S4-archived misspelled folder)

| Script | Lines (wc -l) | Code callers (.py/.md, excl self) | Skill refs (raccoon-coach SKILL.md) | Live? |
|---|---:|---:|---:|---|
| `_raccoon_query.py` | 404 | 0 (only self + TOOL-ISSUES) | 17 (per raccoon M2; local skill path not present on this box) | YES — skill-invoked |
| `session_startup.py` | 277 | 0 | 2 (shared count, per raccoon M2) | YES — skill-referenced |
| `chunk_writer.py` | 223 | 0 | 0 | NO — dead workaround |
| `benchmark_subagent.py` | 138 | 0 | 0 | NO — one-off |
| **Total** | **1042** | | | |

Fingerprint command: `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts" && wc -l *.py` → `404 _raccoon_query.py, 138 benchmark_subagent.py, 223 chunk_writer.py, 277 session_startup.py, 1042 total`.

### Templates / template-like artefacts (from P2/P3/raccoon census, not re-measured except noted)

| Artefact | Lines | Kind | Note |
|---|---:|---|---|
| `template_11_25_session.md` | 61 | session skeleton (4-doc) | 6 standing rules at :55-61 |
| `template_NQ_EU_session.md` | 167 | **filled report named template** (md5 dc7778c7, ban A4) | S5 must not treat as template |
| `template_NQ_EU_patterns.md` | 368 | pattern schema + events + aggregates | schema drift (see T4) |
| `(-2026-08-03_NQ_template.md` | 148 | session template (triple md5 4a827785, ban A5) | S4-owned |
| `temp-2026-08-02_NQ_Session GenTemplate .md` | 132 | richest per-trade field set | merge input |
| `scripts/docs/SECTION_TEMPLATE.md` | 178 | **section-authoring template** (ban A6) | not a session template |
| `11-24_trading_prep_9_10am.md` | 24 | pre-session prep (prose) | separate doc type |

---

## 2. What dies / merges / moves

Cites ban list A; does not re-propose it.

| Item | Disposition | Gate / dependency |
|---|---|---|
| `query-ai-scripts/` folder (4 scripts) | **MOVE as a unit to `D-LIVE-TOOLING`** (resolves S4/S5 folder collision, ban A1/A7) | S5-G0 before any S4 archive sweep of `Trading sessons/` |
| `_raccoon_query.py` | KEEP in `D-LIVE-TOOLING`, fix in place (G3) | removal test = 0 code callers AND 0 skill refs (ban A2) — FAILS removal test (17 skill refs) |
| `session_startup.py` | KEEP in `D-LIVE-TOOLING`, fix in place (G3) | same test; 2 skill refs |
| `chunk_writer.py` | REMOVE (ban A3) | S5-G1 census recorded, then S5-G2 |
| `benchmark_subagent.py` | REMOVE (ban A3) | S5-G1 then S5-G2 |
| `TOOL-ISSUES.md` | KEEP consolidated in `D-LIVE-TOOLING`; add note for removed scripts | update on G2/G3 |
| `template_NQ_EU_session.md` | DELETE NAME, keep content as 08-10 report (ban A4) | S5-G6 |
| `(-2026-08-03_NQ_template.md` | S4-OWNED, cite only (ban A5) | S5-G6 cites S4 resolution |
| `template_11_25_session.md` + `temp-2026-08-02...` | MERGE inputs → ONE `session_template.md` in `D-SESSION-TEMPLATE` | S5-G4 |
| `template_NQ_EU_patterns.md` | KEEP schema+heuristics; aggregates/events DB-ONLY/recompute | S5-G5; fix schema drift first (T4) |
| `11-24_trading_prep_9_10am.md` | KEEP as `pre_session_prep.md` (separate type) | S5-G4 |
| `SECTION_TEMPLATE.md` | KEEP in `D-GUIDANCE` (ban A6) | no action; category guard |

---

## 3. The label vocabulary (cite locked destinations only)

Cited locked destinations (no new labels invented): `D-LIVE-TOOLING` (running code; ban A7), `D-SESSION-TEMPLATE` (merged session template + pattern schema), `D-GUIDANCE` (section-authoring template / prep guidance), `D-EVIDENCE-DB` (DB-derivable aggregates/OBV/MFI/VWAP/bars recompute), `D-RULES` (rulebook; standing rules cited by R-ID, not copied).

Folder collision rule (resolves P2/S4 contradiction): `Trading sessons/query-ai-scripts/` moves as a unit to `D-LIVE-TOOLING`; the rest of `Trading sessons/` follows S4 archive disposition. Neither folder-level rule may swallow the other.

---

## 4. Migration order with gates

| Gate | Step | Pass condition | Blocks |
|---|---|---|---|
| **S5-G0** | Resolve folder collision (S4 vs S5 on `Trading sessons/query-ai-scripts/`) | Written disposition: subfolder moves as unit to `D-LIVE-TOOLING`; S4 archive rule excludes it | S4 archive sweep |
| **S5-G1** | Skill-reference + code-caller census for every script | Table recorded (callers + skill refs); no removal decision uses call-graph alone | S5-G2 |
| **S5-G2** | Remove 2 dead scripts (`chunk_writer.py`, `benchmark_subagent.py`) | 0 callers AND 0 skill refs confirmed; TOOL-ISSUES.md notes removal; no skill references to them | S5-G3 |
| **S5-G3** | Fix 2 live scripts in place (D-LIVE-TOOLING) | T1 disagreement resolved by spec (overnight = same-day pre-07:00 vs prev-day H/L named distinctly); hardcoded defaults parameterized/dated; f-string SQL bounded/parameterized (per P3); session_startup prev_session naming fixed; duplicate dashboard render dropped | S5-G4 |
| **S5-G4** | Merge session templates into ONE `session_template.md` + keep prep separate | 8-section skeleton; all placeholders marked `db_derivable` + `units`; 6 standing rules replaced by R-ID citations or explicit "UNMAPPED" markers (see T5); no 08-10 report content imported as structure | S5-G5 |
| **S5-G5** | Extract pattern schema | Declared schema reconciled with used fields (T4); 5 heuristics reference actual field names; aggregates/events marked DB-derivable/recompute in `D-EVIDENCE-DB` | S5-G6 |
| **S5-G6** | Name-deaths / citations | `template_NQ_EU_session.md` name removed, content refiled as 08-10 report; `(-2026-08-03_NQ_template.md` cited to S4 resolution; no re-decision | done |

Hard rule: **S5-G1 before S5-G2**. Call-graph alone would remove `_raccoon_query.py` (0 code callers) despite 17 skill refs (ban A2).

---

## 5. Field dictionary — YOUR DELTAS ONLY

(These are deltas beyond P2/P3/raccoon; raccoon already proposed `source_lines/source_path`, `db_derivable: bool`, `units` enum — ban A8, not re-proposed as new.)

| Field / delta | Applies to | Type / rule | Why |
|---|---|---|---|
| `overnight_window` | pre-session block / query output | enum `same_day_pre_0700` \| `prev_calendar_day_full` \| `prev_session_calendar` | **T1:** two live scripts disagree on what "overnight" means; a field makes the window explicit so a session can't silently mix them. |
| `prev_session_ref_date` | pre-session block | `YYYY-MM-DD` | Makes "yesterday/prev session" auditable; prevents calendar-day vs trading-session confusion. |
| `vwap_anchor` | VWAP fields | enum `first_bar_of_day` \| `lock_time` \| `fixed_time` + `anchor_ts` | **T1:** startup uses first bar of day; raccoon uses query-at-time; same value only when same bar, different semantics. |
| `schema_version` / `schema_field_set` | pattern log entries | `declared_v1` \| `used_v2` + explicit field list | **T4:** declared 27 vs used 32; 6 undeclared fields used, 1 declared unused, heuristic references `PHASE_B_RANGE` (undeclared name). |
| `rule_citation` | standing-rule slots in template | `R-*` id or `UNMAPPED:<slug>` (never free prose copy) | **T5:** 6 standing rules have no verified R-ID mapping in rulebook index/grep; deleting them loses rules unless each is mapped or explicitly parked. |
| `default_stale_after` / `levels_source` | script CLI defaults | date or `db_latest_session` | **T2:** hardcoded levels/dates become silently stale; defaults must be marked or derived. |

No other field changes. (P2/P3 field disposition kept; raccoon A8 fields assumed.)

---

## 6. Measurements — each with the exact command

### T1 — Do `_raccoon_query.py` and `session_startup.py` agree on overnight H/L and first-bar VWAP? (MEASURED — THEY DISAGREE)

**Commands (grep/read):**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
grep -n 'overnight\|prev_session\|yesterday' _raccoon_query.py session_startup.py | head -30
sed -n '130,170p' _raccoon_query.py
sed -n '55,105p' session_startup.py
```

**DB comparison command (same date 2026-11-25, prev 2026-11-24):**
```bash
"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" - <<'PY'
import duckdb
con = duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True)
date='2026-11-25'; instrument='NQ'; prev_date='2026-11-24'
r_overnight = con.execute(f"""SELECT MAX(high), MIN(low) FROM bars_1min
  WHERE date(bucket) = '{date}' AND instrument = '{instrument}'
    AND bucket < TIMESTAMP '{date} 07:00:00'""").fetchone()
r_yesterday = con.execute(f"""SELECT MAX(high), MIN(low) FROM bars_1min
  WHERE date(bucket) = '{prev_date}' AND instrument = '{instrument}'""").fetchone()
s_overnight = con.execute(f"""SELECT MAX(high) as overnight_high, MIN(low) as overnight_low,
    MAX(high)-MIN(low) as overnight_range FROM bars_1min
  WHERE date(bucket) = '{prev_date}' AND instrument = '{instrument}'""").fetchone()
s_first = con.execute(f"""SELECT bucket, open, high, low, close, volume, vwap FROM bars_1min
  WHERE date(bucket) = '{date}' AND instrument = '{instrument}' ORDER BY bucket LIMIT 1""").fetchone()
print('raccoon overnight (same-day <07:00):', r_overnight)
print('raccoon yesterday (prev day full):  ', r_yesterday)
print('startup "overnight" (prev day full):', s_overnight[:2], 'range=', s_overnight[2])
print('startup prev_session_high/low = overnight =', s_overnight[:2])
print('MATCH raccoon_overnight == startup_overnight?', r_overnight == s_overnight[:2])
print('MATCH raccoon_yesterday == startup_overnight?', r_yesterday == s_overnight[:2])
print('startup first-bar:', s_first[0], 'close=', s_first[4], 'vwap=', s_first[6])
con.close()
PY
```

**Result (actual):**
```
raccoon overnight (same-day <07:00): (25996.5, 25830.5)
raccoon yesterday (prev day full):   (26949.5, 25998.0)
startup "overnight" (prev day full): (26949.5, 25998.0) range= 951.5
startup prev_session_high/low = overnight = (26949.5, 25998.0)
MATCH raccoon_overnight == startup_overnight? False
MATCH raccoon_yesterday == startup_overnight? True
startup first-bar: 2026-11-25 05:00:00 close= 25983.0 vwap= 25983.326171875
```

**Interpretation (measured):** The two scripts DISAGREE on "overnight". `_raccoon_query.py` defines overnight as same-day pre-07:00 (H/L 25996.5/25830.5) and exposes previous calendar day separately as "yesterday" (26949.5/25998.0). `session_startup.py` defines "overnight" as the entire previous calendar day (26949.5/25998.0) and then copies it into `prev_session_high/low` (`session_startup.py:77-79`). Startup's "overnight" equals raccoon's "yesterday", not raccoon's "overnight". First-bar VWAP: startup takes first bar of session_date (`05:00:00`, vwap 25983.326171875); raccoon has no first-bar concept (uses `query_vwap_at`/`query_latest_vwap` for specified times) — value matches when querying same bar, semantics differ. **A session's pre-session block depends on which tool the trader ran.**

### T2 — Hardcoded literals in `_raccoon_query.py` (COUNTED)

**Commands:**
```bash
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
grep -nE '[0-9]{4,}\.[0-9]|2026-[0-9]{2}-[0-9]{2}|[0-9]{2}:[0-9]{2}-[0-9]{2}:[0-9]{2}' _raccoon_query.py | wc -l
grep -nE '[0-9]{4,}\.[0-9]|2026-[0-9]{2}-[0-9]{2}|[0-9]{2}:[0-9]{2}-[0-9]{2}:[0-9]{2}' _raccoon_query.py | head -40
grep -nE 'default="[0-9]+,[0-9]+"|28621|28600' _raccoon_query.py
grep -nE "'[0-9]{2}:[0-9]{2}'|\"[0-9]{2}:[0-9]{2}\"" _raccoon_query.py | head -30
```

**Result (actual):**
- Dispatch-pattern matches (`[0-9]{4,}\.[0-9]|2026-[0-9]{2}-[0-9]{2}|HH:MM-HH:MM`): **20 matches**.
- Hardcoded default price levels: `28621,28600` at line 46 (arg default) and line 15 (doc example) = **2 occurrences / 2 price literals**.
- Hardcoded dates: `2026-08-03` appears 7 times (doc examples lines 6,9,12,15,18,21,24) + `2026-07-27/28/29` appears 3 times (line 334) = **10 date literals**, all in 2026-07/08.
- Hardcoded time-window/range literals in code (beyond doc): `08:00-09:00` (246), `12:50-13:10` (257,258,259), `07:00-15:00` (268), `09:20-10:10` (293,294,295), `11:55-12:40` (298,299,300), `13:25-14:00` (303,304,305), `11:20-11:36` (314,315,316), plus `'11:36'` (320) and hour list `'09:00','10:00','11:00','12:00'` (251) and default `'00:00'` (42) = **~17 time literals in code/defaults** (plus 7 in doc examples).

**Stale-as-of-today (2026-12-07, measured against DB):** DB max date = 2026-11-27; latest NQ close 2026-11-25 05:00:00 = 25983.0. Therefore:
- All **10 date literals** (2026-07-27/28/29, 2026-08-03) are stale (4–5 months old; 2026-08-03 is not in recent DB tail shown and is used as a canned example).
- Both **price levels 28621/28600** are stale by ~2638/2617 pts vs 2026-11-25 close 25983.0 (measured).
- The **analysis-specific time windows** (11:20-11:36 "setup before entry", 09:20-10:10 "massive boost", 11:55-12:40 "structural events", 13:25-14:00 "US Open", 12:50-13:10 "current market") are hardcoded to a past session narrative, not parameterized — functionally stale as defaults.
- The `07:00` overnight boundary and `00:00` default start are semantic constants (not date-stale) but still hardcoded.

**Total hardcoded literals (conservative, by category):** 10 date + 2 price-level + ~24 time/string time-window literals = **~36 hardcoded literals**; **>=29 are stale or session-specific** (all dates, all price levels, all narrative time windows/hour list). Only boundary defaults (`00:00`, possibly `07:00`) are defensibly generic.

### T3 — `TOOL-ISSUES.md` ledger (TABULATED)

**Command:** `wc -l` + full read (164 lines) of `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md`.

**Table:**

| Issue | Title (short) | Status signal | Scoped to scripts S5 wants to delete? | Documents failure of surviving tools? |
|---|---|---|---|---|
| #1 | Free-tier model drops large tool-call args | OPEN (standing workaround) | **Related to `chunk_writer.py`** (workaround/fix names it) | No — runtime/tooling issue, not `_raccoon_query.py`/`session_startup.py` logic |
| #2 | `patch` loop / non-unique old_string | OPEN | No | No |
| #3 | `execute_code` is NOT bash | OPEN | No | No (affects how to run scripts) |
| #4 | System python lacks project deps | OPEN | No | **Yes (operational): affects running both surviving scripts** (`python session_startup.py` fails without venv) |
| #5 | `read_file` dedup trap | OPEN | No | No |
| #6 | Stale path in skill doc | OPEN | No | Indirectly relevant (doc drift) |
| #7 | `chunk_writer.py`: automate chunked writes | OPEN / workaround doc | **YES — directly about `chunk_writer.py` (REMOVE candidate)** | No |
| #10 | `execute_code` empty `code` param dropped | OPEN | No | No |
| #11 | `python3` in bash resolves to WindowsApps stub | OPEN | No | **Yes (operational): affects running both surviving scripts** |

**Counts:** 9 issues total (#1-#7, #10, #11; #8/#9 absent). **0 marked closed** (all read as standing). **2 directly scoped to `chunk_writer.py`** (#7 subject, #1 workaround names it). **0 scoped to `benchmark_subagent.py`**. **2 operationally affect surviving scripts** (#4 venv, #11 WindowsApps stub). **0 document a logic/data failure of `_raccoon_query.py` or `session_startup.py` themselves** (their logic bugs — hardcoded levels/dates, overnight mismatch, f-string SQL — are in P3/T1/T2, not in TOOL-ISSUES).

### T4 — Pattern schema version problem (MEASURED)

**Commands:**
```bash
cd "E:/1TradingApp/TradingTools/miniend"
sed -n '30,65p' "scripts/testing_trading-11_25/template_NQ_EU_patterns.md"   # declared schema
sed -n '67,80p' "scripts/testing_trading-11_25/template_NQ_EU_patterns.md"   # heuristics
# declared count
sed -n '30,65p' "scripts/testing_trading-11_25/template_NQ_EU_patterns.md" | grep -cE "^[A-Z_0-9]+ "
# used unique fields
grep -oE '^\| \*\*[A-Z_0-9]+\*\* \|' "scripts/testing_trading-11_25/template_NQ_EU_patterns.md" | sed 's/| \*\*//;s/\*\* |//' | sort -u | wc -l
# diff
comm -13 /tmp/declared.txt /tmp/used_fields.txt  # used but not declared
comm -23 /tmp/declared.txt /tmp/used_fields.txt  # declared but not used
```

**Result (actual):**
- Declared schema fields: **27**.
- Unique fields used in event tables: **32**.
- Used but NOT declared (6): `PHASE_C_PCT_OF_BUILDUP`, `PHASE_D_NOTES`, `RESISTANCE_MOMENTUM_BARS`, `RESISTANCE_REJECTION_HITS`, `RESISTANCE_ZONE`, `RESOLUTION`.
- Declared but NOT used (1): `CORRELATION_NOTES`.
- Heuristics (5) reference: `PHASE_A_TICKS`, `PHASE_A_AVGVOL`, `PHASE_B_BODY`, `PHASE_B_RANGE` (**name mismatch** — declared name is `PHASE_B_RANGE_RATIO`, not `PHASE_B_RANGE`), `PHASE_B_VOL_RATIO`, `PHASE_C_FALL_PEAK_TO_LOW`, `PHASE_D_RECOVERED_BY_07_30`. They reference no undeclared extra field; they do reference one misnamed field.

**Answer:** The "real" schema is neither 27 nor 32 cleanly — it is a drifted hybrid (27 declared + 6 ad-hoc additions used in events, 1 declared never used, 1 heuristic name mismatch). S5 must reconcile to one canonical field set before extraction; extracting the declared-27 loses 6 fields already in use; extracting used-32 without declaration formalizes drift.

### T5 — 6 standing rules in `template_11_25_session.md`: R-ID mapping (MEASURED)

**Commands:**
```bash
cd "E:/1TradingApp"
grep -n 'Standing rule\|R-[A-Z]*-[0-9]*' "TradingTools/miniend/scripts/testing_trading-11_25/template_11_25_session.md"
grep -n "average down\|flat is a position\|Need to recover\|lower high\|lower low\|three layers\|3 layers\|dots + SMC\|volume-vs-price" "TradingTools/miniend/TradingWorkflow/TradingRuleBook.md" | head -40
grep -n "Never average down\|flat is a position\|Need to recover\|First stop = accept the flip\|3 layers agree" TradingTools/miniend/TradingWorkflow/trading-reference.md TradingTools/miniend/TradingWorkflow/trade-analysis.md
grep -n "MASTER\|↓+HIGH\|don't fade" "TradingTools/miniend/TradingWorkflow/TradingRuleBook.md"
```

**Result (actual):** Template has 6 standing rules at lines 56-61, no R-IDs. Rulebook search found conceptual neighbors but no verbatim/R-ID match for these 6 phrasings:

| # | Standing rule (template:56-61) | R-ID mapping | Evidence |
|---|---|---|---|
| 1 | "Between report windows = **flat is a position**." | **UNMAPPED** (no R-ID found) | No "flat is a position" in rulebook/trading-reference/trade-analysis grep |
| 2 | "**First stop = accept the flip. Never average down.**" | **PARTIAL / UNMAPPED** | "Never average down" not found in rulebook; concept loosely adjacent to R-MGMT-04/R-MISTAKE-02 but no verbatim rule |
| 3 | "**Lower high + lower low = trend, not chop.**" | **PARTIAL** (concept exists) | Rulebook R-LIQ-04/R-ENTRY-02 define trend via lower highs/lows (e.g. :100, :196, :200) but no R-ID named "trend not chop" / no verbatim standing rule |
| 4 | "**3 layers agree (dots + SMC + price) = act.**" | **UNMAPPED** | No "3 layers"/"dots + SMC" in rulebook |
| 5 | "**"Need to recover" = size to zero, re-read.**" | **UNMAPPED** (concept adjacent) | No "Need to recover" phrase; R-MISTAKE-04 covers end-of-session tilt but different phrasing/trigger |
| 6 | "Master table: ↓+HIGH vol = don't fade · ↓+LOW = fade · ↑+HIGH = hold · ↑+LOW = get out." | **UNMAPPED** | No "MASTER"/"don't fade" table in rulebook |

**Conclusion:** 0/6 have a verified R-ID. 1/6 has a conceptual neighbor (rule 3 ~ R-ENTRY-02/R-LIQ-04). 5/6 are unmapped by grep evidence. P2's instruction "6 standing rules die as copies, cited by R-ID" is **blocked by missing R-ID targets** — mapping must be created (or rules explicitly parked as UNMAPPED) before deletion.

### T6 — Field union across templates vs S2/S3 needs (MEASURED)

**Commands:**
```bash
cd "E:/1TradingApp/TradingTools/miniend"
grep -hoE '^\| *\*?[A-Z][A-Za-z /]+' scripts/testing_trading-11_25/template*.md "TradingWorkflow/Feedback/temp-2026-08-02_NQ_Session GenTemplate .md" | sort -u | head -50
grep -n "^|" "scripts/testing_trading-11_25/template_11_25_session.md"
grep -n "^|" "TradingWorkflow/Feedback/temp-2026-08-02_NQ_Session GenTemplate .md" | head -20
grep -n "^|" "TradingWorkflow/Feedback/(-2026-08-03_NQ_template.md" | head -20
```

**Observed union (from templates):** prediction fields (Status/Prediction/rationale/levels/Scenario/Outcome), summary (Trades/Net P&L/Win rate/Avg win-loss), trade analysis cluster (Cluster/n/Net/W/L/Report-supported?), signs-missed tape (Time/Close/Vol/OBV/MFI/Read), lessons, per-trade (Entry/Exit/P&L/MAE/MFE/Duration/Net/Ticks/Exit reason/ETD/Entry Time/Exit Time), scorecard (Prediction/Type/Outcome/P&L Impact), rule tracker (Rule ID/Name/Trigger/Threshold/Cost/Rationale/Promotion criteria + capture table), risk plan (Scenario/Trigger/Action).

**Gaps vs S2/S3/P2-P3 requirements (not present as structured fields in the union):**
- `violations_by_RID` / per-trade rule-violation list (P2 §5 names "violations by R-ID"; 11-25 template has no field). 
- `exit_quality` / `exit_timing_quality` (present in 08-03 template per P3, absent in 11-25). 
- explicit `MAE/MFE` in 11-25 template (P3 §5 field regression; present in 08-02/08-03). 
- `db_derivable` marker per placeholder (raccoon A8 / P2 §5 requires marking). 
- `units` per numeric field (raccoon A8 / P3 §7). 
- `overnight_window` / `prev_session_ref_date` / `vwap_anchor` (T1 delta). 
- `source_lines/source_path` provenance (raccoon A8). 
- pre-session block as a structured DB-sourced record (currently prose/hand-filled). 
- schema version for pattern log (T4).

**Conclusion:** The merge is **not just a merge** — it must invent/standardize: R-ID violation field, exit-quality field, db_derivable+units+provenance markers, and explicit window/anchor semantics for pre-session numbers. Otherwise the merged template inherits 11-25's field regression and the T1 ambiguity.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D1 | Folder collision: `Trading sessons/query-ai-scripts/` (S4 archives `Trading sessons/`, S5 keeps scripts inside) | Move `query-ai-scripts/` as a unit to `D-LIVE-TOOLING`; exclude it from S4 archive rule. (Agrees with raccoon D1.) | Leave scripts in place — S4 folder-level archive then breaks 17 skill refs / live coach path. |
| D2 | Script removal test | Remove only when `.py` callers = 0 **AND** skill references = 0. (Ban A2.) | Call-graph only — would delete `_raccoon_query.py` (0 callers, 17 skill refs). |
| D3 | Overnight/prev-session semantics (T1) | Define two named outputs: `overnight_same_day` (same calendar day, bucket < 07:00:00 UTC, raccoon definition) and `prev_session_day` (previous calendar day full-day H/L, startup's current query). Never copy one into the other; label both. | Keep startup's current behavior (`prev_session_high/low = overnight_high/low` copied from prev-day full range) — silently wrong name, proven mismatch (25996.5/25830.5 vs 26949.5/25998.0 on 2026-11-25). |
| D4 | Hardcoded defaults in `_raccoon_query.py` (T2) | Remove/parameterize session-specific defaults: `--levels` default None (require explicit or derive), remove canned date windows from code paths (or gate behind `--example`), keep only semantic constants (`07:00` boundary) documented. | Leave defaults — returns July 2026 levels (28621/28600, ~2630 pts stale) for Dec 2026 sessions. |
| D5 | 6 standing rules (T5) | Before S5-G4 deletion, map each rule to an existing R-ID or create an explicit `UNMAPPED` parking record in rulebook backlog; template cites R-ID/UNMAPPED id only. | Delete as "copies, cited by R-ID" with no verified R-ID targets — loses 5/6 unmapped rules (grep evidence). |
| D6 | Pattern schema reconciliation (T4) | Declare a canonical v2 schema = 27 declared + 6 used-but-undeclared fields (minus/keep CORRELATION_NOTES intentionally), rename/fix `PHASE_B_RANGE` heuristic reference to declared `PHASE_B_RANGE_RATIO` or add `PHASE_B_RANGE`; version the schema. | Extract declared-27 only — drops 6 fields already present in real event entries. |
| D7 | First-bar VWAP semantics (T1) | Name anchor explicitly (`first_bar_of_session_date` vs `vwap_at_lock_time`); startup keeps first-bar but labels it; raccoon keeps at-time queries. | Assume "first-bar VWAP" means the same thing across tools — semantics differ even when value matches for same bar. |

---

## 8. Risks

- **R0 (load-bearing): folder-level archive kills the coach.** `_raccoon_query.py` (404 lines, 17 skill refs) lives inside `Trading sessons/` which S4 archives. Without S5-G0, the coach loses its DB query tool. (Ban A1/A2 reinforces; T1 shows it's also semantically inconsistent.)
- **R1 (data-integrity): overnight/prev-session semantic mismatch is live now.** On 2026-11-25, startup's "overnight H/L" returns prev-day full range (26949.5/25998.0) while raccoon returns same-day pre-07:00 (25996.5/25830.5) — 952.5 pt high difference. Whichever tool the trader runs produces a different pre-session block. (T1, measured.)
- **R2 (silent staleness): hardcoded defaults.** `_raccoon_query.py` defaults to levels 28621/28600 and embeds 2026-07/08 dates + session-specific windows; on 2026-12-07 these are stale/misleading. (T2.)
- **R3 (schema drift): pattern log cannot be safely extracted.** 27 declared vs 32 used fields; 6 undeclared used, 1 declared unused, heuristic name mismatch (`PHASE_B_RANGE`). Extracting either side alone loses information or formalizes drift. (T4.)
- **R4 (rule loss): 6 standing rules have no verified R-ID home.** "Cite by R-ID" is unexecutable for 5/6 rules by grep evidence; deletion without mapping loses operational rules. (T5.)
- **R5 (template regression): merge can drop fields.** 11-25 template lacks MAE/MFE/Duration/Exit reason present in 08-02/08-03; union still lacks exit-quality/violations-by-R-ID/db_derivable/units/window-anchor semantics. (T6, P3 §5.)

---

## 9. What this version does differently vs P2_S5_FINAL, P3_S5_DATA and raccoon — numbered, naming the ban item each is NOT

Ban list A (NOT re-proposed): A1 folder collision stated, A2 skill-refs removal test, A3 chunk_writer+benchmark dead, A4 EU_session md5=report, A5 08-03 triple S4-owned, A6 SECTION_TEMPLATE not session template, A7 D-LIVE-TOOLING first-class, A8 db_derivable+units as fields.

1. **T1 — Measured overnight/VWAP disagreement (NOT A1/A2).** Ran both scripts' actual SQL against `TradingTools/data/replaydata.duckdb` for 2026-11-25. Proved: raccoon overnight (same-day <07:00) = 25996.5/25830.5; startup "overnight" = prev-day full = 26949.5/25998.0; startup copies prev-day into `prev_session_high/low` (confirms P3 §3 but with live numbers). First-bar VWAP compared (startup 05:00:00 bar, vwap 25983.326171875). Neither P2/P3/raccoon executed this comparison.
2. **T2 — Hardcoded-literal census with staleness check (NOT A3/A8).** Counted 20 dispatch-pattern matches; categorized ~36 hardcoded literals total (10 dates, 2 price levels, ~24 time literals). Verified staleness against DB max date 2026-11-27 and latest close 25983.0: all 10 dates stale, levels stale by ~2630 pts, narrative time windows session-specific. P3 noted some literals; this version counts and dates them.
3. **T3 — TOOL-ISSUES ledger tabulated against S5 disposition (NOT A3).** 9 issues total, 0 closed, 2 directly scoped to `chunk_writer.py` (REMOVE) and 0 to `benchmark_subagent.py`; 2 operationally affect surviving scripts (#4 venv, #11 WindowsApps stub); 0 document logic failures of surviving scripts. Turns the ledger into a G2/G3 checklist.
4. **T4 — Schema drift measured (NOT A8).** Declared 27 vs used 32 fields; 6 used-not-declared, 1 declared-not-used; heuristics reference misnamed `PHASE_B_RANGE` (declared `PHASE_B_RANGE_RATIO`). P2/P3/raccoon said "schema survives" but did not measure the drift; S5-G5 must reconcile before extraction.
5. **T5 — Standing-rule R-ID mapping attempted (NOT A8).** Grepped rulebook/trading-reference/trade-analysis: 0/6 standing rules have verified R-ID, 1/6 conceptual neighbor (lower high/low ~ R-ENTRY-02/R-LIQ-04), 5/6 unmapped. This blocks P2's "die as copies, cited by R-ID" until mappings/parking records exist.
6. **T6 — Template field-union gap against S2/S3 (NOT A4/A6).** Union measured across template files; gaps named: violations-by-R-ID, exit-quality, MAE/MFE regression in 11-25, db_derivable/units/window-anchor/provenance markers. Shows merge is a design task, not copy-paste.
7. **Deltas add explicit semantics fields (NOT A8 re-proposal).** A8 already proposed `db_derivable` and `units`; this adds `overnight_window`, `prev_session_ref_date`, `vwap_anchor`, `schema_version`, `rule_citation`, `default_stale_after` — all motivated by T1/T2/T4/T5 measurements (new failure modes).

---

## REVIEW

DONE: Wrote S5 proposal with 9 sections + REVIEW. Verified T1-T6 (all 6, >=4 required) with commands/DB queries. No files moved, no DB written.

WORK:
- Read 7 required files + ran fingerprint/census.
- T1: ran both overnight/VWAP SQL definitions against replaydata.duckdb for 2026-11-25; confirmed disagreement (25996.5/25830.5 vs 26949.5/25998.0) and startup copies prev-day into prev_session.
- T2: counted hardcoded literals (~36; >=29 stale/session-specific) and verified staleness vs DB max 2026-11-27 / close 25983.0.
- T3: tabulated 9 TOOL-ISSUES entries; 2 chunk_writer-scoped, 2 operationally affecting surviving scripts, 0 logic failures of surviving scripts.
- T4: measured pattern schema drift (27 declared / 32 used / 6 undeclared / 1 unused / PHASE_B_RANGE name mismatch).
- T5: grep-mapped 6 standing rules to rulebook; 0/6 verified R-ID, 5/6 unmapped.
- T6: measured template field union and named gaps vs S2/S3 requirements.

FILES:
- `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S5/tinsel-alpha/S5_TEMPLATES_v2.md`

VERIFIED:
- Fingerprint: `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts" && wc -l *.py` → 404/138/223/277/1042 total.
- T1 grep: `grep -n 'overnight\|prev_session\|yesterday' _raccoon_query.py session_startup.py | head -30` → confirms startup :77-79 copies prev_session=overnight (prev day) and raccoon has separate same-day<07:00 overnight + yesterday.
- T1 DB: python duckdb query (read_only, TradingTools/data/replaydata.duckdb) for 2026-11-25/2026-11-24 → raccoon overnight (25996.5,25830.5), raccoon yesterday/startup overnight (26949.5,25998.0), startup first-bar 2026-11-25 05:00:00 vwap 25983.326171875.
- T2: dispatch-pattern grep count = 20; levels grep shows 28621,28600 at :15/:46; time-literal grep shows 00:00 default + 12:50/13:10/09:20/10:10/11:55/12:40/13:25/14:00/11:20/11:36/11:36 + hour list.
- T3: `TOOL-ISSUES.md` read in full (164 lines) — 9 issues #1-7,#10,#11, no closed markers.
- T4: schema sed/grep counts → 27 declared, 32 used; used-not-declared = PHASE_C_PCT_OF_BUILDUP,PHASE_D_NOTES,RESISTANCE_MOMENTUM_BARS,RESISTANCE_REJECTION_HITS,RESISTANCE_ZONE,RESOLUTION; declared-not-used = CORRELATION_NOTES; heuristics show PHASE_B_RANGE name mismatch.
- T5: `grep -n "average down|flat is a position|Need to recover|..." TradingRuleBook.md/trading-reference.md/trade-analysis.md` → no R-ID/verbatim matches for 5/6; lower-high/lower-low concept present in R-LIQ-04/R-ENTRY-02.
- T6: template header greps on template_11_25_session.md, temp-2026-08-02_NQ_Session GenTemplate .md, (-2026-08-03_NQ_template.md show field union and MAE/MFE/exit-quality/violation gaps.

UNCERTAIN:
- raccoon-coach SKILL.md path on this box not found (`C:/Users/cosmin/.hermes/skills/raccoon-coach/SKILL.md` missing), so skill-ref count 17 is carried from raccoon M2 (ban A2) rather than re-counted locally.
- `session_startup.py` "first bar of session_date" semantics (05:00:00 on 2026-11-25) may depend on data start; I did not confirm intended session-open definition beyond the query.
- I did not run session_startup.py end-to-end (only reproduced its SQL) because running the script may write files; plan-only constraint.
- T6 "S2/S3 required fields" diff is based on P2/P3 statements (no S2/S3 full docs in allowed set) — treated as requirements stated by P2/P3.

NEXT:
- Human/coordinator reviews T1 disagreement and picks D3 naming (overnight_same_day vs prev_session_day) before S5-G3.
- Before S5-G4, create R-ID mappings or UNMAPPED parking records for the 5 unmapped standing rules (T5/D5).
- Reconcile pattern schema to canonical v2 (T4/D6) before extracting to D-SESSION-TEMPLATE.
