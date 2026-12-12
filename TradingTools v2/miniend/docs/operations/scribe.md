# Scribe (fragment production) — how-to
Status: CURRENT (2026-12-12, BUILD_LOG 46). Rules: [../rules/editing/load_predictions.md](../rules/editing/load_predictions.md) (consumer side)

## What it is
Hermes/user writes a tiny note; **Bonsai 27B (local, free)** runs a locked-tape query,
formats the note with byte-stable templates (`scribe_pro_prompt.md` — do not reword),
and files it into a session/fragment Markdown file. Scripts own verification;
Bonsai transcribes. Producer side of the pipeline: scribe *writes* the fragment
files that the v2 loader *reads* (`--fragments` in upload-session.md).

## Official v2 home + copies (use the first, ignore the rest)
| Copy | Status |
|---|---|
| `TradingTools v2/scripts/live/scribe/` (`scribe_pro.py` + prompt) | **OFFICIAL v2 home** — adapted (ROOT from `_paths.APP_ROOT`; only 8 lines differ from v1) |
| `TradingTools v2/scripts/pipeline/scribe_v1/` | Byte-identical mirror of v1 official (reference/sample; incl. README/OPERATING/LIMITATIONS, state, `.bak` files) |
| `scripts/pipeline/testing_trading-11_26/`, `data/raw/sessions-11_26/` | STALE snapshots (older 12,135B scribe_pro) — do not use |
| `TradingTools/miniend/scripts/scribe_v1/` (v1) | Frozen official v1; `scribe_bridge.py` is legacy v0 reference only |

## Prerequisites
- Start Bonsai server (repo-level, shared with v1): `python agents/bonsai/dispatch_bonsai.py --start-only --server-profile thinking` (`bulk` profile for `--auto-grid`/`--inbox`)
- Probe: `.venv/Scripts/python.exe "TradingTools v2/scripts/live/scribe/scribe_pro.py" --probe` → expect `fingerprint=b12178-03ec60072`
- Always the project venv python. Run from repo root `E:/1TradingApp`.

## Commands (adapted paths; scribe_pro args unchanged from v1)
```bash
S="TradingTools v2/scripts/live/scribe/scribe_pro.py"
# raw user prediction — Bonsai queries + formats + files
.venv/Scripts/python.exe "$S" --raw "<your prediction>" --lock 06:55 --session <fragment-file.md> --count 2
# inbox note (Hermes' verified deductions), auto-grid (new Grid CSV), help:
.venv/Scripts/python.exe "$S" --inbox <note.md> --session <fragment-file.md>
.venv/Scripts/python.exe "$S" --auto-grid --session <fragment-file.md>
```
`--session` is the fragment Markdown scribe appends blocks to. Point it at the
session's fragment file, then feed that file to the pipeline:
`upload_session.py --date <d> --fragments <fragment-file.md>` (see upload-session.md).

## Caveats (known, dated)
- Two instruction lines inside scribe_pro still `cd` to the v1 `TradingWorkflow/.../query-ai-scripts` path for Bonsai's tape queries. Works while the frozen v1 tree exists; repoint to `TradingTools v2/scripts/live/query-ai` when v1 retires.
- State/inbox dotfiles land beside the module (v1 LIMITATIONS #3, still open).
- v1 LIMITATIONS hand-off status in v2: #1 date-mismatch HELD — handled downstream (normalize); #2 renumber dedupe — handled downstream (normalize fingerprint dedupe); #4 DB integration — handled by upload_session; #3 state relocation, #5 harness-level quoting enforcement, #6 auto count derivation — still open.
