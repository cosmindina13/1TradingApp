# Vision Pipeline — File Structure & Edit Guide

> **Audience:** me (future raccoon) and anyone **editing** the vision
> code. NOT the operator. For how to **run** it, see `README.md`.
>
> This doc answers: *where do I edit X?* and *what does each file do?*
> Run commands, dependencies, troubleshooting, and the operator-facing
> JSON contract all live in `README.md` and `VISION_PARAMETERS.md`.

---

## 🗂️ File Structure

```
E:/1TradingApp/TradingTools/vision/
├── screenshot_and_audit.py     ← THE orchestrator. Capture + audit + write JSON.
├── capture_nt.py               ← Window-capture helper (called by orchestrator).
├── README.md                   ← Operator run recipe + deps + troubleshooting.
├── PIPELINE.md                 ← (this file) file structure + edit guide.
└── VISION_PARAMETERS.md        ← Prompt contract + hallucination rules.

E:/1TradingApp/models/qwen2.5-vl-7b/
├── Qwen_Qwen2.5-VL-7B-Instruct-Q6_K.gguf        ← THE model. Q6_K = default.
├── Qwen_Qwen2.5-VL-7B-Instruct-Q8_0.gguf.bak    ← Backup only. ~5× slower.
└── mmproj-Qwen_Qwen2.5-VL-7B-Instruct-f16.gguf  ← Vision adapter. Required.

E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/live vision/<YYYY-MM-DD>/
└── <HHMMSS>_UTC_{raw.png, meta.json, audit.json}   ← Outputs land here by default.
```

---

## 🐍 What Each File Does

### `screenshot_and_audit.py` — THE orchestrator

The single entry point. Calling it does the whole thing end-to-end:
capture → POST → parse → write.

**Top of file (where to edit):**
- `AUDIT_PROMPT` — the strict-JSON system prompt. Edit here to add/remove
  JSON keys or change the read contract. Document any new keys in
  `VISION_PARAMETERS.md` in the same change.
- `DEFAULT_OUTPUT_DIR` — where outputs land when `--out` is not passed.
  Points to `…/TradingWorkflow/Trading sessons/live vision/<date>/`.

**Core functions (in execution order):**
1. `capture(window_title_substr, out_dir, tag)` — calls `capture_nt`,
   brings NT to foreground, grabs native rect, writes `<tag>_UTC_raw.png`
   + `<tag>_UTC_meta.json`.
