# CHANGELOG schema — rulebook-v1.md (S3-G5 edit discipline)

**Applies to:** every `### R-` record in `miniend/rules/rulebook-v1.md` (31 records at G3/G5).
**Schema file:** `miniend/rules/CHANGELOG-schema.md` (this file) · **Ledger:** `miniend/rules/CHANGELOG-v1.md`.
**Status:** SCHEMA FROZEN before the first record edit (S3-D12 / gate S3-G5).

## 1. Rule of record

Every edit to a rule record appends **one line** to the ledger `CHANGELOG-v1.md`:

```
| rule_id | field | old | new | reason | date_utc | author |
```

- The ledger is **append-only**. Never rewrite, reorder or delete a line. A later correction is a
  NEW line. No line is edited after it is written.
- Every line is a **markdown table row**: `|`-separated, 7 cells, in the order above.
- A schema or file-level change that touches all records is recorded **once**, with `rule_id = ALL`
  (or `FILE` when it is not a record field), never as 31 hand-copied rows.
- The ledger lives beside the schema in `miniend/rules/`; the schema is the contract, the ledger
  is the evidence.

## 2. Field dictionary

| column | meaning | allowed values / format |
|---|---|---|
| `rule_id` | the record the edit lands on | `R-*` (the `### R-` heading id) · `ALL` (record-wide) · `FILE` (not a record field) |
| `field` | the field edited | a `**Field:**` name as it appears in the record (`Owner`, `Vintage`, `Status`, `Origin`, `Lifecycle`, `Precedence`, `redirect_to`, `Trigger Conditions`, …) · `schema` for a gate shape change |
| `old` | value before the edit | verbatim old value, or `—` when the field did not exist |
| `new` | value after the edit | verbatim new value |
| `reason` | why the edit was made | one short clause; names the gate/decision when one exists (`G3 schema rename`, `G5 edit discipline`, `S3-D12`) |
| `date_utc` | when the edit was made | `YYYY-MM-DD` (UTC). Today's date for the edit, never the rule's origin date |
| `author` | who made the edit | a role or agent id (`coordinator`, `worker:s3-g5`, …); a person/agent name is NEVER invented for a historical rule origin |

**Honesty rule.** `old` = `—` or `UNKNOWN` is a fact, not a gap. Backfilled values the source does
not give are written `UNKNOWN` in the record and are not guessed, and are not changed by this
schema. The changelog row records the edit; it never assigns a fabricated origin or date.

## 3. What must be logged

- any edit to a record's field value (including a semantic wording change),
- any field added to or removed from a record,
- any change to the schema shape (logged once, `rule_id = ALL`/`FILE`).

Not logged: a derived/projection rebuild (card, index) that does not change a record.

## 4. First entry (already happened, recorded here retroactively)

| rule_id | field | old | new | reason | date_utc | author |
|---|---|---|---|---|---|---|
| ALL | schema | Characteristics | Trigger Conditions | G3 schema rename (G3 gate) | 2026-12-19 | coordinator |

The G3 gate is the first edit this ledger covers; G3 ran before this schema file existed, so this
row is **retroactive** and says so:
`- G3 ran before this schema existed; the row is written now to satisfy "changelog schema before
first edit" going forward (S3-D12), not to claim the schema predated G3.
- G3 also added Status / Precedence / Origin / Lifecycle / redirect_to to all 31 records, demoted
  the SQL block to `query_intent`, and made Visual optional; those are one edit class, represented
  by the single `schema` row above.`

## 5. Gate check

- ledger exists and every row has **7 cells** (split on `|` — `head -1` is the header, `tail +2` are rows),
- `grep -c '^| ' CHANGELOG-v1.md` ≥ 2 (header + at least one row),
- `grep -c '^\*\*Owner' miniend/rules/rulebook-v1.md` and `^\*\*Vintage` are each 31.
