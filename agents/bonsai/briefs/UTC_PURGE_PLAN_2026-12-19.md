# STRUCTURED PLAN — UTC-ONLY PURGE (owner order, 2026-12-19)

Owner order: **UTC is the only allowed timezone in `TradingTools v2`.** Every non-UTC
timezone literal (ET, EST, EDT, Eastern Time, America/New_York, "20:30 ET") must either
become UTC or be deleted. No timezone conversion tables, no "formerly 20:30 ET", no
record of the old value. The owner said: "UTC or DEAD and FORGOTTEN."

**No time-related question is to be asked of the owner. The owner explicitly does not
care about time issues. Pick the conversion, apply it, done.**

## Conversion (single authoritative line - use it everywhere)
ET is UTC-4 (EDT). Evidence in-repo: `data/raw/TradingWorkflow/Feedback/2026-07-27_Session_Live_0815.md:117`
says `12:00 UTC = US Pre-market / 08:00 ET` → 12 − 8 = 4.
**`20:30 ET` → `00:30 UTC`** (next calendar day). No other offset is allowed.

## Scope fence
EDIT: `TradingTools v2/miniend/rules/` (rulebook-v1.md, rulebook-index-v1.md, CATALOGUE-3cat-v1.md,
CATALOGUE-3cat-v1.csv, plans/LOOP-DECISIONS.md, plans/PLAN.md, plans/PLAN-v1-draft.md,
random_notes.md), `TradingTools v2/data/raw/TradingWorkflow/` (TradingRuleBook.md,
TradingRuleBook-index.md, trading-reference.md), `TradingTools v2/etl/config.py` line 79,
`TradingTools v2/etl/trades_report/PLAN.md`, `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S3_FINAL.md`,
`TradingTools v2/scripts/pipeline/docs/AI_IMPROVEMENTS_FIT.md`.

DO NOT TOUCH: `Plans/Archive/`, `docs/preserved/`, `docs/archive/`, `.retired/`, `tests/`,
`data/raw/TradingWorkflow/Feedback/*` (3 dailies), `data/raw/sessions-11_26/*`,
`testing_trading*/*`, `scribe*`, `rule-namespace.json`, `raw_pointer_scan.json`,
`Daily_Events_UTC.md` "No ET" law sentences, "never convert to ET" law lines,
`S1_FINAL.md` (`ET` there is a path-token rule, not a time).

## Work breakdown (5 tasks, disjoint file sets)

- **T1 — rulebook + index** (LIVE priority): `rulebook-v1.md` R-MISTAKE-04 block (lines ~556–584):
  every `20:30 ET` → `00:30 UTC`; `20:30` alone → `00:30`; SQL comment
  `-- Trades after 20:30 ET: filter entry_time > '20:30:00'` → `-- Trades after 00:30 UTC:
  filter entry_time > '00:30:00'`, query `entry_time > '20:30:00'` → `entry_time > '00:30:00'`;
  Analysis Integration quote: remove `20:30 ET`. Do NOT change rule ID, title, tags, section,
  cross-refs, or any other rule.
  `rulebook-index-v1.md` lines 75 and 96 → `— After 00:30 UTC?` / `— Trades after 00:30 UTC?`.
  Leave every other line byte-identical.
- **T2 — catalogue + plans ledger**: `CATALOGUE-3cat-v1.md` line ~127 (rewrite note: rule now
  reads `>00:30 UTC`, flag resolved); `CATALOGUE-3cat-v1.csv` R-MISTAKE-04 row
  `(rulebook:>20:30ET - UTC literal check)` → `(rulebook:>00:30 UTC)` keep column count;
  `plans/LOOP-DECISIONS.md` D1 row: Stamped answer = `00:30 UTC (owner, 2026-12-19; ET=UTC-4/EDT)`,
  By = `owner`, remove `20:30 ET` / `01:30 UTC` / `et_literal_20:30_et` from the row;
  `plans/PLAN.md` (§12.1 heading + bullets ~473–479, lines ~287, ~454, ~510) → `>00:30 UTC`,
  note D1 CLOSED 2026-12-19; `PLAN-v1-draft.md` line ~229 → `>00:30 UTC`, flag resolved;
  `random_notes.md` line ~55 → `D1 (R-MISTAKE-04 — CLOSED: 00:30 UTC, owner 2026-12-19)`.
- **T3 — raw v1 copies**: `TradingRuleBook.md` same R-MISTAKE-04 edits as T1 (all 7 hits),
  plus lines ~903–904 strip the ET half (keep the UTC clock column `12:00`, `12:30`);
  `TradingRuleBook-index.md` lines 71, 92 → `00:30 UTC`; `trading-reference.md` lines 28, 127
  → `00:30 UTC` (line 28 is the end-of-session rule; change the threshold only).
- **T4 — config + small docs**: `etl/config.py` line 79 `SESSION_TZ = "America/New_York"` →
  `SESSION_TZ = "UTC"`; `etl/trades_report/PLAN.md` line 29 → `after 00:30 UTC`;
  `S3_FINAL.md` lines ~93, 155, 182, 216 → "resolved 2026-12-19: converted to UTC, ET=UTC-4
  (EDT), 20:30 ET -> 00:30 UTC", remove literal `20:30 ET` from prose;
  `AI_IMPROVEMENTS_FIT.md` line ~346 `time_basis: "ET"` → `time_basis: "UTC"`.
- **T5 — verification (read-only, independent)**: grep every edited file for
  `\b(ET|EST|EDT)\b|Eastern|America/New_York|20:30` → `00:30 UTC` must be the only value,
  hit count 0 (except the "never convert to ET" law lines, which are NOT in the edit list);
  repo-wide census over the same scope excluding the DO-NOT-TOUCH set; `python -m py_compile
  TradingTools v2/etl/config.py`; report any remaining hit file-by-file.

## Worker assignment (supervisor: BONSAI FIRST)
- `bonsai` (local 27B, xhigh reasoning, ALWAYS FREE, no quota) → T1 (rulebook, highest-value
  exact edit) and T3 (raw copies). It is fast and the edits are line-precise.
- `deepseek` (free-tier) → T2 (plans ledger, multi-file consistency judgement).
- `mimo` (free-tier) → T4 (config + small docs, mechanical).
- `bonsai` or `deepseek` → T5 (verification grep + py_compile).
If Bonsai fails a subtask, re-delegate that subtask to `deepseek` or `mimo` with the exact
correction. One worker per subtask. Workers: ~20 steps each.

## Verification gate (the supervisor must run this itself and report the output)
```
grep -nE '\b(ET|EST|EDT)\b|Eastern|America/New_York|20:30' <each edited file>   -> must be 0 hits
python -c "import py_compile; py_compile.compile('TradingTools v2/etl/config.py', doraise=True)"
```
Report: FILES EDITED (with per-file replacement count), CONVERSION USED (`00:30 UTC`, ET=UTC-4/EDT),
VERIFY (command + hit count, must be 0 on edited set), EXCLUDED/STILL ET (owner-excluded list + count),
UNCERTAIN (any ambiguous line, or `none`).
