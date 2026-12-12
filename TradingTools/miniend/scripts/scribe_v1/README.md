# Scribe v1 — Bonsai note clerk for NQ practice sessions

**Status: OFFICIAL v1.** Stable home — do not move these files between session folders.

```
TradingTools/miniend/scripts/scribe_v1/
├── scribe_pro.py            main module (all modes; preferred entry point)
├── scribe_bridge.py         legacy v0 JSON bridge (kept for reference/debug only)
├── scribe_pro_prompt.md     byte-stable filing templates — do not reword
├── .scribe_state.json       auto-grid state (which CSVs have been processed)
├── .auto_grid_inbox.md      generated inbox for auto-grid runs
├── README.md                this file
└── LIMITATIONS.md           known gaps — handed to v2 trading section
```

## What it does

Hermes writes a tiny instruction note; **Bonsai 27B (local, free)** runs a Hermes
agent (`-t file,terminal`, 3-tool-call budget) that queries the locked tape or reads
the Grid CSV, formats the note with exact templates, and files it into the right
section of the session log. **Scripts own verification; Bonsai transcribes.**

## Prerequisites

- Server: `python agents/bonsai/dispatch_bonsai.py --start-only --server-profile thinking`
- Verify: `python scribe_v1/scribe_pro.py --probe` → `fingerprint=b12178-03ec60072`
- Use the project venv: `E:/1TradingApp/.venv/Scripts/python.exe`
- The session file is named `<YYYY-MM-DD>_NQ_EU.md` (date is derived from the filename).

## Run commands (all from `E:/1TradingApp`)

```bash
PY=E:/1TradingApp/.venv/Scripts/python.exe
S=E:/1TradingApp/TradingTools/miniend/scripts/scribe_v1/scribe_pro.py
SESSION=E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_26/2026-11-26_NQ_EU.md

# 1. Raw prediction — your words only; Bonsai queries + formats + files
$PY $S --raw "<your prediction>" --lock 06:55 --session $SESSION --count 2

# 2. Inbox note — Hermes' verified deductions + feedback
$PY $S --inbox <inbox.md> --lock POST-SESSION --session $SESSION --count 3

# 3. Auto Grid check — silent: new trades filed, or one-line no-op
$PY $S --auto-grid --session $SESSION --count 4
#    add --dry-run to inspect the brief without dispatching or touching state

# 4. Health / server start
$PY $S --probe
$PY agents/bonsai/dispatch_bonsai.py --start-only --server-profile thinking
```

`--count N` drives the review banner: `N % 5 == 0` → `🔍 REVIEW DUE`. Default cadence:
human review every 5 handoffs.

## Module map

| Function | Role |
|---|---|
| `session_date()` | derives `YYYY-MM-DD` from the session filename; all date strings in the brief come from here |
| `probe()` / `ensure_server()` | real completion + fingerprint check; auto-start if down |
| `raw_brief()` | your words → Bonsai queries locked bars + OBV/MFI, formats prediction |
| `brief()` | inbox → strict 3-tool-call filing brief with section markers |
| `latest_grid()` | newest `NinjaTrader Grid *.csv` in the session folder |
| `auto_grid()` | **Python-side dedupe by trade number**; stages only new rows; no-op when none |
| `scribe()` (v0) | direct `/v1` call with cached system prefix — legacy, not used by PRO |
| `file_block()` (v0) | section-aware insertion — legacy |

## Guarantees (v1)

- **No duplicate trade rows** — dedupe is Python-enforced before Bonsai sees the CSV.
- **No future bars** — `--lock`; POST-SESSION reports skip the bar query entirely.
- **One write only** — the named session `.md`; no `.duckdb`, no delete, no commit.
- **3 tool calls max** — the brief hard-stops after filing; one-line receipt.
- **No invented values** — script-verified inbox is authoritative; missing data → `N/A`.
- **No-op is free** — repeated `--auto-grid` on a fully-filed CSV exits 0 without dispatch.

## Verification ladder (what "done" means)

1. `$PY $S --probe` → correct fingerprint.
2. `$PY -m py_compile $S` → clean compile.
3. `--dry-run` → inspect the generated brief before a real dispatch.
4. After filing: `grep -n '^| [0-9] |' <session>` → each trade number appears once.
5. Net P&L in `## 📦 Session Summary` equals the CSV's `Cum. net profit` final row.

See `LIMITATIONS.md` for the gaps explicitly deferred to the v2 trading section.

**LIVE TRADING:** read `OPERATING.md` first — canonical server config (68K q4_0,
verified), non-blocking background launch, what data Bonsai receives, and when scribe
is relevant. Do not re-derive these from chat history each session.
