"""screenshot_and_audit.py — ONE COMMAND end-to-end pipeline.

Single-shot vision: capture live NT chart at native resolution, send
the full image to llama-server in ONE call, parse strict-JSON,
write results beside the trading session.

  1. Capture the live NinjaTrader chart window at NATIVE resolution.
     No downscaling. No client-area crop. No LANCZOS round-trip.
  2. Send the FULL native image to llama-server in ONE call.
  3. Parse the strict-JSON response.
  4. Write everything to <out>/<UTC timestamp>_*.{png,json}

This is the production read path. Local Qwen2.5-VL-7B (Q6_K) does the
heavy lifting; the user (or another agent) just reads the audit JSON.

Output files (all <out>/<UTC timestamp>_*):
  _UTC_raw.png    — NATIVE capture (2173x1163 typical). What the model sees.
  _UTC_meta.json  — capture metadata (window rect, hwnd, dims, UTC time).
  _UTC_audit.json — combined metadata + parsed model read.

Usage:
  venv python vision/screenshot_and_audit.py --session-date YYYY-MM-DD
                                            [--out DIR] [--no-audit]

Flags:
  --out            output directory. Default: TradingWorkflow/Trading sessons/live vision
                   so the audit sits next to the session markdown.
  --session-date   REQUIRED. UTC date of the trading session in YYYY-MM-DD.
                   The vision model NEVER anchors to wall-clock — it only
                   processes the date you give it at session start. If you
                   skip this flag, the script exits with code 2.
  --no-audit       capture only, skip the vision-model call.
  --db-anchor      OFF BY DEFAULT. After the vision read, cross-check the
                   rightmost bar's close against replaydata.duckdb
                   (tolerance: 0.25 points = 1 NQ tick). If anchored,
                   fill the visible-window bars from the DB into
                   audit["db_anchored_bars"]. If mismatch → log to
                   self_improvement.jsonl and SKIP the fill (don't smuggle
                   bad data).
  --session-time  HH:MM (UTC, 24h). Optional. The session anchor time of day
                   in UTC. If passed, it is BAKED into the AUDIT_PROMPT so
                   the model has an unambiguous session time. If not passed,
                   the prompt uses the date only (model reads whatever the
                   chart shows). UTC literal only — NEVER ET/BST/local.

Requires:
  - llama-server running on 127.0.0.1:18080 with Qwen2.5-VL Q6_K + mmproj loaded
  - NT8 chart window open

Native-resolution note (2026-09-05):
  We deliberately do NOT downscale the image before sending it to the
  model. Previous pipelines downscaled to 1280-wide then upscaled per
  section in a LANCZOS round-trip — wasted work and fake detail.
  Native gives the model every pixel; if a future eval shows no
  benefit, revisit. Do NOT add a downscale flag without re-running
  the calibration.

Time-handling rule (2026-09-05):
  The vision model is NOT allowed to assume "today". The prompt
  explicitly forbids it. --session-date is REQUIRED, and the prompt
  tells the model to mentally convert NT's local-time labels to UTC
  using the offset for that session date. If the image shows August
  bars but the session date is September, the model trusts the image
  and ignores its training-data "today" — that's the whole point.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from io import BytesIO

import win32gui
from PIL import ImageGrab, Image

# Reuse capture helpers
sys.path.insert(0, os.path.dirname(__file__))
from capture_nt import find_nt_window, bring_to_front  # noqa: E402
from db_anchor import anchor as db_anchor, _log_self_improvement  # noqa: E402


LLM_URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:18080/v1/chat/completions")


# Comprehensive single-shot prompt. One pass over the whole native image.
# Calibration 2026-09-05 (live NT capture, single-shot, Q6_K Qwen2.5-VL):
# - chart_type came back "candlestick" (correct, vs sections' "VWMA")
# - all 5 panes enumerated with full params
# - close_texts read in full (no "..." truncation)
# - white_market_values array populated (10 values typical)
# - RSI yellow box read accurately when not squished
AUDIT_PROMPT = """You see the FULL NinjaTrader NQ chart screenshot at native resolution (no downscaling, every pixel preserved).