2. `audit(image_path, session_date)` — base64-encodes the PNG, POSTs to
   `http://127.0.0.1:18080/v1/chat/completions` with `model: "local"`,
   `temperature: 0.0`, `max_tokens: 2000`, and the AUDIT_PROMPT with
   `{SESSION_DATE}` substituted. Parses JSON robustly (strips ```json
   fences, brace-slices). Writes `<tag>_UTC_audit.json`.
3. `main()` — argparse for `--session-date`, `--out`, `--no-audit`.
   Enforces the `^\d{4}-\d{2}-\d{2}$` regex on session date; exits 2
   if missing or malformed.

**Edit here when:**
- Changing what the model is asked to read (AUDIT_PROMPT).
- Adding a new output format / field.
- Changing the default output directory.
- Changing the llama-server URL/port (currently hardcoded
  `127.0.0.1:18080`).

### `capture_nt.py` — Window-capture helper

Standalone-runnable AND called by the orchestrator. Handles the NT8
WPF/DirectComposition quirk: PrintWindow misses DX-rendered
candles/indicators, so we have to grab from screen surface via BitBlt,
which means whatever's composited on top of NT gets baked in.

**Core functions:**
- `find_nt_window()` — `EnumWindows`, matches titles containing
  "NinjaTrader" / "Chart - …" / "Depth Chart" / "SuperDOM" / "Workspace"
  / "NinjaScript". Picks the largest.
- `bring_to_front(hwnd)` — restore if iconic, `SetForegroundWindow`,
  sleep 600ms for z-order to settle. Raises `RuntimeError` on failure.
- `capture(window_title_substr, out_dir)` — chains the above, then
  `ImageGrab.grab(bbox=window_rect, all_screens=True)`. Writes
  PNG + meta JSON.

**Edit here when:**
- Adding support for a new chart window title pattern.
- Changing the bring-to-front wait time (currently 600ms).
- Swapping the capture backend (e.g. if you ever want DXGI instead of
  BitBlt — see where `ImageGrab.grab` is called).

### `README.md` — Operator run recipe

How to **operate** the vision pipeline: Quick Start commands, deps,
restart sequence, troubleshooting. NOT where to edit code logic.

**Edit here when:**
- Changing the llama-server launch flags (currently Q6_K, Q8_0 listed
  as backup only).
- Adding a new dep to the runtime check table.
- Updating troubleshooting entries with new failure modes.

### `VISION_PARAMETERS.md` — Prompt contract + hallucination rules

Documents the JSON output schema (every key AUDIT_PROMPT asks for),
which fields are reliable vs partially-reliable vs unreliable, and the
known-hallucination list.

**Edit here when:**
- Adding/removing keys in AUDIT_PROMPT — keep the schema in sync.
- A new hallucination pattern is discovered — log it under "Known
  Hallucinations" with the trigger condition and the cross-check rule.

---

## 🔄 Where to Extend

| You want to… | Edit |
|---|---|
| Change what the model reads (add/remove JSON keys) | `AUDIT_PROMPT` in `screenshot_and_audit.py` + sync the schema in `VISION_PARAMETERS.md` |
| Change the default output directory | `DEFAULT_OUTPUT_DIR` in `screenshot_and_audit.py` |
| Change llama-server host/port | The hardcoded URL in `audit()` in `screenshot_and_audit.py` |
| Add a new chart window title pattern | The matcher list in `capture_nt.find_nt_window()` |
| Swap the model (different gguf) | `-m` flag in the launch command documented in `README.md` Quick Start |
| Add a new run flag | `main()` argparse block in `screenshot_and_audit.py` |
| Tighten hallucination rules | `VISION_PARAMETERS.md` |
| Document a new failure mode | `README.md` Troubleshooting table |

---

## 🛑 Constraints (do not violate without intent)

- **Single-shot only.** No chunking, no per-section crops. Verified
  2026-09-05 that single-shot native outperforms the abandoned 5-section
  pipeline. If you're tempted to add section crops back, read the
  changelog first.
- **Native resolution only.** No downscaling, no LANCZOS round-trip.
  `--image-min-tokens 1024` handles token budgeting.
- **Q6_K is the default.** Q8_0 in the same folder is a backup.
  `--mmproj` is required. Both paths must be **native Windows
  backslash** form when launched from MSYS bash (MSYS `/e/...`
  translation does NOT propagate into the spawned `llama-server.exe`).
- **`--session-date` is REQUIRED.** The argparse guard rejects anything
  outside `^\d{4}-\d{2}-\d{2}$` and exits 2. Don't remove this check —
  it's the rule that prevents the model from anchoring to wall-clock
  and inventing fake price ladders.
- **UTC only.** Every timestamp in every output is UTC. Never
  ET/BST/local. The user has corrected this twice in one session.

---

## 🦝 Changelog

- **2026-09-05 (split):** README.md trimmed to operator-side (run
  recipe, deps, troubleshooting). PIPELINE.md slimmed to editor-side
  (file structure, what each file does, where to extend). Previously
  these two files were ~70% duplicated; the user explicitly requested
  the split so one file is for "operating vision" and the other is for
  "editing vision".
- **2026-09-05 (single-shot):** Single-shot native-resolution
  architecture. Chunked pipeline (`section_crop.py`, `audit_sections.py`,
  `ui_audit.py`, `chart_reader.py`, `interpret.py`, `ground_truth.py`,
  `UI_ELEMENT_RULES.md`) all deleted.
