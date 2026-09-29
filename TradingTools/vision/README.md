# 📸 Vision Module — Qwen2.5-VL Chart Reader

> **Purpose:** Local vision pipeline that captures the **NinjaTrader chart window** at native resolution, runs **one** Qwen2.5-VL call over the whole image, and writes a strict-JSON read beside the active trading session so live coaching has the model output in the same folder as the session notes.
>
> **Model:** Qwen2.5-VL-7B-Instruct **Q6_K** (6.25GB) with mmproj at f16.
> **Q8_0 is NOT the default** — Q6_K is faster and the reads are identical.
>
> **All timestamps are UTC only.** Never use ET/BST/local.

---

## ⚡ Quick Start (operator recipe)

```bash
# 1. Start llama-server (only if not already running). Use Q6_K — NOT Q8_0.
LLAMA="$LOCALAPPDATA/Microsoft/WinGet/Packages/ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe/llama-server.exe"
"$LLAMA" \
  -m E:\1TradingApp\models\qwen2.5-vl-7b\Qwen_Qwen2.5-VL-7B-Instruct-Q6_K.gguf \
  --mmproj E:\1TradingApp\models\qwen2.5-vl-7b\mmproj-Qwen_Qwen2.5-VL-7B-Instruct-f16.gguf \
  --image-min-tokens 1024 \
  --ctx-size 8192 \
  -ngl 99 --threads 8 \
  --host 127.0.0.1 --port 18080

# 2. One command does the whole thing: capture + audit + write JSON.
#    Output dir defaults to today's session folder:
#      E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/live vision/<YYYY-MM-DD>/
cd /e/1TradingApp/TradingTools
/e/1TradingApp/.venv/Scripts/python.exe vision/screenshot_and_audit.py \
  --session-date 2026-09-05
```

The audit lands at:
```
Trading sessons/live vision/<YYYY-MM-DD>/<HHMMSS>_UTC_raw.png
Trading sessons/live vision/<YYYY-MM-DD>/<HHMMSS>_UTC_meta.json
Trading sessons/live vision/<YYYY-MM-DD>/<HHMMSS>_UTC_audit.json
```

The `live vision/` subfolder holds every capture from that UTC date
so the audit artifacts don't clutter the session root.

Override the output dir with `--out <DIR>` if you want captures elsewhere.

---

## 🦝 What the Operator Gets

For every run you get three files:

| File | What it is |
|------|-----------|
| `<HHMMSS>_UTC_raw.png` | Native NT chart capture — exactly what the model saw. Keep this to verify later. |
| `<HHMMSS>_UTC_meta.json` | Window rect, hwnd, dims, UTC capture time. |
| `<HHMMSS>_UTC_audit.json` | The model read itself — strict-JSON with timeframe, panes, RSI, box prices, etc. See "Reading the JSON" below. |

---

## 🧰 Dependencies & Runtime

| Dep | Why | How to check |
|-----|-----|-------------|
| Project venv | `E:/1TradingApp/.venv/Scripts/python.exe` (Python 3.11) | `...python.exe --version` |
| pywin32 | window capture (`win32gui`) | `...python.exe -c "import win32gui"` |
| Pillow | capture/save | `...python.exe -c "import PIL"` |
| `llama-server` | local inference (winget `ggml.llamacpp`) | `llama-server --version` |
| **Q6_K GGUF** + mmproj | model files in `models/qwen2.5-vl-7b/` | confirm Q6_K file present, Q8_0 is a backup only |

**Important:** ALWAYS run scripts with the full venv python path — bare `python` lacks project deps.

---

## 🔧 Key Configuration

