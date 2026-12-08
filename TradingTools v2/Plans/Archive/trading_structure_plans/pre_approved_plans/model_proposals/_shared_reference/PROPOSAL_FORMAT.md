# Proposal Format — section order + low-context data access

> **Read this before writing your proposal.** It is short on purpose. Two things: what shape your file takes, and how to get numbers out of the DB when you are not a big model.

---

## 1. Proposal file shape

```
# <Model> S2 Proposal — <SECTION NAME> v2

> Author / Date / Section / Basis / Rule (plans only, no writes)

## 1. The 8 sections — name, contents, stays-out        (grounded per file, not asserted)
## 2. What the prototypes add/change                     (keep, don't redo)
## 3. What dies — content / files / data-quality         (3 sub-tables)
## 4. Migration order with gates                          (numbered, each with a gate)
## 5. Field dictionary                                    (the deliverable downstream consumes)
## 6. Measurements                                        (each with the exact command run)
## 7. Open decisions + your recommendation                (with the rejected alternative)
## 8. Risks                                               (one load-bearing + second-order)
## 9. What this version does differently                  (numbered, vs each prior plan)
## REVIEW                                                 (see §4 below)
```

**Re-proposing an item already covered by a prior proposal is a FAILURE, not a credit.** §9 must name the prior plan and say what is new.

---

## 2. Low-context data access — DuckDB without writing pandas

If you are a small model, do not write analysis code you cannot debug. Use the CLI's built-in CSV reader instead — one line, no imports:

```bash
duckdb -c "
SELECT 'NinjaTrader Grid $f' AS src, count(*) AS rows
FROM read_csv('TradingTools/miniend/scripts/testing_trading-11_25/*.csv',
              header=true, delim=',', quote='\"', all_varchar=true)
GROUP BY 1;
"
```

**The `duckdb` CLI is NOT installed on this box** — `duckdb -c` fails with `command not found`. Use the Hermes venv's Python module instead, always `read_only=True`:

```bash
"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "
import duckdb
con = duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True)
print(con.execute('''SELECT instrument, max(bucket), count(*) FROM bars_1min GROUP BY 1''').fetchall())
print(con.execute('''SELECT count(*) FROM read_csv_auto('TradingTools/miniend/scripts/testing_trading-11_25/*.csv')''').fetchall())
"
```

**There are two `replaydata.duckdb` files and they are not equal** — `E:/1TradingApp/data/replaydata.duckdb` has **0 user tables**, `E:/1TradingApp/TradingTools/data/replaydata.duckdb` has **18 objects**. Query the `TradingTools/data/` copy for bar data; check which one you opened before trusting an empty result.

Rules that matter for **these specific CSVs** (measured, so you don't have to discover them):

- Money is **`$`-prefixed with comma thousands**, and **negatives are `($625.16)`** — parentheses, not a minus sign. Strip `$` and `,`, then map `(x)` → `-x`.
- Trailing empty column — the header ends with a comma. Read with `all_varchar=true` and drop the empty last field.
- `Profit` **excludes** commission. `net = ticks × 5`, `Profit = net − 5.16`.
- `Trade number` **restarts at 1 per export file** — it is not a session-global ID.
- Timestamps are US-locale `M/D/YYYY h:mm:ss AM/PM` with **no timezone**. The reports are UTC; do not convert to ET.

### For markdown prototypes — grep, don't read

```bash
# every structural difference in one line per file
for f in "TradingTools/miniend/scripts/testing_trading-11_2"*/*.md; do echo "== $f"; grep -n '^## ' "$f"; done

# the trade-table schema of each file (catches drift)
grep -h -m1 '^| #' "TradingTools/miniend/scripts/testing_trading-11_2"*/*.md

# how much unresolved scaffold exists
grep -c '___' "TradingTools/miniend/scripts/testing_trading-11_2"*/*.md
```

### Verify before you claim

Write the command **and** its output next to any number in your proposal:

```
M4 — stop/target filled at entry:
  $ grep -c '\-\-\- Stop:' ... ; manual count of `- Stop:.*[0-9]`
  result: 1 of 13
```

A number with no command beside it will be treated as inherited, not measured.

---

## 3. Budget discipline

- **Spend turns thinking, not reading.** `BRIEF_S2.md` names the 6 files that matter; the other ~34 are redundant.
- If two files share an H2 heading list, you have read enough of that group.
- If a file is over 200 lines and you only need its shape, `grep -n '^## '` it.
- Never read a CSV in full. `head -2` gives the header; the field list is already known.

---

## 4. REVIEW block — mandatory last section

```
REVIEW
DONE: | PARTIAL: | BLOCKED:
WORK:      <what you actually produced>
DEFERRED:  <what you deliberately left, and why>
FILES:     <paths written>
VERIFIED:  <each claim + the command that proved it>
UNCERTAIN: <what you are guessing at>
NEXT:      <the next concrete step>
```
