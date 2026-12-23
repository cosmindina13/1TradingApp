# S2-15 awaiting_on split — read-only census

Date: 2026-12-19 (UTC)
Scope: `TradingTools v2/miniend/` + `TradingTools v2/docs/`, `*.md` only
Method: `grep -rn "awaiting_on\|AWAITING\|awaiting"` (case-sensitive). A case-insensitive
re-sweep returned no additional lines, so the set below is complete.
No files were edited, deleted, or touched outside this new file. No `.duckdb` access.

## 1. Template spec (quoted)

File: `TradingTools v2/miniend/trading_sessions/session_template.md`, lines 45-70
(section "## 4. Predictions", lines 55-70):

```
- Columns: `prediction_id`, `recorded_at`, `premise`, `premise_fact_ref`, `premise_refuted`, `resolved_at`, `status`, `awaiting_on`
- Field markers: prediction_id: trade_source=trader_authored, units=date, db_derivable=yes
  - recorded_at: trade_source=trader_authored, units=date, db_derivable=yes
  - premise: trade_source=trader_authored, units=text, db_derivable=no
  - premise_fact_ref: trade_source=trader_authored, units=none, db_derivable=no
  - premise_refuted: trade_source=trader_authored, units=none, db_derivable=no
  - resolved_at: trade_source=trader_authored, units=date, db_derivable=yes
  - status: trade_source=trader_authored, units=none, db_derivable=no
  - awaiting_on: trade_source=trader_authored, units=none, db_derivable=no
- `status` is derived from the two immutable timestamps: `pending | observing | committed | recorded | resolved`
- `awaiting_on` (actor + deadline) must be set whenever the body names an addressee and a clock (N6)
```

Relevant spec lines: 60 (column list), 67 (status field marker), 68 (awaiting_on field
marker), 69 (status derivation), 70 (awaiting_on N6 rule).

## 2. All matches

| file | line | what it says about awaiting_on |
|---|---|---|
| miniend/trading_sessions/session_template.md | 60 | SPEC — `awaiting_on` in the Predictions column list |
| miniend/trading_sessions/session_template.md | 68 | SPEC — field marker: `awaiting_on: trade_source=trader_authored, units=none, db_derivable=no` |
| miniend/trading_sessions/session_template.md | 70 | SPEC — "`awaiting_on` (actor + deadline) must be set whenever the body names an addressee and a clock (N6)" |
| miniend/docs/areas/rules-data.md | 5 | DATA — prose "awaiting": "Currently empty shells awaiting the rules re-organisation" (not the field) |
| miniend/docs/rules/report-format.md | 115 | DATA — prose "awaiting": "is PROPOSED, awaiting owner" (not the field) |
| miniend/rules/plans/PLAN-v1-draft.md | 3 | DATA — prose "awaiting": "DRAFT — awaiting your verification before committing to build" (not the field) |
| docs/p3_3.md | 87 | DOCS — `awaiting_on` listed in the Predictions block column mapping (row 4) |
| docs/preserved/BUILD_LOG.md | 318 | DOCS — prose "awaiting": "desired features awaiting owner Qs" (not the field) |

## 3. Counts

- N spec mentions (template lines referencing `awaiting_on`): 3 (lines 60, 68, 70)
- M data rows (any .md under miniend/ that is NOT the template, matching the pattern): 3
  - of which 0 reference the `awaiting_on` field; all 3 are prose uses of the word "awaiting"
  - (for completeness: 2 matches also exist under docs/ — p3_3.md:87 references the
    field, BUILD_LOG.md:318 is prose — excluded from M per the brief's scope)

Verdict: data rows: 3 (gate needs 0)
