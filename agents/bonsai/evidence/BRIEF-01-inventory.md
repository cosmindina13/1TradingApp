# BRIEF 01 — trading-file inventory (plotting only)

You are the worker. Build a measured map of every trading-related file group in this project.
**This is PLOTTING ONLY. Do not move, rename, delete or reorganise anything.**

## Read first (in this order, absolute paths)
1. `E:\1TradingApp\TradingTools v2\Instruction_short_term.md` — the goal and scope.
2. `E:\1TradingApp\TradingTools v2\MIGRATION_PLAN.md` — the existing v2 plan; match its style
   (measured tables, no guesses, every number from a command).
3. `E:\1TradingApp\TradingTools v2\TRADING_SESSION_SKILLS.md` — known trading skills + reading list.

## Do
1. Inventory every **trading-related** file group — not just the obvious ones. Search at least:
   - `TradingTools\miniend\TradingWorkflow` (old feedback/reports/guidelines)
   - `TradingTools\miniend\scripts\testing_trading-11_25`
   - `TradingTools\miniend\scripts\testing_trading-11_24`
   - `TradingTools\docs`, `TradingTools\data` (names + sizes only)
   - `E:\1TradingApp\.hermes\skills` (trading skills only)
   - anywhere else trading material hides (search filenames for `trade`, `trading`, `session`, `NQ`, `rulebook`)
2. For each group record: **path · file count · total MB · classification**.
   Classification must be one of: `GUIDANCE`, `DOCUMENTATION`, `REPORT`, `SCRIPT`, `DATA`,
   `TEMPLATE`, `UNKNOWN`.
3. Flag explicitly:
   - **duplicates** — same content living under two paths
   - **orphans** — files nothing references
   - **identity-less files** — no header/purpose/owner (the plan says the `testing_trading-*`
     folders have these). Give a count and 3 examples, not a full list.

## Write only this file
`E:\1TradingApp\TradingTools v2\_plan\01_INVENTORY.md`

Nothing else may be created, edited, moved or deleted. Create the `_plan` directory if missing.

## Never
- Never open `E:\1TradingApp\NinjaTrader Data`, `.venv`, `node_modules`, `.git`.
- Never query the DuckDB/SQLite files — names and sizes only for this task.
- Never estimate a count. Run the command and use its number.

## Acceptance (report this in your final message)
- `_plan\01_INVENTORY.md` exists.
- It contains one table row per group with all 4 fields.
- It ends with a `## MEASURED` section listing the exact commands you ran and their counts.
- State the number of rows in the table.

## Scope
Read-only, except creating `TradingTools v2\_plan\01_INVENTORY.md`.
