# BRIEF 00 — SMOKE TEST (tiny, do exactly this)

Do exactly three commands, then write one file. **Nothing else. Do not read any other file.**

## Commands (run each and keep the raw output)
1. `echo SMOKE_OK`
2. `date -u "+%Y-%m-%dT%H:%M:%SZ"`
3. `find "E:/1TradingApp/TradingTools v2" -type f | wc -l`

## Write exactly this file
`E:\1TradingApp\TradingTools v2\_plan\00_SMOKE.md`

Content = exactly these three lines, nothing above or below, no code fences:

```
echo: SMOKE_OK
utc: <the timestamp from command 2>
files: <the count from command 3>
```

## Acceptance (state these in your final message, verbatim)
- the raw output of all three commands
- the absolute path you wrote
- `WROTE: OK` or `WROTE: FAILED`

## Scope
Create only `TradingTools v2\_plan\00_SMOKE.md`. Do not edit, move or delete anything else.
Do not open `NinjaTrader Data`, `.venv`, `.git` or any database.
