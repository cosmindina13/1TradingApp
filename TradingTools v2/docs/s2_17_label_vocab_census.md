# S2-17 — Closed Label Vocabulary Census (N9)

Scope: `TradingTools v2` only. Read-only census. This file is the sole artifact
written by this task; the rulebook, catalogue, and all scripts are untouched.

## 1. Live headings and the 5 ids outside the live set

`live headings: 31`

Confirmed independently: `grep -c '^### R-' miniend/rules/rulebook-v1.md` = **31**
live `### R-...` headings. The generated index (`miniend/rules/rulebook-index-v1.md`)
carries exactly those 31 rows in its rule table (tombstones excluded).

The following 5 ids appear in `miniend/` (and elsewhere in the tree) but are **not**
among those 31 live headings. File/line locations taken from a single grep command:

```
grep -rn -e R-EXIT-01 -e R-MGMT-07 -e R-TEMP-01 -e R-TEMP-02 -e R-TEMP-03 \
  miniend/ docs/ scripts/
```

- **R-EXIT-01**
  - `miniend/rules/rulebook-index-v1.md:46` (retired table)
  - `miniend/trading_sessions/session_template.md:71` (N9 rule text — see §4)
  - `docs/p3_3.md:55,62,69,138,140,141`
  - `scripts/pipeline/testing_trading-11_25/template_NQ_EU_session.md:161`
  - `scripts/pipeline/testing_trading-11_26/template_NQ_EU_session.md:161`
  - `scripts/skills-canon/rule-namespace.json:197,519`
- **R-MGMT-07**
  - `miniend/rules/rulebook-index-v1.md:47` (retired table)
  - `docs/p3_3.md:38,53,62,140`
  - `scripts/skills-canon/rule-namespace.json:358,374,526`
- **R-TEMP-01**
  - `miniend/rules/CATALOGUE-3cat-v1.csv:34`
  - `miniend/rules/feedback-legacy-sessions.md:122,158`
  - `docs/p3_3.md:56,62,69,138`
  - `scripts/skills-canon/rule-namespace.json:476,530`
- **R-TEMP-02**
  - `miniend/rules/CATALOGUE-3cat-v1.csv:35`
  - `miniend/rules/feedback-legacy-sessions.md:131,158`
  - `miniend/rules/INSTANCE-TABLE-v1.csv:51`
  - `miniend/rules/LESSON-TEXT-2026-11-26.csv:51`
  - `miniend/rules/LESSONS-FEEDBACK-LIST-v1.md:48`
  - `miniend/trading_sessions/2026-11-26/lessons_sheets.md:593`
  - `docs/p3_3.md:57,62,138`
  - `scripts/skills-canon/rule-namespace.json:490`
- **R-TEMP-03**
  - `miniend/rules/CATALOGUE-3cat-v1.csv:36`
  - `miniend/rules/feedback-legacy-sessions.md:140,158`
  - `docs/p3_3.md:58,62,138`
  - `scripts/skills-canon/rule-namespace.json:502`

Note: the same 5 ids also match inside binary `.db` files
(`miniend/processed/reconciliation/*/test_perf.db`) — these are data blobs, not
source citations, and are excluded from the citation list above.

## 2. Disposition table

Source: `miniend/rules/rulebook-index-v1.md` retired table (lines 41–50) and
`docs/p3_3.md` (lines 51–58). Both sources agree on every id below.

| id       | live? | disposition      |
|----------|-------|-----------------|
| R-EXIT-01   | No    | TOMBSTONED      |
| R-MGMT-07   | No    | RETIRED         |
| R-TEMP-01   | No    | DEAD            |
| R-TEMP-02   | No    | DEAD            |
| R-TEMP-03   | No    | DEAD            |

(For reference, `R-DIR-01` is the one id in the corpus with the remaining
`NEVER-MINTED` disposition, but it is not among the 5 ids that appear in
`miniend/` and is therefore out of scope for this census.)

## 3. Closed-vocabulary veto

closed-vocabulary veto: NOT ENFORCED — violation_detector.py:150 validates against CATALOGUE-3cat-v1.csv (35 ids incl. 3 DEAD + R-MGMT-09), not against the 31 live rulebook headings.

Note: the catalogue's 35 rule ids are the R-* rule-id set (31 live + R-MGMT-09 +
R-TEMP-01/02/03). The CSV file itself holds 58 logical rows; the other 23 are
non-rule ids (OBV-MFI-01..10 and U*-* unified tags), which the detector's rule-id
check does not treat as live rules.

## 4. Tombstone mentions

tombstone mentions: session_template.md:71 mentions R-EXIT-01 / R-MGMT-07 in the N9 rule text (not a citation).

Exact line (`miniend/trading_sessions/session_template.md:71`):
`- Refs accept only S3-locked IDs; `R-EXIT-01` is tombstoned, `R-MGMT-07` is held (N9)`

This is the N9 rule text stating that references accept only S3-locked ids; it
names the two dead ids to exclude them. It is a descriptive mention within the
rule text, not a citation of a live rule.
