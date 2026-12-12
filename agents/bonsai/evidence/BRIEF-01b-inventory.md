# BRIEF 01b — trading-file inventory, INCREMENTAL (plotting only)

Rewrite of BRIEF-01 after the 2026-12-04 run burned 17 turns and wrote nothing.
**The rule that fixes it: WRITE FIRST, APPEND AS YOU GO. Never hold findings in your head.**

## Read first (2 files only, do not read anything else)
1. `E:\1TradingApp\TradingTools v2\Instruction_short_term.md`
2. `E:\1TradingApp\TradingTools v2\MIGRATION_PLAN.md` (style: measured tables, no guesses)

## Step 1 — WRITE THE FILE IMMEDIATELY (before any scanning)
Create `E:\1TradingApp\TradingTools v2\_plan\01_INVENTORY.md` containing only:

```
# Trading-file inventory (measured YYYY-MM-DD)

| path | files | MB | class | note |
|---|---|---|---|---|
```

Nothing else. This is your checkpoint — every later step appends to it.

## Step 2 — one scan at a time, appending after EACH
For each path below, run **one** command, then **append one table row**, then move on.
`class` is one of: GUIDANCE | DOCUMENTATION | REPORT | SCRIPT | DATA | TEMPLATE | UNKNOWN.

1. `TradingTools/miniend/TradingWorkflow`
2. `TradingTools/miniend/scripts/testing_trading-11_25`
3. `TradingTools/miniend/scripts/testing_trading-11_24`
4. `TradingTools/docs`
5. `TradingTools/data` (names + sizes ONLY, no queries)
6. `E:\1TradingApp\.hermes\skills` — trading skills only (`daily-events`, `raccoon-coach`, `miniend`)

Use exactly this pattern per path (one call each, never read files):

```bash
p="<path>"; printf "%s | %s files | %s MB\n" "$p" \
  "$(find "$p" -type f 2>/dev/null | wc -l)" \
  "$(du -sm "$p" 2>/dev/null | cut -f1)"
```

## Step 3 — only if turns remain
Append a `## Flags` section: up to 3 duplicates, 3 orphan-looking files, and the count of
identity-less files in the `testing_trading-*` folders (no header/owner). Counts must come from
`grep -L` / `head -3`, not from reading whole files.

## Step 4 — close the file
End with:

```
## MEASURED
<paste every command you ran and its raw output>
```

## Hard rules
- **Append after every scan. Never batch findings across turns.**
- Never read a whole file; never `cat`; never open `.duckdb`, `.db`, `NinjaTrader Data`, `.venv`.
- Never run a project-wide `find` — only the six paths above.
- Do not modify, move, rename or delete anything else.

## Acceptance (state in your final message)
- absolute path written
- number of table rows
- `WROTE: OK`, or `PARTIAL: <what is missing>` if you ran out of turns