SESSION DATE: {SESSION_DATE} (UTC, ISO 8601). This is the ONLY date that exists for this image.
HARD RULES — read carefully:
1. Every time label, candle, indicator value, and trade marker in this image belongs to session date {SESSION_DATE}. Do NOT infer "today", "now", or any other date from real-world knowledge.
2. NT8 displays  UTC time. Report the UTC as shown in the graph. no local time. Graph time all the time. Any db data is already UTC do not change it to local time. 
3. If the chart shows prices or candles for a date OTHER than {SESSION_DATE} (e.g. you're looking at an August 11 capture but the prompt says September 5), trust the IMAGE — the image is the truth, {SESSION_DATE} is just the session tag. Do NOT refuse the read because the dates don't match a "real" calendar.
4. Do NOT call out-of-range information "missing" because it doesn't match a date in your training data. If a bar is on the chart, it's a real bar.

Read every part of the chart in one pass and return strict JSON with these keys:

{
  "timeframe_str": string — exact text from the toolbar (e.g. "15 Second", "30 Second"),
  "instrument": string — exact instrument label (e.g. "NQ SEP26"),
  "chart_type": string OR null — the chart-type (candlestick / bar / line / heikin-ashi). NEVER return an indicator name here. If you can't tell, use null.,
  "indicator_labels": array of strings — every indicator name visible in the toolbar with its params (e.g. ["VWMA (14)", "RSI (14,3)", "MACD (12,26,9)", "OBV", "MFI (14)", "Volume up down"]),
  "candle_count_visible": int OR null — rough count of candles in the price pane,
  "blue_entry_arrows": int OR null — count of small BLUE arrows near candles with text like "Entry + N @ price",
  "pink_close_arrows": int OR null — count of small PINK/MAGENTA arrows near candles with text like "Close + N @ price",
  "entry_texts": array of strings — VERBATIM text of each blue arrow (e.g. ["Entry + 1 @ 29925.75", "Entry + 1 @ 29931.75"]),
  "close_texts": array of strings — VERBATIM text of each pink arrow (e.g. ["Close + 1 @ 29939.50"]),
  "panes_top_to_bottom": array of strings — indicator pane names top-to-bottom with their params (e.g. ["MACD (12,26,9)", "OBV", "RSI (14,3)", "VWMA (14)", "Volume up down"]),
  "rsi_purple_box_value": string OR null — number inside the small purple RSI box on the far right of the RSI pane (e.g. "46.19"),
  "black_box": string OR null — price inside the BLACK box on the right strip (current price e.g. "29937.50"),
  "yellow_box": string OR null — price inside the YELLOW box (entry price). null if not visible,
  "red_box": string OR null — price inside the RED box (stop loss). null if not visible,
  "green_box": string OR null — price inside the GREEN box (target). null if not visible,
  "white_market_values": array<string>  — floating WHITE numbers (no box around them) printed every 30 ticks along the price scale. List ONLY the ones actually visible on the chart — typically 5 to 12 values, NOT hundreds. The chart shows a window of ~100-200 NQ points; do NOT extrapolate or invent a full price ladder from 29944 down to 26000. If you see 6 values, return 6 strings. If you see none, return [].,
    "missing_boxes": array<string>  — colored boxes NOT visible on this chart (e.g. ["green"])
    "first_time_label": string|null  — leftmost time-axis label (UTC)
    "last_time_label": string|null  — rightmost time-axis label (UTC)
    "approx_bar_count": int|null  — total bars in the visible window
    "timezone_marker": string  — "UTC",
    "uncertain": string  — plain English: what couldn't be read
    "rightmost_bar": object|null — CRITICAL for DB cross-check. Object with these exact keys:
      {
        "bucket_utc": string — the EXACT UTC timestamp of the last (rightmost) bar on the chart, format "YYYY-MM-DD HH:MM:SS". Read it from the rightmost candle + the rightmost time-axis tick. Do NOT approximate.
        "open":  string — the rightmost bar's OPEN price (string, e.g. "29931.75")
        "high":  string — rightmost bar's HIGH
        "low":   string — rightmost bar's LOW
        "close": string — rightmost bar's CLOSE (most important — this is what gets cross-checked)
        "volume": string|null — rightmost bar's volume (or null if unreadable)
        "tf_seconds": int|null — the timeframe in seconds derived from the toolbar (e.g. 15, 30, 60, 300, 900). null if not derivable.
      }
      If you cannot identify the rightmost bar with high confidence, return null for the whole object and explain in "uncertain". Do NOT guess — a wrong close here breaks downstream DB cross-checks.
  }

RULES:
- If a value is illegible, use null and explain in "uncertain".
- Do not invent prices outside the visible chart range.
- Output times in UTC, not local. If a label reads "7:25 AM" and {SESSION_DATE} is in US summer.
"""


def capture(out_dir: str) -> dict:
    """Grab the NT chart window at native resolution.

    Saves:
      - <stem>_UTC_raw.png  (NATIVE — what the model sees, what we keep)
      - <stem>_UTC_meta.json

    No downscaled human-viewable copy — we ship native only. If a
    smaller preview is needed downstream, derive it from the raw.
    """
    win = find_nt_window()
    if not win:
        raise RuntimeError("no NinjaTrader chart window found — open a chart and retry")
    if not bring_to_front(win["hwnd"]):
        raise RuntimeError(
            "could not bring NinjaTrader window to foreground — "
            "click the chart or Alt-Tab to it, then re-run"
        )

    rect = win["rect"]
    x0, y0, x1, y1 = rect
    ts_utc = datetime.now(timezone.utc)
    stamp = ts_utc.strftime("%Y%m%d_%H%M%S")
    os.makedirs(out_dir, exist_ok=True)

    # NATIVE grab — what the model processes AND what we keep
    raw = ImageGrab.grab(bbox=(x0, y0, x1, y1), all_screens=True)
    raw_path = os.path.join(out_dir, f"{stamp}_UTC_raw.png")
    raw.save(raw_path, optimize=True)

    meta = {
        "captured_utc": ts_utc.isoformat(),
        "window_rect": list(rect),
        "window_title": win["title"],
        "hwnd": win["hwnd"],
        "raw_png": raw_path,
        "raw_size_wh": list(raw.size),
    }
    meta_path = os.path.join(out_dir, f"{stamp}_UTC_meta.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    meta["meta_json"] = meta_path
    meta["stamp"] = stamp
    return meta


def native_uri(path: str) -> str:
    """Encode the image as data URI at NATIVE resolution (no resize)."""
    img = Image.open(path).convert("RGB")
    buf = BytesIO()
    img.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def call_llm(payload: dict, timeout: float = 300.0) -> tuple[str, float, dict]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        LLM_URL, data=data, headers={"Content-Type": "application/json"}
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8")
    elapsed = time.perf_counter() - t0
    obj = json.loads(body)
    return obj["choices"][0]["message"]["content"], elapsed, obj.get("usage", {})


def audit(image_path: str, session_date: str, session_time_utc: str = "") -> dict:
    """Send the NATIVE image to llama-server in ONE call. Return parsed JSON + timing.

    session_date is REQUIRED (UTC, YYYY-MM-DD). If you don't have a real
    session date, do NOT call this — the model will hallucinate against
    its training-data "today" and the read will be wrong. The vision
    model NEVER processes real-time; it only processes the session date
    the user passes at session start.

    session_time_utc is OPTIONAL ("HH:MM" 24h UTC literal). When provided,
    it is baked into the prompt so the model has an unambiguous session
    time anchor. UTC literal only — NEVER converted to ET or any local TZ.
    """
    prompt = AUDIT_PROMPT.replace("{SESSION_DATE}", session_date)
    if session_time_utc:
        # Inject a session time anchor line right under the date line
        anchor_line = f"\nSESSION TIME ANCHOR: {session_time_utc} (UTC). NT displays local time on its axis; mentally convert NT labels to UTC.\n"
        prompt = prompt.replace(
            "HARD RULES — read carefully:",
            anchor_line + "HARD RULES — read carefully:",
            1,
        )

    uri = native_uri(image_path)  # NO resize — native only
    payload = {
        "model": "local", "stream": False,
        "messages": [
            {"role": "system", "content": "Strict JSON only. Read the whole chart in one pass at native resolution."},
            {"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": uri}},
            ]},
        ],
        "max_tokens": 6000,
        "temperature": 0.0,
    }
    raw, elapsed, usage = call_llm(payload)
    # Robust JSON extraction: strip ```json ... ``` markdown fence, then slice
    # the FIRST '{' to the LAST '}'. The model occasionally wraps its output
    # in a fence — naive slicing misses that and falls into _parse_error.
    text = raw.strip()
    if text.startswith("```"):
        first_nl = text.find("\n")
        if first_nl != -1:
            text = text[first_nl + 1:]
        if text.endswith("```"):
            text = text[:-3].rstrip()
    i, j = text.find("{"), text.rfind("}")
    sub = text[i:j+1] if i != -1 and j != -1 else text
    try:
        parsed = json.loads(sub)
    except json.JSONDecodeError as e:
        # Self-improvement: log the parse failure so we can spot patterns
        _log_self_improvement({
            "kind": "json_parse_error",
            "session_date": session_date,
            "error": str(e),
            "raw_len": len(raw),
            "raw_head": raw[:300],
        })
        parsed = {"_raw": raw, "_parse_error": "could not extract JSON"}

    # Self-improvement: log when critical fields are missing
    if isinstance(parsed, dict) and "_parse_error" not in parsed:
        missing = []
        for k in ("timeframe_str", "instrument", "rightmost_bar"):
            if k not in parsed or parsed.get(k) in (None, "", []):
                missing.append(k)
        if missing:
            _log_self_improvement({
                "kind": "missing_critical_fields",
                "session_date": session_date,
                "missing_fields": missing,
            })
        # Log the model's own "uncertain" report — this is the gold for
        # prompt tuning. If the model keeps saying "can't read X" we can
        # find that pattern later.
        uncertain_txt = parsed.get("uncertain")
        if uncertain_txt and uncertain_txt.strip():
            _log_self_improvement({
                "kind": "model_uncertain",
                "session_date": session_date,
                "uncertain": uncertain_txt,
                "timeframe_str": parsed.get("timeframe_str"),
                "instrument": parsed.get("instrument"),
            })

    return {
        "elapsed_sec": round(elapsed, 2),
        "tokens": usage,
        "raw_len": len(raw),
        "parsed": parsed,
    }


def _default_session_outdir() -> str:
    """Default output dir: <Trading sessons>/<session-date>/live vision.

    The session-date folder is the user's session root (sits next to
    the session markdown). We nest under `live vision/` so the audit
    artifacts (raw PNG, meta, audit JSON) live in a single subfolder
    and don't clutter the session root.

    Rule (2026-09-05): the script's *default* session-date is whatever
    the user passes via --session-date. If they pass nothing, we DO
    NOT silently fall back to "today" real-time — the vision model
    must never anchor to wall-clock. The user explicitly provides the
    session date at session start, and that's what gets written into
    the path AND baked into the prompt.
    """
    candidates = [
        # canonical path: TradingWorkflow/Trading sessons/<session-date>/live vision
        os.path.join("E:/1TradingApp/TradingTools/miniend/TradingWorkflow",
                     "Trading sessons", "live vision"),
        # fallback if Trading sessons folder is missing — flat dir
        os.path.join("data", "captures"),
    ]
    for c in candidates:
        parent = os.path.dirname(c)
        if os.path.isdir(parent):
            return c
    return candidates[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=_default_session_outdir(),
                    help="output directory (default: TradingWorkflow/Trading sessons/live vision)")
    ap.add_argument("--session-date", required=True,
                    help="UTC date of the trading session in YYYY-MM-DD form. "
                         "REQUIRED — the vision model must NEVER anchor to wall-clock. "
                         "Pass the same date the session markdown is filed under.")
    ap.add_argument("--no-audit", action="store_true",
                    help="capture only, skip the vision-model call")
    ap.add_argument("--db-anchor", action="store_true",
                    help="OFF BY DEFAULT. After vision, cross-check the "
                         "rightmost bar against replaydata.duckdb; if "
                         "anchored, fill visible bars from DB.")
    ap.add_argument("--session-time", default="", metavar="HH:MM",
                    help="OPTIONAL. UTC time-of-day anchor for this session "
                         "(HH:MM, 24h, UTC literal — NEVER converted to ET). "
                         "Baked into the prompt so the model has an unambiguous "
                         "'now' instead of guessing from the rightmost candle.")
    args = ap.parse_args()

    # Sanity-check session-date shape — refuse to silently default.
    import re as _re
    if not _re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.session_date):
        print(f"ERROR: --session-date must be YYYY-MM-DD (got {args.session_date!r}).")
        print("       The vision model never anchors to real-time — provide a real session date.")
        return 2

    # Sanity-check session-time shape if provided.
    if args.session_time and not _re.fullmatch(r"\d{2}:\d{2}", args.session_time):
        print(f"ERROR: --session-time must be HH:MM (got {args.session_time!r}). UTC literal only — no ET/BST/local.")
        return 2

    print("=== STAGE 1: capture (NATIVE, no downscaling) ===")
    try:
        meta = capture(args.out)
    except RuntimeError as e:
        print(f"ERROR: {e}")
        return 1
    print(f"  window: {meta['window_title']!r} hwnd={meta['hwnd']}")
    print(f"  native: {meta['raw_size_wh'][0]}x{meta['raw_size_wh'][1]}")
    print(f"  saved:  {meta['raw_png']}")
    print(f"  session-date: {args.session_date} (UTC, anchored — not wall-clock)")
    if args.session_time:
        print(f"  session-time: {args.session_time} UTC (literal — no ET conversion)")

    if args.no_audit:
        print("=== (audit skipped — --no-audit) ===")
        return 0

    print("\n=== STAGE 2: audit (single-shot, FULL native image, ONE call) ===")
    t0 = time.perf_counter()
    audit_result = audit(meta["raw_png"], args.session_date, args.session_time)
    wall = time.perf_counter() - t0
    print(f"  inference: {audit_result['elapsed_sec']}s  raw={audit_result['raw_len']} chars")
    print(f"  tokens:    {audit_result['tokens']}")
    print(f"  wall:      {wall:.2f}s")

    # Optional Stage 3: DB cross-check + visible-bar fill (only if --db-anchor)
    db_anchor_result = None
    if args.db_anchor and not audit_result["parsed"].get("_parse_error"):
        print("\n=== STAGE 3: db-anchor (cross-check last bar + fill from replayduckdb) ===")
        t_anchor = time.perf_counter()
        db_anchor_result = db_anchor(
            audit_result["parsed"], args.session_date
        )
        anchor_elapsed = time.perf_counter() - t_anchor
        rb_summary = db_anchor_result["rightmost_bar"]
        flag = db_anchor_result["db_anchored"]
        flag_str = ("TRUE" if flag is True
                    else "FALSE" if flag is False
                    else "NO_DATA")
        print(f"  db_anchored: {flag_str}  "
              f"delta_active={rb_summary['delta_active']}  "
              f"bars_filled={db_anchor_result['matched_bars_count']}  "
              f"in {anchor_elapsed:.2f}s")
        if flag is True:
            print(f"  last 3 closes (DB): active={rb_summary['db_close']}  "
                  f"-1={rb_summary['db_close_minus_1']}  "
                  f"-2={rb_summary['db_close_minus_2']}")
        if flag is False:
            print(f"  !! vision close={rb_summary['vision_close']} "
                  f"vs db close={rb_summary['db_close']} "
                  f"(active drift tol={db_anchor_result['tolerance_active']})")
            print("  !! logged mismatch to self_improvement.jsonl — fill skipped")

    # Write combined audit JSON
    audit_path = os.path.join(args.out, f"{meta['stamp']}_UTC_audit.json")
    out_doc = {
        "captured_utc": meta["captured_utc"],
        "session_date": args.session_date,
        "session_time_utc": args.session_time or None,
        "window_title": meta["window_title"],
        "raw_png": meta["raw_png"],
        "image_size_native": meta["raw_size_wh"],
        "elapsed_sec": audit_result["elapsed_sec"],
        "tokens": audit_result["tokens"],
        "parsed": audit_result["parsed"],
    }
    if db_anchor_result is not None:
        out_doc["db_anchor"] = db_anchor_result
        # Convenience: if anchored, surface the DB-filled bars at top level too
        if db_anchor_result.get("db_anchored") is True:
            out_doc["db_anchored_bars"] = db_anchor_result["db_anchored_bars"]
    with open(audit_path, "w") as f:
        json.dump(out_doc, f, indent=2, default=str)
    print(f"\n[saved] {audit_path}")

    print("\n=== PARSED READ ===")
    print(json.dumps(audit_result["parsed"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