- **Q6_K is the default model.** `-m` flag must point to `Qwen_Qwen2.5-VL-7B-Instruct-Q6_K.gguf`. The Q8_0 GGUF in the same folder is a backup only — do not point at it (slower, identical reads).
- **`--mmproj` requires DOUBLE dash.** This build rejects single-dash `-mmproj` (`error: invalid argument`). Use `--mmproj`.
- **`--ctx-size`, NOT `--ctx`** — context-size flag is `--ctx-size`. This build rejects `--ctx`.
- **`--image-min-tokens 1024`** improves Qwen-VL grounding accuracy (model warns it otherwise needs more image tokens).
- **`-ngl 99`** = max GPU offload to the RTX 3080 10GB (Q6_K 6.25GB + mmproj 1.35GB fit).
- **Native Windows backslash paths** in `llama-server` argv (see fact: id:39). The `-m` and `--mmproj` paths above are correct. MSYS `/e/...` works in git-bash but fails inside `llama-server`.
- **`--session-date YYYY-MM-DD`** is injected into the prompt so the model doesn't anchor to "today" or real-date confusion.

---

## 🧠 Reading the JSON

The model returns strict JSON with keys documented in `VISION_PARAMETERS.md`. The short version:

### ✅ Trust directly
- `timeframe_str`, `instrument`, `chart_type`
- `panes_top_to_bottom` (order is fixed for a given chart layout)
- `rsi_yellow_box_value` (sanity check: must be in [0, 100])
- `white_market_values` (~5–12 values, evenly spaced at 30-tick NQ)
- `entry_texts`, `close_texts` (verbatim `"Entry + N @ price"` / `"Close + N @ price"`)

### ⚠️ Sanity-check before trusting
- `black_box`, `yellow_box`, `red_box`, `green_box`
- Trustworthy if value is **inside ±1% of `white_market_values` range**
- **Even if also listed in `missing_boxes`** (self-contradiction is normal)
- Box meanings: 🟢 target · 🔴 stop · 🟡 entry · ⚫ current
- User dynamically adjusts green/red during the trade — a "missing" green doesn't mean absent

### ❌ Ignore
- `missing_boxes` (self-contradicts the `*_box` reads)
- `candle_count_visible`, `approx_bar_count` (wildly inconsistent)

**Full calibration + cross-field sanity checks:** `VISION_PARAMETERS.md`

---

## 💾 Restart Sequence (after reboot / fresh session)

```
1. Verify venv python exists:  /e/1TradingApp/.venv/Scripts/python.exe --version
2. Start llama-server with Q6_K (see Quick Start #1) — confirm "server is listening on 18080"
3. Confirm NT chart window is open titled like "Chart - NQ SEP26"
4. Run screenshot_and_audit.py
```

---

## 🛠️ Troubleshooting

| Symptom | Fix |
|---------|-----|
| `error: invalid argument: -mmproj` | Use `--mmproj` (double dash) |
| `error: invalid argument: --ctx` | Use `--ctx-size` (double dash, with `-size`) |
| Model is slow / hot GPU | You're on Q8_0 — kill server, restart pointing at Q6_K |
| `No module named 'win32gui'` | Reinstall: `pip install --upgrade pywin32` |
| `no NinjaTrader chart window found` | NT not open, or chart title not matching matcher — open the chart |
| `FAILED to reach llama-server` | Server not running, or wrong port |
| Audit JSON in the wrong place | Pass `--out DIR` explicitly, or check today's folder under Trading sessons |
| Model returns bogus box prices | Expected (see hallucination list above). Cross-check vs `replaydata.duckdb`. |
| Model invents 1345-value fake price ladder | Chart wasn't on top when capture ran. Click NT chart to foreground, re-run. |
| Inference 30–50s instead of ~7s | Model can't see the chart, inventing. Ensure NT is topmost uncovered. |
| Script exits with code 2 immediately | `--session-date` missing or malformed. Pass `--session-date YYYY-MM-DD` (UTC). |

---

## 📚 Related

- **Skill:** `E:/1TradingApp/.hermes/skills/vision-live/SKILL.md` (loaded on demand for the triage card + pointers)
- **Editor-side file structure:** `TradingTools/vision/PIPELINE.md`
- **Calibration + hallucination rules:** `TradingTools/vision/VISION_PARAMETERS.md`
- **Master index:** `architecture/INSTRUCTIONS.md` → "Vision Pipeline Run Recipe"
- **The orchestrator:** `TradingTools/vision/screenshot_and_audit.py`
- **Models directory:** `E:/1TradingApp/models/qwen2.5-vl-7b/`
- **Canonical run command:** fact_store id:38
