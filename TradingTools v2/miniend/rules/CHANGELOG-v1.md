# CHANGELOG — rulebook-v1.md

**Schema:** `miniend/rules/CHANGELOG-schema.md` (v1, frozen before the first record edit).
**Ledger:** append-only. One row per edit; never rewrite or delete a row.

`| rule_id | field | old | new | reason | date_utc | author |`

| rule_id | field | old | new | reason | date_utc | author |
|---|---|---|---|---|---|---|
| ALL | schema | Characteristics | Trigger Conditions | G3 schema rename — first edit class (G3 gate; retroactive row, G3 ran before this ledger existed) | 2026-12-19 | coordinator |
| ALL | Owner | — | UNKNOWN (backfilled) | G5 edit discipline: 31/31 records get an owner; source gives no owner → UNKNOWN, never guessed | 2026-12-19 | worker:s3-g5 |
| ALL | Vintage | — | UNKNOWN (backfilled) | G5 edit discipline: 31/31 records get a vintage; only file-level stamps exist (created 2026-07-28, last_audited 2026-09-02), no per-rule stamp → UNKNOWN, never guessed | 2026-12-19 | worker:s3-g5 |

## Notes

- **G3 is the first edit class covered by this ledger.** G3 ran before `CHANGELOG-schema.md` existed;
  the first row is written **retroactively** to record that the schema change happened and that
  the schema is the contract from G5 onward. It does not claim the schema predated G3.
  G3 also added `Status` / `Precedence` / `Origin` / `Lifecycle` / `redirect_to` to all 31 records,
  demoted the SQL block to `query_intent`, and made `Visual` optional — one edit class, one row.
- **M18 (OBV-MFI-05) is NOT recorded here as a rulebook edit.** The contradiction is in
  `data/raw/TradingWorkflow/OBV_MFI_RuleBook.md:40` (`(needs example)`) vs `:66` (EX-2 `held`).
  Reading both: the `:66` "held" refers to "flat OBV + price at resistance = distribution", which is
  NOT the OBV-MFI-05 hypothesis (OBV flat **while price falls** → weak drop → fade); EX-2 is a
  resistance-peak reversal where price **fell after** the stall, so it is not a test of OBV-MFI-05's
  trigger. The ledger entry is left as-is: the marker at `:40` stands as the true evidence status
  for the OBV-MFI-05 hypothesis until a matching example is recorded. No rule text was deleted.
- Owner/vintage backfill is deliberately `UNKNOWN` for all 31 records: the source
  (`TradingRuleBook.md`) carries no per-rule owner, no `author:` field, and only the two
  file-level stamps (`created 2026-07-28` at EOF, `last_audited: 2026-09-02` in frontmatter).
  A name or per-rule date here would be invented.
